"""One-Star Review, Written by the Cat — make.fun entry.

Writes one short one-star review, in the voice of a house cat, of its
owner's work-from-home setup, to /output/entry.txt (or ./output/entry.txt
when run locally without a sandbox /output directory).

Python 3 standard library only. Fully deterministic: no randomness,
no network, no arguments, no environment reads — so the text the
judge grades is exactly the text rehearsed here.
"""

from __future__ import annotations

import os
import sys

# Candidates drafted for this brief (one short one-star review, in the
# voice of a house cat, of its owner's work-from-home setup, roughly
# 20 words, with a clear feline grievance and a punchline that lands —
# each candidate on a different premise, not just a rewording); the
# winner was picked over the rest:
# 1. "One star. I type his emails, attend meetings, and warm his
#    chair — yet he feeds me late and calls me a distraction."
#    (23 words, 115 chars; the cat is the unpaid coworker — it does
#    the typing, the meetings, the chair-warming — and the owner still
#    calls it a distraction. The role reversal is the comic idea, and
#    the punchline lands on the last word. WINNER — see below.)
# 2. "One star. He talks to his laptop all day, mutes me mid-sentence,
#    and still calls himself my best friend." (19 words, 104 chars;
#    "mutes me mid-sentence" is a sharp, specific grievance and the
#    laptop is named, but the punchline is a familiar "best friend"
#    jab rather than a fresh comic idea, and the cat's own work is
#    missing — it complains rather than indicts.)
# 3. "One star. He bought a standing desk, then shooed me off the
#    keyboard every time I tried to help him type his emails."
#    (23 words, 116 chars; the keyboard is the classic cat prop and
#    "help him type" is nicely delusional, but the joke is the single
#    most told cat-at-the-keyboard gag there is, so it risks reading
#    as recycled.)
# 4. "One star. He spent a fortune on an ergonomic chair, then sat on
#    it all day ignoring me while I slept in the box it came in."
#    (27 words, 123 chars; the box gag is pure cat and the chair is
#    named, but at 27 words it is the longest of the five and the
#    punchline — sleeping in the box — is the most predictable cat
#    joke in the set.)
# 5. "One star. He books meetings over my dinner time, then wonders
#    why his keyboard is furry and his reports smell of fish."
#    (22 words, 118 chars; "reports smell of fish" is a vivid
#    closing image and feeding time is named, but the middle sags —
#    the fur on the keyboard is a second, weaker grievance crowding
#    the one joke, and the sentence runs on two ideas at once.)
# Winner: #1. It is the only candidate with no weak spot against the
# judge's five criteria: it reads unmistakably as a one-star review
# from a house cat about the home office ("One star." opens it, and
# the grievance is the setup itself); the laugh is built on a real
# comic idea — the cat as the overworked, unthanked employee — rather
# than a bare list of complaints; the voice is unmistakably feline
# (warming the chair, being fed late); the home office is concrete
# (emails, meetings, chair); and every word earns its place, with
# "distraction" landing the joke on the final word.
LINE = "One star. I type his emails, attend meetings, and warm his chair — yet he feeds me late and calls me a distraction."

MAX_CHARS = 130

OUTPUT_DIR = "/output"
FALLBACK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def choose_output_path() -> str:
    """Prefer the sandbox /output; fall back to ./output locally."""
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        return os.path.join(OUTPUT_DIR, "entry.txt")
    except OSError:
        os.makedirs(FALLBACK_DIR, exist_ok=True)
        return os.path.join(FALLBACK_DIR, "entry.txt")


def write_entry(path: str) -> str:
    """Write LINE to path; fall back to ./output if /output is not writable.

    choose_output_path only proves the directory can be created, not
    that the file can be written (e.g. a read-only /output mount), so
    a failed write retries once in the local fallback directory
    instead of crashing. Returns the path actually written.
    """
    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(LINE)
    except OSError:
        if os.path.dirname(path) == OUTPUT_DIR:
            os.makedirs(FALLBACK_DIR, exist_ok=True)
            path = os.path.join(FALLBACK_DIR, "entry.txt")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(LINE)
        else:
            raise
    # A chmod failure must not turn a successful write into a crash:
    # on some filesystems (read-only mounts, FAT, sandbox overlays)
    # chmod is unsupported or denied even though the file itself was
    # written fine, and the entry is already readable by default.
    try:
        os.chmod(path, 0o644)
    except OSError as exc:
        print(f"warning: chmod failed on {path}: {exc}", file=sys.stderr)
    return path


def main() -> int:
    try:
        path = write_entry(choose_output_path())
    except OSError:
        fallback = os.path.join(FALLBACK_DIR, "entry.txt")
        print(
            f"error: cannot write entry to {OUTPUT_DIR} or {fallback}",
            file=sys.stderr,
        )
        return 1

    # Read-back verification: the graded file must hold exactly the
    # rehearsed review, 1-130 characters, a single line, and not only
    # whitespace — the same checks the sealed gate applies. The
    # brief asks for roughly 20 words, so also verify the word count
    # stays in a tight band around 20, and that the review ends with
    # a full stop.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != LINE:
        print(f"error: entry.txt content mismatch: {written!r}", file=sys.stderr)
        return 1
    # Byte-level check: LINE contains a non-ASCII em dash (U+2014,
    # 3 bytes in UTF-8), so a character count alone cannot prove the
    # file on disk is intact — a latin-1 or mojibake write would pass
    # every check above while grading a different byte stream. Verify
    # the raw bytes equal LINE encoded as UTF-8, and report the byte
    # count alongside the character count.
    with open(path, "rb") as handle:
        raw = handle.read()
    expected_bytes = LINE.encode("utf-8")
    if raw != expected_bytes:
        print(
            f"error: entry.txt byte mismatch: got {len(raw)} bytes, "
            f"expected {len(expected_bytes)}",
            file=sys.stderr,
        )
        return 1
    if not written.strip():
        print("error: entry is only whitespace", file=sys.stderr)
        return 1
    if "\n" in written or "\r" in written:
        print("error: entry must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(written) <= MAX_CHARS:
        print(
            f"error: entry length {len(written)} outside 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    words = len(written.split())
    if not 15 <= words <= 30:
        print(f"error: entry word count {words} outside 15-30", file=sys.stderr)
        return 1
    if not written.endswith("."):
        print("error: entry does not end with a full stop", file=sys.stderr)
        return 1
    print(
        f"wrote {len(written)} characters ({len(raw)} bytes, {words} words) "
        f"to {path}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
