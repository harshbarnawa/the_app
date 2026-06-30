"""Lesson 1.1: Direct OpenRouter API call using urllib.request.

Sends a single user message to the OpenRouter chat completions
endpoint and prints the assistant's response.

Usage:
  - Ensure `OPENROUTER_API_KEY` is set in the environment or in a .env file.
  - Run: `python sprint_1/lesson_1_1_first_call.py` and enter a prompt.
  - Or: `python sprint_1/lesson_1_1_first_call.py "Tell me a joke"`
"""
import os
import sys
import json
import urllib.request
import urllib.error

try:
    # Optional: load from a local .env if python-dotenv is installed
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "poolside/laguna-m.1:free"


def openrouter_chat(prompt, api_key=None, model=DEFAULT_MODEL, timeout=30):
    """Send `prompt` to OpenRouter and return the assistant text.

    Raises RuntimeError if the API key is missing or on HTTP errors.
    """
    if api_key is None:
        api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY environment variable is not set")

    payload = {"model": model, "messages": [{"role": "user", "content": prompt}]}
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
        # Include body for easier debugging
        body = e.read().decode("utf-8") if hasattr(e, "read") else ""
        raise RuntimeError(f"HTTPError: {e.code} {e.reason} - {body}")

    # Best-effort extraction of assistant text from common response shapes
    content = None
    choices = resp_json.get("choices") if isinstance(resp_json, dict) else None
    if choices and isinstance(choices, list) and len(choices) > 0:
        first = choices[0]
        message = first.get("message") if isinstance(first, dict) else None
        if isinstance(message, dict):
            content = message.get("content")
        else:
            # fallback if API returns a raw text field
            content = first.get("text") if isinstance(first, dict) else None

    # Fallback to stringify whole response if no content found
    if content is None:
        content = json.dumps(resp_json, indent=2)

    return content


if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_prompt = " ".join(sys.argv[1:])
    else:
        user_prompt = input("Enter prompt: ")

    try:
        reply = openrouter_chat(user_prompt)
        print("\nModel response:\n")
        print(reply)
    except Exception as err:
        print("Error:", err)
