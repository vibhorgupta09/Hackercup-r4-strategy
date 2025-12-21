from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI


class OutputCorrectnessAgent:
    """Agent that checks whether an output could be correct for the sample input."""

    def __init__(self, model_name: str):
        self.model = self._create_model(model_name, temperature=0.0)
        self.system_prompt = (
            "You verify whether a candidate output could be correct for a problem that may have multiple valid outputs.\n"
            "Rules:\n"
            "- Return only 'true' or 'false' (lowercase) to indicate if the output looks correct.\n"
            "- Do not include explanations or extra text.\n"
        )
        self.explain_prompt = (
            "You explain why a candidate output looks incorrect for a problem that may have multiple valid outputs.\n"
            "Rules:\n"
            "- Provide a short, concrete explanation referencing the mismatch with the problem requirements.\n"
            "- Do not suggest new algorithms or rewrite the code.\n"
            "- Output plain text only.\n"
        )

    def check(
        self,
        statement: str,
        sample_in: str,
        sample_out: str,
        image_links: list[str],
        candidate_out: str,
    ) -> bool:
        image_section = ""
        if image_links:
            image_section = "Image links (if any):\n" + "\n".join(image_links) + "\n\n"
        user_prompt = (
            "Problem statement:\n"
            f"{statement}\n\n"
            f"{image_section}"
            "Sample input:\n"
            f"{sample_in}\n\n"
            "Sample output (one valid output):\n"
            f"{sample_out}\n\n"
            "Candidate output to validate:\n"
            f"{candidate_out}\n\n"
            "Return only true or false."
        )

        response = self.model.invoke(
            [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_prompt},
            ]
        )

        content = response.content.strip().lower()
        if content.startswith("```"):
            lines = content.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            content = "\n".join(lines).strip().lower()

        if content == "true":
            return True
        if content == "false":
            return False
        raise ValueError("Model did not return a valid 'true' or 'false' response.")

    def explain(
        self,
        statement: str,
        sample_in: str,
        sample_out: str,
        image_links: list[str],
        candidate_out: str,
    ) -> str:
        image_section = ""
        if image_links:
            image_section = "Image links (if any):\n" + "\n".join(image_links) + "\n\n"
        user_prompt = (
            "Problem statement:\n"
            f"{statement}\n\n"
            f"{image_section}"
            "Sample input:\n"
            f"{sample_in}\n\n"
            "Sample output (one valid output):\n"
            f"{sample_out}\n\n"
            "Candidate output to validate:\n"
            f"{candidate_out}\n\n"
            "Explain why the candidate output appears incorrect."
        )

        response = self.model.invoke(
            [
                {"role": "system", "content": self.explain_prompt},
                {"role": "user", "content": user_prompt},
            ]
        )

        content = response.content.strip()
        if content.startswith("```"):
            lines = content.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            content = "\n".join(lines).strip()

        return content

    @staticmethod
    def _create_model(model_name: str, temperature: float):
        provider = "openai"
        model = model_name
        if ":" in model_name:
            provider, model = model_name.split(":", 1)
        if model.startswith("models/"):
            model = model.replace("models/", "")

        provider = provider.lower()
        if provider == "google":
            return ChatGoogleGenerativeAI(model=model, temperature=temperature)
        if provider == "openai":
            return ChatOpenAI(model=model, temperature=temperature)
        raise ValueError(f"Unsupported provider '{provider}'. Use google:* or openai:* model IDs.")
