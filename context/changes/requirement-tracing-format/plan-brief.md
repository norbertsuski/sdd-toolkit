# Requirement Tracing Format — Plan Brief

> Full plan: `context/changes/requirement-tracing-format/plan.md`

## What & Why

Requirements get lost because their IDs stop at the roadmap: a change and its plan have nowhere to record them. This change defines one format for carrying requirement IDs from the PRD to the plan, with sample folders that show the right answer for each case. It is roadmap item F-01, and the later tracing work builds on it.

## Starting Point

Roadmap items already list PRD references. `change.md` and `plan.md` have no field for them, a change doesn't name its project, and the repo has no sample `context/` folders.

## Desired End State

A maintainer building the CLI or updating a skill can read one contract, run against 15 sample folders and know whether their work is right. Folders that haven't opted in behave exactly as they do today.

## Key Decisions Made

| Decision | Choice | Why | Source |
| --- | --- | --- | --- |
| Opt-in | `tracing: 1` and `tracing_since: <date>` in `.sdd.yml` | Already committed and shared by the team, and older skills ignore extra keys | Plan |
| Changes without a list | Exempt if created on or before the opt-in date, otherwise an error | Old work never fails, but a forgotten list is caught | Plan |
| Changes without a PRD | Define the format now: own requirements, or none with a reason | Small fixes need a valid form from day one; S-04 still builds the support | Plan |
| `own` or `none` on a roadmap change | Passes only when the roadmap item has no FR or US | Neither form can be used to skip a PRD requirement | Plan review |
| Folder layouts | Flat and per-app folders can both opt in | No migration tool exists for per-app folders | Plan |
| What is traced | FR and US; each US counts as must-have | Acceptance criteria written only in stories are checked too | Plan |
| Plan coverage | An optional `**Covers**:` line in each phase | Matches the existing `**Depends on**:` line and stays with the phase | Plan |
| Reach | Every link from PRD to plan; unstarted items are not gaps | A requirement can't be lost at any step | Plan |
| Outdated IDs | Error when work could be lost, otherwise a warning | Harmless roadmap edits don't break work in progress | Plan |
| Proof | A test-only Python checker in CI | Shows the rules can be implemented and the expected results are right | Plan |
| Coverage is not proof | `pass` never means the code is done | FR-004 is an early warning; review still checks the code | PRD |

## Scope

**In scope:**

- The contract, `skills/sdd-shape/references/requirement-tracing.md`
- Wording fixes in two documents that say `.sdd.yml` holds only `layout:`
- 15 sample folders with expected results
- The test-only checker, its CI step and the maintainer guide

**Out of scope:**

- Skills that write or read the new fields, and the opt-in command (S-01)
- The CLI (F-02, S-02)
- Waivers (S-03) and requirement IDs in PRDs for existing systems (S-06)
- Splitting one roadmap item across several changes
- A plugin version bump

## Architecture / Approach

The contract defines the fields, the rules and 21 result codes. Each sample pairs a small `context/` folder with a plain-text expected result written by hand. The checker applies the rules to each sample and compares. The CLI will later run against the same samples, whatever language it uses.

Samples store their marker as `sdd.yml`, without the dot. Otherwise every skill would offer them as real context folders.

## Phases at a Glance

| Phase | What it delivers | Key risk |
| --- | --- | --- |
| 1. Write the format contract | The rules, and two corrected documents | An ambiguous rule spreads to every later slice |
| 2. Build the sample folders | 15 samples with expected results | A wrong expected result, until Phase 3 checks it |
| 3. Check the samples in CI | The checker, its CI step and the maintainer guide | The checker turning into a second CLI |

**Prerequisites:** an updated `main` (v0.5.1 is merged), with `CLAUDE.md` and `context/` committed before or with Phase 1.
**Estimated effort:** about 2-3 sessions across 3 phases.

## Open Risks & Assumptions

- If someone overwrites `prd.md` and renumbers its requirements, the same ID can mean something new. The format can't detect that.
- A list forgotten on the opt-in day itself is not caught.
- `/sdd-roadmap` finds only `prd.md` by default, so it can't clear a gap caused by a newer `prd-vN.md`. S-01 has to fix this before anyone can opt in.
- `/sdd-init` can mark a per-app folder as flat, which would silently turn its checks off. That needs a separate fix before S-01.
- Stories often restate FRs, so plans may list the same work under both.
- `sdd-pm-toolkit` has its own copy of the text saying `.sdd.yml` holds only `layout:`. Its skills ignore the new keys, but that text will be out of date.
- The checker duplicates logic the CLI will have. Retire it once the S-02 CLI passes the same samples.

## Success Criteria (Summary)

- Every sample gives its expected result in CI, and every result code is exercised.
- Old folders and older changes never fail.
- Someone can work out a sample's result from the contract alone.
