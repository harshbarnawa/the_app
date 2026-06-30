"""Lesson 2.2: Safe file writer with path-traversal protection.

Writes content to disk only when the target path resolves
inside the ``output/`` directory, preventing directory
escape / path-traversal attacks.

Usage:
  - Run: ``python sprint_2/lesson_2_2_file_io.py``
"""
import os


def write_file(file_path, content, base_dir="output"):
    """Write ``content`` to ``file_path`` if it resolves inside ``base_dir``.

    Parameters
    ----------
    file_path : str
        Relative or absolute destination path.
    content : str
        Text content to write.
    base_dir : str, optional
        Allowed root directory (default ``"output"``).

    Returns
    -------
    str
        The absolute path of the written file.

    Raises
    ------
    ValueError
        If the resolved path is outside *base_dir* (path traversal).
    IOError
        If the file cannot be written.
    """
    resolved_base = os.path.abspath(base_dir)
    resolved_path = os.path.abspath(file_path)

    if not resolved_path.startswith(resolved_base + os.sep) and resolved_path != resolved_base:
        raise ValueError(
            f"Security violation: {resolved_path} is outside {resolved_base}"
        )

    os.makedirs(os.path.dirname(resolved_path), exist_ok=True)

    with open(resolved_path, "w", encoding="utf-8") as f:
        f.write(content)

    return resolved_path


if __name__ == "__main__":
    test_content = "<html><body><h1>Hello, world!</h1></body></html>"

    # Valid write
    try:
        path = write_file("output/essays/test_page.html", test_content)
        print(f"Written: {path}")
    except Exception as e:
        print(f"Error: {e}")

    # Invalid write (path traversal attempt)
    try:
        write_file("../etc/evil.html", test_content)
    except ValueError as e:
        print(f"Blocked (expected): {e}")
