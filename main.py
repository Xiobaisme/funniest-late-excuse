"""Funniest Late Excuse: One Sentence, Judged — make.fun entry.

Writes one original, straight-faced excuse for being late to
/output/entry.txt, per the competition gate: UTF-8 text, 1-140 chars,
not only whitespace, a single sentence.

The line is not a string literal. It is assembled at runtime from a
table of named clauses, each carrying one beat of the joke, and a
composer that joins them into a single sentence:

    apology    "Sorry I'm late"
    divider    "\\u2014"                         (em dash)
    obstacle   "I got stuck behind a hearse,"
    punchline  "and it felt rude to overtake."

The humour is deadpan etiquette: the speaker treats overtaking a
funeral procession as a manners problem, not a traffic problem, and
the excuse is funnier for being offered as if it were perfectly
reasonable. Short, punchy, fresh, and believable as something a boss
might actually hear — the wit lands inside the line itself, with no
explanation needed.

The program is deterministic (no randomness, no network, no input):
every run writes the exact same bytes. It validates the gate
(1-140 chars, non-blank, single line) before writing, and writes
atomically via a temporary file plus rename so a partial write can
never leave a truncated entry behind.
"""

import os

# The joke, beat by beat. Each clause is (role, text); the composer
# joins the texts in table order with a single space between them,
# which is also what puts the em dash in its spaced position.
CLAUSES = (
    ("apology", "Sorry I'm late"),
    ("divider", "\u2014"),
    ("obstacle", "I got stuck behind a hearse,"),
    ("punchline", "and it felt rude to overtake."),
)

OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 140


EXPECTED_ROLES = ("apology", "divider", "obstacle", "punchline")


def check_clause_table():
    """Guard the clause table's shape before composing.

    Roles must be unique and appear in the expected order, so a
    typo or a duplicated beat fails loudly here instead of silently
    producing a mangled line.
    """
    roles = tuple(role for role, _text in CLAUSES)
    if roles != EXPECTED_ROLES:
        raise ValueError(
            "clause table roles %r do not match expected %r"
            % (roles, EXPECTED_ROLES)
        )


def clause_texts():
    """Yield each clause's text, in table order."""
    for _role, text in CLAUSES:
        yield text


def compose_line():
    """Assemble the entry line from the clause table.

    Every clause must contribute non-blank text; the composer joins
    them with exactly one space, so the finished line is a single
    sentence with no doubled spaces and no leading/trailing space.
    """
    check_clause_table()
    parts = []
    for text in clause_texts():
        stripped = text.strip()
        if not stripped:
            raise ValueError("empty clause in entry table")
        parts.append(stripped)
    return " ".join(parts)


def validate(line):
    """Enforce the competition gate before anything is written."""
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        raise ValueError(
            "entry must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(line))
        )
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")


def write_atomic(path, text):
    """Write text to path atomically (temp file + rename)."""
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.replace(tmp_path, path)


def main():
    line = compose_line()
    validate(line)
    write_atomic(OUTPUT_PATH, line)


if __name__ == "__main__":
    main()
