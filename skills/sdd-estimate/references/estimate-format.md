# Estimate file format

`/sdd-estimate` writes one file per request: `$CONTEXT_ROOT/estimates/<slug>.md`. A complete example is in `example-estimate.md`. Keep the headings in English and in this order, also when the text is in another language: the script and `/sdd-plan` look for them.

## Frontmatter

```yaml
---
estimate: <slug>
title: <name of the feature>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
confidence: high | medium | low
sources:
  - <path, link or "pasted text">, <version or date read>
repos:
  - <path or name> @ <short commit>
app: <app>   # legacy roots only, omit for flat roots
---
```

## Sections

| Heading | Content |
| --- | --- |
| `## Answer` | Understandable on its own, without technical terms. One sentence with the start-to-finish weeks, a table with one row per platform, whether backend support is needed, and the confidence with its main reason. If a deadline was given: whether it fits, and which cuts would help. |
| `## Request` | Two to four sentences on what is being asked. |
| `## Gaps` | One row per requirement: ID, requirement, where the source says it (or `implied`), a verdict per platform, evidence. |
| `## Backend support` | `Yes`, `No` or `Unknown`, then each endpoint, field, event, permission or migration: what exists and what must be added or changed. |
| `## Affected code` | Per platform: the files or modules that change, and other features that depend on them. |
| `## Capacity` | Table read by the script. |
| `## Work items` | Table read by the script. |
| `## Calculation` | The script's output, unchanged. |
| `## Calibration` | The past work used for comparison and how it compares, or "none found". |
| `## Assumptions` | What was taken as true without confirmation. Mark defaults as defaults. |
| `## Not included` | Work and waiting time outside these numbers: excluded requirements, design, store review, work by other teams. |
| `## Open questions` | Each with its effect on the estimate, largest first. |
| `## History` | Only after a re-estimate: date, expected weeks, range, what changed. |

Leave out a platform that has no work from `## Capacity` and `## Work items`, but keep its row in `## Answer` with the reason.

## Tables read by the script

The header cells must match exactly, in this order.

`## Capacity`:

```markdown
| Platform | Developers | Days per week |
| --- | --- | --- |
```

`## Work items`:

```markdown
| ID | Platform | Work item | Covers | Best | Likely | Worst | Confidence | Unblocks others |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
```

- `Platform` is the same word in both tables: `frontend`, `backend`, `mobile`, or `ios` and `android`.
- `Best`, `Likely`, `Worst` are focused days as plain numbers with a decimal point: `0.5`, `3`.
- `Confidence` is `high`, `medium` or `low`. `Unblocks others` is `yes` or `no`.
- Write a literal pipe inside a cell as `\|`.

## calibration.md

`$CONTEXT_ROOT/estimates/calibration.md` collects how long finished work really took. Create it with the first recorded actual. Add rows, never rewrite old ones.

```markdown
# Calibration

| Date | Work | Platform | Estimated weeks | Actual weeks | Developers | Note |
| --- | --- | --- | --- | --- | --- | --- |
```

- Both week columns are calendar weeks for that platform. `Estimated weeks` is the expected value, or `-` when there was no estimate.
- `Note` holds what explains the difference, such as added scope. Do not name people.
