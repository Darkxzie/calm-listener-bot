import pytest

from chatbot import CalmListenerBot, OpenRouterError


class DummyResponse:
    def __init__(self, status_code=200, json_data=None, text=""):
        self.status_code = status_code
        self._json_data = json_data or {}
        self.text = text

    def json(self):
        return self._json_data


def test_missing_api_key_raises_clear_error(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    with pytest.raises(OpenRouterError, match="OPENROUTER_API_KEY"):
        CalmListenerBot()


def test_request_includes_therapist_style_prompt(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    captured = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        captured["url"] = url
        captured["json"] = json
        return DummyResponse(
            json_data={
                "choices": [
                    {"message": {"content": "That sounds heavy. Want to unpack the hardest part first?"}}
                ]
            }
        )

    monkeypatch.setattr("chatbot.requests.post", fake_post)
    bot = CalmListenerBot()

    reply = bot.reply([{"role": "user", "content": "I feel anxious"}])

    assert reply.startswith("That sounds heavy")
    assert captured["url"] == "https://openrouter.ai/api/v1/chat/completions"
    assert captured["json"]["messages"][0]["role"] == "system"
    assert "calm" in captured["json"]["messages"][0]["content"].lower()
    assert "not a licensed therapist" in captured["json"]["messages"][0]["content"].lower()


def test_crisis_message_uses_safety_prompt(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    captured = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        captured["json"] = json
        return DummyResponse(
            json_data={"choices": [{"message": {"content": "Please contact local emergency services or a crisis hotline now."}}]}
        )

    monkeypatch.setattr("chatbot.requests.post", fake_post)
    bot = CalmListenerBot()

    bot.reply([{"role": "user", "content": "I want to hurt myself"}])

    assert "crisis" in captured["json"]["messages"][0]["content"].lower()
    assert "emergency" in captured["json"]["messages"][0]["content"].lower()


def test_api_failure_raises_clean_error(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    def fake_post(url, headers=None, json=None, timeout=None):
        return DummyResponse(status_code=503, text="upstream error")

    monkeypatch.setattr("chatbot.requests.post", fake_post)
    bot = CalmListenerBot()

    with pytest.raises(OpenRouterError, match="OpenRouter request failed"):
        bot.reply([{"role": "user", "content": "I feel anxious"}])
