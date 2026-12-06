
import os

from dotenv import load_dotenv

load_dotenv()


def generate_response(
    prompt: str,
    json_mode: bool = False,
    provider: str = None,
    response_schema: dict = None
) -> str:

    selected_provider = (
        provider or os.getenv("AI_PROVIDER", "gemini")
    ).strip().lower()

    if selected_provider == "gemini":
        from app.services.gemini_service import generate_response as gemini_response

        return gemini_response(
            prompt=prompt,
            json_mode=json_mode,
            response_schema=response_schema
        )

    elif selected_provider == "groq":
        from app.services.groq_service import generate_groq_response

        return generate_groq_response(
            prompt=prompt,
            json_mode=json_mode,
            response_schema=response_schema
        )

    else:
        raise ValueError(
            f"Unsupported AI provider: {selected_provider}. "
            "Choose 'gemini' or 'groq'."
        )
