# Requirement Tracing Format Implementation Plan

## Overview

Define one format that says how a `context/` folder opts in to requirement tracing, how a change lists its requirements and how a plan shows which phase covers each one. Ship it with sample folders, their expected results, and a test-only checker that proves in CI that the format and the samples agree.

This is roadmap item F-01. It changes no skill behaviour: S-01 teaches the skills to write the format and S-02 makes the CLI check it.

## Current State Analysis

- Requirement IDs stop at the roadmap. `skills/sdd-roadmap/SKILL.md` requires every must-have FR and every US to appear in an item's `PRD refs`, but `change.md` (`skills/sdd-new/SKILL.md:88`) and `plan.md` (`skills/sdd-plan/SKILL.md`) have no place for them.
- A change does not name its project. `/sdd-archive` finds the roadmap by matching the Change ID across `$CONTEXT_ROOT/foundation/*/roadmap.md`.
- FR and US IDs restart in every PRD, so `FR-002` alone is ambiguous when a root holds several projects.
- `.sdd.yml` is the committed, team-wide marker. Readers only grep `layout:`, and `/sdd-init` leaves other keys alone, so new keys are safe. Two documents say it holds `layout:` only.
- The repo has no sample `context/` folders. `scripts/validate-orchestration-evals.sh` sets the precedent of a reference model checked against contract text.

## Desired End State

- `skills/sdd-shape/references/requirement-tracing.md` is the single source of truth for the opt-in, the change and plan fields, the coverage rules and the result codes.
- `fixtures/tracing/` holds 11 sample folders, each with an expected result that any implementation can be compared with.
- `python3 scripts/validate-tracing-samples.py` applies the rules to every sample and exits 0. CI runs it on every pull request.
- Folders that have not opted in behave exactly as they do today.

### Key Discoveries:

- Root discovery is `find . -name .sdd.yml` (`skills/sdd-shape/references/context-resolution.md:24`). A committed sample containing a real `.sdd.yml` would be offered as a context root in this repo, and in users' repos if it shipped under `skills/`.
- A project can hold `prd.md` plus `prd-vN.md`. The versioned save is the recommended choice and leaves `prd.md` unchanged (`skills/sdd-prd/SKILL.md:345`), so "the PRD" has to be defined.
- The PRD frontmatter key `project` is a display name ("SDD Core"), not the folder slug, so the change needs a differently named key.
- `**Depends on**:` (`skills/sdd-plan/SKILL.md:467`) is the existing pattern for an optional per-phase line.
- PRDs for existing systems written to the current schema have US IDs but no FR IDs. S-06 fixes that.
- Foundations may reference only NFRs or section names, so a valid roadmap change can have no FR or US to trace.

## What We're NOT Doing

- No skill writes or reads the new fields. `/sdd-new` and `/sdd-plan` templates stay as they are (S-01).
- No opt-in command. The format only says what opting in looks like on disk (S-01).
- No CLI and no check for users' folders (F-02, S-02, S-05).
- No waiver format or review verdicts (S-03), and no requirement IDs for PRDs of existing systems (S-06).
- No expected results for change status (S-07 adds its own file next to the samples).
- No support for splitting one roadmap item across several changes. Split the roadmap item instead.
- No edits to the sibling `sdd-pm-toolkit` repo, and no opt-in of this repo's own `context/`.
- No plugin version bump, because nothing users can do changes. S-01 bumps it.

## Implementation Approach

Write the rules first, then samples that exercise every rule, then code that applies the rules to the samples. Coding the rules tests whether the contract is precise enough for someone else to implement. Expected results are plain tab-separated text, so the CLI can use them whatever language F-02 picks.

## Critical Implementation Details

- **Sample marker name**: samples store the marker as `sdd.yml`, without the dot. The checker copies each sample to a temporary directory and renames the marker there. Never commit a file named `.sdd.yml` under `fixtures/` or `skills/`.
- **ID matching and quoted text**: `NFR-001` contains the text `FR-001`, and plans and PRDs often quote the template, including phase headings and `**Covers**:` lines. The contract's *Reading files* rules cover both.

## Phase 1: Write the format contract

### Overview

Create the contract and correct the documents that contradict it.

### Changes Required:

#### 1. Requirement tracing contract

**File**: `skills/sdd-shape/references/requirement-tracing.md`

**Intent**: Give every later slice one document to implement. It sits with the other shared contracts, so it also reaches skill folders copied into Codex and Cursor.

**Contract**: The document states the rules below. Phases 2 and 3 depend on these names and meanings.

*Opt-in*, two top-level keys in the folder's `.sdd.yml`:

```yaml
layout: flat
tracing: 1                  # format version
tracing_since: 2026-12-08   # date the folder opted in
```

- No `tracing` key means the folder is not traced and nothing is checked.
- A whole number above 1 is a newer format: check nothing and say so. Any other value, or a missing or malformed `tracing_since`, is an invalid opt-in, and nothing else is checked.
- Both layouts can opt in. In a per-app (legacy) folder the marker covers every app, and the rules run once per resolved `CONTEXT_ROOT`. Opting in never adds a `layout` key to such a folder, because that would make it flat.
- Skills that predate tracing ignore these keys and work as today. A change they create after the opt-in has no list, so the check reports it.

*Reading files*

- Fenced code blocks and HTML comments are ignored in every Markdown file.
- An ID counts only when no letter, digit or hyphen touches either end, so `NFR-001` is not `FR-001`.
- A value in `.sdd.yml` or frontmatter may be quoted and may be followed by a `#` comment.

*Sources*

- A project is a folder `foundation/<slug>/`, other than `foundation/archive/`, that holds a PRD.
- Traced IDs are `FR-NNN` and `US-NN`. NFRs and section names are not traced.
- An FR is defined by a line starting `- FR-NNN: `, and its priority is the `Priority: must-have` or `Priority: nice-to-have` on that line (any case for the first letter, text may follow). A missing or unknown priority counts as must-have. A US is defined by a `### US-NN: ` heading and always counts as must-have.
- The current PRD is the highest-numbered `prd-vN.md`, or `prd.md` (version 1) when there is none. The version comes from the file name.
- A PRD with no FR line is untraced, and so is its project. A PRD directly in `foundation/` belongs to no project and is also untraced.
- Roadmap references are the literal IDs in the `PRD refs` column of `## At a glance`. ID ranges are not expanded.
- `foundation/archive/` is never read, and archived changes are never flagged.

*Change*, in `change.md` frontmatter, exactly one of:

| Form | Fields | Meaning |
| --- | --- | --- |
| From a PRD | `project_slug: <slug>` and `requirements: [FR-002, US-01]` | IDs defined in that project's current PRD |
| Its own | `requirements: own` | Every FR line under `## Requirements` in `change.md`, in the PRD line format |
| None | `requirements: none` and `requirements_reason: <text>` | No behaviour to trace |

- The Change ID is the name of the change folder.
- The list is written on one line. An empty list, an entry that is not an FR or US ID, `own` with no FR line, and `none` without a reason are all invalid.
- A change whose Change ID is in a traced roadmap must carry that project's `project_slug`, whatever its form.
- `own` and `none` list no PRD IDs. Every FR or US on the change's roadmap item is then a `change-gap`, so these forms pass only when the item has none. `own` IDs are never compared with a PRD or a roadmap, even when the text of the ID is the same.
- A change belongs to the project whose roadmap has its Change ID. When no roadmap has it, it belongs to the project that `project_slug` names. When several roadmaps have it, `project_slug` chooses between them.

Each change is checked in this order, and the first match ends the checks for that change:

1. The folder has no `change.md`: it is not a change, so skip it.
2. The change belongs to an untraced project and its form is not `own`: skip it without a finding.
3. There is no `requirements` key: `change-exempt` when `created` is on or before `tracing_since`, otherwise `requirements-missing`. A missing or malformed `created` is not exempt.
4. The list is invalid: `requirements-missing`.
5. The project is missing or wrong: `project-invalid`.
6. Otherwise, check the IDs and the coverage.

*Plan*, an optional line in a phase block before its first `###` heading:

```markdown
**Covers**: FR-002, US-01
```

- No line means the phase covers no requirement. Several phases may cover the same one.
- A requirement is covered in a change when at least one phase of that change's plan names it. Coverage is judged per change, because several roadmap items can share a requirement.
- Coverage says where the work is planned. It never says the work is built.

*Result codes*

| Code | Severity | Reported on | When |
| --- | --- | --- | --- |
| `opt-in-invalid` | error | `.sdd.yml` | `tracing` is not a whole number of 1 or more, or `tracing_since` is missing or malformed |
| `id-duplicate` | error | PRD or `change.md` | An ID is defined more than once in the same file |
| `roadmap-gap` | error | roadmap | A must-have in the PRD is in no roadmap item |
| `id-unknown` | error | roadmap or `change.md` | An ID is not defined in the current PRD. Roadmap items marked `done` are skipped |
| `requirements-missing` | error | `change.md` | No list and not exempt, or an invalid list |
| `project-invalid` | error | `change.md` | `project_slug` names no project, is missing beside a list of IDs, or is missing or wrong for a change in a traced roadmap |
| `change-gap` | error or warning | `change.md` | The roadmap item has an ID that the change does not list |
| `plan-gap` | error or warning | `plan.md` | The change lists an ID that no phase covers |
| `priority-missing` | warning | PRD or `change.md` | An FR has no valid priority |
| `roadmap-outdated` | warning | roadmap | `prd_version` differs from the current PRD's version |
| `change-extra` | warning | `change.md` | The change lists a valid ID that its roadmap item does not have |
| `plan-extra` | warning | `plan.md` | A phase covers an ID that the change does not list |
| `folder-untraced` | info | `.sdd.yml` | The folder has not opted in |
| `version-unsupported` | info | `.sdd.yml` | The folder uses a newer format version |
| `project-untraced` | info | PRD | The PRD has no FR line, or is directly in `foundation/` |
| `project-no-roadmap` | info | PRD | The project has no roadmap yet, so roadmap coverage is not checked |
| `item-not-started` | info | roadmap | A roadmap item that is not `done` has no active change |
| `change-exempt` | info | `change.md` | No list, and created on or before the opt-in date |
| `change-not-planned` | info | `change.md` | The change lists requirements but has no `plan.md` yet |
| `change-no-behaviour` | info | `change.md` | The form is `none` with a reason |

- `change-gap` and `plan-gap` are errors for a must-have and warnings for a nice-to-have.
- An unknown ID gets `id-unknown` only, with no second finding for the same ID in the same change.
- The overall result is `fail` when there is any error. Otherwise it is `not-checked` when the folder has no traced project and no change with its own requirements. Otherwise it is `pass`. `pass` means no gaps were found in the documents, never that the code is done.

*Compatibility*: readers ignore frontmatter and `.sdd.yml` keys they don't know. Adding an optional key keeps version 1; changing the meaning of an existing one needs version 2.

#### 2. Context resolution

**File**: `skills/sdd-shape/references/context-resolution.md`

**Intent**: Stop saying the marker holds a single key, and point to the new contract.

**Contract**: `## What is a context root` and the last bullet of `## The CONTEXT_ROOT contract`. `layout:` stays the only key used for resolution. The optional `tracing` and `tracing_since` keys are defined in `requirement-tracing.md`. The discovery command does not change.

#### 3. Init skill wording

**File**: `skills/sdd-init/SKILL.md`

**Intent**: Say that `/sdd-init` writes only `layout:` and leaves tracing keys alone, instead of saying the file may hold nothing else.

**Contract**: Step 2.5 and the `.sdd.yml` bullet in `## Notes`. Behaviour and the generated file stay the same.

### Success Criteria:

#### Automated Verification:

- Structure checks pass, including links to the new contract: `bash scripts/validate-structure.sh`
- Orchestration checks still pass: `bash scripts/validate-orchestration-evals.sh`
- No skill document still says the marker holds one key: `! grep -rnE "holds .layout:. only|carries .layout: flat. only|layout: flat.\) only|\(layout only\)|^one key:" skills`

#### Manual Verification:

- The maintainer reads the contract end to end and finds no rule that can be read two ways

**Implementation Note**: After completing this phase and all automated verification passes, pause for manual confirmation before the next phase. Later slices copy any mistake made here.

---

## Phase 2: Build the sample folders

### Overview

Create small sample folders that between them trigger every result code, plus the old and upgraded folders that must not fail.

### Changes Required:

#### 1. Sample folders

**File**: `fixtures/tracing/<sample>/context/**`

**Intent**: Give the CLI and the skills shared test cases. Each sample holds only the files and lines its rules need, and lives outside `skills/` so it is never copied into users' repos with the skills.

**Contract**: One folder per row. Markers are named `sdd.yml`. No sample uses a Change ID from this repo's roadmap.

| Sample | Contents | Result |
| --- | --- | --- |
| `old-flat` | Flat folder as written by 0.5.x, with a requirement gap that must stay unreported | not-checked |
| `old-per-app` | Per-app folder with no `layout` key and no opt-in | not-checked |
| `upgraded-complete` | Opted in. One fully covered change, one older change and one created on the opt-in day without lists, one unstarted item, one change without a plan, a done item and archived change with an outdated ID, an `NFR-001` reference, a fenced `**Covers**:` example, a nice-to-have left out of the roadmap, and a second project with no roadmap yet | pass |
| `upgraded-per-app` | Opted-in per-app folder with two apps | pass |
| `two-projects` | Two projects that both define `FR-001`, with different priorities and only one covered | fail |
| `no-prd` | One change with its own requirements and one with none and a reason | pass |
| `incomplete` | Every error except `opt-in-invalid`, including a missed FR and a missed US at each step, each kind of invalid list, and an `own` and a `none` change whose roadmap items have IDs, with the `own` change reusing one of those IDs | fail |
| `drifted` | Every warning and no errors, including a `prd-v2.md` newer than the roadmap | pass |
| `prd-without-ids` | Opted in, with a PRD for an existing system that has US IDs but no FR IDs, two later changes in its roadmap, one without a list and one with, a PRD directly in `foundation/`, and a change folder without `change.md` | not-checked |
| `newer-version` | `tracing: 2` | not-checked |
| `bad-opt-in` | `tracing: 1` without `tracing_since`, plus a gap that must stay unreported | fail |

#### 2. Expected results

**File**: `fixtures/tracing/<sample>/expected-tracing.tsv`

**Intent**: Record the exact findings in a form that `diff` and any programming language can read. Write them by hand from the contract, before the checker exists, so that they are an independent check on it.

**Contract**: The first line is `result`, a tab, then `pass`, `fail` or `not-checked`. Each further line is one finding with four tab-separated fields: severity, code, path relative to the sample's `context/` folder, and the ID. The ID is the FR or US, the roadmap item ID for `item-not-started`, and `-` when none applies. Paths use the real name `.sdd.yml`. Findings are unique and sorted by byte order, and the file ends with a newline.

#### 3. Samples guide

**File**: `fixtures/tracing/README.md`

**Intent**: Explain what each sample proves, the marker rename and the expected-result format, so that S-02 and S-07 can reuse the folders.

**Contract**: Links to the contract for rules and does not repeat them. Says that other checks add their own `expected-<check>.tsv` beside this one, and that `/sdd-impl-review-ci` matches any `context/changes/**/plan.md`, so it could pick a sample plan if this repo ever runs it.

### Success Criteria:

#### Automated Verification:

- No real marker is committed with the samples or skills: `test -z "$(find fixtures skills -name .sdd.yml)"`
- Every sample has a marker and an expected result: `for d in fixtures/tracing/*/; do test -f "$d/context/sdd.yml" && test -f "$d/expected-tracing.tsv" || exit 1; done`
- Structure checks pass: `bash scripts/validate-structure.sh`

#### Manual Verification:

- The maintainer works out the `incomplete` and `upgraded-complete` results from the contract alone and gets the recorded answers

**Implementation Note**: After completing this phase and all automated verification passes, pause for manual confirmation before the next phase.

---

## Phase 3: Check the samples in CI

### Overview

Apply the contract to the samples in code, and fail the build when the contract, samples or expected results disagree.

### Changes Required:

#### 1. Test-only checker

**File**: `scripts/validate-tracing-samples.py`

**Intent**: Prove that the rules can be implemented and that the expected results are right. The header says it is a test aid for this repo, not the CLI, and should be retired once the S-02 CLI passes the same samples.

**Contract**: Python 3.9 or later, standard library only, no network. With no argument it copies each sample to a temporary directory, renames the marker, compares the findings with `expected-tracing.tsv`, prints `ok:` or `FAIL:` with a diff per sample, and exits non-zero on any difference. With one argument, the path to a `context/` folder, it prints the findings in the same format and writes nothing. It then exits 0 for `pass` or `not-checked`, 1 for `fail`, and 2 when the path is not a `context/` folder with a marker. With no argument it also fails when:

- the codes in the contract's table differ from the codes in the script;
- a code in the table appears in no expected result;
- no samples are found.

When the checker and an expected result disagree, decide from the contract which one is wrong. Never paste the checker's output into the expected file.

#### 2. CI

**File**: `.github/workflows/validate.yml`

**Intent**: Run the new check on every pull request and on pushes to `main`.

**Contract**: A third step, `run: python3 scripts/validate-tracing-samples.py`.

#### 3. Structure checks

**File**: `scripts/validate-structure.sh`

**Intent**: Keep the new pieces connected.

**Contract**: Section 13 also requires the new CI step. A new section fails when `context-resolution.md` does not reference `requirement-tracing.md`, or when a file named `.sdd.yml` exists under `fixtures/` or `skills/`. The header comment no longer calls this script the repo's only automated check.

#### 4. Maintainer guide

**File**: `CLAUDE.md`

**Intent**: Tell maintainers about the contract, the samples and the third command to run before a commit.

**Contract**: `## Layout`, `## Validate (run before every commit)`, and a new item in "keep these in sync": a tracing rule changes together with the contract, the samples and the checker.

### Success Criteria:

#### Automated Verification:

- Every sample matches its expected result: `python3 scripts/validate-tracing-samples.py`
- Structure checks pass: `bash scripts/validate-structure.sh`
- Orchestration checks pass: `bash scripts/validate-orchestration-evals.sh`
- The checker fails when a `**Covers**:` line is removed from a temporary copy of the repo's `upgraded-complete` sample
- The checker reports `pass` for a temporary copy of this repo's `context/` that opts in with `tracing_since: 2026-12-08`

#### Manual Verification:

- The CI run on the pull request shows all three checks passing

**Implementation Note**: After this phase, the change is ready for `/sdd-impl-review`.

---

## Testing Strategy

### Unit Tests:

- The samples are the tests. Every result code appears in at least one expected result, and the checker enforces that.
- Cases most likely to be implemented wrongly: `NFR-001` read as `FR-001`, text inside code fences, the opt-in day itself, the same ID in two projects, and several PRD versions.

### Integration Tests:

- An opted-in temporary copy of this repo's own `context/` gives `pass` while this is its only change. Its findings are one `change-exempt` for this change and one `item-not-started` for each of the 13 other roadmap items.

### Manual Testing Steps:

1. Work out two expected results by hand from the contract.
2. Run root discovery from the repo root and confirm it lists only `./context/.sdd.yml`.
3. Remove a `**Covers**:` line from a temporary copy and confirm the output names the missing requirement.

## Performance Considerations

None. The samples are a few small text files.

## Migration Notes

- Nothing to migrate. Folders without the `tracing` key keep working as they do today.
- Pull request 1 (v0.5.1) is merged, so start from an updated `main`, not from `fix/workflow-defects`.
- `CLAUDE.md` and `context/` are not committed yet. Commit them before or with Phase 1, because Phase 3 edits `CLAUDE.md` and the executor records progress in this plan.

## Follow-ups Before Anyone Can Opt In

- `/sdd-roadmap` finds only `prd.md` when run without an argument, so it cannot clear a `roadmap-gap` caused by a newer `prd-vN.md`. S-01 makes it use the current PRD and checks the other skills that read only `prd.md`.
- `/sdd-prd` offers to overwrite `prd.md` even when a newer `prd-vN.md` exists. Tracing reads only the newest version, so it would ignore the new text. S-01 fixes this offer.
- `/sdd-roadmap` copies `prd_version` from the PRD's frontmatter, but tracing uses the number in the file name. After a hand edit of `version`, a new roadmap can't clear `roadmap-outdated`. S-01 makes `/sdd-roadmap` use the file name.
- A `tracing_since` in the future exempts every change without requirements. S-01 writes the date itself, so nobody types it.
- Done in v0.6.1: `/sdd-init` no longer adds `layout: flat` to the marker of a per-app folder.

## Changes After Review

Three implementation reviews found nine, seven and five gaps. All are fixed, with one commit for each review. Where this section and a phase above differ, this section counts.

- The contract now settles which change starts a shared roadmap item, when `project_slug` is wrong, what an untraced project can cause, and how to read unusual Markdown, YAML and tables.
- There are 21 result codes instead of 20. The new one, `id-malformed`, reports a requirement that is in almost the right format, because it would otherwise be lost silently. A line that only refers to a defined requirement is not reported.
- There are 15 samples instead of 11. The new ones are `bad-version`, `bad-date`, `unusual-files` and `malformed-ids`, and several others have more cases.
- The checker also requires a list of key sentences in the contract, and exits 2 for a file it can't read.

## References

- Roadmap item F-01: `context/foundation/sdd-core/roadmap.md`
- Requirements FR-002, FR-003 (format only), FR-004 and FR-015: `context/foundation/sdd-core/prd.md`
- Pattern for a reference model checked in CI: `scripts/validate-orchestration-evals.sh`
- Pattern for a mechanical format contract: `skills/sdd-plan/references/progress-format.md`

## Progress

> Convention: `- [ ]` pending, `- [x]` done. Append ` — <commit sha>` when a step lands. Do not rename step titles. See `references/progress-format.md`.

### Phase 1: Write the format contract

#### Automated

- [x] 1.1 Structure checks pass, including links to the new contract — a53e650
- [x] 1.2 Orchestration checks still pass — a53e650
- [x] 1.3 No skill document still says the marker holds one key — a53e650

#### Manual

- [x] 1.4 The maintainer reads the contract end to end and finds no rule that can be read two ways — a53e650

### Phase 2: Build the sample folders

#### Automated

- [x] 2.1 No real marker is committed with the samples or skills — e3a2818
- [x] 2.2 Every sample has a marker and an expected result — e3a2818
- [x] 2.3 Structure checks pass — e3a2818

#### Manual

- [x] 2.4 The maintainer works out the `incomplete` and `upgraded-complete` results from the contract alone and gets the recorded answers — e3a2818

### Phase 3: Check the samples in CI

#### Automated

- [x] 3.1 Every sample matches its expected result — ada1b9c
- [x] 3.2 Structure checks pass — ada1b9c
- [x] 3.3 Orchestration checks pass — ada1b9c
- [x] 3.4 The checker fails when a `**Covers**:` line is removed from a temporary copy of the repo's `upgraded-complete` sample — ada1b9c
- [x] 3.5 The checker reports `pass` for a temporary copy of this repo's `context/` that opts in with `tracing_since: 2026-12-08` — ada1b9c

#### Manual

- [x] 3.6 The CI run on the pull request shows all three checks passing — ca97a10
