import json
from anthropic import Anthropic, APIError

_client = None


def get_client(api_key: str) -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=api_key)
    return _client


def call_claude(system_prompt: str, user_message: str, api_key: str) -> dict:
    client = get_client(api_key)
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )

    text = response.content[0].text.strip()

    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        text = text.rsplit("```", 1)[0].strip()

    return json.loads(text)
