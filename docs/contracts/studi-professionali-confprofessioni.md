# CCNL per i dipendenti degli studi e delle attività professionali (Confprofessioni)

| | |
|---|---|
| **CNEL code** | `H442` |
| **Sector** | terziario |
| **Family** | `servizi-professionali` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-02-16 |
| **Workers** | 317,554 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🤖 Verified by AI |
| **Clauses modelled** | 136 of 150 |

[← Contracts index](index.md)

??? note "Signatories"
    - Confprofessioni
    - Filcams-CGIL
    - Fisascat-CISL
    - Uiltucs-UIL

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | base_salary, sickness, tfr |

11 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 58 verified / 35 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 🤖 Verified by AI | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-02-16 |
| **Last review** | 2026-12-28 |
| **Latest salary tranche** | 2028-11-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-13 | claude-opus-5-5 (ai) | Every payable rule of the file read again in the CCNL of 16 February 2024 (integrale definitivo, 78 pages) and in its April 2026 testo ufficiale for Allegato B, with the D.I. of 21 May 2024 and the INPS circulars for the solidarity fund. | corrected | 60 records verified; the three document ids of the file are now one (ccnl-studi-professionali-2024-02-16), plus the 2026 testo ufficiale for Allegato B. The served integrale has sha256 89c22bb2..., not the hash recorded before.<br>Weekday overtime 15%, not 25%, and night overtime 30%, not 40% (Art. 95, p. 49), on the normale retribuzione of Art. 135 (hourly_base_method gross_incl_allowances).<br>Sickness: 75% for days 4-20 and 100% from day 21 (Art. 121), not a flat 75%.<br>Apprenticeship: Quadri are a destination of the professionalizzante (Allegato B Tabella 2, 30 months); split by duration (30 and 36 months); added the primo livello (45/55/65%) and alta formazione (40/50/60%) tracks. The limitation uniform_apprenticeship_percentages is closed: Tabella 3 is one table for every profile.<br>Added Fon.Te. (Art. 18: 1.55% employer, 0.55% worker minimum of the TFR base) and the payment day of the tredicesima (Art. 142).<br>INPS: the sector pays the Fondo di solidarietà per le attività professionali, not the FIS, and no CIGS: the terziario tier above 15 employees overcharges; declared as fsbap_rates_above_15.<br>Unmodelled clauses declared in one note (studi_unmodelled_elements); apprentice_seniority rewritten on Art. 129.<br>No renewal after 16 February 2024 found through October 2026 (the CCNL runs to 15 February 2027); the CNEL archive was not reachable. |
| 2026-10-13 | claude-opus-5-5 (ai) | Readiness of the file after the limitations gained a headcount scope. | confirmed | The INPS gap above 15 employees (fsbap_rates_above_15) is now recorded on every run of an employer with more than 15 employees (applies_when headcount_from 16): up to 15 employees the terziario rates coincide with the solidarity fund of the studi professionali, so the file moves to production. |
| 2026-10-17 | claude-opus-5-5 (ai) | Periodic review due 2026-12-01: the minimi tabellari of every level and tranche, the scatti, the ENAC, the divisor and the extra months against the CCNL of 16 February 2024, the solidarity fund against the D.I. of 21 May 2024, and a year and a termination of a 4th level worker against a hand oracle. | confirmed | The 32 minimi of Art. 140 (eight levels, tranches of March 2024, October 2024, October 2025 and December 2026, pp. 71-72) match the file.<br>Scatti of Art. 134 (p. 68): eight triennial increments, Quadri 30, I 26, II 23, III Super and III 22, IV Super, IV and V 20. Match.<br>ENAC of Art. 141 (p. 73): 42,35 at the I, 102,53 at the II and 110,40 at the III Super level. Match.<br>Tredicesima at Christmas (Art. 142) and quattordicesima by 30 June of the pay in force on that date (Art. 143), both in twelfths for a hire within the year. Match with the fourteen payments of the file.<br>Hand oracle (tests/knowledge/ccnl_engine/period/sector, scenarios studi-year and studi-june): a 4th level impiegato hired on 1 January 2026 by an employer with 10 employees; every payment and the year (gross, contributions, tax, net, TFR, employer cost) match the engine to the cent.<br>fsbap_rates_above_15 stays open: up to 15 employees the terziario rates equal the 0.80% of the solidarity fund (D.I. 21 May 2024 art. 6 c. 1 lett. b), above 15 they need a contribution sector of their own, an engine change outside this review.<br>bilateral_contribution_or_element stays open: the per-worker amount of Art. 13 needs an employer fact for the alternative element; it remains an owed amount on every run. |
| 2026-10-19 | claude-opus-5-5 (ai) | Hourly base of the time supplements and the supplements of ordinary night, holiday, Sunday, rest-day and shift work, read in the cited articles of the national text (text layer, or OCR of the scanned pages). AI review only: the same model extracted and checked the values. | confirmed | hourly_base_method gross_incl_allowances (was gross_incl_allowances), now verified: the engine reads it to derive the hourly rate of an event without one.<br>Supplement bands added: STUDI_FESTIVO.<br>Bands left out where the rate depends on facts the request does not carry or the text is unconfirmed; listed in the coverage note HOURLY RATE AND SUPPLEMENTS. |
| 2026-10-19 | claude-opus-5-5 (ai) | Leave accrual: the ferie twelfths and month rule, the hours of each permit bucket (ROL, ex festività or the pooled PAR), the new-hire ramps and the basis of the indemnity for the residual leave at termination, read on the text cited by each rule. An AI review: the extractor is also the verifier. | confirmed | The values stated are those of the quoted clauses; what the texts leave open (month fractions, termination divisors, schedules and shift patterns) is not modelled and is recorded in the coverage notes. |
| 2026-10-20 | claude-opus-5-5 (ai) | The bilateral contribution of Art. 13 (CADIPROF, EBIPRO and the element owed outside the bilateral system) against the CCNL of 16 February 2024, and the Fondo di solidarietà bilaterale per le attività professionali against the D.I. of 21 May 2024 art. 6 and INPS circ. 5/2025. | corrected | Art. 13 (p. 8): from March 2024 a unified contribution of 29 EUR a month for 12 months, 2 EUR of the worker, in full for part time: 20 EUR to CADIPROF, 7 + 2 EUR to EBIPRO. Modelled as the contractual funds cadiprof (health fund, 10% INPS solidarity) and ebipro; the owed limitation bilateral_contribution_or_element removed.<br>Art. 13 (p. 8): an employer outside the bilateral system owes 43 EUR for 14 months, in every institute including the TFR, not reproportioned for part time. Modelled as the element of cadiprof, which ebipro shares (alternative_in).<br>D.I. 21 May 2024 art. 6 c. 1 (pp. 6-7): 0.50% up to 5, 0.80% from 6 to 15, 1% above 15 employees, two thirds employer, on the INPS taxable pay. Modelled as a solidarity fund whose tier replaces the FIS and CIGS shares of the terziario rates; up to 15 employees they coincide, above 15 the worker pays 9.52% and the employer 29.65%. The owed limitation fsbap_rates_above_15 removed.<br>Art. 6 c. 4 and INPS circ. 5/2025 p. 3: the 0.50% falls to 0.30% for an employer without claims for 24 months, the same cut the terziario rates carry for the FIS (EmployerProfile.fis_reduction). |
| 2026-10-20 | claude-opus-5-5 (ai) | The renewal within the window of L. 199/2025 art. 1 c. 7 and the minimo in force before its first tranche. | corrected | Renewal signed on 2024-02-16, first tranche from 2024-03-01: parameters.renewals.<br>Minimo before the renewal = the column 'Minimo tabellare in vigore al 29 febbraio 2024' of the first tranche (Q 2,133.31 to 5 1,315.12). |
| 2026-10-20 | claude-opus-5-5 (ai) | The pricing of the seniority increments matured before a change of level (Art. 134 - Scatti di anzianità). | corrected | Art. 134 - Scatti di anzianità (p. 69): the earlier increments take the amounts of the new level from the change: seniority_increments.on_promotion. |
| 2026-10-20 | claude-opus-5-5 (ai) | Whether the individual elements of the worker (superminimi, aumenti di merito, assegni ad personam) enter the hourly base of overtime and supplements (Art. 135 - Normale retribuzione; Art. 95). | corrected | Art. 135 - Normale retribuzione; Art. 95: individual elements included in the hourly base: work_rules.time_supplements.individual_elements. |
| 2026-10-31 | claude-opus-5-5 (ai) | The basis of the indemnity for the leave not taken at the end of the employment, searched in the CCNL of 16 February 2024 (Artt. 44, 45, 91, 98, 101, 137) and in its April 2026 testo ufficiale. | corrected | Art. 137 - Frazionamento della retribuzione (p. 70; same text in the 2026 testo ufficiale, p. 122): the indemnity for the ferie not taken is the monthly pay divided by 26: work_rules.leave_rules.termination. The ex festività left have a daily basis (Art. 98), not an hourly one: permits_hourly false.<br>Names of 26 December 2026, the file no longer has the old ones: 'work_rules.leave_rules.termination.permits_hourly false' is work_rules.leave_rules.termination; 'coverage.notes[LEAVE AT TERMINATION]' is coverage.notes.18.text. The value itself changed since: the entry of the same day on the accrual set permits_hourly to true. |
| 2026-10-31 | claude-opus-5-5 (ai) | The ROL and the basis of the ex festività left at the end of the employment, read in the CCNL of 16 February 2024 (Artt. 91, 98, 137) and checked against its April 2026 testo ufficiale (Art. 91 p. 77, Art. 98: same wording). | corrected | Art. 91 c.2 lett. A, cc.3, 6 (p. 47): 40 hours of ROL a year for the week of five days, by whole months, reduced for the hires within the term of the contract: work_rules.leave_rules.permits[rol].<br>Art. 98 (p. 51): the ex festività not used are paid at the retribuzione normale giornaliera, one day for each festività of 8 hours: permits[ex_festivita].day_hours.<br>Art. 91 c.5 (p. 47) and Art. 137 (p. 70): the ROL left are paid at the monthly pay / 170: termination.permits_hourly true.<br>Names of 26 December 2026, the file no longer has the old ones: 'work_rules.leave_rules.permits[rol] 40' is work_rules.leave_rules.permits; 'work_rules.leave_rules.permits[rol].ramp' is work_rules.leave_rules.permits; 'work_rules.leave_rules.permits[ex_festivita].day_hours 8' is work_rules.leave_rules.permits; 'coverage.notes[LEAVE AT TERMINATION]' is coverage.notes.18.text. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice of Artt. 146-148 (pp. 74-75). | corrected | Artt. 146-148 (pp. 74-75): notice in calendar days by level and seniority for dismissal and resignation, from the 1st or the 16th, indemnity with the 13th and 14th ratei, out of the TFR base: work_rules.notice. Found by a delegated search and checked again on the PDF text. |
| 2026-11-05 | claude-opus-5-5 (ai) | The ferie days of the six-day week, Art. 99 c. 1 - Misura del periodo di ferie (PDF p. 51), read by a separate research session and checked again on the text layer. | corrected | Art. 99 c. 1 - Misura del periodo di ferie: 22 working days in the five-day week, 26 in the six-day week: work_rules.leave_rules.week_days_annual_days 6/26, read when Employment.full_time_week_days is 6. |
| 2026-11-05 | claude-opus-5-5 (ai) | The permits of the six-day week, Art. 91 c.2 lett. B (PDF p. 47). | corrected | Art. 91 c.2: 40 hours of reduced time on five days, 66 on six: work_rules.leave_rules.week_days_annual_days[6].permit_hours rol 66. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | six_day_week_leave: Art. 99 grants 26 working days including Saturday for six days, 22 for Monday–Friday. Existing default_annual_days=22 and week_days_annual_days[6]=26 are selected through Employment.full_time_week_days by load_contract/with_week_days and credited by accrue_month. The six-day enti |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 124 (PDF p. 67, text layer). | confirmed | Art. 124: the festività in a sickness or injury are topped up to 100% of the pay, net of the INPS and INAIL indemnity: sickness_rules.holiday rate 1; the injury part stays a limitation. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 110(8), PDF p. 56: weekday holiday top-up during compulsory maternity and paternity. | confirmed | Verified the quoted clause against the cached PDF; encoded only the compulsory maternity holiday target. |
| 2026-11-08 | gpt-6-sol (ai) | The maternity holiday clause against the encoding, by a separate model session. | corrected | Confirmed the 100% target net of the INPS share on the holidays of the compulsory leave.<br>Recorded as limitation maternity_holiday_scope: the Sunday holidays, the patron saint and 4 October. |
| 2026-11-08 | claude-opus-5-5 (ai) | Holiday pay during work injury, including the applicable holiday calendar and the offset against statutory and contractual daily pay. | confirmed | Covered weekday holiday target reaches full daily pay after INAIL and ordinary CCNL integration; employer-specific holidays remain outside the national calendar. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 120-121, signed PDF pp. 65-66, listed serious illnesses and day hospital or life-saving therapy. | corrected | The documented listed illness extends comporto by 90 days; months seven and eight pay 100%, month nine 70%; qualifying treatment days do not count. The 365-day lookback remains approximated by twelve calendar months. |
| 2026-11-08 | claude-opus-5-5 (ai) | Local patron saint day in sickness and work injury holiday clauses. | confirmed | Art. 124 - Festività nel periodo di malattia o infortunio (p. 67): Ai sensi della Legge 31 Marzo 1954, n° 90, per le festività cadenti nel periodo di malattia o infortunio, il lavoratore ha diritto ad una indennità integrativa di quella a carico rispettivamente dell’INPS e dell’INAIL, da corrispondersi a carico del datore di lavoro, in modo da raggiungere complessivamente il 100% (cento per cento) della retribuzione di cui al Titolo XXVIII (Trattamento Economico). The stated local patron saint day is covered when the target opts in; unstated days leave other holidays unchanged. |
| 2026-11-08 | claude-opus-5-5 (ai) | Verified Art. 115 point 4 against the cached CCNL PDF page 64, including the duration thresholds and the single 10% reduction for habitual or over-month missions. | confirmed | — |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 143 fourteenth exclusion and difference for extra remuneration already received at contract entry, against the cached 2024 text, page 74. | corrected | Only extra remuneration months already received at contract entry offset the fourteenth; merit bonuses remain outside the credit. A missing worker amount can affect only workers employed by the entry date or with an unknown start. |
| 2026-11-09 | claude-opus-5-5 (ai) | Arts. 110(8), 124 and the patron saint holiday list, cached 2024 PDF pp. 56 and 67. | corrected | Sickness and injury already cover the stated patron saint day; compulsory maternity and paternity holiday targets now cover it too. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 121 comporto lookback of 365 days back from the last sickness event. | corrected | Art. 121: 'per anno solare si intende un periodo di 365 giorni partendo a ritroso dell'ultimo evento morboso'; the comporto window now counts 365 days, not 12 calendar months (one day apart across 29 February). |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 98 (ex festività) and Art. 91 c. 5 (deadline) of the CCNL of 16 February 2024. | corrected | Art. 98 pays the ex festività not taken 'in coerenza con quanto previsto dall'articolo 91 comma 5': the deadline now covers that bucket too, so the 32 hours left are paid or carried to 31 July like the ROL. Narrowed unused_leave_hours to the Art. 92 flexibility permits and the Sunday festività of Art. 97 C. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 97 C-D, Art. 98 and Art. 44 of the CCNL of 16 February 2024. | corrected | Added the clause of Art. 97 C: a further daily quota (1/26, Art. 44) for a listed holiday, the patron, 4 November (c. D) and the ex festività of 19 March and 29 June (Art. 98) falling on a Sunday or on another holiday. Narrowed unused_leave_hours to the Art. 92 flexibility permits. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 92 (flexibility) and Art. 95 (overtime premium) of the CCNL of 16 February 2024. | corrected | Added the flexibility permits of Art. 92 (30 or 60 minutes a week over 40 hours, paid with the 15% overtime premium in the sixth month after the programme year) and closed unused_leave_hours. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 97 F and Art. 95 of the CCNL of 16 February 2024. | corrected | Added the rest-day premium of Art. 97 F: the hours on the weekly rest day take the premium alone, read as the 30% of Art. 95 for work on non-working days, with the compensatory rest. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: none.night_work.<br>Left out: none.shift_work: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (art. 28, C; art. 141, PDF p. 62): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant ENAC = false: ENAC riservato agli ex dipendenti Confedertecnica già inquadrati e non ai nuovi apprendisti, pur integrando il minimo per gli aventi diritto.<br>Clause: la retribuzione dell’apprendista è stabilita in misura percen-
tualizzata rispetto ai parametri retributivi previsti al Titolo XXVIII, art. 140, così
come indicata nell’allegato B del presente CCNL, tenuto conto del monte ore
formativo e dell’anzianità di servizio. |
| 2026-11-28 | claude-opus-5-5 (ai) | Arts. 93, 95, 97, 110 c. 8 and 124 of the texts of 16 February 2024 and 10 April 2026, by sha256, against L. 260/1949 as amended by L. 151/2025. | corrected | shift_work: none in the CCNL.<br>4 October covered from 2026 by the holiday clauses; Sunday holidays topped up during compulsory maternity. |
| 2026-11-28 | claude-opus-5-5 (ai) | Art. 58 of the text of 10 April 2026 (PDF p. 81) by sha256, against D.Lgs. 81/2015 art. 16. | corrected | Modelled the availability allowance of the lavoro intermittente: 30% of the normale retribuzione and the ratei. |
| 2026-12-13 | gpt-6-sol (ai) | Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked. | corrected | - R1 — **MISMATCH**: checked `permits_hourly=false` versus current JSON `true`; daily ex-festività and ferie /26 otherwise supported. - R2 — **MATCH**: 40h five-day ROL, ramp, 32h/4 days ex-festività, hourly ROL; month boundaries inferred. - R3 — **MATCH**: both notice tables, calendar starts, TFR exclusion. - R4 — **MATCH**: six-day 66h ROL and 26-day ferie. - R5 — **MATCH**: 100% sickness-holiday target. - R6 — **MATCH**: compulsory maternity/paternity holiday 100%; Sunday/patron inferred. - R7 — **MATCH**: injury-holiday 100% net of INAIL/ordinary integration; Sunday detail uncertain. - R8 — **MATCH**: ordinary/serious sickness bands and exclusions; conditional INPS entitlement matters. - R9 — **MATCH**: patron day is a covered holiday for sickness and injury. - R10 — **MATCH**: €15/€30 brackets and single 10% reduction. - R11 — **MATCH**: historical extra-month offset and merit exemption. - R12 — **MATCH** for patron top-ups; **UNVERIFIABLE** for separate Sunday maternity stacking. - R13 — **MATCH**: exact rolling 365-day lookback. - R14 — **MATCH**: ROL/ex-festività deadline 31 July following year. - R15 — **MATCH** against contract holiday clauses; full 2026 statutory calendar not established by CCNL. - R16 — **MATCH**: 44/48-hour bands, six-month deadline, 15% premium. - R17 — **UNVERIFIABLE** for rest-day 30% (no percentage in Art. 97(F)); festive 30% matches.<br>Corrected: STUDI_RIPOSO is a derived reading (art. 97 F gives no rate; read as the 30% of art. 95), no longer verified. permits_hourly is true in the data, as the hourly ROL needs; the label of the earlier entry was stale.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 22 to 19, out go what the packets of this file read in part or not at all and what is no value of a source (work_rules.leave_rules.termination.permits_hourly false, coverage.notes[LEAVE AT TERMINATION], coverage.notes). With them go 3 of the 17 ids of rechecks, whose list the entry no longer covers: 2026-10-31-ai-leave-termination, 2026-10-31-ai-leave-accrual, 2026-11-10-ai-studi-comporto-365-days. |
| 2026-12-22 | claude-opus-5-6 (ai) | Fon.Te. enrolment fee: art. 18 c. 1 d) of the CCNL of 16 February 2024 (p. 12) and the fund's operating instructions of 28 November 2025 (p. 11). | corrected | The enrolment fee of Fon.Te., 11.88 EUR of the employer and 3.62 of the worker, was not modelled; art. 18 c. 1 d) refers it to the fund. |
| 2026-12-23 | claude-opus-5-6 (ai) | The month served in part of the ferie and of the permits: Art. 130, PDF p. 68, and the clause of the permits, PDF p. 47 (page images). | corrected | Art. 130 counts as a whole month a fraction of 15 days or more 'a tutti gli effetti contrattuali': the file left it open or asked for a month served whole. |
| 2026-12-24 | claude-opus-5-6 (ai) | The base of the work injury top-up (art. 123 with art. 124, PDF p. 118 of the April 2026 text). | corrected | The 75% was measured on the 26ths of the working days and compared with an INAIL indemnity of every calendar day: the top-up of a month was nearly nothing. It is 75% of the average daily pay of INAIL, on the days INAIL pays. |
| 2026-12-24 | claude-opus-5-6 (ai) | The whole testo ufficiale of April 2026 (162 PDF pages) read again against the pay rules of the file. | corrected | Refused before: the hours moved or added by an elastic clause (art. 40), the 90 further days of the victims of gender violence (art. 19 ter), the study hours (art. 109), an absence of hours (arts. 137 and 155), the conventional seniority of the notice (art. 131).<br>Paid before and not due: the holidays on a Sunday in a disciplinary suspension or an unjustified absence (art. 97 B); the top-up of an illness INPS denies (art. 121).<br>Not posted before: the 24 EUR of the CADIPROF enrolment (art. 16), the interest on a late TFR (art. 149), the diaria of the dependent children in a transfer (art. 116), the notice of the passages of level of the health area (art. 24 D).<br>Paid at 93% after the 30 or 36 months of the training: the pay of the level is due (arts. 28 and 30). Kept in the TFR base and not named by art. 148: the ferie and the permits left at the end.<br>The parental leave has the INPS indemnity alone (art. 113): the notice of a clause not modelled is gone. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading by a separate model of the text of 10 April 2026, in four parts: levels, seniority, pay, extra months, notice, TFR and discipline (arts. 24, 128-157); apprenticeship, part time, fixed term and intermittent work (arts. 28-58); bilateral bodies, funds, hours, overtime, holidays and ferie (arts. 10-23, 58-103); leaves, travel, sickness and injury (arts. 104-127). It had the text of PDF pages 27 to 132, neither the page images nor the annexes, and neither the file nor our answers. Each rule it listed was then compared with the file by the process that keeps this file. | confirmed | The minimi, the scatti, the days of notice, the funds, the divisors 26 and 170, the permits, the travel diaria and the bands of the sickness agree with the file.<br>Left as doubts of the text and read by us in the provenance of each rule: the 30% of the night (art. 95), the waiting days of an illness INPS denies (art. 121), the months of the ramp of the permits (art. 91) and the pay of the maternity from January 2025 (art. 113). |
| 2026-12-24 | claude-opus-5-6 (ai) | The top-up of the compulsory maternity leave to 90% (art. 113, PDF pp. 104-105 of the April 2026 text), of the mother and of the father in her place. | corrected | Not modelled before: from 1 January 2025 the employer brings the INPS indemnity up to 90% of the gross monthly pay, unless INPS gives more.<br>The text does not say whether the ratei of the 13th and 14th inside the INPS indemnity count. Decision of the maintainer, 2026-12-24: where a CCNL is silent the whole indemnity is set against the top-up. INPS then gives 93.3% of the pay in a month of 30 days and nothing is due; a month of 28 days is topped up (50.56 EUR at level 3 with two scatti).<br>The other reading, the ratei left out, would add 10% of the pay in a month of 30 days without a holiday, 159.54 EUR at level 4, and 154.23 in June 2026, where 2 June has a top-up of its own. |
| 2026-12-24 | claude-opus-5-6 (ai) | The pay of the lavoro intermittente (art. 58, PDF pp. 80-81) and the parental leave by the hour (art. 114, PDF pp. 112-113), read on the page images of the April 2026 text. | corrected | Not modelled before: the intermittent worker was paid the whole month. The run now pays the hours worked and, with them, the shares of the 13th and 14th, of the ferie and of the permits.<br>A month of parental leave by the hour is 174 hours: the file took the average day of 8 hours, and hours that made no whole day of 8 stopped the run. |
| 2026-12-24 | claude-opus-5-6 (ai) | Articolo 49, Ferie (tempo parziale), PDF page 75: the pay of the ferie of a part-time worker whose hours have changed. | corrected | The ferie matured at one working time and taken or paid at another took the pay in force. They now take the hours of the months they matured in. |
| 2026-12-24 | gpt-6-sol (ai) | How the ferie of a part-time worker are paid when the hours have changed, on the text of the clause alone, without the data nor our reading. | confirmed | MATCH: the pay follows the ordinary hours of the period the leave accrued in, not those of the day it is taken; ten days accrued at 20 hours and taken at 30 of 40 are paid at 20.<br>The text sets no limit to the current year and does not speak of permits nor of the indemnity at the end.<br>AMBIGUOUS in the text: whether a worker who was, or is now, at full time is covered. The file keeps the reading that pays more in both cases, declared in the rule. |
| 2026-12-24 | gpt-6-sol (ai) | 28 blind questions on the text layer of arts. 8 to 150 and of Annex B (PDF pp. 28-133, 143 and 144, no page with names) and on p. 11 of the instructions of Fon.Te., without the data nor our answers. | corrected | The same: the minimi of the two dates of 2026, the divisors 26 and 170, every rate of overtime, holiday, supplementary hours and elastic clauses, the funds with the 24.00 of CADIPROF and the 11.88 and 3.62 of Fon.Te., the element of 43.00 on 14 months whole for a part time, sickness and accident, 90% in maternity, 174 hours of parental leave, the apprentices, the notice, the 30 days and the two points of the TFR, the diarie, the passages of level, ferie, permits and the holidays on a Sunday.<br>The study hours of a part-time worker: it proportions them by arts. 36 and 43. Art. 48 keeps the permits of Titolo XIX whole, art. 109 among them: the file stays at 40 hours and now cites the clause.<br>Silent or ambiguous for it, and declared readings of the file: the premium of the work on the weekly rest day (30%, art. 97 F), the ratei inside the INPS indemnity of maternity (art. 113), the payslips that withhold the union dues (art. 10), the scatti in the hour of the intermittent worker (art. 58), a month of permits served in part (arts. 91 and 130), the day the ramp of the permits moves (art. 91).<br>It finds no allowance for who handles cash: the CCNL has none.<br>The printed totals for the staff of Confedertecnica are above the sum of their parts by 0.06 at level 2 and 0.10 at level 3S from March 2024 to November 2026, and equal to it from December 2026: the file pays the parts.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 24 to 23, out go what the packets of this file read in part or not at all and what is no value of a source (parameters.intermittent_pay). With them go 1 of the 6 ids of rechecks, whose list the entry no longer covers: 2026-12-24-ai-studi-pay-by-the-hour. |
| 2026-12-24 | claude-opus-5-6 (ai) | The paid permits in a period without pay: art. 91 c. 6 (2024 text, PDF p. 47, page image; the text of 10 April 2026, p. 90, has the same words) and art. 98. | corrected | The note already read the days without pay as not served, but the run took them out only when the caller stated that they suspend the accrual: a month of unpaid leave of April 2026 still matured 3.33 hours. It now matures none; one day or a week keep the month, which has fifteen days or more left (art. 130).<br>Unchanged: the 32 hours of art. 98 have no such clause ('i permessi di cui al presente articolo' are those of art. 91). |
| 2026-12-24 | gpt-6-sol (ai) | Arts. 91, 98, 101 and 130 and the table of the parental leave (2024 text, PDF pp. 47, 51, 59, 68), on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed: 40 hours a year on five days; nothing in a month without pay nor with fourteen days left; the whole twelfth with fifteen, by art. 130; the parental leave counts for the permits.<br>OPEN: the stricter reading of 'per ogni mese intero' would lose the twelfth for one hour; the reader too prefers art. 130. The pages do not say whether the employer owes the pay of a maternity leave or of a sickness; the file keeps the permits in both. |
| 2026-12-24 | claude-opus-5-6 (ai) | The 13th and the 14th in the periods without pay: Arts. 142, 143 and 130 (2024 text, PDF pp. 68 and 74). | corrected | April 2026 without pay, level 4: 14th from 1,595.42 to 1,462.47, 13th from 1,614.12 to 1,479.61; fifteen days paid keep the twelfth. Before, the caller had to state the suspension. |
| 2026-12-24 | gpt-6-sol (ai) | Arts. 130, 142 and 143 (2024 text, PDF pp. 68 and 74), on the text of the pages with nine cases, without this file nor its answers. | flagged | Confirmed: eleven twelfths for a month without pay and for a leave from the 1st to the 16th; nothing lost with fifteen days or more paid; the parental leave stays in; the 14th follows 'in tutti gli altri casi'; the words decide, not a choice of the parties.<br>OPEN: the reader sees two other measures, less supported: a twelfth lost from fifteen days absent, or a share of the days of the month.<br>OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 143 - Quattordicesima mensilità, p. 128 (page image). | corrected | The clause names the payment and not the twelve months: July to June is our reading, the one the run of June already computed. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 128 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | flagged | AMBIGUOUS: the words name the payment by 30 June and refer the rest to the article before. Its own reading is July to June, with low confidence; the calendar year is also possible. The file declares July to June.<br>On July to June, July 2026 does not count and a payment in the July payslip changes nothing.<br>Not settled by the page: whether the 15 days of March count, so 3/12 or 4/12; the file counts them, on the rule of the fractions (p. 68), which it was not shown. |
| 2026-12-24 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | An absence of eight hours of one date without AbsenceEvent.working_days stops at the 1/26: 67.32 at level 3 in April 2026, not 82.37.<br>Declared as our reading: no clause stops the hours of a date at the day; the other reading and its amount are in the note of the rule. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | confirmed | MATCH: the hour is the monthly pay over 170 (art. 137, p. 122): on 1,720.00 it finds 10.12 for one hour, 30.35 for three and 80.94 for eight at the hourly quota.<br>MATCH: art. 155 deducts 'spettanze corrispondenti al ritardo' and does not print the quota: that it is the hour of art. 137 is our reading, declared. A whole day is the 1/26, 66.15.<br>DIFFERS: it lists as possible the hour as an eighth of the 26th, 8.27 on 1,720.00, and says that the text does not print it. Art. 137 names no deduction for the 26th.<br>MATCH: no clause it read prices an unpaid absence of some hours, and none stops the hours of a date at the day or says which of the two amounts applies: both are declared in the file as our reading. |
| 2026-12-25 | claude-opus-5-6 (ai) | The 43.00 an employer outside CADIPROF and EBIPRO owes: art. 13 (testo ufficiale of April 2026, PDF p. 31). | corrected | The 43.00 a month was paid as a sum apart: the overtime, the notice and the sickness did not hold it, though art. 13 says that it 'incide su tutti gli istituti retributivi'. It is now pay of the month, whole for a part-timer. The 13th and the 14th of a year worked in part have their ratei of it, no longer 43.00 whole.<br>A firm that pays the CADIPROF and not the EBIPRO had the 43.00 each month and nothing in the 13th and the 14th. Art. 13: 'per 14 mensilità'; they are now 43.00 in each. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed, arts. 13, 95, 121, 135 and 137: the 43.00 are in the hour and in the 15%, 121.32 for ten hours; in the first three days of sickness, 206.93; in the 13th, the 14th, the notice, the ferie and the TFR; whole for a part-timer.<br>OPEN, art. 13 (pp. 30-31): a firm that pays one body and not the other. The reader finds the 43.00 whole better grounded, as the file does: the contribution is 'unificato'.<br>OPEN: art. 13 is silent on the apprentices. 43.00 whole for the reader and for the engine, 32.25 at 75% on the other reading. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: studi-blind (absence, pay, time, work) (4 packets; blind); studi second round (2 packets, 28 questions; blind); cash role (1 packet, 3 questions; blind). Blind: the pages and the questions, without our values. Three answers had our values in view. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. | corrected | work_rules.notice: the 13th and 14th are in the indemnity, by the words of art. 147. The intermittent worker, not settled: the text gives no measure of his month. The file takes the whole one, 1,990.77 at level 3, in favour of the worker; in proportion to 80 hours of 170 it is 936.83; the reader names a third, the average of what he earned.<br>work_rules.travel_allowance: the reader is silent on the missions abroad; the file pays 15.00 and 30.00 a day there as in Italy.<br>parameters.intermittent_pay, not settled: the divisor of 170 and the items were read; whether the increments are in the hour is open. The file counts them, in favour of the worker.<br>The offset of the fourteenth and the holiday in an injury and in a sickness were read with our values in view.<br>The second model contradicts these notes; read again on the page, the file is right: note 0: only fixed allowance of the level tables; increments and bilateral amount are elsewhere in the file; note 6: open-ended is the band, not the contract; note 21: the note means that no maternity or sickness top-up is added; out of context it reads as a denial of the Sunday holiday: worth a clearer sentence.<br>Names of earlier entries that the file no longer has, listed here under the current one: work_rules.leave_rules.permits (was work_rules.leave_rules.permits.ex_festivita.month_credit, work_rules.leave_rules.permits.rol.month_credit, work_rules.leave_rules.permits[ex_festivita].day_hours 8, work_rules.leave_rules.permits[rol] 40, work_rules.leave_rules.permits[rol].ramp).<br>Not listed, read in part or not at all or a name that says nothing of the file today: work_rules.leave_rules.termination.permits_hourly false.<br>Every note was read: a reading of ours counts as read when the second model had the clause and said whether its words allow it.<br>Names of notes and values that earlier entries use and the file no longer has, with what they stand for today, all listed here: coverage.notes[LEAVE AT TERMINATION] is note 18; the parts of work_rules.leave_rules.permits are under that path. |
| 2026-12-27 | claude-opus-5-6 (ai) | The note on the advance on the TFR, rewritten because the engine now taxes an advance paid by an employer that withholds tax. Written at 01:44. | corrected | The note said that a TfrAdvanceEvent is refused for an employer that withholds tax: no longer true. |
| 2026-12-27 | claude-sonnet-5-6 (ai) | The note on the advance on the TFR compared by another model with the pages of the CCNL, art. 19 TUIR, circ. 29/E of 2001 and two runs of January 2026. Entry written at 01:53. | corrected | INCOMPLETE on its reading, corrected after it with the words of the page: the 70% is a ceiling, on the TFR at the date of the request, for four purposes and within 10% of the staff a year.<br>CHOICE: 3,000.00 paid in January 2026 out of 15,000.00 with 1,000.00 of revaluations are taxed 644.37; its own count is 644.00, on the fund before the quota of the month. The law gives no formula for the share of the revaluations.<br>PROGRAM, not shown by the runs it had: an advance without the TFR accrued before it, the limits not checked, TfrFundBalance and the end of the employment. |
| 2026-12-28 | gpt-6-sol (ai) | Four tabular increases checked against the signed scan, page 16; resulting minima are arithmetic, not printed. | confirmed | Eight printed rows reconcile to their totals; all 32 calculated minima are derived from the December 2026 minima. |
| 2026-12-28 | gpt-6-sol (ai) | Art. 13 monthly fund split and non-payment alternative checked on pages 3-5. | confirmed | From January 2027: employer 21 + 10, worker 2, or 63 on 14 months instead of 43. December 2026 remains unchanged. |
| 2026-12-28 | gpt-6-sol (ai) | Art. 95 page 12 and transitional paragraph page 20, including unchanged omitted bands. | confirmed | 15% becomes 20% for weekday daytime overtime from 4 December; 50% night-holiday band is not expressly repealed. |
| 2026-12-28 | gpt-6-sol (ai) | Art. 95 bis page 12 ordinary night and Sunday premium, non-cumulation. | confirmed | 30% on ordinary night, Sunday with alternative rest, or their overlap; no double premium. |
| 2026-12-28 | gpt-6-sol (ai) | Arts. 120-121 pages 14-15, changed sick pay of added serious-illness days; disability protection and pay cap are open. | confirmed | 100% instead of 70% on days 241-270 of certified serious illness. Additional disability protection is not yet implemented.<br>Monthly sick-pay selection treats 1-3 December as renewed; December runs explicitly blocked pending per-day selection. |
| 2026-12-28 | gpt-6-sol (ai) | Art. 113 page 13 and transitional paragraph page 20: top-up for days of maternity leave taken, including cross-date months. | confirmed | 100% target from 4 December 2026, after subtracting the entire INPS indemnity; old target 90% before the change. |
| 2026-12-28 | gpt-6-sol (ai) | Art. 141 ter p. 17, first annual check by June 2027 from transitional paragraph p. 20. | flagged | No IPCA-NEI increase amount is printed; July 2027 and later runs are explicitly limited. |
| 2026-12-28 | gpt-6-sol (ai) | Signature-day reading and remaining material provisions in the signed scan; unsupported pay mechanisms explicitly scoped and blocked. | flagged | Worker-favourable provisional 4 December reading while the consultation result remains unknown; six monetary clauses stay open rather than silently miscomputed. |
| 2026-12-28 | gpt-6-sol (ai) | Inventory of signed renewal economic clauses, implemented and open, matched to survey rows and the scan. | flagged | 15 dated requirements inventoried; unsupported amounts link to open limitations and are not represented as implemented. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Manager (Quadro) — staff with managerial functions (Art. 2095 c.c., L. 190/1985) | € 2,720.47 | 2028-11-01 |
| `1` | 1st Level — staff with directive functions or highly specialised technical role | € 2,407.45 | 2028-11-01 |
| `2` | 2nd Level — senior concept-grade staff / highly specialised technicians | € 2,096.94 | 2028-11-01 |
| `3S` | 3rd Level Super — senior concept-grade staff with specialised expertise | € 1,945.04 | 2028-11-01 |
| `3` | 3rd Level — concept-grade staff with technical or administrative expertise | € 1,927.37 | 2028-11-01 |
| `4S` | 4th Level Super — qualified staff with higher-grade duties | € 1,869.01 | 2028-11-01 |
| `4` | 4th Level — qualified clerical staff | € 1,802.05 | 2028-11-01 |
| `5` | 5th Level — clerical staff performing routine tasks | € 1,677.09 | 2028-11-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 8 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 30.00 |
| `1` | € 26.00 |
| `2` | € 23.00 |
| `3S` | € 22.00 |
| `3` | € 22.00 |
| `4S` | € 20.00 |
| `4` | € 20.00 |
| `5` | € 20.00 |

## Apprenticeship

**professionalizzante_30** (type: `percentage`)  
Destination levels: `Q`, `1`, `2`  
percentage: 0.93

**professionalizzante_36** (type: `percentage`)  
Destination levels: `3S`, `3`, `4S`, `4`  
percentage: 0.93

**qualifica_diploma** (type: `percentage`)  
Destination levels: `Q`, `1`, `2`, `3S`, `3`, `4S`, `4`, `5`  
percentage: 0.65

**alta_formazione_ricerca** (type: `percentage`)  
Destination levels: `Q`, `1`, `2`, `3S`  
percentage: 0.60

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "studi-professionali-confprofessioni/rolling_comporto_365_day_boundary · sickness · impact yes · resolved"
    Artt. 120-121: the comporto counts the sick days of the 365 days back from the last sickness event ('per anno solare si intende un periodo di 365 giorni partendo a ritroso dell'ultimo evento morboso'), comporto_windows window_days 365. The documented listed serious illnesses receive 90 additional days (100% in months 7-8 and 70% in month 9); day hospital and life-saving therapy days are excluded from the comporto when stated.

    **Applies when:** `sickness` applies.

    **Remediation:** Resolved: day-exact 365-day lookback (window_days), read on 2026-11-10.

!!! note "studi-professionali-confprofessioni/intermittent_availability · base_salary · impact yes · resolved"
    Art. 58: the indennità di disponibilità of the lavoro intermittente, owed only to who guarantees the availability: at least 30% of the normal pay with the ratei of the extra months. The engine pays the 30%.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved on 2026-11-28: work_rules.intermittent_availability, paid by IntermittentAvailabilityEvent.

!!! note "studi-professionali-confprofessioni/rol_not_accrued · leave · impact yes · resolved"
    LEAVE, ROL (Art. 91 cc.2-3, p. 47): 40 hours a year on a five-day week, 66 on a six-day week. The file accrues the 40 hours of the five-day week and the 66 of the six-day week when Employment.full_time_week_days is 6. The hires within the 2024-2027 term accrue 50% from the twelfth month, 75% from the twenty-fourth to the thirty-sixth, 100% after; the clause states no share before the twelfth month, read as nothing, as Commercio's 'decorsi due anni' (steps 0, 11, 23, 36 completed months). The contratto di reimpiego (c.4, the entry pay of art. 56: Permanent.entry_pay) accrues 50% from the sixth month, 75% from the twelfth to the eighteenth, 100% after (permit entry_ramp).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: rol entry_ramp of art. 91 c.4 for the contratto di reimpiego (Permanent.entry_pay), read on 2026-11-06.

!!! note "studi-professionali-confprofessioni/maternity_holiday_scope · maternity_leave · impact yes · resolved"
    A holiday on a Sunday (paid by its own quota) and 4 October (a holiday from 2026, which the text, signed before, does not list) are not topped up.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved on 2026-11-28: 4 October is covered from 2026 and a Sunday holiday is topped up to one daily quota (work_rules.insured_absence.maternity.holiday), as decided on 2026-11-17.

!!! warning "studi-professionali-confprofessioni/studi_ipca_2027_unpublished · base_salary · impact unknown · open"
    IPCA-NEI annual check (Art. 141 ter, signed renewal p. 17): first check by June 2027, increases from the month after the actual check. No adjustment amounts are printed. From July 2027, the minima are projections with the printed tranches only; any later IPCA increase is not included. Signed text: https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf sha256 173f934ef310769c4e87e050f3aec648534266de08d313febefbf22f93f20b19.

    **Applies when:** `base_salary` applies; from 2027-07-01.

    **Remediation:** Obtain the signed annual IPCA-NEI verification and add dated increases to each level before paying runs from its effective month.

!!! warning "studi-professionali-confprofessioni/studi_welfare_august_2027 · base_salary · impact yes · open"
    Annual welfare EUR 120 first due August 2027, eligibility at 31 July after completion of probation, three months for fixed-term, prorated for part time, no TFR. Existing welfare_credit checks service at 1 January or year end, not 31 July: amount must not silently be omitted. Source: https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf sha256 173f934ef310769c4e87e050f3aec648534266de08d313febefbf22f93f20b19.

    **Applies when:** `base_salary` applies; from 2027-08-01.

    **Remediation:** Implement the exact 31 July eligibility and August platform contribution including fixed-term and part-time rules.

!!! warning "studi-professionali-confprofessioni/studi_eeg_june_2029 · base_salary · impact yes · open"
    EEG of EUR 100 Q/1/2, EUR 90 3S/3, EUR 80 4S/4/5, first paid June 2029 for 1 June 2028 to 31 May 2029, with offset only by economic second-level treatment. Existing equalisation model uses calendar years and cannot represent that reference interval. Source: https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf sha256 173f934ef310769c4e87e050f3aec648534266de08d313febefbf22f93f20b19.

    **Applies when:** `base_salary` applies; run kind in regular; from 2029-06-01.

    **Remediation:** Implement EEG June-May reference period, level bands, prorating and second-level-pay shortfall.

!!! warning "studi-professionali-confprofessioni/studi_disability_comporto_360 · sickness · impact yes · open"
    For certified serious disability-related illness, protection extends to 360 days but employer sick-pay integration only to 300. The current model protects at most 270; assigning 360 to the same sickness ceiling would improperly pay days 301-360. Source: https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf sha256 173f934ef310769c4e87e050f3aec648534266de08d313febefbf22f93f20b19.

    **Applies when:** `sickness` applies; from 2026-12-04.

    **Remediation:** Implement a distinct certified disability protection limit of 360 and sick-pay integration limit of 300, without paying days 301-360.

!!! warning "studi-professionali-confprofessioni/studi_apprentice_dual_2026 · base_salary · impact yes · open"
    First- and third-level apprenticeship contracts started from 4 December 2026 require new work percentages, 15% for employer-led training and zero for school hours, while older contracts retain older percentages. Current apprenticeship tracks lack contract-cohort selection and hours distinction for these contracts. Source: https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf sha256 173f934ef310769c4e87e050f3aec648534266de08d313febefbf22f93f20b19.

    **Applies when:** `base_salary` applies; contract type in apprentice; from 2026-12-04.

    **Remediation:** Implement dated apprentice cohorts and dual hour-weighted pay, retaining earlier contracts until expiry.

!!! warning "studi-professionali-confprofessioni/studi_tfr_istat_deadline · tfr · impact yes · open"
    TFR late-payment interest remains reference rate plus two points, but the 30-day deadline now runs from publication of the ISTAT index for the termination month, not termination day. The current field still measures the old 30 days from termination. Source: https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf sha256 173f934ef310769c4e87e050f3aec648534266de08d313febefbf22f93f20b19.

    **Applies when:** `tfr` applies; run kind in termination; from 2026-12-04.

    **Remediation:** Implement the ISTAT publication-day input and compute the 30-day late-payment deadline from it, while preserving the previous deadline before signature.

!!! warning "studi-professionali-confprofessioni/studi_sickness_december_boundary · sickness · impact yes · open"
    DECEMBER 2026 SICKNESS BOUNDARY: the engine chooses the new illness rule on the last day of the run month, even for an illness paid on 1-3 December before signature. A qualifying sick day in the 241-270 band is overstated by 30% of its daily wage, EUR 20.43 at level 3 on 1,770.37/26. The whole December run is blocked until sickness integration can select the rate by day. Source: https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf sha256 173f934ef310769c4e87e050f3aec648534266de08d313febefbf22f93f20b19.

    **Applies when:** `sickness` applies; run kind in regular; from 2026-12-01; before 2027-01-01.

    **Remediation:** Select the serious sick-pay band separately on the days before 4 December and from 4 December, then test cross-date illnesses.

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
| https://confprofessioni.eu/wp-content/uploads/2025/11/CCNL-Studi-2024-integrale-definitivo.pdf | altro | 2024-02-16 | [↗](https://confprofessioni.eu/wp-content/uploads/2025/11/CCNL-Studi-2024-integrale-definitivo.pdf) |
| https://www.confprofessioni.eu/wp-content/uploads/2026/07/00274046_CCNL_Studi_Professionali_2026.04.10_completo.pdf | altro | 2024-02-16 | [↗](https://www.confprofessioni.eu/wp-content/uploads/2026/07/00274046_CCNL_Studi_Professionali_2026.04.10_completo.pdf) |
| Ipotesi di accordo di rinnovo CCNL Studi professionali, signed 4 December 2026 | associazione | — | [↗](https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf) |

??? note "Coverage notes"
    CONGLOBATED MINIMUMS: the minimo tabellare includes the contingenza (up to 01/05/1992) and the EDR (Interconfederal Agreement 31/07/1992), merged under CCNL 10/12/1992 and reaffirmed by Art. 138 CCNL 2024. The only fixed allowance is the ENAC of levels 1, 2 and 3S (Art. 141), gated by a role.
    
    HOURLY DIVISOR: 170, daily divisor 26 (Art. 137 CCNL 2024: 'dividendo l'importo mensile per il divisore convenzionale 170'; Art. 45 for part-time).
    
    TRANCHES: four tranches, 01/03/2024, 01/10/2024, 01/10/2025, 01/12/2026 (Art. 140 CCNL 16/02/2024, tables pp. 71-73 of the integrale; the April 2026 testo ufficiale reproduces them). The earlier CCNL term ran from 16/02/2024 to 15/02/2027; the signed renewal sets 31/12/2026 to 31/12/2029 (transitional paragraph 3, renewal p. 21) (text of April 2026, PDF p. 19).
    
    ADDITIONAL MONTHS: 14 (tredicesima Art. 142 + quattordicesima Art. 143 CCNL 2024).
    
    SENIORITY INCREMENTS: triennial (36-month cadence), max 8 increments. Fixed amounts per Art. 134 CCNL 2024 in force from 01/10/2011: Q=30, 1=26, 2=23, 3S=22, 3=22, 4S=20, 4=20, 5=20.
    
    ENAC (Art. 141 CCNL 2024): EUR 42.35 (level 1), EUR 102.53 (level 2), EUR 110.40 (level 3S) a month, only for the workers formerly under the Confedertecnica CCNL; the hires from 01/07/2004 get the minimi alone (p. 73). Modelled as an allowance with role 'confedertecnica_pre_2004' (compute(..., roles={'confedertecnica_pre_2004'})).
    
    PRE-RENEWAL FIRST/THIRD LEVEL APPRENTICES ONLY (Art. 28-31 and Annex B of April 2026): professionalizzante 70% months 1-12, 85% months 13-24, 93% after, of the minimo of the destination level, one table for every profile; 30 months for Q, 1, 2 (track professionalizzante_30) and 36 months for 3S, 3, 4S, 4 (professionalizzante_36); level 5 excluded (Art. 30 B). Primo livello (qualifica_diploma, every level): 45%, 55%, 65%. Alta formazione e ricerca (alta_formazione_ricerca, Q, 1, 2, 3S): 40%, 50%, 60%. The last band of each track is open-ended: the apprenticeship is prolonged by absences over 30 days (Art. 28 I). A level covered by several tracks needs Apprentice.track. The 4 December 2026 agreement changes first and third level apprentices signed from that date; this old track does not apply to newly signed contracts.
    
    SOLIDARITY FUND: the studi professionali pay the Fondo di solidarietà bilaterale per le attività professionali (D.I. 21 May 2024 art. 6) in place of the FIS and owe no CIGS (D.Lgs. 148/2015 art. 20 c. 3-bis): parameters.solidarity_fund replaces the FIS and CIGS shares of the terziario rates with the thirds of 0.50%, 0.80% and 1% by headcount. Up to 15 employees the ordinary rates coincide; above 15 the employer pays about 0.46 points and the worker about 0.24 points less than the terziario rates.
    
    CNEL code H442: archive of the CNEL, deposit 195625 (text of 16 February 2024).
    
    BILATERAL CONTRIBUTION: EBIPRO and CADIPROF were paid through December 2026 with a unified contribution of EUR 29 a month for 12 months, EUR 2 of it by the worker (Art. 13), modelled as the contractual funds cadiprof (20 EUR, health fund) and ebipro (7 + 2 EUR); through December 2026 an employer outside the bilateral system owed the worker 43 EUR for 14 months, in the TFR too, and 'oltre al suddetto importo' refunds the cost of the benefits the worker would have had, which the caller states. The CADIPROF enrolment of EUR 24 (Art. 16) is 'una tantum' for each beneficiary: posted once, in the month of the hiring, for a worker no earlier studio enrolled, a reading.
    
    PART-TIME SUPPLEMENTARY HOURS (Art. 42, text of 16 February 2024, p. 36): the quota oraria of the retribuzione di fatto with a 40% maggiorazione (band OT_SUPPLEMENTARE). C. 4 leaves that pay out of 'ogni Istituto retributivo differito, compreso il Trattamento di fine rapporto': an overtime event enters neither the TFR base nor the extra months of the engine.
    
    INJURY (Art. 123, p. 66): the injury day in full and 60% for the three days of carenza (art. 73 DPR 1124/1965); from the fourth day the employer tops the INAIL indemnity up to 75% of the retribuzione media giornaliera (work_rules.insured_absence.injury). The indemnity is not due when INAIL pays none.
    
    FLEXIBILITY PERMITS (Art. 92, pp. 47-48): in a yearly programme of flexibility (EmployerProfile.flexibility_programme_month) a week over 40 hours earns 30 minutes of permit up to 44 hours and 60 minutes up to 48 (FlexibilityWeekEvent: the hours worked), not absorbed by other reductions; the hours not taken are paid with the overtime premium of Art. 95 (the engine takes the daytime 15%, OT_DIURNO) 'entro e non oltre il sesto mese successivo' to the programme year: the engine pays them in the sixth month, or at the end of the employment. The clause gives no permit for a week over 48 hours, and the engine adds none. The unused ROL and ex festività are paid at the deadline of Art. 91 c. 5 and the holidays on a Sunday by Art. 97 C.
    
    ENTRY PAY (Art. 56, p. 40): an over 50 or long-term unemployed hired a tempo indeterminato may be paid two levels below for 9 months and one for the 6 after (Permanent.entry_pay, CCNL entry_pay); not for level 5. The engine applies the largest reduction the clause allows ('fino a').
    
    HOURLY RATE AND SUPPLEMENTS (artt. 93-97, 135, 137): without a caller value the engine derives the hourly base, the normale retribuzione of art. 135 over 170. The hours worked on a holiday are paid with the 30% of the straordinario festivo (art. 97 lett. E with art. 95). Those on the weekly rest day take 'la relativa sola maggiorazione' (art. 97 lett. F), which names no percentage: the 30% of the holiday overtime is a declared reading, the more favourable to the worker. Before 4 December 2026 ordinary night work was not derived: art. 93 leaves it to the Area Professionale or the second-level bargaining (the 30% of art. 95 is a rate of night overtime), and the caller states the amount.
    
    LEAVE AT TERMINATION (Art. 137, p. 70): the indemnity for the ferie not taken is the monthly pay divided by 26 ('il computo dell’indennità sostitutiva delle ferie, si ottiene dividendo l’importo mensile per il divisore convenzionale 26'), for any weekly schedule, while the file accrues the 22 days of the settimana corta. The 32 hours of ex festività left are paid by the day, 8 hours at the monthly pay / 26 (the 'retribuzione normale giornaliera' of Art. 98); the 40 hours of ROL of the five-day week (Art. 91) at the monthly pay / 170.
    
    APPRENTICE SENIORITY (Art. 129, p. 119 of the CCNL completo 10 April 2026, https://www.confprofessioni.eu/wp-content/uploads/2026/07/00274046_CCNL_Studi_Professionali_2026.04.10_completo.pdf, sha256 35cc1ec44a282f39fa401949828f180897872a8c7907eb39d4f7a51420e04477): 'la disciplina sull’anzianità di servizio e sugli scatti di anzianità (di cui all’art. 134 del presente CCNL) è applicabile anche agli apprendisti e la decorrenza di questi istituti è quella della data di assunzione': the apprentice takes the scatti of art. 134 at the amounts of the level (seniority_increments.apprentice_level_amount).
    
    Art. 110 c. 8: the holidays that fall in the compulsory maternity or paternity leave are topped up to 100% of the daily pay.
    
    Art. 115: TravelAllowanceEvent uses total mission_hours for the daily EUR 15 (>8 to 24 hours) or EUR 30 (>24 hours), reduced by 10% when habitual_travel or mission_over_month is true. The caller determines whether the actual mission exceeds one calendar month and states the TFR treatment; documented expenses are separate reimbursements. The clause does not specify a diaria at exactly eight hours.
    
    Art. 143: extra remuneration months already received beyond the thirteenth at contract entry offset the fourteenth, up to its amount; merit bonuses are not absorbed. The worker states the full historical extra monthly amount (zero if none); absent facts block only workers hired at or before entry, or with an unknown start date.
    
    SAFETY FUND, NOT IN THE COST OF THE RUN (annex E par. 7, text of April 2026, PDF p. 157): a firm where no RLS is elected owes the Fund of art. 52 D.Lgs. 81/2008 two hours of work a year for each worker, about EUR 20 a worker at level 3. It is a yearly payment of the firm, apart from the payslips: the employer cost the engine gives does not hold it, and the firm adds it.
    
    INTERMITTENT WORK (art. 58, text of April 2026, PDF pp. 80-81): state the role lavoro_intermittente and PeriodFacts.ordinary_hours_worked. A call revoked less than two hours before is paid as agreed, 'per almeno una giornata lavorativa': the caller states the hours of that day among the hours worked, 8 for a full-time day, a reading: the clause gives no number of hours. The run does not know of the revocation.
    
    TFR ADVANCE (art. 150, PDF p. 131): up to 70% of the TFR at the date of the request, after eight years of service, once in the employment, for health, the first home, the optional leave for maternity and the training leaves, within 10% of the staff a year. The employer states it as a TfrAdvanceEvent: the run pays it whole, outside the INPS base, and withholds its separate tax (art. 19 c. 4 TUIR); without the TFR accrued before it, stated or in the state, the advance is paid without the tax and the run is incomplete. The run does not check these limits. An advance paid before the first run of the engine is stated in TfrFundBalance with its taxable and its tax. The end of the employment takes the advance off the TFR and settles the tax.
    
    DECLARED READING: the text gives signature-day effects without a reserve (transition p. 20), whereas a union press release reportedly says 31 December 2026 after worker consultation; outcome unknown. In favour of workers, apply 4 December provisionally. At level 3, two weekday overtime hours pay 24.99 instead of 23.95, a EUR 1.04 difference; a whole 30-day compulsory leave with monthly pay 1,770.37 and INPS 1,652.35 adds EUR 118.02 under the 100% target, but none under 90%. The press release itself is not a source of numeric rules. Source: https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf sha256 173f934ef310769c4e87e050f3aec648534266de08d313febefbf22f93f20b19.

    Paid leave from signing: three working days for bereavement through the third degree of kinship or affinity, within seven days and for up to two events per calendar year. Art. 109 confirms the two paid working days before an exam; paid assemblies gain one annual hour for prevention and Annex C has 12 annual paid hours. These paid days/hours leave the monthly salary whole; the run does not enforce their caps. Source: https://uiltucs.it/wp-content/uploads/2026/12/ccnl_studi_professionali_2026.pdf sha256 173f934ef310769c4e87e050f3aec648534266de08d313febefbf22f93f20b19.


## Raw data

The contract file this page is generated from: [`agreement/studi-professionali-confprofessioni.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/studi-professionali-confprofessioni.json).

## Usage example

```python
--8<-- "docs/examples/agreement/studi-professionali-confprofessioni/example.py"
```
