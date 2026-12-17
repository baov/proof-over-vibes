#!/usr/bin/env python3
"""Checks the traceability record of one commit message or one merge request.

The record is three lines, always spelled `Role`, `Plan` and `Owner`. On a
commit they are trailers, the last paragraph of the message. On a merge
request they are the three bullets of a `## Traceability` section. This
script reports a broken line. It does not fix one.

Exit codes: 0 conformant — 1 a violation — 2 usage.
"""

import argparse
import re
import sys
import unicodedata
from pathlib import Path

REQUIRED = ("Role", "Plan", "Owner")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TRAILER = re.compile(r"^([A-Za-z][A-Za-z0-9-]*):[ \t]*(.*)$")
OWNER_MAX = 200

RULES = [
    ("TRACE-001", "A commit has a subject, then a blank line, then the trailers"),
    ("TRACE-002", "The last paragraph starts with Role, Plan and Owner, in that order, each once"),
    ("TRACE-003", "Role and Plan are slugs: [a-z0-9-], or `none` when the change has no plan"),
    ("TRACE-004", "Owner is a name or an email, or `unset` when no person is named"),
    ("TRACE-005", "A merge request has one `## Traceability` section with the same three bullets"),
]


def explain() -> str:
    lines = [
        "Checking the traceability record of a commit message or a merge request.",
        "The keys stay spelled Role, Plan and Owner. The script reports; it does not fix.\n",
    ]
    for code, statement in RULES:
        lines.append(f"  {code}  {statement}")
    lines.append("\nExit codes: 0 conformant - 1 a violation - 2 usage")
    lines.append("  check-traceability.py commit --file message.txt")
    lines.append("  check-traceability.py merge-request --file description.md")
    return "\n".join(lines)


def check_commit(text: str) -> list[str]:
    """Violations in a commit message. Empty when the record is conformant."""
    blocks = _paragraphs(text)
    if len(blocks) < 2 or not blocks[0].split("\n", 1)[0].strip():
        return [_commit(1, "the message needs a subject, a blank line, then the trailers Role, Plan and Owner")]
    first = blocks[0].split("\n", 1)[0].strip()
    opened = TRAILER.fullmatch(first)
    if opened and opened.group(1) in REQUIRED:
        return [_commit(1, "the subject is a trailer — write the subject, a blank line, then Role, Plan and Owner")]

    trailers, error = _parse_trailers(blocks[-1])
    if error:
        return [_commit(2, error)]
    keys = [key for key, _ in trailers]
    if keys[:3] != list(REQUIRED):
        found = ", ".join(keys[:3]) if keys else "nothing"
        return [_commit(2, f"the trailer paragraph starts with {found} — it starts with Role, Plan and Owner, in that order")]
    repeated = [key for key in keys[3:] if key in REQUIRED]
    if repeated:
        return [_commit(2, "Role, Plan and Owner appear once — " + ", ".join(repeated) + " is repeated after them")]
    return _value_errors("commit", trailers[:3])


def check_merge_request(text: str) -> list[str]:
    """Violations in a merge request description. Empty when the section is conformant."""
    lines = _lines(text)
    headings = [index for index, line in enumerate(lines) if line.strip() == "## Traceability"]
    if not headings:
        return [_request(5, "no `## Traceability` section — add the heading and the Role, Plan and Owner bullets")]
    if len(headings) > 1:
        return [_request(5, "more than one `## Traceability` section — keep a single one")]

    index = headings[0] + 1
    if index < len(lines) and lines[index].strip() == "":
        index += 1

    found = []
    for key in REQUIRED:
        if index >= len(lines):
            return [_request(5, f"`{key}` bullet missing under `## Traceability`")]
        match = re.fullmatch(rf"- {key}:[ \t]+(\S.*?)", lines[index].strip())
        if not match:
            return [_request(5, f"expected `- {key}: <value>`, found `{lines[index].strip()}`")]
        found.append((key, match.group(1).strip()))
        index += 1

    if index < len(lines):
        rest = lines[index].strip()
        if rest and not rest.startswith("#") and rest != "---":
            return [_request(5, f"the section holds an extra line `{rest}` — it holds the three bullets only")]
    return _value_errors("merge-request", found)


def _paragraphs(text: str) -> list[str]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    if not normalized.strip():
        return []
    return [block.strip("\n") for block in re.split(r"\n[ \t]*\n", normalized) if block.strip()]


def _lines(text: str) -> list[str]:
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def _parse_trailers(block: str):
    lines = [line.rstrip() for line in block.split("\n")]
    if any(not line.strip() for line in lines):
        return None, "a blank line sits inside the trailers — keep Role, Plan and Owner together"
    parsed = []
    for line in lines:
        match = TRAILER.fullmatch(line.strip())
        if not match:
            shown = line.strip() or "(empty)"
            return None, f"`{shown}` is not a trailer — the last paragraph is Role, Plan, Owner, then any other trailer"
        parsed.append((match.group(1), match.group(2).strip()))
    return parsed, None


def _value_errors(kind: str, pairs: list[tuple[str, str]]) -> list[str]:
    values = dict(pairs)
    errors = []
    for key in ("Role", "Plan"):
        if not SLUG.fullmatch(values[key]):
            errors.append(
                f"{kind}: [TRACE-003] `{key}: {values[key]}` is not a slug"
                " — use [a-z0-9-], for example `developer`, `add-user-export` or `none`"
            )
    owner = _owner_error(values["Owner"])
    if owner:
        errors.append(f"{kind}: [TRACE-004] {owner}")
    return errors


def _owner_error(owner: str) -> str:
    if owner == "unset":
        return ""
    if owner == "none":
        return "`Owner: none` names no person — a missing person is `unset`"
    if not owner:
        return "`Owner` is empty — a name or an email, or `unset`"
    control = any(unicodedata.category(char).startswith("C") for char in owner)
    if control or len(owner) > OWNER_MAX:
        return f"`Owner` must be a name or an email of at most {OWNER_MAX} characters, or `unset`"
    if not any(char.isalpha() for char in owner):
        return "`Owner` names no person — a name or an email, or `unset`"
    return ""


def _commit(number: int, detail: str) -> str:
    return f"commit: [TRACE-00{number}] {detail}"


def _request(number: int, detail: str) -> str:
    return f"merge-request: [TRACE-00{number}] {detail}"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Checks a traceability record.")
    parser.add_argument("--explain", action="store_true", help="describe the rules without checking anything")
    parser.add_argument("kind", nargs="?", choices=("commit", "merge-request"))
    parser.add_argument("--file", type=Path, help="read this file instead of stdin")
    arguments = parser.parse_args(argv)

    if arguments.explain:
        print(explain())
        return 0
    if arguments.kind is None:
        parser.print_usage(sys.stderr)
        print("give commit or merge-request, or --explain", file=sys.stderr)
        return 2

    text = arguments.file.read_text(encoding="utf-8") if arguments.file else sys.stdin.read()
    violations = check_commit(text) if arguments.kind == "commit" else check_merge_request(text)
    for message in violations:
        print(message)
    if violations:
        return 1
    print(f"{arguments.kind}: traceability record conformant.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
