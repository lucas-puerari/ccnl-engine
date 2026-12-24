# CCNL per i dipendenti da aziende dei settori Pubblici Esercizi, Ristorazione Collettiva e Commerciale e Turismo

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

2 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 80 verified / 0 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-06-26 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-11 | claude-opus-5-5 (ai) | Every payable rule of the file (72 records) and the hourly divisor read again in the signed texts: the CCNL of 8 February 2018, the renewal of 5 June 2024 and its accordo integrativo of 26 June 2024 with the final salary tables. | corrected | All 50 salary periods and the 10 level rows match the accordo integrativo of 26 June 2024 (pp. 1-2) and are verified, with the Quadri allowances (Art. 154), the 14 monthly payments (Artt. 183-184), seniority (Art. 182), overtime 30% and 60% (Art. 126), the daily quota 1/26 (Art. 159), leave (Art. 134) and the hourly divisor 172 (Art. 160). Pages are PDF page indexes.<br>Corrected: sickness (Art. 190, Art. 194). INPS pays 80% for the whole sickness in this sector (regime pubblici_esercizi, funded by the 0.77% supplement) and the CCNL adds no top-up, so the target is 80%; the three days of carenza are paid in full only when the sickness lasts more than five days; the comporto is 180 days a calendar year.<br>Assumed: the overtime bands for holidays (30%) and holiday nights (60%). The CCNL sets only 30% by day and 60% by night (Art. 126) and 20% for ordinary work on a holiday (Art. 132); the two bands are inferences, not cited values.<br>Left derived: the Fon.Te. rates, read in the fund's information sheet, not in the CCNL.<br>Not modelled: the quattordicesima excludes the seniority increments (Art. 184), the collective catering companies move the June 2025 and June 2026 tranches to September (accordo integrativo p. 3), and the conditions of Art. 190 beyond the carenza.<br>FIPE and the Turismo CCNLs are two agreements: FIPE was renewed on 5 June 2024 (level 4 at 1,692.69 from June 2026), the Turismo CCNL of Federalberghi and Faita on 5 July 2024 (1,695.69 from May 2026). |
| 2026-10-12 | claude-opus-5-5 (ai) | Quattordicesima and seniority, holiday overtime, September tranches of the ristorazione collettiva: follow-ups of the review of 2026-10-11. | corrected | Quattordicesima: art. 184 c. 1 excludes the matured seniority increments; the engine paid them. Now excluded.<br>Holiday overtime: the 30% and 60% are art. 126 itself (by time of day), not an analogy: derived from p. 99; whether art. 132's 20% is added is left open (outside_input note).<br>Ristorazione collettiva: the 2025 and 2026 tranches start in September for the companies of art. 1 c. 1 par. II (accordo integrativo 26.6.2024, p. 3); still the limitation contract_catering_tranche_dates. |
| 2026-10-12 | claude-opus-5-5 (ai) | Accrual of the tredicesima and quattordicesima (artt. 183 c. 2 and 184 c. 4). | corrected | The accrual rule was missing (engine default of 15 days per month): the CCNL cumulates the fractions of month, a rateo for each 30 days and one for a remainder of 15 days or more, now modelled (cumulated_fractions). |
| 2026-10-13 | claude-opus-5-5 (ai) | Every payable rule not yet verified, the apprenticeship (arts. 68 and 72), the limitations and the L2 values, for the production tier. | corrected | 2 records verified on the signed texts (salary periods on the accordo integrativo of 26 June 2024, accrual rule and Fon.Te. on the CCNL of 8 February 2018).<br>Fon.Te.: 0.55% employer and worker on the TFR base, art. 185 c. 3; valid from 29 November 1996 (the fund table), not from 2026.<br>Apprenticeship: level 1 is not a destination; level 6 lasts 24 months (art. 72 c. 1), now its own track; the 42 and 48 month profiles stay a limitation.<br>Holiday overtime: whether the 20% of art. 132 adds to the 30%/60% of art. 126 is not stated; the two bands stay derived with the limitation.<br>L2: INPS terziario verified (circ. 117/2022 allegato accepted on 2026-10-13), with the 0.77% sickness supplement of the pubblici esercizi (CCNL art. 190 c. 3); TFR art. 217, the scatti included since 1 November 2021.<br>No renewal after the accordo integrativo of 26 June 2024 changes gross pay. |
| 2026-10-17 | claude-opus-5-5 (ai) | The paga base and contingenza of every level from June 2024 against the accordo integrativo of 26 June 2024, the quattordicesima against the CCNL of 8 February 2018, and a year and a termination of a 4th level worker against a hand oracle. | confirmed | Accordo integrativo of 26 June 2024 (pp. 1-3): the 50 totals of contingenza and paga base of the ten levels from June 2024 to December 2027 match the file, with the tranches of 2025 and 2026 in June.<br>Art. 184 of the CCNL of 8 February 2018 (p. 128, scan read by OCR): quattordicesima of the pay in force on 30 June, paid with the July pay, in ratei of the twelve months before 1 July. Match.<br>Hand oracle (tests/knowledge/ccnl_engine/period/sector, scenarios fipe-year and fipe-june): a 4th level impiegato hired on 1 January 2026 by an employer with 10 employees, with the terziario rates up to 15 employees and the 0.77% sickness supplement of the pubblici esercizi taken apart; every payment and the year (gross, contributions, tax, net, TFR, employer cost) match the engine to the cent. The CCNL now covers every total of the definition of done. |
| 2026-10-19 | claude-opus-5-5 (ai) | Hourly base of the time supplements and the supplements of ordinary night, holiday, Sunday, rest-day and shift work, read in the cited articles of the national text (text layer, or OCR of the scanned pages). AI review only: the same model extracted and checked the values. | corrected | hourly_base_method gross_incl_allowances (was minimo_tabellare), now verified: the engine reads it to derive the hourly rate of an event without one.<br>Supplement bands added: FIPE_NOTTURNO, FIPE_FESTIVO, FIPE_DOMENICA.<br>Bands left out where the rate depends on facts the request does not carry or the text is unconfirmed; listed in the coverage note HOURLY RATE AND SUPPLEMENTS. |
| 2026-10-19 | claude-opus-5-5 (ai) | Leave accrual: the ferie twelfths and month rule, the hours of each permit bucket (ROL, ex festività or the pooled PAR), the new-hire ramps and the basis of the indemnity for the residual leave at termination, read on the text cited by each rule. An AI review: the extractor is also the verifier. | confirmed | The values stated are those of the quoted clauses; what the texts leave open (month fractions, termination divisors, schedules and shift patterns) is not modelled and is recorded in the coverage notes. |
| 2026-10-20 | claude-opus-5-5 (ai) | The renewal within the window of L. 199/2025 art. 1 c. 7 and the minimo in force before its first tranche. | corrected | Renewal signed on 2024-06-05, first tranche from 2024-06-01: parameters.renewals.<br>Minimo before the renewal = paga base before the tranche of June 2024 plus the contingenza, unchanged by it (the Totale the bundle carries): e.g. level 3, 1,130.81 + 528.26 = 1,659.07. The paga base is the table of December 2021 of the CCNL of 8 February 2018 (p. 117, column 'dic-21', read by OCR). |
| 2026-10-20 | claude-opus-5-5 (ai) | The pricing of the seniority increments matured before a change of level (Art. 182 c. 5 - Scatti di anzianità). | corrected | Art. 182 c. 5 - Scatti di anzianità (p. 127): the earlier increments are repriced at the new level when the next one matures: seniority_increments.on_promotion. |
| 2026-10-20 | claude-opus-5-5 (ai) | Whether the individual elements of the worker (superminimi, aumenti di merito, assegni ad personam) enter the hourly base of overtime and supplements (Art. 157 c. 1 - Elementi della retribuzione). | corrected | Art. 157 c. 1 - Elementi della retribuzione: individual elements excluded in the hourly base: work_rules.time_supplements.individual_elements. |
| 2026-10-31 | claude-opus-5-5 (ai) | The basis of the indemnity for the leave not taken at the end of the employment, searched in the OCR of the signed text of 2018 (Artt. 114, 134, 135, 159, 160) and of the 2024 renewal. | corrected | Art. 159 - Determinazione della retribuzione giornaliera (p. 116): the daily pay is the monthly pay divided by 26 for every contractual purpose: the residual ferie are paid at it, and the permits at the hourly pay of Art. 160: work_rules.leave_rules.termination. |
| 2026-11-05 | claude-opus-5-5 (ai) | The hourly divisor of the 44-hour week, Articolo 160 (PDF p. 116, printed p. 114), checked by a separate session on the page rendered at 200 and 400 dpi. | confirmed | Art. 160 c.1 (sha256 32a2831b... matched): 190 for a normal week of 44 hours, 172 for 40: work_rules.time_supplements.week_divisors 44/190.<br>The renewal of 5 June 2024 amends arts. 114, 135, 161, 183-184 and 199-202, not art. 160. |
| 2026-11-08 | gpt-6-sol (ai) | Maternity top-up (art. 200, 2024 renewal) and work injury (arts. 191, 193, 2018 text), read by a separate model session and checked on the page images (no text layer). | confirmed | Added work_rules.insured_absence.maternity and .injury.<br>Injury: the research omitted the top-up of art. 191 c. 4 (to 100% from the day of the injury); added from the page image. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | contract_catering_tranche_dates: 2018 art. 1(1) II covers catering/collective catering; signed 2024 table specifies September 2025 and September 2026 for that scope. The caller-selected sibling pubblici-esercizi-fipe-angem-ristorazione-collettiva.json stores all ten levels with June 2024 -> September 2025 -> Sep |
| 2026-11-08 | gpt-6-sol (ai) | Artt. 160, 245, 250, 266 of the signed text of 8 February 2018 (scanned, PDF pp. 116, 166-168, 175-176), read on the page images by a separate model session; art. 250 also by the extraction session. | corrected | Added work_rules.subsector_rules for stabilimenti_balneari and alberghi_diurni: carenza paid in full, 28% employer share over INPS, divisor 190 for the balneari non impiegati. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 13 commi 5-13 (renewal of 5 June 2024 pp. 7-8, CCNL 2018 p. 29), the encoding checked against the signed pages by a separate model session. | flagged | Confirmed the amounts by level and their mapping, the November 2027 payment, the part-time of comma 6 and the exclusion of comma 7.<br>Flagged: the quote condensed the table (now verbatim up to the table, the table in the transformation); the eligibility date of comma 5 is a reading, not stated; commi 8 (pre-1993 exception) and 12 (Fon.Te.) were missing from the limitation: added.<br>Kept as approximations under the limitation: trigger of comma 10, days worked, absorption. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256, read from the OCR of the page where the PDF is scanned. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: travel.<br>Left out: none.shift_work: skipped. |
| 2026-12-04 | claude-opus-5-5 (ai) | Shift supplement and the contingenza of the aziende minori: quotes located in the cited files by sha256. | corrected | No shift supplement: arts. 124, 130 and 132 price night, Sunday and holiday hours only.<br>The 2024 table of the aziende minori keeps the general contingenza; the reduced contingenza of art. 163 c. 2 (2018) is not applied. |
| 2026-12-05 | claude-opus-5-5 (ai) | A reading the texts leave open, settled by the maintainer decision of 2026-12-05: guarantee_premium_2027. | corrected | The four readings of art. 13 (trigger, eligibility, proportion, absorption) are the rule; the welfare alternative, the Fon.Te. choice and the crisis exemption are facts of the employer and the worker the caller states (maintainer decision of 2026-12-05). |
| 2026-12-06 | claude-opus-5-5 (ai) | Art. 114 cc. 1-6 (balneari reduction, new-hire ramp, seasonal and peak contracts) read on the signed scan p. 94 by OCR and on the FIPE text pp. 85-86 and 96; artt. 250 c. 3 and 266 c. 3 on the FIPE text pp. 167 and 175. | corrected | The stabilimenti balneari accrue 76 ROL hours beside the 32 of ex festività (108 in all), 38 after two years; the seasonal (art. 89) and peak (art. 90) fixed terms are spared the ramp.<br>The 28% of the balneari and alberghi diurni is paid only for an illness INPS recognizes; the fixed share never makes up a reduced indemnity.<br>Settled by the maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the 28% is due on every day of a recognised illness; a reduced INPS indemnity is stated through SicknessEpisode.inps_base.<br>Settled by the maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): overtime on a festività takes the 30%/60% of art. 126 and the 20% of art. 132 (50% and 80%). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The guarantee element named the limitation guarantee_premium_2027, removed by the decision of 2026-12-05.<br>A separate session checked the reworded texts against the bundle data and the engine code on the same day: all true; its two precisions (the small-firm first-level rates, the note the net-basis decision points to) applied. |
| 2026-12-13 | gpt-6-sol (ai) | Independent check, by a separate model on the OCR of the signed renewal of 5 June 2024, of the parental leave and the extra months (art. 183 c. 4, art. 184 c. 6, art. 199 c. 8, art. 201 c. 5). | confirmed | MATCH: art. 183 c. 4 counts the parental leave for the tredicesima; art. 184 c. 6 counts maternity and paternity for the quattordicesima from the signing and the parental leave from 1 December 2027; art. 199 c. 8 and art. 201 c. 5 agree; nothing sets the ristorazione collettiva apart (its Nota di raccordo concerns the timing of the pay increases).<br>UNVERIFIABLE by the text: the proration of the quattordicesima for a parental leave before 1 December 2027; the engine counts its calendar days as an unpaid absence, as for Turismo. |
| 2026-12-13 | gpt-6-sol (ai) | Independent check, by a separate model on the OCR of the signed CCNL of 8 February 2018 and the renewal of 5 June 2024, of the day the quattordicesima is paid (art. 184 cc. 1-2). | confirmed | MATCH: art. 184 c. 1 (p. 126) takes the pay 'in atto al 30 giugno'; c. 2 pays the quattordicesima 'con la retribuzione del mese di luglio'; the renewal of 5 June 2024 replaces only c. 6 (p. 17).<br>UNVERIFIABLE by the text: the competence month and the exact day; the engine keeps June as the competence and the base, and pays it on the day of the ordinary July payslip. |
| 2026-12-18 | claude-opus-5-5 (ai) | The CO.VE.L.CO. worker contribution of arts. 38-42, 2018 text, pp. 51-52. | corrected | Art. 40: 'l'aliquota a carico dei lavoratori [...] è fissata nella misura dello 0,10 per cento' of the 'retribuzioni corrisposte'; art. 41: withheld unless the worker refuses in writing; the bundle had no such fund. |
| 2026-12-18 | claude-opus-5-5 (ai) | Art. 79 c. 5 supplementary hours of part-time workers | confirmed | Art. 79 c. 5 (PDF p. 80) applies a flat 30% to the pay of the supplementary hours for the thirteenth, fourteenth, ferie and TFR; the renewal of 5 June 2024 (p. 14) adds only c. 6 on consolidating continuous supplementary work. |
| 2026-12-18 | claude-opus-5-5 (ai) | Arts. 82-83 elastic clauses of part-time workers | confirmed | Art. 82 cc. 6-7 (PDF pp. 81-82): moved hours take 1.5% of the hourly quota, added hours 30% + 1.5%; art. 83 c. 1 keeps both premiums out of every other institute; the renewal of 5 June 2024 does not touch arts. 82-83. |
| 2026-12-18 | claude-opus-5-5 (ai) | The notice of a withdrawal at the end of an apprenticeship | confirmed | Art. 60 c. 4 (PDF p. 70) sets 30 days of notice from the end of the apprenticeship for either party; the clause is the 2018 text, unchanged by the 2024 renewal. |
| 2026-12-19 | claude-opus-5-5 (ai) | The pay of the first- and third-level apprentices (art. 75) and of the apprenticeship in seasonal cycles (arts. 68 and 74) | confirmed | Art. 75 c. 1 (PDF p. 77) pays the hours at the employer beyond the training plan of a first-level apprentice 50%, 50%, 65% and 70% of the qualified worker of the same level, the 70% only for programmes longer than 36 months, and keeps art. 43 c. 7 D.Lgs. 81/2015 for the training hours (10% at the employer, school hours unpaid).<br>Art. 75 c. 3 sends the third-level apprentice to the percentages of art. 68, c. 4 reserves the final levels A, B and 1 to the alta formazione.<br>Art. 68 c. 1 (PDF p. 74) grants 95% to the fourth annualità of the seasonal paths; art. 74 cc. 1 and 3 (PDF p. 76) spread the apprenticeship over several fixed-term contracts within 48 months from the first hire and count the short work between seasons. The year of the path is read from the first hire, the gaps included (worker-favourable reading).<br>The 10% of the training at the employer is read on the qualified pay of the destination level, the worker-favourable reading of 'di quella che gli sarebbe dovuta' (D.Lgs. 81/2015 art. 43 c. 7, art. 45 c. 3), as for Commercio. |
| 2026-12-19 | claude-opus-5-5 (ai) | The pay of the hours of the multi-period schedule (art. 117) | confirmed | Art. 117 cc. 4-5 (PDF p. 96) allow weeks up to 48 hours for at most 20 weeks, offset by as many shorter weeks; c. 7 pays the contractual week in both, so the hours above it carry no premium.<br>Art. 117 c. 8 (PDF p. 97) starts the overtime from the first hour past the hours of the programme, paid by art. 126 (30% by day). |
| 2026-12-19 | claude-opus-5-5 (ai) | The employer's share of the parental leave | confirmed | Art. 199 c. 9 of the 2024 renewal (p. 21) restates the INPS indemnity of the parental leave of D.Lgs. 151/2001 art. 34 as of June 2024; c. 12 owes no employer indemnity during the parental leave, the extra months of arts. 183-184 apart. The census row labels the clause art. 201. |
| 2026-12-19 | claude-opus-5-5 (ai) | The pay left to the term of a fixed-term contract ended early, arts. 96-97 | confirmed | Art. 96 c. 1 and art. 97 c. 1 (PDF pp. 87-88), read on the page text: the whole pay from the end to the agreed term on an unjustified early end, half of it when a seasonal business closes or reduces the staff for just cause, nothing when the employer gives another like occupation; the 2024 renewal does not replace arts. 95-97. |
| 2026-12-19 | claude-opus-5-5 (ai) | The seasonal business of art. 89 c. 1 | confirmed | Art. 89 c. 1 (PDF p. 85) defines the aziende di stagione as those with one or more periods of closing to the public in the year. |
| 2026-12-19 | claude-opus-5-5 (ai) | The supplement of the fixed-term pay in a seasonal business, art. 95 | confirmed | Art. 95 c. 1 (PDF p. 87), read on the page text, raises the pay of the fixed-term staff of a seasonal public establishment by 20% for an engagement up to one month, 15% up to two months and 8% beyond, provincial agreements more favourable kept; the 2024 renewal does not replace it. |
| 2026-12-19 | claude-opus-5-5 (ai) | The compensatory rest of the overtime of a seasonal worker, art. 127 | confirmed | Art. 127 (PDF p. 100), read on the page text: a seasonal worker's overtime may be rested for an equal time at the term in place of the economic treatment of art. 125, the term extended by it and by the permits not taken; the ratei of ferie, 13th and 14th of the part month go by 26ths of a twelfth, the TFR excluded from that criterion; a written opt-out at hire keeps the pay. The 2024 renewal leaves art. 127 in place (it refers to it from art. 135). |
| 2026-12-19 | claude-opus-5-5 (ai) | The apprentice's training outside the shift, art. 65 c. 3 | confirmed | Art. 65 c. 3 (PDF p. 72): training held outside the shift is paid and does not count in the working time; no rate is set: the ordinary hourly pay of the apprentice, no premium. |
| 2026-12-22 | claude-opus-5-6 (ai) | The Fon.Te. enrolment fee: the fund's operating instructions of 28 November 2025 (p. 11) against art. 185 c. 3 of the CCNL of 8 February 2018 (PDF p. 129, page image). | corrected | The enrolment fee of 15.50 EUR, 11.88 of the employer and 3.62 of the worker, was not modelled: art. 185 c. 3 and the fund's current instructions give the same split.<br>Art. 185 c. 1 applies Fon.Te. to the workers 'dei Settori regolamentati dal presente Contratto'; the renewal of 5 June 2024 does not amend art. 185. |
| 2026-12-22 | claude-opus-5-6 (ai) | The hourly pay of the extra and surroga staff: art. 164 of the CCNL of 8 February 2018 (PDF pp. 119-120, page images) and the table of the accordo integrativo of 26 June 2024 (p. 7, text layer). | corrected | The table of the five levels was not in the bundle: 25 hourly rates from June 2024 to December 2027 added, the printed totals kept where the rounded increments differ by a cent (e.g. level 5 in June 2026: 15.93, the increments give 15.94).<br>The rate is all-inclusive by art. 164 c. 3: the seasonal supplement of art. 95 is not added to it. |
| 2026-12-22 | claude-opus-5-6 (ai) | Whom the compensatory rest of art. 127 concerns: art. 127 (PDF p. 100, page image) and art. 89 (p. 85, OCR of the page image) of the CCNL of 8 February 2018. | corrected | Art. 127 is headed 'Riposi compensativi lavoratori stagionali in aziende di stagione' and its c. 1 reads 'per i lavoratori stagionali': the bank was open to every fixed-term worker, so 10 banked hours of a level 4 in an ordinary business paid nothing instead of the 127.94 of art. 126 (June 2026). It is now kept to the seasonal fixed term (art. 89 c. 2, DPR 1525/1963) of a seasonal business (art. 89 c. 1); the 26ths of c. 3 follow the same scope. |
| 2026-12-22 | claude-opus-5-6 (ai) | The special parts of the stabilimenti balneari (arts. 240-251) and of the alberghi diurni (arts. 254-267): CCNL of 8 February 2018, PDF pp. 165-176, pp. 165 and 167 on the page images, the others by OCR of the page images. | corrected | Art. 240 c. 3 leaves the balneari out of art. 95: the engine paid them the seasonal supplement, 338.54 EUR for a level 4 on a one-month term in June 2026. The alberghi diurni have no such clause (art. 254) and keep it.<br>Arts. 249 and 162: a stabilimento of the third or fourth category could state either the balneari rules or the reduced pay, not both; a sub-sector with both was added.<br>Arts. 246-247 and 261-264 repeat the rates of arts. 126, 132 and 124; art. 262 c. 2 counts as night the hours from 23 to 6 of the night workers, as art. 123 c. 2 does. |
| 2026-12-22 | claude-opus-5-6 (ai) | Fondo Est for the fixed terms, art. 186 c. 8 of the renewal of 5 June 2024 (p. 18, OCR of the page image), and Quadrifor, art. 155 of the CCNL of 8 February 2018 (PDF pp. 114-115, OCR of the page images). | corrected | Art. 186 c. 8: a fixed term over three months joins Fondo Est on a written request and bears the months of the year not worked; the fund enrolled permanent workers only.<br>Art. 155: Quadrifor, 50 and 25 EUR a year for a quadro, had no data; its start is left to a convention that was not found, so it is posted only when the employer names it. |
| 2026-12-22 | claude-opus-5-6 (ai) | The staff paid by the service percentage: CCNL of 8 February 2018, arts. 98, 126 c. 5, 132, 141, 157-160, 164-179, 182, 270 (PDF pp. 88, 99, 103, 108, 116, 119-126 and 178), by OCR of the page images, arts. 98 and 126 c. 5 on the page images. | corrected | Arts. 157 c. 2 and 166: a waiter paid by the percentage was paid the table pay; the percentage received now takes its place.<br>Arts. 126 c. 5, 132 c. 3 and 270 c. 2: the overtime and holiday hours pay the premium alone, the night venues no night supplement.<br>Art. 178: the quattordicesima is 70% of a monthly pay for this staff.<br>Art. 98: the seasonal supplement of art. 95 and the indemnities of arts. 96-97 of this staff are measured on the pay of art. 179, the table, as the engine computes them. |
| 2026-12-23 | claude-opus-5-6 (ai) | The early end of a fixed term, arts. 96-97, 241-242 and 255-256, the pay of the extra staff of the balneari, art. 164 c. 4, and the caffè ristoratori of the stations, art. 238: CCNL of 8 February 2018, PDF pp. 87-88, 120, 161, 165-166 and 173, all on the page images. | corrected | Arts. 241 c. 1 and 255 c. 1 name no seasonal business: an ordinary albergo diurno or stabilimento balneare that closes early for just cause was paid nothing, half of the pay left is owed (level 4 dismissed on 15 August 2026 with a term of 30 September: 1,481.10 EUR).<br>Art. 164 c. 4 raises by 20% the pay of the extra staff of the balneari: the rate of c. 3 was paid without it (level 4 in June 2026: 16.74 EUR an hour instead of 20.088).<br>Arts. 97, 242 and 256 cc. 2-3 leave the measure of the caution withholding to the territorial agreements: the CCNL sets no amount. |
| 2026-12-23 | gpt-6-sol (ai) | Independent reading, by a separate model, of arts. 98, 126, 132, 141, 157-160, 164-179 and 270 on the page images (PDF pp. 88, 99, 103, 108, 116, 119-125 and 178), asked what each clause says and leaves open, without the reading of the engine. | corrected | Art. 179 c. 1 lists 'eventuali scatti di anzianità' in the pay the treatments of this staff are settled on: the quattordicesima left them out (level 4 with two scatti: 1,184.88 EUR instead of 1,231.15).<br>The same text: the premium alone on overtime (art. 126 c. 5), a day of table pay for a holiday and 20% on the hours worked (art. 132 cc. 2-3), the permits on the table pay (art. 141), the percentages of arts. 168-170 and 270, the points left to the territorial agreements (art. 167), no contingenza (art. 166).<br>Not verifiable for the separate model, so not confirmed: whether the scatti are paid each month on top of the percentage; that no minimum pay is guaranteed for the month (it found none in arts. 166-179); a rule of its own for a holiday on a Sunday; what an apprentice is owed.<br>Art. 164 c. 4 does not name the pay it raises. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday or on the weekly rest day: Art. 131 c.1, c.4 - Festività; Art. 133 c.4 - IV novembre; Art. 159 - Retribuzione giornaliera, PDF p. 100-101, 116. | corrected | Art. 131 c. 1 and c. 4 (page image, PDF p. 102) and art. 159 (PDF p. 116): the list of the festività holds the 'Patrono della Città', and 'a tutto il personale assente nelle giornate di festività, per riposo settimanale' a day of pay is owed: the weekly rest day, whatever day it is, over 26. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 114 c. 12, 131 cc. 1, 4 and 6, 133 cc. 4-5, 144 c. 1 c), 145 c. 2, 190 c. 3, 209 c. 4 and 210 c. 3, 83 c. 2, 250 and 266 of the CCNL of 8 February 2018, the leave for gender violence and art. 199 c. 10 of the renewal of 5 June 2024, on the page images. Arts. 96-97, 241-242 and 255-256 for the INPS base of their indemnity. Arts. 191 and 193 on the work injury. | corrected | The file had none of these clauses: a fine was checked against the four hours of the law alone, the permits left in September were never paid, the notice of a dismissal ran during the sickness and the ferie, and a notice of resignation cut short by the employer paid nothing.<br>A weekday holiday in a sickness stayed at the sickness treatment and in a work injury at the injury one: art. 131 c. 4 owes a whole day, and art. 133 c. 5 the same for 4 November.<br>The renewal of 2024 adds 90 paid days to the leave for gender violence, on the page image of p. 3; its art. 199 c. 10 (p. 21) has INPS pay the maternity of a seasonal worker directly.<br>The reading not taken on the fine of an absence of four or five days (the three hours of art. 144) is in the note of absence_fine_cap.<br>The allowance of art. 83 c. 2 was left to the caller as an individual element: the run now pays its monthly quota.<br>The INPS base of the indemnity of arts. 96-97, 241-242 and 255-256 is decided (contributions due, maintainer decision of 2026-12-23) and the reading not taken is in the provenance; no amount changes.<br>The readings not taken are stated with their amount: a holiday in a disciplinary suspension (65.10 EUR), 4 October in a sickness or an injury (nobody under the rule is paid by the hour).<br>Art. 191 cc. 3-5 read again on the page images: no value changes, and the reading not taken on the three days of carenza (78.12 EUR more) is in the note. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and premiums in the TFR base: Articolo 217 - Trattamento di fine rapporto (p. 147). | corrected | Every overtime and premium stayed out of the TFR base, with a notice that the clause was not read.<br>Art. 217 names neither overtime nor premiums (c. 5 left out the scatti only, from 1 January 2018 to 31 October 2021) and c. 2 sends the calculation to L. 297/1982, so art. 2120 c. 2 c.c. decides: every sum paid 'a titolo non occasionale' is in, regular overtime too. The part-time bands of arts. 79 and 82 have their own rule. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 11 c. 6 of the 2018 text (PDF p. 27) and the guarantee element of the renewal of 5 June 2024 (art. 13 c. 10, p. 7). | corrected | Art. 11 c. 6 of the 2018 text (page image, PDF p. 27) keeps the premio di risultato from the seasonal businesses: the guarantee element of November 2027 was paid to them and no longer is, unless a local agreement is stated. Level 4: 140 before, nothing now. The stabilimenti balneari, which art. 240 c. 3 leaves out of art. 95, keep it. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 144 and 145 of the 2018 text, on the page images (PDF pp. 110-112). | corrected | The fine for an unjustified absence stops at the three hours of every fine too, by the general criterion: art. 144 c. 7 a) names those absences among the cases of its own fine and art. 145 c. 2 does not set the cap aside. Level 4 in March 2026, five days: 31.78 before, 28.83 now; six days and more, which had the four hours of the law alone, 28.83 too. Up to four days nothing changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Regulation of Fondo Est, arts. 3, 4.1 and 4.2, on the contribution in a month without pay. | corrected | A month of 2026 wholly in an unpaid leave charged the employer 12.0 EUR and the 10% of solidarity. Nothing is due: the regulation suspends the contribution. |
| 2026-12-23 | claude-opus-5-6 (ai) | The enrolment fee of Fondo Est: art. 186 cc. 3-4 (renewal of 2024, p. 17) against par. 4.1.2 (p. 5) of the regulation of the fund in force from 26 November 2026. | corrected | The fee was charged at every hiring. The regulation leaves out the 'dipendenti già iscritti in precedenza al Fondo': none is charged for a worker stated as enrolled before. Not stated, it is charged as before, now with a notice of the amount. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 159 cc. 1-2 of the 2018 text (p. 116, OCR of the scan), on the deduction of an unpaid absence past half of the month; the renewal of 5 June 2024 (OCR of the scan) searched for a change of the article. | corrected | An unpaid absence of 1 to 20 July 2026 (17 working days) deducted 1,082.33 EUR at the 4th level, one quota less than the days: the clause deducts 17/26, 1,149.98 EUR.<br>The renewal does not replace art. 159.<br>The note took the pay of the day worked from the clause: it is our reading, from art. 36 Cost. and art. 2094 c.c., and the note now says so. The clause taken alone deducts 26/26 for 26 days of absence. No amount changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 131 cc. 1-6 and 133 c. 5 of the CCNL of 8 February 2018 on the page images (PDF pp. 102 and 104), for a holiday in a sickness INPS denies. | corrected | In a sickness INPS denies, a holiday paid only the day less the INPS rate that INPS had not paid: 13.02 in place of 65.10 EUR for a level 4 from June 2026, a figure of no reading of art. 131 c. 4.<br>The reading not taken for 4 November (art. 133 c. 5, an integration of the indemnity) is in the note with its amount. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 131 cc. 1-6, 133 c. 5, 247, 250, 264 and 266 of the CCNL of 8 February 2018 on the page images (PDF pp. 102, 104, 167, 168, 175 and 176), for a holiday in a sickness of the beach establishments and the day hotels. | corrected | In a sickness INPS denies, a holiday after the third day paid nothing in the three sections: art. 131 c. 4 owes a day of contractual pay, 65.10 EUR for a level 4 in November 2026.<br>The holiday had no rule in these sections, on the ground that the INPS indemnity and the 28% pass a whole day: true only where INPS recognizes the sickness and pays it in full. |
| 2026-12-23 | claude-opus-5-6 (ai) | The overtime of the weekly rest day and the individual elements in the hourly pay: arts. 126 (PDF p. 99), 128-132 (pp. 100-103), 157, 159 and 160 (p. 116) of the CCNL of 8 February 2018; art. 13 cc. 10, 11 and 13 of the renewal of 5 June 2024 (pp. 7-8). On the page images. | corrected | Art. 132 gives its 20% for the holidays of art. 131 alone, and arts. 128-130 set no premium for overtime on the rest day. Stated as rest-day overtime it took the premium of a holiday: ten hours of a level 4 in August 2026 were 147.62, 127.94 now.<br>Arts. 157, 159, 160 and 126 do not say whether a superminimo is in the hourly pay: it was left out and now it is in, by the general criterion. Ten hours of overtime of a level 4 with 100 a month, August 2026: 127.94 before, 135.49 now. The deduction of an unpaid day and the cap of a fine rise with it.<br>The note on the guarantee element said that the renewal has no crisis exemption: art. 13 c. 13 (p. 8) has one. The option not_due already paid nothing, so no amount changes. The welfare of c. 11 needs a company or territorial agreement: the element did not say so. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 1 c. 1, 190 cc. 3 and 5, 250 and 266 of the CCNL of 8 February 2018 on the page images (PDF pp. 18, 19, 134, 167, 168, 175 and 176), INPS circ. 71/1985 and 235/1992, and the tables of circ. 194/2014, for the INPS rate of the beach establishments and the day hotels. | corrected | The three sections had the INPS regime of the pubblici esercizi, 80% and the additional contribution of 0.77%, against arts. 250 and 266 c. 1 a): 50% to day 20 and two thirds after. A sick day from 4 to 20 of a level 4 in November 2026 goes from 79.34 to 56.42 EUR.<br>The employer paid 0.77% of the taxable pay on every payslip of these sections, about 13 EUR a month for a level 4: it is due where INPS pays the 80%.<br>No INPS text was found with the sickness rate of CSC 7.05.03 (its tables of 2014 list 7.05.01 with code 9P, 7.05.02 and 7.05.04) nor of the day hotels: the rate rests on the CCNL and on the test of circ. 71/1985. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 24 c. 3 (PDF p. 40) and arts. 157, 159 and 160 (p. 116) of the CCNL of 8 February 2018, art. 186 c. 12 of the renewal of 5 June 2024 (p. 18), on the page images: whether the element of an employer that does not pay the bilateral body or Fondo Est is in the hourly and daily pay. The holiday overtime bands: the text of the note only. | corrected | The element was paid each month, in the thirteenth, the fourteenth and the TFR, and left out of the hourly and daily pay. Both clauses say that it 'rientra nella retribuzione' of art. 157. Level 4 in August 2026, ten hours of overtime: 127.94 before; 128.70 without the bilateral body, 129.15 without Fondo Est, 129.91 without both. The deduction of an unpaid day rises too: 65.10 before, 66.11 without both. CO.VE.L.CO., 0.10% of the 'retribuzioni corrisposte' (art. 40), follows: 1.69 before, 1.71 without Fondo Est.<br>The 50% by day and 80% at night on a holiday are a decision of the maintainer of 2026-12-23: the note now says so and gives the other reading with its amount. No amount changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | Which staff of a bathing establishment of the third or fourth category has the reduced pay: arts. 161 c. 3 and 162 (PDF p. 118) and 249 (p. 167) of the CCNL of 8 February 2018, on the page images. | corrected | Art. 249: 'Resta confermata l'applicazione della riduzione [...] ai dipendenti dagli stabilimenti balneari addetti ai servizi di bar, ristoranti e similari'. The note let every employee take the reduced table; it now says the others state stabilimenti_balneari. No amount of the file changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | Whether the extra and surroga staff has the waiting days and the top-ups of the CCNL in a sickness: arts. 104 (PDF p. 90), 164 c. 3 (pp. 119-120) and 190 c. 3 (p. 134) of the CCNL of 8 February 2018, on the page images. | confirmed | The text is ambiguous: the all-inclusive hour of art. 164 c. 3 does not name the sickness, art. 190 does not name this staff. The file keeps paying the waiting days and the top-ups (general criterion) and the note of parameters.hourly_pay declares the other reading: 195.31 less for an extra of level 4 sick from 8 to 14 June 2026. |
| 2026-12-24 | claude-opus-5-6 (ai) | How long the maternity top-up lasts: art. 200 c. 1 of the renewal of 5 June 2024, p. 21. | corrected | The clause says five months and the file counted 150 days: the top-up ended up to three days early. Level 4, leave from 1 July to 10 December 2026, 1,300.00 paid in the month before: 119.22 in November before, 132.46 now. |
| 2026-12-24 | gpt-6-sol (ai) | Recheck by a separate model in three parts, with 57 open questions on the page images and on the text of the fund and INPS documents. It had neither the file nor our answers; signatures were masked. Part 1: arts. 11 to 144 of the CCNL of 8 February 2018 (24 pages). Part 2: arts. 144 to 217 and the renewal of 5 June 2024 (25 pages). Part 3: arts. 1, 124-134, 157-162 and 190 again, and the special parts of the beach establishments, the day hotels and the stations, the table of the extra staff of 26 June 2024, the regulation of Fondo Est, the instructions of Fon.Te. and INPS circ. 71/1985 and 235/1992. Each answer was compared with the file, and read again on the page where it differed, by the process that keeps this file. | corrected | MATCH: beyond the points corrected below, no value of the file is contradicted: the readings behind these reviews are the same on every point the text settles.<br>Corrected after it: art. 24 c. 3, the element of an employer that does not pay the bilateral body is 'retribuzione di fatto', so it is in the hourly and daily pay (2026-12-24-ai-pubblici-esercizi-fipe-angem-omitted-fund-in-pay); art. 249, the reduced pay of the beach establishments of the third and fourth category names the staff of bar and restaurant alone (2026-12-24-ai-pubblici-esercizi-fipe-angem-low-category-staff); art. 200 c. 1, the maternity top-up lasts 'cinque mesi' and the file counted 150 days (2026-12-24-ai-pubblici-esercizi-fipe-angem-maternity-months).<br>SILENT, declared in the file: the premium of the overtime done on the weekly rest day or on a holiday (arts. 126-132); who pays a holiday in a sickness INPS denies.<br>AMBIGUOUS, declared in the file: whether the superminimo of one worker is in the hourly pay (arts. 157, 159 and 160); whether the hour of the extra staff holds the waiting days and the top-up of a sickness (arts. 164 and 190); whether art. 190 or art. 266 rules the day hotels; the enrolment fee of Fondo Est for a full-time fixed term, charged as for a permanent worker.<br>Not settled by the text and not in the file: what accrues in the extension of the leave for gender violence. The passage from level 6 to 6S of a later hire is silent: it concerns the staff of the canteens, which the other CCNL of the collective catering covers (census).<br>Not read: art. 2120 c.c., to which art. 217 sends the TFR base through L. 297/1982; art. 104 (PDF p. 90), the three days of a hiring of the extra staff, cited after the reading. |
| 2026-12-24 | claude-opus-5-6 (ai) | The paid permits in an absence without pay: art. 114 cc. 13-14 (2018 text, PDF p. 95) and c. 14 of the renewal of 5 June 2024 (p. 15), on the page images. | corrected | An absence without pay took the permits only when the caller stated that it suspends the accrual: a month of unpaid leave of April 2026 still matured 8.67 hours, a strike too. The days without pay are now out of the fraction of month of c. 13: nothing matures in a whole month, and a day alone changes nothing until the days cumulated in the year fall below a rateo. |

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
    A thirteenth or a fourteenth paid by a run of its own is contributed on its pay, and the ordinary run of the same month is still raised to the minimum daily pay of D.L. 463/1983 art. 7 c. 1 when it is below it. No source found says for every employee whether the extra month counts toward the minimum of the month it is paid in. Reading not taken: it counts, as INPS circ. 196/1995 says for the Fondo Volo, so all or part of the raise of the ordinary run is not due and the contributions shown are too high. The base of the run of the extra month is the same in both readings. Largest difference measured in 2026 (full time, no apprentices): sistemazioni-idraulico-forestali-impiegati level I1, June and December, 438 euros of base each, 38.72 for the worker and 112.26 for the employer.

    **Applies when:** `inps_employee` applies; the run takes the engine code path.

    **Remediation:** Closed as a declared reading, not by a source: general criterion for a silent text. The run of the extra month and the raised ordinary run carry the notice inps_minimum_base_extra_month, which does not block. An INPS text for every employee that counts the extra month in its month would lower the raise of the ordinary run. An adjustment and the ratei settled at termination stay blocked, since there the reading can move the base of the run.

### Without monetary impact

!!! note ""
    SALARY MODEL: the contractual pay structure provides for a separate national base pay and contingenza. For engine purposes they are consolidated into base_salary (monthly total per tranche). The totals are read in the accordo integrativo of 26 June 2024 (pp. 1-2), the same as the FIPE pay tables. fixed_allowances models the function allowance for quadri: Qa=75 EUR and Qb=70 EUR, from Art. 154 of the CCNL of 8 February 2018 (CCNL 2024-2027).

!!! note ""
    APPRENTICESHIP (CCNL 8 February 2018, arts. 68 and 72, PDF pp. 74-75, read on the signed scan): the professionalizzante apprentice is paid 80%, 85% and 90% of the qualified pay of the level in the first three years (art. 68 c. 1). Durations (art. 72 c. 1): 36 months for levels 2, 3, 4, 5 and 6s, 24 months for level 6. Level 1, level 7 and the quadri are not destinations of the professionalizzante; the quadri and level 1 are destinations of the alta formazione only (art. 75 c. 4). Art. 75 (PDF p. 77): the first-level apprentice (qualifica, diploma) is paid 50%, 50%, 65% and 70% of the qualified pay on the work hours beyond the training plan, 10% of the qualified pay on the training at the employer (worker-favourable reading of 'di quella che gli sarebbe dovuta', D.Lgs. 81/2015 art. 43 c. 7), nothing on the school hours (dual_apprenticeship primo_livello); the third-level apprentice takes the percentages of art. 68 on the work hours (alta_formazione_ricerca). Art. 74 (PDF p. 76): a seasonal path is paid by the year of the path from the first hire, 95% in the fourth annualità (track professionalizzante_stagionale).

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ACCORDO-INTEGRATIVO_Tabelle-Retributive_CCNL_P_E_Risto_Collettiva_Commerciale_Turismo.pdf | tabella_retributiva | 2024-06-26 | [↗](https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ACCORDO-INTEGRATIVO_Tabelle-Retributive_CCNL_P_E_Risto_Collettiva_Commerciale_Turismo.pdf) |
| https://www.fipe.it/wp-content/uploads/2024/06/Contratto-CCNL-05_06_24.pdf | altro | 2024-06-05 | [↗](https://www.fipe.it/wp-content/uploads/2024/06/Contratto-CCNL-05_06_24.pdf) |
| https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ccnl_ristorazione_2018.pdf | altro | 2018-02-08 | [↗](https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ccnl_ristorazione_2018.pdf) |

??? note "Coverage notes"
    2024 RENEWAL: CCNL signed 5 June 2024, validity 1 June 2024 – 31 December 2027 (CNEL H05Y, ~592,364 workers Uniemens 2022 / over 1 million according to FIPE). Pay table source: fipe.it/wp-content/uploads/2025/02/Tabelle-retributive-2024.pdf.
    
    SENIORITY INCREMENTS: 6 quadrennial increments (48 months). Per-level amounts from FIPE pay tables (fipe.it/wp-content/uploads/2025/02/Tabelle-retributive-2024.pdf). Paid over 14 monthly instalments.
    
    MONTHLY PAYMENTS: 14, the tredicesima of Art. 183 and the quattordicesima of Art. 184 of the CCNL of 8 February 2018 (PDF pp. 127-128). The quattordicesima excludes the matured seniority increments (seniority_increments.excluded_from_extra_months).
    
    HOURLY DIVISOR: 172 for a 40-hour week (Art. 160 of the CCNL of 8 February 2018, PDF p. 116; 190 for a 44-hour week, through week_divisors and the balneari sub-sectors).
    
    INPS: uses 2026-terziario.json (tax_sector terziario, same as commercio-confcommercio and turismo-federalberghi).
    
    APPRENTICESHIP PROFILES: art. 72 c. 2 (PDF p. 75) gives 48 months to named profiles of levels 2 and 3 and 42 months to named profiles of level 4, and art. 68 c. 1 (p. 74) pays them 95% in the fourth year: tracks professionalizzante_48_mesi and professionalizzante_42_mesi. An apprentice of levels 2, 3 and 4 states Apprentice.track: professionalizzante for the 36 months of the other profiles.
    
    HOURLY RATE AND SUPPLEMENTS (artt. 124, 130, 132, 157, 160 of the 2018 text, unchanged by the 2024 renewal): without a caller value the engine derives the hourly base (the art. 157 retribuzione over 172), the 25% on ordinary night hours from 24 to 6 (art. 124), the 20% on the hours worked on a festività (art. 132) and the 10% of the hourly paga base and contingenza on ordinary Sunday hours of a worker resting on another day (art. 130). Art. 132 also pays the festività hours themselves on top of the monthly pay: the engine posts the 20% only and the run is provisional. Not derived: holiday and night holiday overtime (art. 126 sets no rate; the bands OT_FESTIVO and OT_NOTTURNO_FESTIVO stay derived). The 44-hour week divides by 190 (week_divisors).
    
    LEAVE AT TERMINATION: no clause of the 2018 text (OCR of the signed scan) or of the 2024 renewal names the indemnity for the ferie and permits not taken; the daily pay of Art. 159 (monthly pay / 26, 'valido a tutti i fini contrattuali', p. 116) prices a residual day of ferie, and the hourly pay of Art. 160 (/ 172) a residual hour of permits, the measure Art. 114 c.12 uses for the permits left at the deadline.
    
    TRATTAMENTO INTEGRATIVO SPECIALE (L. 199/2025 art. 1 cc. 18-21): for the work of 1 January - 30 September 2026 of a worker who asked for it (PriorYearTaxFacts.special_supplement_requested) with 2025 employment income up to 40,000 EUR, in an employer of food service, tourism or thermal establishments (EmployerProfile.activity), the engine pays 15% of the gross pay of the night hours and of the holiday overtime (AdE circ. 26/E/2023 par. 2: 'calcolata sulla retribuzione lorda'), outside income, as a credit the employer recovers in F24 (capability special_supplement).
    
    SERVICE PERCENTAGE (arts. 166-179 and 270 of the CCNL of 8 February 2018, PDF pp. 120-125 and 178): the amount stated in PeriodFacts.service_percentage_pay is the gross pay owed for the month, whether the worker or the employer collects it (art. 171 c. 1). A percentage the worker collects directly from the customers is paid in the run like any other gross pay: net money already in the worker's hands is not handled, so the net of the run still counts it and the caller has to take it off what is left to pay.
    
    SMALLER COMPANIES (Art. 162; accordo integrativo of 26 June 2024, PDF p. 4, sha256 0e6cb39be926cbf8f461e01a2a841e7141c2d0350b5714feb96176821aedc922): the aziende minori dei pubblici esercizi and the stabilimenti balneari of the third and fourth category pay a reduced paga base, from 2.58 EUR less at level 7 to 5.68 EUR less at Qa, modelled as the base_salary_by_subsector aziende_minori (EmployerProfile.subsector). The lower contingenza of art. 163 c. 2 of the 2018 text (PDF p. 120, up to 0.51 EUR) is not applied: the 2024 table of the aziende minori prints the general contingenza ('Livello Contingenza Paga Base Paga base ridotta [...] Qa 542,70 € 1.788,71 € 1.783,03 €') and reduces only the paga base. The 2024 table of the aziende minori keeps the general contingenza (review of 2026-12-04). The stabilimenti balneari of the third and fourth category take the same table with the rules of the balneari through the sub-sector stabilimenti_balneari_terza_quarta_categoria (art. 249, PDF p. 167: 'Resta confermata l'applicazione della riduzione [...] ai dipendenti dagli stabilimenti balneari addetti ai servizi di bar, ristoranti e similari'). That sub-sector is for the staff of the bar, restaurant and similar services alone: art. 162 names 'il personale' of these establishments, art. 249 confirms the reduction for that staff only, and the general criterion takes the narrower reduction. For the others (lifeguards, attendants) state stabilimenti_balneari: from 2.58 to 5.68 EUR a month more.
    
    HOLIDAY OVERTIME: art. 126 (FIPE text p. 101, sha256 fd96943d477e6cfee703c130723cdf61bf39935d3deef58791032616f9ef9520) gives 30% by day and 60% by night for every overtime hour; art. 132 (p. 104) gives, for the hours worked on a festività, 'oltre alla normale retribuzione giornaliera, la retribuzione per le ore di servizio effettivamente prestate, con la maggiorazione del 20 percento'. Art. 126 c. 3 excludes cumulation only with ordinary night work, art. 130 c. 2 only Sunday work with the festività: the overtime on a festività takes both, 50% by day and 80% by night (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): no clause absorbs one into the other). The special parts (arts. 246-247, 263-264) repeat the rates; the renewal of 5 June 2024 leaves them.
    
    BALNEARI AND ALBERGHI DIURNI (artt. 245, 250, 266 of the text of 8 February 2018): for an employer of the sub-sector stabilimenti_balneari or alberghi_diurni (EmployerProfile.subsector) the sickness pays the whole pay for the three days of carenza and 28% of the pay from the employer over the INPS indemnity, 50% to day 20 and two thirds after, without the 80% and the additional contribution of 0.77% of the pubblici esercizi (work_rules.subsector_rules); the staff of a bar or restaurant attached to them (art. 1 c. 1, I g) is under the general rule, with no sub-sector stated; the non impiegati of the balneari have the hourly divisor 190 of the 44-hour week, which reaches the engine through the divisor alone: the caller states the overtime hours (OvertimeEvent). 'L'integrazione prevista sub b) non è dovuta se l'INPS non riconosce per qualsiasi motivo l'indennità a suo carico' (art. 250 c. 3, art. 266 c. 3): the 28% is paid for an illness INPS recognizes (SicknessEpisode.inps_recognized); an unknown recognition pays no share and has a provisional sickness_recognition_unknown issue; the carenza is not conditioned. The 28% is a fixed share of the pay, not a top-up to a target, so the part of an indemnity INPS reduces is never made up ('il datore di lavoro non è tenuto ad integrare la parte di indennità non corrisposta'). Within a recognised illness the 28% is due on every day the engine computes an INPS indemnity, a day INPS reduces or withholds included: the text conditions it on the recognition of the illness alone (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading)). An indemnity INPS reduces (a sanction) is a rare case the caller states through SicknessEpisode.inps_base, the daily base of the INPS share, scaled by the share INPS pays; a reduction of some days only is stated by splitting the episode at those days (relapse_of), each part with its base. The 28% is computed on the pay alone and never makes up the difference. The balneari are not paid the seasonal supplement of art. 95 (art. 240 c. 3); arts. 246-247 and 261-264 repeat the rates of the general arts. 124, 126 and 132, so the bands of the CCNL price them. No clause of either special part leaves out the rest of art. 127.
    
    Art. 13 c. 10 of the renewal of 5 June 2024 (p. 7), with commi 5-8 of the CCNL 2018 (p. 29): the amounts of November 2027 (A and B 186, 1-3 158, 4-5 140, 6S-7 112) are parameters.equalisation_element. Approximated: the trigger, read from the second-level facts of 2026 where the text asks whether an agreement on the premio di risultato was defined by 31 October 2026 after a platform was presented; the eligibility of comma 5, read as in service in October 2027 with six months of service; the proportion to the days actually worked in 2026, counted in months of more than 15 days; the absorption of comma 8, which takes any individual or collective treatment granted after 1 June 2024 except the fixed amounts of collective agreements signed before 1 July 1993, the engine deducting only the individual elements. Not modelled: the welfare alternative of comma 11, the worker's choice to pay the amount to Fon.Te. (comma 12) and the crisis exemption of comma 13. Unlike the Federalberghi clause, art. 13 has no territorial floor. The four readings of art. 13 (trigger, eligibility, proportion, absorption) are the rule; the welfare alternative, the Fon.Te. choice and the crisis exemption are facts of the employer and the worker the caller states (maintainer decision of 2026-12-05).
    
    LEAVE, STABILIMENTI BALNEARI AND SEASONAL CONTRACTS (Art. 114 cc. 1-5 of the text of 8 February 2018, signed scan p. 94, https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ccnl_ristorazione_2018.pdf, sha256 32a2831b6ff1965adf82da1714f46ac6dc46102971012d6f646368837f72cf85): the reduction is 104 hours, 108 for the stabilimenti balneari (EmployerProfile.subsector), the 32 hours of the ex festività included: ROL 72, or 76. A worker hired after 1 January 2018 has the 32 hours for two years, 36 (balneari 38) more after two years and the whole reduction after four. 'La norma di cui al comma precedente si applica anche ai contratti a tempo determinato ad esclusione dei contratti a tempo determinato in aziende di stagione di cui all'articolo 89 e dei contratti a tempo determinato di cui all'articolo 90.': the seasonal contracts of art. 89, whose activities are those of DPR 1525/1963 (art. 89 c. 2, FIPE text p. 85, sha256 fd96943d477e6cfee703c130723cdf61bf39935d3deef58791032616f9ef9520; FixedTerm.naspi_exclusion seasonal), and the peak-period contracts of art. 90 (FixedTerm.peak_period) accrue the whole reduction from the hire. A fixed term whose cause is not stated takes the ramp, the balance marked inexact where it reduces it. The months of the ramp are the recognised seniority (SeniorityFact) when longer than those since the hire: the sector seniority of a worker taken over in a cambio di gestione (c. 6) is stated as the recognised seniority.
    
    EXTRA AND SURROGA (arts. 104 and 164 of the CCNL of 8 February 2018, https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ccnl_ristorazione_2018.pdf, sha256 32a2831b6ff1965adf82da1714f46ac6dc46102971012d6f646368837f72cf85, PDF pp. 90 and 119-120, read on the page images; table replaced by the accordo integrativo of 26 June 2024, https://www.confcommerciomilano.it/export/sites/unione/doc/contratti_lavoro/contrattazione_collettiva/ACCORDO-INTEGRATIVO_Tabelle-Retributive_CCNL_P_E_Risto_Collettiva_Commerciale_Turismo.pdf, sha256 0e6cb39be926cbf8f461e01a2a841e7141c2d0350b5714feb96176821aedc922, PDF p. 7): art. 104 c. 1 allows the direct hire 'per una durata non superiore a tre giorni' for special services; art. 164 c. 1 leaves the pay to the territorial agreements and c. 3 sets the national hourly rate 'in mancanza', saving better conditions. The caller states the role extra, the level (4 to 7) and the hours of each service (ContributableHours.services of PeriodFacts.ordinary_hours_worked): each service is paid at least four hours. The rate pays every institute, 'diretti ed indiretti': no extra month, no leave, no paid holiday, no TFR and no seasonal supplement of art. 95. A territorial or better rate is a fact of the employer: the caller states the hourly amount it adds as PeriodFacts.hourly_pay_elements; not stated, the run pays the national rate with a non-blocking notice. By c. 2 the surroga staff of the percentage-paid rooms also shares the percentage above the fixed pay: the engine pays the hourly rate, the caller states what exceeds it as PeriodFacts.hourly_pay_elements. The 20% of c. 4 for the extra staff of the stabilimenti balneari raises the hourly rate, the element stated by the caller included, when the employer states the sub-sector: do not state it again. Example, June 2026, level 5 at 15.93: services of 2 and 5 hours pay (4 + 5) x 15.93 = 143.37.
    

## Raw data

The contract file this page is generated from: [`agreement/pubblici-esercizi-fipe-angem.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/pubblici-esercizi-fipe-angem.json).

## Usage example

```python
--8<-- "docs/examples/agreement/pubblici-esercizi-fipe-angem/example.py"
```
