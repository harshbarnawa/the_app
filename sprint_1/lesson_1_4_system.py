"""Lesson 1.4: Interactive chat with system instructions.

Extends Lesson 1.3 by prepending a ``system`` message at index 0
of the messages list so the model follows a fixed persona and
behavioural constraints throughout the conversation.
Type ``exit`` or ``quit`` to stop.

Usage:
  - Ensure ``OPENROUTER_API_KEY`` is set in the environment or .env.
  - Run: ``python sprint_1/lesson_1_4_system.py``
"""
import os
import json
import urllib.request
import urllib.error

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "poolside/laguna-m.1:free"

SYSTEM_PROMPT = (
    "You are a helpful, concise AI assistant for the TopicToWeb publishing system. "
    "Answer questions clearly and stay on topic. "
    "When given instructions about research, writing, design, or development tasks, "
    "follow them precisely."
)


def openrouter_chat(messages, api_key=None, model=DEFAULT_MODEL, timeout=30):
    """Send the full ``messages`` list to OpenRouter and return the assistant text."""
    if api_key is None:
        api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY environment variable is not set")

    payload = {"model": model, "messages": messages}
    data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        API_URL,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            resp_json = json.loads(raw)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8") if hasattr(e, "read") else ""
        raise RuntimeError(f"HTTPError: {e.code} {e.reason} - {body}")

    content = None
    choices = resp_json.get("choices") if isinstance(resp_json, dict) else None
    if choices and isinstance(choices, list) and len(choices) > 0:
        first = choices[0]
        message = first.get("message") if isinstance(first, dict) else None
        if isinstance(message, dict):
            content = message.get("content")
        else:
            content = first.get("text") if isinstance(first, dict) else None

    if content is None:
        content = json.dumps(resp_json, indent=2)

    return content


if __name__ == "__main__":
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("Interactive Chat with System Prompt (type 'exit' or 'quit' to stop)\n")
    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        stripped = user_input.strip()
        if stripped.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        if not stripped:
            continue

        messages.append({"role": "user", "content": stripped})

        try:
            reply = openrouter_chat(messages)
            messages.append({"role": "assistant", "content": reply})
            print(f"\nModel:\n{reply}\n")
        except Exception as err:
            print(f"\nError: {err}\n")
