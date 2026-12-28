# Home work (*lavoro a domicilio*)

Use `PeriodFacts.home_work` to price a home worker's tariff pay. For example, 1,000 EUR of tariff pay gives a 220 EUR indirect allowance under the bundled clause.

`parameters.home_work` is the clause of the workers paid by the piecework tariffs
(L. 877/1973), the bundled Area comunicazione artigianato agreement has this clause in
art. 54. Set the role `lavorante_a_domicilio` and supply
`PeriodFacts.home_work=HomeWorkFacts(tariff_pay=..., measured_hours=...)`.
`tariff_pay` is the gross tariff pay before CCNL percentages. `measured_hours`
are the tariff's measured hours, not the hours worked. Both are non-negative
`Decimal` values. If hours are unknown, the run has a `missing_fact` blocker
unless tariff pay is zero. No tariff is national. See
[Input reference](../api/inputs.md).

| On 1,000.00 by the tariffs | Item | Amount |
|---|---|---|
| The tariffs, at least the pay of an inside worker + 7% on `measured_hours` | `base_salary` | 1,000.00 |
| 22% in place of the thirteenth, the *ferie* and the holidays | `allowance_home_work_indirect` | 220.00 |
| 3% for machines, premises and energy, taxed with a notice | `allowance_home_work_expenses` | 30.00 |
| 7.4% in place of the TFR, less the 0.50% of L. 297/1982 | `tfr` | 67.75 |

The elements owed in place of the bilateral funds are paid whole, and are in the
22% and the 3%; a month without work pays nothing. The INPS minimum
is counted on `presence_days`, the days paid, and asked for only when the pay may be
under it. The run of an extra month, a `LeaveTakenEvent`, a part time, an
apprenticeship and the events that rest on the hours of the firm are rejected with
what stands for them.
