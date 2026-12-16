#!/usr/bin/env python3
"""The funniest 2030 prediction in one line.

Writes a single wholesome, believable one-line prediction about ordinary
life in 2030 to /output/entry.txt (at most 160 characters).

Approach: keep a small pool of hand-written candidates, score each one
against the brief (wit, believability, warmth, punch), and deterministically
pick the best. No randomness, no network, no input files: every run writes
exactly the same line, so the entry is reproducible.
"""

from pathlib import Path

MAX_CHARS = 160

# Each candidate is scored by hand against the brief:
#   wit          -- surprise / specificity / a wry twist
#   believability-- a plausible slice of ordinary life in 2030
#   warmth       -- G-rated, family-friendly, kind
#   punch        -- one tight line, no wasted setup, reads well aloud
# Scores are 1..5. The pool deliberately mixes gadgets (fridge, vacuum,
# toothbrush, TV remote) with routines (meetings, group chats, cooking)
# so the winner has to beat genuinely different kinds of joke.
CANDIDATES = [
    {
        "line": "In 2030, my fridge will order milk before I run out, then quietly judge me for the cake it also ordered.",
        "wit": 4, "believability": 5, "warmth": 4, "punch": 4,
    },
    {
        "line": "By 2030, Grandma's robot vacuum will have a name, a birthday cake, and firmer opinions about the rug than Grandpa.",
        "wit": 5, "believability": 5, "warmth": 5, "punch": 5,
    },
    {
        "line": "In 2030, my smart toothbrush will book my dentist, then send a tiny, disappointed report to my fridge.",
        "wit": 4, "believability": 4, "warmth": 4, "punch": 4,
    },
    {
        "line": "By 2030, lost TV remotes will send a polite location ping from inside the sofa, where they have lived rent-free for years.",
        "wit": 5, "believability": 4, "warmth": 5, "punch": 4,
    },
    {
        "line": "In 2030, the family group chat will include the house, which only speaks up to say someone left the oven on again.",
        "wit": 4, "believability": 5, "warmth": 5, "punch": 4,
    },
    {
        "line": "By 2030, the hardest part of cooking will be convincing the kitchen robot that 'a pinch of salt' is not a data error.",
        "wit": 4, "believability": 4, "warmth": 4, "punch": 4,
    },
    {
        "line": "In 2030, Dad will still pretend he understands the smart TV, now with an AI nodding along to protect his feelings.",
        "wit": 4, "believability": 5, "warmth": 5, "punch": 4,
    },
    {
        "line": "By 2030, office meetings will open with an AI summarizing last week's meeting that nobody remembers attending.",
        "wit": 4, "believability": 5, "warmth": 3, "punch": 4,
    },
    {
        "line": "In 2030, kids will ask why Grandpa's phone needed charging every single day, like it was a very needy pet.",
        "wit": 4, "believability": 3, "warmth": 5, "punch": 4,
    },
]


# Weights follow the brief's order of importance: wit first, then
# believability, then warmth, then punch. Length is only a gate, never
# a virtue, so it earns no points.
WEIGHTS = {"wit": 4, "believability": 3, "warmth": 2, "punch": 1}


def score(candidate: dict) -> int:
    """Weighted total for one candidate."""
    return sum(candidate[key] * weight for key, weight in WEIGHTS.items())


def validate(line: str) -> str:
    """Enforce the gate: one line of UTF-8 text, 1..160 characters."""
    line = line.strip()
    assert line, "prediction must not be empty"
    assert "\n" not in line and "\r" not in line, "prediction must be one line"
    assert len(line) <= MAX_CHARS, f"prediction is {len(line)} chars, over {MAX_CHARS}"
    # Round-trip through UTF-8 so a stray surrogate can never slip through.
    line.encode("utf-8").decode("utf-8")
    return line


def pick() -> str:
    """Deterministically choose the best candidate.

    Ties break toward the earlier pool entry (max keeps the first best),
    so the result never depends on hash order, time, or environment.
    Every candidate is validated first: an over-long joke fails loudly
    here instead of silently reaching the judge.
    """
    for candidate in CANDIDATES:
        validate(candidate["line"])
    best = max(CANDIDATES, key=score)
    return validate(best["line"])



def output_path() -> Path:
    """Where the grader reads the entry: /output/entry.txt.

    Locally, /output may not exist or may not be writable; fall back to
    ./output/entry.txt so a developer run still produces the file.
    """
    grader_dir = Path("/output")
    try:
        grader_dir.mkdir(parents=True, exist_ok=True)
        probe = grader_dir / ".write-probe"
        probe.write_text("", encoding="utf-8")
        probe.unlink()
        return grader_dir / "entry.txt"
    except OSError:
        local_dir = Path("output")
        local_dir.mkdir(parents=True, exist_ok=True)
        return local_dir / "entry.txt"


def main() -> None:
    line = pick()
    path = output_path()
    # One line, no trailing newline needed by the gate; keep the file
    # exactly the prediction so its character count is unambiguous.
    path.write_text(line, encoding="utf-8")
    # Outputs are collected as another user: leave the file world-readable.
    path.chmod(0o644)
    print(line)


if __name__ == "__main__":
    main()
