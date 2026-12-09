"""Extra tests for Module 1 - testing edge cases beyond the locked tests."""

from types import SimpleNamespace

import pytest
from google import genai

import gemini_client
from gemini_client import call_gemini


class FakeClientEmptyResponse:
    """Fake client that returns an empty response (no text)."""

    calls = []

    def __init__(self, api_key=None, **kwargs):
        self.models = self

    def generate_content(self, model=None, contents=None, config=None, **kwargs):
        FakeClientEmptyResponse.calls.append({"model": model, "contents": contents, "config": config})
        # Response with no text attribute (or empty text)
        usage = SimpleNamespace(prompt_token_count=10, candidates_token_count=0, total_token_count=10)
        return SimpleNamespace(text="", usage_metadata=usage)


@pytest.fixture
def fake_empty_gemini(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setattr(genai, "Client", FakeClientEmptyResponse)
    FakeClientEmptyResponse.calls = []
    return FakeClientEmptyResponse


def test_empty_response_returns_empty_string(fake_empty_gemini):
    """When Gemini returns an empty response, reply should be empty string, not None or error."""
    result = call_gemini("Hello", "Be brief.")
    assert result["reply"] == "", "Empty response should return empty string ''"
    assert isinstance(result["reply"], str), "Reply must be a string, not None"
