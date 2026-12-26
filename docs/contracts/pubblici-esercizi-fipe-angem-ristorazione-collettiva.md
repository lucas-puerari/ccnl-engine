# CCNL per i dipendenti da aziende dei settori Pubblici Esercizi, Ristorazione Collettiva e Commerciale e Turismo - Ristorazione collettiva (aziende dell'art. 1 c. 1 par. II)

| | |
|---|---|
| **CNEL code** | `H05Y` |
| **Sector** | turismo |
| **Family** | `turismo` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-06-26 |
| **Workers (est.)** | ~350k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - FIPE-Confcommercio
    - Legacoop Produzione e Servizi
    - Confcooperative Lavoro e Servizi
    - AGCI-Servizi
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTuCS

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ✅ |
| **Limits of this contract** | — |

3 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 72 verified / 5 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-06-26 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2027-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-11 | claude-opus-5-5 (ai) | Inherited from pubblici-esercizi-fipe-angem, of which this file is a copy: the review covered that file's levels; here it stands for the shared rules (work rules, parameters) only. Every payable rule of the file (72 records) and the hourly divisor read again in the signed texts: the CCNL of 8 February 2018, the renewal of 5 June 2024 and its accordo integrativo of 26 June 2024 with the final salary tables. | corrected | All 50 salary periods and the 10 level rows match the accordo integrativo of 26 June 2024 (pp. 1-2) and are verified, with the Quadri allowances (Art. 154), the 14 monthly payments (Artt. 183-184), seniority (Art. 182), overtime 30% and 60% (Art. 126), the daily quota 1/26 (Art. 159), leave (Art. 134) and the hourly divisor 172 (Art. 160). Pages are PDF page indexes.<br>Corrected: sickness (Art. 190, Art. 194). INPS pays 80% for the whole sickness in this sector (regime pubblici_esercizi, funded by the 0.77% supplement) and the CCNL adds no top-up, so the target is 80%; the three days of carenza are paid in full only when the sickness lasts more than five days; the comporto is 180 days a calendar year.<br>Assumed: the overtime bands for holidays (30%) and holiday nights (60%). The CCNL sets only 30% by day and 60% by night (Art. 126) and 20% for ordinary work on a holiday (Art. 132); the two bands are inferences, not cited values.<br>Left derived: the Fon.Te. rates, read in the fund's information sheet, not in the CCNL.<br>Not modelled: the quattordicesima excludes the seniority increments (Art. 184), the collective catering companies move the June 2025 and June 2026 tranches to September (accordo integrativo p. 3), and the conditions of Art. 190 beyond the carenza.<br>FIPE and the Turismo CCNLs are two agreements: FIPE was renewed on 5 June 2024 (level 4 at 1,692.69 from June 2026), the Turismo CCNL of Federalberghi and Faita on 5 July 2024 (1,695.69 from May 2026). |
| 2026-10-12 | claude-opus-5-5 (ai) | Quattordicesima and seniority, holiday overtime, September tranches of the ristorazione collettiva: follow-ups of the review of 2026-10-11. | corrected | Quattordicesima: art. 184 c. 1 excludes the matured seniority increments; the engine paid them. Now excluded.<br>Holiday overtime: the 30% and 60% are art. 126 itself (by time of day), not an analogy: derived from p. 99; whether art. 132's 20% is added is left open (outside_input note).<br>Ristorazione collettiva: the 2025 and 2026 tranches start in September for the companies of art. 1 c. 1 par. II (accordo integrativo 26.6.2024, p. 3); still the limitation contract_catering_tranche_dates.<br>This file was created from pubblici-esercizi-fipe-angem for the collective catering companies: same rules and review history, with the 2025 and 2026 tranches from 1 September (accordo integrativo of 26 June 2024, p. 3). |
| 2026-10-12 | claude-opus-5-5 (ai) | Accrual of the tredicesima and quattordicesima (artt. 183 c. 2 and 184 c. 4). | corrected | The accrual rule was missing (engine default of 15 days per month): the CCNL cumulates the fractions of month, a rateo for each 30 days and one for a remainder of 15 days or more, now modelled (cumulated_fractions). |
| 2026-10-13 | claude-opus-5-5 (ai) | Every payable rule not yet verified, the apprenticeship (arts. 68 and 72), the limitations and the L2 values, for the production tier. | corrected | 22 records verified on the signed texts (salary periods on the accordo integrativo of 26 June 2024, accrual rule and Fon.Te. on the CCNL of 8 February 2018).<br>Fon.Te.: 0.55% employer and worker on the TFR base, art. 185 c. 3; valid from 29 November 1996 (the fund table), not from 2026.<br>Apprenticeship: level 1 is not a destination; level 6 lasts 24 months (art. 72 c. 1), now its own track; the 42 and 48 month profiles stay a limitation.<br>Holiday overtime: whether the 20% of art. 132 adds to the 30%/60% of art. 126 is not stated; the two bands stay derived with the limitation.<br>L2: INPS terziario verified (circ. 117/2022 allegato accepted on 2026-10-13), with the 0.77% sickness supplement of the pubblici esercizi (CCNL art. 190 c. 3); TFR art. 217, the scatti included since 1 November 2021.<br>No renewal after the accordo integrativo of 26 June 2024 changes gross pay. |
| 2026-10-16 | claude-opus-5-5 (ai) | Checklist item 'confrontare lordo, netto e costo azienda con esempi indipendenti': a run of the engine against the cost table of the Ministry of Labour for the comparto ristorazione collettiva (DD 63 of 10 July 2025, national table of January 2026, D.Lgs. 36/2023 art. 41 c. 13). | flagged | Level 4, January 2026: paga base conglobata 19.832,28 a year over 12 equals the 1652.69 of the file (tranche of 1 September 2025); the quattordicesima of the table, 1.652,69, is that month. Match: reference case pubblici-esercizi-fipe-angem-ristorazione-collettiva_4_2026_ministry.json.<br>Employer contributions: the table prints Inps 29,75%, FIS 0,53% and CIGS 0,60%, 30.88% in all; the engine applies 30.8833% to an impiegato of a company of 51 employees (the FIS employer share 0.80% x 2/3 = 0.5333%, printed rounded). The CIGS line places the table above 50 employees (D.Lgs. 148/2015 art. 20, commercial companies with more than fifty employees). Match within the rounding of the printed rate; a rate, not a total, so no output is credited.<br>Deviations, with cause and decision: INAIL 1,09% is not computed by the engine (documented); the health fund (158,40 a year) is the owed limitation health_and_bilateral_funds, which leaves the employer cost incomplete on every run (checked: is_employer_cost_complete false); the EBT contribution, the complementary pension at a 30% enrolment and the three seniority increments of row A are averages of the table, not facts of one worker: not compared. No independent net pay example: not compared. |
| 2026-10-17 | claude-opus-5-5 (ai) | The paga base and contingenza of every level from June 2024 against the accordo integrativo of 26 June 2024, the quattordicesima against the CCNL of 8 February 2018, and a year and a termination of a 4th level worker against a hand oracle. | confirmed | Accordo integrativo of 26 June 2024 (pp. 1-3): the 50 totals of contingenza and paga base of the ten levels from June 2024 to December 2027 match the file, with the tranches of 2025 and 2026 in September.<br>Art. 184 of the CCNL of 8 February 2018 (p. 128, scan read by OCR): quattordicesima of the pay in force on 30 June, paid with the July pay, in ratei of the twelve months before 1 July. Match.<br>Hand oracle (tests/knowledge/ccnl_engine/period/sector, scenarios ristorazione-year and ristorazione-june): a 4th level impiegato hired on 1 January 2026 by an employer with 10 employees, with the terziario rates up to 15 employees and the 0.77% sickness supplement of the pubblici esercizi taken apart; every payment and the year (gross, contributions, tax, net, TFR, employer cost) match the engine to the cent. The CCNL now covers every total of the definition of done. |
| 2026-10-31 | claude-opus-5-5 (ai) | The basis of the indemnity for the leave not taken at the end of the employment, searched in the OCR of the signed text of 2018 (Artt. 114, 134, 135, 159, 160). | corrected | Art. 159 - Determinazione della retribuzione giornaliera (p. 116): the daily pay is the monthly pay divided by 26 for every contractual purpose: work_rules.leave_rules.termination; the accrual of the leave is not modelled, so the basis is not used yet. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice of Artt. 208-209 (PDF pp. 143-144), checked by a separate session on the rendered pages. | confirmed | Art. 208 (PDF pp. 143-144, sha256 32a2831b... matched, page images read): 15 bands, A e B / 1 / 2 e 3 / 4 e 5 / 6S, 6 e 7 over the three service bands, the same for dismissal and resignation, no start day: work_rules.notice.<br>Art. 209 (p. 144): the indemnity is the normale retribuzione of the period (the ratei of the extra months follow art. 2121 c. 1 c.c.); the exception of Art. 179 for the pubblici esercizi does not concern this file. |
| 2026-11-05 | claude-opus-5-5 (ai) | The hourly divisor of the 44-hour week, Articolo 160 (PDF p. 116, printed p. 114), checked by a separate session on the page rendered at 200 and 400 dpi. | confirmed | Art. 160 c.1 (sha256 32a2831b... matched): 190 for a normal week of 44 hours, 172 for 40: work_rules.time_supplements.week_divisors 44/190.<br>The renewal of 5 June 2024 amends arts. 114, 135, 161, 183-184 and 199-202, not art. 160. |
| 2026-11-05 | claude-opus-5-5 (ai) | Art. 186 (p. 17) of the renewal of 5 June 2024, OCR of the signed scan. | corrected | Art. 186 covers every sector of the CCNL: the Fondo Est of the Pubblici esercizi file applies to ristorazione collettiva, which had no health fund. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 13 commi 5-13 (renewal of 5 June 2024 pp. 7-8, CCNL 2018 p. 29), the encoding checked against the signed pages by a separate model session. | flagged | Confirmed the amounts by level and their mapping, the November 2027 payment, the part-time of comma 6 and the exclusion of comma 7.<br>Flagged: the quote condensed the table (now verbatim up to the table, the table in the transformation); the eligibility date of comma 5 is a reading, not stated; commi 8 (pre-1993 exception) and 12 (Fon.Te.) were missing from the limitation: added.<br>Kept as approximations under the limitation: trigger of comma 10, days worked, absorption. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], none.shift_work.<br>Left out: bands[2:sunday]: quote skipped; none.rest_day: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256, read from the OCR of the page where the PDF is scanned. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: travel.<br>Left out: bands[0:night]: quote skipped; bands[1:holiday]: quote skipped; bands[2:sunday]: quote skipped; none.shift_work: skipped; none.rest_day: skipped. |
| 2026-12-05 | claude-opus-5-5 (ai) | Readings the texts leave open, settled by the maintainer decisions of 2026-12-05: holiday_overtime_cumulation. | corrected | The overtime rate absorbs the holiday rate: holiday overtime is paid 30% by day and 60% by night without the 20% (maintainer decision of 2026-12-05). |
| 2026-12-05 | claude-opus-5-5 (ai) | A reading the texts leave open, settled by the maintainer decision of 2026-12-05: guarantee_premium_2027. | corrected | The four readings of art. 13 (trigger, eligibility, proportion, absorption) are the rule; the welfare alternative, the Fon.Te. choice and the crisis exemption are facts of the employer and the worker the caller states (maintainer decision of 2026-12-05). |
| 2026-12-06 | claude-opus-5-5 (ai) | Art. 114 cc. 4-6 (new-hire ramp, seasonal and peak contracts, sector seniority) read on the signed scan p. 94 by OCR. | corrected | The seasonal (art. 89) and peak (art. 90) fixed terms are spared the ramp; the ramp counts the recognised sector seniority of c. 6. |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The guarantee element named the limitation guarantee_premium_2027, removed by the decision of 2026-12-05.<br>The holiday overtime bands left the 20% of art. 132 open; the decision of 2026-12-05 settled it (note HOLIDAY OVERTIME).<br>A separate session checked the reworded texts against the bundle data and the engine code on the same day: all true; its two precisions (the small-firm first-level rates, the note the net-basis decision points to) applied. |
| 2026-12-13 | gpt-6-sol (ai) | Independent check, by a separate model on the OCR of the signed renewal of 5 June 2024, of the parental leave and the extra months (art. 183 c. 4, art. 184 c. 6, art. 199 c. 8, art. 201 c. 5). | confirmed | MATCH: art. 183 c. 4 counts the parental leave for the tredicesima; art. 184 c. 6 counts maternity and paternity for the quattordicesima from the signing and the parental leave from 1 December 2027; art. 199 c. 8 and art. 201 c. 5 agree; nothing sets the ristorazione collettiva apart (its Nota di raccordo concerns the timing of the pay increases).<br>UNVERIFIABLE by the text: the proration of the quattordicesima for a parental leave before 1 December 2027; the engine counts its calendar days as an unpaid absence, as for Turismo. |
| 2026-12-13 | gpt-6-sol (ai) | Independent check, by a separate model on the OCR of the signed CCNL of 8 February 2018 and the renewal of 5 June 2024, of the day the quattordicesima is paid (art. 184 cc. 1-2). | confirmed | MATCH: art. 184 c. 1 (p. 126) takes the pay 'in atto al 30 giugno'; c. 2 pays the quattordicesima 'con la retribuzione del mese di luglio'; the renewal of 5 June 2024 replaces only c. 6 (p. 17).<br>UNVERIFIABLE by the text: the competence month and the exact day; the engine keeps June as the competence and the base, and pays it on the day of the ordinary July payslip. |
| 2026-12-22 | claude-opus-5-6 (ai) | The Fon.Te. enrolment fee of the ristorazione collettiva: art. 185 of the CCNL of 8 February 2018 (PDF p. 129, page image) and its field of application, against the fund's operating instructions of 28 November 2025 (p. 11). | corrected | The enrolment fee of 15.50 EUR, 11.88 of the employer and 3.62 of the worker, was not modelled. Art. 185 is in the general part and its c. 1 covers 'aziende dei Settori regolamentati dal presente Contratto', among them the contract catering of art. 1 c. 1 par. II: no special rule for the mense.<br>The different splits of p. 11 of the instructions (cleaning firms, ANASTE, private pharmacies, small chemical industry) do not concern this CCNL. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 209 (PDF p. 144, page image): the pay of the indemnity in lieu of notice, against arts. 2118 and 2121 c.c. (Normattiva). | corrected | The provenance said the indemnity has no ratei of the extra months, while the run pays them (14 payments over 12). The amount is right and stays; the text now says why. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday or on the weekly rest day: Art. 131 c.1, c.4 - Festività; Art. 133 c.4 - IV novembre; Art. 159 - Retribuzione giornaliera, PDF p. 100-101, 116. | corrected | Art. 131 c. 1 and c. 4 (page image, PDF p. 102) and art. 159 (PDF p. 116): the list of the festività holds the 'Patrono della Città', and 'a tutto il personale assente nelle giornate di festività, per riposo settimanale' a day of pay is owed: the weekly rest day, whatever day it is, over 26. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 114 c. 12, 131 cc. 1, 4 and 6, 133 cc. 4-5, 144 c. 1 c), 145 c. 2, 190 c. 3, 209 c. 4 and 210 c. 3 of the CCNL of 8 February 2018, the leave for gender violence and art. 199 c. 10 of the renewal of 5 June 2024, on the page images. Arts. 89 c. 1, 96 c. 1 and 97 c. 1 on the fixed term ended early. Arts. 191 and 193 on the work injury. | corrected | The file had none of these clauses: a fine was checked against the four hours of the law alone, the permits left in September were never paid, the notice of a dismissal ran during the sickness and the ferie, and a notice of resignation cut short by the employer paid nothing.<br>A weekday holiday in a sickness stayed at the sickness treatment: art. 131 c. 4 owes a whole day, and art. 133 c. 5 the same for 4 November.<br>The renewal of 2024 adds 90 paid days to the leave for gender violence, on the page image of p. 3; its art. 199 c. 10 (p. 21) has INPS pay the maternity of a seasonal worker directly.<br>The reading not taken on the fine of an absence of four or five days (the three hours of art. 144) is in the note of absence_fine_cap.<br>A fixed term ended early paid nothing: arts. 96-97 are in the general part and cover collective catering too. The INPS base of the indemnity is the maintainer decision of 2026-12-23, the reading not taken in the provenance.<br>The readings not taken are stated with their amount: a holiday in a disciplinary suspension (65.10 EUR), 4 October in a sickness or an injury (nobody under the rule is paid by the hour).<br>A work injury had the statutory treatment alone: arts. 191 and 193 are in the general part, and the special part of collective catering (arts. 222-235) has no rule of its own. The top-up to 100% of the days INAIL pays was missing. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and premiums in the TFR base: Articolo 217 - Trattamento di fine rapporto (p. 147). | corrected | Every overtime and premium stayed out of the TFR base, with a notice that the clause was not read.<br>Art. 217 names neither overtime nor premiums (c. 5 left out the scatti only, from 1 January 2018 to 31 October 2021) and c. 2 sends the calculation to L. 297/1982, so art. 2120 c. 2 c.c. decides: every sum paid 'a titolo non occasionale' is in, regular overtime too.<br>The bands of the part-time supplementary hours (30%, art. 79 c. 5, p. 80) and of the elastic clauses (art. 82, p. 81) were missing: without a multiplier the run was refused, and with one the hours would have entered the TFR base. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 144 and 145 of the 2018 text, on the page images (PDF pp. 110-112). | corrected | The fine for an unjustified absence stops at the three hours of every fine too, by the general criterion: art. 144 c. 7 a) names those absences among the cases of its own fine and art. 145 c. 2 does not set the cap aside. Level 4 in March 2026, five days: 31.78 before, 28.83 now; six days and more, which had the four hours of the law alone, 28.83 too. Up to four days nothing changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Regulation of Fondo Est, arts. 3, 4.1 and 4.2, on the contribution in a month without pay. | corrected | A month of 2026 wholly in an unpaid leave charged the employer 12.0 EUR and the 10% of solidarity. Nothing is due: the regulation suspends the contribution. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 159 cc. 1-2 of the 2018 text (p. 116, OCR of the scan), on the deduction of an unpaid absence past half of the month in the catering companies; the renewal of 5 June 2024 (OCR of the scan) searched for a change of the article. | corrected | An unpaid absence of 1 to 20 July 2026 (17 working days) deducted 1,057.72 EUR at the 4th level, one quota less than the days: the clause deducts 17/26, 1,123.82 EUR.<br>The renewal does not replace art. 159, and neither text sets another daily quota for the catering companies.<br>The note took the pay of the day worked from the clause: it is our reading, from art. 36 Cost. and art. 2094 c.c., and the note now says so. The clause taken alone deducts 26/26 for 26 days of absence. No amount changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 131 cc. 1-6 and 133 c. 5 of the CCNL of 8 February 2018 on the page images (PDF pp. 102 and 104), for a holiday in a sickness INPS denies. | corrected | In a sickness INPS denies, a holiday paid only the day less the INPS rate that INPS had not paid: 13.02 in place of 65.10 EUR for a level 4 from September 2026, a figure of no reading of art. 131 c. 4.<br>The reading not taken for 4 November (art. 133 c. 5, an integration of the indemnity) is in the note with its amount. |
| 2026-12-23 | claude-opus-5-6 (ai) | The individual elements in the hourly pay: arts. 126 (PDF p. 99), 157, 159 and 160 (p. 116) of the CCNL of 8 February 2018, on the page images. | corrected | The file had no rule on a superminimo in the hourly pay: overtime, night and holiday work and an unpaid day of a worker with one were refused, unless the caller stated the amount. It is in, by the general criterion, with the same words as the main file: ten hours of daytime overtime of a level 4 with 100 a month are 132.47 in August 2026. The holiday overtime is not touched. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime on a holiday and on the weekly rest day: arts. 126 and 132, PDF pp. 99 and 103 (page images). | corrected | Overtime on a festività was paid 30% by day and 60% at night: 50% and 80%, by maintainer decision of 2026-12-23.<br>The rest day had no band and took the holiday one: it is now with the working days, at the same 30%. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 157, 159 and 160 (PDF p. 116) of the CCNL of 8 February 2018, art. 186 c. 12 of the renewal of 5 June 2024 (p. 18), on the page images: whether the element of an employer that does not pay Fondo Est is in the hourly and daily pay. | corrected | The element was paid each month, in the thirteenth, the fourteenth and the TFR, and left out of the hourly and daily pay. The clause says that it 'rientra nella retribuzione' of art. 157. Level 4 in August 2026, ten hours of overtime: 124.91 before, 126.12 now. The deduction of an unpaid day rises too: 63.57 before, 64.18 now. |
| 2026-12-24 | claude-opus-5-6 (ai) | The blocks of the general part of the CCNL of 8 February 2018, of the renewal of 5 June 2024 and of the accordo integrativo of 26 June 2024 the Pubblici esercizi file had and this one lacked: whether each clause binds the companies of art. 1 c. 1 par. II, and its amounts. Arts. 24, 74, 75, 82, 83, 89, 127, 130, 151, 153, 155, 164 and allegato C read on the page images; Par. 4.1.2 of the regulation of Fondo Est, arts. 53, 60, 65, 117, 182 and 209 on the text layer of the signed copy; the renewal (art. 13, pp. 7-8, arts. 153, 186, 199 and 200) on its OCR. | corrected | Missing: the bilateral body of art. 24. Level 4 in August 2026: 3.31 from each side, net 1,450.88 before and 1,447.57 now, employer cost 2,290.54 and 2,293.85. An employer that does not pay it owes 0.60%: 9.92 a month more, gross 1,662.61 with Fondo Est paid.<br>Missing: the 10% of art. 130 on the ordinary Sunday hours of a worker who rests on another day. Ten hours of level 4 in August 2026 were refused as a missing rule: now 9.61.<br>Missing: the hourly pay of the extra staff (art. 164 c. 3). An extra of level 4 with one service of five hours in June 2026 was paid the whole month, 1,652.69: now 5 x 16.74 = 83.70.<br>Missing: Qu.A.S. for the quadri (art. 153). Quadro A in August 2026: 31.67 of the employer with 3.17 of INPS solidarity and 4.17 of the worker, net 1,946.70 before and 1,943.51 now. Quadrifor (art. 155), 4.17 and 2.08 a month, is posted only when named.<br>Missing: the enrolment quota of Fondo Est (art. 186 cc. 3-4), 15 or 8 euro in the month of hiring, and the fixed terms that join on request (c. 8).<br>Missing: the 5% tax of L. 199/2025 on the renewal increase, not computed for want of parameters.renewals. Level 4 in March 2026: 90.00 at 5%, 4.50.<br>Missing: the maternity top-up of art. 200 to 100% of the net pay for five months. Level 4 in November 2026 on an INPS base of 1,300.00 without ratei: 0.00 before, 132.46 now. When the base has the ratei the indemnity can pass the net pay and no top-up is due.<br>Missing: the price of a meal (allegato C, 1.65 from 2021): 44 meals were refused without a stated price, now 72.60 off the net.<br>Fondo Est from 2027 in the school canteens: the vertical and mixed part time keep 12 euro until the end of 2028 (regulation of the fund, par. 4.1.2). The file had 15 for all; now the employer states the sub-sector ristorazione_scolastica.<br>Missing, now as in the Pubblici esercizi file: apprentices of arts. 74 and 75, the paid training of art. 65, the thirty days of notice of art. 60 c. 4, the allowance of art. 83 c. 2, the multi-period schedule of art. 117, the seasonal rest of art. 127, the union dues of art. 53, the welfare and the exemptions of the guarantee element (art. 13 cc. 11-13), the days worked in its proportion (c. 5) and the scatto after a promotion (art. 182 c. 5).<br>Missing: art. 95 c. 1, 20%, 15% or 8% on the fixed terms of a seasonal business. Level 4 from September 2026: nothing before, now 338.54 up to one month, 253.90 up to two, 135.42 beyond. The clause names 'il personale dei Pubblici Esercizi': the declared reading and the one not taken are in the note of the block. |
| 2026-12-24 | claude-opus-5-6 (ai) | Title X of the CCNL of 8 February 2018 (arts. 226-233, PDF pp. 155-157) on the page images: what the service with the outgoing contractor counts for, and the pay it guarantees. | corrected | The notice of a worker taken over by a new contractor counted the service with the outgoing one. Level 4 hired on 1 September 2025, in service from 1 September 2012, dismissed on 31 August 2026: 3,053.33 before, 45 days, and 1,357.03 now, 20 days. |
| 2026-12-24 | gpt-6-sol (ai) | Recheck by a separate model in seven parts, with 72 open questions on the page images and on the text of the fund, INPS and law documents. It had neither the file nor our answers; signatures were masked. Part 1: arts. 11 to 144 of the CCNL of 8 February 2018 (24 pages). Part 2: arts. 144 to 217 and the renewal of 5 June 2024 (25 pages). Part 3: art. 1, title X (change of contractor), arts. 53, 65-76, 124-134 and 182, Allegati C and F, the pay tables of 26 June 2024, the regulation of Fondo Est, the instructions of Fon.Te. and INPS circ. 71/1985 and 235/1992. Part 4: arts. 13, 111, 114 and 153. Part 5: 4 October in L. 260/1949, L. 90/1954 and L. 151/2025. Part 6: the pay before the renewal, arts. 157-160, 207-210 and 217. Part 7: whether arts. 95-97 cover the collective catering. Each answer was compared with the file by the process that keeps this file. | confirmed | MATCH: no value of the file is contradicted. The totals of the ten levels at the five dates of the table of the collective catering, the pay before the renewal, the hourly pay of the extra staff, the increments, the notice, the funds, the union dues and the meals are the same.<br>INPS circ. 71/1985 names the 'mense aziendali' among the firms that owe the additional 0.77% when the contract of the pubblici esercizi includes them: the sickness regime of the file.<br>SILENT, declared in the file: the length of the notice after a change of contractor (arts. 208, 229 and 230): the reader finds the count of the new employment alone in line with 'ex novo' and the other in need of a rule the pages do not have; the premium of the overtime done on a holiday or on the weekly rest day (arts. 126-132); regular overtime in the TFR base (art. 217, which sends to L. 297/1982).<br>AMBIGUOUS, declared in the file: the superminimo in the hourly pay (arts. 157, 159 and 160); 'sola maggiorazione' for the hours added under an elastic clause (art. 82); the enrolment fee of Fondo Est for a full-time fixed term; whether the collective catering is among 'il personale dei Pubblici Esercizi' of art. 95: art. 11 c. 6 and the headings are for it, the list of art. 1 against it, and the pages do not settle it.<br>It read as struck out some lines crossed by the scanner's line, the same on every page (arts. 114 c. 1, 164 and 194): they are in force.<br>4 October 2026 on a Sunday: on the agreement and on the three laws it finds 'no established extra day's pay' for a worker paid by the month. It calls the agreement silent on the day by name, and ambiguous on whether art. 131 could take in a later holiday in spite of its list; the file reads the list as closed. The note of the holidays, which left it open, says so now.<br>Added to the note on the apprentices, no value moved: the cap of art. 68 c. 4 on their net pay is never reached.<br>Not read by it: art. 2120 c.c., to which art. 217 sends, and the CCNL Turismo of 2010, a ground of the reading of art. 95. |
| 2026-12-24 | claude-opus-5-6 (ai) | The unpaid absence of a part-timer, arts. 77-79 and 159-160 (PDF pp. 78-81 and 116), on the page images. | confirmed | The quotes of art. 159 (p. 116) and art. 78 c. 1 (p. 79) are those of the page images. No amount of a full-timer changes. The day of a part-timer was refused; it is now 1/26 of the pay at his hours, declared as our reading with the amount of the other one. |
| 2026-12-24 | gpt-6-sol (ai) | The unpaid absence of a full-timer and of a part-timer, arts. 77-79 and 159-160 (PDF pp. 78-81 and 116), on the page images with open questions, without this file nor its answers. | flagged | Confirmed: art. 159 divides the monthly pay by 26, "ivi compresi i casi di trattenuta per assenze non retribuite"; art. 160 by 172 for each hour of a week of 40.<br>Confirmed: art. 78 c. 1 proportions the treatment of a part-timer and art. 79 c. 1 applies the clauses compatible with his employment; no clause names his day or his hour. A first reading had been given the wrong pages for this point and was done again on pp. 78-81.<br>OPEN: no clause gives the deduction of one day of a part-timer; the text does not settle it for a worker present on fewer days of the week. The reader gives two readings for a day of half the hours: the pay at his hours over 26, or his hours at the hourly quota. The file takes the first and declares the second. |
| 2026-12-24 | claude-opus-5-6 (ai) | What QuAS charges in the year a quadro is enrolled: the regulations of 2026 and 2025 on the page images (art. 3 and the tables), the guide for the firms of November 2026 (pp. 13, 17, 19, 22), the FAQ of the fund and the article of the agreement. | corrected | The worker's yearly 50.00 is due whole in the year of the enrolment, not a twelfth a month: a quadro hired on 10 March 2026 bore 41.70 and bears 50.00, all in the payslip of March.<br>The employer's share follows the table of the regulation, by months left with the 15th as the last day: hired on 10 March 2026, 10 months, 316.67, charged in March; hired on 20 March, 9 months, 285.00, where the file charged 10.<br>A quadro enrolled in an earlier year is charged as before, a twelfth a month. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the first year in QuAS by a separate model, on the pages alone: regulations of 2026 and 2025 with the images of the tables, guide for the firms, FAQ and the article of the agreement. It saw neither our data nor our reading. | confirmed | MATCH: the worker's share of the first year is whole, 50.00, and the firm's is divided by the table: 10 months, 317.00, for 10 March, 9 for 20 March, 11 for 16 January, none from 16 December. It read the same rule in the regulation of 2025.<br>MATCH: nothing more and nothing back for who leaves in the year; part-timers, fixed terms and the trial period owe the same; a passage to quadro counts from its own day; the first employer of the year pays the year and a second one owes and withholds nothing.<br>MATCH: art. 153 of 2018 and its renewal of 2024: silent on the first year, no mention of the regulation.<br>NOT SETTLED for it: the payslip of the withholding. No text names it; it is sure only that the whole 50.00 is of the worker and that the firm pays it at once. The payslip of the enrolment stays a declared reading.<br>DIFFERENT, only on the cost of the firm: for a quadro enrolled in an earlier year whom a new firm hires on 15 June 2026 it prefers the whole 380.00 to the 222.00 of the table, on the words 'primo anno di iscrizione a QuAS', and calls the texts ambiguous. Kept on the table, as the guide counts every enrolment begun during the year (p. 19).<br>OPEN: a quadro of an earlier year who leaves in March still owes the fund the whole 50.00; no text says who bears the part not yet withheld. The run withholds a twelfth a month, as before. |
| 2026-12-24 | claude-opus-5-6 (ai) | The paid permits in an absence without pay: art. 114 cc. 13-14 (2018 text, PDF p. 95) and c. 14 of the renewal of 5 June 2024 (p. 15), on the page images. | corrected | An absence without pay took the permits only when the caller stated that it suspends the accrual: a month of unpaid leave of April 2026 still matured 8.67 hours, a strike too. The days without pay are now out of the fraction of month of c. 13: nothing matures in a whole month, and a day alone changes nothing until the days cumulated in the year fall below a rateo. |
| 2026-12-24 | gpt-6-sol (ai) | Canteens, art. 114 (2018 text, PDF pp. 94-96; renewal of 5 June 2024, p. 15), on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed: 72 and 32 hours a year; nothing in a month without pay; the whole rateo with fifteen days or more left; the days of April, May and June cumulated make two rateos, not three; the parental and the maternity leave stay in.<br>OPEN: c. 13 names the permits of 'comma 2, 3 e 8' and not c. 1, where the 104 hours are; the file and the reader apply it to them.<br>OPEN: the pages do not say whether a sickness is an absence without a right to pay; the file keeps the permits in it. C. 11 keeps the sickness in for the ferie only. |
| 2026-12-24 | claude-opus-5-6 (ai) | The unpaid day of a part-timer with uneven hours, arts. 77-79 and 159-160 (PDF pp. 78-81 and 116), on the page images. | confirmed | No amount changes. What the file deducts for a long and for a short day is now declared as our reading, with the amounts of the others. |
| 2026-12-24 | gpt-6-sol (ai) | The kinds of part time and the unpaid day of a part-timer with uneven hours, arts. 77-79 and 159-160 (PDF pp. 78-81 and 116), on the page images with open questions, without this file nor its answers. | flagged | Confirmed: under art. 77 c. 5 a) 4 hours on five days, or 6, 6, 4, 2 and 2, are the first kind of part time: the text does not ask that the reduced hours be equal.<br>Confirmed: the words of art. 159 favour one deduction whether the day missed had six or two hours; no clause makes it depend on the hours of the day, for a full-timer or for a part-timer.<br>OPEN: art. 78 c. 1 ('criteri di proporzionalità all'entità della prestazione lavorativa') also allows the 26th in proportion to the hours of the day missed. The file keeps the 26th and declares the amounts.<br>OPEN: five hours on four days (fewer days, all of them shorter), and a full day beside shorter ones on the other four, are not classified by the text; the reader infers the first kind for the former and the combined kind of art. 77 c. 5 c) for the latter. The engine reads the number of days: the former is vertical or mixed, the latter horizontal. |
| 2026-12-24 | claude-opus-5-6 (ai) | The kinds of part time that decide the contribution to Fondo Est in the school canteens: art. 77 c. 5 of the CCNL 2018 (PDF p. 79) and par. 4.1.2 of the regulation of the fund (p. 5), on the page images. | corrected | A part-timer present on all the days of the week who stated his hours was taken as vertical and kept at 12 euro from January 2027: he is the first kind of art. 77 c. 5 and costs 15. The two patterns the text does not name are declared with their amounts. |
| 2026-12-24 | gpt-6-sol (ai) | The kinds of part time that decide the contribution to Fondo Est in the school canteens: art. 77 c. 5 of the CCNL 2018 (PDF p. 79) and par. 4.1.2 of the regulation of the fund (p. 5), on the page images, with open questions, without this file nor its answers. | flagged | Confirmed, as an inference from the words: 4 hours on five days, or 6, 6, 4, 2 and 2, have an 'orario giornaliero ridotto' every day and owe 15 euro from January 2027; 8 hours on two days and 4 on a third, or full time in some months only, are of the kinds the regulation keeps at 12.<br>OPEN: neither text attaches the names 'verticale' and 'misto' to the kinds a), b) and c) of art. 77 c. 5. The file declares it.<br>OPEN: for 5 hours on four days the reader infers 15 euro (less certain, each day worked is a reduced one) and for 8, 4, 4, 2 and 2 hours 12 euro (a full day beside reduced ones is the combination of c). The engine has 12 and 15. Both are declared with their amounts. |
| 2026-12-24 | claude-opus-5-6 (ai) | The 13th and the 14th in the periods without pay: Art. 183 c. 3 and art. 184 c. 5 (2018 text, PDF p. 128). | corrected | April 2026 without pay, level 4: 14th from 1,652.69 to 1,514.97, 13th from 1,692.69 to 1,551.63; a day or a week change nothing. Before, the caller had to state the suspension. |
| 2026-12-24 | gpt-6-sol (ai) | Restaurant, arts. 183 and 184 (2018 text, PDF pp. 127-128), on the text of the pages with nine cases, without this file nor its answers. | flagged | Confirmed: eleven twelfths for a month without pay and for a leave from the 1st to the 16th; nothing lost for a day, two or a week; one twelfth lost for a leave from 16 April to 16 May; the same for the 14th; the words decide, not a choice of the parties.<br>OPEN: a leave of exactly fifteen days of April. The reader prefers to add up the days absent, and fifteen make a rateo lost; the file adds up the days left, and fifteen make a rateo kept, the reading more favourable to the worker (1,692.69 in place of 1,551.63 at level 4).<br>OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 184 cc. 3-4 - Quattordicesima mensilità, p. 128 (page image). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the OCR text of p. 128 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months. |
| 2026-12-24 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | One hour of absence, until now refused without AbsenceEvent.hourly_rate, deducts 1/172: 9.80 at level 4 in April 2026. Eight hours of one date stop at the 1/26, 64.84, not 78.41. A part-timer's day stated in hours takes his 1/26 too.<br>Declared as our reading: no clause stops the hours of a date at the day; the other reading and its amount are in the note of the rule. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | confirmed | MATCH: the hour is the monthly pay over 172 for the 40-hour week (art. 160, p. 116): on 1,720.00 it finds 10.00 for one hour, 30.00 for three and 80.00 for eight at the hourly quota.<br>MATCH: art. 159 c. 2 names the deductions for unpaid absences for the 26th, 66.15, and art. 160 names no purpose for the hour.<br>It does not propose the eighth of the 26th, which the file declares as another reading.<br>MATCH: no clause it read prices an unpaid absence of some hours, and none stops the hours of a date at the day or says which of the two amounts applies: both are declared in the file as our reading. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: ristorazione collettiva (7 packets, 72 questions; blind); fipe pay tables (1 packet, 3 questions; blind); QuAS (2 packets, 40 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. | corrected | Every note was read: a reading of ours counts as read when the second model had the clause and said whether its words allow it. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Qa` | Quadri A — managerial functions with a high level of management responsibility | € 2,578.07 | 2027-12-01 |
| `Qb` | Quadri B — managerial functions with continuous responsibility over a complex unit | € 2,375.56 | 2027-12-01 |
| `1` | Level 1 — staff with high professional content and operational autonomy | € 2,201.85 | 2027-12-01 |
| `2` | Level 2 — staff with initiative and operational autonomy (coordination) | € 1,999.36 | 2027-12-01 |
| `3` | Level 3 — staff with specialist technical knowledge (conceptual work) | € 1,877.00 | 2027-12-01 |
| `4` | Level 4 — staff with executive autonomy (specialised technical-administrative duties) | € 1,762.69 | 2027-12-01 |
| `5` | Level 5 — staff with qualified technical-practical knowledge and skills | € 1,643.50 | 2027-12-01 |
| `6s` | Level 6 super — staff with adequate technical-practical skills (formerly qualified commis or experienced staff) | € 1,574.42 | 2027-12-01 |
| `6` | Level 6 — staff with standard practical training and basic professional knowledge | € 1,549.78 | 2027-12-01 |
| `7` | Level 7 — general assistants, cleaning staff (simple manual tasks) | € 1,442.45 | 2027-12-01 |

## Seniority increments

**Cadence:** every 48 months  
**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `Qa` | € 40.80 |
| `Qb` | € 39.25 |
| `1` | € 37.70 |
| `2` | € 36.15 |
| `3` | € 34.86 |
| `4` | € 33.05 |
| `5` | € 32.54 |
| `6s` | € 31.25 |
| `6` | € 30.99 |
| `7` | € 30.47 |

## Apprenticeship

**professionalizzante** (type: `percentage`)  
Destination levels: `2`, `3`, `4`, `5`, `6s`  
percentage: 1.00

**professionalizzante_24_mesi** (type: `percentage`)  
Destination levels: `6`  
percentage: 1.00

**professionalizzante_48_mesi** (type: `percentage`)  
Destination levels: `2`, `3`  
percentage: 1.00

**professionalizzante_42_mesi** (type: `percentage`)  
Destination levels: `4`  
percentage: 1.00

**professionalizzante_stagionale** (type: `percentage`)  
Destination levels: `2`, `3`, `4`, `5`, `6s`, `6`  
percentage: 0.95

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "pubblici-esercizi-fipe-angem-ristorazione-collettiva/health_and_bilateral_funds · bilateral_funds · impact yes · resolved"
    BILATERAL AND HEALTH FUNDS: the EBT contribution of art. 24 (0.20% each of base salary, 14 payments) or its element of 0.60%; Fondo Est (art. 186) EUR 12 a month, 15 from 2027, from the employer for the permanent non-quadri, the vertical and mixed part time of the school canteens at 12 until the end of 2028 (sub-sector ristorazione_scolastica), a quota of 15 or 8 at the enrolment and the element of EUR 16 on 14 months of an employer that does not pay it; Qu.A.S. for the quadri (art. 153); the engine adds Quadrifor (art. 155, to which the quadri are to be enrolled) only when the employer names it.

    **Applies when:** `bilateral_funds` applies.

    **Remediation:** Resolved: parameters.health_funds fondo_est, read on 2026-11-05.

!!! note "apprentice_seniority_simplified · seniority · impact unknown · resolved"
    Apprentices accrue only the CCNL apprentice-specific seniority increment, paid in full: the apprenticeship percentage no longer reduces it a second time. A CCNL that declares no apprentice amount pays none and carries its own open limitation <ccnl_id>/apprentice_seniority, recorded when the level pays matured increments.

    **Applies when:** `seniority` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the remaining CCNLs are tracked by their own apprentice_seniority limitation.

!!! note "sickness_inps_daily_base · sickness · impact unknown · resolved"
    The INPS share of a sick day is computed on the INPS daily base of the episode, on the days INPS pays (the weekdays of an operaio, every day but the national holidays on a Sunday of an impiegato, points 7.2.1 and 7.2.2 of INPS circ. 134368/1981): the retribuzione media globale giornaliera of the month before the illness (INPS circ. 134368/1981 point 11; circ. 55/2024 Allegato 1), whole or partial month, impiegato or operaio, or for the lavoratori dello spettacolo the average pay of the last 40 daily contributions, capped for a fixed-term worker (INPS circ. 132/2021 par. 2.4). The base is a fact of the payroll history the episode states (SicknessEpisode.inps_base).

    **Applies when:** `sickness` applies; the run takes the engine code path.

    **Remediation:** Resolved: the INPS share is computed on the base of every regime of the bundle; an episode that states no base the engine can read has the missing_fact issue sickness_inps_base_unknown (fact inps_base), which blocks the run. Tests: tests/mutation/ccnl_engine/sickness/base/test_rules_wiring.py, tests/mutation/ccnl_engine/sickness/base/test_rules.py.

!!! warning "provisional_ruleset · irpef · impact unknown · awaiting_publication"
    The run reads a tax ruleset marked provisional: the sources of its year are not published yet (budget law of the year; regional and municipal surtax resolutions), so the values are those of the year before, carried over. Rules in force by statute (the IRPEF brackets of art. 11 and the deductions of art. 13 of the testo unico of D.Lgs. 117/2026) carry over unchanged; any change of the budget law is not applied.

    **Applies when:** `irpef` applies; the run takes the engine code path.

    **Remediation:** Replace each provisional ruleset of the year with the values of its published sources, drop its provisional flag, then resolve this limitation.

!!! warning "provisional_inps_ruleset · inps_employer · impact unknown · awaiting_publication"
    The run reads an INPS ruleset marked provisional: the INPS circulars of its year are not published yet, so the rates, the massimale and the minimale (and the hourly contributions of domestic work) are those of the year before, carried over. The indexed amounts change every January: the carried-over values understate them.

    **Applies when:** `inps_employer` applies; the run takes the engine code path.

    **Remediation:** Replace each provisional INPS ruleset of the year with the values of the INPS circulars of the year, drop its provisional flag, then resolve this limitation.

!!! note "tfr_compensation_apprentice_guarantee_fund · inps_employer · impact yes · resolved"
    An apprentice whose TFR goes to a pension fund or to the Fondo Tesoreria takes the 0.28-point relief of D.L. 203/2005 art. 8 and no Fondo di garanzia exemption: the 10% apprentice rate of L. 296/2006 art. 1 c. 773 is split by the D.M. 28 marzo 2007 among FPLD 9.01, CUAF 0.11, malattia 0.53, maternità 0.05 and INAIL 0.30, with no Fondo di garanzia share to exempt.

    **Applies when:** `inps_employer` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the apprentice rate holds no Fondo di garanzia share, so none is exempted.

!!! note "maternity_daily_base · maternity_leave · impact unknown · resolved"
    The INPS indemnity of the leave is computed on the pay of the month before, as the sickness base (art. 23 D.Lgs. 151/2001): an operaio's pay over the days worked or paid with the monthly share of the extra months over 25, a month not worked in full over its days worked or paid; the pay of the month before, its days and the pay of a whole month are facts of the leave, missing when not stated. The run keeps its own pay only when the category or the monthly payments of the CCNL are unknown.

    **Applies when:** `maternity_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: the base of an operaio and of a partial month is the sickness base of the month before.

!!! note "paternity_daily_base · paternity_leave · impact unknown · resolved"
    The INPS indemnity of the leave is computed on the pay of the month before, as the sickness base (art. 23 D.Lgs. 151/2001): an operaio's pay over the days worked or paid with the monthly share of the extra months over 25, a month not worked in full over its days worked or paid; the pay of the month before, its days and the pay of a whole month are facts of the leave, missing when not stated. The run keeps its own pay only when the category or the monthly payments of the CCNL are unknown.

    **Applies when:** `paternity_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: the base of an operaio and of a partial month is the sickness base of the month before.

!!! note "gender_violence_daily_base · gender_violence_leave · impact unknown · resolved"
    The INPS indemnity of the gender-violence leave is computed on the pay of the month before, its fixed and continuous items, as the maternity base (art. 24 c. 4 D.Lgs. 80/2015; art. 23 D.Lgs. 151/2001 by INPS circ. 65/2016 par. 1): an operaio's pay over the days worked or paid with the monthly share of the extra months over 25, a month not worked in full over its days worked or paid; the pay of the month before, its days and the pay of a whole month are facts of the leave, missing when not stated. The run keeps its own pay only when the category or the monthly payments of the CCNL are unknown.

    **Applies when:** `gender_violence_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: the base of an operaio and of a partial month is the sickness base of the month before.

!!! note "parental_daily_base · parental_leave · impact unknown · resolved"
    The INPS indemnity of the leave is computed on the pay of the month before, as the sickness base (art. 23 D.Lgs. 151/2001): an operaio's pay over the days worked or paid with the monthly share of the extra months over 25, a month not worked in full over its days worked or paid; the pay of the month before, its days and the pay of a whole month are facts of the leave, missing when not stated. The run keeps its own pay only when the category or the monthly payments of the CCNL are unknown.

    **Applies when:** `parental_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: the base of an operaio and of a partial month is the sickness base of the month before.

!!! warning "parental_income_condition · parental_leave · impact unknown · awaiting_publication"
    The days of parental leave beyond the indemnified months are paid 30% when the parent's individual income (ParentalLeaveEvent.individual_income) is below 2.5 times the yearly trattamento minimo di pensione (art. 34 c. 3 D.Lgs. 151/2001); a year whose minimum the INPS has not published yet (2027) pays them nothing.

    **Applies when:** `parental_leave` applies; the run takes the engine code path.

    **Remediation:** Add the trattamento minimo of each new year to the parental rates when the INPS circular publishes it.

!!! note "parental_month_split · parental_leave · impact unknown · resolved"
    When a rate band or the indemnified months of the parental leave end inside a calendar month, the days of that month are paid in order at the rate of the period each falls in, one day of counter each, the last day what is left of the thirty. INPS attributes the rates to the periods of leave by day, within a month too: circ. 57/2024, example A, gives 30% to 21-31 December 2023 and 80% to 1-20 January 2024, and counts '10 giorni residui' of the further month after 20 days taken.

    **Applies when:** `parental_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: the rates follow the days of each period, as INPS circ. 57/2024.

!!! note "parental_extra_month_share · parental_leave · impact unknown · resolved"
    The days of parental leave accrue the 13th and the other extra months in full at the employer's charge: the leave does not reduce them (art. 34 c. 5 D.Lgs. 151/2001), and no source sets a netting of the share the INPS indemnity holds in its base (art. 23 c. 2); by the maintainer's decision of 2026-11-15 the employer pays the whole rateo, as the text reads.

    **Applies when:** `parental_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved by the decision of 2026-11-15: the employer pays the whole rateo of the extra months.

!!! note "disability_permit_tfr · disability_permits · impact unknown · resolved"
    The days of permit under L. 104/1992 art. 33 c. 3 keep the TFR base. Art. 33 c. 4 refers to art. 43 D.Lgs. 151/2001, which applies art. 34 c. 5: the days are paid and counted in the seniority; no primary source states their TFR base, and by the maintainer's decision of 2026-11-15 they stay in it, as payroll practice holds.

    **Applies when:** `disability_permits` applies; the run takes the engine code path.

    **Remediation:** Resolved by the decision of 2026-11-15: the permit days stay in the TFR base.

!!! note "notice_indemnity_partial · termination_notice · impact unknown · resolved"
    A notice partly worked pays the share of its calendar days left of the indemnity the CCNL band gives in monthly pays; the CCNL clause read (Federmeccanica Sez. Quarta Tit. VIII Art. 1) states the indemnity of the whole notice only, and practice also measures the rest by 30ths or 26ths of the monthly pay.

    **Applies when:** `termination_notice` applies; the run takes the engine code path.

    **Remediation:** Resolved: art. 2118 c. 2 c.c. (https://www.normattiva.it/atto/caricaArticolo?art.versione=1&art.idGruppo=267&art.flagTipoArticolo=2&art.codiceRedazionale=042U0262&art.idArticolo=2118&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=1942-04-04&art.progressivo=0&, sha256 834213e542e77f0f1079835b14c444432e208be59a9d3d4c859ff5ede6c8e11d): 'un'indennità equivalente all'importo della retribuzione che sarebbe spettata per il periodo di preavviso'; a notice partly worked owes the pay of the days left, as the engine computes. How a day of that pay is measured stays the declared residual notice_indemnity_day_measure. Read on 2026-11-15.

!!! note "notice_indemnity_extra_months · termination_notice · impact yes · resolved"
    The indemnity is the monthly pays of the CCNL band on the monthly pay of art. 2121 c.c.; the 13th and 14th the notice would have accrued are not added, although art. 2121 counts 'ogni altro compenso di carattere continuativo', so the indemnity may be understated.

    **Applies when:** `termination_notice` applies; the run takes the engine code path.

    **Remediation:** Resolved: art. 2121 c. 1 c.c. (Normattiva, https://www.normattiva.it/atto/caricaArticolo?art.versione=2&art.idGruppo=267&art.flagTipoArticolo=2&art.codiceRedazionale=042U0262&art.idArticolo=2121&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=1942-04-04&art.progressivo=0, sha256 d0e0175efc4dd4c7e4cc4d8431ed107547531932ccfc6dc5e078b94f0a45e7ec): 'L'indennità di cui all'articolo 2118 deve calcolarsi computando [...] ogni altro compenso di carattere continuativo'. The indemnity carries the rateo of the extra months; read on 2026-11-15.

!!! note "notice_indemnity_tfr · termination_notice · impact yes · resolved"
    The notice indemnity enters the TFR base only when the CCNL puts it there: the Cassazione holds that it is out of it, being referable to a period not worked after the end of the employment, and art. 2120 c. 2 c.c. leaves a different rule to the collective agreement.

    **Applies when:** `termination_notice` applies; the run takes the engine code path.

    **Remediation:** Resolved: the indemnity is out of the TFR base unless the CCNL notice sets tfr_base true.

!!! note "notice_indemnity_day_measure · termination_notice · impact unknown · resolved"
    A notice in calendar days is paid at the monthly pay over 30 for each calendar day ('la retribuzione che sarebbe spettata', art. 2118 c. 2 c.c.): no law sets a daily measure, and by the maintainer's decision of 2026-11-15 a calendar day is a thirtieth of the month unless the CCNL sets its own. A CCNL whose daily quota differs records its own limitation.

    **Applies when:** `termination_notice` applies; the run takes the engine code path.

    **Remediation:** Resolved by the decision of 2026-11-15: a calendar day of notice is a thirtieth of the monthly pay.

!!! note "extraordinary_leave_daily_base · extraordinary_leave · impact unknown · resolved"
    The daily indemnity of the extraordinary leave is the last monthly pay of fixed and continuous items times the monthly payments of a year, over 365 days (366 in a leap year), as INPS circ. 64/2001 par. 4 sets for a month worked full time; for a vertical part time the circular divides the pay of the month by its paid days, rest days included, which ExtraordinaryLeaveEvent.last_month_paid_days states. A vertical or mixed part time that does not state them is paid on the full-time measure, so its indemnity may be misstated.

    **Applies when:** `extraordinary_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: ExtraordinaryLeaveEvent.last_month_paid_days divides the pay of a vertical part time by its paid days (INPS circ. 64/2001 par. 4); a leave that does not state them is paid on the full-time measure with the provisional issue extraordinary_paid_days_unknown, which names the fact.

!!! note "naspi_dismissal_exceptions · naspi_dismissal · impact unknown · resolved"
    The NASpI contribution of the end of an employment that does not state its case (EmploymentPeriod.naspi_case) is read from the cause, the just cause and the contract type alone: a resignation in the protected period of maternity and a mutual agreement before the labour office or on a transfer over 50 km would owe it (INPS circ. 44/2013 par. 1), a collective dismissal would owe 82% for an employer owing the CIGS contribution (L. 205/2017 art. 1 c. 137) and three times without union agreement (L. 92/2012 art. 2 c. 35), the changes of contractor with a social clause and the closures of a construction site of c. 34 would leave it out. The service counts the fixed-term periods before the open-ended contract and leaves out the leave of art. 42 c. 5 D.Lgs. 151/2001 only through EmploymentPeriod.started_on.

    **Applies when:** `naspi_dismissal` applies; the run takes the engine code path.

    **Remediation:** Resolved: EmploymentPeriod.naspi_case states the cases that owe, leave out or multiply the contribution; an end that could be one and does not state it is decided from its cause alone with the provisional issue naspi_dismissal_case_unknown, which names the fact.

!!! note "personal_withholding_same_kind · personal_withholdings · impact unknown · resolved"
    Two garnishments of the same kind, or two salary assignments, share the measure of their kind (a fifth, or the tenth or seventh of the agente della riscossione) in the order of notification: art. 545 c. 4 c.p.c. sets 'un quinto per i tributi ... ed in eguale misura per ogni altro credito' and art. 5 DPR 180/1950 a cessione 'fino al quinto', but no text read says how two orders of the same kind split the measure, so the later order may be under- or overstated.

    **Applies when:** `personal_withholdings` applies; the run takes the engine code path.

    **Remediation:** Resolved: art. 553 c. 1 c.p.c. (Normattiva, https://www.normattiva.it/atto/caricaArticolo?art.versione=4&art.idGruppo=93&art.flagTipoArticolo=1&art.codiceRedazionale=040U1443&art.idArticolo=553&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=1940-10-28&art.progressivo=0&, sha256 b41bf831e63fcaacfe95231f9595da5d0e5619c162cc455a80632bba90c147cd): the judge 'le assegna in pagamento [...] ai creditori concorrenti' and 'L'obbligo di pagamento decorre, per il terzo, dalla notifica dell'ordinanza di assegnazione'. The amount each garnishment takes is the fact of its ordinanza: PersonalWithholding.installment, and two garnishments of one kind without it give the missing-fact issue personal_withholding_unassigned. Read on 2026-11-15.

!!! note "mid_month_level_change · base_salary · impact unknown · resolved"
    A promotion on a day other than the first of a month splits the monthly pay of the run between the level before and the new level by the payable days of the CCNL daily quota on each side of the promotion, component by component, as a month of hire or termination; the hourly quotas of the month read the same split chain. No source sets the split (art. 2103 c.c. gives the higher pay from the assignment): by the maintainer's decision of 2026-11-15 the partial-month rule of the CCNL applies.

    **Applies when:** `base_salary` applies; the run takes the engine code path.

    **Remediation:** Resolved by the decision of 2026-11-15: the month is split by the partial-month rule of the CCNL.

!!! note "arrears_unused_deductions · contract_renewal_arrears · impact yes · resolved"
    The engine computes the rate of the separate taxation of arrears from PriorYearTaxFacts.net_income_biennio (art. 21 cc. 1, 3 TUIR) and reduces the tax by ArrearsEvent.unused_deductions, the deductions of artt. 12 and 13 cc. 1-2 the worker did not use in the years the arrears refer to (art. 21 c. 4). An arrears event that does not state them, among which the una tantum the engine pays itself, is taxed without the reduction, so the tax may be overstated.

    **Applies when:** `contract_renewal_arrears` applies; the run takes the engine code path.

    **Remediation:** Resolved: art. 21 c. 4 TUIR (Normattiva, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1986-12-22;917~art21!vig=, sha256 aafc3e5d5cd7254c7eb52e74051e86f1243b3a7b3cbadcd951daf7bc5e113fc6): 'Gli aventi diritto agli arretrati devono dichiarare al soggetto che li corrisponde l'ammontare delle detrazioni fruite per ciascuno degli anni cui si riferiscono'. The deductions are a fact the worker declares: ArrearsEvent.unused_deductions, and PriorYearTaxFacts.arrears_unused_deductions for the una tantum the engine pays as arrears; unstated, the run carries the missing-fact issue arrears_unused_deductions_unknown. Read on 2026-11-14.

!!! note "pension_extra_deduction_first_employed · pension_fund_contribution · impact unknown · resolved"
    A worker first employed after D.Lgs. 252/2005 came into force may deduct, in the twenty years after the fifth year of membership, the contributions above the annual cap within the room the first five years left, up to half the annual cap (art. 8 c. 6). The withholding agent applies it (AdE circ. 70/E/2007: the employer excludes the deductible contributions from the income of the ritenute): the worker states the deduction of the year as PensionFundEnrolment.extra_deduction, and contributions above the cap left with none stated carry the missing fact extra_deduction.

    **Applies when:** `pension_fund_contribution` applies; the run takes the engine code path.

    **Remediation:** Resolved: the extra deduction is an input of the enrolment.

!!! note "inps_minimum_extra_month · inps_employee · impact unknown · resolved"
    A thirteenth or a fourteenth paid by a run of its own is contributed on its pay, and the ordinary run of the same month is still raised to the minimum daily pay of D.L. 463/1983 art. 7 c. 1 when it is below it. No source found says for every employee whether the extra month counts toward the minimum of the month it is paid in. Reading not taken: it counts, as INPS circ. 196/1995 says for the Fondo Volo, so all or part of the raise of the ordinary run is not due and the contributions shown are too high. The same holds for the ratei paid with a month, by consent or at the end of the employment, for the leave left and for the notice indemnity: they are added to the month raised by itself, and the notice of the run states the base of the other reading (full-time workers who leave on 31 March 2026, at every level of every CCNL whose full month is below the minimum: from 0.09 to 38.81 euros for the worker, the most at level I1 of sistemazioni-idraulico-forestali-impiegati, and from 0.30 to 116.88 for the employer, the most at level VI of vigilanza-privata-federdat-gpg; in the files of tier production at most 26.00 and 81.17, at level 1 of autoscuole-unasca). Two texts lean toward the reading not taken for the ratei paid every month and do not settle it: the UniEmens technical document 4.33 of 29 September 2026, pp. 46 and 54, lets RetribTeorica, brought up to the minimum, hold the extra months already in the monthly pay, for the unemployment benefits; INAIL circ. 25/2026, p. 14, counts the extra months in the contractual hourly pay of a part-timer, compared with the hourly minimum, for the INAIL premium. The base of the run of the extra month is the same in both readings. Largest difference measured in 2026 (full time, no apprentices): sistemazioni-idraulico-forestali-impiegati level I1, June and December, 438 euros of base each, 38.72 for the worker and 112.26 for the employer.

    **Applies when:** `inps_employee` applies; the run takes the engine code path.

    **Remediation:** Closed as a declared reading, not by a source: general criterion for a silent text. The run of the extra month and the raised ordinary run carry the notice inps_minimum_base_extra_month, which does not block. An INPS text for every employee that counts the extra month in its month would lower the raise of the ordinary run. A run that adds pay to a month already paid by another run (an adjustment, a settlement after the last month) stays blocked, since there the reading can move the base of the run.

### Without monetary impact

!!! note ""
    SALARY MODEL: the contractual pay structure provides for a separate national base pay and contingenza. For engine purposes they are consolidated into base_salary (monthly total per tranche). The totals are read in the accordo integrativo of 26 June 2024 (pp. 3-4, the tables of the collective catering). fixed_allowances models the function allowance for quadri: Qa=75 EUR and Qb=70 EUR, from Art. 154 of the CCNL of 8 February 2018 (CCNL 2024-2027), 'assorbibile fino a concorrenza' by the better treatment the employer already gives the worker: what is absorbed is stated by the caller.

!!! note ""
    APPRENTICESHIP (CCNL 8 February 2018, arts. 68 and 72, PDF pp. 74-75, read on the signed scan): the professionalizzante apprentice is paid 80%, 85% and 90% of the qualified pay of the level in the first three years (art. 68 c. 1). Durations (art. 72 c. 1): 36 months for levels 2, 3, 4, 5 and 6s, 24 months for level 6. Level 1, level 7 and the quadri are not destinations of the professionalizzante; the quadri and level 1 are destinations of the alta formazione only (art. 75 c. 4). Art. 75 (PDF p. 77): the first-level apprentice (qualifica, diploma) is paid 50%, 50%, 65% and 70% of the qualified pay on the work hours beyond the training plan, 10% of the qualified pay on the training at the employer (worker-favourable reading of 'di quella che gli sarebbe dovuta', D.Lgs. 81/2015 art. 43 c. 7), nothing on the school hours (dual_apprenticeship primo_livello); the third-level apprentice takes the percentages of art. 68 on the work hours (alta_formazione_ricerca). Art. 74 (PDF p. 76): a seasonal path is paid by the year of the path from the first hire, 95% in the fourth annualità (track professionalizzante_stagionale). Art. 68 c. 4 caps the net pay of the apprentice at that of the qualified worker 'per effetto delle minori trattenute contributive': not reached at the INPS rates of the engine: the highest share, 95%, less the 5.84% of the apprentice is 89.45% of the qualified gross, against 90.24% left to the qualified worker after 9.75667%.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ACCORDO-INTEGRATIVO_Tabelle-Retributive_CCNL_P_E_Risto_Collettiva_Commerciale_Turismo.pdf | tabella_retributiva | 2024-06-26 | [↗](https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ACCORDO-INTEGRATIVO_Tabelle-Retributive_CCNL_P_E_Risto_Collettiva_Commerciale_Turismo.pdf) |
| https://www.fipe.it/wp-content/uploads/2024/06/Contratto-CCNL-05_06_24.pdf | altro | 2024-06-05 | [↗](https://www.fipe.it/wp-content/uploads/2024/06/Contratto-CCNL-05_06_24.pdf) |
| https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ccnl_ristorazione_2018.pdf | altro | 2018-02-08 | [↗](https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ccnl_ristorazione_2018.pdf) |

??? note "Coverage notes"
    SUB-SECTOR: collective catering companies of art. 1 c. 1 par. II (ristorazione collettiva). The general part of the CCNL is the one of pubblici-esercizi-fipe-angem and Titolo X (arts. 222-235) is its own. Not of these companies: the pay of the aziende minori (art. 162: pubblici esercizi and stabilimenti balneari), the service percentage (arts. 166-179) and the CO.VE.L.CO. contribution (art. 38: 'dei soli Pubblici Esercizi'); the 2025 and 2026 tranches apply from 1 September (accordo integrativo 26 June 2024, p. 3: 'Per le aziende di cui all'art. 1 comma 1 paragrafo II, le Parti stabiliscono incrementi dei valori di paga base nazionale mensile nelle modalità di seguito indicate').
    
    2024 RENEWAL: CCNL signed 5 June 2024, validity 1 June 2024 – 31 December 2027 (CNEL code H05Y, deposit 192253). Pay tables: accordo integrativo of 26 June 2024.
    
    SENIORITY INCREMENTS: 6 quadrennial increments (48 months). Per-level amounts of art. 182 of the CCNL of 8 February 2018 (PDF pp. 126-127), paid from the first day of the month after. Paid in the twelve months and the thirteenth, not in the fourteenth (art. 184).
    
    MONTHLY PAYMENTS: 14, the tredicesima of Art. 183 and the quattordicesima of Art. 184 of the CCNL of 8 February 2018 (PDF pp. 127-128). The quattordicesima excludes the matured seniority increments (seniority_increments.excluded_from_extra_months).
    
    HOURLY DIVISOR: 172 for a 40-hour week (Art. 160 of the CCNL of 8 February 2018, PDF p. 116; 190 for a 44-hour week, week_divisors).
    
    INPS: the rates of the terziario (contribution/2026/terziario.json), the sector of the commercial and tourist activities and of the services (art. 49 c. 1 d L. 88/1989).
    
    APPRENTICESHIP PROFILES: art. 72 c. 2 (PDF p. 75) gives 48 months to named profiles of levels 2 and 3 and 42 months to named profiles of level 4, and art. 68 c. 1 (p. 74) pays them 95% in the fourth year: tracks professionalizzante_48_mesi and professionalizzante_42_mesi. An apprentice of levels 2, 3 and 4 states Apprentice.track: professionalizzante for the 36 months of the other profiles.
    
    TRATTAMENTO INTEGRATIVO SPECIALE (L. 199/2025 art. 1 cc. 18-21): for the work of 1 January - 30 September 2026 of a worker who asked for it (PriorYearTaxFacts.special_supplement_requested) with 2025 employment income up to 40,000 EUR, in an employer of food service, tourism or thermal establishments (EmployerProfile.activity), the engine pays 15% of the gross pay of the night hours and of the holiday overtime (AdE circ. 26/E/2023 par. 2: 'calcolata sulla retribuzione lorda'), outside income, as a credit the employer recovers in F24 (capability special_supplement).
    
    HOLIDAY OVERTIME: Art. 126 (PDF p. 99) gives 30% by day and 60% by night for every overtime hour; Art. 132 (p. 103) gives 20% for the hours worked on a festività. No clause links them: art. 126 c. 3 excludes cumulation only with ordinary night work, art. 130 c. 2 only Sunday work with the festività, and the special parts (arts. 246-247, 263-264) and the 2024 renewal repeat or leave them. The overtime of a festività takes both, 50% by day and 80% at night (maintainer decision of 2026-12-23). The reading not taken: the overtime premium absorbs the 20%, 30% by day and 60% at night. Ten hours of a level 4 on 15 August 2026 would be 124.91 by day and 153.74 at night, in place of 144.13 and 172.96. The overtime of the weekly rest day takes 30%, or 60% at night.
    
    Art. 13 c. 10 of the renewal of 5 June 2024 (p. 7), with commi 5-8 of the CCNL 2018 (p. 29): the amounts of November 2027 (A and B 186, 1-3 158, 4-5 140, 6S-7 112) are parameters.equalisation_element. Approximated: the trigger, read from the second-level facts of 2026 where the text asks whether an agreement on the premio di risultato was defined by 31 October 2026 after a platform was presented; the eligibility of comma 5, 'in forza nel mese precedente la scadenza', read as in service in October 2027 with six months of service; the proportion to the days actually worked in 2026, counted in months of more than 15 days; the absorption of comma 8, which takes any individual or collective treatment granted after 1 June 2024 except the fixed amounts of collective agreements signed before 1 July 1993, the engine deducting only the individual elements. The welfare alternative of comma 11 (140 EUR) and the crisis exemption of comma 13 are the employer option guarantee_element. Not modelled: the worker's choice to pay the amount to Fon.Te. (comma 12). Unlike the Federalberghi clause, art. 13 has no territorial floor. The four readings of art. 13 (trigger, eligibility, proportion, absorption) are the rule; the welfare alternative, the Fon.Te. choice and the crisis exemption are facts of the employer and the worker the caller states (maintainer decision of 2026-12-05).
    
    LEAVE RAMP (Art. 114 cc. 4-6 of the text of 8 February 2018, signed scan p. 94, https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ccnl_ristorazione_2018.pdf, sha256 32a2831b6ff1965adf82da1714f46ac6dc46102971012d6f646368837f72cf85): a worker hired after 1 January 2018 has the 32 hours of ex festività for two years, 36 more after two years and the 104 hours after four. 'La norma di cui al comma precedente si applica anche ai contratti a tempo determinato ad esclusione dei contratti a tempo determinato in aziende di stagione di cui all'articolo 89 e dei contratti a tempo determinato di cui all'articolo 90': those contracts (FixedTerm.naspi_exclusion seasonal, FixedTerm.peak_period) accrue the whole reduction from the hire; a fixed term whose cause is not stated takes the ramp, the balance marked inexact. The months of the ramp are the recognised seniority (SeniorityFact) when longer than those since the hire: the sector seniority of a worker taken over in a cambio di gestione (c. 6) is stated as the recognised seniority.
    
    EXTRA AND SURROGA (arts. 104 and 164 of the CCNL of 8 February 2018, PDF pp. 90 and 119-120; table of the accordo integrativo of 26 June 2024, PDF p. 7): the caller states the role extra, the level (4 to 7) and the hours of each service, each paid at least four hours, at an all-inclusive rate: no extra month, no leave, no paid holiday and no TFR. A territorial or better rate is a fact of the employer (PeriodFacts.hourly_pay_elements).
    

## Raw data

The contract file this page is generated from: [`agreement/pubblici-esercizi-fipe-angem-ristorazione-collettiva.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/pubblici-esercizi-fipe-angem-ristorazione-collettiva.json).

## Usage example

```python
--8<-- "docs/examples/agreement/pubblici-esercizi-fipe-angem-ristorazione-collettiva/example.py"
```
