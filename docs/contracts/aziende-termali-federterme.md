# CCNL per i lavoratori dipendenti delle aziende termali

| | |
|---|---|
| **CNEL code** | `K461` |
| **Sector** | turismo termale |
| **Family** | `turismo` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-10-08 |
| **Workers (est.)** | — |
| **Ruleset version** | `2024.1` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Federterme — Federazione Italiana delle Industrie Termali, delle Acque Minerali e del Benessere Termale
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTuCS-UIL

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
| **Rule provenance** | 106 verified / 0 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-10-08 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2026-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | Values a primary-text verification found different from the printed tables (text layer). | corrected | 9 values corrected to the amounts printed on the cited pages. |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 9 values read identically by both readings and equal to the file. |
| 2026-11-10 | claude-opus-5-5 (ai) | Observatory levy and FONTUR thermal-sector health contribution against the signed agreement and official fund regulation. | confirmed | Monthly observatory shares and annual FONTUR shares verified; enrolment fee and payment timing remain unmodelled. |
| 2026-11-13 | claude-opus-5-5 (ai) | Art. 83.II of the signed text of 8 October 2024 (PDF p. 69, read on the page image by OCR). | corrected | The EDR is 10,32 'per 13 mensilità': months_per_year 13, so it is not paid in the 14th; the 10.33 limitation and note were stale (the amount was already 10.32). |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256, read from the OCR of the page where the PDF is scanned. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: travel.<br>Left out: bands[0:night]: quote skipped; bands[1:night]: quote skipped; bands[2:rest_day]: quote skipped; bands[3:rest_day]: quote skipped; bands[4:sunday]: quote skipped; bands[5:night_shift]: quote skipped; bands[6:day_shift]: quote skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:night], bands[2:rest_day], bands[3:rest_day], bands[4:sunday], bands[5:night_shift], bands[6:day_shift].<br>Left out: travel: kind expenses_only applied by hand. |
| 2026-11-28 | claude-opus-5-5 (ai) | Whether apprentices accrue seniority increments. | confirmed | Arts. 13 and 36 do not settle whether apprentices accrue the increments (a conditional reference only): apprentice_seniority declared an unsourced residual. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: the bundle already has a night band; bands[1:night]: the bundle already has a night band; bands[2:rest_day]: the bundle already has a rest_day band; bands[3:rest_day]: the bundle already has a rest_day band; bands[4:sunday]: the bundle already has a sunday band; bands[5:night_shift]: the bundle already has a night_shift band; bands[6:day_shift]: the bundle already has a day_shift band; travel: kind expenses_only applied by hand. |
| 2026-12-04 | claude-opus-5-5 (ai) | Overtime (art. 24) and the deduction of hours not worked (art. 35) of the CCNL 2024-2027, signed text read on the page images. | corrected | The file had no overtime band and no absence rule. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority. | corrected | The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount). |
| 2026-12-05 | claude-opus-5-5 (ai) | Readings the signed text leaves open, settled by the maintainer decisions of 2026-12-05: ebiterme_fontur_funds. | corrected | No EBITERME contribution beyond the 0.20% Osservatorio levy: the signed text fixes no separate amount; the 15 euro first-enrolment fee is an enrolment event outside the ordinary payslip (maintainer decision of 2026-12-05). |
| 2026-12-05 | claude-opus-5-5 (ai) | INPS sector of the employers of the CCNL against the INPS classification manual. | corrected | The stabilimenti termali (96.04.20) have CSC 11807 (industria) and 70708 (terziario) in the INPS manual (p. 283): the employer states its sector; terziario stays the default with a missing_fact blocker. |
| 2026-12-11 | claude-opus-5-5 (ai) | Workplace injury, art. 46 c. III-VI, PDF pp. 55-56. | confirmed | Read on the OCR of the scanned pages: integration to 100% of the net pay from the day after the injury, the day of the injury at full pay. |
| 2026-12-11 | claude-opus-5-5 (ai) | Sickness rules, OCR verification of art. 44 on scanned PDF pages 53-54. | confirmed | Verified 10-month rolling comporto, six-month integration and per-event waiting-day rates on the scan. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 42 notice, CCNL of 8 October 2024, PDF pp. 50-51. | confirmed | Read on the OCR of the pages: two bands by service up to and beyond five years for each level group, for a dismissal or a resignation, from the 15th or the end of each month. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 24 of the CCNL of 8 October 2024 (PDF p. 40), row 9 of the overtime table. | corrected | Row 9 (turnisti after the 8-hour night shift, 50%) was missing: a turnista's night overtime took row 6 (55% operai, 65% impiegati). |
| 2026-12-19 | claude-opus-5-5 (ai) | Arts. 10 VI and 37 IV-V of the CCNL of 8 October 2024 (PDF pp. 19, 47), the extra months in a parental leave. | corrected | The bundle accrued the quattordicesima in every parental leave; art. 37 V counts the parental leave for it only from 1 December 2027. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 77 of the CCNL 2024-2027 (PDF p. 67): the periodicity of the FONTUR shares, the fixed terms by request, the solidarity contribution. | corrected | Comma V hands the periodicity to the fund regulation: 120 and 24 EUR a year, the 10 and 2 of comma IV a month; confirmed.<br>Added the fixed terms over three months enrolled by request (comma VI), and the 10% INPS solidarity on the employer share of a health fund, which was missing. |
| 2026-12-22 | claude-opus-5-6 (ai) | The daily hour threshold of the overtime bands: which hours of the day it counts. | corrected | Art. 24 table (p. 40, read on the page), rows 2 and 3: 'Lavoro festivo' 50% / 65% and 'Lavoro straordinario festivo oltre le 8 ore' 65% / 90%. The count is of the hours worked on the rest day, not of the overtime ones: the bands say it (daily_count) and stay unresolved. |
| 2026-12-22 | claude-opus-5-6 (ai) | The hours worked in the day that place the daily overtime tier. | corrected | Art. 24 table (p. 40, read again on the page), rows 2 and 3: past 8 hours of lavoro festivo the overtime takes 65% / 90%. On the weekly rest day every hour worked is holiday work or overtime, so the count follows from the events of the date. C. X: the Sunday of a worker who rests on another day is not lavoro festivo. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 24, c. VIII and rows 6 and 9 of the table of maggiorazioni (PDF p. 40), read on the page image. | corrected | Row 9 (50%) is the overtime of the turnisti 'in aggiunta al lavoro notturno di 8 ore iniziato alle 22'; it applied to every night overtime of a turnista. The others are row 6: 55% operai, 65% impiegati. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 15, declaratorie of the levels and nota a verbale (PDF pp. 26-32), art. 24, table of maggiorazioni (p. 40), read on the page images; every other mention of the intermedi in the text (arts. 36 and 43, pp. 46 and 51). | corrected | Art. 15, nota a verbale: levels 3, 4 and 5 hold impiegati and operai; the file reserved them to operai, so an impiegato was refused and could not have the premiums of the impiegati of art. 24.<br>Art. 24, column 'Operai e Int.': an intermedio of level 2 was paid the premiums of the impiegati (65% instead of 50% on Sunday).<br>Open: the CCNL does not say which INPS category an intermedio has. Art. 36 (scatti of the staff of 1979) and art. 43 (TFR until 1987) have terms of their own for the intermedi, transitional and not modelled. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 36 norme transitorie (PDF p. 46), art. 30 III (p. 42), art. 10 I (p. 18), art. 43 norma transitoria (p. 51), read on the OCR of the pages: the staff in service in 1979, the patron saint's day in an absence, the TFR of 1983 to 1987. | corrected | A worker hired up to 1979 without his stated increments had the five of the table, with a final decision.<br>The patron saint's day in a sickness or a maternity leave was paid as any other day of it.<br>The TFR fractions of the operai and intermedi until 1987 are inside the fund the caller states (Employment.tfr_fund): no run accrues those years. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 15 (PDF pp. 31-32), art. 24 X and XII (pp. 40-41), art. 44 point 4 c. III (p. 54), art. 62 II (p. 61), read on the OCR of the pages: the quadri, the bases of the premiums, the sick pay of the contracts of up to four months, the cap of the fines. | corrected | Levels 1SA and 1SB were reserved to the impiegati and refused a quadro: the nota a verbale of art. 15 gives the declaratoria of the 1° Super to the qualification of quadro.<br>The premiums of art. 24 were measured on the whole monthly pay, the EDR of 10.32 included; the list of c. XII is closed and leaves it out. The hour of overtime itself keeps it.<br>The 10% of an ordinary Sunday was measured on the whole pay; c. X names paga base and contingenza alone.<br>A contract of up to four months had the 66% and 50% of the third and fourth event; c. III goes straight to letter d).<br>A fine was capped at the four hours of the law; art. 62 allows three. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 18 point 4 (PDF p. 33), art. 20 (pp. 35-36), arts. 31 and 32 (pp. 43-44), art. 35 II (p. 45), read on the OCR of the pages: the paid leave and the part-time hours. | corrected | The agreement had no leave rules: nothing accrued and nothing was paid at the end of the employment.<br>The supplementary and elastic hours of a part-time worker had no band and were refused.<br>Art. 18 4) II and III were read again on the image of the page: an absence without pay takes off its days, not the month. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 43 II (PDF p. 51), the elements of the TFR, read on the image of the page. | corrected | The EDR and the indemnity of the ferie were in the TFR, though the clause takes 'esclusivamente' the elements it lists.<br>The 6.5% of the continuous hours (art. 25), which the clause lists, was out of it. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 19 V (PDF p. 34), 23-bis (p. 39), 37 I (p. 47), 38 (pp. 47-48), 40 and 41 (pp. 49-50), 43 II (p. 51), 48 (p. 57), 49 (p. 58) and 69 V (p. 64), read on the OCR of the pages. | corrected | The hours of travel, the transfers, the bonus of the end of the season, the extra workers, the cash handling, the 45 hours of the discontinuous workers, the study permits and the union dues had no data.<br>The EDR inside the thirteenth was out of the TFR, though art. 43 II lists the thirteenth whole. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 1 E XIV and F (PDF pp. 14-15), 4 II b (p. 17), 10 and 10-bis (pp. 19-20), 11 (p. 20), 13 II (pp. 22-23), 14 (pp. 23-24), 15 (pp. 24-32), 30 IV and 32 (pp. 42-43), 33 (p. 44), 35 (p. 45), 36 and 37 (pp. 45-47), 38 and 39 (pp. 47-49), 42 (pp. 50-51), 44 4) (pp. 53-54), 46 III (p. 55), 47 (pp. 56-57), 50, 52 and 53 (pp. 58-59), 71 and 75 (pp. 65-66) and 82 (p. 69), each read to its end on the OCR of the pages. | corrected | The three months of leave art. 1 F VII adds for the victims of violence were not paid: the employer pays them after the 90 days of INPS.<br>Art. 13 II h, apprentices towards levels 3 and 4 super: 4 super is counted as a level, the reading in favour of the worker; the amounts of the other one are in the provenance of the two schemes.<br>Art. 38: the note said that no absence is taken off a part month; the absences without pay are.<br>Art. 10-bis VIII, care leave at 'lo stesso trattamento economico corrisposto in caso di assenza per malattia': read as a leave paid whole. The other reading applies the scale of the first three days of sickness (art. 44 4) II): from the fifth event of the year about 169 less at level 5.<br>Art. 52, own vehicle: the indemnity pays the use of a thing of the worker and is stated out of the 13th and the 14th; if it were pay received in fact (art. 37 I) each would be higher by its amount. The caller states it on the element.<br>Declared in the notes: arts. 16 III-IV, 31 V, 46 V, 48 note, 66 and 71 I, whose facts the caller states. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 35 V (PDF p. 45), 37 (p. 47), read to its end, and 62 II c (p. 61), read on the images of the pages. | corrected | The 13th and the 14th of a fixed term counted a fraction of a month over 15 days as a whole month and a shorter one as none: point III pays its days in twenty-sixths.<br>Art. 62 II c: the note said that an absence does not state its reason; it does. The limit of three days is the employer's to keep and is declared with its amount. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 13 II g and h, 15, 16, 23-bis, 24 X and XIII, 31, 33, 36, 42, 43, 44, 46, 50, 52, 59 and 77, read on the images of the pages after a second reading of the whole text by another model; Fontur regulation, arts. 3 and 4. | corrected | Art. 24 X: the Sunday of a worker who rests on another day is not lavoro festivo. Its overtime was paid as festivo, 50% or 65% and 65% or 90% over 8 hours, and is paid as day overtime, 40%; at night as night overtime.<br>Art. 24 X and XIII: whether the 10% of that Sunday adds to the night premium of ordinary hours is not settled by the text. Both are paid and the other reading is declared.<br>Art. 13 II h counts levels, and art. 15 I has seven levels and nine parameters: 4 super is a parameter of level 4. The apprentices for level 3 and for 4 super were paid one step too high.<br>Art. 24 XIII, row 7: the 100% of night overtime on a holiday is for the hours over 8; the first ones take the higher of the other rows.<br>Readings and limits of the text were missing from the notes and are written with their amounts.<br>A second blind reading by another model, without the data, moved no value. Its other readings of arts. 24 and 37 are declared with their amounts.<br>Fontur, regulation arts. 3 and 4: the contribution is suspended in a month wholly in an unpaid leave. It was charged to the employer, 10.00 and 1.00. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 44 points 3 I-II and 4 I (PDF p. 53): how the six months of the sickness top-up are counted. Art. 30 III (p. 42): the patron saint's day of the operaio, in an injury too, and on which pay it is measured. | corrected | Corrected: 'dal quarto giorno di malattia fino a sei mesi' was counted as 180 days; one unbroken sickness now counts the months of the calendar, 181 to 184 days.<br>Added: art. 30 III names "malattia od infortunio"; the patron saint's day was raised to the normal pay in a sickness and a maternity leave, not in an injury.<br>Corrected: the patron saint's day of a sickness was measured on the net pay; art. 30 III says "retribuzione normale", where arts. 44 and 46 say net.<br>Open: the text does not say how the days of a relapse add up to months; 180 days are kept and the other reading is in the notes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 82 (PDF p. 69) and the opening of the agreement (p. 2): the minimo before the renewal of 8 October 2024, against L. 199/2025 art. 1 c. 7 and Agenzia delle Entrate circ. 2/E of 24 February 2026, par. 1. | corrected | Added: the first column of art. 82 is the minimo before the renewal, signed 'Addì 8 ottobre 2024, in Roma' (p. 2). The increase inside the minimo was not measured: in 2026 a worker with an income of 33,000 or less in 2025 paid the ordinary tax on it and not the 5%.<br>Every tranche of that renewal counts, the one of October 2024 too: the circular taxes at 5% what is paid in 2026 'ancorché la loro erogazione sia iniziata precedentemente'. The tranches are the only increases of the minimo. The contingenza and the EDR do not change with it, and the seniority increments and the allowances stay out. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 77 III (p. 67) and the regulation of Fontur for the thermal sector, arts. 2 to 4: who owes the 15 euro of the enrolment, when, and whether twice. | corrected | The 15 euro were left out as an event outside the payslip. They are a cost of the employer and the run of the month of hiring charges them, with 1.50 of solidarity contribution; the pay of the worker does not change.<br>Art. 2 c. 5 of the regulation, 'all’atto della prima iscrizione': read as the first of the worker in the fund. A worker already enrolled by an earlier employer owes none; not stated, the fee is charged with a notice. |
| 2026-12-23 | claude-opus-5-6 (ai) | The payslip of March 2026 at level 3 against one PagheOpen 02.80.34 generated on fictitious data (reference case aziende-termali-federterme_3_2026_generated). No value of the file moves. | confirmed | The program computed tax, net and TFR by itself. Each differs from the engine by amounts that a clause or the Agenzia delle Entrate explains to the cent.<br>Equal, but no evidence, since they follow from the pay and the INPS rates typed into the program: gross 1697.94 and employee contributions 165.67. The 14 payments a year and the increase of the renewal, 142.19, were typed too: the program's own work deduction and its 5% tax rest on them.<br>The contingenza of 516.42 is also in the program's own table. Its minimo is older than the renewal of 2024.<br>It is not a real payslip: no published one was found for this CCNL.<br>Divergence (accepted_external_variance): Tax of March 2026, level 3: 28.77 in PagheOpen, 98.17 in the engine. Cause: 69.46: PagheOpen counts the increase taxed at 5% in the income presumed for the deductions, 21,452 and not 19,461, and so gives the further deduction in place of the somma esente. AdE circ. 2/E of 24 February 2026 (p. 7) leaves that income out. 0.06 the other way: 14 equal months, where art. 83 II (PDF p. 69) pays the EDR 'per 13 mensilità'.<br>Divergence (accepted_external_variance): Net pay of March 2026, level 3: 1503.50 in PagheOpen, 1499.15 in the engine. Cause: 2.74 is the same income in the deductions: 69.46 of tax less 66.72 of somma esente. 1.67 is the worker's 0.10% for the Osservatorio nazionale (art. 1 C, PDF p. 10), which the program does not hold; 0.06 the other way is the EDR in the tax.<br>Divergence (accepted_external_variance): TFR of March 2026, level 3: 117.28 in PagheOpen, 116.52 in the engine. Cause: The EDR, 10.32 / 13.5: the program counts it; art. 43 II (PDF p. 51) builds the base 'esclusivamente' from a list that does not name it. Both count the 16.00 of art. 77 VIII (PDF p. 68), which 'rientra nella retribuzione, di cui all'artt. 82 e 83'. |
| 2026-12-23 | gpt-6-sol (ai) | Recheck by a separate model in eight parts, each with its page images of the CCNL of 8 October 2024: readings; pay; other pay; hours; leave; insured absences; ends and rests; the laws. Each difference was then read on the page image by the process that keeps this file. It covers the values as they stood before 2026-12-23-ai-aziende-termali-federterme-recheck-corrections. | corrected | MATCH: the 45 minimi of art. 82, the contingenza and the EDR of art. 83, the seniority increments of art. 36, the 13th and 14th pay of art. 37 and their months. For 1° SA the reader wrote 65,62 for the last tranche; the page prints 65,63. The final minimo, 2.111,72, is the same.<br>Corrected after it: the 4° Super is a parameter of level 4, not a step of the apprenticeship; night overtime on a holiday takes 100% past 8 hours alone; the Sunday of who rests on another day is not a holiday.<br>Declared after it with the other reading and its amount: the EDR in the 14th pay and in the TFR, the half gap between levels 5 and 6, the notice.<br>The payslip of another program was not given to the reader. The two values that review names were read on the page: the fixed allowances and the number of monthly pays.<br>The file had no renewal when the reader saw it. It copied the first column of art. 82, the minimo before the renewal: the nine amounts are the ones added after it. This entry does not cover the rate of 5% nor the day of the signature: 2026-12-23-ai-aziende-termali-federterme-renewal-2024 came after it.<br>It pointed out the 15 euro of the first enrolment in Fontur, a cost of the employer. The file did not hold them: 2026-12-23-ai-termali-fontur-enrolment-fee added them after this entry, which does not cover them.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 42 to 38, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes, parameters.seniority_increments.frozen_cohort, work_rules.insured_absence.gender_violence, work_rules.time_supplements.hourly_base_provenance). With them go 5 of the 21 ids of rechecks, whose list the entry no longer covers: 2026-11-10-ai-terme-funds, 2026-12-23-ai-aziende-termali-federterme-legacy-and-patron-saint, 2026-12-23-ai-aziende-termali-federterme-premium-bases, 2026-12-23-ai-aziende-termali-federterme-monthly-pay-and-leaves, 2026-12-23-ai-aziende-termali-federterme-fixed-term-ratei. |
| 2026-12-23 | gpt-6-sol (ai) | Second recheck by a separate model in four parts: hours; the ratei of a fixed term; the health fund; apprentices. It covers the values corrected after the first recheck. | flagged | MATCH: the overtime and supplement bands, their hourly base, the levels of the apprentices, the health fund and the ratei of a fixed term. No value changes.<br>Not taken: the reader puts the EDR in the base of the premiums, 0.24 more for ten hours at 40%. Art. 24 XII (PDF p. 41) lists the elements of that base and does not name it.<br>Declared after it with the other reading and its amount: night overtime on a holiday that is not the rest day, the ratei of a fixed term by whole months, the days counted over 26, the 16.00 of a month wholly without pay for a firm that never joined the fund.<br>In the sickness rules, the notice, the elements of the TFR and the hourly pay the corrections changed notes alone. The reader did not read those articles again; their values were read in the first recheck.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 11 to 9, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes, work_rules.time_supplements.hourly_base_provenance). With them go 2 of the 2 ids of rechecks, whose list the entry no longer covers: 2026-12-23-ai-aziende-termali-federterme-recheck-corrections, 2026-12-23-ai-aziende-termali-federterme-fixed-term-ratei. |
| 2026-12-23 | gpt-6-sol (ai) | Third recheck by a separate model in two parts: arts. 44 points 3 and 4 with the nota a verbale (PDF pp. 53-54), and art. 30 III beside arts. 44 and 46 (pp. 42, 53, 55, 56). It answered open questions on the page images and had neither the file nor our answer. | confirmed | MATCH: the top-up is written in months; from 9 January 2026 it ends on 8 July, from 31 March on 30 September.<br>MATCH: art. 30 III names sickness, injury, pregnancy and puerperium, and the operaio alone.<br>The reader holds the gross for the stronger reading of 'retribuzione normale', since arts. 44 and 46 say net, and adds that the text does not settle it. The net reading is declared with its amounts.<br>Not certain in the text, declared: how a relapse adds up to months, and the pay of the days past the 180 of INPS.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 4 to 3, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes). With them go 1 of the 1 ids of rechecks, whose list the entry no longer covers: 2026-12-23-ai-aziende-termali-federterme-six-months-and-injury-holiday. |
| 2026-12-23 | gpt-6-sol (ai) | Recheck by a separate model of the first-enrolment fee of Fontur: it read art. 77 on the page images and the regulation of the fund, and gave its own reading without being told ours. | confirmed | MATCH: 15 euro, the employer's alone, from 1 January 2025, once for each worker at the first enrolment in the fund; part time and apprentices alike; beside the ordinary contribution, not in its place.<br>MATCH: a worker enrolled by an earlier employer owes none again. No text says it in so many words: the other reading, a fee at each new enrolment, is declared in the entry.<br>Noted: the enrolment may fall in the month after the hiring. The run of the month of hiring has the fee: declared.<br>Noted: a fixed term longer than three months may be enrolled at the worker's written request, with the same fee. |
| 2026-12-23 | gpt-6-sol (ai) | Fourth recheck by a separate model in two parts. First, the page of the date, arts. 82 and 83 (PDF p. 69) and art. 84 (p. 70). Then the line of the date and pp. 69-70 with L. 199/2025 art. 1 cc. 7-11 and Agenzia delle Entrate circ. 2/E of 24 February 2026, par. 1: which increases bear the 5% in 2026, from which minimo, and how much for levels 5, 3 and 1. It had neither the file nor our answer. | confirmed | MATCH: signed on 8 October 2024, in force from 1 October 2024; the nine minimi of the first column of art. 82 are the ones before the renewal. Every tranche from October 2024 counts in the pay of 2026, as in the example of the circular.<br>MATCH, the increase the engine taxes: March 115.78, 142.19 and 207.19 at levels 5, 3 and 1; July 146.95, 180.47 and 262.97; December 178.13, 218.75 and 318.75. The 13th and the 14th count; the seniority increments, the contingenza, the EDR, the overtime and the TFR do not.<br>December at level 5: the tranches as printed add up to 178.12 and the table prints 178.13. The file and the engine take 178.13, the final minimo less the old one, 1.002,82 - 824,69.<br>For 1° SA the first part wrote 65,62 for the last tranche; the page prints 65,63.<br>Declared after it, with its amount: the circular does not name the holidays taken. The text gives no rule of its own for part time and apprentices: the reader taxes the increase each is paid, as the engine does.<br>DIFFERENCE, closed in the engine by #2947 and not in this file: the circular counts an absence with the job kept 'per la sola parte integrata dal datore di lavoro'; the engine taxed the increase of the whole month in a sickness, a maternity leave or an unpaid absence too. It now taxes the part inside the pay the employer bears. How the increase is spread in a top-up is our reading, declared in docs/engine/substitute-tax-regimes.md. |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the cash allowance belongs to a common job of the level. | corrected | Art. 49 (p. 58): the impiegato 'la cui normale mansione consiste nel maneggio di denaro'. The job lists (pp. 26-29) name no cashier and no job that takes money, at any level.<br>At the levels 5, 4, 4S, 3, 2, 1 a run without the roles has a notice in place of a block. No amount changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 43 II read again on the image of PDF p. 51: the rests of art. 18 and the days of art. 32 paid at the end in the base of the TFR. | corrected | The rests and the abolished festivities left at the end were in the base of the TFR, which the clause closes to the elements it lists, while the ferie were already out. |
| 2026-12-24 | gpt-6-sol (ai) | Recheck by a separate model of art. 43 II on the image of the clause (PDF p. 51): which sums enter the pay of the TFR, the ferie, the rests and the abolished festivities paid at the end among them. It had neither the file nor our answer. | confirmed | MATCH: the ferie, the rests and the days of the abolished festivities paid at the end are out, since the list is closed by 'esclusivamente' and names none of them.<br>Noted: a company agreement may expressly count one of them, the last element of the list. The strongest argument for the opposite reading is that they are matured pay and not occasional, which art. 2120 of the civil code would count without the clause. |
| 2026-12-24 | claude-opus-5-6 (ai) | Whether the renewal raised or created an element of the pay outside the minimo, for the 5% of L. 199/2025 art. 1 c. 7, against circ. 2/E/2026 par. 1. | corrected | The increase that the renewal of the minimo brings to MANEGGIO_DENARO, a percentage of it, was left under the ordinary IRPEF; it is taxed at 5% with the minimo. |
| 2026-12-24 | gpt-6-sol (ai) | The circular on the 5% and the clause of the allowance, on the page images alone, without the data nor our reasoning. | flagged | The page confirms the base and the rate: 7% of the minimo and of the contingenza (art. 49), which art. 83 leaves at its amounts of November 1991.<br>OPEN: the circular does not name an allowance measured on the minimo. For the 5%: the allowance rises with the minimo, it is monthly pay, and it is not on the list of what is excluded. Against: the circular speaks of increases 'previsti dai rinnovi contrattuali interessati', and the renewal does not state this one. The reader calls the 5% on the share of the renewal plausible and not certain. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 24 XII and 41 III on the pages of the signed text: the month of pay of a transfer. | corrected | The month of pay of a transfer left out the superminimo of the worker, which art. 24 XII counts in the monthly pay. |
| 2026-12-24 | gpt-6-sol (ai) | Recheck by a separate model of arts. 24 XII, 35 and 41 III on the images of the pages (PDF pp. 41, 45 and 49): which elements make the month of pay of a transfer. It had neither the file nor our answer. | confirmed | MATCH: minimo, contingenza, scatti and superminimo are in, the refund of the travel costs is out.<br>Noted: art. 41 III does not list the elements; the list of art. 24 XII is given for the premiums of the overtime, which is the strongest argument against. |
| 2026-12-24 | gpt-6-sol (ai) | The jobs that handle money at each level, on the text of the pages alone, without the data nor our reading. | confirmed | MATCH: none at the levels 1 to 5. The jobs of invoicing, of the bar and of the reception do not say that the worker takes money.<br>Level 6 was not among the pages: it has no such mark in the file. |
| 2026-12-24 | claude-opus-5-6 (ai) | The unpaid absence of a part-timer, arts. 20 and 35 (PDF pp. 35-37 and 45-46), on the page images. | confirmed | The quotes of art. 35 (p. 45) and art. 20 (p. 36) are those of the page images. No amount changes: the deduction of a part-timer, by the hour, is now declared as our reading with those of the other ones. |
| 2026-12-24 | gpt-6-sol (ai) | The unpaid absence of a full-timer and of a part-timer, arts. 20 and 35 (PDF pp. 35-37 and 45-46), on the page images with open questions, without this file nor its answers. | flagged | Confirmed: art. 35 lett. b) deducts each normal hour not worked at the monthly pay over 173.33 and prints no divisor for a whole day of absence.<br>OPEN: art. 20 proportions the treatment of a part-timer and does not say which monthly pay art. 35 divides for him, his own or an hourly basis consistent with the proportion. The file takes the full-time pay and declares the other.<br>OPEN: the 1/26 the page prints for a holiday on a Sunday could be read for a day of absence too. The file keeps the hours, which the clause on absences names, and declares the amount. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 37 cc. I-II - 13a e 14a mensilità, p. 47 (page image). | corrected | The clause names the payment and not the twelve months: July to June is our reading, the one the run of June already computed. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the OCR text of p. 47 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | flagged | AMBIGUOUS: the words name the payment with the June pay and no twelve months. Its own reading is July to June, with low confidence; the calendar year is also possible. The file declares July to June.<br>On July to June, July 2026 does not count and a payment in the July payslip changes nothing.<br>Not settled by the page it was shown: the day of the pay the quattordicesima is computed on. |
| 2026-12-25 | claude-opus-5-6 (ai) | The element a firm that omits the health fund owes, art. 77 VIII (PDF p. 68, page image), and the pays it enters, arts. 24 XII, 35, 37, 82 and 83. | corrected | The 16.00 a month was paid as a sum apart: the overtime, the notice and the sickness did not hold it. It is now pay of the month: ten hours of daytime overtime are 1.29 more. The 13th and the 14th stay 16.00. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed, art. 77 VIII (p. 68): the 16.00 are pay, in the hour of overtime, in the 13th and the 14th once, in the ferie, the notice and the sickness.<br>OPEN, art. 24 XII (p. 41): the reader finds better grounded that the 40% leaves them out, as the list does not name them, 131.23 for ten hours; the file takes the reading more favourable to the worker, 131.60, and says so.<br>OPEN, art. 43 II (p. 51): the list of the TFR does not name them; the reader would count those of the 13th and the 14th alone. The file counts the fourteen, as before, and says so. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: terme-recheck and its rounds 2 to 5 (16 packets, 111 questions; questions first); terme part of a month, whole schedule, fourteenth, Fontur fee, renewal allowances (6 packets, 21 questions; blind); terme single clauses (4 packets; blind). Blind: the pages and the questions, without our values. Questions first: the answers were written before the values of the file were opened. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. | corrected | work_rules.insured_absence.gender_violence, not settled: the three more months at the whole indemnity were read; who pays them is not on the pages (the file: the employer, 90 days).<br>Readings that the second model contradicts and the file keeps, declared; open: note 23: art. 16 II says the maximum of the higher level; the file takes level 4 and not 4 super (declared): 33.00 a month less.<br>The second model contradicts these notes; read again on the page, the file is right: note 0: eight hours on five days is the default of the program, not a rule claimed for the text; note 15: the caller states the increments earned; a residual fraction of 1979 is in that fact; note 18: the text says 'non in prova'; the note declares it and follows D.Lgs. 66/2003 art. 10.<br>Words corrected on 26 December 2026, no value changed: note 25: lodging, p. 58: only impiegati, no public transport, over 5 km, 'adeguato indennizzo'; not 'da concordarsi'. The amount stays the caller's; work_rules.time_supplements.hourly_base_provenance: note incomplete: the clause names the superminimo and a third element too.<br>Every note was read: a reading of ours counts as read when the second model had the clause and said whether its words allow it.<br>Note 26: the 26.72 and 6.43 of its example are sums of ours, on no page.<br>work_rules.time_supplements.hourly_base_provenance: the second model finds that art. 24 c. XII defines the base of the percentages and not every item of the plain hour, as the file says; that the EDR is a 'terzo elemento' it finds not established. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1SA` | Primo livello super A — quadri e impiegati direttivi di massima specializzazione | € 2,111.72 | 2026-12-01 |
| `1SB` | Primo livello super B — quadri e impiegati direttivi di alta specializzazione | € 1,979.64 | 2026-12-01 |
| `1` | Impiegati di ordine superiore e lavoratori con mansioni direttive | € 1,794.86 | 2026-12-01 |
| `2` | Impiegati di concetto e lavoratori con mansioni di concetto | € 1,469.32 | 2026-12-01 |
| `3` | Lavoratori con mansioni qualificate che richiedono adeguata preparazione tecnico-pratica | € 1,231.76 | 2026-12-01 |
| `4S` | 4° livello, parametro superiore: massofisioterapia, con il diploma del corso biennale (profilo tassativo) | € 1,161.39 | 2026-12-01 |
| `4` | Lavoratori specializzati con specifiche capacità tecniche e pratiche | € 1,126.20 | 2026-12-01 |
| `5` | Lavoratori adibiti a mansioni che richiedono normale pratica e conoscenze | € 1,002.82 | 2026-12-01 |
| `6` | Lavoratori con mansioni che richiedono attitudini e conoscenze conseguibili con breve tirocinio | € 879.97 | 2026-12-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1SA` | € 18.07 |
| `1SB` | € 18.07 |
| `1` | € 16.01 |
| `2` | € 13.68 |
| `3` | € 12.13 |
| `4S` | € 11.62 |
| `4` | € 11.62 |
| `5` | € 11.36 |
| `6` | € 10.58 |

## Apprenticeship

**L5-terme-18m** (type: `under_classification`)  
Destination levels: `5`  
under-level: `1`

**L4-terme-24m** (type: `under_classification`)  
Destination levels: `4`  
under-level: `1`

**L4S-terme-24m** (type: `under_classification`)  
Destination levels: `4S`  
under-level: `2`

**L3-terme-36m** (type: `under_classification`)  
Destination levels: `3`  
under-level: `2`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "apprenticeship_midpoint_allowances · base_salary · impact yes · resolved"
    A midpoint_to_destination period pays the mean of the whole monthly pay of the pay level and the destination level: base salary and every active fixed allowance (an allowance of one level counts as zero on the other); the base takes the rest of the rounded mean of the totals. A CCNL whose text leaves the averaged components open carries its own limitation <ccnl_id>/apprenticeship_midpoint_components, recorded on the midpoint path.

    **Applies when:** `base_salary` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: CCNLs whose midpoint components are unsourced are tracked by their own apprenticeship_midpoint_components limitation.

!!! note "apprentice_seniority_simplified · seniority · impact unknown · resolved"
    Apprentices accrue only the CCNL apprentice-specific seniority increment, paid in full: the apprenticeship percentage no longer reduces it a second time. A CCNL that declares no apprentice amount pays none and carries its own open limitation <ccnl_id>/apprentice_seniority, recorded when the level pays matured increments.

    **Applies when:** `seniority` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the remaining CCNLs are tracked by their own apprentice_seniority limitation.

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
    SIMPLIFICATION: Apprendistato livelli 1SA, 1SB, 1, 2 non modellati — Art. 13 non specifica durata né trattamento economico per questi livelli.

!!! note ""
    The file starts on 1 October 2024, the first date of the pay tables (PDF p. 69): the pay of the months before is not in it.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://ce-mu.it/rapportolavoro/contratti/cms_magazine/uploads/AziendeTermali_CCNL_2024_2027_08102024.pdf | altro | 2024-10-08 | [↗](https://ce-mu.it/rapportolavoro/contratti/cms_magazine/uploads/AziendeTermali_CCNL_2024_2027_08102024.pdf) |
| https://www.filcams.cgil.it/page/aziende_termali | tabella_retributiva | 2024-10-08 | [↗](https://www.filcams.cgil.it/page/aziende_termali) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=91 | tabella_retributiva | — | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=91) |

??? note "Coverage notes"
    Sickness, art. 44: On request, permanent employees hospitalised or requiring treatment for tuberculosis, or with oncological or cardiovascular illness, AIDS or vital-organ transplants, retain the job for an additional 120 days after comporto without any pay. The conditional unpaid retention extension is not modelled; no employer pay is inferred for it. The six months of the top-up are those of the calendar for one unbroken sickness: from 9 January 2026 it lasts to Wednesday 8 July, day 181. Two other readings leave out the first day, to 9 July, or count from the fourth, to 11 July: one or two working days more, 69.01 or 138.03 gross at level 5. On the days past the 180 INPS pays in a year the employer pays the whole day, 69.01 gross at level 5; the other reading pays nothing, the clause being a top-up of an indemnity that has ended. Where a relapse continues an earlier sickness the text does not say how the days add up to months: 180 days, the usual count; the other reading, a day more for each month of 31, is worth one to four days. The ten months of comporto, which the clause sums over two years, are 300 days: past them only the pay of a national holiday of an operaio can change. Job kept by a fixed term (nota a verbale I and II, PDF p. 54): half the length of the contract, four months at most, in the calendar year; seasonal staff injured at work (art. 46, chiarimento a verbale, p. 56): four months. They are limits on the job and the text does not stop the pay there: the run pays on while the contract lasts and does not report them; the other reading stops the pay at the limit, 1,464.11 a month at level 5 (March 2026). The advance of the INPS and INAIL indemnities is subject to agreements with them (allegato, II and III, p. 55): the engine advances them. On six working days a week the sick days are counted Monday to Friday at 8 hours: the whole week is the same 40 hours, a single day is 67.58 and not 56.31 at level 5, which shows only where it is not paid in full.
    
    Salary model: SPLIT. Paga base (minimo tabellare) is a time series with 5 tranches (Oct 2024, Jun 2025, Dec 2025, Jun 2026, Dec 2026). Contingenza and EDR are frozen fixed_allowances. Source: AziendeTermali_CCNL_2024_2027 PDF Art. 82 (minimi tabellari) and Art. 83 (contingenza). Cross-verified with filcams.cgil.it/page/aziende_termali and kitech CodiceCateg=91.
    
    hourly_divisor: 173.33 — confirmed from PDF Art. 35 (Modalità di corresponsione della retribuzione): 'il minimo di paga base oraria moltiplicato per 173,33' and 'dividendo per 173,33 la retribuzione mensile'. Also confirmed in Art. 37 (13a e 14a mensilità): 'una 13a mensilità pari alla retribuzione mensile di fatto percepita (173,33 ore)'. Source: CCNL PDF pages 45 and 47.
    
    additional_months: 14 — Art. 37 explicitly states 13a (Natale) and 14a mensilità (giugno). Confirmed also from Art. 77 VIII which references '14 mensilità'. Source: CCNL PDF Art. 37, page 47.
    
    Seniority: 5 scatti biennali (cadence_months=24, maximum_count=5). Amounts from Art. 36 CCNL PDF page 46: 1SA/1SB=18.07, 1=16.01, 2=13.68, 3=12.13, 4S/4=11.62, 5=11.36, 6=10.58 EUR. PDF confirmed directly from scanned image. Art. 36, 2) and 3) (p. 46): on a change of level the increments matured stay at their amount and the next ones are of the new level, up to the maximum amount of that level, what was matured before included; the part of the two years run counts. The caller states them in SeniorityFact.earned and promotion.
    
    Contingenza values from Art. 83 CCNL PDF page 69 (frozen since November 1991 per Protocol 31/07/1992): 1SA=531.96, 1SB=531.38, 1=528.99, 2=521.47, 3=516.42, 4S=515.01, 4=514.86, 5=513.32, 6=510.89.
    
    EDR: 10,32 EUR al mese per 13 mensilità, tutti i livelli (art. 83.II, testo firmato 8/10/2024 p. 69: 'euro 10,32 mensili per 13 mensilità'); non entra nella quattordicesima. Le tabelle commerciali con 10,33 non prevalgono sul testo firmato. L'altra lettura (art. 37 I, 'retribuzione mensile di fatto', p. 47) lo mette nella quattordicesima: 10,32 euro in più l'anno.
    
    Apprenticeship: apprendistato professionalizzante (Art. 13), under-classification model. Three tracks: L5 (18 months, first half at L6, second half at midpoint L6-L5); L4 and L4S (24 months, first half at level 6, second half at level 5); L3 (36 months, first half at level 5, second half at level 4): 4 super is a parameter of level 4 and not a level of the count (art. 15 I). Higher levels (1SA, 1SB, 1, 2) have no duration specified in Art. 13 and are not modelled. Art. 13 lett. g (CCNL 2024-2027 PDF, p. 22): for the second half the pay of level 6 is 'maggiorato di un importo pari al 50% del differenziale previsto tra il 5° e il 6° livello': the engine pays the mean of the whole monthly pay (minimo, contingenza, EDR) of the two levels.
    
    TRATTAMENTO INTEGRATIVO SPECIALE (L. 199/2025 art. 1 cc. 18-21): for the work of 1 January - 30 September 2026 of a worker who asked for it (PriorYearTaxFacts.special_supplement_requested) with 2025 employment income up to 40,000 EUR, in an employer of food service, tourism or thermal establishments (EmployerProfile.activity), the engine pays 15% of the gross pay of the night hours and of the holiday overtime (AdE circ. 26/E/2023 par. 2: 'calcolata sulla retribuzione lorda'), outside income, as a credit the employer recovers in F24 (capability special_supplement).
    
    CATEGORIES (art. 15, nota a verbale, PDF pp. 31-32): the first paragraph of the declaratoria of levels 3, 4 and 5 is of impiegati, the third of level 3 and the second of levels 4 and 5 of operai, so Employment.category states the worker's, as the letter of hire does (point II). 4S and 6 are operai only. 1SA and 1SB are of the quadri only (point I a), who have the rules of the impiegati (art. 15, Quadri, II). The second paragraph of levels 2 and 3 is of intermedi: Employment.roles 'intermedio' gives them the premiums of the operai (art. 24, column 'Operai e Int.'), whatever their category, and work of those kinds at levels 2 and 3 is refused while Employment.roles is not stated (an empty set for none). The CCNL does not say which INPS rules apply to an intermedio: level 2 is kept as impiegato, so the engine uses the INPS rate and sickness rules of the impiegati for him; at level 3 the caller states the category.
    
    DUTIES, RECALLS, INJURIES AND PERMITS THE CALLER JUDGES (PDF pp. 32, 43, 48, 56, 58, 65). Art. 16 III-IV: the duties of a higher level become the level after three months (levels 1 and 2) or a month and a half (the others), unless they replace an absent worker; periods not continuous add up within twelve months for the passage to level 1 and within six for the others, level 2 included; the quadri pass after six months without a break (art. 15 V): the days are paid at the higher level all along, and the caller states the new level when the passage falls; a passage left out costs 117.27 a month from level 5 to 4 (March 2026). Art. 31 V: who is called back from the ferie has the treatment of the trasferta, stated as a TravelAllowanceEvent (the clause says art. 38; the trasferte are art. 40). Art. 46 V: no pay for an injury the insurer does not admit: the caller states an unpaid absence, not a WorkInjuryEvent, which would pay 368.28 net more for 9 to 20 March 2026 at level 5. Art. 48, note: the study permits are of the fixed terms of more than six months too, not of the shorter ones, whose hours are an unpaid absence (8.45 an hour at level 5): the engine does not check the term. Art. 71 I: the hours of the delegations that negotiate in the province are paid with the month, so no event is due; they are of the pool of the company, an hour a year for each employee and 10% more (VII and note, 'di cui ai precedenti commi'), which the engine does not count. Art. 16 II (p. 32) sets the difference from 'quella massima del predetto livello superiore': towards level 4 the minimo of level 4 is taken, as 4 super is of one closed profile; the reading that takes the higher parameter gives 33.00 more a month (March 2026). Art. 15, II (p. 31): a doctor stays in level 2 for two years at most, then he is of level 1. Art. 15, level 5, note 1 (p. 29): 15 months in the duties of the bagnino at level 6 lead to level 5. The caller states the new level.
    
    LOANS (art. 66, PDF p. 63): the employer takes a loan back 'con ritenute per ogni periodo di paga normalmente corrispondenti al 10% del prestito stesso', in the ways the parties agree. The caller states it as a PersonalWithholding of kind employer_advance with its installment: 100.00 a month for a loan of 1,000.00. The engine does not compare the installment with the 10%, the usual measure and not a limit.
    
    FIVE PER CENT ON THE RENEWAL (L. 199/2025 art. 1 c. 7; Agenzia delle Entrate circ. 2/E of 24 February 2026, par. 1). The circular does not name the holidays taken. OUR READING: the pay of the ferie is the ordinary pay of the month, 'retribuzione diretta', and its share of the increase bears the 5%. In the other reading it bears the ordinary IRPEF: for a week of ferie in March 2026, level 5, 26.72 of increase and about 6.43 less net.
    
    INPS SECTOR OF THE EMPLOYER: INPS classifies an employer by the activity it carries out (art. 49 L. 88/1989), not by the CCNL it applies. The Manuale di classificazione dei datori di lavoro of 2021 (annex 1 to INPS message 2185/2021, PDF p. 283) gives the stabilimenti termali (ATECO 2007 96.04.20) both CSC 11807 (industria, 'Societa' sportive, idrotermali', p. 36) and CSC 70708 (terziario); INPS circ. 67/2022 annex 1 (p. 3) lists the same two codes, and an albergo termale whose main activity is lodging is 55.10.00, CSC 70501 (terziario, p. 207). meta.inps_sectors lists terziario and industria and EmployerProfile.inps_sector chooses; without it the run reads the terziario and has a missing_fact inps_sector blocker.
    
    BILATERAL FUNDS (art. 1 declaration, PDF p. 10; art. 77, PDF pp. 67-68): the Osservatorio levy of 0.20% of paga base and contingenza (0.10% worker, 0.10% employer) and the health contribution of 10 euro employer and 2 euro worker are accrued. The engine accrues no contribution to EBITERME beyond the 0.20% of the Osservatorio: the signed text read sets no other amount (maintainer decision of 2026-12-05). The 10 and 2 euro are a month's share: the fund takes 144 euro a year in advance. The 15 euro of art. 77 III are owed 'all'atto dell'iscrizione': a cost of the employer in the month of hiring, a reading, for a worker no earlier employer enrolled in the fund.
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own. They accrue those of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    
    SENIORITY OF THE STAFF OF 1979 (art. 36, norme transitorie A to C, PDF p. 46): the workers in service on 31 December 1979 "manterranno in cifra gli importi degli scatti già maturati" and go on to a total of 13 increments (impiegati), 10 (intermedi) or 6 (operai, within the maximum amount of the level). The frozen amounts are on the payslip only. Thirteen biennia from 1980 end in 2006, so every such worker has all of his increments: SeniorityFact.earned states them and is paid whole; without it the run is incomplete (frozen_increments_unknown), as the five increments of the table are not his. A quadro of today was an impiegato, an intermedio or an operaio on that day (the qualification comes from L. 190/1985), so the clause holds for him.
    
    NIGHT OVERTIME AFTER 06:00 (art. 24 VIII, PDF p. 40): "Nel caso in cui l’operaio che effettua il lavoro notturno (dalle 22 alle 6) prosegua la prestazione in orario straordinario, le ore di lavoro successivo alle 6 antimeridiane saranno retribuite come straordinario notturno." The clause names the operaio: the caller states those hours as night overtime (OvertimeKind.NIGHT) for him, as weekday overtime for an impiegato or a quadro.
    
    DISCIPLINARY SUSPENSION (art. 62 II c, PDF p. 61): 'sospensione dal lavoro e dalla retribuzione fino a tre giorni di effettivo lavoro'. The caller states it as an AbsenceEvent of reason 'disciplinary_suspension': three days at level 5 in March 2026 take 202.73 off. The three days bound what the employer may do, and the caller states a suspension that may be applied: the engine does not check them. Five days would take 337.88, 135.15 too much.
    
    LEAVE (arts. 18, 31, 32; PDF pp. 33, 43-44): the ferie accrue in the probation too, against the words "non in prova" of art. 31 I: D.Lgs. 66/2003 art. 10 c. 1 grants "un periodo annuale di ferie retribuite non inferiore a quattro settimane" to every "prestatore di lavoro". The 64 hours of art. 18 are absorbed by the shorter hours or special schedules of the company (dichiarazione a verbale 3): that agreement is of the company, the engine reads no figure for it. The days of art. 32 of a discontinuous worker on more than 40 hours a week have the hours of his own day; the engine counts 8. Santi Pietro e Paolo is a day of art. 32 for every employer, Rome included, where it is the patron saint's day. A parental leave keeps the days of art. 32 too, which asks for a right to the pay: D.Lgs. 151/2001 art. 34 c. 5, the leave causes no reduction of the "riposi". The end of the employment pays the rests and the days left at the hourly quota: the text is silent on it. SILENT POINTS, each with the other reading. (1) A day without pay takes off its share of the working days of the month from the 64 hours (one day of March 2026: 5.33 hours become 5.09); the other reading applies the whole month of point II to the absences too, and the month gives nothing. (2) A day of art. 32 is due when the worker is in service with a right to pay on the festivity itself; the other reading is a twelfth of 32 hours a month. The clause calls the four "infrasettimanali": one that falls on a Sunday (29 June 2025, 19 March 2028) gives its 8 hours here, the reading more favourable to the worker; the other reading gives nothing for it, as not a day of the week. (3) The rests and the days of art. 32 left at the end of the employment are paid at the hourly quota of art. 35 II b); the text says so of the ferie alone. The hours of an absence count over the working day of the worker; an absence of an hour stated in no event is not seen. (4) The months over 15 days that count whole (art. 31 VII) are read for the year of the hire too; the reading that keeps them to the end of the employment ('a questo fine') gives 13.33 hours less in that year at most. Art. 33 II (p. 44): the marriage leave of a fixed term of six months or more is in proportion to the length of the contract, 15 calendar days x months / 12, and a shorter one has none from this clause: the caller states the paid days.
    
    PART TIME (art. 20; PDF pp. 35-36): the premiums of the elastic clauses are not due when the whole company or a department changes its hours after telling the RSU or RSA (VI), nor when the worker asks for the change (IX): the caller does not state those hours as elastic. The 60 supplementary hours a year can be raised by a company agreement (XII): past them the engine pays the normal hour with a notice.
    
    TRAVEL AND TRANSFERS (arts. 40 and 41; PDF pp. 49-50): the hours of travel are paid at the normal pay up to 8 a day and at 50% beyond; those within the working hours are in the monthly pay and use the first 8 of the day; the pay of the others is wage ("normale retribuzione"), taxed whole, not an allowance exempt under art. 51 c. 5 TUIR. The clause is not for the travelling staff of the transports (dichiarazione a verbale), nor art. 41 for who asks for the transfer (IX): no event is stated for them. The indennità of art. 41 is taxed under art. 51 c. 7 TUIR.
    
    SEASON BONUS (art. 38; PDF pp. 47-48): it is absorbed by what the company agreements in force give the seasonal staff: the engine does not know them and pays it whole. The absences of the month of the hire are not known to the run that closes the contract.
    
    UNION DUES (art. 69 V; PDF p. 64): withheld only on the delegation of the worker (Employment.union_dues_from), at the least share of the clause.
    
    AGREED ALLOWANCES (arts. 50, 52 and 59 II; PDF pp. 58-60): the worker's own vehicle and the operaio's own tools are paid 'una indennità da concordarsi'. The lodging is of the impiegato only, where the place of work has neither adequate lodging nor public transport to an inhabited centre, is more than 5 km from it and the employer gives no transport: 'un adeguato indennizzo'. The CCNL sets no amount for any of them and the caller states it as an IndividualElement.
    
    EXTRA AND SURROGA IN SICKNESS (art. 23-bis, PDF p. 39; art. 44, PDF pp. 53-54): this staff has the waiting days and the top-up of art. 44 on top of the hour, maintainer decision of 2026-12-24. The reading not taken: point V calls the hour 'compenso orario lordo omnicomprensivo', so it covers them and the INPS indemnity alone is due: 267.54 less (223.81 of waiting days and 43.73 of top-up, on an INPS base of 1,650.00 for 26 days) for an extra of level 4 sick from 8 to 14 June 2026. Point I hires this staff 'per una durata non superiore a tre giorni': an extra of level 4 who worked the first of three days and is sick for the other two has a difference of 149.21.
    

## Raw data

The contract file this page is generated from: [`agreement/aziende-termali-federterme.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/aziende-termali-federterme.json).

## Usage example

```python
--8<-- "docs/examples/agreement/aziende-termali-federterme/example.py"
```
