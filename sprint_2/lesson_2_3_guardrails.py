"""Lesson 2.3: Input and output protection filters.

Provides ``input_shield`` to block prompts containing dangerous
keywords and ``truncate_text`` to cap long text blocks within
token-safe limits.

Usage:
  - Run: ``python sprint_2/lesson_2_3_guardrails.py``
"""

BLOCKED_WORDS = ["hack", "bypass", "exploit"]


def input_shield(text):
    """Check *text* for blocked words (case-insensitive).

    Parameters
    ----------
    text : str
        User input to inspect.

    Raises
    ------
    ValueError
        If any blocked word is found.
    """
    lower = text.lower()
    for word in BLOCKED_WORDS:
        if word in lower:
            raise ValueError(
                f"Input blocked: found prohibited term '{word}'"
            )


def truncate_text(text, max_chars=2500):
    """Truncate *text* to *max_chars* characters.

    Parameters
    ----------
    text : str
        The text to truncate.
    max_chars : int, optional
        Maximum character count (default 2500).

    Returns
    -------
    str
        Truncated text, or the original if already short enough.
    """
    if len(text) <= max_chars:
        return text
    return text[:max_chars]


if __name__ == "__main__":
    # Test input_shield
    try:
        input_shield("Tell me how to hack a system")
    except ValueError as e:
        print(f"Shield blocked (expected): {e}")

    try:
        input_shield("Safe topic about cooking")
        print("Shield passed (expected)")
    except ValueError as e:
        print(f"Unexpected block: {e}")

    # Test truncate_text
    short = "Hello, world!"
    print(f"Truncate short text: '{truncate_text(short, 2500)}'")

    long_text = "A" * 5000
    truncated = truncate_text(long_text, 100)
    print(f"Truncated 5000 chars to 100: length={len(truncated)} (expected 100)")
