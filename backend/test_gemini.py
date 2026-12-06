
import os
from dotenv import load_dotenv
from google import genai


def test_gemini_configuration():
    """Check Gemini configuration without making an API request."""

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    assert api_key, "Gemini API key not found in .env."
    assert model, "Gemini model is not configured."


if __name__ == "__main__":

    # Load API key from the .env file
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key:
        raise ValueError(
            "Gemini API key not found. Check your .env file."
        )

    # Connect to Gemini
    client = genai.Client(api_key=api_key)

    # Send a test message
    response = client.models.generate_content(
        model=model,
        contents="Hello Gemini! Reply with: SYNAPSE connection successful."
    )

    print("Gemini Response:")
    print(response.text)
