import os
import sys
import yaml
import subprocess
from typing import Dict, Tuple
from agents import (
    GenerateSolutionIdeasAgent,
    MultipleOutputPossibleAgent,
    ResolveExecutionErrorsAgent,
    BruteSolutionFixerAgent,
    OutputCorrectnessAgent,
    BruteSolutionFixerWithoutOutputAgent,
)


def load_env_from_file(filename: str = ".env") -> None:
    """Populate os.environ with variables from a simple KEY=VALUE .env file."""
    try:
        with open(filename, "r", encoding="utf-8") as env_file:
            for raw_line in env_file:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key and value and key not in os.environ:
                    os.environ[key] = value
    except FileNotFoundError:
        pass
    except OSError:
        pass


load_env_from_file()


class ProblemAnalysisOrchestrator:
    """Orchestrator for generating solution ideas and running brute workflows."""

    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

        api_keys = self.config.get("api_keys", {})

        google_key = api_keys.get("google")
        if google_key and google_key not in {"your-google-api-key", "your-google-api-key-here"}:
            os.environ["GOOGLE_API_KEY"] = google_key

        openai_key = api_keys.get("openai")
        if openai_key and openai_key != "sk-your-openai-key":
            os.environ["OPENAI_API_KEY"] = openai_key

        models = self.config.get("models", {})
        self.ideas_agent = GenerateSolutionIdeasAgent(models.get("generateSolutionIdeas"))
        self.multiple_output_agent = MultipleOutputPossibleAgent(models.get("isMultipleOutputPossible"))
        self.resolve_execution_agent = ResolveExecutionErrorsAgent(models.get("resolveExecutionErrors"))
        self.brute_fixer_agent = BruteSolutionFixerAgent(models.get("brute_Solution_fixer"))
        self.output_correctness_agent = OutputCorrectnessAgent(models.get("does_output_look_correct"))
        self.brute_fixer_without_output_agent = BruteSolutionFixerWithoutOutputAgent(
            models.get("brute_solution_fixer_without_output")
        )

        self.problem_data_dir = self.config.get("problem_data", {}).get("dir", "problemData")
        self.statement_file = os.path.join(self.problem_data_dir, "statement.txt")
        self.sample_in_file = os.path.join(self.problem_data_dir, "sample_in.txt")
        self.sample_out_file = os.path.join(self.problem_data_dir, "sample_out.txt")
        self.solution_ideas_file = os.path.join(self.problem_data_dir, "solutionIdeas.txt")
        self.image_files = [
            os.path.join(self.problem_data_dir, "image1link.txt"),
            os.path.join(self.problem_data_dir, "image2link.txt"),
            os.path.join(self.problem_data_dir, "image3link.txt"),
        ]

        self.brute_solutions_dir = "bruteSolutions"
        self.brute_outputs_dir = "bruteOutputs"
        self.max_fix_attempts = 20

    def analyze(self) -> Tuple[bool, Dict[str, str]]:
        print("Loading problem data files...", flush=True)
        data = self._load_problem_data()
        print("Problem data loaded.", flush=True)

        print("Checking if multiple outputs are possible...", flush=True)
        multiple_output_possible = self.multiple_output_agent.check(
            data["statement"], data["sample_in"], data["sample_out"], data["image_links"]
        )
        print("Multiple output check completed.", flush=True)

        print("Generating solution ideas...", flush=True)
        ideas = self.ideas_agent.generate(
            data["statement"], data["sample_in"], data["sample_out"], data["image_links"]
        )
        print("Solution ideas generated.", flush=True)
        self._write_solution_ideas(ideas)
        print(f"Solution ideas written to: {self.solution_ideas_file}", flush=True)

        print("Starting brute solution execution workflow...", flush=True)
        self._run_brute_workflow(data, multiple_output_possible)
        print("Brute workflow completed.", flush=True)
        return multiple_output_possible, data

    def _run_brute_workflow(self, data: Dict[str, str], multiple_output_possible: bool) -> None:
        os.makedirs(self.brute_solutions_dir, exist_ok=True)
        os.makedirs(self.brute_outputs_dir, exist_ok=True)

        attempt_index = 0
        code_path = os.path.join(self.brute_solutions_dir, "gpt_brute.py")

        if not os.path.exists(code_path):
            raise FileNotFoundError(f"Missing brute solution file: {code_path}")

        while attempt_index <= self.max_fix_attempts:
            output_path = os.path.join(self.brute_outputs_dir, f"brute_out_{attempt_index}.txt")
            print(f"Executing {code_path} on sample input...", flush=True)
            success, error = self._execute_code(code_path, self.sample_in_file, output_path)

            if not success:
                print("Execution error detected.", flush=True)
                if attempt_index >= self.max_fix_attempts:
                    raise RuntimeError("Max execution-fix attempts reached.")
                code = self._read_file(code_path)
                fixed_code = self.resolve_execution_agent.fix(
                    data["statement"],
                    data["sample_in"],
                    data["sample_out"],
                    data["image_links"],
                    code,
                    error,
                )
                attempt_index += 1
                code_path = os.path.join(self.brute_solutions_dir, f"brute_execution_{attempt_index}.py")
                self._write_file(code_path, fixed_code)
                print(f"Wrote execution fix to: {code_path}", flush=True)
                continue

            print(f"Execution succeeded. Output saved to: {output_path}", flush=True)

            if multiple_output_possible:
                print("Multiple outputs possible: validating output with LLM.", flush=True)
                looks_correct = self.output_correctness_agent.check(
                    data["statement"],
                    data["sample_in"],
                    data["sample_out"],
                    data["image_links"],
                    self._read_file(output_path),
                )
                if looks_correct:
                    print("Output looks correct for multi-output problem.", flush=True)
                    return
                print("Output looks incorrect. Requesting explanation...", flush=True)
                reason = self.output_correctness_agent.explain(
                    data["statement"],
                    data["sample_in"],
                    data["sample_out"],
                    data["image_links"],
                    self._read_file(output_path),
                )
                if attempt_index >= self.max_fix_attempts:
                    raise RuntimeError("Max mismatch-fix attempts reached.")
                code = self._read_file(code_path)
                fixed_code = self.brute_fixer_without_output_agent.fix(
                    data["statement"],
                    data["sample_in"],
                    data["sample_out"],
                    data["image_links"],
                    code,
                    reason,
                )
                attempt_index += 1
                code_path = os.path.join(self.brute_solutions_dir, f"brute_execution_{attempt_index}.py")
                self._write_file(code_path, fixed_code)
                print(f"Wrote multi-output fix to: {code_path}", flush=True)
                continue

            print("Comparing output to sample_out.txt...", flush=True)
            if self._outputs_match(output_path, self.sample_out_file):
                print("Output matches sample_out.txt.", flush=True)
                return

            print("Output mismatch detected.", flush=True)
            if attempt_index >= self.max_fix_attempts:
                raise RuntimeError("Max mismatch-fix attempts reached.")

            code = self._read_file(code_path)
            brute_output = self._read_file(output_path)
            fixed_code = self.brute_fixer_agent.fix(
                data["statement"],
                data["sample_in"],
                data["sample_out"],
                data["image_links"],
                code,
                brute_output,
            )
            attempt_index += 1
            code_path = os.path.join(self.brute_solutions_dir, f"brute_execution_{attempt_index}.py")
            self._write_file(code_path, fixed_code)
            print(f"Wrote mismatch fix to: {code_path}", flush=True)

        raise RuntimeError("Brute workflow exhausted without success.")

    def _load_problem_data(self) -> Dict[str, str]:
        missing = []
        if not os.path.exists(self.statement_file):
            missing.append(self.statement_file)
        if not os.path.exists(self.sample_in_file):
            missing.append(self.sample_in_file)
        if not os.path.exists(self.sample_out_file):
            missing.append(self.sample_out_file)
        for image_file in self.image_files:
            if not os.path.exists(image_file):
                missing.append(image_file)
        if missing:
            missing_str = ", ".join(missing)
            raise FileNotFoundError(f"Missing required problem data files: {missing_str}")

        image_links = []
        for image_file in self.image_files:
            content = self._read_file(image_file).strip()
            if content:
                image_links.append(content)

        return {
            "statement": self._read_file(self.statement_file).strip(),
            "sample_in": self._read_file(self.sample_in_file).strip(),
            "sample_out": self._read_file(self.sample_out_file).strip(),
            "image_links": image_links,
        }

    def _write_solution_ideas(self, ideas: str) -> None:
        print("Writing solution ideas to disk...", flush=True)
        os.makedirs(self.problem_data_dir, exist_ok=True)
        with open(self.solution_ideas_file, "w", encoding="utf-8") as f:
            f.write(ideas.strip() + "\n")

    @staticmethod
    def _read_file(path: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def _write_file(path: str, content: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.strip() + "\n")

    @staticmethod
    def _execute_code(code_path: str, input_path: str, output_path: str) -> Tuple[bool, str]:
        try:
            with open(input_path, "r", encoding="utf-8") as f_in:
                input_data = f_in.read()

            result = subprocess.run(
                [sys.executable, code_path],
                input=input_data,
                capture_output=True,
                text=True,
            )

            if result.returncode != 0:
                error_msg = f"Execution failed with return code {result.returncode}.\n"
                error_msg += f"STDERR: {result.stderr}\n"
                error_msg += f"STDOUT: {result.stdout}"
                return False, error_msg

            with open(output_path, "w", encoding="utf-8") as f_out:
                f_out.write(result.stdout)

            return True, ""
        except Exception as exc:
            return False, f"Execution error: {exc}"

    @staticmethod
    def _outputs_match(actual_path: str, expected_path: str) -> bool:
        with open(actual_path, "r", encoding="utf-8") as f_actual:
            actual = f_actual.read().strip()
        with open(expected_path, "r", encoding="utf-8") as f_expected:
            expected = f_expected.read().strip()
        return actual == expected
