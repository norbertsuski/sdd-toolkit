# Requirement tracing samples

Small `context/` folders with the result that a tracing check must give for each. Use them to test anything that reads the format, in any language. The rules are in [requirement-tracing.md](../../skills/sdd-shape/references/requirement-tracing.md).

## What each sample shows

| Sample | Shows | Result |
| --- | --- | --- |
| `old-flat` | A flat folder that has not opted in is left alone, even with a gap in it | `not-checked` |
| `old-per-app` | The same for a per-app folder | `not-checked` |
| `upgraded-complete` | Older changes, changes not planned yet, finished work and quoted examples don't fail a folder that opted in | `pass` |
| `upgraded-per-app` | One marker covers two apps, whose projects share a name but not requirements | `pass` |
| `two-projects` | `FR-001` in one project is not `FR-001` in another, a Change ID in two roadmaps belongs to the project it names, and PRD version 10 is newer than version 9 | `fail` |
| `no-prd` | Changes with their own requirements, or with none and a reason | `pass` |
| `incomplete` | Every error except an invalid opt-in, and an FR without a priority treated as a must-have | `fail` |
| `drifted` | Every warning, and no errors | `pass` |
| `prd-without-ids` | A PRD without FR IDs, and a PRD outside a project folder, are reported but never fail | `not-checked` |
| `newer-version` | A newer format version is not checked with version 1 rules | `not-checked` |
| `bad-opt-in` | An invalid opt-in is the only finding, even with a gap in the folder | `fail` |

## Use a sample

Samples store their marker as `context/sdd.yml`, without the dot. With the real name, every skill would offer them as context folders in this repo. Copy the sample to a temporary folder, rename the marker to `.sdd.yml` there, and run the check on the copy. Never commit a file named `.sdd.yml` here.

## Expected results

`expected-tracing.tsv` holds the exact result of the tracing check:

- The first line is `result`, a tab, and `pass`, `fail` or `not-checked`.
- Every other line is one finding with four fields separated by tabs: severity, code, file and ID. The file is relative to the sample's `context/` folder and uses the real name `.sdd.yml`. The ID is `-` when there is none.
- Findings are unique and sorted by byte order, as `LC_ALL=C sort` does. The file ends with a newline.

Write expected results by hand from the rules. Never paste in the output of the tool you are testing.

Another kind of check adds its own `expected-<check>.tsv` next to this one and uses the same folders.

## Change a sample

- Don't use a Change ID from this repo's own roadmap, because skills look changes up by ID.
- `/sdd-impl-review-ci` matches any `context/changes/**/plan.md`. If this repo ever runs it, exclude `fixtures/`, or it could review a sample plan instead of the real one.
