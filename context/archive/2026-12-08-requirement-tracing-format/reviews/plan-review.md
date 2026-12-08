<!-- PLAN-REVIEW-REPORT -->
# Plan Review: Requirement Tracing Format

- **Plan**: `context/changes/requirement-tracing-format/plan.md`
- **Mode**: Deep
- **Date**: 2026-12-08
- **Verdict**: REVISE, then SOUND after the fixes below were applied to the plan
- **Findings**: 1 critical, 6 warnings, 3 observations

## Verdicts

| Dimension | Verdict |
|-----------|---------|
| End-State Alignment | PASS |
| Lean Execution | PASS |
| Architectural Fitness | WARNING |
| Blind Spots | WARNING |
| Plan Completeness | FAIL |

## Grounding

5/5 files to edit exist, 20/20 result codes match the brief, 14/14 Progress rows match their criteria, brief and plan agree.

## Findings

### F1 — `own` and `none` are undefined for a change in a traced roadmap

- **Severity**: ❌ CRITICAL
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Plan Completeness
- **Location**: Phase 1, *Change* and *Result codes*
- **Detail**: A roadmap change may use `none`, and nothing forbids `own`. With `own`, the change's `FR-001` and the PRD's `FR-001` are different requirements with the same ID, so comparing IDs would hide a gap. With `none`, the plan does not say whether the roadmap item's IDs are reported as `change-gap`. If they are not, `none` is a way to skip tracing.
- **Fix**: State that `own` and `none` list no PRD IDs. Every FR or US on the roadmap item is then a `change-gap`, so these forms pass only when the item has none. `own` IDs are never compared with a PRD or roadmap. Add both cases to the `incomplete` sample.
  - Strength: One rule covers both forms and still allows foundations that reference only NFRs or section names.
  - Tradeoff: A roadmap change cannot add its own requirements beside PRD ones.
  - Confidence: HIGH — follows from the plan's rule that coverage is judged per change.
  - Blind spot: None significant.
- **Decision**: FIXED

### F2 — Two rules contradict each other for untraced projects

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Plan Completeness
- **Location**: Phase 1, *Sources* and *Change*
- **Detail**: Every change in an untraced project's roadmap is untraced, but a change that has the `requirements` key is always checked. A change with both gets two different answers. A change outside the roadmap whose `project_slug` names an untraced project is not covered either.
- **Fix**: A change that belongs to an untraced project, by roadmap or by `project_slug`, is skipped without a finding unless its form is `own`, which needs no PRD and is always checked. Add a listed change to `prd-without-ids`.
  - Strength: Old PRDs never cause failures, and `own` still works beside them.
  - Tradeoff: A list written against such a PRD is ignored. `project-untraced` is the only sign.
  - Confidence: HIGH — matches the PRD guardrail for projects without requirement IDs.
  - Blind spot: None significant.
- **Decision**: FIXED

### F3 — No order of checks for a change

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Plan Completeness
- **Location**: Phase 1, *Change* and *Result codes*
- **Detail**: An older roadmap change has no list and no `project_slug`, so it matches both `change-exempt` and `project-invalid`. Criterion 3.5 expects only the first. Also undefined: a missing or malformed `created`; whether the Change ID is the folder name or the `change_id` key (skills use both); and a folder without `change.md`, which `/sdd-bootstrapper` creates on purpose (`skills/sdd-bootstrapper/SKILL.md:185`).
- **Fix**: Add a numbered order where the first match ends the checks for that change: no `change.md`, skip the folder; untraced project (F2), skip; no `requirements` key, `change-exempt` or `requirements-missing`; invalid list, `requirements-missing`; wrong project, `project-invalid`; then IDs and coverage. The Change ID is the folder name. A missing or malformed `created` is not exempt.
  - Strength: Each change has one answer, and criterion 3.5 follows from the rules.
  - Tradeoff: A change with two problems shows the second only after the first is fixed.
  - Confidence: HIGH — the plan already suppresses coverage findings in the same way.
  - Blind spot: An old change whose `created` was deleted by hand would fail.
- **Decision**: FIXED

### F4 — Parsing rules are missing from the contract text

- **Severity**: ⚠️ WARNING
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Plan Completeness
- **Location**: Critical Implementation Details; Phase 1, *Contract*
- **Detail**: The code fence and `NFR-001` rules are only in the plan's notes, not in the rules the contract must state, so S-02 would never see them. Also unstated: HTML comments (the plan template puts one on the `**Depends on**:` line), trailing `#` comments and quotes in YAML values, and malformed list entries such as `FR-2` or `NFR-001`.
- **Fix**: Add a *Reading files* part to the contract with the fence and ID rules. Ignore HTML comments, accept quotes and trailing comments in YAML values, and treat a malformed list entry as an invalid list.
- **Decision**: FIXED

### F5 — "Current PRD" differs from what `/sdd-roadmap` reads

- **Severity**: ⚠️ WARNING
- **Impact**: 🔬 HIGH — architectural stakes; think carefully before deciding
- **Dimension**: Architectural Fitness
- **Location**: Phase 1, *Sources*
- **Detail**: The contract picks the highest `prd-vN.md`. With no argument, `/sdd-roadmap` finds only `prd.md` (`skills/sdd-roadmap/SKILL.md:59`). After the recommended `prd-v2.md` save, a new must-have is a `roadmap-gap` error, and running `/sdd-roadmap` again reads version 1 and does not clear it.
- **Fix A ⭐ Recommended**: Keep the rule, say the version comes from the file name, and record in the plan and under roadmap item S-01 that `/sdd-roadmap` must use the current PRD before anyone can opt in.
  - Strength: A requirement added in version 2 cannot be lost quietly, and this change still alters no skill behaviour.
  - Tradeoff: S-01 grows by one skill edit.
  - Confidence: HIGH — only S-01 gives users a way to opt in.
  - Blind spot: Other skills that read only `prd.md` (`/sdd-help`, `/sdd-project-run`) need the same look in S-01.
- **Fix B**: Check the roadmap against the PRD version in its `prd_version`, and give only `roadmap-outdated` for a newer PRD.
  - Strength: No error that the user cannot clear with today's skills.
  - Tradeoff: A must-have added in version 2 is only a general warning until the roadmap is regenerated.
  - Confidence: MEDIUM — weakens the plan's decision that possible lost work is an error.
  - Blind spot: Changes would need the same rule for which PRD version they use.
- **Decision**: FIXED (Fix A)

### F6 — `/sdd-init` can turn an opted-in per-app folder into a flat one

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Architectural Fitness
- **Location**: Phase 1, *Opt-in* and change 3
- **Detail**: A per-app folder is recognised by having no `layout` key. `/sdd-init` adds `layout` when it is missing, and `flat` is the only value it has (`skills/sdd-init/SKILL.md`, Step 2.5). Running it again on an opted-in per-app folder makes the check look in the wrong place, find nothing and report `not-checked`. The bug exists today, but tracing makes it silent.
- **Fix**: Fix `/sdd-init` as a separate change with its own version bump, before S-01. Here, state that a per-app folder opts in without gaining a `layout` key.
  - Strength: Keeps this change free of skill behaviour, as scoped.
  - Tradeoff: One more small change to schedule.
  - Confidence: HIGH — nobody can opt in before S-01.
  - Blind spot: How many per-app folders exist is unknown.
- **Decision**: FIXED

### F7 — A PRD directly in `foundation/` is ignored silently

- **Severity**: ⚠️ WARNING
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Blind Spots
- **Location**: Phase 1, *Sources*
- **Detail**: The plan never defines a project. `/sdd-prd` still supports `context/foundation/shape-notes.md` and writes `prd.md` beside it, with no project folder. An opted-in folder like that would report `not-checked` with no reason.
- **Fix**: Define a project as a folder `foundation/<slug>/`, other than `archive`, that holds a PRD. Report `project-untraced` on a PRD directly in `foundation/`, and add one to `prd-without-ids`. The code count stays 20.
- **Decision**: FIXED

### F8 — Criterion 1.3 misses one of the sentences to fix

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Plan Completeness
- **Location**: Phase 1, Success Criteria
- **Detail**: `skills/sdd-init/SKILL.md:69-70` says the marker is for `layout: flat` "only", and the grep does not match it.
- **Fix**: Add `layout: flat.\) only` to the pattern.
- **Decision**: FIXED

### F9 — Other tools can mistake samples for real changes

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Blind Spots
- **Location**: Phase 2
- **Detail**: Renaming the marker hides samples from root discovery, but `/sdd-impl-review-ci` matches any `**/context/changes/**/plan.md` and would pick a sample over the real plan. This repo does not run it today. A sample that reused a real Change ID could also confuse skills that look changes up by ID.
- **Fix**: Never use a Change ID from this repo's roadmap in a sample, and note the `/sdd-impl-review-ci` limit in the samples guide.
- **Decision**: FIXED

### F10 — Exit code for checking one folder is not defined

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Plan Completeness
- **Location**: Phase 3, change 1
- **Detail**: With a folder argument the checker prints findings, but the plan does not give an exit code.
- **Fix**: Exit 0 for `pass` and `not-checked`, 1 for `fail`, and 2 when the path is not a `context/` folder with a marker.
- **Decision**: FIXED
