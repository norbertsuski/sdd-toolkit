<!-- IMPL-REVIEW-REPORT -->

# Implementation Review: Requirement Tracing Format

- **Plan**: `context/changes/requirement-tracing-format/plan.md`
- **Scope**: Full plan, 3 phases, up to commit `ca97a10`
- **Date**: 2026-12-08
- **Verdict**: APPROVED
- **Findings**: 0 critical, 1 warning, 5 observations

Fourth full review. The earlier reports are in commits `7a93801`, `212a599` and `ca97a10`. Two new independent reviewers did not read them. One compared the work with the plan and worked out `malformed-ids`, `unusual-files`, `incomplete`, `upgraded-complete`, `prd-without-ids` and `no-prd` from the contract. All six matched the recorded results. The other built realistic folders for a new product, an existing system and a change without a PRD. The correct ones did not fail, and every dropped must-have did. Neither found a case where the checker breaks the contract. The cases in F1 to F4 were reproduced.

The warning is minor: it never loses a requirement, the error names the ID, and rewording one line clears it. Nobody can opt in before S-01, so the findings can be settled there.

## Verdicts

| Dimension           | Verdict |
| ------------------- | ------- |
| Plan Adherence      | PASS    |
| Scope Discipline    | PASS    |
| Safety & Quality    | PASS    |
| Architecture        | WARNING |
| Pattern Consistency | PASS    |
| Success Criteria    | PASS    |

All automated criteria pass, and CI passed on `ca97a10`.

## Findings

### F1 — A note written as `- FR-003: …` counts as a second definition

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Architecture
- **Location**: contract "Projects, PRDs and roadmaps"
- **Detail**: `- FR-003: sharing is not in the MVP.` under `## Non-Goals` gives `id-duplicate`, so a correct PRD fails. Without the colon, or with the ID in bold, the same note is fine. When the note comes first, it also counts as the definition, and a nice-to-have becomes a must-have. A note about a dropped ID that no line defines is `id-malformed`.
- **Fix A ⭐ Recommended**: Keep the rule. In S-01, say in the contract and in `/sdd-prd` that a note must not start with an ID and a colon, for example `- Not in the MVP: FR-003.`
  - Strength: Two lines in the format of a definition stay an error, so a real second requirement is never taken for a note.
  - Tradeoff: Someone who writes such a note by hand has to reword it.
  - Confidence: HIGH — the error is clear and nothing is lost.
  - Blind spot: How often people write such notes by hand.
- **Fix B**: Treat an FR line without a priority as a note when another line with the same ID has one.
  - Strength: These notes just work.
  - Tradeoff: When two different requirements share an ID by mistake, the one without a priority is ignored silently, although it should count as a must-have.
  - Confidence: MEDIUM — it weakens the rule that a missing priority counts as must-have.
  - Blind spot: None significant.
- **Decision**: ACCEPTED — keep the rule, Fix A in S-01 (see `follow-ups/review-fixes.md`)

### F2 — The contract doesn't say that the Covers line must match exactly

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Architecture
- **Location**: contract "Plan"
- **Detail**: `**Covers:** FR-002` and `- **Covers**: FR-002` count as no coverage. No sample or sentence says so, so two tools could disagree. The checker gives an error, not a false `pass`.
- **Fix**: S-01, which makes `/sdd-plan` write the line, also states the exact form and adds a sample.
- **Decision**: ACCEPTED — see `follow-ups/review-fixes.md`

### F3 — Three rules have no sample

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: `fixtures/tracing/`
- **Detail**: A change in no roadmap that names an untraced project, `Nice-to-have` with a capital, and `\|` inside a table cell. Breaking one of them makes a correct folder fail. The contract doesn't mention `\|`.
- **Fix**: S-02 adds a sample for each and the sentence about `\|`.
- **Decision**: ACCEPTED — see `follow-ups/review-fixes.md`

### F4 — Small differences and limits that the CLI should settle

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Architecture
- **Location**: `skills/sdd-roadmap/SKILL.md:150`, contract "Reading files"
- **Detail**: `/sdd-roadmap` accepts `priority:` in lower case, while tracing treats it as missing. A code block that is never closed hides the requirements after it, which is a deliberate rule.
- **Fix**: S-01 makes `/sdd-roadmap` and the contract agree. S-02 considers a finding for a code block that is never closed.
- **Decision**: ACCEPTED — see `follow-ups/review-fixes.md`

### F5 — A folder without read permission gives the exit code for `fail`

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: `scripts/validate-tracing-samples.py` `main`
- **Detail**: Files that can't be read give exit code 2, but folders give a traceback and 1. This is a test aid, and the case is remote. It was not reproduced.
- **Fix**: S-02 uses a separate exit code for both.
- **Decision**: ACCEPTED — see `follow-ups/review-fixes.md`

### F6 — The plan brief lists a problem that is fixed

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Plan Adherence
- **Location**: `plan-brief.md`
- **Detail**: It says `/sdd-init` can mark a per-app folder as flat. That was fixed in v0.6.1, as `plan.md` says.
- **Fix**: Note it with the follow-ups.
- **Decision**: ACCEPTED — see `follow-ups/review-fixes.md`
