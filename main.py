"""Write one office-life joke to ``entry.txt`` for make.fun.

The entry is a single line of 1-200 characters about office life, meant to
be read aloud in one breath. The joke: a boss admits a meeting could have
been an email, then books a follow-up meeting to discuss why it was not an
email. Everybody in an office has lived that sentence; the punchline is the
boss solving the problem by repeating it.

Before anything is written, the text is checked against the competition
gate (UTF-8, 1-200 characters, one line, no invisible or control
characters). Publishing is atomic: a staging file is created inside the
output directory, fsynced, chmodded 0644, renamed over ``entry.txt`` with
``os.replace``, and verified by a read-back of the exact bytes.

Run it with::

    MAKEFUN_OUTPUT_DIR=/output python3 main.py
"""

import os
import stat
import sys
import unicodedata

ENTRY_TEXT = (
    "My boss said 'this meeting could have been an email', then scheduled "
    "a follow-up meeting to discuss why it wasn't an email."
)

MIN_CHARS = 1
MAX_CHARS = 200
ENTRY_NAME = "entry.txt"


def _scan_for_bom_or_c1(text):
    """Return a reason if *text* holds a BOM or a C1 control character."""
    if "\ufeff" in text:
        return "BOM (U+FEFF) is not allowed"
    for char in text:
        code = ord(char)
        if 0x80 <= code <= 0x9F:
            return "C1 control character U+%04X is not allowed" % code
    return None


def _scan_for_separators_or_surrogates(text):
    """Return a reason if *text* holds a separator or a surrogate."""
    for char in text:
        code = ord(char)
        if code in (0x2028, 0x2029):
            return "line/paragraph separator U+%04X is not allowed" % code
        if 0xD800 <= code <= 0xDFFF:
            return "surrogate U+%04X is not allowed" % code
    return None


def _scan_control_categories(text):
    """Return a reason if *text* holds a Cc control character."""
    for char in text:
        if unicodedata.category(char) == "Cc":
            return "control character U+%04X is not allowed" % ord(char)
    return None


def _scan_invisible_format(text):
    """Return a reason if *text* holds a format or separator character.

    This covers Cf format characters, Zl/Zp line and paragraph
    separators, Cs surrogates, and Zs spaces other than the ordinary
    ASCII space -- a non-breaking space looks identical but is not one.
    """
    for char in text:
        category = unicodedata.category(char)
        if category in ("Cf", "Zl", "Zp", "Cs"):
            return "invisible character U+%04X is not allowed" % ord(char)
        if category == "Zs" and char != " ":
            return "non-breaking space U+%04X is not allowed" % ord(char)
    return None


def _first_character_problem(text):
    """Return the first character-rule violation in *text*, or None."""
    scanners = (
        _scan_for_bom_or_c1,
        _scan_for_separators_or_surrogates,
        _scan_control_categories,
        _scan_invisible_format,
    )
    for scan in scanners:
        problem = scan(text)
        if problem is not None:
            return problem
    return None


def _first_shape_problem(text):
    """Return the first gate-shape violation in *text*, or None."""
    if not text or not text.strip():
        return "entry is empty or whitespace-only"
    if text != text.strip():
        return "entry has leading or trailing whitespace"
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
        return "entry is %d characters, outside the %d-%d gate" % (
            len(text),
            MIN_CHARS,
            MAX_CHARS,
        )
    if "\n" in text or "\r" in text:
        return "entry must be a single line"
    return None


def check_entry_text(text):
    """Raise ValueError unless *text* passes every gate rule."""
    problem = _first_shape_problem(text)
    if problem is not None:
        raise ValueError(problem)
    problem = _first_character_problem(text)
    if problem is not None:
        raise ValueError(problem)


def resolve_output_directory():
    """Return the output directory from the environment, default /output."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    path = os.path.abspath(raw.strip() or "/output")
    if path == os.path.abspath(os.sep):
        raise ValueError("refusing to use the filesystem root as output dir")
    if os.path.exists(path) and not os.path.isdir(path):
        raise ValueError("output path %r is a file, not a directory" % path)
    return path


def clear_output_files(path):
    """Delete every plain file inside *path*; never *path* itself.

    Subdirectories are left alone: the grader may mount other content
    beside our file, and removing a directory we do not own (or cannot
    empty as the grader's user) must not fail the run.
    """
    os.makedirs(path, exist_ok=True)
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.isdir(target) and not os.path.islink(target):
            continue
        os.unlink(target)


def _write_all(fd, data):
    """Write every byte of *data* to file descriptor *fd*."""
    view = memoryview(data)
    while view:
        written = os.write(fd, view)
        if written == 0:
            raise OSError("short write while publishing entry")
        view = view[written:]


def _fsync_directory_best_effort(path):
    """Best-effort fsync of *path* so the rename is durable."""
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def _stage_payload(payload, output_dir):
    """Write *payload* to a fresh staging file inside *output_dir*."""
    staging = os.path.join(output_dir, ".entry-%d.tmp" % os.getpid())
    if os.path.lexists(staging):
        os.unlink(staging)
    fd = os.open(staging, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        _write_all(fd, payload)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.chmod(staging, 0o644)
    return staging


def _list_stray_files(output_dir):
    """Return plain files in *output_dir* other than entry.txt.

    Subdirectories are not stray: the grader may mount other content
    beside our file.
    """
    stray = []
    for name in os.listdir(output_dir):
        if name == ENTRY_NAME:
            continue
        target = os.path.join(output_dir, name)
        if os.path.isdir(target) and not os.path.islink(target):
            continue
        stray.append(name)
    return stray


def _check_published_file(destination, payload, output_dir):
    """Check the published file: exact bytes, mode 0644, no stray files."""
    with open(destination, "rb") as handle:
        written = handle.read()
    if written != payload:
        raise OSError("read-back mismatch after publishing entry")
    mode = stat.S_IMODE(os.stat(destination).st_mode)
    if mode != 0o644:
        raise OSError("entry.txt mode is %o, expected 0644" % mode)
    if _list_stray_files(output_dir):
        raise OSError("output directory holds files other than entry.txt")


def publish_entry_atomically(text, output_dir):
    """Atomically publish *text* as entry.txt inside *output_dir*.

    The rename is the atomic step: readers see the old file or the new
    one, never a half-written staging file.
    """
    check_entry_text(text)
    clear_output_files(output_dir)
    payload = text.encode("utf-8")
    staging = _stage_payload(payload, output_dir)
    destination = os.path.join(output_dir, ENTRY_NAME)
    os.replace(staging, destination)
    _fsync_directory_best_effort(output_dir)
    _check_published_file(destination, payload, output_dir)
    return destination


def main():
    """Validate the joke and publish it; return the process exit code."""
    output_dir = resolve_output_directory()
    destination = publish_entry_atomically(ENTRY_TEXT, output_dir)
    print("wrote %s (%d characters)" % (destination, len(ENTRY_TEXT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
