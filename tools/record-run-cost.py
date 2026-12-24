#!/usr/bin/env python3
"""Record what a real run of the roles cost, in docs/run-costs.md.

The figures come from the log of the run, never from memory:

    claude -p "<request>" --agent orchestrator --output-format stream-json --verbose > run.jsonl
    python3 tools/record-run-cost.py run.jsonl --request "small story" --setup lean --outcome finished

Record a run once, at its end: the log of a resumed session already counts the
sessions before it. The summary groups the runs by request and setup, so name the
same request the same way.

It adds one row and rewrites the summary above the table. `--dry-run` prints the
row and writes nothing. No dependency to install.
"""
import argparse
import datetime
import json
import pathlib
import statistics
import sys

PAGE = pathlib.Path(__file__).resolve().parents[1] / "docs" / "run-costs.md"
SUMMARY = ("<!-- summary: written by tools/record-run-cost.py -->", "<!-- /summary -->")
ROWS_END = "<!-- rows: add one with tools/record-run-cost.py -->"
OUTCOMES = ("finished", "paused", "stopped")
TOKENS = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")


def read_log(path):
    """The last result line holds the total of the log; earlier ones repeat it."""
    result = None
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(entry, dict) and entry.get("type") == "result":
            result = entry
    if result is None or result.get("total_cost_usd") is None:
        raise ValueError(f"{path}: no result with a cost. Has the run ended?")
    usage = result.get("modelUsage") or {}
    tokens = sum(model.get(key, 0) for model in usage.values() for key in TOKENS)
    return result["total_cost_usd"], tokens, sorted(usage)


def cell(text):
    return " ".join(str(text).split()).replace("|", "/")


def make_row(date, request, setup, outcome, cost, tokens, models):
    size = f"{tokens / 1e6:.1f}M" if tokens else "unknown"
    cells = (date, request, setup, outcome, f"${cost:.2f}", size, ", ".join(models) or "unknown")
    return "| " + " | ".join(cell(c) for c in cells) + " |"


def summarize(page):
    costs = {}
    for line in page.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("| ") and len(cells) == 7 and cells[3] == "finished":
            costs.setdefault((cells[1], cells[2]), []).append(float(cells[4].lstrip("$")))
    return "\n".join(
        f"- {request}, `{setup}`: {len(values)} finished, median ${statistics.median(values):.2f}, "
        f"from ${min(values):.2f} to ${max(values):.2f}"
        for (request, setup), values in sorted(costs.items())) or "- No finished run recorded."


def update(page, row=None):
    for marker in (*SUMMARY, ROWS_END):
        if page.count(marker) != 1:
            raise ValueError(f"marker missing or repeated: {marker}")
    if row:
        page = page.replace(ROWS_END, f"{row}\n{ROWS_END}")
    head, rest = page.split(SUMMARY[0])
    return f"{head}{SUMMARY[0]}\n{summarize(page)}\n{SUMMARY[1]}{rest.split(SUMMARY[1])[1]}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("log")
    parser.add_argument("--request", required=True, help="what was asked, in a few words, nothing private")
    parser.add_argument("--setup", required=True, help="how the roles were installed: default, lean...")
    parser.add_argument("--outcome", required=True, choices=OUTCOMES)
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    parser.add_argument("--page", type=pathlib.Path, default=PAGE)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        row = make_row(args.date, args.request, args.setup, args.outcome, *read_log(args.log))
        page = update(args.page.read_text(encoding="utf-8"), row)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    print(row)
    if not args.dry_run:
        args.page.write_text(page, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
