<!-- IMPL-REVIEW-REPORT -->

# Implementation Review: Requirement Tracing Format

- **Plan**: `context/changes/requirement-tracing-format/plan.md`
- **Scope**: Full plan, 3 phases, up to commit `212a599`
- **Date**: 2026-12-08
- **Verdict**: NEEDS ATTENTION
- **Findings**: 0 critical, 1 warning, 4 observations

Third full review. The first two reports are in commits `7a93801` and `212a599`. Two new independent reviewers did not read them. One compared the work with the plan and worked out `malformed-ids`, `unusual-files`, `incomplete`, `upgraded-complete` and `two-projects` from the contract. All five matched the recorded results. The other tested the contract, checker and samples, and found no case where the checker breaks the contract. The cases below were reproduced, except the unreadable file in F3.

The verdict is not APPROVED despite the single warning, because F1 makes ordinary, correct PRDs fail.

## Verdicts

| Dimension           | Verdict |
| ------------------- | ------- |
| Plan Adherence      | PASS    |
| Scope Discipline    | PASS    |
| Safety & Quality    | PASS    |
| Architecture        | WARNING |
| Pattern Consistency | PASS    |
| Success Criteria    | PASS    |

All automated criteria were run again and pass. Criterion 3.6 is manual and still open.

## Findings

### F1 — A correct PRD fails when a list item starts with an ID it refers to

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Architecture
- **Location**: contract "Projects, PRDs and roadmaps", `scripts/validate-tracing-samples.py` `Definitions`
- **Detail**: `- FR-002 is out of scope for the MVP.` is an `id-malformed` error even when the PRD defines FR-002 correctly. The PRD format asks for such notes under `## Non-Goals`, and `## Open Questions` is a numbered list. `- US-01 works in 10 of 10 runs.` also fails an older PRD without FR IDs, although untraced projects should not fail for their age. The rule was added after the second review.
- **Fix**: A line is only a reference, and not malformed, when the same file defines its ID correctly and the line has no `Priority:`. Add such lines to samples that don't fail.
  - Strength: Nothing is lost in these cases, because the requirement is defined. A malformed second definition with a priority is still reported.
  - Tradeoff: A list item that starts with an ID defined nowhere, such as a dropped one, is still an error. A malformed line that reuses a number and has no priority is no longer reported.
  - Confidence: HIGH — both reviewers found the problem and proposed nearly the same fix.
  - Blind spot: None significant.
- **Decision**: FIXED

### F2 — Five more rules can be broken without a sample noticing

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: `fixtures/tracing/`, contract "Change"
- **Detail**: The checker is right in all five: malformed numbered items, a flat folder without a `layout` key, an unknown ID in a change that is in no roadmap, indented code blocks, and reading only `## Requirements` of an `own` change for `id-malformed`. The contract only implies the last one.
- **Fix**: State the last rule in the contract and add one case for each to the existing samples.
- **Decision**: FIXED

### F3 — The checker can hang or crash on extreme input

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: `scripts/validate-tracing-samples.py` `LIKE_DEFINITION` and `main`
- **Detail**: The pattern for tags gets about twice as slow with each repeat of `[x]*` on a line. A file without read permission gives a traceback and exit code 1, which means `fail`. Neither happens by accident, but the CLI may copy the pattern.
- **Fix**: Remove the overlap in the pattern, and exit 2 for a file that can't be read.
- **Decision**: FIXED

### F4 — "Never lost silently" promises more than the rule does

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Architecture
- **Location**: contract "Projects, PRDs and roadmaps"
- **Detail**: A must-have in a table row, in a quote or after a code block that is never closed is still not seen. The skills don't write requirements that way, and an ID that the roadmap names is still reported as `id-unknown`.
- **Fix**: Keep the rules, and say in the contract that requirements in tables and quotes are not read.
- **Decision**: FIXED

### F5 — The planning files miss two details

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Plan Adherence
- **Location**: `plan-brief.md`, and `plan.md` "Follow-ups Before Anyone Can Opt In"
- **Detail**: The brief still says 11 samples and 20 codes. `/sdd-roadmap` copies `prd_version` from the PRD's frontmatter, while tracing uses the file name, so a hand-edited `version` causes a `roadmap-outdated` warning that a new roadmap can't clear.
- **Fix**: Update the counts and add the version difference to the S-01 follow-ups.
- **Decision**: FIXED
