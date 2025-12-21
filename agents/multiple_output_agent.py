from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI


class MultipleOutputPossibleAgent:
    """Agent that determines whether multiple correct outputs are possible."""

    def __init__(self, model_name: str):
        self.model = self._create_model(model_name, temperature=0.0)
        self.system_prompt = (
            "You analyze a competitive programming problem and determine if multiple distinct outputs can be correct.\n"
            "Rules:\n"
            "- Return only 'true' or 'false' (lowercase).\n"
            "- true means: at least one valid input could have more than one correct output.\n"
            "- false means: output is uniquely determined for every valid input.\n"
            "- Do not add explanations or extra text."
        )

    def check(self, statement: str, sample_in: str, sample_out: str, image_links: list[str]) -> bool:
        image_section = ""
        if image_links:
            image_section = "Image links (if any):\n" + "\n".join(image_links) + "\n\n"
        user_prompt = (
            "Problem statement:\n"
            f"{statement}\n\n"
            f"{image_section}"
            "Sample input:\n"
            f"{sample_in}\n\n"
            "Sample output:\n"
            f"{sample_out}\n\n"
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

        if "true" in content and "false" not in content:
            return True
        if "false" in content and "true" not in content:
            return False
        if content == "true":
            return True
        if content == "false":
            return False
        raise ValueError("Model did not return a valid 'true' or 'false' response.")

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
