"""Derive who works now from the files a run writes.

Read-only. A role is only visible through the files it writes: the snapshot
says which role the files point at, not what a role is thinking.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass
from pathlib import Path

from .decisions import decision_counts
from .reports import parse_brief, parse_direction, parse_front_matter, reason_kinds, split_front_matter
from .roles import ROLE_TEAM

STAGES = ("in-progress", "done", "aborted")
HARNESS_SUFFIX = "-harness-improvement"
MAX_REPORT_CHARS = 100_000
AGENTS_DIR = Path(__file__).resolve().parents[3] / "agents"
STATES = ("done", "blocked", "escalate")
MERGE_REQUEST_STATES = ("ready", "waiting", "feedback", "merged", "closed", "not-applicable")

REPORT_FILES = {
    "ux-designer.md": "ux-designer",
    "design-review.md": "product-owner",
    "stories.md": "product-owner",
    "architect.md": "architect",
    "plan.md": "planner",
    "example-map.md": "qa",
    "diagnostician.md": "diagnostician",
    "cartographer.md": "cartographer",
    "harness-engineer.md": "harness-engineer",
    "product-manager.md": "product-manager",
}
NUMBERED_NOTES = {"developer": re.compile(r"^developer-\d+\.md$"), "qa": re.compile(r"^qa-\d+\.md$")}

# role -> role that works after it, per kind of run. QA and the reviewer are decided apart.
FOLLOW = {
    "feature": {
        "ux-designer": "product-owner",
        "product-owner": "architect",
        "architect": "qa",  # the example map, before any story is planned
        "planner": "developer",
        "developer": "qa",
    },
    "story": {"planner": "developer", "developer": "qa"},
    "bug": {"diagnostician": "reviewer", "developer": "qa"},
}
OTHER_FOLLOW = {"cartographer": "harness-engineer"}
JUDGES = ["qa", "reviewer"]  # decided apart, in this order after the developer

# The roles a run goes through, in order, for the page's pipeline strip.
ROUTES = {
    "feature": ["orchestrator", "product-owner", "architect", "planner", "developer", "qa", "reviewer", "shepherd"],
    "story": ["orchestrator", "planner", "developer", "qa", "reviewer", "shepherd"],
    "bug": ["orchestrator", "diagnostician", "reviewer", "developer", "qa", "shepherd"],
}

# The file each role writes, as shown to the reader. None: this page does not read it.
EXPECTS = {
    "orchestrator": "brief.md",
    "product-owner": "stories.md",
    "ux-designer": "ux-designer.md",
    "architect": "architect.md",
    "planner": "plan.md",
    "developer": "developer-<n>.md",
    "qa": "example-map.md, then qa-<n>.md",
    "diagnostician": "diagnostician.md",
    "reviewer": ".reviews/<branch>-<date>-<n>.md",
    "shepherd": ".shepherd/<branch>-<n><pass>.md",
    "cartographer": "cartographer.md",
    "harness-engineer": "harness-engineer.md",
    "product-manager": "product-manager.md",
}


@dataclass
class Report:
    role: str
    mtime: float
    front: dict
    checks_cause: bool = False  # a review of the diagnostician's proof, not of a diff
    path: Path | None = None
    kinds: tuple[str, ...] = ()  # the kind of each entry of `reasons`

    @property
    def status(self) -> str:
        status = self.front.get("status")
        return status if status in STATES else "working"

    @property
    def is_map(self) -> bool:
        """QA's example map, written before the code: it carries no proof."""
        return self.path is not None and self.path.name == "example-map.md"

    @property
    def is_design_review(self) -> bool:
        """The Product Owner's one pass over a design document, written before the stories."""
        return self.path is not None and self.path.name == "design-review.md"

    @property
    def waits_for_human(self) -> bool:
        """A design document blocked on the direction or a rule change: only a person answers those."""
        return self.status == "blocked" and bool(self.kinds) and set(self.kinds) <= {"direction", "change"}

    @property
    def verdict(self) -> str | None:
        """The reviewer's `verdict`; for QA, its `proof` (GO, NO-GO or not-applicable)."""
        if self.role == "qa":
            proof = self.front.get("proof")
            return proof if proof in ("GO", "NO-GO", "not-applicable") else None
        verdict = self.front.get("verdict")
        return verdict if verdict in ("GO", "NO-GO") else None

    @property
    def merge_request(self) -> str | None:
        """The shepherd's `merge_request`: where the open merge request stands."""
        state = self.front.get("merge_request")
        return state if self.role == "shepherd" and state in MERGE_REQUEST_STATES else None


def _mtime(path: Path) -> float | None:
    try:
        return path.stat().st_mtime
    except OSError:
        return None


def _read(path: Path) -> str | None:
    try:
        return path.read_text(errors="replace")
    except OSError:
        return None


def _make_report(role: str, path: Path, checks_cause: bool = False) -> Report | None:
    mtime, text = _mtime(path), _read(path)
    if mtime is None or text is None:
        return None
    return Report(role, mtime, parse_front_matter(text), checks_cause, path, reason_kinds(text))


def _role_of(name: str) -> str | None:
    role = REPORT_FILES.get(name)
    if role is None:
        role = next((r for r, pattern in NUMBERED_NOTES.items() if pattern.match(name)), None)
    return role


def _reports_in(folder: Path) -> list[Report]:
    found = []
    try:
        files = sorted(p for p in folder.iterdir() if p.is_file())
    except OSError:
        return found
    for path in files:
        role = _role_of(path.name)
        report = _make_report(role, path) if role else None
        if report:
            found.append(report)
    return found


def _works_alone(reports: list[Report], has_brief: bool) -> bool:
    """A run where the Orchestrator does the work itself: no brief, and a plan no Planner signed.

    That plan is then the Orchestrator's page.
    """
    plans = [r for r in reports if r.role == "planner"]
    if has_brief or not plans or any(r.front.get("role") == "planner" for r in plans):
        return False
    for plan in plans:
        plan.role = "orchestrator"
    return True


def _newest_inside(folder: Path) -> float:
    times = [_mtime(p) for p in folder.rglob("*") if p.is_file()]
    return max([t for t in times if t is not None], default=_mtime(folder) or 0.0)


def _is_story(folder: Path) -> bool:
    """A story subfolder holds a brief or a role's file; QA's evidence or a `repro/` script does not."""
    try:
        return any(p.is_file() and (p.name == "brief.md" or _role_of(p.name)) for p in folder.iterdir())
    except OSError:
        return False


def _latest_subfolder(run_dir: Path) -> Path | None:
    try:
        subs = [p for p in run_dir.iterdir() if p.is_dir() and _is_story(p)]
    except OSError:
        return None
    return max(subs, key=_newest_inside, default=None)


def _kind(reports: list[Report], has_subfolders: bool) -> str:
    roles = {r.role for r in reports}
    if roles & {"product-owner", "ux-designer"} or has_subfolders:
        return "feature"
    if "diagnostician" in roles:
        return "bug"
    return "story"


def _route(kind: str, reports: list[Report]) -> list[str]:
    """The strip of a run: a redesign has the UX Designer between the Orchestrator and the Product Owner."""
    route = list(ROUTES[kind])
    if any(r.role == "ux-designer" for r in reports):
        route.insert(1, "ux-designer")
    return route


def _settle_direction(reports: list[Report], chosen: str | None) -> None:
    """The recommended direction, once a brief records it, overrides the designer's `blocked`.

    Nothing is rewritten then, so the file keeps its old status for the rest of the run.
    """
    for report in reports:
        if report.role != "ux-designer" or report.status != "blocked" or not chosen:
            continue
        recommended = report.front.get("recommended_direction", "").strip("\"' ")
        if chosen.strip("\"' ").casefold() == recommended.casefold():
            report.front = {**report.front, "status": "done"}


def _redesign_step(reports: list[Report], chosen: str | None, last: Report) -> str | None:
    """Who a redesign waits for around the choice of direction.

    "human", a role, or None when the usual rules hold.
    """
    designer = next((r for r in reports if r.role == "ux-designer"), None)
    if designer is None or designer.status != "blocked" or not (last is designer or last.is_design_review):
        return None
    if chosen:
        return "ux-designer"  # not the recommended one: the document is rewritten for it
    if not designer.waits_for_human:
        return None
    review = next((r for r in reports if r.is_design_review), None)
    if review is None:
        return "product-owner"  # the person is never asked before the review
    if review.status == "done" or designer.mtime > review.mtime:
        return "human"
    return None


def _decide(kind: str, last: Report, iteration: int, limit: int, improvement: bool, mapped: bool = False):
    """Return (active_role, human_needed, ready_to_merge) from the newest report.

    `mapped`: the run already has its example map, so an architect that runs again for a story
    hands back to the planner instead of asking for a second map.
    """
    if last.is_design_review and last.status in ("done", "blocked"):
        # Gaps go back to the designer; a clean review waits for the direction, then the story cut.
        return ("ux-designer" if last.status == "blocked" else "product-owner"), False, False
    if last.status != "done":
        return last.role, False, False
    if last.is_map:
        return "planner", False, False
    if last.role == "architect" and mapped:
        return "planner", False, False
    if last.role == "qa":
        if last.verdict in ("GO", "not-applicable"):
            return "reviewer", False, False
        return _back_to_developer(iteration, limit, improvement)
    if last.role == "shepherd":
        if last.merge_request in ("ready", "not-applicable"):
            return None, False, True
        if last.merge_request == "feedback":
            return _back_to_developer(iteration, limit, improvement)
        return None, False, False  # waiting, merged, closed: nobody works until the run resumes
    if last.role == "reviewer":
        if last.verdict == "GO":
            return ("developer", False, False) if last.checks_cause else ("shepherd", False, False)
        if last.checks_cause:
            return "diagnostician", False, False
        return _back_to_developer(iteration, limit, improvement)
    nxt = FOLLOW[kind].get(last.role) or OTHER_FOLLOW.get(last.role)
    return nxt, False, False


def _back_to_developer(iteration: int, limit: int, improvement: bool):
    """A NO-GO, from QA or the reviewer: the developer again, or the failure analyst at the limit."""
    if iteration < limit:
        return "developer", False, False
    return (None, True, False) if improvement else ("failure-analyst", False, False)


def _review_reports(root: Path) -> list[Report]:
    """The reviewer's reports: `.reviews/*.md`, and `reviews/*.md` when the file says `role: reviewer`.

    The role writes to `.reviews/`, but a project whose `.gitignore` hides it may get the reports
    in a visible `reviews/` instead; the front-matter keeps an unrelated folder from being read.
    """
    out = []
    for name, strict in ((".reviews", False), ("reviews", True)):
        try:
            files = sorted((root / name).glob("*.md"))
        except OSError:
            continue
        for path in files:
            report = _make_report("reviewer", path, checks_cause=path.stem.endswith("-proof"))
            if report and (not strict or report.front.get("role") == "reviewer"):
                out.append(report)
    return out


def _shepherd_reports(root: Path) -> list[Report]:
    """The shepherd's notes, `.shepherd/*.md`: one per pass on the open merge request."""
    try:
        files = sorted((root / ".shepherd").glob("*.md"))
    except OSError:
        return []
    return [r for r in (_make_report("shepherd", path) for path in files) if r]


def _start(run_dir: Path) -> float:
    """When the run began: the oldest file of its work folder.

    brief.md is rewritten at every iteration, so its own mtime moves; for a
    feature, only its latest story subfolder counts.
    """
    folder = _latest_subfolder(run_dir) or run_dir
    times = [_mtime(p) for p in folder.rglob("*") if p.is_file()]
    return min([t for t in times if t is not None], default=_mtime(folder) or 0.0)


def _brief_report(run_dir: Path, sub: Path | None) -> Report | None:
    """The brief is the Orchestrator's page: its objective, criteria and counter."""
    path = sub / "brief.md" if sub and (sub / "brief.md").exists() else run_dir / "brief.md"
    mtime = _mtime(path)
    return None if mtime is None else Report("orchestrator", mtime, {"status": "done"}, path=path)


# The order of a run, read from its files rather than their dates: a run checked out from git has
# the dates of the checkout. Before the loop, the steps in route order; in the loop, round by round.
BEFORE_LOOP = {"orchestrator": 0, "ux-designer": 0.5, "product-owner": 1, "architect": 2, "diagnostician": 3, "planner": 6}
IN_LOOP = {"developer": 0, "qa": 1, "reviewer": 2, "shepherd": 3}
ROUND = re.compile(r"-(\d+)([a-z]?)$")  # a shepherd's pass adds a letter: <branch>-2a


def _logical_key(report: Report) -> tuple | None:
    """Where a report stands in its run, or None when its file does not say."""
    if report.role == "orchestrator":
        return (0, 0, 0, "")
    if report.is_map:
        return (0, 0, 5, "")
    if report.is_design_review:
        return (0, 0, 0.75, "")
    if report.role == "reviewer" and report.checks_cause:
        return (0, 0, 4, "")
    if report.role in IN_LOOP:
        found = ROUND.search(report.path.stem) if report.path else None
        return (1, int(found.group(1)), IN_LOOP[report.role], found.group(2)) if found else None
    step = BEFORE_LOOP.get(report.role)
    return None if step is None else (0, 0, step, "")


def _in_order(reports: list[Report]) -> list[Report]:
    """The reports in the order the run wrote them.

    By round when every file says where it stands and no two claim the same place; by date
    otherwise (a review without its round number, the stories of a feature that each count from
    1). The brief comes first either way: it opens the run, and its date moves at every round.
    """
    keys = [_logical_key(r) for r in reports]
    name = lambda r: r.path.name if r.path else ""  # noqa: E731
    if all(k is not None for k in keys) and len(set(keys)) == len(keys):
        by_key = {id(r): k for r, k in zip(reports, keys)}
        return sorted(reports, key=lambda r: (by_key[id(r)], r.mtime, name(r)))
    return sorted(reports, key=lambda r: (r.role != "orchestrator", r.mtime, name(r)))


def _history(reports: list[Report], role: str) -> list[Report]:
    return [r for r in _in_order(reports) if r.role == role and r.path is not None]


def _neighbours(reports: list[Report], active: str | None) -> dict[int, tuple]:
    """For each report, the report written before it and the one after, as (role, index in its history).

    The last report hands over to the role at work now, whose report is not written yet.
    """
    ordered = [r for r in _in_order(reports) if r.path is not None]
    index, seen = {}, {}
    for r in ordered:
        index[id(r)] = seen.get(r.role, 0)
        seen[r.role] = index[id(r)] + 1
    out = {}
    for i, r in enumerate(ordered):
        before = ordered[i - 1] if i > 0 else None
        after = ordered[i + 1] if i + 1 < len(ordered) else None
        if after is not None:
            to = {"role": after.role, "index": index[id(after)]}
        else:
            to = {"role": active, "index": None} if active and active != r.role else None
        out[id(r)] = ({"role": before.role, "index": index[id(before)]} if before else None, to)
    return out


def _took(reports: list[Report]) -> dict[int, float]:
    """How long each finished report took: from the newest file written before it to its own write.

    A role is only visible through its files, so a task starts when the previous file of the run
    appeared (the hand-off) and ends when the role's own report did. The first file of a run has
    nothing before it, and a report still being written is not finished: neither gets a duration.
    """
    took = {}
    for report in reports:
        if report.status != "done" or report.path is None or report.role == "orchestrator":
            continue  # the brief is rewritten every iteration: its own task has no start to measure
        before = [r.mtime for r in reports if r is not report and r.mtime < report.mtime]
        if before:
            took[id(report)] = round(report.mtime - max(before), 1)
    return took


def _summary(report: Report, took: dict[int, float], links: dict[int, tuple]) -> dict:
    before, after = links.get(id(report), (None, None))
    return {
        "name": report.path.name, "mtime": report.mtime, "status": report.status, "verdict": report.verdict,
        "duration": took.get(id(report)), "from": before, "to": after,
    }


def _run_view(root: Path, stage: str, run_dir: Path, reviews: list[Report]) -> tuple[dict, list[Report]] | None:
    sub = _latest_subfolder(run_dir)
    reports = _reports_in(run_dir) + (_reports_in(sub) if sub else []) + reviews
    shepherd = [r for r in reports if r.role == "shepherd"]
    # The Orchestrator archives a change before its merge request opens: once the shepherd has
    # written, an archived run is still live, until the merge request is merged or closed.
    live = stage == "in-progress" or (stage == "done" and bool(shepherd))
    brief_text = _read((sub / "brief.md") if sub and (sub / "brief.md").exists() else run_dir / "brief.md")
    has_brief = (run_dir / "brief.md").exists() or (sub is not None and (sub / "brief.md").exists())
    if not reports and not has_brief:
        return None
    alone = _works_alone(reports, has_brief)
    iteration, limit = parse_brief(brief_text or "")
    chosen = parse_direction(brief_text or "") or parse_direction(_read(run_dir / "brief.md") or "")
    _settle_direction(reports, chosen)
    kind = _kind(reports, sub is not None)
    slug = run_dir.name
    improvement = any((root / ".plans" / s / f"{slug}{HARNESS_SUFFIX}").is_dir() for s in STAGES)

    roles = {r: {"team": t, "state": "idle", "verdict": None} for r, t in ROLE_TEAM.items()}
    latest_by_role: dict[str, Report] = {}
    for rep in sorted(reports, key=lambda r: r.mtime):
        latest_by_role[rep.role] = rep
    for role, rep in latest_by_role.items():
        roles[role]["state"] = rep.status
        if role in JUDGES:
            roles[role]["verdict"] = rep.verdict
    if improvement:
        roles["failure-analyst"]["state"] = "done"
    brief = _brief_report(run_dir, sub)
    shown = reports + [brief] if brief else reports
    took = _took(shown)

    active, human, ready = None, False, False
    if reports:
        route_order = list(FOLLOW[kind]) + JUDGES + ["shepherd"]
        last = max(reports, key=lambda r: (r.mtime, route_order.index(r.role) if r.role in route_order else -1))
        decision = _decide(kind, last, iteration, limit, improvement, mapped=any(r.is_map for r in reports))
        if live:
            active, human, ready = decision
            step = _redesign_step(reports, chosen, last)
            if step == "human":
                active, human = None, True
            elif step:
                active = step
                if step == "ux-designer":
                    roles[step]["state"] = "working"
        elif stage == "done":
            ready = decision[2]
            active = None if decision[0] == "shepherd" else active  # archived before the shepherd's first pass
            ready = ready or decision[0] == "shepherd"
        if alone:  # no other role takes the folder after it
            active, human, ready = ("orchestrator" if live else None), False, not live and stage == "done"
    elif stage == "in-progress":
        active = "orchestrator"
    if alone and not live:
        roles["orchestrator"]["state"] = "done"
    links = _neighbours(shown, active)
    for role in roles:
        roles[role]["reports"] = [_summary(rep, took, links) for rep in _history(shown, role)]
        roles[role]["expects"] = EXPECTS.get(role)
    if active and roles[active]["state"] not in ("blocked", "escalate"):
        roles[active]["state"] = "working"
    decisions = decision_counts(root, slug)
    human = human or any(v["state"] == "escalate" for v in roles.values()) or decisions["pending"] > 0
    if not live:
        # The Orchestrator never archives a run that waits for the human: a run that left
        # in-progress was accepted, and its escalations are history, not an open question.
        human = False
        for info in roles.values():
            if info["state"] == "escalate":
                info["state"] = "done"

    updated = max([r.mtime for r in reports] + [_newest_inside(run_dir)])
    view = {
        "slug": slug, "stage": stage, "kind": kind,
        "iteration": iteration, "limit": limit,
        "active_role": active, "human_needed": human, "ready_to_merge": ready,
        "merge_request": max(shepherd, key=lambda r: r.mtime).merge_request if shepherd else None,
        "updated": updated, "route": ["orchestrator", "reviewer"] if alone else _route(kind, reports), "decisions": decisions, "roles": roles,
    }
    return view, shown


def role_about(agents_dir: Path = AGENTS_DIR) -> dict[str, str]:
    """One sentence per role, from the `description` of its agents/<role>.md, when that file is there."""
    about = {}
    for role in ROLE_TEAM:
        text = _read(Path(agents_dir) / f"{role}.md")
        description = parse_front_matter(text).get("description", "") if text else ""
        if description:
            about[role] = re.split(r"(?<=[.!?])\s", description, maxsplit=1)[0]
    return about


_ABOUT: dict[str, str] | None = None


def _cached_about() -> dict[str, str]:
    global _ABOUT
    if _ABOUT is None:
        _ABOUT = role_about()
    return _ABOUT


def _collect(root: Path) -> list[tuple[dict, list[Report]]]:
    """Every run as (view, its reports), newest first."""
    root = Path(root)
    reviews = _review_reports(root) + _shepherd_reports(root)
    run_dirs = []
    for stage in STAGES:
        folder = root / ".plans" / stage
        try:
            children = sorted(p for p in folder.iterdir() if p.is_dir() and not p.name.endswith(HARNESS_SUFFIX))
        except OSError:
            continue
        run_dirs.extend((stage, p) for p in children)

    # A feature archives story by story into .plans/done/<feature>/, so its slug can sit in two
    # stages at once. The live one speaks for the run: the archived twin would show twice, and a
    # rebase that rewrites its files would make it look newer and steal the reviews.
    seen: set[str] = set()
    run_dirs = [(s, d) for s, d in run_dirs if not (d.name in seen or seen.add(d.name))]

    # A review belongs to the run started most recently before it was written.
    starts = {d: _start(d) for _, d in run_dirs}
    owned: dict[Path, list[Report]] = {d: [] for _, d in run_dirs}
    for review in reviews:
        candidates = [d for d, t in starts.items() if t <= review.mtime]
        if candidates:
            owned[max(candidates, key=lambda d: starts[d])].append(review)

    runs = []
    for stage, run_dir in run_dirs:
        found = _run_view(root, stage, run_dir, owned[run_dir])
        if found:
            runs.append(found)
    runs.sort(key=lambda r: r[0]["updated"], reverse=True)
    return runs


def build_snapshot(root: Path, now: float | None = None) -> dict:
    return {
        "generated": time.time() if now is None else now,
        "project": Path(root).name,
        "role_teams": dict(ROLE_TEAM),
        "role_about": _cached_about(),
        "runs": [view for view, _ in _collect(root)],
    }


def read_report(root: Path, slug: str, role: str, index: int | None = None) -> dict | None:
    """The content of one report of a role in a run; the newest unless `index` picks another.

    The caller names a run and a role, never a path: the file is found from the same
    scan as the snapshot, so nothing outside the work folders can be read.
    """
    if role not in ROLE_TEAM:
        return None
    for view, reports in _collect(root):
        if view["slug"] != slug:
            continue
        history = _history(reports, role)
        if not history:
            return None
        position = len(history) - 1 if index is None else index
        if not 0 <= position < len(history):
            return None
        report = history[position]
        text = _read(report.path)
        if text is None:
            return None
        front, body = split_front_matter(text)
        try:
            shown = report.path.relative_to(Path(root)).as_posix()
        except ValueError:
            shown = report.path.name
        return {
            "role": role, "name": report.path.name, "path": shown, "mtime": report.mtime,
            "index": position, "count": len(history),
            "status": report.status, "verdict": report.verdict,
            "front": front, "body": body[:MAX_REPORT_CHARS], "truncated": len(body) > MAX_REPORT_CHARS,
        }
    return None
