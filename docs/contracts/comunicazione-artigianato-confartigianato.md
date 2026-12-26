# CCNL Area Comunicazione — Artigianato

| | |
|---|---|
| **CNEL code** | `G016` |
| **Sector** | comunicazione grafica editoria stampa artigianato |
| **Family** | `carta-grafica` |
| **Tax sector** | `artigianato` |
| **Last renewal** | 2024-11-18 |
| **Workers (est.)** | ~60k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - CNA Comunicazione e Terziario Avanzato
    - Confartigianato Comunicazione
    - Casartigiani
    - CLAAI
    - SLC-CGIL
    - FISTEL-CISL
    - UILCOM-UIL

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
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 70 verified / 6 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-11-18 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2026-11-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 28 values read identically by both readings and equal to the file. |
| 2026-11-08 | claude-opus-5-5 (ai) | FSBA ordinary contribution, art. 3 of the 2024 regulation, read on the text layer (analysis by a separate model session). | corrected | Added parameters.solidarity_fund FSBA: 0.45%+0.15% up to 15 employees, 0.75%+0.25% above, on the INPS base, fixed terms included. |
| 2026-11-08 | claude-opus-5-5 (ai) | Apprenticeship tracks against art. 36 and art. 3 Parte II of the signed 2024 renewal, read on the page images (pp. 7-9, 20). | corrected | The file had two generic tracks (operai_tecnici 70-100% over four years, amministrativi 70/80/90%) and level 6 as a destination; the text prints one row per group, figures and PMI: impiegati amministrativi are 60/70/90%, so the file overpaid the first two years by 10 points.<br>Tracks replaced: operai_tecnici, amministrativi -> artigiane_gruppo_1, artigiane_gruppo_2, artigiane_gruppo_2_figure_3_anni, artigiane_gruppo_3, artigiane_gruppo_3_figure_2_anni, impiegati_amministrativi, pmi, pmi_figure_2_anni. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 36 c. 6-7 and the dichiarazione a verbale on the percentages, signed renewal of 18 November 2024, PDF pp. 7-9 and 12. | confirmed | Read the percentage tables on the page images: every artisan track of the file matches the signed table, so the note claiming percentages assumed from the CCNA framework was stale; closed apprenticeship_percentages_assumed. The new percentages apply to hires from 16 May 2022, not from 18 November 2024: corrected the cohort limitation. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 71 function allowance of the quadri and the nota a verbale of 15 July 2026. | confirmed | Read the nota a verbale on the page image: the allowance is separate from the 1A minimum from 1 August 2026 and nothing is due before. The file added it to the 1A minimum from December 2024; set it to zero until 31 July 2026, closed function_allowance_constant and recorded the 50% superminimo absorption of art. 71, which the engine cannot express. |
| 2026-11-14 | claude-opus-5-5 (ai) | INPS circ. 140/2012 par. 3.3 on the apprentice contribution, against the research of a separate model session. | confirmed | The cuneo reductions (0.91) do not apply to apprentices: the artigianato apprentice rates of the bundle are confirmed. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the source text. | corrected | Added the comporto window of the CCNL. |
| 2026-11-15 | claude-opus-5-5 (ai) | Previgente apprenticeship table of art. 36 par. 7 (2018), page image, against the research of a separate model session. | corrected | Added six previgente tracks for apprentices hired before 16 May 2022. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause of the CNEL deposited text, read from the OCR of the page of the file with the cited sha256. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (Art. 27, punto 7 – Retribuzione, PDF p. 34): the elements the percentage applies to, read in the cited file by sha256 (OCR of the scanned page). | corrected | apprenticeship_pct_relevant IND_FUN = false: Indennità riservata ai quadri, non compresa nella retribuzione tabellare percentualmente ridotta; non dovuta se non si è quadro.<br>Clause: Il trattamento economico durante l'apprendistato è determinato dall'applicazione delle percentuali
riportate di seguito sulla retribuzione tabellare relativa al livello salariale nel quale egli sarà inquadrato al
termine del periodo di apprendistato al lordo delle ritenute previdenziali. |
| 2026-11-29 | claude-opus-5-5 (ai) | Arts. 59 (PDF p. 51) and 64 (p. 54) of the signed CCNL, OCR; the renewal of 2024 checked. | corrected | Art. 59 d): operai, holidays on a Sunday or the compensatory rest day paid 1/6 of the weekly hours; art. 64: impiegati, a 26th, 4 November included. Recorded as work_rules.sunday_holidays with by_category[operaio]. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:rest_day], bands[3:night_holiday], bands[4:sunday], bands[5:holiday_compensatory_rest], bands[6:day_shift], bands[7:night_shift].<br>hours_paid_apart: festività, night festività and rest day paid apart (art. 64), festivo with compensatory rest only the 10%.<br>Travel: 10.00 a day beyond 50 km and outside the municipality (art. 53), abroad not distinguished by the text; 10-day monthly cap declared as a limitation. |
| 2026-12-04 | claude-opus-5-5 (ai) | Minimi of the imprese artigiane from December 2024 against the signed tables of the renewal of 18 November 2024, read on the page image. | corrected | 32 minimi cited on the signed table (p. 2).<br>Corrected: 1A 2024-12-01: 2363.59 -> 2415.24; 1A 2025-07-01: 2426.83 -> 2478.48; 1A 2026-03-01: 2490.07 -> 2541.72; 1A 2026-11-01: 2546.29 -> 2597.94; 1B 2024-12-01: 2105.23 -> 2105.03 |
| 2026-12-05 | claude-opus-5-5 (ai) | The INPS rates of the artigianato employees against the INPS tables of 2007 and 2013 and circ. 70/2023. | corrected | The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). |
| 2026-12-07 | claude-opus-5-5 (ai) | The PMI tables, the category of level 1A, the absorption of the quadri allowance and the monthly cap of the trasferta. | corrected | The PMI table of the verbale (p. 3, read on the page image) was missing: now the levels' table of sub-sector 'pmi', micro non artigiane included.<br>Level 1A is the quadri (Art. 24, p. 19: 'Profili: quadri').<br>The quadri allowance of Art. 71 was paid whole whatever the superminimo: it now absorbs the absorbable superminimo up to half its amount.<br>The 10.00 a day of Art. 53 was paid past the tenth day of the month: now capped at ten. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of arts. 49, 63, 69, 70 and 70 bis of the consolidated text and the renewal of 18 November 2024. | corrected | The notice was not encoded; the ICT companies have their own impiegati table (art. 70 bis), now the ict subsector. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: artt. 27 and 71, PDF p. 28 and 71 (page images) of the coordinated text; art. 27 is the same in the text of 2018, p. 26 (page image). | corrected | Weekday overtime was 25%: art. 27 has 35%.<br>Night overtime was 50%: 45%.<br>Night overtime on a holiday had no rate and was refused: 65%.<br>50% on a holiday matches.<br>The quadri take art. 27 with a notice: art. 71 sends them to the company treatment. |
| 2026-12-25 | claude-opus-5-6 (ai) | Arts. 25, 26, 32, 43, 59, 60, 62, 64 and 65 of the signed text of 2018, read on the OCR and on the images of pp. 25, 26, 28, 51 and 52; the tables of the verbale of 25 November 2024, read on the images of pp. 2-3. | corrected | Ferie: 20 days (22 after five years) of an aggregator became the 180 hours of art. 32; they accrue, and what is left is paid at the end.<br>The 16 hours of permits and the four days for the abolished holidays were missing.<br>Operaio sick for up to six days: the first three days were paid, the text does not pay them.<br>The hour of the third shift is over 156, not 173.<br>The renewal increments in the minimo are measured on the table of 30 November 2024. |
| 2026-12-25 | claude-opus-5-6 (ai) | Arts. 30, 39, 44, 60, 62 b), 64 and 65 of the signed text of 2018, art. 30 of the renewal of 2022, arts. 62 and 69 of the renewal of 2024, read on the OCR and on the images of the pages. | corrected | Impiegati: the half pay from the seventh to the tenth month for over six years of service was missing.<br>The top-ups of the work injury and of the compulsory maternity leave were missing.<br>Operai lose the hours of an unpaid absence, not a twenty-sixth a day.<br>The supplementary, elastic and flexible hours were refused. |
| 2026-12-25 | claude-opus-5-6 (ai) | Arts. 9, 10, 17, 18, 24, 28, 36, 42, 45, 55, 58, 67 and 68 of the signed text of 2018, art. 46 of the renewal of 2024 and the agreement on the bilateral bodies of 17 December 2021, read on the OCR and on the images of the pages. | corrected | The contributions to EBNA, SAN.ARTI. and Fon.Te. and the pay owed in their place were missing.<br>The increments counted the months of training before 1 January 2025.<br>The passages from level 6 to 5 and from 5 to 5bis gave no notice.<br>The apprentice at 100% was paid more than the net pay of a qualified worker, and the last percentage held after the end of the training.<br>The pay owed in place of the two funds is pay of the month, out of the TFR: art. 17 n. 4 says so of the EBNA element, and art. 18 is read the same way. The superminimo is in the hour: the file did not say so and refused the overtime of a worker who has one. |
| 2026-12-25 | claude-opus-5-6 (ai) | Arts. 35 bis, 38 bis, 53, 63, 66 and 70 of the signed text of 2018 and the special rules on the ICT firms of the renewal of 2022, read on the OCR and on the images of the pages. | corrected | The fixed term of reinsertion of art. 38 bis was missing: its workers were paid at the level of the duties.<br>No artisan firm outside the ICT could state its notice, and a PMI of the ICT had no value for its table and its notice together. |
| 2026-12-25 | claude-opus-5-6 (ai) | Arts. 34, 44, 54, 61 and 62 of the signed text of 2018 and the clause on gender violence of the renewal of 2024, read on the OCR and on the images of the pages; art. 54 in the text of 2014 too; arts. 17 and 18 of the agreement on the bilateral bodies of 17 December 2021, read on the OCR. | corrected | The home workers were paid as the workers inside the firm: their tariffs, the least of them, the 22%, the 7.4% and the 3% were missing.<br>The average of the premiums of the shifts was in no institute.<br>The month at 30% the firm adds to the leave of a worker who suffered gender violence was missing. |
| 2026-12-25 | claude-opus-5-6 (ai) | The clauses on which the blind reading differs, and the articles no row cites, read on the images of the pages of the whole text signed on 18 November 2024 (arts. 18, 21, 25, 27, 36, 38 bis, 39, 45 bis, 49, 58, 60 and 67). | corrected | The hours an elastic clause ADDS to a part time were refused; they take the 10% of the supplementary work, ten hours of a level 4 115.00.<br>The overtime, the holiday and the night worked by who rotates, in the week of the third shift, were paid on 1/173: the event now states the week and the run pays them on 1/156 (arts. 25, 60 and 65). Ten hours of overtime by day at 1,846.51 a month: 144.09 before, 159.79 now.<br>An impiegato or a quadro injured at work in the probation had the three days of the law at 60% alone, 125.21: art. 21 gives them the top-up. From 2 to 31 March 2026 a level 4 has 208.68 for the three days and 352.49 beside INAIL, 561.17 in all. The amount is a reading: art. 21 names none.<br>In the month in which the 90 days of INPS end, the Saturdays inside the days of the firm were left out: from 1 to 30 October 2026, seven days of INPS and then the firm's, a level 4 had 1,530.32 taken off and 313.02 paid; now 1,669.44 and 354.76.<br>The levels and the allowance of the quadri are cited on the signed text, and no more on an aggregator.<br>The increments of the impiegati in service on 1 January 1979, twelve and not five, are not modelled: declared. |
| 2026-12-25 | gpt-6-sol (ai) | Every clause that moves money, in eleven blind packets of 104 questions (home work, pay, hours, absences, apprentices, their table of 2018, end of the employment, FSBA, the injury in the trial period, and two that set the possible readings side by side), read on the images of the pages alone (for FSBA the text of its regulation too), without our values and, in the two of choices, without saying which reading is ours. Signatures, names and stamps were cut away. The INPS rates of the apprentices were read by the same model on 24 December 2026 for another artisan CCNL, on circ. 108/2018 and 140/2012. The answers were compared with the file by claude-opus-5-6. | flagged | MATCH: the 64 minimi, eight levels at four dates in the two tables, each the one before plus the printed increase; the increments of 16.01 to 10.33, five of two years, from the month after; 1/173 and 1/156; the thirteenth, 1,538.76 for a hire on 16 March and 1,384.88 on the 17th at 1,846.51 a month; the cash allowance at 7% (126.60); the 51.65 of the quadri from 1 August 2026, less 25.82 at most for a superminimo; every percentage of the tables of the apprentices, that of 2018 included, and their five, four, three and two years; the net cap; the 10 euro of their increments.<br>MATCH: overtime at 35, 45, 50 and 65% (ten hours 144.09); the night at 40%, the holiday at 45% (eight hours of 1 May 123.81 beside the month), 60 and 10%; the shifts at 6% and 24%, eight hours of the third 22.73 on 1/156; the bank, ten hours for 14.04; the 10 and 20% of the flexible weeks; the 180 hours of ferie, the 16 of permits, the 32 of rests, 27 days and 26.67 hours on six days; the supplementary 10% and the 8% of the hours moved; ten days of travel allowance.<br>MATCH: the sickness of the operai (nothing for three days, the whole for ten, nothing after the 180th) and of the impiegati (six months, and half of it for four more past six years); twelve months of comporto in 21; the injury; the maternity on the net; the month at 30% of the minimo, 542.57; the 15 days of marriage leave; a holiday on a Sunday, 71.16 and 71.02; the illness in the notice.<br>MATCH: the notice of the operai, 50, 40, 30, 25 and 20 working days (2,561.63 at level 4, by the hour and not at the 26th), and of the impiegati in the three bands of service, also in the ICT, from the next 1st or 15th; the notice in the TFR; 5 twelfths on 15 June and 6 on 16 June; twenty days of ferie left 1,707.75; the first day of an increment after the path of art. 24, and at twenty years for an impiegato.<br>MATCH on the home workers, 1,000.00 by the tariffs: 220.00 at 22%, 74.00 at 7.4% without the 22% in its base (medium, two packets), 30.00 of expenses; the 30.00 and 25.00 of who pays no fund are owed to them too (medium). The least of 120 hours without the increments, 1,342.31 (medium), 28.17 less than with them, the reading the first packet leaned to.<br>MATCH on a reading that weighs against the worker, open in part: the training before 2025 matures no increment for who was in training then (high), and it is open for who was kept on before that day.<br>CORRECTED after the reading: ten hours ADDED to a part time by an elastic clause were refused. One packet gives them the 10% of the supplementary work (better grounded), another no premium (medium). The text does not settle it, and the file pays 115.00 at level 4 without increments, the reading for the worker.<br>ADOPTED: overtime in the week of the third shift of who rotates is on 1/156 (high), ten hours 159.79 at 1,846.51 a month. The file had 144.09, with a notice.<br>THE READER LEANS THE OTHER WAY, for the worker, at 1,846.51 a month. (1) 4 October 2026, a Sunday: 71.02 or 71.16 (medium); the file nothing, the lists of arts. 59 and 64 being closed. (2) The four rests of who is hired in the year: all four (medium); the file by twelfths, two for a hire on 1 July, 170.78 less. (3) The 25.00 of SAN.ARTI. whole at half time in one packet, 12.50 in another (medium); the file 12.50. (4) A home worker with no work in the month: 30.00 and 25.00 owed all the same (low); the file nothing, 68.75 with the 22% and the 3%. (5) The month at 30% on the days of leave alone when it stops and starts again (medium); the file runs on the calendar.<br>THE READER LEANS THE OTHER WAY, against the worker; the file keeps the reading for the worker. (1) The 90 days more of a certified disability for the operai alone (medium). (2) A closure gives four weeks also to who has a longer notice (high): 1,707.76 at level 4, the file 2,561.63. (3) The fixed term of art. 38 bis: a level 4 paid as a level 6 and then as a 5, without counting the 5bis; the file as a 5 and then a 5bis. (4) The halves of a term made longer are those of the new term (medium). (5) Overtime at night on a Saturday: 35% or 40%, no rate being printed; the file 45%, with a notice. (6) The premiums of the regular shifts in the ferie and the thirteenth alone, the two art. 34 names (high); the file has their average in the sickness, the injury, the maternity, the notice and a holiday on a Sunday too, 178.08 more in a whole month of sickness or maternity with eight third shifts a month.<br>THE READER LEANS THE OTHER WAY, with no side: the level of a term of 15 months goes up after seven months and a half (medium), the file after seven. A day of absence or of sickness of an impiegato at eight hours of 1/173 in one packet, 85.39, at a 26th in another (low), 71.02, as in the file.<br>OPEN for the reader and declared in the file: which of the three months of the violence leave is paid; the months of whole pay of a second illness of an impiegato; the rests and the ferie left at the end; the 80% of art. 37 on the element of the bilateral bodies (24.00) or beside it (30.00, the file).<br>FOUND and not modelled: the impiegati in service on 1 January 1979 reach twelve increments (art. 67). The INPS rates of the qualified workers and the agreement of 17 December 2021 were not asked.<br>The payslip of March 2026 at level 4 was computed by another payroll program from its own table: base salary, gross and TFR are the same to the cent, the other differences are in the validation packet.<br>FSBA: the same amounts, 8.14 and 2.71 on 1,808.56 up to fifteen employees, 13.56 and 4.52 above. Over fifteen the CCNL (p. 16) still writes 0.45% and 0.15%, 8.14 and 2.71: the reader finds the regulation of the fund (art. 3) better grounded, as the file does. It leaves open whether 'il semestre precedente' of the headcount is the calendar one.<br>OPEN, injury at work in the trial period: art. 21 (p. 19) binds the firm to 'l'integrazione economica' for operai and impiegati, with no amount and no duration. The reader finds the figures of art. 69 less grounded there, since they are of the impiegato 'non in prova'. The file takes them as the reading more favourable to the worker: 561.17 for 2 to 31 March 2026 against 125.21 of the law alone.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 33 to 28, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes, parameters.employer_funds, parameters.renewals, work_rules.study_permits, work_rules.union_dues). With them go 5 of the 16 ids of rechecks, whose list the entry no longer covers: 2026-11-14-ai-apprenticeship-percentages, 2026-11-14-ai-artigianato-apprentice-inps, 2026-12-25-ai-comunicazione-artigianato-leave-sickness-shift, 2026-12-25-ai-comunicazione-artigianato-funds-seniority-other, 2026-12-25-ai-comunicazione-artigianato-after-recheck. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: comunicazione blind packets (11 packets, 104 questions; blind); comunicazione rest (2 packets, 8 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. Added at 11:46: a blind reading of the points that were left out (packet leftovers-9, one question each). | corrected | work_rules.union_dues: 1% on 173 hours was read; the text says monthly and gives no number of months (the file: 12).<br>The second model contradicts these notes; read again on the page, the file is right: note 15: the nota a verbale of 15 July 2026 excludes arrears.<br>Names of earlier entries that the file no longer has, listed here under the current one: work_rules.sickness_rules (was work_rules.sickness_rules.comporto_windows).<br>Note 19: 12 months as 365 days is a reading. Note 6: the months of an apprenticeship before 2025 are left out of the increments alone; for the other rights art. 36 n. 16 counts them.<br>INPS RATES, read blind: the tables of 2007 (circ. 136/2007, p. 14) and of 2014 (circ. 194/2014, Tabella 4.1) give the same figures: worker 9.19, employer 26.93 for an operaio and 24.71 for an impiegato; Fondo di garanzia 0.20 (circ. 70/2023). The second model finds no table of the sector after 2014: the continuity to 2026 is our decision, not on a page. The words of the note were corrected, no value changed.<br>Note 22, read blind on the texts of 2018 and of 2024: in force until 31 December 2026 and after it until the renewal; the later pages are as cited. One measure differs, art. 62: 90 days more of comporto for a certified disability, which the note did not say and now says. Not compared by the second model, for gaps in the copy of 2018 or in the machine reading: arts. 32 and 71 beyond their first part, the levels of the table of art. 63. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1A` | Level 1A — senior manager / department head (+ function allowance EUR 51.65) | € 2,597.94 | 2026-11-01 |
| `1B` | Level 1B — intermediate manager / executive employee | € 2,264.27 | 2026-11-01 |
| `2` | Level 2 — technician / senior white-collar employee | € 2,124.16 | 2026-11-01 |
| `3` | Level 3 — highly specialised worker / white-collar employee | € 1,992.23 | 2026-11-01 |
| `4` | Level 4 — higher-grade specialised worker | € 1,848.56 | 2026-11-01 |
| `5bis` | Level 5 BIS — specialised worker (intermediate between 5 and 4) | € 1,690.94 | 2026-11-01 |
| `5` | Level 5 — qualified worker | € 1,616.72 | 2026-11-01 |
| `6` | Level 6 — common worker, assigned to routine duties | € 1,522.42 | 2026-11-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1A` | € 16.01 |
| `1B` | € 16.01 |
| `2` | € 14.20 |
| `3` | € 13.43 |
| `4` | € 12.65 |
| `5bis` | € 11.88 |
| `5` | € 11.36 |
| `6` | € 10.33 |

## Apprenticeship

**artigiane_gruppo_1** (type: `percentage`)  
Destination levels: `1A`, `1B`, `2`, `3`  
percentage: 1.00

**artigiane_gruppo_2** (type: `percentage`)  
Destination levels: `4`, `5bis`  
percentage: 1.00

**artigiane_gruppo_2_figure_3_anni** (type: `percentage`)  
Destination levels: `5bis`  
percentage: 0.90

**artigiane_gruppo_3** (type: `percentage`)  
Destination levels: `5`  
percentage: 1.00

**artigiane_gruppo_3_figure_2_anni** (type: `percentage`)  
Destination levels: `5`  
percentage: 0.95

**impiegati_amministrativi** (type: `percentage`)  
Destination levels: `1A`, `1B`, `2`, `3`, `4`, `5bis`, `5`  
percentage: 0.90

**pmi** (type: `percentage`)  
Destination levels: `1A`, `1B`, `2`, `3`, `4`, `5bis`, `5`  
percentage: 0.90

**pmi_figure_2_anni** (type: `percentage`)  
Destination levels: `5`  
percentage: 0.95

**artigiane_gruppo_1_previgente_2018** (type: `percentage`)  
Destination levels: `1A`, `1B`, `2`, `3`  
percentage: 1.00

**artigiane_gruppo_2_previgente_2018** (type: `percentage`)  
Destination levels: `4`, `5bis`  
percentage: 1.00

**artigiane_gruppo_2_figure_3_anni_previgente_2018** (type: `percentage`)  
Destination levels: `5bis`  
percentage: 0.90

**artigiane_gruppo_3_previgente_2018** (type: `percentage`)  
Destination levels: `5`  
percentage: 1.00

**artigiane_gruppo_3_figure_2_anni_previgente_2018** (type: `percentage`)  
Destination levels: `5`  
percentage: 0.95

**impiegati_amministrativi_previgente_2018** (type: `percentage`)  
Destination levels: `1A`, `1B`, `2`, `3`, `4`, `5bis`, `5`  
percentage: 0.90

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "comunicazione-artigianato-confartigianato/previgente_apprenticeship_rules · base_salary · impact unknown · resolved"
    APPRENTICESHIP COHORT: 'Le nuove percentuali retributive previste nell'art. 36 [...] trovano applicazione solo per i lavoratori assunti a far data dalla sottoscrizione dell'Accordo di rinnovo del 16 maggio 2022. Per tutti gli altri lavoratori continuano a trovare applicazione le previgenti percentuali retributive' (dichiarazione a verbale, renewal of 18 November 2024, p. 12). The tables before 16 May 2022 (art. 36 par. 7 of the CCNL 27 febbraio 2018, PDF p. 35) are the tracks named *_previgente_2018: the caller selects them with Apprentice.track for an apprentice hired before that day.

    **Applies when:** `base_salary` applies; contract type in apprentice; before 2027-05-16.

    **Remediation:** Resolved: previgente tables added as tracks on 2026-11-15; the caller chooses the track by hire date.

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

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL Area Comunicazione, testo coordinato sottoscritto il 18 novembre 2024 (scansione firmata, copia CNA) | associazione | 2024-11-18 | [↗](https://www.cna.it/wp-content/uploads/2025/10/CCNL-Area-Comunicazione.pdf) |
| Verbale integrativo CNEL 25 novembre 2024 (CCNL Area Comunicazione), tabelle retributive imprese artigiane, firmato | cnel | 2024-11-25 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/198585) |

??? note "Coverage notes"
    SALARY MODEL: the minimi of the verbale integrativo of 25 November 2024 (pp. 2-3, read on the page images) are one amount for each level, with no contingenza or EDR beside it.
    
    CNEL CODE: G016, archive of the CNEL, deposit 198585 (verbale integrativo of 25 November 2024).
    
    TRANCHE DATES: 1 December 2024, 1 July 2025, 1 March 2026 and 1 November 2026, the columns of the verbale integrativo of 25 November 2024, pp. 2-3.
    
    HOURLY DIVISOR: 173 for the week of 40 hours, 156 for that of 36: arts. 60 (operai, p. 52) and 65 (impiegati, p. 54), signed text of 27 February 2018 (sha256 0dd7c5250635b270cc064115d5288679d3cb1af6619f76c26a42ce9d91a13513).
    
    ADDITIONAL MONTHS: the thirteenth alone, arts. 61 (operai) and 66 (impiegati, p. 55), signed text of 27 February 2018 (sha256 0dd7c5250635b270cc064115d5288679d3cb1af6619f76c26a42ce9d91a13513).
    
    SENIORITY: an increment every two years, five at most, arts. 58 (operai) and 67 (impiegati), signed text of 27 February 2018 (sha256 0dd7c5250635b270cc064115d5288679d3cb1af6619f76c26a42ce9d91a13513): 1A and 1B 16.01, 2 14.20, 3 13.43, 4 12.65, 5bis 11.88, 5 11.36, 6 10.33.
    
    APPRENTICE SENIORITY (art. 36 n. 19, renewal of 18 November 2024, PDF p. 12): EUR 10.00 every two years, counted from 1 January 2025 for who was in training on that day, and the amounts of the level once kept on. The months of an apprenticeship before 2025 mature no increment (art. 36 n. 16 of 2018, p. 37): for a worker kept on and given as Permanent, state in SeniorityFact the service without them.
    
    LEVEL ORDERING: 6 (lowest) < 5 < 5bis < 4 < 3 < 2 < 1B < 1A (highest). Level 5bis has higher salary than level 5 — this is correct per the CCNL (5bis = specializzato BIS, above the basic specializzato).
    
    APPRENTICESHIP PERCENTAGES (Art. 36 c. 6-7, signed renewal of 18 November 2024, CNA, PDF pp. 7-9, read on the page images), on the retribuzione tabellare of the destination level: 1st group (levels 3, 2, 1B, 1A) and 2nd group (4, 5bis), 5 years, 60, 60, 70, 70, 85, 85, 90, 90, 100, 100% by semester; the 5bis figures of 3 years ('sbobinatura [...] con l'interpretazione dei contenuti, correzione bozze, battitura testi') 60, 60, 75, 75, 90, 90%; 3rd group (level 5), 4 years, 60, 60, 70, 70, 90, 90, 100, 100%; the level 5 figures of 2 years 60, 80, 85, 95%; impiegati amministrativi of every level, 3 years, 60, 60, 70, 70, 90, 90%. These are the tracks of the file; the PMI tracks are those of Parte II art. 3 (p. 20).
    
    INPS SECTOR OF THE EMPLOYER: the CCNL has a Parte I for the artisan firms and a Parte II for the PMI and the micro-imprese that are not artisan. An artisan firm is classified artigianato; the others by the activity they carry out (art. 49 L. 88/1989), industria (printing) or terziario (agencies, web, photography). The employer states EmployerProfile.inps_sector; until it does the run is computed on the rates of the artigianato and has a missing_fact blocker. The FSBA is charged to the artisan firms (solidarity_funds.sectors); its regulation can bind bodies and firms tied to them too, which the file does not tell apart.
    
    PMI NON ARTIGIANE: the verbale integrativo of 25 November 2024 (pp. 2-3) has a table of the 'Imprese artigiane' and one of the 'PMI', 7.00 higher at level 4 from November 2026. An employer that is not artisan states EmployerProfile.subsector 'pmi' ('pmi_ict' when it is an ICT firm) and is paid the PMI table (levels base_salary_by_subsector); the micro-imprese non artigiane, which the CCNL puts in the same Parte II ('alle micro-imprese non artigiane così come definite dalle normative vigenti'), take it too, the higher table (maintainer decision of 2026-12-07 (general criterion: worker-favourable reading)). An artisan firm states 'artigianato', or 'ict'; one stating no sub-sector pays the artisan table, with a notice.
    
    APPRENTICESHIP (art. 36 Parte I, art. 3 Parte II, renewal 18 November 2024): each row of the table is a track (artigiane groups 1-3 with their 'figure a 2/3 anni', impiegati amministrativi, PMI); the caller picks the track with Apprentice.track where a level has several. The training ends after the months of the track, and the worker kept on has the pay of the level from the next day. Art. 6-bis (renewal p. 8) prolongs it by a suspension with the right to the job, or for a crisis, of at least 30 calendar days, reached also by adding up suspensions of more than 15 days each, and a school title 'attinente' shortens it by a year for the levels the clause names (pp. 7-8): the caller then states Apprentice.training_ends_on. Level 6 is not apprenticeable.
    
    APPRENTICESHIP TRACKS: a destination level can have several rows (the group, the figures of 2 or 3 years, the impiegati amministrativi), and the caller names the one of the job with Apprentice.track. The impiegati addetti al centralino have two years (art. 36 point 6) and no row of their own in the table: the caller names impiegati_amministrativi and states Apprentice.training_ends_on; without the date the third year is paid at 90%, 158.17 a month less than a level 5 in March 2026.
    
    LEVEL CATEGORY: Art. 24 puts operai and impiegati on the same levels from level 2 down: the category is a fact of the worker the run reads from Employment.category. Level 1A ('Profili: quadri', p. 19) is the quadri (Level.category).
    
    FUNCTION ALLOWANCE (art. 71: 'al personale con qualifica di quadro sarà riconosciuta una indennità di funzione di euro 51,65'): the nota a verbale of 15 July 2026 (CNA, p. 2) reads it as 'distinto dai minimi contrattuali [...] non è pertanto ricompresa nell'importo indicato nelle tabelle retributive per il livello 1A', to be shown 'con voce autonoma e distinta' from 1 August 2026, and 'nulla è dovuto a titolo di arretrati o conguagli' for the earlier periods. The file pays it on level 1A from 1 August 2026, nothing before.
    
    Art. 71: the indennità di funzione of the quadri (51.65) absorbs the individual superminimo 'fino a concorrenza del 50% di tale importo': the absorbable individual elements (IndividualElement.absorbable) reduce it by at most 25.82, half rounded down to the cent so the absorption never passes the half (absorbed_share 0.5); an element not stated absorbable absorbs none.
    
    APPRENTICE INPS RATES (artigianato): 10% of L. 296/2006 art. 1 c. 773 plus the 1.61% NASpI and integrativo, 11.61% for the employer (3.11% and 4.61% in the first two years of a firm up to 9 employees) and 5.84% for the worker. The 0.91 reduction of the artisan employers does not apply to apprentices: 'sul contributo per gli apprendisti non trovano applicazione le riduzioni del cuneo contributivo di cui alle leggi n. 388/2000 e n. 266/2005' (INPS circ. 140/2012 par. 3.3, https://servizi2.inps.it/servizi/Bussola/VisualizzaDoc.aspx?sVirtualURL=/Circolari/Circolare%20numero%20140%20del%2014-12-2012.htm, sha256 67d04317e66825fdb2cf6aa0b3106e644d76461e3e6ec17cd456b307948701a7). The wage-integration contribution of the sector is the FSBA, paid outside INPS (F24, code EBNA), not part of the INPS employer rate.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 43 (parte I, text of 27 February 2018, not changed by the renewal of 18 November 2024), PDF p. 43, https://www.fistelcisl.it/wp-content/uploads/2020/09/CCNL-Area-Comunicazione.pdf, sha256 0dd7c5250635b270cc064115d5288679d3cb1af6619f76c26a42ce9d91a13513): 'L'obbligo di conservazione del posto cesserà per l'azienda ove nell'arco di 21 mesi si raggiungerà il limite predetto anche con più malattie.' Modelled as sickness_rules.comporto_windows; 12 months as 365 days, within the 21 months before the day.
    
    TRAVEL CAP (Art. 53, PDF p. 47): the 10.00 a day is due 'per un massimo di 10 giornate lavorative al mese': the run pays the first ten trasferta days of the month, in the order of its events, and none after (max_days_per_month).
    
    TERMINATION NOTICE: operai art. 63 in working days from the next Monday; impiegati art. 70 by level and service from the next 1st or 15th, the ICT companies art. 70 bis (EmployerProfile.subsector 'ict' or 'pmi_ict', against 'artigianato' or 'pmi'; asked for an impiegato alone); sickness and injury suspend the notice. Levels 2 to 6 hold operai and impiegati: Employment.category is asked. A closure gives the operai of 5 and 6 four weeks; a closure in bankruptcy, which art. 49 excludes, is not told apart. The apprentice's notice, which sickness does not suspend, is not distinguished.
    
    TEXT IN FORCE: the CCNL signed on 18 November 2024 was published whole, with the renewal inside, by CNA (sha256 68b590c4230eaae6abbb745dbcdfe1ecfd0560f7a05658fcabfca92744499700). The clauses cited here on the signed text of 27 February 2018 are printed there with the same measures, but for the 90 days more of comporto of a certified disability in art. 62: art. 32 p. 30, arts. 25-28 pp. 27-28, art. 39 pp. 45-46, arts. 41-46 pp. 53-57, arts. 53-55 pp. 58-61, arts. 58-64 pp. 62-66, arts. 65-71 pp. 66-71. It is in force until 31 December 2026 (art. 2, p. 7), and after it until the next renewal.
    
    INPS RATES: the employer and worker rates of the artigianato come from the INPS tables of 2007 (circ. 136/2007, allegato 2) and 2014 (circ. 194/2014, allegato 1, Tabella 4.1), with the Fondo di garanzia TFR at the 0.20% of circ. 70/2023. No INPS table of the sector later than 2014 was found: that the same rates hold in 2026 is a maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). The contributions of every run rest on them.
    

## Raw data

The contract file this page is generated from: [`agreement/comunicazione-artigianato-confartigianato.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/comunicazione-artigianato-confartigianato.json).

## Usage example

```python
--8<-- "docs/examples/agreement/comunicazione-artigianato-confartigianato/example.py"
```
