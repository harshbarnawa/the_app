"""Lesson 2.4: JSON schema validator for Designer Agent output.

Parses a JSON string and enforces the exact schema required for
style blueprints.  Collects all missing keys into a single error
list and raises ``ValueError`` if validation fails.

Usage:
  - Run: ``python sprint_2/lesson_2_4_json_validation.py``
"""
import json

REQUIRED_TOP_KEYS = ["detected_sentiment", "theme", "layout_style"]
REQUIRED_THEME_KEYS = [
    "background_color",
    "primary_text",
    "accent_color",
    "font_family_heading",
    "font_family_body",
]


def validate_designer_json(raw_string):
    """Parse *raw_string* as JSON and validate against the designer schema.

    Parameters
    ----------
    raw_string : str
        A JSON string produced by the Designer Agent.

    Returns
    -------
    dict
        The parsed and validated dictionary.

    Raises
    ------
    ValueError
        If JSON is malformed or required keys are missing, with a
        message listing every missing key.
    """
    try:
        data = json.loads(raw_string)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}")

    if not isinstance(data, dict):
        raise ValueError("JSON root must be a dictionary")

    missing = []

    for key in REQUIRED_TOP_KEYS:
        if key not in data:
            missing.append(key)

    if "theme" in data and isinstance(data["theme"], dict):
        for key in REQUIRED_THEME_KEYS:
            if key not in data["theme"]:
                missing.append(f"theme.{key}")
    elif "theme" not in data:
        pass  # already reported above
    else:
        missing.append("theme (must be a dictionary)")

    if missing:
        raise ValueError(
            f"Missing required keys: {', '.join(missing)}"
        )

    return data


if __name__ == "__main__":
    valid_json = """{
        "detected_sentiment": "positive",
        "theme": {
            "background_color": "#1a1a2e",
            "primary_text": "#e0e0e0",
            "accent_color": "#e94560",
            "font_family_heading": "'Playfair Display', serif",
            "font_family_body": "'Inter', sans-serif"
        },
        "layout_style": "glassmorphic"
    }"""

    try:
        result = validate_designer_json(valid_json)
        print("Valid JSON passed:", json.dumps(result, indent=2))
    except ValueError as e:
        print(f"Unexpected error: {e}")

    # Test missing top-level key
    try:
        validate_designer_json('{"theme": {}, "layout_style": "card"}')
    except ValueError as e:
        print(f"\nMissing top key (expected): {e}")

    # Test missing nested keys
    try:
        validate_designer_json(
            '{"detected_sentiment": "neutral", "theme": {}, "layout_style": "card"}'
        )
    except ValueError as e:
        print(f"\nMissing nested keys (expected): {e}")

    # Test malformed JSON
    try:
        validate_designer_json("{bad json}")
    except ValueError as e:
        print(f"\nMalformed JSON (expected): {e}")
