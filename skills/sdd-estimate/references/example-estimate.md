---
estimate: saved-search-alerts
title: Saved search alerts
created: 2026-12-08
updated: 2026-12-08
confidence: medium
sources:
  - docs/saved-search-alerts.pdf, read 2026-12-08
  - Figma export "Alerts v2" (6 screens), read 2026-12-08
repos:
  - web @ 4be21c9
  - api @ 91d07fa
  - mobile @ c02e6d1
---

# Estimate: Saved search alerts

## Answer

About **4 weeks** from start to finish, with a range of 2.5 to 6 weeks. The backend decides the length. Frontend and mobile work at the same time.

| Platform | Expected | Range | Main work |
| --- | --- | --- | --- |
| Frontend | 2 weeks | 1.5 to 2.5 | Alert setting, unsubscribe page |
| Backend | 4 weeks | 2.5 to 6 | Daily check for new results, alert email |
| Mobile | 1.5 weeks | 1 to 2 | Alert setting |

**Backend support: yes.** Searches can already be saved, but nothing checks them for new results or sends alerts.

**Confidence: medium.** The code was read on all platforms, but it is not decided how quickly alerts must arrive.

## Request

Users can save a search today. They should also be able to turn on alerts for it, choose daily or weekly, and get an email when new results appear. The mobile app shows the same setting.

## Gaps

| ID | Requirement | Source | Frontend | Backend | Mobile | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | Save a search | PDF p. 1 | exists | exists | exists | `web/src/search/SaveButton.tsx:22`, `api/src/searches/routes.ts:41`, `mobile/lib/search/save_button.dart:18` |
| R2 | Turn alerts on and choose daily or weekly | PDF p. 2, Figma 2-3 | missing | missing | missing | `api/src/searches/model.ts:12` has no alert field. Searched "alert", "notify", "frequency" in all three. |
| R3 | Send an email when there are new results | PDF p. 2 | n/a | unclear | n/a | Email sending exists at `api/src/mail/send.ts:30`. No job runs saved searches. The request does not say how quickly alerts must arrive. |
| R4 | Stop alerts from a link in the email | implied | missing | missing | n/a | Marketing emails have their own flow at `api/src/mail/unsubscribe.ts:9`. |

## Backend support

Yes.

- `PATCH /searches/:id` exists and must accept `alertFrequency` (`api/src/searches/routes.ts:67`).
- The `searches` table needs two columns: the frequency and the time of the last alert.
- A new scheduled job must run the saved searches and find new results.
- A new email template and an unsubscribe link are needed.

## Affected code

- **Frontend:** `web/src/search/` (saved search list and dialog), one new page for the unsubscribe link.
- **Backend:** `api/src/searches/`, `api/src/mail/`, `api/src/jobs/`. The weekly report also uses the job runner.
- **Mobile:** `mobile/lib/search/`.

## Capacity

| Platform | Developers | Days per week |
| --- | --- | --- |
| backend | 1 | 3.5 |
| frontend | 1 | 3.5 |
| mobile | 1 | 3.5 |

## Work items

| ID | Platform | Work item | Covers | Best | Likely | Worst | Confidence | Unblocks others |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W1 | backend | Alert setting: columns, migration, API contract | R2 | 1 | 1.5 | 2.5 | high | yes |
| W2 | backend | Scheduled job that finds new results | R3 | 3 | 5 | 10 | low | no |
| W3 | backend | Alert email and unsubscribe link | R3, R4 | 1.5 | 2 | 4 | medium | no |
| W4 | backend | Rollout behind a flag, monitoring of the job | R3 | 0.5 | 1 | 2 | medium | no |
| W5 | backend | Fixing what testing finds | all | 1 | 1.5 | 3 | medium | no |
| W6 | frontend | Alert setting in the dialog and the list | R2 | 2 | 3 | 4.5 | high | no |
| W7 | frontend | Unsubscribe page | R4 | 0.5 | 1 | 1.5 | high | no |
| W8 | frontend | Integration and fixing what testing finds | all | 1 | 1.5 | 3 | medium | no |
| W9 | mobile | Alert setting on the saved search screen | R2 | 1.5 | 2.5 | 4 | medium | no |
| W10 | mobile | Integration, fixes, store release | all | 1 | 1.5 | 3 | medium | no |

## Calculation

| Platform | Focused days (low / expected / high) | Person-weeks (low / expected / high) | Developers | Calendar weeks (low / expected / high) |
| --- | --- | --- | --- | --- |
| backend | 8.1 / 13.0 / 19.8 | 2.5 / 4.0 / 6.0 | 1 | 2.5 / 4.0 / 6.0 |
| frontend | 3.9 / 6.0 / 8.5 | 1.5 / 2.0 / 2.5 | 1 | 1.5 / 2.0 / 2.5 |
| mobile | 2.8 / 4.5 / 6.7 | 1.0 / 1.5 / 2.0 | 1 | 1.0 / 1.5 / 2.0 |
| **all, start to finish** | 15.5 / 23.4 / 34.1 | 4.5 / 7.0 / 10.0 | - | 2.5 / 4.0 / 6.0 |

## Calibration

The weekly report (`api/src/jobs/weeklyReport.ts`) is the closest past work: a scheduled job with an email. Its pull requests span four weeks with one backend developer, about 14 focused days. The backend total here is close to that.

## Assumptions

- One developer per platform (default).
- 3.5 focused days per week (default).
- The system looks for new results once a day, not continuously.

## Not included

- Push notifications. The request mentions only email.
- App store review, usually a few days.
- Design changes after the six screens.

## Open questions

1. Must alerts arrive within minutes instead of once a day? That changes how W2 is built and adds about 5 to 8 backend days.
2. Is there a limit on alerts per user? Small effect, up to 1 day.
