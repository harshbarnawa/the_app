"""Lesson 3.2: Router parser for LLM tool-call responses.

Extracts ``tool_calls`` from an assistant message block, parses
the function name and JSON arguments, and dispatches execution
to the corresponding local utility function.

Usage:
  - Run: ``python sprint_3/lesson_3_2_tool_parsing.py``
"""
import json

from sprint_2.lesson_2_1_web_search import web_search
from sprint_2.lesson_2_2_file_io import write_file


def dispatch_tool_call(tool_call, api_key=None):
    """Execute a single tool call and return a ``{"role": "tool", ...}`` message.

    Parameters
    ----------
    tool_call : dict
        A tool call object from the LLM response containing at least
        ``id`` and ``function`` (with ``name`` and ``arguments``).
    api_key : str, optional
        API key forwarded to tools that need it (e.g. ``web_search``).

    Returns
    -------
    dict
        A tool-result message shaped for OpenRouter's conversation format:
        ``{"role": "tool", "tool_call_id": ..., "content": ...}``.
    """
    call_id = tool_call.get("id")
    func = tool_call.get("function", {})
    name = func.get("name", "")
    raw_args = func.get("arguments", "{}")

    try:
        args = json.loads(raw_args)
    except json.JSONDecodeError as e:
        return {
            "role": "tool",
            "tool_call_id": call_id,
            "content": f"Error parsing arguments JSON: {e}",
        }

    result = _route(name, args, api_key)

    return {
        "role": "tool",
        "tool_call_id": call_id,
        "content": result,
    }


def execute_tool_calls(message, api_key=None):
    """Extract and run all tool calls from *message*, returning a list of results.

    Parameters
    ----------
    message : dict
        The assistant message dict, which may contain a ``"tool_calls"`` key.
    api_key : str, optional
        Forwarded to tools that require authentication.

    Returns
    -------
    list[dict]
        A list of tool-result messages, or an empty list if no calls present.
    """
    tool_calls = message.get("tool_calls") if isinstance(message, dict) else None
    if not tool_calls:
        return []

    return [dispatch_tool_call(tc, api_key=api_key) for tc in tool_calls]


def _route(name, args, api_key=None):
    """Dispatch *name* to the correct local function with *args*."""
    if name == "web_search":
        return web_search(
            query=args.get("query", ""),
            max_results=args.get("max_results", 3),
            api_key=api_key,
        )
    elif name == "read_file":
        file_path = args.get("file_path", "")
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {e}"
    elif name == "write_file":
        try:
            path = write_file(
                file_path=args.get("file_path", ""),
                content=args.get("content", ""),
            )
            return f"Successfully written to {path}"
        except Exception as e:
            return f"Error writing file: {e}"
    else:
        return f"Unknown tool: {name}"


if __name__ == "__main__":
    # Simulate a tool-call message from the LLM for web_search
    fake_message = {
        "tool_calls": [
            {
                "id": "call_1",
                "function": {
                    "name": "web_search",
                    "arguments": json.dumps(
                        {"query": "Python programming language", "max_results": 2}
                    ),
                },
            },
        ],
    }

    results = execute_tool_calls(fake_message)
    for r in results:
        print(f"Tool call result:\n{r['content']}\n")

    # Simulate write_file
    fake_message_write = {
        "tool_calls": [
            {
                "id": "call_2",
                "function": {
                    "name": "write_file",
                    "arguments": json.dumps(
                        {
                            "file_path": "output/essays/test_tool.html",
                            "content": "<html><body><h1>Tool test</h1></body></html>",
                        }
                    ),
                },
            },
        ],
    }

    results = execute_tool_calls(fake_message_write)
    for r in results:
        print(f"Tool call result:\n{r['content']}")
