"""Lesson 3.3: Single-agent autonomous tool-calling loop.

Sends a prompt to OpenRouter along with tool schemas (``TOOLS``).
If the model replies with text content the loop ends.  If it
requests a tool call, the tool is executed locally and the result
is fed back into the conversation for up to 5 reasoning iterations.

Usage:
  - Ensure ``OPENROUTER_API_KEY`` and ``TAVILY_API_KEY`` are set.
  - Run: ``python sprint_3/lesson_3_3_single_agent.py``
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

from sprint_3.lesson_3_1_schemas import TOOLS
from sprint_3.lesson_3_2_tool_parsing import execute_tool_calls

API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "poolside/laguna-m.1:free"
MAX_ITERATIONS = 5

SYSTEM_PROMPT = (
    "You are a helpful AI assistant with access to tools. "
    "Use the available tools to gather information and complete tasks. "
    "When you have enough information, provide a final answer."
)


def openrouter_chat(messages, api_key=None, model=DEFAULT_MODEL, timeout=30):
    """Send *messages* (with TOOLS) to OpenRouter and return the response message dict."""
    if api_key is None:
        api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY environment variable is not set")

    payload = {"model": model, "messages": messages, "tools": TOOLS}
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

    choices = resp_json.get("choices") if isinstance(resp_json, dict) else None
    if not choices or not isinstance(choices, list) or len(choices) == 0:
        raise RuntimeError("API returned no choices")

    message = choices[0].get("message", {})
    return message


def run_agent(user_prompt):
    """Run the tool-calling agent loop for *user_prompt*.

    Returns the final assistant message dict.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    tavily_key = os.getenv("TAVILY_API_KEY")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.append({"role": "user", "content": user_prompt})

    for iteration in range(1, MAX_ITERATIONS + 1):
        print(f"\n--- Iteration {iteration} ---")

        message = openrouter_chat(messages, api_key=api_key)
        messages.append(message)

        content = message.get("content", "")
        tool_calls = message.get("tool_calls")

        if tool_calls:
            print(f"Tool calls requested: {[t.get('function', {}).get('name') for t in tool_calls]}")
            tool_results = execute_tool_calls(message, api_key=tavily_key)
            messages.extend(tool_results)
        else:
            print("Text response received, ending loop.")
            return message

    print(f"Reached max iterations ({MAX_ITERATIONS}), returning last response.")
    return message


if __name__ == "__main__":
    print("Single-Agent Tool-Calling Loop\n")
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

        try:
            final = run_agent(stripped)
            text = final.get("content", "")
            if text:
                print(f"\nFinal response:\n{text}\n")
        except Exception as err:
            print(f"\nError: {err}\n")
