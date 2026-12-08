#!/usr/bin/env python3
"""Check the requirement tracing samples against the tracing contract.

This is a test aid for this repo, not the CLI. It proves that the rules in
skills/sdd-shape/references/requirement-tracing.md can be implemented and that
the expected results in fixtures/tracing/ are right. Retire it once the CLI from
roadmap item S-02 passes the same samples.

    python3 scripts/validate-tracing-samples.py                  check every sample
    python3 scripts/validate-tracing-samples.py path/to/context  print one folder's findings

With a folder, it exits 0 for pass or not-checked, 1 for fail, and 2 when the
path is not a context/ folder with a .sdd.yml marker. It never writes to it.

When this script and an expected result disagree, decide from the contract which
one is wrong. Never paste this script's output into an expected result.

Needs Python 3.9 or later and nothing else.
"""

import datetime
import difflib
import re
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CONTRACT = REPO / "skills/sdd-shape/references/requirement-tracing.md"
SAMPLES = REPO / "fixtures/tracing"

CODES = {
    "opt-in-invalid": "error",
    "id-duplicate": "error",
    "roadmap-gap": "error",
    "id-unknown": "error",
    "requirements-missing": "error",
    "project-invalid": "error",
    "change-gap": "error or warning",
    "plan-gap": "error or warning",
    "priority-missing": "warning",
    "roadmap-outdated": "warning",
    "change-extra": "warning",
    "plan-extra": "warning",
    "folder-untraced": "info",
    "version-unsupported": "info",
    "project-untraced": "info",
    "project-no-roadmap": "info",
    "item-not-started": "info",
    "change-exempt": "info",
    "change-not-planned": "info",
    "change-no-behaviour": "info",
}

ID = r"(?:FR-[0-9]{3}|US-[0-9]{2})"
# No letter, digit or hyphen may touch either end. An underscore may (_FR-001_).
ID_IN_TEXT = re.compile(rf"(?<![^\W_])(?<!-){ID}(?![^\W_])(?!-)")
FR_LINE = re.compile(r"- (FR-[0-9]{3}): (.*)")
US_LINE = re.compile(r"### (US-[0-9]{2}): ")
PRIORITY = re.compile(r"Priority: (?:([Mm]ust-have)|[Nn]ice-to-have)(?![\w-])")


# --- Reading files -------------------------------------------------------


def read(path):
    return path.read_text(encoding="utf-8-sig")


def parse_keys(lines):
    """Top-level `key: value` pairs, without quotes and trailing comments."""
    keys = {}
    for line in lines:
        match = re.match(r"([A-Za-z_][\w-]*):(?:\s+(.*))?$", line)
        if match:
            value = (match[2] or "").strip()
            quoted = re.match(r"""(["'])(.*?)\1\s*(?:\s#.*)?$""", value)
            value = quoted[2] if quoted else re.sub(r"(?:^|\s+)#.*$", "", value)
            keys.setdefault(match[1], value)
    return keys


def split_frontmatter(text):
    """Return the frontmatter keys and the rest of the document."""
    lines = text.splitlines()
    if lines and lines[0].rstrip() == "---":
        for end, line in enumerate(lines[1:], start=1):
            if line.rstrip() == "---":
                return parse_keys(lines[1:end]), "\n".join(lines[end + 1 :])
    return {}, text


def visible_lines(text):
    """Lines of a Markdown body without fenced code blocks and HTML comments."""
    result = []
    fence = None
    rest = text
    while rest:
        line, _, rest = rest.partition("\n")
        if fence:
            if re.fullmatch(rf"\s*{re.escape(fence[0])}{{{len(fence)},}}\s*", line):
                fence = None
            continue
        opening = re.match(r"\s*(`{3,}(?=[^`]*$)|~{3,})", line)
        if opening:
            fence = opening[1]
            continue
        start = line.find("<!--")
        if start >= 0:
            # An opening mark that is never closed is ordinary text.
            _, closed, after = (line[start + 4 :] + "\n" + rest).partition("-->")
            if closed:
                rest = line[:start] + after
                continue
        result.append(line)
    return result


def find_ids(text):
    return set(ID_IN_TEXT.findall(text))


def is_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value or ""):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def section(lines, heading):
    """Lines under a `## ` heading, up to the next heading of the same level or above."""
    result = []
    inside = False
    for line in lines:
        if re.match(r"##? ", line):
            inside = line.rstrip() == heading
        elif inside:
            result.append(line)
    return result


class Definitions:
    """The requirements that a PRD, or a change with its own, defines."""

    def __init__(self, lines, with_stories):
        self.must_have = {}  # ID -> bool, in document order
        self.duplicates = set()
        self.without_priority = set()
        self.has_fr = False
        for line in lines:
            fr = FR_LINE.match(line)
            us = US_LINE.match(line) if with_stories else None
            if not (fr or us):
                continue
            rid = (fr or us)[1]
            if rid in self.must_have:
                self.duplicates.add(rid)
                continue
            priority = PRIORITY.search(fr[2]) if fr else None
            self.must_have[rid] = bool(us or not priority or priority[1])
            if fr:
                self.has_fr = True
                if not priority:
                    self.without_priority.add(rid)

    def severity(self, rid):
        return "error" if self.must_have[rid] else "warning"


# --- Projects ------------------------------------------------------------


def current_prd(folder):
    """Return the path and version of the current PRD, or None."""
    versions = []
    if folder.is_dir():
        for path in folder.iterdir():
            match = re.fullmatch(r"prd-v([0-9]+)\.md", path.name)
            if match and path.is_file():
                versions.append((int(match[1]), path))
    if versions:
        version, path = max(versions)
        return path, version
    path = folder / "prd.md"
    return (path, 1) if path.is_file() else None


class Project:
    def __init__(self, folder, prd):
        self.slug = folder.name
        self.prd, self.version = prd
        _, body = split_frontmatter(read(self.prd))
        self.defs = Definitions(visible_lines(body), with_stories=True)
        self.traced = self.defs.has_fr
        self.roadmap = folder / "roadmap.md"
        self.has_roadmap = self.roadmap.is_file()
        self.prd_version = None
        self.items = []
        if self.has_roadmap:
            keys, body = split_frontmatter(read(self.roadmap))
            self.prd_version = keys.get("prd_version")
            self.items = roadmap_items(visible_lines(body))

    def has_change(self, change_id):
        return any(item["Change ID"] == change_id for item in self.items)


def roadmap_items(lines):
    """Rows of the `## At a glance` table, with the IDs in each `PRD refs` cell."""
    rows = [
        [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        for line in section(lines, "## At a glance")
        if line.strip().startswith("|")
    ]
    columns = ("ID", "Change ID", "PRD refs", "Status")
    if len(rows) < 2 or any(name not in rows[0] for name in columns):
        return []
    items = []
    for row in rows[2:]:
        item = dict(zip(rows[0], row))
        if all(name in item for name in columns):
            item["refs"] = find_ids(item["PRD refs"])
            items.append(item)
    return items


# --- Checks --------------------------------------------------------------


class Check:
    """Checks one context/ folder and collects the findings."""

    def __init__(self, folder):
        self.folder = folder
        self.findings = set()
        self.anything_checked = False
        self.since = None

    def report(self, severity, code, path, rid="-"):
        if severity not in CODES[code].split(" or "):
            raise ValueError(f"{code} can't have the severity {severity}")
        name = path.relative_to(self.folder).as_posix()
        self.findings.add(f"{severity}\t{code}\t{name}\t{rid}")

    def run(self):
        """Return the lines of the result, as in expected-tracing.tsv."""
        marker = self.folder / ".sdd.yml"
        keys = parse_keys(read(marker).splitlines())
        version = keys.get("tracing")
        self.since = keys.get("tracing_since")
        if version is None:
            self.report("info", "folder-untraced", marker)
        elif not re.fullmatch(r"0*[1-9][0-9]*", version):
            self.report("error", "opt-in-invalid", marker)
        elif int(version) > 1:
            self.report("info", "version-unsupported", marker)
        elif not is_date(self.since):
            self.report("error", "opt-in-invalid", marker)
        else:
            for root in self.context_roots(keys.get("layout")):
                self.check_root(root)

        if any(finding.startswith("error\t") for finding in self.findings):
            result = "fail"
        else:
            result = "pass" if self.anything_checked else "not-checked"
        return [f"result\t{result}"] + sorted(self.findings, key=str.encode)

    def context_roots(self, layout):
        """One root for a flat folder, one for each app otherwise."""
        if layout == "flat" or (self.folder / "foundation").is_dir():
            return [self.folder]
        return sorted(path for path in self.folder.iterdir() if path.is_dir())

    def check_root(self, root):
        foundation = root / "foundation"
        loose_prd = current_prd(foundation)
        if loose_prd:
            self.report("info", "project-untraced", loose_prd[0])

        projects = {}
        if foundation.is_dir():
            for folder in sorted(foundation.iterdir()):
                prd = current_prd(folder)
                if prd and folder.name != "archive":
                    projects[folder.name] = Project(folder, prd)

        changes = {}
        if (root / "changes").is_dir():
            for folder in sorted((root / "changes").iterdir()):
                if (folder / "change.md").is_file():
                    changes[folder.name] = folder

        for project in projects.values():
            self.check_project(project, changes)
        for change_id, folder in changes.items():
            self.check_change(change_id, folder, projects)

    def check_definitions(self, defs, path):
        for rid in defs.duplicates:
            self.report("error", "id-duplicate", path, rid)
        for rid in defs.without_priority:
            self.report("warning", "priority-missing", path, rid)

    def check_project(self, project, changes):
        if not project.traced:
            self.report("info", "project-untraced", project.prd)
            return
        self.anything_checked = True
        self.check_definitions(project.defs, project.prd)
        if not project.has_roadmap:
            self.report("info", "project-no-roadmap", project.prd)
            return

        if project.prd_version != str(project.version):
            self.report("warning", "roadmap-outdated", project.roadmap)
        planned = set()
        for item in project.items:
            planned |= item["refs"]
            if item["Status"] == "done":
                continue
            for rid in item["refs"] - set(project.defs.must_have):
                self.report("error", "id-unknown", project.roadmap, rid)
            if item["Change ID"] not in changes:
                self.report("info", "item-not-started", project.roadmap, item["ID"])
        for rid, must_have in project.defs.must_have.items():
            if must_have and rid not in planned:
                self.report("error", "roadmap-gap", project.roadmap, rid)

    def check_change(self, change_id, folder, projects):
        path = folder / "change.md"
        keys, body = split_frontmatter(read(path))
        form = keys.get("requirements")
        slug = keys.get("project_slug")

        # Which project the change belongs to
        in_roadmaps = [p for p in projects.values() if p.has_change(change_id)]
        if len(in_roadmaps) == 1:
            project = in_roadmaps[0]
        elif in_roadmaps:
            project = next((p for p in in_roadmaps if p.slug == slug), None)
        else:
            project = projects.get(slug)
        candidates = [project] if project else in_roadmaps

        # Order of checks. Step 1, no change.md, is handled in check_root.
        if candidates and not any(p.traced for p in candidates) and form != "own":
            return
        if form is None:
            created = keys.get("created")
            if is_date(created) and created <= self.since:
                self.report("info", "change-exempt", path)
            else:
                self.report("error", "requirements-missing", path)
            return

        listed = set()
        own = None
        if form == "own":
            own = Definitions(
                section(visible_lines(body), "## Requirements"), with_stories=False
            )
            listed = set(own.must_have)
            valid = bool(listed)
        elif form == "none":
            valid = bool(keys.get("requirements_reason"))
        else:
            entries = re.fullmatch(r"\[(.*)\]", form)
            entries = [e.strip().strip("\"'") for e in entries[1].split(",")] if entries else []
            valid = bool(entries) and all(re.fullmatch(ID, e) for e in entries)
            listed = set(entries)
        if not valid:
            self.report("error", "requirements-missing", path)
            return

        from_prd = form not in ("own", "none")
        needs_slug = from_prd or any(p.traced for p in candidates if p in in_roadmaps)
        wrong_project = in_roadmaps and needs_slug and (not project or slug != project.slug)
        if (slug and slug not in projects) or (needs_slug and not slug) or wrong_project:
            self.report("error", "project-invalid", path)
            return

        # IDs and coverage
        if own:
            self.anything_checked = True
            self.check_definitions(own, path)
            defs = own
        elif from_prd:
            defs = project.defs
            for rid in listed - set(defs.must_have):
                self.report("error", "id-unknown", path, rid)
        else:
            self.report("info", "change-no-behaviour", path)
            defs = None

        if project and project.traced and project in in_roadmaps:
            refs = set()
            for item in project.items:
                if item["Change ID"] == change_id:
                    refs |= item["refs"]
            known = set(project.defs.must_have)
            listed_from_prd = listed if from_prd else set()
            for rid in (refs & known) - listed_from_prd:
                self.report(project.defs.severity(rid), "change-gap", path, rid)
            for rid in (listed_from_prd & known) - refs:
                self.report("warning", "change-extra", path, rid)

        plan = folder / "plan.md"
        if not plan.is_file():
            if listed:
                self.report("info", "change-not-planned", path)
            return
        covered = covered_ids(plan)
        for rid in listed - covered:
            if rid in defs.must_have:
                self.report(defs.severity(rid), "plan-gap", plan, rid)
        for rid in covered - listed:
            self.report("warning", "plan-extra", plan, rid)


def covered_ids(plan):
    """IDs on the `**Covers**:` lines between a phase heading and its first `###`."""
    _, body = split_frontmatter(read(plan))
    covered = set()
    in_phase_header = False
    for line in visible_lines(body):
        if re.match(r"#{1,3} ", line):
            in_phase_header = bool(re.match(r"## Phase [0-9]+: ", line))
        elif in_phase_header and line.startswith("**Covers**:"):
            covered |= find_ids(line)
    return covered


# --- Samples -------------------------------------------------------------


def check_sample(sample):
    """Return a list of problems with one sample."""
    marker = sample / "context/sdd.yml"
    expected = sample / "expected-tracing.tsv"
    missing = [path.name for path in (marker, expected) if not path.is_file()]
    if missing:
        return [f"missing {', '.join(missing)}"]
    with tempfile.TemporaryDirectory() as temp:
        copy = Path(temp) / "context"
        shutil.copytree(sample / "context", copy)
        (copy / "sdd.yml").rename(copy / ".sdd.yml")
        actual = "".join(line + "\n" for line in Check(copy).run())
    recorded = expected.read_bytes().decode("utf-8")
    if actual == recorded:
        return []
    return list(
        difflib.unified_diff(
            recorded.splitlines(), actual.splitlines(), "expected", "checker", lineterm="", n=0
        )
    ) or ["line endings or the final newline differ"]


def check_codes(samples):
    """Compare the contract's table with CODES and with the expected results."""
    rows = re.findall(
        r"^\| `([a-z-]+)` \| (error or warning|error|warning|info) \|", read(CONTRACT), re.M
    )
    problems = []
    if dict(rows) != CODES or len(rows) != len(CODES):
        different = sorted({code for code, _ in set(rows) ^ set(CODES.items())})
        problems.append(f"contract and script disagree on: {', '.join(different) or 'repeated codes'}")
    used = set()
    for sample in samples:
        expected = sample / "expected-tracing.tsv"
        if expected.is_file():
            fields = [line.split("\t") for line in read(expected).splitlines()[1:]]
            used |= {line[1] for line in fields if len(line) > 1}
    unused = [code for code, _ in rows if code not in used]
    if unused:
        problems.append(f"in no expected result: {', '.join(unused)}")
    return problems


def check_samples():
    samples = sorted(p for p in SAMPLES.iterdir() if p.is_dir()) if SAMPLES.is_dir() else []
    results = [(sample.name, check_sample(sample)) for sample in samples]
    results.append(("result codes", check_codes(samples)))
    if not samples:
        results.append(("samples", [f"none found in {SAMPLES.relative_to(REPO)}"]))
    failed = False
    for name, problems in results:
        if problems:
            failed = True
            print(f"FAIL: {name}")
            for problem in problems:
                print(f"    {problem}")
        else:
            print(f"  ok: {name}")
    print()
    print(f"validate-tracing-samples: {'FAILURES ABOVE' if failed else 'ALL SAMPLES PASSED'}")
    return 1 if failed else 0


def main(args):
    if not args:
        return check_samples()
    folder = Path(args[0]).resolve()
    if len(args) > 1 or folder.name != "context" or not (folder / ".sdd.yml").is_file():
        print("usage: validate-tracing-samples.py [path to a context/ folder with a .sdd.yml]", file=sys.stderr)
        return 2
    lines = Check(folder).run()
    print("\n".join(lines))
    return 1 if lines[0] == "result\tfail" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
