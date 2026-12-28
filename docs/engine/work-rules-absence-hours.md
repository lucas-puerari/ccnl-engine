# Hours of absence and a change of hours

Use this guide to check how hours of absence reduce pay. For example, several absences on one date share a daily cap.

Back to [unpaid absences and the pay of the month](work-rules-events.md#unpaid-absences-and-the-pay-of-the-month).

## One hour, and no more than the day

If you give an `AbsenceEvent` hours but no `working_days`, the engine uses
the hourly rate. Under a daily cap, all absences on one date together cannot
deduct more than one day's pay. Turismo, 4th level, April 2026, 1,726.79 a month at 1/172:
10.04 for one hour and 30.12 for three. Eight hours would be 80.32 and stop at the 1/26, 66.42, those of
several absences on the date together. A part-timer stops at the 26th of his pay.

No clause sets this limit: it is the reading of the engine, the one more favourable to the worker.
`work_rules.absence_rules` holds the clause in `hours`:

| `hours` | An hour of absence | Where |
| --- | --- | --- |
| `up_to_day` | the hourly quota, the date up to its day | Commercio, Turismo, Logistica and most files |
| `each_hour` | the hourly quota, with no daily limit | Cooperative sociali art. 41, which prices the hours lost |
| none, `absence_rules` verified | the hourly quota, the date up to its day | files whose clause was read for the day alone |
| none, `absence_rules` by analogy | the hourly quota, with no daily limit | files whose clause on the absences was not read; notice `absence_hour_without_clause` |

- `each_hour_reasons` names the absences each hour of which has its own price in a file with `up_to_day`: the
  strike shorter than the day of Funzioni centrali, Funzioni locali and Sanità.
- The notice does not block. Federmeccanica and Confapi state the hour, 1/173, and not the day: no notice and no
  daily limit. Under a rule by analogy, theirs included, a whole day still needs `hourly_rate`.
- A CCNL without a verified hourly base has no hour of absence: state `hourly_rate`.
- In a month whose hours do not change, the hours of a range are spread evenly over its dates, one rest day (two at
  1/22) taken off each seven: state an absence for each date to place them.
- State the hours alone: `working_days=1` beside one hour is a whole day.

## When the weekly hours change in the month

Each date of an absence has the level and the hours in force on it, stated in days or in hours: the hours of a range
are spread over its dates in proportion to those in force on each. Commercio, 4th level, five days
from 13 to 17 April 2026, 20 to 40 hours on the 16th: three quotas of 34.26 and two of 68.53, 239.84; from 40 to
20 hours, 274.10.

A CCNL that deducts by the hour does the same. Aziende termali, the same five days, from level 3 at 20 hours to level 5
at 40: 251.60, twelve hours at 9.70 and sixteen at 8.45. Before a fall from 40 to 20 hours, 300.47.
