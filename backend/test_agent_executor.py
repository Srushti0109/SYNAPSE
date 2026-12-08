
import pytest

from agent_collaboration.agent_executor import AgentExecutor


def make_executor(monkeypatch, gemini="", groq="", openrouter=""):
    monkeypatch.setenv("GEMINI_API_KEY", gemini)
    monkeypatch.setenv("GROQ_API_KEY", groq)
    monkeypatch.setenv("OPENROUTER_API_KEY", openrouter)

    return AgentExecutor()


def test_only_configured_providers_are_available(monkeypatch):
    executor = make_executor(
        monkeypatch,
        gemini="fake-gemini-key",
        groq="",
        openrouter="fake-openrouter-key"
    )

    assert executor.get_configured_providers() == [
        "gemini",
        "openrouter"
    ]


def test_unconfigured_requested_provider_uses_configured_fallback(monkeypatch):
    executor = make_executor(
        monkeypatch,
        gemini="",
        groq="fake-groq-key",
        openrouter=""
    )

    monkeypatch.setattr(
        executor,
        "request_provider",
        lambda agent, role, task, provider: (
            "Groq test response",
            {
                "input_tokens": 10,
                "output_tokens": 20,
                "total_tokens": 30
            }
        )
    )

    result = executor.execute(
        agent_name="Research Agent",
        role="Research",
        task="Test provider fallback",
        provider="gemini"
    )

    assert result == "Groq test response"

    history = executor.get_last_execution()

    assert history["requested_provider"] == "gemini"
    assert history["actual_provider"] == "groq"
    assert history["fallback_used"] is True
    assert history["status"] == "completed"


def test_fallback_used_is_false_when_all_providers_fail(monkeypatch):
    executor = make_executor(
        monkeypatch,
        gemini="fake-gemini-key",
        groq="fake-groq-key",
        openrouter=""
    )

    def failing_request(agent, role, task, provider):
        raise RuntimeError(f"{provider} simulated failure")

    monkeypatch.setattr(
        executor,
        "request_provider",
        failing_request
    )

    with pytest.raises(RuntimeError):
        executor.execute(
            agent_name="Research Agent",
            role="Research",
            task="Test failed providers",
            provider="gemini"
        )

    history = executor.get_last_execution()

    assert history["status"] == "failed"
    assert history["actual_provider"] is None
    assert history["fallback_used"] is False
    assert history["fallback_attempted"] is True


def test_no_configured_provider_fails_without_api_request(monkeypatch):
    executor = make_executor(monkeypatch)

    def unexpected_request(*args, **kwargs):
        pytest.fail("No provider request should be made.")

    monkeypatch.setattr(
        executor,
        "request_provider",
        unexpected_request
    )

    with pytest.raises(RuntimeError, match="No AI providers are configured"):
        executor.execute(
            agent_name="Research Agent",
            role="Research",
            task="Test missing API keys",
            provider="gemini"
        )

    assert executor.get_last_execution()["status"] == "failed"


def test_successful_primary_provider_does_not_use_fallback(monkeypatch):
    executor = make_executor(
        monkeypatch,
        gemini="fake-gemini-key",
        groq="fake-groq-key"
    )

    monkeypatch.setattr(
        executor,
        "request_provider",
        lambda agent, role, task, provider: (
            "Gemini test response",
            {
                "input_tokens": 5,
                "output_tokens": 10,
                "total_tokens": 15
            }
        )
    )

    result = executor.execute(
        agent_name="Research Agent",
        role="Research",
        task="Test primary provider",
        provider="gemini"
    )

    assert result == "Gemini test response"

    history = executor.get_last_execution()

    assert history["actual_provider"] == "gemini"
    assert history["fallback_used"] is False
    assert history["fallback_attempted"] is False
    assert history["status"] == "completed"
