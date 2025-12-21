from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI


class BruteSolutionFixerWithoutOutputAgent:
    """Agent that fixes code based on a correctness explanation without output matching."""

    def __init__(self, model_name: str):
        self.model = self._create_model(model_name, temperature=0.2)
        self.system_prompt = (
            "You fix Python competitive programming solutions based on a correctness explanation.\n"
            "Rules:\n"
            "- Keep the same main logic and approach; only make minimal corrections.\n"
            "- Fix parsing, indexing, initialization, or output formatting issues.\n"
            "- Output ONLY the corrected Python code, no explanations or markdown.\n"
        )

    def fix(
        self,
        statement: str,
        sample_in: str,
        sample_out: str,
        image_links: list[str],
        code: str,
        reason: str,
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
            "Current code:\n"
            f"{code}\n\n"
            "Why the output appears incorrect:\n"
            f"{reason}\n\n"
            "Fix the issue while keeping the same main logic. Output only code."
        )

        response = self.model.invoke(
            [
                {"role": "system", "content": self.system_prompt},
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
