---
project: 'SDD Core'
context_type: brownfield
delivery_mode: product-feature
product_type: other # existing agent-skill plugin; this change adds a cli surface
target_scale:
  users: small
timeline_budget: null
created: 2026-12-08
updated: 2026-12-08
checkpoint:
  current_phase: 8
  phases_completed: [1, 2, 3, 4, 5, 6, 7]
  gray_areas_resolved:
    - topic: "defects found during the comparison"
      decision: "fixed in a separate release before this project; not part of its scope"
    - topic: "OpenSpec advantages to adopt"
      decision: "CLI, requirement tracing, living specs, project configuration; fast path for small changes not selected"
    - topic: "main problem (tie-breaker)"
      decision: "requirements get lost between PRD and what gets built"
    - topic: "primary user"
      decision: "the maintainer, and also developers on a team"
    - topic: "must preserve"
      decision: "existing context/ folders, skills usable without the CLI, multi-agent runs and resume"
    - topic: "access model"
      decision: "no change; local files, git permissions and reviews"
    - topic: "CLI role"
      decision: "reports state, validates and does mechanical edits (create change, assign IDs, archive); agents write content"
    - topic: "missed must-have requirement at review"
      decision: "blocks approval until built or waived with a recorded reason"
    - topic: "Codex and Cursor copies"
      decision: "copied skills keep working as they do today"
    - topic: "when the living spec is updated"
      decision: "before review, in the same pull request as the code"
    - topic: "proof of success"
      decision: "review blocks a change with a deliberately omitted must-have every time across repeated runs"
    - topic: "brownfield PRD requirement IDs"
      decision: "new brownfield PRDs get FR IDs and priorities; old PRDs stay valid but untraced"
    - topic: "changes without a PRD"
      decision: "requirements are listed in the change itself and review checks that list"
    - topic: "living spec layout"
      decision: "one spec per capability"
    - topic: "project configuration"
      decision: "project background and rules per document; hooks and custom workflows not selected"
    - topic: "running without the CLI"
      decision: "everything that works today still works; new tracing and spec checks need the CLI, and skills say when they are skipped (asked twice, same answer)"
    - topic: "validation in users' CI"
      decision: "promoted from nice-to-have to must-have"
    - topic: "core rule"
      decision: "approve only when every assigned must-have is shown to be built or waived by a person; plan and safety checks still apply"
    - topic: "must-have reported as not verified"
      decision: "blocks until there is evidence or a person confirms they checked it"
    - topic: "requirement IDs in living specs"
      decision: "own permanent ID, never changed or reused, linked to the source PRD"
    - topic: "CLI platforms"
      decision: "macOS and Linux; Windows through WSL"
    - topic: "deadline and scale"
      decision: "no deadline; the maintainer or a handful of people"
    - topic: "number of proof runs"
      decision: "10 of 10"
  frs_drafted: 18
  quality_check_status: accepted
---

# SDD Core: shape notes

## Seed idea

User's words, verbatim:

> check https://github.com/Fission-AI/OpenSpec/ and compare it to the current SDD Toolkit state: what OpenSpec do better than SDD Toolkit? What could be improved?

> I'd like to have some kind of CLI too that will make work more deterministic, like in the openspec. let's start shaping session based on all findings

## Input findings (research, not decisions)

From reading OpenSpec 2.3.0 and sdd-toolkit 0.5.0 on 2026-12-08. Neither workflow was run.
An item becomes scope only when a later section records the user's decision.

1. **Requirement tracing.** FR/US IDs stop at the roadmap (`PRD refs`). Plan, implement and
   impl-review do not instruct the agent to read the PRD, so a plan that misses a requirement can
   pass review. OpenSpec's verify skill checks requirements and scenarios against code and tests.
2. **Living specs.** OpenSpec keeps current behaviour in `specs/<capability>/spec.md` and folds
   each change's delta in at archive. `/sdd-archive` only moves the folder and closes the roadmap item.
3. **State handled by code.** OpenSpec has `status --json` and `validate`, usable by agents and CI.
   Toolkit skills derive state from prose; the two repo scripts check the plugin, not users' `context/`.
4. **Small changes.** OpenSpec drafts a change in one step. `/sdd-plan` asks 4–6 questions even at
   LOW complexity.
5. **Project configuration.** OpenSpec supports project context, per-artifact rules, custom
   workflows and lifecycle hooks. `.sdd.yml` holds only `layout`.
6. **Adoption.** OpenSpec has an installer for 30+ tools, a docs site and guided onboarding. The
   toolkit has no worked example, and Codex/Cursor installs are manual copies with no update path.

Caution from OpenSpec: its merge by requirement name needed 46 fix commits since June and is being
reconsidered (https://github.com/Fission-AI/OpenSpec/issues/2033).

Toolkit strengths with no equivalent found in OpenSpec's shipped skills: discovery and PRD, roadmap
dependencies, stack selection, TDD/E2E, multi-agent runs with resume, safety review, plain mode.

## Current System

Read from the repo, not stated by the user:

- sdd-toolkit 0.5.0: a Claude Code plugin with 28 Markdown skills covering idea, PRD, roadmap, plan,
  implement and review, plus a few shell helpers. No application code and no runtime CLI.
- Artifacts are Markdown files under the user's `context/` folder. Agents derive state from them.
- Two shell scripts run in CI. They check the plugin repo, not users' artifacts.
- Distributed through a Claude Code marketplace; copied by hand into Codex and Cursor.

## Vision & Problem Statement

Requirements get lost: what was agreed in the PRD is not checked against what gets built. This is
the main problem and the tie-breaker when scope choices conflict.

The change brings four OpenSpec advantages into sdd-toolkit: a CLI that makes the work more
deterministic, requirement tracing, living specs and project configuration.

Motivation, in the user's words: "I honestly don't know, I wanted to get advantages of the openspec
and make them into sdd-toolkit". No specific failure in use was reported. The evidence for the
problem is the comparison above, not an observed incident.

## User & Persona

Primary: the toolkit's maintainer ("me"), and also developers on a team.

## Constraints & Preserved Behavior

- Existing `context/` folders keep working without a forced upgrade.
- Everything that works today still runs when the CLI is not installed. New tracing and spec checks need it.
- `/sdd-run` and `/sdd-project-run` still resume interrupted work from the files on disk.
- Skill folders copied by hand into Codex and Cursor keep working as they do today.

## Access Control

No changes planned; current model preserved. There are no accounts or roles. The CLI works on local
files, and git permissions and reviews decide who can change what.

## End-to-end flow

Proposed from the user's earlier choices and accepted by the user:

1. `/sdd-roadmap` assigns PRD requirements to a slice, as today.
2. Creating the change carries those requirement IDs over.
3. `/sdd-plan` says which phase covers each requirement and drafts how the living spec will change.
4. The CLI reports any requirement with no coverage.
5. Implementation runs as today.
6. The living spec is updated before review, in the same pull request as the code.
7. Review checks each requirement against the code and tests. A missed must-have blocks approval
   unless someone waives it with a reason.
8. The change is merged, then archived.

Accepted tradeoff: parallel changes to the same spec may conflict in git, where it is visible.

## Success Criteria

### Primary

- Given a change with a must-have requirement deliberately left out, review blocks it in 10 of
  10 repeated runs.

### Secondary

- Teams can run the CLI's validation on every pull request in their own repos. (Later made a
  must-have requirement, FR-012.)

### Guardrails

- A spec update never drops or overwrites a requirement without showing it.
- Projects without requirement IDs or living specs never fail the new checks just because they
  predate them.
- The normal flow asks the user no more questions than today, except when a requirement is missed.
- The CLI works offline and collects no usage data.
- Everything under "Constraints & Preserved Behavior" still holds.

## Functional Requirements

Formatted from the user's decisions above and revised in the challenge round.

### Requirement tracing

- FR-001: Developer can write a PRD for an existing system whose scope items have requirement IDs and priorities. Priority: must-have. Change: modified
  > Socrates: Counter-arguments considered: the shared format could drift from sdd-pm-toolkit;
  > numbering preserved items adds noise. Resolution: kept as written.
- FR-002: Developer can create a change that carries over its roadmap slice's requirement IDs. Priority: must-have. Change: modified
  > Socrates: Counter-argument: copied IDs go stale when the PRD or roadmap changes.
  > Resolution: kept; validation must report the mismatch.
- FR-003: Developer can list requirements in the change itself when it has no PRD, or state that it has no behaviour to trace. Priority: must-have. Change: new
  > Socrates: Counter-argument: too heavy for tiny fixes. Resolution: revised; a change may state
  > that it has no behaviour to trace.
- FR-004: Developer can see which plan phase covers each requirement. Priority: must-have. Change: new
  > Socrates: Counter-argument: a mapping isn't proof. Resolution: kept as an early warning only;
  > review must still check the code itself.
- FR-005: Reviewer can check each requirement against code and tests, with every verdict citing evidence or saying "not verified", and a missed must-have blocks approval. Priority: must-have. Change: modified
  > Socrates: Counter-argument: the reviewer can be wrong. Resolution: revised; every verdict cites
  > code or a test, or says "not verified".
- FR-006: Person can waive a missed must-have by recording a reason; an unattended run stops instead. Priority: must-have. Change: new
  > Socrates: Counter-argument: agents could waive their own gaps. Resolution: revised; only a
  > person can waive.

### Living specs

- FR-007: Developer can read what the system does now in specs organized by capability, which state that they cover only traced changes. Priority: must-have. Change: new
  > Socrates: Counter-argument: specs drift from the code through edits made outside the workflow.
  > Resolution: revised; a spec covers only traced changes and says so.
- FR-008: Developer can draft a spec update during planning and include it in the same pull request as the code. Priority: must-have. Change: new
  > Socrates: Counter-argument: the draft may be outdated by the time the code is built.
  > Resolution: kept; review checks the final spec against the code, not the draft.

### CLI

- FR-009: Developer or agent can get the current state of changes from the CLI. Priority: must-have. Change: new
  > Socrates: Counter-argument: the CLI and the skills could disagree about state. Resolution:
  > kept; both must give the same answer on a shared set of test cases.
- FR-010: Developer or agent can validate a `context/` folder with the CLI, including requirements with no coverage. Priority: must-have. Change: new
  > Socrates: Counter-argument: valid isn't correct. Resolution: kept; results say what was checked
  > and never claim the work is done.
- FR-011: Developer or agent can create a change, assign IDs and archive a change with the CLI, which refuses when unsure and never overwrites existing files. Priority: must-have. Change: new
  > Socrates: Counter-argument: a bug could damage real work. Resolution: revised; the CLI refuses
  > when unsure and never overwrites existing files.
- FR-012: Team can run the CLI's validation on every pull request in its own repo. Priority: must-have. Change: new
  > Socrates: Counter-argument: without CI, nothing enforces the rules when someone skips the
  > review. Resolution: promoted from nice-to-have to must-have.

### Project configuration

- FR-013: Team can have every skill use its project background, by pointing to existing files such as CLAUDE.md or AGENTS.md instead of repeating them. Priority: must-have. Change: new
  > Socrates: Counter-argument: CLAUDE.md and AGENTS.md already do this, and a third place may
  > contradict them. Resolution: revised; the configuration points to those files.
- FR-014: Team can set extra rules per document type, such as PRDs, plans or reviews, which can only add to the built-in checks. Priority: must-have. Change: new
  > Socrates: Counter-argument: rules could disable checks. Resolution: revised; rules can only add
  > to the built-in checks.

### Preserved

- FR-015: Developer can keep using an existing `context/` folder with today's features without a forced upgrade; new features need an opt-in upgrade. Priority: must-have. Change: preserved
  > Socrates: Counter-argument: old formats live forever. Resolution: revised; old folders keep
  > today's features, and new ones need an opt-in upgrade.
- FR-016: Developer can run everything that works today without the CLI installed; new tracing and spec checks need the CLI, and skills say clearly when they are skipped. Priority: must-have. Change: preserved
  > Socrates: Counter-argument: written fallbacks for CLI-backed steps can drift. Resolution:
  > revised; only today's steps work without the CLI.
- FR-017: Developer can resume an interrupted `/sdd-run` or `/sdd-project-run` from the files on disk. Priority: must-have. Change: preserved
  > Socrates: Challenges offered, not answered: runs started before the upgrade have no requirement
  > list; a resumed run might ignore an earlier waiver. Kept as written; see Open Questions.
- FR-018: Developer can use skill folders copied into Codex or Cursor as they do today. Priority: must-have. Change: preserved
  > Socrates: Challenges offered, not answered: copies won't include the CLI; old copies may misread
  > upgraded folders. Kept as written; see Open Questions.

## User Stories

### US-01: Review catches a missed requirement

- **Given** a change assigned a must-have requirement that was not built
- **When** the developer runs the review
- **Then** the review names the requirement and blocks approval until it is built or a person
  waives it with a recorded reason

Before: review compared the code with the plan only, so a requirement missing from the plan could
pass.

## Business Logic

A change is approved only when every must-have requirement assigned to it is shown to be built or
has been waived by a person.

Current rule: review approves a change when the code matches its plan. The new rule is added to
today's plan and safety checks; it does not replace them.

A must-have reported as "not verified" counts as missing until there is evidence or a person
confirms they checked it.

Each requirement in a living spec has its own permanent ID, which never changes or gets reused, and
a link to the PRD it came from.

## Non-Functional Requirements

- The CLI works on macOS and Linux. Windows users can use it through WSL.
- The CLI works offline, and no usage data leaves the user's machine.
- No CLI command overwrites an existing file.
- The normal flow asks the user no more questions than today, except when a requirement is missed or
  can't be verified.

## Non-Goals

- No hooks or custom workflows: teams can't add actions around steps or reorder the process.
- No automatic spec merging: agents edit spec text and the CLI checks the result. This kind of merge
  is what caused OpenSpec trouble.
- No tool to document a whole existing system up front: specs grow one change at a time.

## Open Questions

1. **How do runs started before the upgrade resume, and are waivers kept on resume (FR-017)?** Owner: user. Block: no.
2. **How do Codex and Cursor copies get the CLI, and what happens when an old copy meets an upgraded folder (FR-018)?** Owner: user. Block: no.
3. **Is a fast path for small changes a later project or ruled out?** It was neither selected for scope nor marked as a non-goal. Owner: user. Block: no.
4. **What does "never overwrites existing files" allow (FR-011)?** Archiving has to update `change.md` and the roadmap, so the CLI needs some edits to existing files. Owner: user. Block: no.

## Quality cross-check

All elements present: access control, one-sentence business rule, project artifacts, non-goals and
preserved behavior. Timeline cost: n/a (product-feature).

## Forward: PRD generation

The 0.5.0 brownfield PRD format has no requirement IDs or priorities in `## Scope of Change`, which
is the gap FR-001 closes. When generating this project's PRD, keep the FR IDs and priorities so
`/sdd-roadmap` can reference them.
