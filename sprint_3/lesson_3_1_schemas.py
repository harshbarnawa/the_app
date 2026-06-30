"""Lesson 3.1: Tool schema definitions for OpenRouter function calling.

Declares the ``TOOLS`` list conforming to OpenRouter's tool-calling
schema format.  Each entry describes a function the model may request
the caller to execute on its behalf.

Usage:
  - Import ``TOOLS`` in agent files to declare capabilities.
"""
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for current information on a given topic. Returns a list of relevant snippets, titles, and URLs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query string, e.g. 'latest AI news 2026'",
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Number of search results to return (default 3)",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the contents of a file from the output directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Relative or absolute path to the file to read",
                    },
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write a string of content to a file inside the output directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Destination path for the file (will be resolved inside output/)",
                    },
                    "content": {
                        "type": "string",
                        "description": "Text content to write to the file",
                    },
                },
                "required": ["file_path", "content"],
            },
        },
    },
]
