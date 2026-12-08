<!-- IMPL-REVIEW-REPORT -->

# Implementation Review: Requirement Tracing Format

- **Plan**: `context/changes/requirement-tracing-format/plan.md`
- **Scope**: Full plan, 3 phases, up to commit `7a93801`
- **Date**: 2026-12-08
- **Verdict**: NEEDS ATTENTION
- **Findings**: 0 critical, 3 warnings, 4 observations

Second full review, after the fixes for the first one (its report is in commit `7a93801`). Two new independent reviewers did not read the first report. One compared the work with the plan and worked out `incomplete`, `unusual-files`, `two-projects`, `upgraded-complete`, `prd-without-ids` and `drifted` from the contract. All six matched the recorded results. The other tested the contract, checker and samples. The cases below were reproduced.

## Verdicts

| Dimension           | Verdict |
| ------------------- | ------- |
| Plan Adherence      | PASS    |
| Scope Discipline    | PASS    |
| Safety & Quality    | WARNING |
| Architecture        | WARNING |
| Pattern Consistency | PASS    |
| Success Criteria    | PASS    |

All automated criteria were run again and pass. Criterion 3.6 is manual and still open.

## Findings

### F1 — A requirement in almost the right format is silently ignored

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Architecture
- **Location**: contract "Projects, PRDs and roadmaps", `scripts/validate-tracing-samples.py` `FR_LINE`
- **Detail**: `- **FR-002**: …`, `- [new] FR-002: …` and an indented `- FR-002: …` don't count as requirements, and nothing reports them. A must-have written that way can be missing everywhere and the result is still `pass`. `[new]` is this repo's own style for existing systems.
- **Fix A ⭐ Recommended**: Add an error, `id-malformed`, for a list item or heading that starts with an FR or US ID but isn't in the exact format. It also applies to a PRD that is otherwise untraced.
  - Strength: The author sees the problem, and the format stays strict and simple to read.
  - Tradeoff: A 21st result code. A list item that only refers to an ID at its start has to be reworded.
  - Confidence: HIGH — reproduced with three styles.
  - Blind spot: How often people edit PRDs by hand in these styles.
- **Fix B**: Accept the other styles as requirements.
  - Strength: Nobody has to edit a PRD.
  - Tradeoff: Every tool must support each style, and any style left out is still lost silently.
  - Confidence: MEDIUM — the list of styles is open-ended.
  - Blind spot: Indented list items are sometimes only notes.
- **Decision**: FIXED via Fix A

### F2 — Formatting around a Change ID in the roadmap turns off a check

- **Severity**: ⚠️ WARNING
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: contract "Roadmap", `scripts/validate-tracing-samples.py` `roadmap_items`
- **Detail**: With `` `do-a` `` instead of `do-a` in the table, the roadmap item no longer matches its change. A must-have that the change left out gives `pass` instead of `change-gap`.
- **Fix**: Ignore backticks, bold, italics and links around the values in the `ID`, `Change ID` and `Status` columns. Add a sample.
- **Decision**: FIXED

### F3 — Five rules can be broken without a sample noticing

- **Severity**: ⚠️ WARNING
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: `fixtures/tracing/`
- **Detail**: No sample covers `own` requirements grouped under `###` headings, which the PRD format recommends for long lists. A tool that stops at `###` would pass every sample and lose must-haves. The others are tilde code blocks, a longer code block around a shorter one, a line that starts with inline code in three backticks, and `**Covers**:` under a heading that isn't a phase.
- **Fix**: Add one case for each to the existing samples.
- **Decision**: FIXED

### F4 — A forgotten `-->` hides requirements up to the next comment

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: contract "Reading files", `scripts/validate-tracing-samples.py` `visible_lines`
- **Detail**: The end of a later comment closes the unfinished one, so a must-have between them is lost and the result is `pass`.
- **Fix**: When another `<!--` comes before the `-->`, the first one is ordinary text.
- **Decision**: FIXED

### F5 — The contract doesn't say where a section ends

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Architecture
- **Location**: contract "Change" and "Roadmap", `scripts/validate-tracing-samples.py` `section`
- **Detail**: In the checker, a `# TODO: …` line ends `## Requirements`, so must-haves after it are lost. `# TODO:` is this repo's style for placeholders in PRDs.
- **Fix**: A section ends only at the next `## ` heading.
- **Decision**: FIXED

### F6 — An untraced roadmap overrides the project a change names

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Architecture
- **Location**: contract "Which project a change belongs to"
- **Detail**: A change that names a traced project is skipped when only an untraced project's roadmap has its Change ID. Its uncovered must-haves are then not reported. This needs an unusual setup.
- **Fix**: When no traced roadmap has the Change ID and `project_slug` names a traced project, the change belongs to that project.
- **Decision**: FIXED

### F7 — The plan's follow-ups are out of date

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Plan Adherence
- **Location**: `plan.md`, "Follow-ups Before Anyone Can Opt In"
- **Detail**: The `/sdd-init` fix is done. Missing are that `/sdd-prd` can overwrite `prd.md` when a newer `prd-vN.md` exists, so tracing ignores the new text, and that a `tracing_since` in the future exempts every change without requirements.
- **Fix**: Mark the first as done and add the other two to the S-01 follow-ups.
- **Decision**: FIXED
