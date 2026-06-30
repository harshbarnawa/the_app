"""Lesson 2.1: Web search utility using the Tavily API.

Retrieves live web results for a given query and returns a
structured text summary of titles, snippets, and URLs.

Usage:
  - Ensure ``TAVILY_API_KEY`` is set in the environment or .env.
  - Run: ``python sprint_2/lesson_2_1_web_search.py``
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

TAVILY_API_URL = "https://api.tavily.com/search"


def web_search(query, max_results=3, api_key=None):
    """Search the web via Tavily and return a formatted summary string.

    Parameters
    ----------
    query : str
        The search query.
    max_results : int, optional
        Number of results to return (default 3).
    api_key : str, optional
        Tavily API key. Falls back to ``TAVILY_API_KEY`` env var.

    Returns
    -------
    str
        A structured text summary with titles, snippets, and URLs.

    Raises
    ------
    RuntimeError
        If the API key is missing or the request fails.
    """
    if api_key is None:
        api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise RuntimeError("TAVILY_API_KEY environment variable is not set")

    payload = json.dumps({
        "api_key": api_key,
        "query": query,
        "max_results": max_results,
    }).encode("utf-8")

    req = urllib.request.Request(
        TAVILY_API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8") if hasattr(e, "read") else ""
        raise RuntimeError(f"Tavily HTTPError: {e.code} {e.reason} - {body}")
    except Exception as e:
        raise RuntimeError(f"Tavily request failed: {e}")

    results = data.get("results", [])
    if not results:
        return f"No search results found for '{query}'."

    lines = [f"Search results for: {query}\n"]
    for i, r in enumerate(results, 1):
        title = r.get("title", "No title")
        snippet = r.get("content", "No snippet")
        url = r.get("url", "No URL")
        lines.append(f"{i}. {title}")
        lines.append(f"   {snippet}")
        lines.append(f"   URL: {url}\n")

    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("Enter search query: ")
    try:
        result = web_search(query)
        print(result)
    except Exception as err:
        print("Error:", err)
