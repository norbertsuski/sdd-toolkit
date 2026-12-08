<!-- IMPL-REVIEW-REPORT -->

# Implementation Review: Requirement Tracing Format

- **Plan**: `context/changes/requirement-tracing-format/plan.md`
- **Scope**: Full plan, 3 phases, up to commit `ada1b9c`
- **Date**: 2026-12-08
- **Verdict**: NEEDS ATTENTION
- **Findings**: 0 critical, 8 warnings, 1 observation

Two independent reviewers: one compared the work with the plan, the other tested the contract, checker and samples. The first worked out `upgraded-complete`, `incomplete`, `drifted` and `two-projects` from the contract alone and got the recorded results.

## Verdicts

| Dimension           | Verdict |
| ------------------- | ------- |
| Plan Adherence      | PASS    |
| Scope Discipline    | PASS    |
| Safety & Quality    | WARNING |
| Architecture        | WARNING |
| Pattern Consistency | WARNING |
| Success Criteria    | PASS    |

All automated criteria were run again and pass.

## Findings

### F1 — A roadmap item can look started because of another project's change

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Safety & Quality
- **Location**: `scripts/validate-tracing-samples.py:328`, contract "Results"
- **Detail**: When two roadmaps use the same Change ID, a change for one project hides `item-not-started` for the other. The contract doesn't say whose change counts.
- **Fix**: An item has an active change when a change with its Change ID belongs to that project, or when `project_slug` doesn't settle which project it belongs to. Update the checker and make the shared item in `two-projects` open.
  - Strength: Follows the existing rule for which project a change belongs to.
  - Tradeoff: Adds one line to an expected result.
  - Confidence: HIGH — both reviewers found it and it was reproduced.
  - Blind spot: None significant.
- **Decision**: FIXED

### F2 — Two rules conflict when a Change ID is in several roadmaps

- **Severity**: ⚠️ WARNING
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Architecture
- **Location**: contract "Change" and "Which project a change belongs to"
- **Detail**: A change in a traced roadmap must have that project's `project_slug`. With two traced roadmaps, that is impossible.
- **Fix**: Apply the rule to the project that the change belongs to, and report `project-invalid` when several roadmaps have the change and `project_slug` names none of them.
- **Decision**: FIXED

### F3 — An untraced project could still cause errors

- **Severity**: ⚠️ WARNING
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Architecture
- **Location**: contract "Projects, PRDs and roadmaps"
- **Detail**: Read literally, an `own` change in an untraced project gets `change-gap` for its roadmap item, and a duplicate ID in an untraced PRD is an error. The checker reports neither, which is the intent.
- **Fix**: State that an untraced PRD gets `project-untraced` and no other finding, and that its roadmap only shows which project a change belongs to. Add samples for both.
- **Decision**: FIXED

### F4 — Some comments and code blocks can hide a requirement

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Safety & Quality
- **Location**: `scripts/validate-tracing-samples.py:94`, contract "Reading files"
- **Detail**: A `<!--` in inline code followed later by a real comment hides every requirement between them, which can turn `fail` into `pass`. A code block that starts on a list item's own line hides the rest of the file. The contract doesn't define either case, or blocks and comments that are never closed.
- **Fix**: Define them: comment marks in inline code are text, a code block may start on a list item's line, an unclosed code block runs to the end of the file, and an unclosed comment is text. Fix the checker and add a sample.
  - Strength: Closes a way to lose a requirement without any sign.
  - Tradeoff: An unclosed comment differs from how GitHub shows it. Reading it as text can't hide a requirement.
  - Confidence: HIGH — reproduced.
  - Blind spot: Other unusual Markdown is still possible.
- **Decision**: FIXED

### F5 — The contract leaves some file details open

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Architecture
- **Location**: contract "Reading files", "Opt-in" and "Projects, PRDs and roadmaps"
- **Detail**: Not defined: the file encoding, a key that appears twice, empty and `null` values, quoted list entries, two priorities on one line, the shape of the roadmap table, and two rows with the same Change ID. Each could make two tools disagree.
- **Fix**: Files are UTF-8. The first of two keys counts. Empty and `null` mean missing. List entries may be quoted. The last priority on a line counts. The roadmap is the first table in its section, columns are found by name, outer pipes are optional, and a missing table has no items. Rows with the same Change ID are combined. `layout` is read as `context-resolution.md` says.
  - Strength: Settles these before S-01 and S-02 build on them.
  - Tradeoff: The contract gets about ten lines longer.
  - Confidence: MEDIUM — some choices are conventions, not the only right answer.
  - Blind spot: A standard YAML parser may treat a repeated key differently.
- **Decision**: FIXED

### F6 — The samples leave important rules untested

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Safety & Quality
- **Location**: `fixtures/tracing/`
- **Detail**: Wrong tools can pass all 11 samples. Examples: checking only the first app in a per-app folder, treating `tracing: abc` as not opted in, expanding ID ranges, not ignoring code blocks in PRDs, exempting an old change that has an invalid list, and reading `foundation/archive/`.
- **Fix**: Add the reviewer's "important" cases to existing samples where they fit, and add small samples for an invalid version and an invalid date. Leave out the remote corner cases.
  - Strength: The samples are what S-02 will be tested against.
  - Tradeoff: More lines in samples the maintainer already checked.
  - Confidence: HIGH — each gap was shown by breaking the checker.
  - Blind spot: No set of samples covers everything.
- **Decision**: FIXED

### F7 — CI doesn't notice when a rule's wording changes

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Pattern Consistency
- **Location**: `scripts/validate-tracing-samples.py:463`
- **Detail**: The checker compares only the result codes and severities with the contract. Reversing a rule in the text still passes. `validate-orchestration-evals.sh` requires exact sentences for this reason.
- **Fix A ⭐ Recommended**: Require a short list of key sentences in the contract.
  - Strength: Same approach as the existing orchestration check.
  - Tradeoff: Rewording one of those sentences also means editing the script.
  - Confidence: HIGH — the pattern already works in this repo.
  - Blind spot: Sentences not on the list can still change unnoticed.
- **Fix B**: Describe the limit in the script's header.
  - Strength: No upkeep.
  - Tradeoff: The contract can drift from the samples.
  - Confidence: MEDIUM — depends on people following `CLAUDE.md`.
  - Blind spot: None significant.
- **Decision**: FIXED via Fix A

### F8 — README lists only two of the three checks

- **Severity**: ⚠️ WARNING
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Pattern Consistency
- **Location**: `README.md`, "Contributing"
- **Detail**: It says to run the same checks as CI, but leaves out the new one.
- **Fix**: Add `python3 scripts/validate-tracing-samples.py`.
- **Decision**: FIXED

### F9 — The checker crashes on some files

- **Severity**: 🔵 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: `scripts/validate-tracing-samples.py:67`
- **Detail**: A file that isn't UTF-8 gives a traceback and exit code 1, which means `fail`. Unusual line separators in pasted text can split a line, and a symlink named `context` is refused.
- **Fix**: Name the unreadable file and exit 2, split lines only at line breaks, and check the folder name before following the link.
- **Decision**: FIXED
