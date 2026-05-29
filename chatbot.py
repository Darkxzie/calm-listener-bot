import os

import requests


class OpenRouterError(Exception):
    pass


class CalmListenerBot:
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        if not self.api_key:
            raise OpenRouterError("OPENROUTER_API_KEY is required.")
        self.model = os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-r1-0528:free")
        self.base_prompt = (
            "You are a calm, compassionate emotional support chatbot. "
            "Respond like a reflective listener: warm, validating, grounded, and gentle. "
            "Ask thoughtful follow-up questions when helpful. "
            "You are not a licensed therapist and must not claim to be one."
        )
        self.crisis_prompt = (
            "You are in crisis support mode. "
            "The user may be in danger or talking about self-harm, suicide, or immediate harm. "
            "Respond clearly, directly, and urgently. Encourage immediate contact with local emergency services, "
            "a crisis hotline, or a trusted in-person person right now. Do not be casual. "
            "You are not a licensed therapist."
        )

    def _is_crisis(self, messages):
        joined = " ".join(message.get("content", "").lower() for message in messages if message.get("role") == "user")
        crisis_terms = [
            "hurt myself",
            "kill myself",
            "suicide",
            "self harm",
            "self-harm",
            "end my life",
            "want to die",
            "emergency",
        ]
        return any(term in joined for term in crisis_terms)

    def reply(self, messages):
        system_prompt = self.crisis_prompt if self._is_crisis(messages) else self.base_prompt
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system_prompt}, *messages],
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30,
        )
        if response.status_code != 200:
            raise OpenRouterError(f"OpenRouter request failed: {response.status_code} {response.text}")

        data = response.json()
        try:
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError):
            raise OpenRouterError("OpenRouter response was malformed.")
