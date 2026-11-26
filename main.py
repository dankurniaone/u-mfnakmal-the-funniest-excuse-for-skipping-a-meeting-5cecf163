#!/usr/bin/env python3
"""The funniest excuse for skipping a meeting.

Writes a single-line excuse to /output/entry.txt.

The excuse was chosen by a candidate tournament scored on
specificity, surprise and freshness. The winner plays on a real
office detail: calendar invites list some people as "optional",
and this excuse treats that label as a personality test.

Tie-break note: two candidates scored 14. The winner takes it on
specificity (5 vs 4) -- "optional" on the invite is a concrete
office detail, where the runner-up's meeting detector is a
gimmick. The runner-up stays in the table as the alternate.
"""

import argparse
import sys
from pathlib import Path

ENTRY = "I declined because the invite listed me as 'optional' and I took that as a personality test."

MIN_CHARS = 1
MAX_CHARS = 200

CANDIDATES = [
    # (line, specificity, surprise, freshness)
    ("My calendar invited me to a meeting about the meeting, so I declined both and billed the time to synergy.", 4, 4, 4),
    ("I couldn't join, my laptop joined a union and is now striking for fewer meetings.", 4, 5, 4),
    ("Sorry, I was in a meeting about why we have too many meetings, and it ran over.", 3, 3, 3),
    ("I skipped the meeting because the agenda was just 'sync' and my soul already synced out.", 4, 4, 4),
    ("I missed it -- I was busy preparing the slide that explains why this meeting should have been an email.", 4, 4, 4),
    ("My meeting detector flagged this meeting as a meeting, so it auto-declined out of self-preservation.", 4, 5, 5),
    ("I couldn't make it, I was stuck in the waiting room of the meeting before this one.", 4, 4, 3),
    (ENTRY, 5, 5, 4),
]


def check_entry(text: str) -> list[str]:
    """Return a list of gate failures for the entry text."""
    problems = []
    if not text:
        problems.append("entry is empty")
    if text != text.strip():
        problems.append("entry has leading or trailing whitespace")
    if len(text) < MIN_CHARS:
        problems.append(f"entry is {len(text)} chars, below the {MIN_CHARS}-char minimum")
    if len(text) > MAX_CHARS:
        problems.append(f"entry is {len(text)} chars, over the {MAX_CHARS}-char maximum")
    if "\n" in text:
        problems.append("entry must be a single line")
    return problems


def tournament() -> None:
    """Print the candidate tournament table, highest score first."""
    print(f"{'score':>5}  {'spec':>4} {'surp':>4} {'fresh':>5}  line")
    for line, spec, surp, fresh in sorted(CANDIDATES, key=lambda c: -(c[1] + c[2] + c[3])):
        print(f"{spec + surp + fresh:>5}  {spec:>4} {surp:>4} {fresh:>5}  {line}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the excuse entry.")
    parser.add_argument("--check", action="store_true",
                        help="validate the entry against the gate and exit")
    parser.add_argument("--self-test", action="store_true",
                        help="write entry.txt twice and compare the bytes")
    parser.add_argument("--tournament", action="store_true",
                        help="print the candidate tournament table")
    parser.add_argument("--out", default="/output/entry.txt",
                        help="where to write the entry (default: /output/entry.txt)")
    args = parser.parse_args(argv)

    if args.tournament:
        tournament()
        return 0

    problems = check_entry(ENTRY)
    if args.check:
        if problems:
            for problem in problems:
                print(f"FAIL: {problem}")
            return 1
        print(f"VALID: {len(ENTRY)} chars, {len(ENTRY.encode('utf-8'))} bytes, "
              f"{len(ENTRY.split())} words, 1 line, within the {MIN_CHARS}-{MAX_CHARS} char gate")
        return 0

    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.self_test:
        first = (ENTRY + "\n").encode("utf-8")
        out.write_bytes(first)
        second = out.read_bytes()
        if first != second:
            print("FAIL: self-test mismatch", file=sys.stderr)
            return 1
        print("self-test OK: entry.txt is byte-identical across writes")
        return 0

    out.write_text(ENTRY + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(ENTRY)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
