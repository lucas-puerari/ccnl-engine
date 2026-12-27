# CCNL Dipendenti da Proprietari di Fabbricati (Confedilizia)

| | |
|---|---|
| **CNEL code** | `H401` |
| **Sector** | portieri e custodi di condominio |
| **Family** | `servizi-immobiliari` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2025-10-30 |
| **Workers (est.)** | ~40k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Confedilizia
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

1 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🟢 Verified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 129 verified / 3 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-10-30 |
| **Last review** | 2026-12-27 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-05 | claude-opus-5-5 (ai) | The seniority increments of the apprentices, Artt. 126, 127, 128 c. 3 - Scatti di anzianità (profili B, C, D) (PDF p. 76-78), found by a separate research session and checked again on the page. | corrected | No increment during the apprenticeship: seniority_increments.apprentice_amount 0. |
| 2026-11-06 | claude-opus-5-5 (ai) | Art. 36 cc. 5-6 apprenticeship of the ipotesi of 30 October 2025 (p. 36, OCR). | corrected | The 24-month profiles run thirds of 8 months, not the 12-month periods of the 36-month track. |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 33 values read identically by both readings and equal to the file. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | apprenticeship_24_month_profiles: Art. 36(5–6), PDF p. 36, requires 24 months for B2/B4/C4/D1/D3, with 80/85/90% of the qualified worker’s salario conglobato in equal thirds. The existing professionalizzante_24 track has precisely these destination levels and 0–8/8–16/16–24 month percentages; the engine selects t |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 122 c. 2-3 B5 short-schedule premium, PDF pp. 74-75, and Tabella B p. 10. | corrected | Art. 122 c. 2 raises the B5 salario conglobato by 15% for a weekly schedule below 8 hours; added allowance B5_ORARIO_RIDOTTO with the computed monthly values and resolved the limitation. |
| 2026-11-10 | claude-opus-5-5 (ai) | Table C and first-employment note on signed renewal PDF p. 11 (OCR checked against cached PDF). | corrected | First-employment C4 monthly rates are 1290.52, 1316.33 and 1342.66 in 2026, 2027 and 2028; maximum 12 months of effective service. Caller selects eligibility and changes to C4 when it ends. |
| 2026-11-10 | claude-opus-5-5 (ai) | Tables A, A-bis, A-ter, A-quater pp. 2, 4, 6, 8; Arts. 43, 49, 117, 119 pp. 40, 43, 72-73. | corrected | Added nine printed full-time monthly salaries and Art. 125 post-2004 seniority steps of EUR 10.00; hourly divisors 195/208 and TFR-only accommodation valuation remain limitations. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 117(1)-(3) hourly coefficients and Arts. 119-120 ordinary pay elements, cached scanned PDF pp. 72-74. | corrected | A2/A4/A7/A9 use 208; A1/A3/A5/A6/A8 use 195; B/C/D use 173. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the source. | corrected | The 180 days of art. 105 c. 7 count over the calendar year. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-12-05 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-12-05 | claude-opus-5-5 (ai) | Night, holiday, Sunday, rest-day and shift supplements against the signed text. | corrected | The file had no supplement band. |
| 2026-12-05 | claude-opus-5-5 (ai) | The normale paga oraria of art. 117 against the signed renewal of 30.10.2025. | corrected | The file divided every profile by 173 on the minimo only; art. 117 divides the profiles A by 208 or 195 and takes the elements of art. 119. |
| 2026-12-06 | claude-opus-5-5 (ai) | Closure of the open items by maintainer decision of 2026-12-06 against the signed renewal of 30.10.2025. | corrected | Travel: the signed text has no diaria or travel-expense clause; work_rules.capability_basis.travel_allowance set to none_in_ccnl (maintainer decision of 2026-12-06).<br>C1 and C2 modelled with the Tabella C stipendio, the art. 30 indennità di funzione of C1, the art. 127 scatti and no overtime band (maintainer decision of 2026-12-06).<br>A2, A4, A7, A9: the art. 134 c. 3 conventional values of the lodging in kind enter the TFR only; the art. 51 c. 4 lett. c TUIR fringe of the lodging is computed from Employment.service_lodging (maintainer decision of 2026-12-06). The limitation is narrowed to the art. 115 indennità supplementari, the substitute amounts and the pre-2004 seniority.<br>C4 1° impiego: transition to C4 after 12 months of effective service from the hire date, pushed by the days not of effective service the runs see; the limitation c4_first_employment_eligibility is closed (maintainer decision of 2026-12-06).<br>The pre-2004 frozen scatti of art. 125 c. 5 are the worker's EarnedIncrements (SeniorityFact.earned); the limitation no longer lists them.<br>C4 1° impiego: maternity, paternity, parental leave and injury count as effective service by law and by art. 95 c. 2; absences of hours add up to days at the worker's daily hours (coordinator correction of 2026-12-06).<br>Art. 44 c. 9: the 27% rotating-shift premium of the porters with lodging modelled as day and night shift bands on the salario; the C1/C2 premiums of art. 63 recorded as the text's reading (coordinator correction of 2026-12-06).<br>Service lodging substitutes modelled (heating 33.96 by heating months, probation housing 123.31, non-resident 11.50 a room, stated energy value and autonomous refund); art. 115 allowances are individual elements; the limitation unpriced_accommodation_and_excluded_profiles is closed (coordinator correction of 2026-12-06).<br>C4 1° impiego: sickness counts as service (art. 2110 c. 3 c.c.) and no longer pushes the end of the entry pay; only unpaid absences and extraordinary leave do (maintainer decision of 2026-12-06). |
| 2026-12-10 | claude-opus-5-5 (ai) | The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text. | corrected | Art. 53 c. 2 (PDF p. 44, OCR): 15% 'fino alla nona ora giornaliera', 20% 'dalla decima ora giornaliera straordinaria compresa in poi'. Both bands were coded OT_DIURNO and the second had a weekly threshold of 5, which the engine read as 5 hours worked in the week (20% from the first overtime hour). The tier is daily: the second band is now OT_DIURNO_DALLA_10 with hour_threshold_per_day 9 and no weekly threshold. |
| 2026-12-10 | claude-opus-5-5 (ai) | The overtime bands by professional profile against arts. 48, 53, 57, 61, 63 and 72 of the signed text. | corrected | Art. 53 c. 2 (Capo II, portieri senza alloggio, PDF p. 44) and art. 72 c. 2 (Capo VII, profili D, p. 52): 15% to the 9th hour of the day, 20% from the 10th. Art. 61 c. 1 (profili B) and art. 63 c. 1 (profili C), p. 48: a flat 20%. The two tiered bands named every level but C1 and C2, so profiles B and C were paid 15% for the first hours: the tiered bands now name A1-A9 and D1-D4, and OT_DIURNO_PROFILI_B_C (20%) names B1-B5, C3, C4 and C4_PRIMO_IMPIEGO. The profiles are the level codes of art. 18 (pp. 22-24), so the bands use levels, not roles or categories: no input beyond the level is needed.<br>Profiles A with accommodation (Capo I): art. 48 (p. 43) sets no overtime rate; art. 57 c. 6 (p. 46) sends the overtime of the part-time profiles A, with or without accommodation, to art. 53. A2, A4, A7 and A9 keep the art. 53 tier: maintainer decision of 2026-12-06 (general criterion: worker-favourable reading).<br>Night overtime: 40% in arts. 53 c. 4, 61 c. 3, 63 c. 3 and 72 c. 4; the bundle had no night overtime band, so such an event was blocked. Added OT_NOTTURNO 0.40 for the same levels.<br>Pages read by OCR of the page images of the signed hypothesis (sha256 4d08a1dd). |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of arts. 132 to 139 of the renewal of 30 October 2025. | corrected | Arts. 132 to 139: the notice was not encoded; the start on the 1st or 16th is an option of the clause, so the notice runs from the next day. |
| 2026-12-22 | claude-opus-5-6 (ai) | The daily hour threshold of the overtime bands: which hours of the day it counts. | corrected | Arts. 53 c. 2 and 72 c. 2 (pp. 44 and 52, read on the page): 15% 'fino alla nona ora giornaliera', 20% 'dalla decima ora giornaliera'. The count is of the hours worked in the day, not of the overtime ones: the band says it (daily_count) and stays unresolved. |
| 2026-12-22 | claude-opus-5-6 (ai) | The hours worked in the day that place the daily overtime tier. | corrected | Arts. 53 c. 2 and 72 c. 2 (pp. 44 and 52, read again on the page): 'fino alla nona ora giornaliera' and 'dalla decima ora giornaliera'. The 20% starts after 9 hours worked in the day, stated by the caller; no input gives the hours worked on an ordinary day exactly. |
| 2026-12-23 | claude-opus-5-6 (ai) | Table A-bis on the substitute amounts of the lodging (p. 5), from the quotes stored in the file. Whether each is owed in a month wholly without pay. | corrected | RISCALDAMENTO_SOSTITUTIVA: It stays in a month wholly without pay (owed_without_pay): a porter on unpaid leave may still live in the unheated lodging. The clause on the lodging in an unpaid leave has not been read (the document is a scan); if the lodging is not kept, that month pays none of the 33.96.<br>ALLOGGIO_PROVA: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 123.31. The document is a scan: its clause on unpaid leave was not looked for.<br>ALLOGGIO_SOSTITUTO_VANO: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 11.50 a room. The energy the employer states for the same substitute (Employment.service_lodging.energy_substitute) follows the rooms. The document is a scan: its clause on unpaid leave was not looked for. |
| 2026-12-25 | claude-opus-5-6 (ai) | Arts. 104-108, 110 and 147 and Table E of the agreement of 30 October 2025, on the page images of pp. 13 and 67 and the OCR of the others; INPS circ. 194/2014 allegato 1, Tabella 7.20. | corrected | INPS: the file paid every worker the rates of the cleaners. A porter (A, D1) pays 8.84% instead of 9.19% and the employer 0.35 and 2.44 points less; for the office staff (C, D2, D3, D4) the employer owes no 2.44 of sickness. The porters' 32.30% rests on the INPS table of 2014: no later one of the CSC was found.<br>Sickness: 65% to day 20 and 75% from day 21, the first two days paid from an illness of 9 days, nothing in the first three months; the file had 60% and no waiting day. Profiles B have the INPS indemnity alone.<br>One-off: the installments of June 2026 and June 2027 were missing. Table E read on the page image: 16 rows, each installment a third of its total to the cent. |
| 2026-12-25 | claude-opus-5-6 (ai) | Arts. 6, 11, 20, 21, 23, 43, 46, 113 to 121, 130 and Tables A to A-quater and D of the ipotesi of 30 October 2025 (pp. 2-9, 12, 13, 16, 17, 25-30, 41-43, 70-74, 78), read on the page images. | corrected | The assistance contribution of art. 6 was missing: 0.40% of the worker, 1.70% of the employer (0.40% for profiles B).<br>The health fund of art. 113 was missing: 6.00 EUR a month of the employer, 12.00 from February 2027.<br>The allowances of the tasks on the building (arts. 20, 21, 23, 43, 46, 115 and 118, 29 of them) were left to Employment.individual_elements: they are data now, paid on the units the caller states; the on-call duty is paid to a full-time porter with lodging unless stated as 0. |
| 2026-12-26 | claude-opus-5-6 (ai) | Arts. 43, 49, 57, 58, 60, 62, 67 to 69, 76, 77, 79, 81, 84, 91, 95, 111, 112, 116, 117, 122, 125 to 134, 140 and 143 of the ipotesi of 30 October 2025, on its OCR; pp. 46, 50, 54, 56 to 58, 70, 76 to 78, 80 and 83 read on the page images too. | corrected | Added the ferie, the permits and their payment at the end of the year and of the employment: arts. 81 and 84 were not in the file.<br>Added 1/26 of the month for the four former festivities and for a holiday in a sickness: art. 79 c. 4 and its note were not in the file.<br>The INAIL indemnity is advanced for the injuries from 1 January 2026 (art. 112 c. 2) and counts the week of the profile: 48 hours with lodging, 45 without. It was counted on 40.<br>Added the supplementary hours at 27%, out of the TFR (arts. 57, 67 and 76), and the 5% of the elastic clause (arts. 58, 68 and 77).<br>Added the doubled notice after a change of ownership (art. 143 c. 4) and the lodging in the notice in lieu (art. 132 c. 3).<br>The increments matured up to 2003 were paid at the later amount, and the service counted from before the first day of art. 129: a C4 hired in 1998 was paid 119.97 a month and is due 116.97; a B1 hired in 1985 was paid 207.60 and is due 134.94.<br>The 15% of a B5 below 8 hours a week reaches the increments too (art. 126 c. 4).<br>Added Fon.Te., 2.05% and 0.55%, with its enrolment fee (art. 111).<br>OPEN: the pay by the hour of B, D2 and D4 (arts. 122 and 124) is paid as a month, so their paid day of leave, holiday at 1/6 of the week and month of more or fewer hours are not there yet. |
| 2026-12-26 | claude-opus-5-6 (ai) | Arts. 79, 81, 84, 85, 87, 92, 117, 118, 122, 124, 125, 130 and 142 and Tables B and D of the ipotesi of 30 October 2025, on its OCR; pp. 10, 12, 74 and 75 read on the page images too. | corrected | The profiles B, D2 and D4 are paid by the hour (arts. 122 and 124): they were paid a month of 173 hours whatever the month. A full-time B4 had 1,342.34 and is due 1,241.44 in February 2026, 1,365.58 in March and 1,406.97 in April.<br>A holiday of who is paid by the hour is 1/6 of the week and not 1/26 of the month (art. 79 cc. 3 b and 4): 52.79 and not 52.69 on a B4 with two increments.<br>The allowances of the tasks are minimum monthly amounts (art. 118): whole for a whole month, whatever its hours.<br>The porters hired before 1980 had twelve increments at the later amounts: the eight up to 2003 are at 7.75, or 1.03 when matured before 1974, and the four later ones at 10.00 (art. 125 cc. 1 to 3 and 10).<br>The EUR 1,600 of art. 142 c. 3 is due to who lived with the porter who died, not to the worker: out of the runs. |
| 2026-12-26 | claude-opus-5-6 (ai) | The salary table in force before the renewal (agreement of 24 January 2022, p. 2, on its page image) for the 5% tax of L. 199/2025 art. 1 c. 7, arts. 99, 144 and 147 c. 4 of the ipotesi of 30 October 2025 on its OCR, and its text by OCR again for the pay clauses without a row of the survey. | corrected | The file did not list its renewal, so the increase was taxed as ordinary income: with up to EUR 33,000 of employment income in 2025 it is taxed at 5%. An A3 with two increments and 30,000 had 1,256.30 net in April 2026 and has 1,290.24.<br>The fine of art. 144 c. 3 had no cap in the file: four hours of the salario, 27.88 for an A3.<br>The suspension of art. 144 and the indemnity of a new parent who resigns (art. 99) were computed but had no row in the inventory. |
| 2026-12-26 | gpt-6-sol (ai) | The clauses that move money, in five blind packets (time and holidays, pay, absences and funds, end of the employment, and the table of 2022 with the INPS rates of circ. 194/2014), read on the page images alone, without our values and without being told there were any. Names, signatures, initials and stamps were cut away. The answers were compared with the file by claude-opus-5-6. Whether the INPS rates of 2014 still hold is not a question the pages answer: see the note INPS. | flagged | Every amount that both could compute is the same, but for the points below.<br>Increments of a B1 hired in May 1985: it has 186.84 a month, counting from 1985; the file has 134.94, because art. 129 f) (p. 78, read again on the image) has the service of this profile start on 1 January 2000 at the earliest.<br>Increments of an A3 hired in January 1968: it has 102.00 a month, all the eight old ones at 7.75; the file has 95.28, with the one matured before 1974 at 1.03, as art. 125 cc. 3 a), 5, 6 and 7 say ("scatti [...] maturati a far data dal 1° gennaio 1974").<br>The table of 2022 and the INPS rates by group are the same as the file. It notes that the table alone does not say that its amounts went on after 2022: the file takes that from art. 147 c. 4 ("periodo di vacanza contrattuale, durante il quale ha prodotto i suoi effetti il CCNL scaduto").<br>Yard and garden above 300 and 100 square metres: it reads the excess alone (1.94 each); the file pays the whole area (7.76 and 3.88), the maintainer's reading in favour of the worker.<br>Sickness longer than 14 days: art. 106 c. 1 a) contradicts itself on the first days; it prefers, with low confidence, the payment of the file from the first day past 8 days.<br>Holiday on 19 March: it prefers 1/26 of the pay without the increments (52.28); the file counts them (53.05), as art. 117 puts them in the pay.<br>Doubled notice after the sale of the building: it reads the notice of the worker as doubled too, with low confidence; the file doubles that of the employer alone.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 44 to 25, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes, levels.A1-A9.base_salary, levels.A2.fixed_allowances, levels.A7.fixed_allowances, levels.A9.fixed_allowances, levels.C1, levels.C2, levels.C4_PRIMO_IMPIEGO.base_salary, levels.hourly_base_provenance, levels[*].fixed_allowances ALLOGGIO_PROVA, levels[*].fixed_allowances ALLOGGIO_SOSTITUTO_VANO, levels[*].fixed_allowances RISCALDAMENTO_SOSTITUTIVA, levels[B5].fixed_allowances[B5_ORARIO_RIDOTTO], parameters.seniority_increments, parameters.seniority_increments.amount_by_level, parameters.task_allowances, parameters.una_tantum, work_rules.absence_rules, work_rules.capability_basis.travel_allowance). With them go 13 of the 19 ids of rechecks, whose list the entry no longer covers: 2026-11-05-ai-apprentice-seniority, 2026-11-09-ai-portieri-b5-short-schedule, 2026-11-10-ai-c4-entry, 2026-11-10-ai-a-profile-monthly, 2026-11-10-ai-a-profile-hourly-divisor, 2026-11-15-ai-portieri-fabbricati-confedilizia-comporto-window, 2026-12-06-ai-portieri-fabbricati-confedilizia-closure, 2026-12-23-ai-portieri-fabbricati-confedilizia-month-without-pay, 2026-12-25-ai-portieri-fabbricati-confedilizia-inps-sickness-one-off, 2026-12-25-ai-portieri-fabbricati-confedilizia-funds-and-tasks, 2026-12-26-ai-portieri-fabbricati-confedilizia-leave-and-absences, 2026-12-26-ai-portieri-fabbricati-confedilizia-hourly-pay, 2026-12-26-ai-portieri-fabbricati-confedilizia-renewal-and-fine. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: porters (absence, end, pay, rates, time) (5 packets, 58 questions; blind); porters pay tables a and b (2 packets, 13 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. Added at 11:46: a blind reading of the points that were left out (packet leftovers-9, one question each). | corrected | levels[B5].fixed_allowances[B5_ORARIO_RIDOTTO], not settled: the 15% on the pay was read; whether it is due on the increments too is not said. The file counts them, in favour of the worker.<br>parameters.task_allowances, not settled: the prices were read. Four points stay open: the mail prices of the A levels given to B5, the waste price of a part-timer (paid whole in the file: 0.50 to 1.50 a unit), tasks h to o for A6 and A7, a part of a month.<br>work_rules.absence_rules, not settled: the text has no rule for the deduction of an unpaid absence; the reader finds 1/26 and the hourly divisors of art. 117.<br>work_rules.capability_basis.travel_allowance: the text is silent on the trasferta, and the file says none.<br>work_rules.time_supplements.overtime_bands, lodged porters: the reader finds no rate for their daytime overtime and prefers not to extend the 15% and the 20%; the file applies them, in favour of the worker. OPEN.<br>The entry of the same day says that every amount that both could compute is the same: that was so for the amounts asked in its five packets. The tables a and b then read all the others.<br>Readings that the second model contradicts and the file keeps, declared; open: note 12: no overtime for C1 and C2 is a decision of ours, not words of the text; declared; note 15: part time follows the average of six months in the text; declared limit; note 16: art. 6 c. 6 names the TFR among the items of the base; the file leaves it out (declared).<br>The second model contradicts these notes; read again on the page, the file is right: note 2: the exception of C1 and C2 is in the file; note 14: the consent of A and D is declared as not checked; note 19: the pay is owed for the day worked, as the caller states it.<br>Notes 3 and 17: the energy substitute in the TFR base and one unit for two boilers in different rooms are readings, not settled by the words.<br>Note 24, the 5% of L. 199/2025: the law speaks of the increases paid under a renewal and not of the minimums alone. The file taxes in the ordinary way the new allowance for the keys and the 0.10 added to that for the parcels, and declares it: about 13.50 a month of net for five flats. OPEN, against the worker.<br>Note 9, INPS, read blind on circ. 194/2014, Tabella 7.20, and circ. 9/1996: pension rate of the porters 32.30, 8.84 of it the worker's, 26.19 in all for the employer; the porters are named among who never owed the ex GESCAL contribution. No table after 2014 was found. Not on those pages: the comparison with PagheOpen and the 4.76 a month of the other reading, which is our arithmetic. |
| 2026-12-27 | claude-opus-5-6 (ai) | The note on the advance on the TFR, rewritten because the engine now taxes an advance paid by an employer that withholds tax. Written at 01:44. | corrected | The note said that a TfrAdvanceEvent is refused for an employer that withholds tax: no longer true. |
| 2026-12-27 | claude-sonnet-5-6 (ai) | The note on the advance on the TFR compared by another model with the pages of the CCNL, art. 19 TUIR, circ. 29/E of 2001 and two runs of January 2026. Entry written at 01:53. | confirmed | CHOICE: 'quelle già corrisposte' is read as the advances already paid; it may also mean any other share of the TFR already paid. The run checks neither.<br>CHOICE: 3,000.00 paid in January 2026 out of 15,000.00 with 1,000.00 of revaluations are taxed 644.29; its own count is 644.00, on the fund before the quota of the month. The law gives no formula for the share of the revaluations.<br>PROGRAM, not shown by the runs it had: an advance without the TFR accrued before it, the limits not checked, TfrFundBalance and the end of the employment. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `C1` | C1 — quadro (administrative manager, art. 18); monthly stipendio, no hours limit under art. 62 c. 2, no overtime | € 2,326.44 | 2028-01-01 |
| `C2` | C2 — impiegato con funzioni ad alto contenuto professionale (art. 18); monthly stipendio, no hours limit under art. 62 c. 2, no overtime | € 2,133.41 | 2028-01-01 |
| `C3` | C3 — custode qualificato (qualified custodian, senior grade) | € 1,868.50 | 2028-01-01 |
| `B1` | B1 — portiere con mansioni di custodia (senior doorman with custody duties) | € 1,580.47 | 2028-01-01 |
| `C4` | C4 — custode (custodian, 40 h/week without accommodation) | € 1,573.72 | 2028-01-01 |
| `B2` | B2 — portiere (doorman/caretaker, standard profile) | € 1,502.58 | 2028-01-01 |
| `B3` | B3 — portiere part-time (part-time doorman/caretaker) | € 1,500.00 | 2028-01-01 |
| `D1` | D1 — addetto servizi speciali (special services worker) | € 1,498.07 | 2028-01-01 |
| `D2` | D2 — addetto servizi generali (general services worker) | € 1,496.70 | 2028-01-01 |
| `D3` | D3 — addetto servizi generali (general services worker) | € 1,496.70 | 2028-01-01 |
| `D4` | D4 — addetto servizi generali (general services worker) | € 1,496.70 | 2028-01-01 |
| `A9` | A9 — porter with service accommodation (48 hours/week); full-time monthly base and level-specific hourly divisor | € 1,416.48 | 2028-01-01 |
| `A8` | A8 — porter without service accommodation (45 hours/week); full-time monthly base and level-specific hourly divisor | € 1,416.48 | 2028-01-01 |
| `A4` | A4 — porter with service accommodation (48 hours/week); full-time monthly base and level-specific hourly divisor | € 1,414.23 | 2028-01-01 |
| `A3` | A3 — porter without service accommodation (45 hours/week); full-time monthly base and level-specific hourly divisor | € 1,414.23 | 2028-01-01 |
| `B4` | B4 — addetto pulizie aree comuni (common areas cleaner) | € 1,396.57 | 2028-01-01 |
| `A7` | A7 — porter with service accommodation (48 hours/week); full-time monthly base and level-specific hourly divisor | € 1,352.29 | 2028-01-01 |
| `A6` | A6 — porter without service accommodation (45 hours/week); full-time monthly base and level-specific hourly divisor | € 1,352.29 | 2028-01-01 |
| `C4_PRIMO_IMPIEGO` | C4 first-employment office clerk: the caller states the first job by selecting it; the engine pays C4 once 12 months of effective service from the hire date are past | € 1,342.66 | 2028-01-01 |
| `B5` | B5 — pulitore/lavascale (cleaner/stair cleaner) | € 1,315.60 | 2028-01-01 |
| `A5` | A5 — porter without service accommodation (45 hours/week); full-time monthly base and level-specific hourly divisor | € 1,290.53 | 2028-01-01 |
| `A2` | A2 — porter with service accommodation (48 hours/week); full-time monthly base and level-specific hourly divisor | € 1,290.53 | 2028-01-01 |
| `A1` | A1 — porter without service accommodation (45 hours/week); full-time monthly base and level-specific hourly divisor | € 1,290.53 | 2028-01-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 12 increments

| Level | Increment (monthly) |
|---|---:|
| `A1` | € 10.00 |
| `A2` | € 10.00 |
| `A3` | € 10.00 |
| `A4` | € 10.00 |
| `A5` | € 10.00 |
| `A6` | € 10.00 |
| `A7` | € 10.00 |
| `A8` | € 10.00 |
| `A9` | € 10.00 |
| `B1` | € 17.30 |
| `B2` | € 15.57 |
| `B3` | € 15.57 |
| `B4` | € 13.84 |
| `B5` | € 10.38 |
| `C3` | € 16.67 |
| `C4` | € 13.33 |
| `D1` | € 10.00 |
| `D2` | € 10.00 |
| `D3` | € 10.00 |
| `D4` | € 10.00 |
| `C1` | € 23.33 |
| `C2` | € 20.00 |

## Apprenticeship

**professionalizzante_36** (type: `percentage`)  
Destination levels: `B1`, `C3`  
percentage: 1.00

**professionalizzante_24** (type: `percentage`)  
Destination levels: `B2`, `B4`, `C4`, `D1`, `D3`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "portieri-fabbricati-confedilizia/b5_short_schedule_premium · base_salary · impact yes · resolved"
    B5 SHORT SCHEDULE (art. 122 c. 2, PDF p. 75): a B5 worker with stated weekly hours below 8 receives 15% of the salario conglobato as allowance B5_ORARIO_RIDOTTO, proportioned to the hours like the conglobato. The percentage base is the conglobato (art. 122 c. 1 lett. a) and the scatti, to which art. 126 c. 4 applies the same comma, without the individual elements; a worker without stated weekly hours is treated as full time and receives nothing.

    **Applies when:** `base_salary` applies; level in B5.

    **Remediation:** Resolved: allowance B5_ORARIO_RIDOTTO gated by Employment.weekly_hours below 8, read on 2026-11-09.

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

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.confedilizia.it/retribuzioni-dipendenti-da-proprietari-di-fabbricati/ | tabella_retributiva | 2025-10-30 | [↗](https://www.confedilizia.it/retribuzioni-dipendenti-da-proprietari-di-fabbricati/) |
| https://lexplain.it/ccnl-dipendenti-portieri-fabbricati-aumenti-stipendio/ | tabella_retributiva | — | [↗](https://lexplain.it/ccnl-dipendenti-portieri-fabbricati-aumenti-stipendio/) |

??? note "Coverage notes"
    RENEWAL 2025: CCNL signed 2025-10-30. Normative provisions from 2025-11-01; the salary tranches from 2026-01-01, the first instalment of the una tantum with the pay of November 2025. Expiry 2028-10-31 (art. 150). Signatories: Confedilizia + FILCAMS-CGIL, FISASCAT-CISL, UILTuCS.
    
    CONGLOBATED MINIMUMS: base_salary values are the monthly conglobated tabular minimums (paga base + contingenza rolled in), as published by Confedilizia at confedilizia.it/retribuzioni-dipendenti-da-proprietari-di-fabbricati. The allowances of the tasks on the building are apart: see BUILDING TASKS. Back-calculation: B1 2026 = 1519.10 / 173 = 8.78 EUR/h; C3 2026 = 1795.94 / 173 = 10.38 EUR/h; D1 2026 = 1439.90 / 173 = 8.32 EUR/h — consistent divisor confirmed.
    
    HOURLY DIVISOR: 173 h/month (40 h/week x 52/12). Applicable to profiles B (B1-B5), C3, C4, D (D1-D4) per Art. 60 (B profiles), Art. 62 comma 1 (C3/C4), Art. 69 commi 1-2 (D profiles) — all 40 h/week standard schedule. It is also the divisor of the pay by the hour of B, D2 and D4: see HOURLY PAY.
    
    SALARY TRANCHES: three annual steps — 2026-01-01, 2027-01-01, 2028-01-01 — Tables A to D (three columns: 2026, 2027, 2028). D1 is a separate row (1439.90/1468.70/1498.07); D2-D3-D4 share a combined row (1438.58/1467.35/1496.70).
    
    SENIORITY INCREMENTS (arts. 125 to 129, PDF pp. 75-78): one every 36 months, 12 at most, each at the amount of the day it matured: EUR 7.75 up to 31 December 2003 and 10.00 later for the profiles A, the two columns of arts. 126 and 127 for B and C, 10.00 for D. The service counts from the first day of art. 129 for the profile at the earliest, so a seniority stated from the hire is enough (SeniorityFact.since), without the time of an apprenticeship for the profiles B, C and D, which does not count; what the payslip shows as matured is SeniorityFact.earned, and prevails. A porter A1 to A4 hired before 1980 had the eight increments that were the maximum up to 2003: the four later ones are at 10.00 (art. 125 c. 10), and those matured before 1974 at 1.03. For the ninth the time after the eighth counts at 40%, and not before 1 January 2004: all twelve are matured by 2016 for a worker with eight at the end of 2003. Hired in 1975: 8 x 7.75 + 4 x 10.00 = 102.00. The increments of a B5 below 8 hours a week take the 15% of art. 122 c. 2 (art. 126 c. 4).
    
    ADDITIONAL MONTHS: 13 (tredicesima only — Art. 130 'Gratifica natalizia'). Art. 130 provides tredicesima in December equal to one monthly salary.
    
    INPS: the rates of the terziario (CSC 7.06.01), less what the porters and the office staff do not pay: the levels are meta.insured_groups, the shares inps.insured_groups of the contribution file. An apprentice pays the rates of the law, whatever the group. CARRIED OVER FROM 2014: the IVS of the porters (A1 to A9 and D1), 32.30% and 8.84% of it the worker's, is that of INPS circ. 194/2014, allegato 1, Tabella 7.20; no later INPS table of the CSC was found. The 0.70 less is the ex GESCAL contribution, which the porters never owed: L. 335/1995 art. 3 c. 24 made it IVS only for who owed it, and INPS circ. 9/1996 names the porters among who does not. The table of an independent payroll program, PagheOpen 02.80.34, has the same 26.19 and 8.84. Reading not taken: the sector rates, 4.76 a month more for the worker and as much for the employer on an A3. An F24 of a condominium with a porter has not been seen.
    
    APPRENTICE SENIORITY (Artt. 126, 127, 128 c. 3 - Scatti di anzianità (profili B, C, D), p. 76-78): no increment during the apprenticeship: 'L'eventuale periodo di apprendistato non sarà considerato utile agli effetti degli scatti di anzianità.' seniority_increments.apprentice_amount 0. OCR of the scan; art. 36 c. 5 admits apprentices only to profiles B, C and D, whose three articles carry the same comma.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 105 c. 7, CCNL (CNEL archive, PDF in base64), PDF p. 55, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/238224, sha256 8e06dc0540dce0b2e2d06329ea732f7ae5e0eabc1df519ba1eac6e1d6d16d2b6): 'Durante la malattia il lavoratore ha diritto alla conservazione del posto fino a 180 giorni di calendario per ogni evento, con il massimo di 180 giorni nell'arco di un anno civile, per tale intendendosi il periodo dal 1° gennaio al 31 dicembre di ogni anno.' Modelled as sickness_rules.comporto_calendar_year with max_duration_days 180.
    
    TERMINATION NOTICE: arts. 132, 135, 137 and 139 by profile, lodging and service, for either cause, from the next day (the start on the 1st or 16th is optional). The elimination of the porterage (art. 133, 12 months for profile A) is the dismissal ground closure. A dismissal of a profile A received within a year of a transfer of the building or of the formation of a condominium has the notice doubled (art. 143 c. 4): the caller states the day of the change (NoticeIndemnityEvent.ownership_changed_on); the 12 months of the elimination stay 12. The indemnity in lieu counts the lodging at its conventional values, as the equivalent of the lodging enters the pay of art. 2121 c.c. that art. 132 c. 3 names. Not checked: the consent of the worker to the notice paid in lieu.
    
    SICKNESS OF PROFILES A, C AND D (art. 106, PDF pp. 67-68), what the caller decides: the causes of c. 7 (cosmetic treatment, alcohol and drugs, listed sports, races, wilful crimes) are owed no indemnity, so such an illness is not stated as a sickness of the run; the loss of the indemnity at a missed check (art. 105 c. 6) is not computed and blocks; the indemnity of a part time follows the contractual hours, not the average of the six months before (c. 2).
    
    FUNDS OF THE CASSA PORTIERI: the assistance contribution (art. 6, PDF pp. 16-17) and the health fund (art. 113, pp. 70-71) are owed by whoever applies the agreement (art. 6 c. 1 'chiunque si avvalga'; art. 11 c. 3 'obbligatoria per tutti i datori di lavoro ed i lavoratori'), so every run posts them whether or not EmployerProfile.contractual_funds names them: the agreement prints no element in their place. The assistance contribution is read on the pay in the INPS base, not on the minimum base of INPS: art. 6 c. 6 speaks of the 'retribuzione lorda'. It leaves the TFR out, which art. 6 c. 6 names among its examples and which is not in the 'imponibile previdenziale' of the same sentence. The worker's 0.40% lowers the net pay and not the IRPEF base.
    
    LEAVES (arts. 81 and 84, PDF pp. 57-58): 26 working days a year from Monday to Saturday, or 30 calendar days for a profile B who does not work on every day of the week, stated by Employment.full_time_week_days 5; permits of 60 hours (A), 20 (B) and 28 (C and D), less in proportion for a part time. The permits left at 31 December are paid with December at the hourly pay, unless the parties agree to carry them (EmployerProfile.permit_carryover true). The day of medical prevention of art. 84 c. 8, from 2026, asked for and proved by the worker, is an absence with pay: stated or not, it changes no amount for who is paid by the month.
    
    HOLIDAYS (art. 79, PDF pp. 55-56): 1/26 of the month for a holiday on the weekly rest, and for one that falls in a sickness, beside the indemnity. The four former festivities (19 March, Ascension, Corpus Domini, 29 June) are paid 1/26 each when they are working days, with the notice former_festivity_paid: a worker who had a rest day in their place is stated in PeriodFacts.holidays_as_permit. In Rome 29 June is the patron saint day, a holiday.
    
    TFR ADVANCE (art. 134 c. 6, PDF p. 80, and the same words for the other profiles in arts. 136, 138 and 140, pp. 81-82): besides that of art. 2120 of the civil code, once a year at the request of the worker, up to 50% of the TFR matured from January 2013, net of what went to a pension fund and of the advances already paid. The employer states it as a TfrAdvanceEvent: the run pays it whole, outside the INPS base, and withholds its separate tax (art. 19 c. 4 TUIR); without the TFR accrued before it, stated or in the state, the advance is paid without the tax and the run is incomplete. The run does not check these limits. An advance paid before the first run of the engine is stated in TfrFundBalance with its taxable and its tax. The end of the employment takes the advance off the TFR and settles the tax.
    
    THIRD ELEMENT (art. 116, PDF p. 72): a third element of the provincial agreements still in payment is personal and stays, less EUR 5.16: the caller states it, already lowered, as an Employment.individual_elements entry that is not absorbable.
    
    HOURLY PAY (arts. 122 and 124, PDF pp. 74-75; tables B and D, pp. 10 and 12): the profiles B, D2 and D4 are paid by the hour, at the hourly values printed under the tables (B4 7,759 in 2026: 1,342.34 / 173 cut to the third decimal); the scatti and the other monthly elements at 1/173 without a cut, so that the 15% of a B5 below 8 hours a week can be a cent or two above the printed 8,405. The engine counts the hours to pay from the calendar: the week of the worker (Employment.weekly_hours, work_pattern, full_time_week_days, weekly_rest_day; five days when not stated) on the days of the month, less the holidays and the absences the run holds, with the notice hourly_pay_hours_counted, which does not block; PeriodFacts.ordinary_hours_worked takes its place, with the ferie and the paid permits in it and the holidays left out. Full time in 2026: a B4 has 1,241.44 in February (160 hours) and 1,365.58 in March (176), not 1,342.34. A holiday is a sixth of the hours of the week (art. 79 c. 3 b), on a free Saturday too: declared reading, 51.73 a B4 for 25 April 2026. The ferie, the marriage leave, the bereavement, the prenatal visits and the day of prevention stay in the hours. The time a sickness, an injury, a maternity or an unpaid absence takes leaves them, and the TFR keeps the pay of the first three (art. 2120 c. 3 c.c.). The allowances of the tasks on the building are "indennità minime mensili" (art. 118): whole in a whole month. The thirteenth is a month of 173 hours (art. 130). A holiday in an INAIL leave is still 1/26 of the month: 0.10 less than the sixth on a B4. A change of level or of hours inside the month is refused. PagheOpen 02.80.34, an independent payroll program, holds 1,342.48 for a B4 and 1,518.94 for a B1, 173 times the hourly value rounded to the cent (7.76 and 8.78): 0.18 more than here on a B4 in March; the printed tables decide.
    
    OUT OF THE PAYSLIP: who lived for at least six months with a porter who died, and leaves the lodging within four months, is owed EUR 1,600.00 gross by the employer, in equal parts (art. 142 c. 3, PDF p. 83); the Cassa refunds the employer in order with its contributions (art. 106 c. 8). It is not pay of the worker: no run posts it.
    
    RENEWAL TAX (L. 199/2025 art. 1 c. 7): the 5% is on the difference between the salario conglobato and the table of 24 January 2022, the last one before the renewal: its months end in December 2022, and art. 147 c. 4 (PDF p. 85) pays the time without a contract with a one-off alone. NOT UNDER IT, taxed as ordinary income: the allowance for the keys of the let flats (EUR 15.00 a flat), which the renewal created, and what it added to the one for the mail and the parcels (0.10 a unit), because the engine compares the minimums alone. For five flats and for 24 units the worker's net is lower by about EUR 13.50 and 0.43 a month: the caller sees them as ordinary pay.
    
    DISCIPLINE (art. 144, PDF p. 84): the fine stops at four hours of the salario conglobato over the divisor of the profile, without the scatti, the reading that takes less from the worker; the employer owes it to the Croce Rossa Italiana, which is out of the run. A suspension is an unpaid absence; the five days at most are not checked.
    
    SERVICE LODGING SUBSTITUTES: Tables A to A-quater (PDF pp. 3, 5, 7, 9) print the substitutes: heating EUR 33.96 a month of the local heating period (art. 119 c. 2), housing EUR 123.31 before the lodging is taken (art. 33 c. 2), EUR 11.50 a room for a non-resident substitute, 'il tutto rapportato alla durata delle sue prestazioni' (art. 27 c. 5) and the energy as 40 kWh at the supplier's first band, with no EUR amount. Employment.service_lodging states heating_months, lodging_from and non_resident_rooms, and the amounts the tables do not print: energy_substitute (in the TFR as an indemnity, a reading of art. 2120 c.c.: art. 134 names only the values in kind) and autonomous_heating_refund (art. 119 c. 3, analytic under C.P.N. 1/2019: pay, out of the TFR as a refund of expenses and out of the extra months; art. 134 is silent on it). An unheated lodging without heating_months, an autonomous heating without its refund and a non-resident substitute without the energy value carry a non-blocking notice. The extra allowances of arts. 115 and 118 depend on the building: see BUILDING TASKS. The PDF prints 2026-2028 amounts only; the open-ended 2028 period is not evidence of a new 2029 rate.
    
    FIRST-EMPLOYMENT C4 (maintainer decision of 2026-12-06): Tabella C note (PDF p. 11): 'Le retribuzioni indicate alla colonna C4) - 1° impiego, sono dovute all'impiegato d'ordine di 1° impiego, per un periodo massimo di 12 mesi di effettivo servizio.' Selecting C4_PRIMO_IMPIEGO states the first job. Level.transition_service_months 12: the months run from Employment.employment_period start, pushed one day later per day not of effective service, those inside the extension too; the run of the month holding the end pays C4 for the whole month, so the entry rate never exceeds 12 months. Not effective service: the extraordinary leave of art. 42 c. 5 D.Lgs. 151/2001 (c. 5-quinquies refers to art. 4 c. 2 L. 53/2000: 'Il congedo non è computato nell'anzianità di servizio'), unpaid absences of whole days, and the hours of unpaid absences of hours, added up to days at the worker's daily hours (stated weekly hours, else 40 from the 173 divisor, over the stated week days, else 5 under art. 62 c. 1). Effective service, so they do not push the end: sickness (art. 2110 c. 3 c.c., maintainer decision of 2026-12-06), maternity (art. 22 c. 3 D.Lgs. 151/2001, 'computati nell'anzianità di servizio a tutti gli effetti'; Portieri art. 95 c. 2, PDF p. 63), paternity (art. 29 c. 1, which applies art. 22), parental leave (art. 34 c. 5) and work injury (art. 2110 c. 3 c.c.). The time comes from the run's events and the absences recorded by earlier runs on the entry level (EmploymentAccrualState.entry_absence_days and entry_absence_hours); an employment imported mid-way states its earlier absences in OpeningBalances.entry_absence_days and entry_absence_hours. A missing hire date rejects the run. The published entry-rate table ends on 31 December 2028 and no 2029 entry rate is printed, so transition_by redirects to regular C4 on 1 January 2029.
    
    C1 AND C2 (maintainer decision of 2026-12-06): monthly stipendio of Tabella C (PDF p. 11) 2236.10/2280.82/2326.44 (C1) and 2050.57/2091.58/2133.41 (C2) for 2026/2027/2028; overtime is not due (art. 62 c. 2, PDF p. 48, lifts the hours limits for them), so the overtime bands leave them out and an overtime event on C1 or C2 without a stated multiplier is rejected. C1 is the Quadri profile (art. 18) and takes the art. 30 indennità di funzione of EUR 155.00 for 13 months, absorbable; post-2004 scatti EUR 23.33 (C1) and 20.00 (C2) under art. 127 c. 4 (PDF p. 77). The night, Sunday and holiday premiums of art. 63 c. 2-3 (PDF pp. 48-49) and the coefficient 173 of art. 117 c. 3 (PDF p. 72) name every profile C, C1 and C2 included: the supplement bands and the hourly divisor apply to them as the text reads.
    
    SERVICE LODGING (maintainer decision of 2026-12-06): A2, A4, A7 and A9 carry the conventional TFR values of Tables A to A-quater (alloggio 19.34, energia 1.72, riscaldamento 1.72 a month; PDF pp. 3, 5, 7, 9) as in-kind allowances with Allowance.lodging: in the TFR base only (art. 134 c. 3, PDF p. 80), never in pay, INPS or tax, and dropped from the tredicesima, so the TFR counts them twelve times a year. Employment.service_lodging states the heating: central keeps the heating value; substitute (art. 119 c. 2) and autonomous (c. 3) drop it, the substitute being counted by the TFR in its place (art. 134 c. 4) when the caller pays it. The tax and INPS value is the fringe benefit of art. 51 c. 4 lett. c TUIR: 30% of the annual rendita catastale plus the employer's expenses and utilities less the rent paid, over 12 (Min. Finanze circ. 326/E/1997 par. 2.3.2.3 names the porter), added on each regular run as a FringeEvent in proportion to the days employed, so it goes through the threshold of art. 51 c. 3 into the tax and the harmonised INPS base (art. 6 D.Lgs. 314/1997). Without the rendita or the expenses the run carries the non-blocking notice service_lodging_fringe_unstated and nothing blocks.
    
    BUILDING TASKS (arts. 20, 21, 23, 43, 46, 114, 115, 118; Tables A to A-quater and D): Employment.assigned_tasks states the units of each task entrusted in the month of the run, by code (parameters.task_allowances): lifts, stairs, cadastral rooms, square metres, units that produce waste, and so on. A stated mapping is complete: a task it does not name is not entrusted; without one no task is paid and the run says so. One exception: the on-call duty (EUR 12.52) is part of the full-time contract (art. 46 c. 1), so a full-time A2, A4, A7 or A9 is paid it, with a notice, unless on_call is stated as 0. Whoever stated these allowances as Employment.individual_elements removes them from there when stating the task, or they are paid twice; a run that pays both carries a notice. A part time takes whole the allowances art. 121 (PDF p. 74) lists and the others in proportion. Limits: the sum collected is stated by run, and in a month employed in part it is reduced by the days like the other allowances; a calculation of the whole year pays the same tasks in every month, so the boilers are stated run by run; two heating boilers in different rooms, on which the text is silent, are one unit, and what is agreed for the second is an individual element; the ad personam conditions of August 1991 (art. 23 c. 3) and of A5 before 2000 are Employment.individual_elements; the local agreements (arts. 23 c. 1, 118 c. 1) are the employer's second-level elements.
    

## Raw data

The contract file this page is generated from: [`agreement/portieri-fabbricati-confedilizia.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/portieri-fabbricati-confedilizia.json).

## Usage example

```python
--8<-- "docs/examples/agreement/portieri-fabbricati-confedilizia/example.py"
```
