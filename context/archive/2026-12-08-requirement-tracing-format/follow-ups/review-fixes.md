# Follow-ups from the final review

The final review of `requirement-tracing-format` approved the change and left these points for later. Details are in `reviews/impl-review.md`. The plan's "Follow-ups Before Anyone Can Opt In" also still applies.

When a point changes the contract, change the samples and `scripts/validate-tracing-samples.py` with it.

## For S-01 (`trace-requirements-to-plan`)

- [ ] **Notes that start with an ID (F1):** say in the contract and in `/sdd-prd` that a note must not start with an ID and a colon, because it then counts as a definition. Suggest `- Not in the MVP: FR-003.` and, for a requirement that is gone, `- Dropped: FR-009.` The rule itself stays, so that two requirements with the same ID are always an error.
- [ ] **Exact Covers line (F2):** say in the contract that only a line that starts with `**Covers**:` counts, and add a sample with `**Covers:**`.
- [ ] **Lower-case `priority:` (F4):** `/sdd-roadmap` accepts it and tracing doesn't. Make them agree.

## For S-02 (`report-uncovered-requirements`)

- [ ] **Rules without a sample (F3):** add a change in no roadmap that names an untraced project, `Nice-to-have` with a capital, and `\|` inside a table cell. Say in the contract that `\|` is text.
- [ ] **Code block that is never closed (F4):** it hides the requirements after it. Consider a finding for it.
- [ ] **Exit codes (F5):** a file or folder that can't be read must not give the exit code for `fail`.

## Already done

- **`/sdd-init` and per-app folders (F6):** `plan-brief.md` still lists this as open. It was fixed in v0.6.1.
