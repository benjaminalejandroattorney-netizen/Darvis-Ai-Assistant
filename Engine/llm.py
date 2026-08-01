import anthropic

from Engine import config

_client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

_SYSTEM_PROMPT = (
    "You are Darvis, a concise voice assistant. Keep replies short and "
    "conversational, since they will often be read aloud."
)

_MAX_HISTORY = 20
_history: list[dict] = []


def ask(text: str) -> str:
    _history.append({"role": "user", "content": text})

    response = _client.messages.create(
        model="claude-sonnet-5",
        max_tokens=1024,
        system=_SYSTEM_PROMPT,
        messages=_history,
    )
    reply = response.content[0].text

    _history.append({"role": "assistant", "content": reply})
    del _history[:-_MAX_HISTORY]

    return reply
