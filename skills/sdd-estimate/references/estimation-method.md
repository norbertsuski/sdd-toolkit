# Estimation method

How `/sdd-estimate` turns gaps into weeks. The default values here are starting points chosen for this skill, not measured facts. Replace them with the team's own numbers as soon as `calibration.md` has some.

## The unit: focused days

Best, Likely and Worst are **focused days**: days one developer who knows this codebase spends only on this item. A focused day includes writing the code, its automated tests, and getting it through code review.

A calendar week holds fewer than five focused days, because of meetings, support and other work. The `Days per week` column in `## Capacity` holds that number. The default is 3.5. Use the team's number when it is known.

Apply this reduction once. Do not also pad the items for meetings.

## Step 1: Find comparable work

Look for one to three finished pieces of work that resemble this request or its largest part. Use the first source that gives an answer:

1. **`$CONTEXT_ROOT/estimates/calibration.md`**: recorded actuals. The best source.
2. **The user**: durations they remember.
3. **Merged pull requests**: for the most similar feature found in the code, find the pull requests that built it (`gh pr list --state merged --search "<term>" --json number,title,createdAt,mergedAt,additions,changedFiles`, or the host's equivalent).
4. **Git history**: `git log --format='%h %ad %an %s' --date=short -- <paths of the similar feature>`. Read the first and last date of the building period, the number of distinct days with commits, and the number of authors.
5. **Archived changes**: `created` and `archived_at` in `$CONTEXT_ROOT/archive/*/change.md`.

Sources 3 to 5 show elapsed time, not effort:

- The span from first to last date includes waiting and other work, so it is usually longer than the effort.
- The number of days with commits misses days without a commit, and squash merging can shrink it to one. Treat it as a minimum.
- Work done mostly by an AI agent, or by a team of another size, is comparable only if the new work will be done the same way. Say so when it is not.

To compare actuals given in calendar weeks with focused days, multiply by the developers and by `Days per week`.

Write what you used under `## Calibration`. With no usable comparison, write "none found". The overall confidence is then at most medium.

When `calibration.md` holds three or more rows with both an estimate and an actual for a platform, compute the typical ratio of actual to estimate (the middle value). If it is above 1.2 or below 0.8, adjust Likely and Worst of that platform's items by it, and say so. Do not adjust Best upwards past Likely.

## Step 2: Split into items

- One platform per item. An item that spans frontend and backend is two items.
- Each item is something a developer would recognise as a piece of work, such as "Filter panel with saved filters", not "Frontend work".
- Likely is at most 5 days. Larger items hide unknowns, so split them.
- `Covers` names the requirements the item serves. Use `all` for work that serves the whole feature.
- Do not create items for behaviour that already exists.

**Work around the coding.** Add these per platform where they apply. Items of about a day or less may be combined into one:

| Item | Add it when |
| --- | --- |
| Integration between platforms | More than one platform has work. Add it on the client side. |
| Fixing what testing finds | Always. |
| Rollout: feature flag, migration run, monitoring, store release | The change needs any of these. |
| Technical investigation | An unknown must be resolved before the rest can be built. |
| Setting up automated tests | The affected area has no test setup and the team expects tests. |
| Regression work in shared code | The change touches code that other features use. |

As a default check on each platform, these items together are usually 25 to 50 percent of the coding days. If yours are below 25 percent, add what is missing or write down why this work needs less.

Do not add a general safety buffer. Uncertainty belongs in Worst.

## Step 3: Size each item

| Value | Meaning |
| --- | --- |
| Best | Only about 1 time in 10 would it be quicker. |
| Likely | The most probable result, with ordinary small problems. |
| Worst | Only about 1 time in 10 would it take longer. |

Size from the comparable work and the code you read: how many places change, whether a pattern exists to copy, how well the area is tested, and what depends on it. Start with Likely. Then name the specific thing that could go wrong, and set Worst to the result if it does.

**Confidence sets how wide the range must be.** The script rejects ranges that are too narrow:

| Confidence | Use when | Worst is at least |
| --- | --- | --- |
| `high` | The code was read, the requirement is clear, and there is a pattern to copy or the change is trivial. | Likely |
| `medium` | The code was read, but there is no direct pattern or the area is risky to change. | 1.5 x Likely |
| `low` | The requirement is `unclear`, the code is `unseen`, or an outside party is involved. | 2 x Likely |

For an `unclear` requirement, size Likely for the reading you assume and Worst for the larger reading. Write the assumption under `## Assumptions` and the question under `## Open questions`.

**For an `unseen` platform**, every item has low confidence. Size Likely as if the app already has the surrounding screens that the request treats as existing, and Worst as if it does not. Assume one mobile app unless something shows separate iOS and Android apps. List both assumptions, and name the missing code under `## Open questions`.

**`Unblocks others`** is `yes` only when developers on another platform cannot usefully start before the item is done. Agreeing on an API contract usually unblocks them, so split that into its own small item and mark only that one. If a mock lets them start at once, use `no`.

## Step 4: Set the capacity

One row per platform in `## Capacity`.

- **Developers**: how many will really work on this at the same time. The default is 1. Do not count more people than there are items that can run in parallel.
- **Days per week**: focused days per developer per calendar week. The default is 3.5.

Both defaults are assumptions, so list them under `## Assumptions` when you use them.

Waiting time is not effort: store review, approvals by another team, a fixed release date. The script does not know about it. List it under `## Not included`, with its usual length if known.

## How the totals are computed

`rollup-estimate.sh` does this, for the whole estimate or with `--without` for a smaller scope. It is described here so that people can check it.

1. **Expected days per item** = 0.3 x Best + 0.4 x Likely + 0.3 x Worst. It is above Likely when the risk is mostly on the slow side, which is normal.
2. **Expected total** = the sum of the expected days.
3. **Low and high totals.** Adding every Worst assumes that everything goes wrong at once. Treating items as independent assumes that problems cancel out. The script takes the middle (a correlation of 0.5). With `d` as each item's distance from its expected days to its Worst: high = expected + sqrt(0.5 x sum of d² + 0.5 x (sum of d)²). Low works the same way with Best.
4. **Person-weeks** = focused days / days per week.
5. **Calendar weeks per platform** = person-weeks / developers, but never shorter than the longest single item.
6. **Start to finish** = platforms work in parallel. Each one first waits for the items marked `Unblocks others` on the other platforms. The slowest platform decides.
7. Weeks are rounded up to the next half week.

Because of steps 3 and 7, the platform rows do not add up exactly to the last row.

## Overall confidence

Use the lowest level that applies:

- **low**: a platform with work is `unseen`, or items with low confidence make up more than a third of the expected days.
- **medium**: no comparable past work was found, or an open question could move the total by more than a quarter.
- **high**: none of the above.
