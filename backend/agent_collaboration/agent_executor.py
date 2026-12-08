
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from openai import OpenAI

load_dotenv()


# --------------------------------------------------
# MODEL CONFIGURATION
# --------------------------------------------------

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")

MAX_RETRIES = 2

# Do not repeatedly retry daily quota exhaustion.
RETRYABLE_STATUS_CODES = {500, 502, 503, 504}

AGENT_TOKEN_LIMITS = {
    "Lead Agent": int(os.getenv("LEAD_AGENT_MAX_TOKENS", 2000)),
    "Research Agent": int(os.getenv("RESEARCH_AGENT_MAX_TOKENS", 4000)),
    "Technical Agent": int(os.getenv("TECHNICAL_AGENT_MAX_TOKENS", 3000)),
    "Finance Agent": int(os.getenv("FINANCE_AGENT_MAX_TOKENS", 2000)),
    "Reviewer Agent": int(os.getenv("REVIEWER_AGENT_MAX_TOKENS", 1500)),
    "Correction Agent": int(os.getenv("CORRECTION_AGENT_MAX_TOKENS", 2000)),
}

DEFAULT_AGENT_MAX_TOKENS = int(
    os.getenv("DEFAULT_AGENT_MAX_TOKENS", 2000)
)


class AgentExecutor:

    PROVIDERS = ("gemini", "groq", "openrouter")

    def __init__(self):
        self.gemini_client = None
        self.groq_client = None
        self.openrouter_client = None

        self.gemini_api_key = (
            os.getenv("GEMINI_API_KEY") or ""
        ).strip()

        self.groq_api_key = (
            os.getenv("GROQ_API_KEY") or ""
        ).strip()

        self.openrouter_api_key = (
            os.getenv("OPENROUTER_API_KEY") or ""
        ).strip()

        self.last_execution = {}
        self.execution_history = []

    # --------------------------------------------------
    # TOKEN CONFIGURATION
    # --------------------------------------------------

    def get_token_limit(self, agent_name):
        return AGENT_TOKEN_LIMITS.get(
            agent_name,
            DEFAULT_AGENT_MAX_TOKENS
        )

    # --------------------------------------------------
    # PROVIDER AVAILABILITY
    # --------------------------------------------------

    def get_configured_providers(self):
        """Return only providers with configured API keys."""

        configured = []

        if self.gemini_api_key:
            configured.append("gemini")

        if self.groq_api_key:
            configured.append("groq")

        if self.openrouter_api_key:
            configured.append("openrouter")

        return configured

    def get_missing_key_message(self, provider):

        key_names = {
            "gemini": "GEMINI_API_KEY",
            "groq": "GROQ_API_KEY",
            "openrouter": "OPENROUTER_API_KEY"
        }

        return (
            f"{provider.upper()} is not configured. "
            f"Missing {key_names[provider]}."
        )

    # --------------------------------------------------
    # PROVIDER CLIENTS
    # --------------------------------------------------

    def get_gemini_client(self):

        if not self.gemini_api_key:
            raise ValueError("Gemini API key not found.")

        if self.gemini_client is None:
            self.gemini_client = genai.Client(
                api_key=self.gemini_api_key,
                http_options=types.HttpOptions(timeout=60000)
            )

        return self.gemini_client

    def get_groq_client(self):

        if not self.groq_api_key:
            raise ValueError("Groq API key not found.")

        if self.groq_client is None:
            self.groq_client = OpenAI(
                api_key=self.groq_api_key,
                base_url="https://api.groq.com/openai/v1",
                timeout=60.0
            )

        return self.groq_client

    def get_openrouter_client(self):

        if not self.openrouter_api_key:
            raise ValueError("OpenRouter API key not found.")

        if self.openrouter_client is None:
            self.openrouter_client = OpenAI(
                api_key=self.openrouter_api_key,
                base_url="https://openrouter.ai/api/v1",
                timeout=60.0
            )

        return self.openrouter_client

    # --------------------------------------------------
    # ERROR HANDLING
    # --------------------------------------------------

    def get_status_code(self, error):

        status_code = getattr(error, "status_code", None)

        if status_code is None:
            status_code = getattr(error, "code", None)

        try:
            return int(status_code)
        except (TypeError, ValueError):
            return None

    # --------------------------------------------------
    # PROVIDER REQUEST
    # --------------------------------------------------

    def request_provider(
        self,
        agent_name,
        role,
        task,
        provider
    ):

        token_limit = self.get_token_limit(agent_name)

        prompt = f"""
You are an AI specialist agent in the SYNAPSE multi-agent system.

Agent name: {agent_name}
Your role: {role}
Assigned task: {task}

Complete your assigned task.
Explain your findings clearly.
Do not invent facts or evidence.
Clearly mention information that needs verification.
"""

        usage = {
            "input_tokens": None,
            "output_tokens": None,
            "total_tokens": None
        }

        if provider == "gemini":

            client = self.get_gemini_client()

            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    max_output_tokens=token_limit
                )
            )

            result = response.text

            metadata = getattr(response, "usage_metadata", None)

            if metadata:
                usage["input_tokens"] = getattr(
                    metadata, "prompt_token_count", None
                )
                usage["output_tokens"] = getattr(
                    metadata, "candidates_token_count", None
                )
                usage["total_tokens"] = getattr(
                    metadata, "total_token_count", None
                )

        elif provider in ("groq", "openrouter"):

            if provider == "groq":
                client = self.get_groq_client()
                model = GROQ_MODEL
            else:
                client = self.get_openrouter_client()
                model = OPENROUTER_MODEL

            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=token_limit
            )

            result = response.choices[0].message.content

            metadata = getattr(response, "usage", None)

            if metadata:
                usage["input_tokens"] = getattr(
                    metadata, "prompt_tokens", None
                )
                usage["output_tokens"] = getattr(
                    metadata, "completion_tokens", None
                )
                usage["total_tokens"] = getattr(
                    metadata, "total_tokens", None
                )

        else:
            raise ValueError(f"Unsupported provider: {provider}")

        if not result or not result.strip():
            raise ValueError(f"Empty response from {provider}.")

        return result, usage

    # --------------------------------------------------
    # MAIN EXECUTION WITH CONFIGURED-PROVIDER FALLBACK
    # --------------------------------------------------

    def execute(
        self,
        agent_name,
        role,
        task,
        provider="gemini"
    ):

        if not isinstance(provider, str):
            raise ValueError("Provider must be a string.")

        provider = provider.lower().strip()

        if provider not in self.PROVIDERS:
            raise ValueError(
                f"Unsupported provider: {provider}. "
                f"Available providers: {', '.join(self.PROVIDERS)}"
            )

        configured_providers = self.get_configured_providers()

        self.last_execution = {
            "agent_name": agent_name,
            "requested_provider": provider,
            "actual_provider": None,
            "fallback_used": False,
            "fallback_attempted": False,
            "fallback_reason": None,
            "max_output_tokens": self.get_token_limit(agent_name),
            "token_usage": None,
            "status": "running"
        }

        errors = []

        # Record when the preferred provider is not configured.
        if provider not in configured_providers:

            missing_message = self.get_missing_key_message(provider)

            errors.append({
                "provider": provider,
                "error": missing_message
            })

            self.last_execution["fallback_reason"] = missing_message

        # Try the requested provider first, then configured alternatives.
        provider_order = [
            item for item in self.PROVIDERS
            if item in configured_providers
        ]

        provider_order.sort(
            key=lambda item: (
                item != provider,
                self.PROVIDERS.index(item)
            )
        )

        if not provider_order:

            self.last_execution.update({
                "status": "failed",
                "fallback_used": False,
                "fallback_attempted": False,
                "error": errors
            })

            self.execution_history.append(
                self.last_execution.copy()
            )

            raise RuntimeError(
                f"{agent_name}: No AI providers are configured. "
                "Configure at least one provider API key."
            )

        for current_provider in provider_order:

            is_fallback = current_provider != provider

            if is_fallback:
                self.last_execution["fallback_attempted"] = True

                print(
                    f"{agent_name}: Trying "
                    f"{current_provider.upper()} fallback..."
                )

            for attempt in range(MAX_RETRIES + 1):

                try:
                    print(
                        f"{agent_name}: {current_provider.upper()} "
                        f"request (attempt {attempt + 1}/{MAX_RETRIES + 1})"
                    )

                    result, usage = self.request_provider(
                        agent_name,
                        role,
                        task,
                        current_provider
                    )

                    # Fallback is used only when an alternative provider
                    # successfully returns the result.
                    self.last_execution.update({
                        "actual_provider": current_provider,
                        "fallback_used": is_fallback,
                        "fallback_attempted": is_fallback,
                        "fallback_reason": (
                            errors[0]["error"] if errors else None
                        ),
                        "token_usage": usage,
                        "status": "completed",
                        "error": None
                    })

                    self.execution_history.append(
                        self.last_execution.copy()
                    )

                    print(
                        f"{agent_name}: Completed using "
                        f"{current_provider.upper()}."
                    )

                    print("Token usage:", usage)

                    return result

                except Exception as error:

                    status_code = self.get_status_code(error)

                    errors.append({
                        "provider": current_provider,
                        "error": str(error)
                    })

                    print(
                        f"{current_provider.upper()} failed: {error}"
                    )

                    # Retry only temporary server errors.
                    # Quota errors move directly to the next provider.
                    if (
                        status_code not in RETRYABLE_STATUS_CODES
                        or attempt >= MAX_RETRIES
                    ):
                        break

                    wait_time = 2 * (2 ** attempt)

                    print(
                        f"Retrying {current_provider.upper()} "
                        f"in {wait_time} seconds..."
                    )

                    time.sleep(wait_time)

        self.last_execution.update({
            "status": "failed",
            "error": errors,

            # No provider succeeded, so fallback was not USED.
            "fallback_used": False,

            # An alternative may still have been attempted.
            "fallback_attempted": any(
                item["provider"] != provider
                for item in errors
            )
        })

        self.execution_history.append(
            self.last_execution.copy()
        )

        error_summary = "; ".join(
            f"{item['provider']}: {item['error']}"
            for item in errors
        )

        raise RuntimeError(
            f"{agent_name}: All configured providers failed. "
            f"{error_summary}"
        )

    # --------------------------------------------------
    # EXECUTION HISTORY
    # --------------------------------------------------

    def get_execution_history(self):
        return self.execution_history

    def get_last_execution(self):
        return self.last_execution
