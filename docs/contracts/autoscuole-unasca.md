# CCNL per i dipendenti da autoscuole, scuole nautiche e studi di consulenza automobilistica

| | |
|---|---|
| **CNEL code** | `IC91` |
| **Sector** | autoscuole e consulenza automobilistica |
| **Family** | `servizi-automobilistici` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2026-11-18 |
| **Workers (est.)** | — |
| **Ruleset version** | `2026.13` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - UNASCA — Unione Nazionale Autoscuole Studi Consulenza Automobilistica
    - CONFARCA — Confederazione Autoscuole Riunite e Consulenti Automobilistici
    - FILT-CGIL
    - FIT-CISL
    - UILTRASPORTI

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

0 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 70 verified / 9 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-11-18 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2026-11-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 18 - Tredicesima mensilita' (p. 20): "Le frazioni di mese non superiori ai 15 giorni non saranno calcolate mentre saranno considerate come mese intero se superiori ai 15 giorni.". Match: more_than 15. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[2:sunday], bands[3:night_holiday_compensatory_rest], bands[4:holiday].<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: work/role/rate not applicable (istruttore di guida); none.shift_work: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Arts. 13 c. 3, 15 and 16 (PDF pp. 16-18) read from the OCR of the scanned CCNL of 28 February 2023 (sha256 e8bf8811…). | corrected | Applied: the daily divisor by week, the night bands with the instructor's, the overtime table and no shift premium. |
| 2026-12-11 | claude-opus-5-5 (ai) | Ordinary sickness under art. 23, PDF pp. 23 and 25. | confirmed | Checked the source scan through its searchable OCR PDF with pdftotext: seniority bands, 24/30-month rolling windows and full/half-pay blocks; month-to-day conversion uses the engine's 30-day convention. T.B.C. exclusion and requested unpaid leave remain outside the ordinary rule. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of art. 32 of the signed CCNL 2023 and the classification of the renewal of 18 November 2026 for level 1. | corrected | Art. 32 (p. 34): quadri 4 months, every other worker 2, halved on the resignation of an impiegato, from the 1st or the 16th; the renewal does not replace it.<br>Corrected: level 1 named only impiegato; its profiles are fattorino, addetto alle pulizie and usciere, and the apprenticeship clause names operai of levels 5 to 1, so level 1 names no category. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 23 A) c. 7 and D) c. 1 of the CCNL of 28 February 2023, page images 23 and 25: the seniority of the long comporto and pay. | corrected | Corrected: 'non superiore a 5 anni' and 'superiore a 5 anni': 61 to 60 months.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-23 | claude-opus-5-6 (ai) | The renewal of 18 November 2026 (9 pages, text and page images 8 and 9) against the file: every article it rewrites, the minimi of art. 52 and the una tantum. | corrected | The renewal was not in the file: the minimi stayed at the tables of 1 February 2022 after 1 November 2026 (level 4 1,509.81 in place of 1,649.81 a month).<br>Added the table of 1 November 2026: each level reconciles to the printed total with the contingenza and the EDR.<br>Added the una tantum of January and March 2027 and the renewal for the 5% regime of its increments.<br>Open: the clause of the una tantum names neither its period nor the share of a hire within it; the reading is in its provenance. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 11, 12, 13, 16 and 23 of the CCNL of 28 February 2023 on the page images (pp. 15-18 and 22-25) against the file. | corrected | The Saturday of a five-day week (art. 16 c. 9, 40%) was not in the file: its overtime had no band and was left out of the pay.<br>4 October 2026 is a Sunday and art. 11 c. 2 brings into the list the holidays the law adds: the further day was not paid.<br>The treatment of art. 23 D covers the work injury too: the file had the sickness alone and an injured worker got the statutory pay.<br>Art. 23 D c. 1 names the workers 'non in prova': the sickness rule paid the days of the probation too.<br>The element of 4 November of the workers in service on 3 July 2013 (art. 12) was not in the file. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 2, 6, 13-19, 42 c. 13 and 43 c. 5 of the CCNL of 28 February 2023 on the page images (pp. 7, 12, 16-20, 46, 50), with the tables of the rectification of 14 March 2023, against the file and the pay the engine computes. | corrected | Sunday overtime (art. 16 c. 4) was paid at the weekday 15%: the 55% and 80% bands named the holidays alone.<br>The night hours of a holiday and of a Sunday with a rest on another day had no band under their own event kinds and stopped the run.<br>The Ente bilaterale is owed for the workers 'non in prova' (art. 2 punto 2): the months of the probation were charged.<br>Minimi, contingenza, function allowance, increments, extra months and apprentice levels match the signed text. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 12, 13, 21, 22, 24, 26 and 48 of the CCNL of 28 February 2023 on the page images (pp. 16, 21-22, 28, 30, 58). | corrected | The file held no leave: no ferie or abolished holidays accrued, and the leave left at the end was not paid.<br>The maternity leave had the INPS indemnity alone, without the 100% of the net pay of art. 24 c. 2.<br>The parental leave had the INPS indemnity alone, without the 40% of the monthly pay of the first 30 days of art. 24 c. 6.<br>Art. 48 grants three months at the last pay, the leave INPS already pays by law: the clause adds nothing of the employer. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 7, 8, 14, 20, 23 B, 26, 30, 33, 35, 36, 39 and 42 of the CCNL of 28 February 2023 on the page images (pp. 12-14, 17, 20-21, 24, 30, 34-37, 39, 46-47); Nota informativa of the fund Priamo of 29 October 2026, PDF p. 18. | corrected | The 1% every employer owes Priamo for every worker was missing, with the 1.50% more of a member.<br>The cash allowance, the union dues and the part-time supplements (18% and 15%) were missing: a part-time worker's extra hours stopped the run.<br>The divisor of the days without pay (22, 26 on a six-day week) was right but not verified, so an unpaid absence stopped the run: read again on the page image. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 23 A and D of the CCNL of 28 February 2023 on the page images (pp. 23-25). | corrected | The top-up counted the INPS indemnity at its own amount. Art. 23 D c. 3 raises the part of the monthly pay by the worker's contributions, and c. 5 withholds the part of the 13th and 14th at its amount: a month of sickness at level 4 paid 413.45 of top-up and owes 333.73.<br>The days of tuberculosis, which c. 8 leaves out of the counts, were counted. |
| 2026-12-23 | claude-opus-5-6 (ai) | The tables of the rectification of 14 March 2023 (page image 1) and arts. 5, 6, 13, 15-19, 22, 32, 43 and 46 of the CCNL of 28 February 2023 on the page images (pp. 7, 11-12, 15-20, 22, 34, 50, 57-58) against every table, allowance, increment and band of the file. | corrected | The eighteen minimi of 2021 and 2022 match the table and its totals to the cent, as do the contingenza, the EDR, the function allowance and the increments of seniority.<br>The overtime a worker banks (art. 16 cc. 8-15) and the pay to the half or the end of the month of an exit in probation (art. 5 c. 5) were not computed.<br>A promotion repriced the increments of seniority already matured; art. 17 c. 5 keeps their amount.<br>The record of 16 December 2026 on the notice had no 'checked' and no 'independence', which a verified file must state: filled from its scope, the weakest independence. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 50 and 51 of the renewal of 18 November 2026 (pp. 8-9): who is owed the una tantum. | corrected | A worker hired from January 2024 was paid the months of service over 34. The clause writes no period and no reduction: the whole installment is owed to the worker in service in its month. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 42 of the CCNL of 28 February 2023, opening sentence and c. 17, page images 45 and 46, after a blind reading by a separate model. | corrected | The 18% was paid from the first supplementary hour: the opening sentence of art. 42 starts it from the second of the week. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 41 of the CCNL of 28 February 2023, every comma, page images 42 to 45. | corrected | The comporto and the sick pay of a fixed-term worker were not modelled: art. 41 c. 14 ends both at a third of the contract, at least 60 days. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the CCNL of 28 February 2023, its correction and the renewal of 18 November 2026: pay, absences, funds, part time, apprentices, and every sentence of arts. 41 and 42. The model was asked what the clauses say and leave open, without this file; its answers were then compared with the paths checked, and the differences read on the page images. | corrected | Corrected: the opening sentence of art. 42 starts the 18% from the second supplementary hour of the week; the file paid it from the first.<br>Corrected: art. 41 c. 14 ends the comporto and the sick pay of a fixed-term worker at a third of the contract, at least 60 days; the file and the census did not have it.<br>Confirmed: the una tantum of 2027 names no recipients, no reduction for a hire or a part time, and dates for level 4 alone.<br>Not taken: the model added contingenza and EDR to the 'Nuovo minimo tabellare' of 1 November 2026. The table prints its increases, and 1509.81, the total of 2022 with both elements, plus 140.00 is 1649.81: the new figure is the total.<br>Open: the model reads the monthly element for the 4 November as owed to who was in service at the signature of the 2023 text; the file keeps 3 July 2013, the renewal whose August 2013 start the clause carries.<br>Open: art. 23 D c. 6 bars withholdings when the INPS indemnity passes the target, and may bar those of c. 5 too. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 28 c. 2 and 39 c. 1 of the CCNL of 28 February 2023. | corrected | A fine of a fourth hour of pay passed: art. 28 c. 2 c stops at three.<br>The hours of a union meeting had no band: art. 39 c. 1 pays them without a premium. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 22 c. 7, 41 c. 15, 42 cc. 17 and 23 and 51 of the CCNL of 28 February 2023. | corrected | Ferie taken beyond the accrual left the whole settlement unpaid: art. 22 c. 7 lets the employer withhold them.<br>The welfare of art. 51, the probation of art. 41 c. 15 and the two yearly limits of art. 42 gave no notice.<br>Art. 41 c. 15 allows a probation longer than D.Lgs. 104/2022 art. 7 c. 2 does from 12 January 2025: written in the provenance, not checked by the run. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 23 A cc. 9-11, 23 E, 23 F and 34 of the CCNL of 28 February 2023. | corrected | The unpaid leaves of art. 23 counted for the ratei unless the caller knew they do not: named now by their reason.<br>The suspension of art. 23 A c. 11, past the six months of leave, is a clause of its own: out of the seniority, with the TFR, on the full monthly pay by the general criterion.<br>The notice indemnity of a death (art. 34) was already computed: only its test was missing. |
| 2026-12-23 | claude-opus-5-6 (ai) | Every pay element of the file against the TFR base of art. 33 c. 8 (p. 35) of the CCNL of 28 February 2023, after a comparison with an independent payroll program. | corrected | The element of 3 euro of an employer that does not pay the Ente bilaterale was out of the TFR base. Art. 33 c. 8 takes in 'qualsiasi importo erogato in maniera fissa e continuativa'.<br>Confirmed in the base: minimo, contingenza, EDR, scatti, function allowance of the quadri, 13th and 14th, the element for the 4 November (p. 16, 'incide su tutti gli istituti legali e contrattuali'), the 16 euro in place of Fondo EST.<br>Confirmed out: the cash allowance, which art. 14 c. 3 (p. 17) excludes by name; the premiums of overtime, night, Sunday, holiday and supplementary work and the una tantum, neither listed nor fixed and continuous.<br>Open to two readings: the day paid for a holiday on a Saturday or a Sunday (art. 11 c. 4) and the indemnity of ferie and permits not taken. They stay in the base, the reading more favourable to the worker. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 14 on the indennità di cassa (p. 17), from the quote stored in the file. Whether each is owed in a month wholly without pay. | corrected | IND_CASSA: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 39.43 to 78.86 by level. The clauses on the unpaid leaves give no pay: 'senza corresponsione della retribuzione' (art. 23 E), 'non decorrerà retribuzione' (art. 23 F c. 3). |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 23 D cc. 2-6 (p. 25) of the CCNL of 28 February 2023: when the part of the INPS and INAIL indemnities for the 13th and 14th is withheld. | corrected | The part of the INPS indemnity for the 13th and 14th was withheld in the month of the sickness. C. 5 withholds it 'all'atto del loro pagamento': it is now kept with the extra month and withheld by the run that pays it, or by the last one of the employment.<br>The other recurring payments of the year in the INPS base were set against the top-up with the ratei. C. 5 names the 13th and 14th alone: they stay with the worker.<br>The part of the 13th and 14th in the INAIL indemnity was neither paid nor withheld. The caller states it: the INAIL manual (p. 16, fig. 16) has the employer enter it as a percentage or an amount, and no text derives it from the CCNL.<br>Open: the part of the ferie in the INAIL indemnity, withheld when they are taken. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 23 D c. 5 (p. 25) of the CCNL of 28 February 2023: the part of the INAIL indemnity for the ferie. | corrected | The part of the ferie in the INAIL indemnity was neither paid nor withheld. C. 5 withholds it 'all'atto del loro pagamento e/o fruizione': the caller states it as in the claim to INAIL (manual, p. 16, fig. 16, 'Ferie (comprensive di festività e riposi compensativi)') and each day of ferie taken withholds a share of it.<br>Open to two readings: which days of ferie hold the part. An equal share of the days left is taken. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and premiums in the TFR base: art. 33 c. 8 (p. 35), art. 16 c. 1 (p. 18) and art. 15 cc. 1 and 5 (p. 17) of the CCNL of 28 February 2023. | corrected | The review 2026-12-23-ai-autoscuole-tfr-element confirmed the premiums of night, Sunday, holiday and supplementary work out of the TFR base as not fixed and continuous. The text does not settle it: regular work can pay a sum 'erogato in maniera fissa e continuativa'. They are now in when the work is regular.<br>Overtime stays out: the list of art. 33 c. 8 is closed ('tassativamente') and art. 16 c. 1 calls overtime 'saltuario o eccezionale'. |
| 2026-12-23 | claude-opus-5-6 (ai) | The payslip of March 2026 at level 4 against one PagheOpen 02.80.34 generated on fictitious data (reference case autoscuole-unasca_4_2026_generated). No value of the file moves. | confirmed | Equal, and computed by the program itself: tax 87.58 and TFR 105.60.<br>Equal, but no evidence, since they follow from the pay and the INPS rates typed into the program: gross 1528.81 and employee contributions 149.18.<br>It is not a real payslip: no published one was found for this CCNL.<br>Divergence (accepted_external_variance): Net pay of March 2026, level 4: 1369.31 in PagheOpen, 1358.27 in the engine. Cause: The tax-free sum of L. 207/2024 art. 1 c. 4. PagheOpen pays a twelfth of 4.8% of the year it presumes (77.26); the engine 4.8% of the pay of the month (66.22), and the rest with the 13th and the 14th, as AdE circ. 4/E of 16 May 2025, par. 1.2, says: 'riconosce la somma spettante applicando tale percentuale al reddito effettivamente corrisposto mensilmente'. |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the verbale of 14 March 2023 raises the minimi a third time in March 2023 (points 1 to 5, page images 1 and 2). | confirmed | No value moves. A reading by a separate model took the 60 euro of point 4 as an increase the file lacked. They are the 30 + 30 of point 1, unpaid until then, brought into the pay: the table of point 2 has them in the 1509.81 'a regime dal 01/02/2022', and the renewal of 2026 adds its 140.00 to that figure. |
| 2026-12-23 | claude-opus-5-6 (ai) | The claims of two readings by separate models, checked on the page images: arts. 12 to 16, 23, 24, 28, 42, 46 and 50 of the CCNL of 28 February 2023 (pp. 16-19, 25, 28, 32, 45-47, 57, 58, 60), the rectification of 14 March 2023 (p. 1), the renewal of 18 November 2026, arts. 16 and 34 D.Lgs. 151/2001, art. 2963 c.c., art. 7 D.Lgs. 104/2022 and art. 7 L. 300/1970 on Normattiva. | corrected | Corrected: the banked overtime left at the end of the year was kept with the permits of the abolished holidays, paid in January and counted in the TFR. Art. 16 c. 14 pays it 'alla fine di ogni anno': an account of its own, paid with December, out of the TFR like the overtime.<br>The quote of art. 42 c. 25 left out 'al di fuori degli orari o degli schemi concordati'. The value was right.<br>Corrected: the 15 euro of the employer to Fondo Est started on 1 January 2018; they are of the text in force from 1 January 2021, and before it the amount was 10. No amount of 2026 changes. The fund's regulation still asks for 10: declared.<br>The note on the parental leave by the hour said the CCNL has no rule on it: art. 24 cc. 4-5 allows it and refers to the law. Declared.<br>Declared with the other reading and its amount: the base of the cash allowance, the workers owed the element for the 4 November, the parental top-up for a child over six and to the father.<br>Corrected: the pay of a work injury in the probation. Art. 23 D c. 1 gives it to the 'lavoratori non in prova': before the end of the trial the worker has the day of the injury and the share of the law for the waiting days, and INAIL.<br>Declared: a third of a fixed term as its probation is above the limit of D.Lgs. 104/2022 art. 7 c. 2, read on Normattiva.<br>Declared with the other reading and its amount: the first supplementary hour of the week, the night of a holiday, the pay on which the banked hours are paid and their TFR, the EDR in the extra months and in the quotas.<br>Declared: art. 46 enrols the quadri in Fondo Est, the regulation of the fund does not.<br>The note on the parental leave by the hour named a document that has nothing on it: taken out.<br>Declared with the other reading and its amount: the una tantum of who left before January 2027, of who was hired after October 2026 and of a part time; the base of the four hours of L. 300/1970.<br>Corrected: the maternity top-up stopped after 150 days. Art. 24 c. 2 pays it 'durante il periodo di astensione obbligatoria': the whole leave, a late or an early birth included. |
| 2026-12-23 | gpt-6-sol (ai) | Recheck by a separate model in eight parts, each with its pages of the CCNL of 28 February 2023, the verbale of 14 March 2023 and the renewal of 18 November 2026: readings; pay; other pay; hours; leave; insured absences; employment; the laws. Each difference was then read on the page image by the process that keeps this file. It covers the values as they stood before 2026-12-23-ai-autoscuole-recheck-fixes. | corrected | Corrected after it: the month and the TFR of the banked overtime left at the end of the year; the first day of the 15 euro to Fondo Est; the pay of a work injury in the probation.<br>Declared after it with the other reading and its amount: the cash allowance, the element for the 4 November, the parental top-up over six years and to the father, the length of a fixed-term probation.<br>Not taken: a third increase of the minimi in March 2023. Points 1, 2 and 4 of the verbale and the renewal give 1509.81 and then 1649.81 at level 4.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 36 to 35, out go what the packets of this file read in part or not at all and what is no value of a source (work_rules.study_permits). With them go 1 of the 21 ids of rechecks, whose list the entry no longer covers: 2026-12-23-ai-autoscuole-leave. |
| 2026-12-23 | gpt-6-sol (ai) | Second recheck by a separate model in three parts: hours and leaves; funds and TFR; pay and rules. It read the pages and answered open questions before it opened the file, without the review log. It covers the values corrected after the first recheck, and the maternity top-up as it stood at 150 days. | corrected | Corrected after it: the maternity top-up stopped after 150 days; art. 24 c. 2 pays it for the whole compulsory leave.<br>MATCH: the 24 minimi of the file, with no further increase in March 2023, and the pay of an injury in the probation.<br>Declared after it with the other reading and its amount: the pay the banked hours are paid on and their TFR, the first supplementary hour, the night of a holiday, the EDR in the extra months, the quadri and Fondo Est, the una tantum, the base of the fine.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 23 to 22, out go what the packets of this file read in part or not at all and what is no value of a source (work_rules.time_supplements.overtime_bank_provenance). With them go 1 of the 2 ids of rechecks, whose list the entry no longer covers: 2026-12-23-ai-autoscuole-recheck-fixes. |
| 2026-12-23 | gpt-6-sol (ai) | Third recheck by a separate model: what the worker is paid in a maternity, a sickness and a work injury, and what is withheld of the indemnities of INPS and INAIL. It answered the questions on the page images before it opened the file. It covers the maternity top-up for the whole leave, the injury in the probation and the ratei withheld. | flagged | MATCH: the maternity top-up to the whole net pay for the whole leave; the injury treatment after the probation alone; the part of the indemnity counted for the monthly pay; the ratei withheld with the 13th, the 14th and the ferie. No value changes.<br>Flagged, a page: c. 8 of art. 24 is on p. 29. Corrected in the location.<br>Flagged: the top-up of an early interdiction does not follow from the words of c. 2. Checked on art. 4 and art. 5 L. 1204/1971: declared now with the other reading and its amount.<br>Flagged: the longer band at exactly 60 months. The clause says 'superiore a 5 anni': the two differ on the day of the fifth anniversary alone. Declared before.<br>UNVERIFIABLE from the text, declared: months of 30 days, the division by one less the INPS rate, the days of ferie that hold the part of INAIL.<br>Not taken: the withholding of the ratei of a sickness is missing. The engine withholds them with counted_indemnity monthly_pay (tests/knowledge/ccnl_engine/sickness/test_autoscuole_ratei_text.py). |
| 2026-12-23 | claude-opus-5-6 (ai) | Regulation of Fondo Est, arts. 3, 4.1 and 4.2, on the contribution in a month without pay. | corrected | A month of 2026 wholly in an unpaid leave charged the employer 15.00 EUR and the 10% of solidarity, and the worker 2.00 EUR. Nothing is due: the regulation suspends the contribution.<br>Art. 4.1.7 of the same regulation lists 12 EUR a month for this CCNL, 10 of the employer and 2 of the worker, where the signed text says 15 and 2: the signed text stays, the difference is open. |
| 2026-12-23 | gpt-6-sol (ai) | Recheck by a separate model of a month without pay, in two parts: the cash allowance (art. 14) with the unpaid leaves (arts. 13, 20, 23, 24, 28), and the contribution to Fondo Est (art. 46, the regulation of the fund in the texts of 2016, 2023 and 2026, its circular 2/2010 and its FAQ). It answered open questions on the page images and had neither the file nor our answer. | flagged | MATCH: 5% of the minimo tabellare, paid on the ordinary monthly payslips, out of the 13th, the 14th and the TFR; not owed in a month wholly without pay. The CCNL does not state it as a rule: it is the reading preferred on both sides, declared with the amount of the other one.<br>Flagged: the CCNL has no rule on the days for a month paid in part. The reader would pay the part of the days with pay; the file keeps the whole allowance, more favourable to the worker, and now declares the other reading and its amount. No value changes.<br>MATCH: a month wholly in an unpaid leave suspends both shares of Fondo Est, the parental leave included; the compulsory maternity, the early interdiction and a sickness in the job protection keep them; a month with some paid days owes the whole amount; an employer that goes on paying bears it.<br>Flagged: the texts of the fund do not name an unjustified absence for a whole month. The reader would keep the contribution; the file suspends it and now declares the other reading and its amount. No value changes.<br>The regulation says 10 + 2 euro and the signed text 15 + 2: the reader prefers the signed text too. Declared before. |
| 2026-12-23 | gpt-6-sol (ai) | Art. 23 D cc. 1-8 (p. 25), read by a separate model: how the top-up of a sickness and of a work injury is found in the month in which the whole pay becomes half pay, and what is withheld of it. It answered open questions on the page images, on invented amounts, and had neither the file nor our answer. | flagged | MATCH: the days at whole pay and those at half pay are compared apart, for INPS and for INAIL. The reader finds that no paragraph settles it: c. 2 ('nell'ambito dei singoli periodi di retribuzione mensile') and c. 7 also allow the month as a whole, with no top-up. The file now quotes c. 2 in full and declares the other reading and its amounts. No value changes.<br>Flagged: in the days in which the indemnity is above the pay of the CCNL the reader would still withhold the parts for the 13th, the 14th and the ferie (c. 5), and calls the text unclear. The file leaves them to the worker, on the words 'l'intera indennità' and 'né a pagamenti né a ritenute' of c. 6, and now declares the other reading and its amount. No value changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 23 A cc. 7-8 (p. 23) and D c. 1 (p. 25), on the page images: how the months of the pay and of the job protection are counted. | corrected | The file counted the months of the sickness and of the work injury as 30 days each: the text says 'mesi' alone. Corrected to months of the calendar. An illness from 1 July 2026 has two more days at whole pay; one from 1 February has one less.<br>With another illness in the window the engine still counts 30 days a month. The clause does not say how the days are added; declared in the note. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 23 A c. 8 (p. 23), on the page image: whether a period of tuberculosis changes how the months of a later illness are counted. | corrected | C. 8 adds up all the periods of sickness 'ad esclusione di quelli per T.B.C.'. The engine left those days out of the sum, but a period of tuberculosis in the window still turned the months of the next illness into 30 days each. Corrected: such an illness keeps the months of the calendar. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 23 A cc. 7-8 (p. 23) and D c. 1 (p. 25), on the page images: the days of a month when illnesses add up. | corrected | With another illness in the window the file counted 30 days a month. The clause gives no conversion: corrected to 365/12 a month (91/243 and 152/365), which favours the worker against 30 days a month, over a week and in the job protection. In a single case the top-up can be lower; declared in the note, with the count by the calendar from the current illness, which can give one day more or two fewer. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 23 B cc. 5-6 (p. 24) and D c. 1 (p. 25), on the page images: the first day of the months of a work injury. | flagged | The first day of the count of an injury is not written. The day after the injury is kept; the other reading is declared with its amount. |
| 2026-12-23 | gpt-6-sol (ai) | Art. 23 A cc. 7-8 (p. 23), B cc. 5-6 (p. 24) and D c. 1 (p. 25), read by a separate model: how the months of the pay and of the job protection are counted, how illnesses add up, tuberculosis, and the first day of an injury. It answered open questions on the page images and had neither the file nor our answer. | flagged | MATCH: the months of one illness are best read by the calendar. No paragraph defines 'mese': 30 days each stays possible and is declared.<br>MATCH: the illnesses of the window add up for the job protection and, through D c. 1, for the pay; tuberculosis is out of the sum (A c. 8); an injury is out of it (B c. 6) and counted alone.<br>Flagged: the text gives no conversion of days into months when illnesses add up. The file counted 30 days a month and now counts 365/12, with the other reading declared.<br>Flagged: the first day of the count of an injury is not written. The file starts the day after it and declares the other reading with its amount. |
| 2026-12-23 | gpt-6-sol (ai) | Art. 23 A cc. 7-8 (p. 23) and D c. 1 (p. 25), read by a separate model: the days of a month when illnesses add up. It had the page images and three ways of counting to compare (30 days, 365/12, the calendar from the current illness), and was not told which one the file takes. | flagged | MATCH: the arithmetic of 91/243 and 152/365 is right. The text neither chooses nor excludes any conversion of months into days. The reader would use 365/12 for a payslip, as a declared criterion, the same for the pay and for the job protection.<br>Flagged: 365/12 is allowed ('consentita'), not imposed by the text nor by the preference for the worker. The calendar from the current illness can give one day more (92 and 153 from 1 July 2026) and can also give fewer. The file now declares that reading and its amount.<br>Flagged: the higher of the two counts would always favour the worker, but it would be a further choice that no clause writes. Not taken. |
| 2026-12-23 | claude-opus-5-6 (ai) | Regulation of Fondo Est in force from 26 November 2026, par. 4.1.7 (p. 6), the extract of the CCNL of 16 December 2016 and art. 46 of the CCNL of 28 February 2023 (pp. 57-58): who owes the 30 euro of the enrolment, when, and whether twice. | corrected | The 30 euro are owed 'esclusivamente all’atto della prima iscrizione dell’azienda al Fondo', for the staff of that month: not at the hiring of a worker by a firm already in the fund. The run charges them in the month the employer states it joined; not stated, it charges none, and the run of a hiring has a notice with the amount.<br>The CCNL of 2023 does not name the fee. It rests on the regulation of the fund and on the CCNL of 2016: declared. |
| 2026-12-23 | gpt-6-sol (ai) | Recheck by a separate model of the first-enrolment fee of Fondo Est: it read the regulation of the fund, the extract of 2016 and art. 46 of 2023 on the page images, and gave its own reading without being told ours. | confirmed | MATCH: 30 euro, the firm's alone, from 1 January 2018, when the firm first joins the fund, for the staff of that month; not at a later hiring; full time, part time and apprentices alike; a worker enrolled before is left out.<br>MATCH: art. 46 of 2023 neither repeats the fee nor abolishes it. The other reading, no fee under the CCNL, is declared in the entry.<br>MATCH: the fee is owed beside the ordinary contribution, not in its place.<br>Noted: the regulation excludes the quadri from the fund and still gives 10 euro a month for the employer, where art. 46 has 15. The file follows the CCNL. |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the cash allowance belongs to a common job of the level. | corrected | Art. 14 (p. 17): workers who 'hanno normalmente maneggio di denaro'. The job lists of art. 6 (pp. 12-13) name no cashier and no job that takes money, at any level.<br>At the levels Q, 5, 4, 3, 2, 1 a run without the roles has a notice in place of a block. No amount changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | Whether the renewal raised or created an element of the pay outside the minimo, for the 5% of L. 199/2025 art. 1 c. 7, against circ. 2/E/2026 par. 1. | corrected | The increase that the renewal of the minimo brings to IND_CASSA, a percentage of it, was left under the ordinary IRPEF; it is taxed at 5% with the minimo. |
| 2026-12-24 | gpt-6-sol (ai) | The circular on the 5% and the clause of the allowance, on the page images alone, without the data nor our reasoning. | flagged | The page confirms the base and the rate: 5% of the 'minimo tabellare mensile' (art. 14), out of the 13th and the 14th by c. 3.<br>OPEN: the circular does not name an allowance measured on the minimo. For the 5%: the allowance rises with the minimo, it is monthly pay, and it is not on the list of what is excluded. Against: the circular speaks of increases 'previsti dai rinnovi contrattuali interessati', and the renewal does not state this one. The reader calls the 5% on the share of the renewal plausible and not certain. |
| 2026-12-24 | gpt-6-sol (ai) | The jobs that handle money at each level, on the text of the pages alone, without the data nor our reading. | confirmed | MATCH: no job of the six levels is printed with the handling of money. The jobs of accounting (levels Q, 5, 4 and 2) do not say that the worker takes or pays money. |
| 2026-12-24 | claude-opus-5-6 (ai) | The unpaid absence of a part-timer, arts. 13 and 41-42 (PDF pp. 16 and 44-47), on the page images. | confirmed | The quotes of art. 13 (p. 16) and art. 42 cc. 13-14 (p. 46) are those of the page images. No amount of a full-timer changes. The day of a part-timer was refused; it is now 1/22 or 1/26 of the pay at his hours, declared as our reading with the amount of the other one. |
| 2026-12-24 | gpt-6-sol (ai) | The unpaid absence of a full-timer and of a part-timer, arts. 13 and 41-42 (PDF pp. 16 and 44-47), on the page images with open questions, without this file nor its answers. | flagged | Confirmed: art. 13 c. 3 divides the monthly pay by 22 on a week of five days, by 26 on one of six and by 170 for an hour; that these are also what an absence deducts is an inference.<br>Confirmed: art. 42 cc. 13-14 proportions the pay and the clauses of a part-timer. For half the hours on the same days the reader finds the pay at his hours over 22 or 26.<br>OPEN: no clause gives the deduction of one day of a part-timer; the text does not settle it for a worker present on fewer days of the week. |
| 2026-12-24 | claude-opus-5-6 (ai) | The abolished holidays in a month worked in part: art. 12 (PDF p. 16) and the fraction of month of arts. 18, 19 and 22 (pp. 20-21). | corrected | Art. 12 gives the 32 hours 'in ragione d'anno' and no rule for a month in part: the run matured nothing in the month of a hire on 10 June 2026 and lost the whole month for one day that suspends the accrual. It now counts a month of more than 15 days, the rule of the 13th, the 14th and the ferie. |
| 2026-12-24 | gpt-6-sol (ai) | Arts. 12, 18, 19, 21 and 22 (PDF pp. 16-17, 20-22), on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed: 32 hours a year; the more than 15 days of the 13th, the 14th and the ferie, a whole month for a hire on 10 June 2026 and none for one on the 19th.<br>OPEN: art. 12 gives the hours 'in ragione d'anno' and says nothing of a month worked in part; the reader calls 2.67 hours for the hire of 10 June an assumption. The file applies the more than 15 days of the other yearly institutes, declared as our reading; in proportion to the days a hire on 10 June 2026 would have 21/30 of the month.<br>OPEN: arts. 18, 19 and 22 speak of who starts or leaves, not of an absence: on that reading an absence that suspends the accrual would leave the hours whole. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 19 c. 2 - Quattordicesima mensilità, p. 20 (page image). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.<br>Added the day of payment of the same clause, by 10 July: a year plan paid it in June. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the OCR text of p. 20 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the clause names the twelve months, 1 July to 30 June.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>MATCH: paid within the first ten days of July, on the pay in force on 30 June. |
| 2026-12-24 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | One hour of absence, until now refused without AbsenceEvent.hourly_rate, deducts 1/170: 8.72 at level 3 in April 2026. Eight hours of one date stop at the 1/22, 67.37, not 69.75.<br>Declared as our reading: no clause stops the hours of a date at the day; the other reading and its amount are in the note of the rule. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | confirmed | MATCH: the hour is the monthly pay over 170 (art. 13 c. 3, p. 16): on 1,720.00 it finds 10.12 for one hour, 30.35 for three and 80.94 for eight at the hourly quota.<br>MATCH: the day is the 1/22 of a five-day week and the 1/26 of a six-day one, 78.18 and 66.15.<br>MATCH: no clause it read prices an unpaid absence of some hours, and none stops the hours of a date at the day or says which of the two amounts applies: both are declared in the file as our reading. |
| 2026-12-25 | claude-opus-5-6 (ai) | The element a firm that omits the Fondo EST owes, art. 46 (PDF p. 58), the one of the ente bilaterale, art. 2 punto 4 (p. 7), and the pay the hour is measured on, arts. 13, 15 and 16 (pp. 16-18), on the page images. | corrected | The 16.00 a month of the Fondo EST was paid as a sum apart: the overtime, the notice and the sickness did not hold it. It is now pay of the month. The 13th and the 14th stay 16.00.<br>The 3.00 of the ente bilaterale has no such words and stays a sum apart for twelve months.<br>Art. 13 c. 1 n. 3 puts the 'eventuali aumenti di merito o superminimi' in the retribuzione globale, the base of the hour and of the maggiorazioni. The file did not say so and refused the overtime of a worker with an element of his own. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed as the better grounded reading, art. 46 (p. 58): the 16.00 are in the retribuzione globale di fatto, 20.27 for the first two hours of overtime and 68.10 a day of sickness; in the 13th, the 14th, the notice and the TFR. The 1% of Priamo holds them on the better grounded reading.<br>Confirmed: the clause of the 3.00 of the ente bilaterale (p. 7) has not those words; 0.00 in the 13th and the 14th, in the TFR base as a fixed sum. OPEN in the hour, 0.04 on two hours.<br>Confirmed, arts. 13 and 16: a superminimo of 100 is in the hour and in the 15%, 21.41 for two hours. Art. 16 names art. 12 for the pay, a wrong number of article.<br>OPEN: art. 13 (p. 16) lists the retribuzione globale mensile and does not name the 16.00: on that list alone they are out of the sickness and of the notice. Nor does it name the EDR of 10.33; without it two hours are 0.14 less. |
| 2026-12-26 | claude-opus-5-6 (ai) | The INPS sector of the driving schools, against the classification manual of 2021 and art. 49 L. 88/1989, and the FSBA of the artisan ones, against arts. 1 and 3 of the Regolamento of the fund (26 December 2026, 10:00). | corrected | Corrected: the file read the terziario for every school. The manual gives the driving schools CSC 70706 and 41601 (PDF p. 260): meta.inps_sectors artigianato and terziario, with inps_sector_default. An artisan school of up to five employees was charged 29.31% on an impiegato against 25.16% with the FSBA, about 72 a month at level 4 from November 2026, and no notice said so.<br>Added: the FSBA for the sector artigianato, 0.45% and 0.15% up to 15 workers, 0.75% and 0.25% above.<br>Open: the manual does not print the code 7B, by which the Regolamento binds a firm, beside CSC 41601. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: autoscuole-recheck and its rounds 2 to 8 (17 packets, 100 questions; questions first); autoscuole pages a to d (4 packets, 37 questions; blind). Blind: the pages and the questions, without our values. Questions first: the answers were written before the values of the file were opened. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. Added at 11:29: a blind reading of the rates of the FSBA. | corrected | work_rules.sickness_rules and work_rules.insured_absence.injury: the reader calls the net basis a mismatch, as the clause names the gross 'retribuzione globale mensile'. The file keeps the net; the reader gave no amount. OPEN.<br>work_rules.study_permits, not settled: 30 hours a year (art. 21 c. 2), and art. 42 c. 14 applies the clauses in proportion to a part-timer 'compatibilmente con le particolari caratteristiche del rapporto'. The file reduces them; whole, a half-time worker of level 4 has 15 hours more a year, 145.84 at the pay of November 2026. OPEN.<br>The second model contradicts these notes; read again on the page, the file is right: note 0: the note declares a limit of the program; the clause is not denied.<br>Words corrected on 26 December 2026, no value changed: note 7: note wrong: the total of the verbale for Q (2,040.34) leaves the 25.82 out; the pay is right.<br>Notes with a part that no page given to the second model confirms, not listed: 1 (Salary model), 2 (Verbale di rettifica 14/03/2023), 3 (hourly_divisor), 7 (EDR), 13 (TERMINATION NOTICE).<br>parameters.solidarity_funds: 0.60% up to 15 workers and 1.00% above, a quarter of the worker, read blind: the same as the file. A firm above 15 that asks for the ACIGS also pays 4% on the pay lost (halved from 2025 in some cases), all its own: the file does not have it. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadri — dirigenti intermedi con ampia discrezionalità e autonomia decisionale (legge 190/85) | € 1,784.61 | 2026-11-01 |
| `5` | 5° livello — impiegati tecnici e amministrativi con autonomia gestionale e responsabilità del proprio settore | € 1,389.65 | 2026-11-01 |
| `4` | 4° livello — impiegati con funzioni tecnicoamministrative e autonomia di iniziativa entro direttive prestabilite | € 1,197.07 | 2026-11-01 |
| `3` | 3° livello — impiegati con mansioni esecutive richiedenti conoscenze teorico-pratiche (insegnante di autoscuola; dal 1° novembre 2026 anche istruttore di guida su veicoli sotto 3,5 t) | € 1,116.67 | 2026-11-01 |
| `2` | 2° livello — impiegati con mansioni esecutive (addetto segreteria, operazioni non complesse di studio; istruttore di guida fino al 31 ottobre 2026) | € 1,061.82 | 2026-11-01 |
| `1` | 1° livello — lavoratori con mansioni che richiedono semplici capacità pratiche (fattorino, addetto pulizie, usciere) | € 892.31 | 2026-11-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 23.76 |
| `5` | € 18.59 |
| `4` | € 16.01 |
| `3` | € 14.98 |
| `2` | € 14.46 |
| `1` | € 12.39 |

## Apprenticeship

**L1-autoscuole-24m** (type: `under_classification`)  
Destination levels: `1`

**L2-autoscuole-36m** (type: `under_classification`)  
Destination levels: `2`

**L3-autoscuole-48m** (type: `under_classification`)  
Destination levels: `3`

**L4-autoscuole-48m** (type: `under_classification`)  
Destination levels: `4`

**L5-autoscuole-48m** (type: `under_classification`)  
Destination levels: `5`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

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

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.unasca.it/PDF/ccnl/CCNL_AUTOSCUOLE_-_SCUOLE_NAUTICHE_-_STUDI_DI_CONSULENZA_AUTOMOBILISTICA_FIRMATO_IL_28-02-2023.pdf | altro | 2023-02-28 | [↗](https://www.unasca.it/PDF/ccnl/CCNL_AUTOSCUOLE_-_SCUOLE_NAUTICHE_-_STUDI_DI_CONSULENZA_AUTOMOBILISTICA_FIRMATO_IL_28-02-2023.pdf) |
| https://www.unasca.it/PDF/ccnl/Verbale_di_Accordo_Rettifica_tabelle14-03-2023.pdf | tabella_retributiva | 2023-03-14 | [↗](https://www.unasca.it/PDF/ccnl/Verbale_di_Accordo_Rettifica_tabelle14-03-2023.pdf) |
| Ipotesi di accordo di rinnovo del CCNL Autoscuole 2024/2026, 18 novembre 2026, ratificata il 25 novembre 2026 (UNASCA) | associazione | 2026-11-18 | [↗](https://www.unasca.it/PDF/ccnl/CCNL%20AUT-STU%20IPOTESI%20DI%20ACCORDO%2018-11-2026.pdf) |

??? note "Coverage notes"
    SICKNESS, art. 23: a contractual month is 30 days. The indemnity INPS pays for tuberculosis is not computed.
    
    Salary model: SPLIT. Paga base (minimo tabellare) is a time series with 4 tranches (2021-01-01, 2021-09-01, 2022-02-01, 2026-11-01). Contingenza (frozen) and EDR (10.33) are fixed_allowances per level. Q level additionally carries indennità di funzione 25.82 EUR (Art. 6). Source of the first three: verbale di rettifica 14/03/2023 (authoritative; it corrects the tables of the CCNL); of the fourth: art. 52 of the renewal of 18 November 2026.
    
    Verbale di rettifica 14/03/2023: level 5 increment per tranche = 34.67 EUR (not 32.67 as printed in first table of both main CCNL and verbale). The second table of the verbale prints derived totals: 1158.53+34.67+34.67+445.84+10.33=1684.04 confirming 34.67.
    
    hourly_divisor: 170 — confirmed from Art. 13 comma 3 CCNL ('dividendo la retribuzione mensile per 170'). Consistent with Art. 9 comma 1: weekly hours 39h = 39x52/12 ≈ 169h rounded to 170.
    
    additional_months: 14 — Art. 18 (tredicesima, Natale) and Art. 19 (quattordicesima, luglio) both explicit in CCNL.
    
    Seniority: 5 scatti biennali (cadence_months=24, maximum_count=5). Amounts from Art. 17 CCNL: Q=23.76, 5°=18.59, 4°=16.01, 3°=14.98, 2°=14.46, 1°=12.39 EUR.
    
    Contingenza: art. 13 c. 4 (p. 17), Q 452.81, 5° 445.84, 4° 442.41, 3° and 2° 439.83, 1° 437.56.
    
    EDR: 10.33 EUR/month, uniform all levels. Elemento Distinto della Retribuzione from 1992 interconfederale CGIL/CISL/UIL/Confindustria (ITL 20,000 converted). The Art. 12 element (EDR_4_NOVEMBRE) is another one, paid only to the workers in service on 3 July 2013 and so out of the table — the totals the verbale prints are paga base + contingenza + 10.33. That of Q, 2,040.34, is 1,577.20 + 452.81 + 10.33: it leaves out the 25.82 of the function allowance, which is paid on top.
    
    Q indennità di funzione: 25.82 EUR/month x 14 mensilità. PRIMARY SOURCE confirmed from Art. 6 CCNL ('Ai dipendenti classificati come quadri spetta un’indennità di funzione pari a euro 25,82 mensili lorde per quattordici mensilità').
    
    Apprenticeship: apprendistato professionalizzante, under-classification model (Art. 43 CCNL). Q excluded. Level 1: 24 months all at destination (no levels below available). Level 2: 36 months (0-23 at 1-below, 24-35 at dest). Levels 3-5: 48 months (0-15 at 2-below, 16-31 at 1-below, 32-47 at dest). Source: Art. 43 CCNL 28/02/2023.
    
    INPS CLASSIFICATION: INPS classifies an employer by the activity it carries out and by the artisan status (art. 49 L. 88/1989), not by the CCNL. The Manuale di classificazione of 2021 (PDF p. 260) gives the driving schools (ATECO 2007 85.53.00) CSC 70706, terziario, and 41601, artigianato. The rates are those of EmployerProfile.inps_sector; an employer that states none has those of the terziario, with a notice that does not stop the run. An artisan school pays the FSBA in place of the FIS.
    
    RENEWAL 2024-2026 (ipotesi of 18 November 2026, sha256 d71199d2...): the parties lifted the reserve on 25 November 2026, as the CCNL page of UNASCA states ('sottoscritto il 18 novembre 2026 e ratificato il 25.11.2026', read on 2026-12-23). New minimi from 1 November 2026 (art. 52) and an una tantum in January and March 2027. Two dates: art. 50 (p. 8) runs the renewal from 1 November to 31 December 2026, art. 51 (p. 9) from 1 January 2024 to 31 December 2026; the minimi change on 1 November in both. It rewrites arts. 1-6, 9, 15 and 21; every other article of 2023 stays. Changes with an effect on pay: art. 5 (probation of level 1, one month in place of ten working days), art. 6 (new profiles: the driving instructor under 3.5 t moves from level 2 to 3, the 18 months at level 4 of the post-2017 instructor-teacher are gone; better classifications in force are kept), art. 9 c. 1 (a week with a part-time Saturday counts as five days). Arts. 15 and 21 keep their rates and hours.
    
    APPRENTICE SENIORITY (Apprendistato professionalizzante, punto 5 lett. h, p. 50 of the signed CCNL of 28 February 2023, read on the page image): 'L'intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell'anzianità aziendale, anche ai fini degli aumenti periodici di anzianità; tali aumenti saranno corrisposti nelle misure previste dal livello di appartenenza': the apprentice accrues the scatti of art. 17 at the amount of the level he is classified at (seniority_increments.apprentice_level_amount).
    
    TERMINATION NOTICE: art. 32, quadri 4 months and the other workers 2, halved on the resignation of an impiegato. Level 1 holds operai and impiegati: on resignation the worker's category (Employment.category) sets its notice. The quadro who resigns gives half, 2 months: L. 190/1985 art. 2 c. 2 applies to quadri the rules of the impiegati.
    
    UNA TANTUM 2027 (renewal of 18 November 2026, art. 50): the text does not state who is owed it. Every worker in service in January and in March 2027 is paid the whole installment, a part time by the hours. A pro-rata on the months from January 2024 to October 2026 is the other reading for a worker hired from 1 January 2024: level 4 hired on 1 June 2025, 450 euro in place of 900.
    
    QUADRI AND FONDO EST: art. 46 (p. 57) enrols 'tutti i lavoratori assunti a tempo indeterminato', quadri included, so a quadro has the 15 euro of the employer and the 2 of the worker. The regulation of the fund in force from 26 November 2026 leaves the quadri of every CCNL out (art. 2, p. 2: 'ad esclusione dei Quadri'): the fund may refuse the enrolment, so check with it first. On its reading the quadro keeps the 2 euro a month and the firm spends 16.50 less. The 30.00 of the enrolment, owed when the firm first joins, have the same doubt: the engine charges them for a quadro too, 33.00 with the solidarity contribution, and on the reading of the fund the firm owes none for him.
    

## Raw data

The contract file this page is generated from: [`agreement/autoscuole-unasca.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/autoscuole-unasca.json).

## Usage example

```python
--8<-- "docs/examples/agreement/autoscuole-unasca/example.py"
```
