# CCNL per i dipendenti delle imprese artigiane esercenti servizi di pulizia, disinfezione, disinfestazione, derattizzazione e sanificazione

| | |
|---|---|
| **CNEL code** | `K521` |
| **Sector** | pulizia artigianato |
| **Family** | `pulizia-multiservizi` |
| **Tax sector** | `artigianato` |
| **Last renewal** | 2025-12-17 |
| **Workers (est.)** | ~84505 |
| **Ruleset version** | `2025.1` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Confartigianato Imprese di Pulizia
    - CNA Costruzioni — CNA Imprese di Pulizia
    - Casartigiani
    - CLAAI
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTRASPORTI-UIL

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
| **Rule provenance** | 141 verified / 0 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-12-17 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2029-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | The tabellare of the seven levels from December 2024 to December 2029 against the ipotesi di rinnovo of 17 December 2025. | corrected | 56 tabellari (seven levels, eight columns, pp. 7-9 of the signed scan, read by OCR and on the page images) move from assumed to verified.<br>Corrected: level 2 from 1 December 2029 is 1.727,83 in the text (1.716,16 + 11,67, and the table 'a regime'), not 1.727,84; the file reproportioned the level 5 tranche instead of reading the table.<br>The 21 tabellari of November 2022, July 2023 and July 2024 stay assumed: the accordo of 27 October 2022 (Art. 35) prints only the increments of the 5th level, 'riferito al 5° livello', and no table of the other levels was found. |
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | corrected | Art. 38 Tredicesima mensilità (p. 22): "Nel caso di inizio o di cessazione del rapporto durante il corso dell'anno, il lavoratore non in prova avrà diritto a tanti dodicesimi dell'ammontare della tredicesima mensilità per quanti sono i mesi di servizio prestato. Le frazioni di mese non superiori ai 15 giorni non saranno calcolate, mentre saranno considerate come mese intero se superiori ai 15 giorni.". Added: more_than 15 (the file applied the engine default, at least 15 days). |
| 2026-10-31 | claude-opus-5-5 (ai) | The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text. | corrected | Art. 44 of the CCNL 18.9.2014 (pp. 25-26, OCR of the signed scan): comporto 9 months of one illness and 10 months within the 24 months before; integration to 100% of the net pay from day 1 for at most 180 days in the calendar year. The file kept 180 days of one illness as the comporto: corrected (max_duration_days 274, a window of 24 months and 304 days, integration ending on day 180 of the illness). |
| 2026-11-05 | claude-opus-5-5 (ai) | Ferie, permits and their settlement: arts. 21 (PDF p. 12), 23-24 (p. 13) and 34 (p. 19) of the 2014 scan, read by a separate research session on the OCR and checked again on a new OCR; the renewals of 2022 and 2025 read for amendments. | corrected | Art. 24: 22/26 days by the days of the week, twelfths with the month over 15 days: work_rules.leave_rules.<br>Art. 23: 32 hours of ex festività, month of 15 days or more; art. 21: 16 hours of permits in twelfths; art. 34: daily pay /22 or /26, hourly /173. |
| 2026-11-05 | claude-opus-5-5 (ai) | Art. 18 (p. 11) of the CCNL of 18 September 2014 (OCR of the scan) and the renewal of 27 October 2022 (p. 2). | corrected | EBNA (EUR 11.65 a month, or EUR 30 on 13 months unpaid) and SAN.ARTI. (EUR 10.42 a month, or EUR 25 on 13 months unpaid) were not modelled. |
| 2026-11-06 | claude-opus-5-5 (ai) | Art. 23 (p. 13) of the CCNL of 18 September 2014, OCR of the signed scan. | corrected | The ex festività not used by 30 September of the next year lapse and are paid: the engine carried them to the end of the employment. |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 8 values read identically by both readings and equal to the file. |
| 2026-11-08 | claude-opus-5-5 (ai) | FSBA ordinary contribution, art. 3 of the 2024 regulation, read on the text layer (analysis by a separate model session). | corrected | Added parameters.solidarity_fund FSBA: 0.45%+0.15% up to 15 employees, 0.75%+0.25% above, on the INPS base, fixed terms included.<br>Closed health_and_bilateral_funds (FSBA was its only remediation). |
| 2026-11-14 | claude-opus-5-5 (ai) | INPS circ. 140/2012 par. 3.3 on the apprentice contribution, against the research of a separate model session. | confirmed | The cuneo reductions (0.91) do not apply to apprentices: the artigianato apprentice rates of the bundle are confirmed. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 39 table, PDF p. 22, read on the page image. | confirmed | Level 2 scatto 26.85 confirmed on the signed table. |
| 2026-11-15 | claude-opus-5-5 (ai) | IND_FUN instalments and apprenticeship percentages against the 2014 text and the 2025 renewal, from the research of a separate model session. | corrected | IND_FUN enters every contractual institute: 13 instalments.<br>The 2025 renewal leaves art. 58 point 7 unchanged. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: travel.<br>Left out: none.shift_work: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: travel: kind none applied by hand; none.shift_work: skipped. |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: travel: kind none applied by hand; none.shift_work: skipped. |
| 2026-12-05 | claude-opus-5-5 (ai) | Night, holiday, Sunday, rest-day and shift supplements against the signed text. | corrected | The file had no supplement band. |
| 2026-12-05 | claude-opus-5-5 (ai) | The INPS rates of the artigianato employees against the INPS tables of 2007 and 2013 and circ. 70/2023. | corrected | The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). |
| 2026-12-07 | claude-opus-5-5 (ai) | Arts. 20-22, 34, 35, 37-39 and 62 and the normativa quadri of the CCNL 2014, art. 35 and 37 of the accordo 2022 and the tables of the renewal 2025, read on the cited PDFs by sha256. | corrected | The tabellare of 2022-2024 of every level: level 5 as printed, the others reparametrised on the signed endpoints of 1 March 2017 and 31 December 2025 (levels 3 and 3S move by one cent).<br>The indennità speciale of art. 37 is owed to every level and was not paid: added (IND_SPECIALE).<br>Art. 62 cash handling (3%) and collection (5%) added as role allowances.<br>Overtime and ordinary night and holiday premiums are on the hourly tabellare (art. 22); seniority, quadri allowance and daily quota re-sourced on the signed 2014 text. |
| 2026-12-10 | claude-opus-5-5 (ai) | Art. 44 (signed scan of 18 September 2014, p. 26, OCR): the 180 days of integration over the calendar year. | corrected | The integration stopped at day 181 of each illness (tier from month 7 at 0); art. 44: 'Le integrazioni di cui sopra saranno corrisposte per la durata massima di 180 giorni nell'anno solare (1° gennaio — 31 dicembre)'. Now integration_year_days 180: the sick days of every illness of the calendar year are summed, and an illness that crosses 1 January is integrated again in the new year.<br>Comporto unchanged: 274 days of one illness, 304 within 24 months. |
| 2026-12-11 | ai (ai) | Art. 37 of the 2014 CCNL (PDF p. 22) and the 2022 renewal (PDF pp. 27-28), IND_SPECIALE after 1 December 2024. | confirmed | 2014 p. 22: 'A decorrere dal 1° ottobre 2014 verrà corrisposto a titolo di indennità speciale un importo mensile differenziato per ciascun livello retributivo'. 2022 p. 28 prints '5 88,17' from 1.12.2024, but leaves the other level cells blank: the existing status derived and reparametrisation transformations for levels 1, 2, 3S, 3, 4 and 6 correctly do not claim those values are printed; no value changed. |
| 2026-12-11 | claude-opus-5-5 (ai) | Documentation correction for the already encoded ex-festivita carry deadline, art. 23, PDF p. 13. | corrected | The source scan's OCR confirms unused permits expire and are paid at the current global remuneration after 30 September of the following year. The existing permit_deadline with carry_fixed already encodes this; only the stale limitation note changed. Rome and extra flexibility hours remain outside that rule. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of arts. 49 and 50 of the CCNL of 2014 and of art. 50 of the renewal of 17 December 2025. | corrected | The notice was not encoded: the operai days change for acts from 1 February 2026, now a band window of the act date.<br>Levels 3 and 4 hold impiegati d'ordine and operai (2025 art. 15: 'lavoratori con mansioni impiegatizie inquadrati al 3° e 4° livello'): their category is now left to the worker. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>The tables of 2024 are tranches of the renewal of 27 October 2022 and are part of the minimo before the renewal. |
| 2026-12-23 | claude-opus-5-6 (ai) | The una tantum of the renewal of 17 December 2025, pp. 6-7, read on the page images. | corrected | The one-off of 2026 was missing: 52.00 in February and 52.00 in June, 36.40 to an apprentice, and the installments left with the last pay of a worker who leaves. |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the cash allowance belongs to a common job of the level. | corrected | Art. 62 (p. 36): handling cash, and collecting bills and invoices. The job lists (pp. 8-9) name no cashier and no collector, at any level.<br>At the levels 1, 2, 3S, 3, 4, 5, 6 a run without the roles has a notice in place of a block. No amount changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | The amounts of 2022-2024 of every level, the special allowance, the function allowance, the category of the levels, the bilateral and health funds. | corrected | Art. 37: the verbale integrativo of 2 November 2022 (p. 4) prints the special allowance of every level. Levels 1, 2, 3S, 3 and 4 were too high: 127.92, 109.42, 105.52, 97.27 and 88.90 become 126.55, 108.58, 104.86, 96.81 and 88.73 from November 2022; 134.29, 115.25, 111.18, 102.74 and 94.06 become 131.55, 113.58, 109.86, 101.81 and 93.73 from December 2024. Levels 5 and 6 were right.<br>Art. 35: the same verbale (pp. 1-3) prints the 21 tabellari of 2022-2024. Two were a cent too high: 3S from November 2022 (1363.52, now 1363.51) and 3 from July 2023 (1349.60, now 1349.59).<br>Normativa quadri point 6: the 25.82 went to every worker of level 1; it goes to the quadri alone, and level 1 admits an impiegato.<br>Art. 16: level 3S is a foreman who works 'manualmente'; it was held as an impiegato and is an operaio.<br>Art. 18: the fixed terms of at least 12 months at the start are enrolled in SAN.ARTI. too.<br>Art. 39: the seven increments every 24 months are those of the signed table; no amount changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | Clauses the file had no rule for: part-time extra hours, work injury, maternity, parental, marriage and gender-violence leave. | corrected | Art. 26: supplementary work of a part-timer had no band, so the run refused it; 22%, and 25% from 17 December 2025, on the tabellare.<br>Art. 25 d): the hours moved or added under an elastic clause take 10%, 15% with the short notice of an emergency, on the whole hourly pay.<br>Art. 44 (pp. 26-27): a work injury is paid at 100% of the net pay from the first day; the file had no rule, so the run paid the 60% of the law for three days and nothing after.<br>Art. 45: 25 April, 1 May and 4 November reach 100% in the maternity, paternity and parental leave.<br>Art. 12 bis: three more months at 70% after the leave for gender violence. Art. 57: the marriage leave INPS refunds in part. |
| 2026-12-24 | claude-opus-5-6 (ai) | Clauses with no data: flexible weeks, bank of hours, hourly allowances of art. 62, moved rest day, probation, fines, study, pension fund, base level. | corrected | Art. 21 (p. 12): 10% on the hours over 40 of a flexible week, eight permit hours more in that year, and the sixteen permit hours of each year paid in December when not taken; the file kept them open with no payment before the end of the employment.<br>Arts. 20 and 22 (pp. 11-12): the hours worked on a holiday, on the rest day and on the sixth day were paid at the hour of the tabellare; the clause pays them at the whole hourly pay and the premium alone on the tabellare: eight hours of a level 5 in March 2026, 60.35 before, 66.79 now.<br>Art. 28 (pp. 17-18): banked overtime becomes hours with its premium and 5% more.<br>Art. 30 (p. 18) and art. 62 (pp. 36-37): 7% of a day for a rest day moved late, and five hourly allowances in lire.<br>Art. 31 (p. 18): the superminimo and the ad personam are in the hourly pay; the file did not say so and the run refused the overtime of a worker who had one. The daily pay of a week of five days, a 22nd (art. 34), was not marked as verified and stopped a daily allowance.<br>Arts. 49, 50 and 51 (pp. 29-30): a closed list of the elements of the TFR. The indemnity of the ferie and of the permits left was in the base: a level 5 leaving on 31 March 2026 had 1,937.03 for the month in place of 1,783.28. The indemnity of the notice of impiegati and 3S was out of it: at level 1, two months, 4,062.16 more in the base.<br>Art. 58 point 7 of 2022 (p. 21): the pay of an apprentice was not held to the net pay of a worker of the level: in the fourth year at level 5, 1,304.97 of tabellare before, 1,255.41 now. Point 4 (p. 18): an apprentice dismissed in the probation is paid the hours worked.<br>Art. 58 of 2022 (pp. 19-21) and point 7-bis of 2025 (p. 5): the pay did not become that of the qualified worker at the end of the training (level 3 after three years, 1,283.48 of tabellare in March 2026 in place of 1,371.73); the net cap reaches the worker kept on for the year of the lower contributions; the training before 1 January 2026 was counted for the increments (level 5 hired in March 2022: 12.00 a month, none due).<br>Art. 44 of 2014 (p. 25): a missed check takes the integration of the first ten days away; the run refused the case.<br>Art. 23 (p. 13): the patron saint day on the weekly rest day is paid as the other holidays of the list; it was left out. The hours of the abolished holidays left are paid by the hour, not by the day of a week of five days.<br>Read again on the text and confirmed: art. 23 (holidays on the rest day), art. 34, art. 36 of 2022 (EDAR), art. 38, art. 58 point 7-bis and the una tantum of 2025.<br>Art. 32 (pp. 18-19): 1% and 1% to Fon.Te. on the tabellare. Art. 58 point 7 (2022, p. 21): the net cap of the apprentice.<br>Arts. 14, 15, 16, 38, 47, 51, 55: study hours, probation, the nine months at level 6, 20 December, fines, elements of the TFR, recall to arms. |
| 2026-12-24 | gpt-6-sol (ai) | The pay clauses of the three agreements in force and art. 3 of the FSBA regulation, in 57 questions of four groups, the last on the INPS rates of the apprentices (circ. 108/2018 par. 3.1-3.4 and 140/2012 par. 3.3) and on the dates of the renewals, on the plain text of the pages without the signature pages, without the data nor our reading. Its answers were compared with the data by claude-opus-5-6 and each difference settled on the text. The amounts of the supplement of 2 November 2022 (28 tabellari and 14 special allowances) were read by a local OCR program, cell by cell, and the reader had the text of the 14. | confirmed | MATCH: every amount of level 5 asked for March 2026 and the tabellare of the seven levels, the increments, overtime, night, holiday, rest-day and sixth-day work, extra hours of a part-timer, notice, una tantum, cash and collection, fine, funds. No amount changes.<br>DIFFERENT, kept: the increment of level 4, 19.50 for the reader on a line the OCR of p. 22 had damaged ('issoeuRo'), is 18.59 in the file, on the page image and in the OCR of the other signed copy.<br>DIFFERENT, kept: the worker kept on after the training at level 3, 1,426.09 at once for the reader and 1,371.73 for a year in the file: art. 58 point 7 (2022, p. 21) extends the limit on the net pay to the 'lavoratore ex apprendista che continui a godere del più favorevole regime contributivo', words the reader did not weigh.<br>DIFFERENT, kept: who was qualified on 1 March 2024 counts the increments from that day for the reader (none in March 2026) and from the hire in the file (42.34 at level 3), the reading declared in the rule.<br>AMBIGUOUS in the text, our reading declared in each rule: the special allowance of an apprentice, whole or by the share of the period; the base of the 10% of a flexible week; a 3 Super, foreman who works with his hands but in the table of the notice of the impiegati; the notice indemnity in the TFR base; the limit on the net pay with or without the special allowance.<br>MATCH: 11.61% for the employer of an apprentice, 3.11% and 4.61% in the first two years up to nine employees, 5.84% for the worker, the cuts of L. 388/2000 and L. 266/2005 not due; renewals signed on 27 October 2022 and 17 December 2025. NOT ASKED: the INPS rates of the other workers, which a payroll program holds equal in a row of its own (26.93% and 9.19%).<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 37 to 32, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes, levels, levels.base_salary, levels[*].base_salary, parameters.health_funds). With them go 6 of the 17 ids of rechecks, whose list the entry no longer covers: 2026-11-14-ai-artigianato-apprentice-inps, 2026-11-15-ai-pulizia-artigianato-confartigianato-quadri-apprentices, 2026-12-07-ai-pulizia-artigianato-confartigianato-completeness, 2026-12-11-ai-pulizia-leave-note, 2026-12-16-ai-pulizia-artigianato-notice, 2026-12-24-ai-pulizia-artigianato-confartigianato-signed-tables. |
| 2026-12-25 | claude-opus-5-6 (ai) | The pay a firm outside the EBNA owes in place of the contribution: art. 7 punto 4 (PDF p. 5, page image) and the one for SAN.ARTI., art. 18 (p. 11). | corrected | The 30.00 a month of the EBNA was paid as a sum apart: ten hours of overtime, the ratei of an indemnity and the leave left did not hold it. It is now pay of the month: ten hours of March 2026 at level 5 are 1.74 more. The 13th stays 30.00 and the TFR leaves it out.<br>Art. 18, the 25.00 for SAN.ARTI., was a sum apart too. It is now pay of the month, out of the TFR: the clause calls it E.A.R. 'così come previsto dal presente CCNL', the element art. 7 defines. A declared reading. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed, art. 7 (p. 5): the 30.00 are in the hour of overtime, 104.08 for ten hours, and not in the base of the 25%; in the 13th once, in the ferie not taken, the notice and the sickness; out of the TFR; 15.00 at half time and 22.50 for an apprentice at 75%.<br>OPEN, art. 18 (p. 11): the clause of the 25.00 for SAN.ARTI. does not repeat those words. The reader finds better grounded, as the file does, that they are in the retribuzione globale mensile of art. 31 (p. 18), 'ogni altro compenso comunque denominato, corrisposti con carattere di continuità': 103.79 for ten hours in place of 102.34, 0.96 a day of ferie, 25.00 a month of notice. |
| 2026-12-25 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | One hour of absence, until now refused without AbsenceEvent.hourly_rate, deducts 1/173: 8.35 at level 5 in April 2026. Eight hours of one date stop at the 1/22 of a five-day week, 65.65, not 66.79.<br>Declared as our reading: no clause stops the hours of a date at the day; the other reading and its amount are in the note of the rule.<br>A search of the OCR text of the 2022 renewal finds no clause on an absence of some hours. |
| 2026-12-25 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | confirmed | MATCH: the hour is the monthly pay over 173 (art. 34, p. 19): on 1,720.00 it finds 9.94 for one hour, 29.83 for three and 79.54 for eight at the hourly quota.<br>MATCH: the day of a five-day week is the 1/22, 78.18; six days a week have the 1/26.<br>MATCH: art. 56 (p. 31) lets the employer leave short leave unpaid and gives no amount; no clause it read stops the hours of a date at the day or says which of the two amounts applies: both are declared in the file as our reading.<br>DIFFERS: for a part-timer on half the hours it lists two amounts for a whole day, 39.09, the 1/22 of his pay, and 19.88, his halved pay over the undivided 173 for each of four hours. The second one halves the pay twice; the engine takes the 1/22 of his pay and says that it reads his part-time as horizontal. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: pulizia artigianato (4 packets, 57 questions; blind); pulizia pay tables and EBNA (1 packet, 3 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. Added at 11:46: a blind reading of the points that were left out (packet leftovers-9, one question each). | corrected | parameters.health_funds, EBNA: the first report gave 10.42 a month from the text of 2014 and the entry called it a match. Read again on the agreement of 17 December 2021: 11.65 for twelve months, as in the file. The difference, 1.23 a month, was of the firm.<br>The entry of 24 December says that the seven levels match in March 2026: its report has six. The table was read again whole: 77 steps of 77 are the same.<br>Names of earlier entries that the file no longer has, listed here under the current one: parameters.renewals (was renewals); work_rules.sickness_rules (was work_rules.sickness_rules.tiers).<br>Note 7: the second model reads the 5 and the 10 euro as one after the other; they are both on the amount of 2014, as its own quotation of the table shows (1,126.55 and 1,131.55). Note 19: art. 49 for an operaio of level 1 or 2 is not in the words; the file gives it, in favour of the worker, and declares it.<br>INPS RATES, read blind: the tables of 2007 (circ. 136/2007, p. 14) and of 2014 (circ. 194/2014, Tabella 4.1) give the same figures: worker 9.19, employer 26.93 for an operaio and 24.71 for an impiegato; Fondo di garanzia 0.20 (circ. 70/2023). The second model finds no table of the sector after 2014: the continuity to 2026 is our decision, not on a page. The words of the note were corrected, no value changed. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1` | Quadri e impiegati direttivi | € 1,884.88 | 2029-12-01 |
| `2` | Impiegati di concetto | € 1,727.83 | 2029-12-01 |
| `3S` | Capisquadra di più squadre (3° livello super) | € 1,674.70 | 2029-12-01 |
| `3` | Impiegati d'ordine, operai specializzati | € 1,617.33 | 2029-12-01 |
| `4` | Impiegati d'ordine, operai qualificati | € 1,528.89 | 2029-12-01 |
| `5` | Operai comuni | € 1,479.97 | 2029-12-01 |
| `6` | Guardiani, uscieri, custodi | € 1,425.64 | 2029-12-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 30.47 |
| `2` | € 26.85 |
| `3S` | € 23.76 |
| `3` | € 21.17 |
| `4` | € 18.59 |
| `5` | € 17.04 |
| `6` | € 15.49 |

## Apprenticeship

**1-gruppo-4anni-L5** (type: `percentage`)  
Destination levels: `5`  
percentage: 1.00

**2-gruppo-3anni-L3S-L3** (type: `percentage`)  
Destination levels: `3S`, `3`  
percentage: 0.90

**3-gruppo-18mesi-L4-L5** (type: `percentage`)  
Destination levels: `4`, `5`  
percentage: 0.90

**4-gruppo-impiegati-30mesi-L4-L2** (type: `percentage`)  
Destination levels: `4`, `3`, `2`  
percentage: 0.90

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
    A thirteenth or a fourteenth paid by a run of its own is contributed on its pay, and the ordinary run of the same month is still raised to the minimum daily pay of D.L. 463/1983 art. 7 c. 1 when it is below it. No source found says for every employee whether the extra month counts toward the minimum of the month it is paid in. Reading not taken: it counts, as INPS circ. 196/1995 says for the Fondo Volo, so all or part of the raise of the ordinary run is not due and the contributions shown are too high. The same holds for the ratei paid with a month, by consent or at the end of the employment, for the leave left and for the notice indemnity: they are added to the month raised by itself, and the notice of the run states the base of the other reading (full-time workers who leave on 31 March 2026, at every level of every CCNL whose full month is below the minimum: from 0.09 to 38.81 euros for the worker, the most at level I1 of sistemazioni-idraulico-forestali-impiegati, and from 0.30 to 116.88 for the employer, the most at level VI of vigilanza-privata-federdat-gpg; in the files of tier production at most 26.00 and 81.17, at level 1 of autoscuole-unasca). Two texts lean toward the reading not taken for the ratei paid every month and do not settle it: the UniEmens technical document 4.33 of 29 September 2026, pp. 46 and 54, lets RetribTeorica, brought up to the minimum, hold the extra months already in the monthly pay, for the unemployment benefits; INAIL circ. 25/2026, p. 14, counts the extra months in the contractual hourly pay of a part-timer, compared with the hourly minimum, for the INAIL premium. The base of the run of the extra month is the same in both readings. Largest difference measured in 2026 (full time, no apprentices): sistemazioni-idraulico-forestali-impiegati level I1, June and December, 438 euros of base each, 38.72 for the worker and 112.26 for the employer.

    **Applies when:** `inps_employee` applies; the run takes the engine code path.

    **Remediation:** Closed as a declared reading, not by a source: general criterion for a silent text. The run of the extra month and the raised ordinary run carry the notice inps_minimum_base_extra_month, which does not block. An INPS text for every employee that counts the extra month in its month would lower the raise of the ordinary run. A run that adds pay to a month already paid by another run (an adjustment, a settlement after the last month) stays blocked, since there the reading can move the base of the run.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://ce-mu.it/rapportolavoro/contratti/cms_magazine/uploads/Pulizia_Artigianato_Accordo_Rinnovo_27.10.22.pdf | tabella_retributiva | 2022-10-27 | [↗](https://ce-mu.it/rapportolavoro/contratti/cms_magazine/uploads/Pulizia_Artigianato_Accordo_Rinnovo_27.10.22.pdf) |
| Verbale di accordo integrativo dell'ipotesi di accordo di rinnovo del CCNL imprese artigiane di pulizia, 2 novembre 2022 (scansione firmata) | tabella_retributiva | 2022-11-02 | [↗](https://www.informaimpresa.it/wp-content/uploads/2022/11/Verbale-integrativo-2.11.2022-Tabelle-retributive-5a5.pdf) |
| https://www.informaimpresa.it/wp-content/uploads/2025/12/Rinnovo-CCNL-servizi-di-pulizie_17.12.2025.pdf | tabella_retributiva | 2025-12-17 | [↗](https://www.informaimpresa.it/wp-content/uploads/2025/12/Rinnovo-CCNL-servizi-di-pulizie_17.12.2025.pdf) |

??? note "Coverage notes"
    Salary model: CONGLOBATO. Contingenza and EDR conglobated into the tabellare from 1 October 2014 (CCNL 18 settembre 2014, art. 35). The monthly pay of a level is the tabellare plus the indennità speciale of art. 37 (IND_SPECIALE), plus the indennità di funzione of the quadri at level 1.
    
    hourly_divisor: 173 (CCNL of 18 September 2014, PDF p. 19: 'La retribuzione oraria si ottiene dividendo la retribuzione mensile per 173'), on 40 hours a week (p. 11).
    
    additional_months: 13, the tredicesima of art. 38, paid by 20 December.
    
    Seniority: 5 biennial increments (art. 39, CCNL 18 settembre 2014, PDF p. 22): 1=30.47, 2=26.85, 3S=23.76, 3=21.17, 4=18.59, 5=17.04, 6=15.49 EUR. The renewal of December 2025 extends the increments to the apprentices from 1 January 2026.
    
    CNEL CODE: K521, archive of the CNEL, deposits 435 (2014), 154641 (2022) and 239729 (2025).
    
    The tranches of the renewal of 2025 and those of 2022 are printed for every level: the latter in the verbale integrativo of 2 November 2022 (pp. 1-3).
    
    GAP OF 2025: the renewal of 2025 names a 'periodo di carenza contrattuale (dal 1° gennaio 2025 al 31 dicembre 2025)' (p. 6) and its increases start on 1 January 2026. The tabellare has no tranche between 1 December 2024 and 31 December 2025; the una tantum of the renewal is for that year, for the workers in force on the day of the signature (pp. 6-7). The renewal prints the seventh tranche of December 2029.
    
    ART. 37 AND 62 (CCNL 18 settembre 2014, PDF pp. 22 and 36; verbale integrativo of 2 November 2022, p. 4): the indennità speciale of art. 37 is paid to every level, out of the tredicesima, in ferie, sickness, injury and TFR, part time in proportion (IND_SPECIALE): the amount of 2014 plus 5 euro from 1 November 2022 and 10 euro from 1 December 2024, as printed for each level. Art. 62 is distinct: 3% of the tabellare for normal cash handling with liability for errors (role maneggio_denaro) and 5% of the retribuzione base for normal collection with responsibility above lire 9.000 a day (role riscossione).
    
    IND_FUN (EUR 25.82 a month, normativa quadri point 6, CCNL 18 settembre 2014, PDF p. 10) goes to the quadri alone: a worker of level 1 with Employment.category quadro, or the role quadro. 'Da computarsi su tutti gli istituti contrattuali': it enters the tredicesima (art. 38: 'pari alla retribuzione mensile globale'); months_per_year 13.
    
    Apprenticeship percentages of art. 58 point 7 (accordo 27 ottobre 2022): the renewal of 17 December 2025 (PDF p. 5) reads 'Art. 58 — Apprendistato Professionalizzante omissis' and adds only point 7-bis (seniority increments of the apprentices), so the percentages stay.
    
    LEVEL 2 SCATTO: 26.85 EUR, read on the signed table of art. 39 (CCNL 18 settembre 2014, PDF p. 22, scanned: '2° 26,85 EURO').
    
    APPRENTICE INPS RATES (artigianato): 10% of L. 296/2006 art. 1 c. 773 plus the 1.61% NASpI and integrativo, 11.61% for the employer (3.11% and 4.61% in the first two years of a firm up to 9 employees) and 5.84% for the worker. The 0.91 reduction of the artisan employers does not apply to apprentices: 'sul contributo per gli apprendisti non trovano applicazione le riduzioni del cuneo contributivo di cui alle leggi n. 388/2000 e n. 266/2005' (INPS circ. 140/2012 par. 3.3, https://servizi2.inps.it/servizi/Bussola/VisualizzaDoc.aspx?sVirtualURL=/Circolari/Circolare%20numero%20140%20del%2014-12-2012.htm, sha256 67d04317e66825fdb2cf6aa0b3106e644d76461e3e6ec17cd456b307948701a7). The wage-integration contribution of the sector is the FSBA, paid outside INPS (F24, code EBNA), not part of the INPS employer rate.
    
    TEXTS OF 2022: the renewal of 27 October 2022 and the verbale integrativo of 2 November 2022, with the pay tables of every level.
    
    Fonte accordo rinnovo 2025 (17 dicembre 2025): the tabellare of every level at 31 December 2025 and the tranches from January 2026 to December 2029, read on the scanned pages.
    
    APPRENTICESHIP TRACKS (accordo of 27 October 2022, PDF pp. 19-20): the text sets the length by the job, and by the level (4 to 2) only for the impiegati; the levels of the tracks of the other groups are a reading of the jobs. A level with several candidate tracks (L5: tracks 1 and 3; L4: 3 and 4; L3: 2 and 4) raises OutOfScopeError ambiguous_track unless Apprentice.track names the track.
    
    OVERTIME (CCNL 18 settembre 2014, artt. 20-22, PDF pp. 11-12): overtime is the work beyond the 40 contractual hours of the week, paid at the global hourly pay plus 25% (day), 50% (night), 65% (holiday) or 75% (night holiday) of the hourly tabellare: one rate from the first hour, so no weekly tier applies. The 200 hours a year limit what the employer may ask, not the pay. The flexible week of art. 21 (up to 48 hours, +10% and compensatory rest) needs a written agreement: hours beyond 40 without one are overtime.
    
    LEAVE (artt. 21, 23, 24, 34 of the 2014 text): 22 days of ferie on five days, 26 on six (Employment.full_time_week_days), in twelfths with the month over 15 days; 32 hours of ex festività (month of 15 days or more), usable until 30 September of the next year and then paid; 16 hours of permits (art. 21), paid when unused. At termination a day of ferie is the monthly pay over 22 (26 on six days), an hour of permits over 173. The 30 September deadline and payment are modelled by leave_rules.permit_deadline.carry_fixed. In a year with a flexible week the permits are 24 hours, not 16 (art. 21). For Rome art. 23 keeps the 4 days of rest although 29 June, its patron saint, is a holiday again: the same 32 hours.
    
    APPRENTICE SENIORITY (Art. 58 point 7-bis of the renewal of 17 December 2025, p. 5): from 1 January 2026 the apprentices mature the increments at 6 euro each, not scaled by the apprenticeship percentage; none before, art. 39 of 2014 leaving them out. For who was still in training on 1 January 2026 the run takes the months before it out of the service it counts from the hire (seniority_increments.apprentice_counted_from), also after the qualification, when the increments take the amounts of the final level. It knows the training only from the Apprentice contract: a caller who states such a worker as Permanent must state the seniority from 1 January 2026. Who was qualified before that day keeps the service from the hire (declared reading).
    
    TERMINATION NOTICE: art. 49 (PDF p. 29: impiegati and the workers of level 3S, months by service from the middle or the end of the month) and art. 50 (PDF p. 29: operai, 6/8/10 days for acts to 31 January 2026, 12/16/20 from 1 February 2026). Levels 3 and 4 hold impiegati and operai: Employment.category selects the ladder. A worker of level 3S takes the notice of art. 49 by its words. The file gives it to whoever is at levels 1 and 2 too: a reading in favour of the worker, as art. 50 names the operai without a level.
    
    INPS RATES: the employer and worker rates of the artigianato come from the INPS tables of 2007 (circ. 136/2007, allegato 2) and 2014 (circ. 194/2014, allegato 1, Tabella 4.1), with the Fondo di garanzia TFR at the 0.20% of circ. 70/2023. No INPS table of the sector later than 2014 was found: that the same rates hold in 2026 is a maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). The contributions of every run rest on them.
    

## Raw data

The contract file this page is generated from: [`agreement/pulizia-artigianato-confartigianato.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/pulizia-artigianato-confartigianato.json).

## Usage example

```python
--8<-- "docs/examples/agreement/pulizia-artigianato-confartigianato/example.py"
```
