
import os
import re
import time

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def get_retry_delay(error, attempt):
    """Read Groq's suggested retry delay when available."""

    error_message = str(error)

    match = re.search(
        r"try again in ([\d.]+)\s*(ms|milliseconds|s|seconds)",
        error_message,
        re.IGNORECASE
    )

    if match:
        delay = float(match.group(1))
        unit = match.group(2).lower()

        if unit in ("ms", "milliseconds"):
            delay /= 1000

        return min(max(delay, 1), 30)

    response = getattr(error, "response", None)

    if response is not None:
        headers = getattr(response, "headers", {})
        retry_after = headers.get("retry-after")

        if retry_after:
            try:
                return min(max(float(retry_after), 1), 30)
            except (TypeError, ValueError):
                pass

    return min(2 ** attempt, 10)


def generate_groq_response(
    prompt: str,
    json_mode: bool = False,
    response_schema: dict = None
) -> str:

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from .env")

    client = Groq(api_key=api_key)

    request_config = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
    }

    if response_schema is not None:
        request_config["max_completion_tokens"] = 2048
        request_config["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": "synapse_reviewer_report",
                "strict": False,
                "schema": response_schema
            }
        }

    elif json_mode:
        request_config["response_format"] = {
            "type": "json_object"
        }

    max_retries = 3

    for attempt in range(max_retries + 1):
        try:
            response = client.chat.completions.create(
                **request_config
            )

            content = response.choices[0].message.content

            if not content:
                raise ValueError("Groq returned an empty response.")

            return content

        except Exception as error:

            status_code = getattr(error, "status_code", None)

            if status_code == 429 and attempt < max_retries:
                delay = get_retry_delay(error, attempt)

                print(
                    f"Groq rate limit reached. "
                    f"Retrying in {delay:.1f} seconds "
                    f"(attempt {attempt + 1}/{max_retries})."
                )

                time.sleep(delay)
                continue

            raise RuntimeError(
                f"Groq request failed: {error}"
            ) from error
