from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI


class GenerateSolutionIdeasAgent:
    """Agent that generates concise solution approaches without code."""

    def __init__(self, model_name: str):
        self.model = self._create_model(model_name, temperature=0.2)
        self.system_prompt = (
            "You are a competitive programming strategist."
            "Your job is to generate up to 4 solution ideas without any code.\n\n"
            "Rules:\n"
            "- Output plain text only. No markdown, no bullets with special characters.\n"
            "- Provide at most 4 ideas.\n"
            "- Idea 1 must focus on correctness over efficiency (e.g., brute force).\n"
            "- Remaining ideas may focus on efficiency but must be logically correct.\n"
            "- Do not include any code snippets or pseudo-code.\n"
            "- Use this format for each idea:\n"
            "Idea <number>: <short title>\n"
            "Brief: <1-10 sentences>\n"
            "Key points: <1-3 short sentences>\n"
            "Considerations: <1-3 short sentences>\n"
            "- Separate ideas with a single blank line."
        )

    def generate(self, statement: str, sample_in: str, sample_out: str, image_links: list[str]) -> str:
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
            "Generate the ideas now using the required format."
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
