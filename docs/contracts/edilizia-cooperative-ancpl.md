# CCNL Edilizia — Cooperative (ANCPL/Legacoop/Confcooperative/AGCI)

| | |
|---|---|
| **CNEL code** | `F016` |
| **Sector** | Edilizia |
| **Family** | `edilizia` |
| **Tax sector** | `edilizia` |
| **Last renewal** | 2025-02-21 |
| **Workers (est.)** | ~90000 |
| **Ruleset version** | `2026.1` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - ANCPL-Legacoop Costruzioni
    - Confcooperative Lavoro e Servizi
    - AGCI
    - FILLEA-CGIL
    - FILCA-CISL
    - FENEAL-UIL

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
| **Rule provenance** | 121 verified / 4 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-02-21 |
| **Last review** | 2026-12-27 |
| **Latest salary tranche** | 2027-03-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | corrected | Art. 96 - Tredicesima mensilità (p. 96): "Nel caso di inizio o di cessazione del rapporto di lavoro nel corso dell'anno devono essere corrisposti tanti dodicesimi dell'ammontare della 13a mensilità per quanti sono i mesi di servizio prestato presso l'impresa. La frazione di mese non superiore ai 15 giorni non va considerata mentre deve essere considerata come mese intero la frazione di mese superiore ai 15 giorni.". Added: more_than 15 (the file applied the engine default, at least 15 days). |
| 2026-11-07 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 2 values found verbatim on the cited pages and marked verified; 30 left as they were (derived or not on a text page). |
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 2 values found verbatim on the cited pages and marked verified; 30 left as they were (derived or not on a text page). |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 24 values read identically by both readings and equal to the file. |
| 2026-11-10 | claude-opus-5-5 (ai) | Historical cohort and frozen valuation in Art. 98 of the 2000 text; no inference about continued force in the current agreement. | corrected | Art. 98 (PDF p. 97) limits the annual award to clerical employees already at 20 years' uninterrupted actual service on 30 April 1982. The frozen Art. 80 items 1–14 pay and whole-month fractions on non-disciplinary departure cannot be inferred from current pay; the cohort may still be employed in 2026. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[1:day_shift], bands[2:night_shift], bands[5:holiday], bands[6:night_holiday], bands[7:sunday].<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[3:night]: work/role/rate not applicable (guardiano); bands[4:night]: quote skipped; travel: kind delegated applied by hand. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (Accordo apprendistato, Apprendistato professionalizzante, PDF p. 89): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant CONTINGENZA = true: Ex indennità di contingenza inclusa esplicitamente nella base percentuale.<br>apprenticeship_pct_relevant EDR = true: EDR incluso esplicitamente nella base percentuale.<br>apprenticeship_pct_relevant INDENNITA_FUNZIONE = false: Indennità quadro estranea alla base percentuale e alle qualifiche apprendibili; non dovuta ad apprendisti non quadri.<br>Clause: Il trattamento economico degli apprendisti non può essere inferiore alle sottoindicate percentuali della retribuzione
calcolata su minimo di paga base o stipendio mensile, ex indennità di contingenza, indennità territoriale di settore per gli
operai o premio di produzione per gli impiegati, EDR, eventuale elemento variabile della retribuzione, riferita al livello per
il quale è finalizzato il rela |
| 2026-12-04 | claude-opus-5-5 (ai) | Rules cited from consulting sites moved to signed texts or official tables of the signatories; quotes located by sha256 and page by a pi job. | corrected | Contingenza of level I corrected from 513.60 to 513.73 (Fillea table 2025-2027, p. 1, rows sum to the total).<br>33 provenance blocks moved to signed sources.<br>Left as they were (10): /parameters/seniority_increments/provenance, /levels[0]/fixed_allowances[0]/provenance, /levels[8]/fixed_allowances[0]/provenance, /levels[8]/fixed_allowances[1]/provenance, /levels[9]/fixed_allowances[0]/provenance, /levels[9]/fixed_allowances[1]/provenance, /work_rules/time_supplements/overtime_bands[0]/provenance, /work_rules/time_supplements/overtime_bands[1]/provenance, /work_rules/time_supplements/overtime_bands[2]/provenance, /work_rules/time_supplements/overtime_bands[3]/provenance |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority. | corrected | The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount). |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta basis from a pi proposal with its quote checked on the signed text. | corrected | The file had no travel allowance and no basis for its absence. |
| 2026-12-05 | claude-opus-5-5 (ai) | Whether the hours of the supplements are paid on top of the monthly pay, against the signed text. | corrected | 5 bands had no hours_paid_apart. |
| 2026-12-07 | claude-opus-5-5 (ai) | Operai and impiegati of the cooperative text: the hourly pay of the operai with the 4.95% and the 18.5% Cassa Edile accrual, the monthly payments by category, the hourly base, the overtime and supplement bands by category, the absence days, the APE and the premio fedeltà, against the signed 2000 text and the 2008 renewal. | corrected | additional_months was an assumed 13 for every worker: the impiegati are owed 14 (Art. 96 tredicesima, Art. 97 premio annuo), the operai 12 with the ferie and the gratifica natalizia in the 18.5% of Art. 58.<br>The operai were paid by the month without the 4.95% riposi annui (Art. 46 bis) and the 18.5% Cassa Edile accrual (Art. 58, net 14.2% of Allegato C): now paid by the hour like edilizia-ance.<br>The overtime bands rested on a secondary web page and the supplement bands on corrupted OCR quotes scoped to levels 1-4, which pay the operai rates to the impiegati of those levels: the bands are now by category, the operai rates of Art. 59 (2008, read from the page image) and the impiegati rates of Art. 90 (night 34%, night overtime 47%, shift 11%).<br>The APE and the provincial Cassa Edile contributions are territorial funds the employer states; the premio fedeltà of Art. 98 is a 1982 cohort the employer states as a bonus (maintainer decision of 2026-12-07 (general criterion: closest existing input for a rare case)). |
| 2026-12-07 | claude-opus-5-5 (ai) | The Cassa Edile accrual and the riposi annui on the sick and injury days of the operai (Art. 58, Art. 66, Art. 67, Allegato C) and the sickness of the operai (Art. 66 as amended in 2004 and 2008) and of the impiegati (Art. 99), against the signed 2000 text and the 2004 and 2008 renewals. | corrected | The ruleset held no sickness rule: a sickness episode paid nothing to an operaio and deducted nothing from an impiegato. Art. 66 (operai: comporto of the 2004 renewal, coefficients of the 2008 renewal) and Art. 99 (impiegati) are now modelled.<br>The 18.5% Cassa Edile accrual and the 4.95% riposi annui were paid on the hours worked alone: the sick days within the comporto and the injury days now earn them at the Allegato C rates on the normal hours of the day.<br>A work injury of an operaio paid by the hour deducted the injury days from a pay already limited to the hours worked: the deduction is no longer posted for a worker paid by the hour.<br>The injury day is not named by Art. 67 for the 4.95%: maintainer decision of 2026-12-07 (general criterion: worker-favourable reading), paid on it like on the carenza days. |
| 2026-12-07 | claude-opus-5-5 (ai) | The daily injury treatment of the operai (Art. 67 Trattamento in caso di infortunio sul lavoro o di malattia professionale) against the text (text layer). | corrected | An injury of an operaio paid by the hour paid the statutory amounts only: the coefficients 0.2538 (from day 4 to day 90) and 0.0574 (from day 91) of the hourly base, on the weekly hours over seven for every day INAIL indemnifies, are now paid by the employer. |
| 2026-12-08 | claude-opus-5-5 (ai) | The INPS treatment of the sums paid to the Cassa edile (L. 153/1969 art. 12 c. 6, Normattiva HTML of the article in force from 1 January 1998, sha256 checked) and the enrolment of the operai only (CCNL cooperative text of 2000, Art. 73 (PDF p. 80), text layer). | corrected | The INPS base of an operaio was missing 15% of the Cassa edile contributions the employer states with a BilateralFundEvent; now added (parameters.cassa_edile_inps_base_share).<br>An impiegato is not enrolled with the Cassa: a BilateralFundEvent of an impiegato or of a run of no stated category adds nothing to the INPS base. |
| 2026-12-08 | claude-opus-5-5 (ai) | The 15% of the Cassa Edile sums on the quote di adesione contrattuale the caller states with a BilateralFundEvent, against the Cassa documents that leave them out (Alessandria note alla tabella operai of March 2026, p. 1; Brescia contributi of January 2026, p. 2; text layer, sha256 checked). | corrected | Every event of an operaio took the 15%, quote di adesione contrattuale included; now an event stated with in_cassa_edile_share false takes no share, so the quote keep their withholding and stay out of the INPS base (user decision of 2026-12-08). |
| 2026-12-10 | claude-opus-5-5 (ai) | The worker's share of the sums paid to the Cassa Edile in the INPS base (L. 153/1969 art. 12 c. 6, Normattiva HTML in force from 1 January 1998, sha256 checked, both sentences of c. 6 and c. 4 lett. f located verbatim), against the worked payslip of the Cassa Edile di Vicenza of March 2026 (PDF pp. 1-2, sha256 checked, text extracted with pdftotext). | corrected | The engine kept the worker's share of a Cassa Edile sum in the INPS base in full, already in the gross it is withheld from, and added 15% of it on top: 85% of it too much in the base. Art. 12 c. 6 subjects the sums 'a carico del datore di lavoro e del lavoratore versate alle predette casse ad altro titolo' at 15% only; the worker's share now leaves the base and enters at the share, on the provincial fund rates and on the BilateralFundEvent alike.<br>c. 6 is the special rule of the Casse edili: c. 4 lett. f keeps in the ordinary base the worker's quotas to the other casse, fondi and gestioni, and a sum out of the 15% (a line the provincial Cassa leaves out, the quote di adesione contrattuale) keeps the worker's share in the base in full.<br>The Cassa Edile di Vicenza example, p. 1: '( 2.598,58 - 7,89 + 19,84) 2.610,53', the 0.375% (7.89) deducted, the 15% of the 6.285% of Cassa rates (19.84) added, the quote di adesione contrattuale (4.63 and 13.05) not deducted; note (*): 'sommando alla retribuzione imponibile del mese l'importo derivante dalla moltiplicazione dei primi 4 elementi della paga per il coefficiente percentuale 0,56775%', which is 15% of 6.285% less 0.375%. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of arts. 72 and 101 of the CCNL text of 2000, unchanged by the renewals to 2025. | corrected | Arts. 72 and 101 (pp. 80, 98-99): the notice was not encoded; the days from the act to the middle or the end of the month add to the months of the impiegati. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 99 of the text of 2000 (PDF pp. 97-98): the seniority of the three points. | corrected | Corrected: 'fino a 2 anni compiuti', 'da oltre 2 anni fino a 6 anni compiuti' and 'superiore a 6 anni compiuti': 25 and 73 to 24 and 72 months.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: Art. 61 - Festività - Riposo settimanale, PDF p. 51-52. | corrected | Art. 61 point 3) of the coordinated text of 2025 lists 4 ottobre 'dall’anno 2026' and the Santo Patrono; a coincidence with a Sunday pays the monthly pay over 25, as art. 84 of the 2000 text.<br>The 4 November of the 2000 text was not read again. |
| 2026-12-23 | claude-opus-5-6 (ai) | The maternity top-up: Art. 81 - Tutela della maternità e della paternità, PDF p. 72 (page image). | corrected | The file had no maternity rule: the leave had the indemnity of the INPS alone, and the clause gives 100% of the pay. |
| 2026-12-24 | claude-opus-5-6 (ai) | Sanedil: rate, base, minimum hours and start for operai and impiegati. | corrected | The contribution of the employer to Sanedil was missing: 0.60% for the operai and 0.26% for the impiegati. |
| 2026-12-24 | claude-opus-5-6 (ai) | Ferie, permits and TFR of the impiegati and quadri, read on the images of the pages. | corrected | The ferie and the 88 hours of permits of the impiegati were missing: what was left at the end was not paid. |
| 2026-12-24 | claude-opus-5-6 (ai) | The renewal of 21 February 2025 and the minimo before it, for the 5% of L. 199/2025 art. 1 c. 7, read on the page images of the two signed agreements. | corrected | The renewal was not listed: a worker with employment income of 2025 up to 33,000 had ordinary IRPEF on the whole minimo and a provisional result.<br>The minimo before is that of 1 July 2023. At each of the eight levels it adds up with the tranche of 1 February 2025 to the table in force from that day (level 4: 1,376.29 + 109.20 = 1,485.49). The quadri take the minimo of their level; the renewal does not touch their 170.00.<br>DECLARED LIMIT: the 18.5% for ferie and gratifica natalizia and the 4.95% for the riposi, paid with the hourly pay of the operai, also rise with the minimo; the 5% is counted only on the increment in the minimo of the hours paid. |
| 2026-12-24 | claude-opus-5-6 (ai) | The elements the sick pay of the impiegati and quadri is made of, read on the page images. | corrected | Art. 99 measures it on nn. 1 to 9 of art. 80: the sick pay also held the mensa and the trasporto of a second-level agreement, which the clause leaves out.<br>DECLARED READING: the EDR is not in the list of the elements of pay nor in the one of what is left out; the sick pay keeps it, as the clause owes the 'intero trattamento economico'. The other reading takes 10.33 a month away.<br>OPEN, not encoded: no sick pay in probation, and its loss after a missed medical check (whole for ten days, half after), which this text also provides. |
| 2026-12-24 | claude-opus-5-6 (ai) | The base of the TFR, art. 36, read on the images of PDF pp. 46 and 47 of the CCNL of 2000; the later accords searched for a change of it. | corrected | Art. 36: 'la retribuzione annua da prendere in considerazione agli effetti del TFR è costituita esclusivamente dai seguenti elementi'. Neither list, operai or impiegati, names the EDR, which art. 36 bis on the same page names for the pension fund: it was in the TFR base, about 0.77 a month too much.<br>The accords of 2008, 2010, 2014, 2018, 2022 and 2025 were searched, five of them scans read by OCR, for the TFR, the EDR and art. 36: none changes that list. The accord of 2004 was not found.<br>DECLARED READING: the 13th month and the premio annuo are on the list and enter the base whole, with the EDR they are made of. The other reading takes 10.33 off each, 0.77 of TFR a time. |
| 2026-12-24 | claude-opus-5-6 (ai) | Injury of the impiegati (art. 100), sickness in the probation (art. 99) and after a missed medical check (art. 24), read on the page images. | corrected | The injury of an impiegato was paid at the statutory amounts alone: 60% of the waiting days and no top-up of the INAIL indemnity. Art. 100 gives the pay of the sickness.<br>A sickness in the probation was paid: art. 99 leaves it out.<br>A missed medical check stopped the run: art. 24 says what is lost.<br>OPEN, not encoded: art. 24 is for the operai too, for the pay of the firm and of the fund of the sector. Their sick pay is by hourly coefficients, on which the loss is not computed: a missed check of an operaio still stops the run. |
| 2026-12-27 | claude-opus-5-6 (ai) | Pay of the month: percentages of the operai, holidays and 4 November, overtime hour, part time, Saturday, scatti, Cooperlavoro and the national funds, against the signed texts from 2004 to 2025. | corrected | Level 1 had a scatto of 8.22 no text gives: removed.<br>The 4 November of the operai is paid by the hour, outside the percentages.<br>Injury days 1 to 3 take 2.97%, not 4.95%.<br>The national contributions and Cooperlavoro were missing. |
| 2026-12-27 | claude-opus-5-6 (ai) | Absences of the operai: illness, injury, probation, marriage leave, weather stops, against the text of 24 May 2004 and the renewal of 24 June 2008. | corrected | An illness in the probation was paid.<br>The days 1 to 3 of an injury had the 60% of the law alone; Art. 67 guarantees the whole pay.<br>The indennità territoriale was out of the sick and injury base.<br>The marriage leave and the weather stops had no rule. |
| 2026-12-27 | claude-opus-5-6 (ai) | Trasferta, transfers, hardship, rail sites, higher duties, apprenticeship, custodians, call-back, piecework, notice, probation, TFR, study, fines, dues and A.P.E., read clause by clause on the signed texts. | corrected | The hardship, the rail site, the trasferta, the transfers, the piecework, the study leave, the fines and the dues had no rule.<br>Level 8 was a destination of the apprenticeship.<br>The notice of the accord of 3 March 2022 was not in.<br>The custodians of row b) had no level. |
| 2026-12-27 | claude-opus-5-6 (ai) | The riposi annui absorbed by the shifts of six hours on six days, against Arts. 46 bis and 47 of the text of 24 May 2004. | corrected | The run paid the 4.95% whole in the weeks of these shifts: a fifty-second of the 88 hours is now absorbed, 19.22 a week at level 3. |
| 2026-12-27 | claude-opus-5-6 (ai) | The points a second model found wrong or incomplete in the whole reading of the agreement, settled on the texts of 2004, 2008, 2010, 2018 and 2022. | corrected | An operaio of level 5 or above had the notice in months of the impiegati: he has 7 or 10 working days (Art. 32, 2022 p. 18; Art. 43 names operai of those levels).<br>The premio di ingresso of 100 euro (2022 p. 10) was in no note and in no census row: added, stated by the employer.<br>The night rates of the operai, 28% and 12%, are in the table of 2008 p. 15, lost in its text layer and read on the image.<br>Wording of the notes on the apprentices' increments, the roles of the impiegati, the galleries, the injury in the probation, the sick pay past one illness and the base of the 0.10%. |
| 2026-12-27 | claude-opus-5-6 (ai) | Conditions the second model found missing in the notes when it read the corrected parts again: wording only, no value changed. | corrected | The conditions are written: least hours, areas, who has a sum, which article sets it. No amount moves. |
| 2026-12-27 | claude-opus-5-6 (ai) | The allowances for the handling of money and for the galleries at level 1 (Arts. 86, 88 and 101). | corrected | Art. 101 names impiegati of level 1: the two allowances, owed to the impiegati of any level, were missing there. |
| 2026-12-27 | claude-opus-5-6 (ai) | Sentences completed after the final reading of the rules and notes. | corrected | The final reading by a second model found these sentences incomplete or wrong: they now say what the pages say; no amount of a payslip moves.<br>The hours away of the operai in sickness, injury, maternity, paternity and gender-violence leave are in the TFR base at the pay of an hour worked (art. 2120 c. 3 c.c.): before, only the 18.5% of the days was. |
| 2026-12-27 | claude-sonnet-5-6 (ai) | What another model compared with the texts on 26 and 27 December 2026, with our values in view as statements to be tried: the text of 24 May 2004, the CCNL of 2000, the renewals from 2008 to 2025, the accord of 2019 on the apprentices, the tables of 2025 and two pages of the industry text. The list is of the names of the statements, fixed before each reading. Entry written at 08:25. | corrected | No amount of the pay tables was contradicted.<br>CORRECTED on its reading: the EDR out of a closed TFR list, the cassa 8% and the galleria at level 1 too, notes and census rows on the injury, the shifts, the notice and the travel.<br>CHOICE, declared in the notes with their size: the first three days of an injury whole (59.65 at most), the three extra months of several illnesses in full, the 6% of the six-day shifts at night too, the custodians, the 4.95% on the union hours.<br>NOT ON THE PAGES it had: the rates of INPS, INAIL and of the funds of the law, hashes, dates and addresses of the sources.<br>Written after its last reading, on its own words and not read again: the Sanedil 0.60% in the list of the contributions. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `D1` | Livello 1, lettera b) — custodi, guardiani, portinai, fattorini, uscieri e inservienti (art. 46 ter) | € 1,066.69 | 2027-03-01 |
| `8Q` | Livello 8Q — quadro senior | € 2,962.99 | 2027-03-01 |
| `8` | Livello 8 — impiegato direttivo senior / tecnico | € 2,962.99 | 2027-03-01 |
| `7Q` | Livello 7Q — quadro | € 2,484.90 | 2027-03-01 |
| `7` | Livello 7 — impiegato direttivo | € 2,484.90 | 2027-03-01 |
| `6` | Livello 6 — impiegato di concetto | € 2,133.34 | 2027-03-01 |
| `5` | Livello 5 — impiegato qualificato / caposquadra | € 1,812.16 | 2027-03-01 |
| `4` | Livello 4 — operaio super-specializzato / impiegato ordine | € 1,621.99 | 2027-03-01 |
| `3` | Livello 3 — operaio specializzato | € 1,508.81 | 2027-03-01 |
| `2` | Livello 2 — operaio qualificato | € 1,354.72 | 2027-03-01 |
| `1` | Livello 1 — operaio comune (manovale) | € 1,185.21 | 2027-03-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `2` | € 8.22 |
| `3` | € 8.99 |
| `4` | € 9.62 |
| `5` | € 10.46 |
| `6` | € 12.85 |
| `7` | € 13.94 |
| `7Q` | € 13.94 |
| `8` | € 16.53 |
| `8Q` | € 16.53 |

## Apprenticeship

**standard** (type: `percentage`)  
Destination levels: `2`, `3`, `4`, `5`, `6`, `7`  
percentage: 1.00

**lavorazioni_artistiche** (type: `percentage`)  
Destination levels: `2`, `3`, `4`  
percentage: 1.00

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

!!! note "cassa_edile_net_without_work · base_salary · impact yes · resolved"
    In a pay period without any hour worked (a month wholly of sickness or injury), the Allegato on the withholdings of the edilizia CCNLs (point 4: 'Il sistema convenzionale previsto dai punti precedenti non si applica per i periodi di paga nei quali non vi sia retribuzione diretta a carico del datore di lavoro per lavoro prestato per l'intero periodo (malattia e infortunio). Pertanto in tali casi le imposte ed i contributi effettivi sugli accantonamenti sono detratti dall'impresa dagli accantonamenti stessi.') accrues with the Cassa Edile the gross percentage less the real contributions and taxes on it, not the conventional net rate. The engine sets each accrual of such a run, once its contributions and IRPEF are known, to the gross percentage less its pro rata share of the employee contributions (over their base) and of the IRPEF of the period (over its taxable income), by maintainer decision of 2026-12-07; the worker's net pay keeps the rest.

    **Applies when:** `base_salary` applies; the run takes the engine code path.

    **Remediation:** Resolved: ccnl_engine.compensation.hourly.absence.services.attribute_accruals sets the accrual of a run without hours worked net of its real withholdings.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Verbale di accordo 21 febbraio 2025, rinnovo del CCNL edilizia industria e cooperative (archivio CNEL) | associazione | 2025-02-21 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/212523) |
| Verbale di accordo 3 marzo 2022, rinnovo del CCNL edilizia industria e cooperative (archivio CNEL) | associazione | 2022-03-03 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/148259) |
| Verbale di accordo 18 luglio 2018, rinnovo del CCNL edilizia industria e cooperative (archivio CNEL) | associazione | 2018-07-18 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/92946) |
| Verbale di accordo 1 luglio 2014, rinnovo del CCNL edilizia industria e cooperative (archivio CNEL) | associazione | 2014-07-01 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/92945) |
| Verbale di accordo 26 aprile 2010, rinnovo del CCNL edilizia cooperative (archivio CNEL) | associazione | 2010-04-26 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/61) |
| Verbale di accordo 24 giugno 2008, rinnovo del CCNL edilizia cooperative (archivio CNEL) | associazione | 2008-06-24 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/985) |
| CCNL cooperative di produzione e lavoro dell'edilizia, testo integrale 24 maggio 2004 (archivio CNEL) | associazione | 2004-05-24 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/657) |
| ANCE, Art. 92 ccnl industria e Art. 31 ccnl cooperative, Apprendistato (4 April 2019) | associazione | 2019-04-04 | [↗](https://ance.it/wp-content/uploads/archive/37937-Art%20%2092%20Apprendistato-Nota%20a%20verbale.pdf) |

??? note "Coverage notes"
    PAY: the minimi of the cooperative table (Allegato 10 of the accord of 21 February 2025, CNEL 212523, PDF p. 31: 1 February 2025, 1 March 2026 and 1 March 2027), the ex contingenza of each level and the EDR of 10.33, frozen since 1992, from the FILLEA table of 2025-2027. An hour of an operaio is the month over 173 (Art. 51 of the text of 24 May 2004). TEXTS READ: the whole CCNL of 24 May 2004 (CNEL 657) and the renewals of 24 June 2008, 26 April 2010, 1 July 2014, 18 July 2018, 3 March 2022 and 21 February 2025. No coordinated text later than 2004 was found: an article is the one of 2004 with the changes of the renewals, by its number in 2004.
    
    LEVELS: 1 to 8, 7Q and 8Q for the quadri (170.00 a month of function allowance) and D1 for the custodians, guards, porters, messengers and attendants (Art. 46 ter and Allegato A, row b): 90% of the hourly paga base of level 1, contingenza and EDR whole, all over 173. DECLARED READING: 'il 90% della retribuzione oraria del 1° livello' stands in the table of the minimi, so it cuts the paga base alone; cutting the contingenza and the EDR too would take 63.01 a month off on 208 hours. The week of these jobs is up to 48 hours, stated by the caller as the hours worked; a discontinuous worker on row a) is his level. The holiday stays at the eight hours of Art. 57: the text gives no other number. Who sleeps on the site when asked in writing has 0.52 euro a night, stated as a BonusEvent.
    
    SENIORITY (Art. 83, text of 24 May 2004): one scatto per biennio, five at most, for the impiegato only: level 2 8.22, 3 8.99, 4 9.62, 5 10.46, 6 12.85, 7 13.94, 8 16.53, from the first of the month after the two years. The article names no amount for level 1 and none is paid (the engine paid 8.22 before). The amounts kept from a lower level and the sixteen scatti of the impiegati in force on 31 July 1979 are stated as an individual element. The operai have no scatti: their Anzianità professionale edile is paid by the Cassa Edile (Art. 69). A run of levels 2-4 that states no category pays the impiegato scatti.
    
    ADDITIONAL_MONTHS: the impiegati and quadri are paid 14 months, the tredicesima of Art. 96 (by 20 December) and the premio annuo of Art. 97 (1 July to 30 June, paid on 30 June); the operai 12, their ferie and gratifica natalizia being the 18.5% accrued with the Cassa Edile (Art. 58). A run that states no category is paid as an impiegato. The premio annuo is for the impiegato 'non in prova'.
    
    CASSA EDILE: the operai are paid by the hour (Art. 51: the monthly elements over 173 times PeriodFacts.ordinary_hours_worked) with the 4.95% riposi annui of Art. 46 bis in cash and the 18.5% of Art. 58 (8.50% ferie, 10% gratifica natalizia) as a gross earning accrued with the Cassa Edile, 14.2% of the base withheld from the net pay (Allegato C); both on the Art. 64 point 3 elements of the ordinary hours and of the 8 hours of each holiday of Art. 57 point 3, the 18.5% also in illness and injury within the comporto, at the rates of the Cassa. Neither is on the EVR, the mensa, the trasporto, the reperibilità, the tools and the driving allowance: the two lists of exclusions name the tools and the sums of Art. 61, the others are no element of point 3. Both percentages are also on the production premiums and the cottimi impropri, which are stated as individual elements. The run pays the contributions the national texts fix (parameters.health_funds, on Art. 64 point 3): 2.25% of the Cassa (1.875% the cooperative, 0.375% the operaio, 2018 p. 11), the quota nazionale of 0.22221% each (Art. 74), training and safety 1% and qualification 0.20% (2022 p. 5), prepensionamenti 0.20% (2018 p. 15), Sanedil 0.60% on minimo, contingenza, EDR and ITS, on 120 hours at least (2018 p. 10), and the employment fund 0.10%, suspended for 2026 and 2027 by the accord of 8 October 2025 (ANCE coordinated text, PDF pp. 330-332), which the cooperative associations signed. A cooperative not registered leaves them out of EmployerProfile.contractual_funds. Territorial contributions (quota territoriale, RLST and others) are stated with BilateralFundEvent. The base of the 0.10% has the minimi in force on 1 July 2018 (2018 p. 16); the run would take those of the month from 2028, when the contribution starts again: to be changed before then. DECLARED LIMIT: a migrant who on request joins the rest hours to the summer or winter closure, or takes them in a row with the ferie to go home, is paid the 4.95% of those months when he takes the hours (Art. 20 of 2010, p. 29): the run pays the same sum month by month.
    
    INPS: the edilizia rates of the year. The 18.5% accrued with the Cassa Edile is in the INPS base of the operai (parameters.hourly_pay).
    
    APPRENTICESHIP (agreed text of April 2019 for Art. 31 of the cooperatives, PDF pp. 5-8). Professional: 72, 72, 78, 78, 85 and 90% by semester in 36 months to levels 2 to 7; the 'professioni caratterizzanti la figura dell’artigiano' 48 months, the last three semesters at 90% (track lavorazioni_artistiche, which the caller names; without it the shorter one runs). Level 8 is out: abolished for who is hired after 18 July 2018. First level (diploma_ifts on level 2, qualifica_altri on level 1): 65, 70, 75, 80, 85 and 90% of the work, 10% of the training in the firm, nothing for the hours at school; third level 70, 70, 78, 78, 85 and 90%. The rates are on the minimo, the contingenza, the EDR, the ITS or the premio di produzione and the EVR; mensa, trasporto, cassa, galleria and the allowance of the directors whole. A contract signed before 1 April 2019 is not computed. The notice at the end of the training is by the level reached.
    
    PREMIO FEDELTÀ: Art. 98 (CCNL text 2000, p. 97) keeps 'ad personam' an annual month, on the Art. 80 items 1-14 at their values of 30 April 1982, for the impiegati who by then had 20 years of uninterrupted service with the same company or group (hired by 30 April 1962), with twelfths on a non-disciplinary termination. A rare historical cohort: the employer states the award as a BonusEvent in the month of the hiring anniversary, from the frozen 1982 base of its records (maintainer decision of 2026-12-07 (general criterion: closest existing input for a rare case)).
    
    CASSA EDILE SUMS IN THE INPS BASE (L. 153/1969 art. 12 c. 6, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1969-04-30;153, Normattiva HTML, sha256 d740720b62ce6a0dffe40f59b044a13a6f3516040cfe532e81436200cad84ca2: 'Le somme a carico del datore di lavoro e del lavoratore versate alle predette casse ad altro titolo sono soggette a contribuzione di previdenza e assistenza nella misura pari al 15 per cento del loro ammontare'): 15% of the employer and worker shares of every BilateralFundEvent of an operaio (the Cassa edile contributions the employer states) joins the INPS base, rounded to the cent on each event (parameters.cassa_edile_inps_base_share); it enters neither the IRPEF nor the TFR base, and the IRPEF base falls by the worker INPS on it. Only the operai are enrolled with the Cassa edile (Art. 73 (CCNL text 2000, PDF p. 80: 'La quota di contribuzione a carico dell'operaio deve essere trattenuta dall'impresa cooperativa sulla retribuzione di ogni singolo periodo di paga per il successivo versamento alla Cassa edile'), in the rules for the operai): an impiegato's BilateralFundEvent, or one of a run that states no category, takes no share. Maintainer decision of 2026-12-08 (general criterion: statutory INPS derivation), the literal reading of edilizia-ance; an event stated with in_cassa_edile_share false takes no share: the caller states so the quote di adesione contrattuale, which the Casse Edili leave out of their 15% (Alessandria, note alla tabella operai of March 2026, p. 1: 'nonché delle quote di adesione contrattuale'; Brescia, contributi of January 2026, p. 2: 'con esclusione di: - quote di adesione contrattuale'), and any line its own Cassa leaves out of its list (user decision of 2026-12-08: each Cassa Edile's own document governs its 15%). The worker's share of a sum in the 15%, withheld from a pay already in the INPS base in full, leaves it and enters at the 15% only (c. 6: 'Le somme a carico del datore di lavoro e del lavoratore versate alle predette casse ad altro titolo'; the Cassa Edile di Vicenza worked payslip of March 2026, p. 1, '( 2.598,58 - 7,89 + 19,84) 2.610,53', https://cevi.it/wp-content/uploads/2026/03/Esempio-di-busta-paga-operaio-dal-01.03.2026.pdf, sha256 848bc922b438de3d122d0a476077672a2309c19b4868fda203209a509d75975f); a sum out of the share keeps the worker's share in the base in full.
    
    TERMINATION NOTICE (accord of 3 March 2022, Allegati 12 and 13, PDF pp. 18-19): operai 7 working days up to three years, 10 above (before this reading they were calendar days); impiegati of levels 6 to 8 two, three and four months by service, levels 4 and 5 one and a half, two and three, levels 1 to 3 one, one and a half and two; on resignation 1/2/3 months, 1/1/2 months, 15 days/1/1 month. From the half or the end of the month, with the days before it. DECLARED READINGS: the annexes name the articles of the industry, and the accord brings the cooperatives to the same text (p. 2); the level 8, which they do not name, has the terms of the level 7. The months of the indemnity count for the TFR (Art. 101).
    
    STATED BY THE EMPLOYER (territorial sums of which the bundle holds no table): the indennità territoriale di settore of the operai (Art. 64 point 3), a territorial SecondLevelElement with code 'its', monthly = the hourly amount x 173, apprenticeship_pct true: paid on the hours, in the 4.95%, the 18.5%, the overtime hour, the sick pay, the injury and the TFR; the premio di produzione of the impiegati, code 'premio_produzione'; the EVR (accord of 1 July 2014, pp. 14-16), code 'evr', at most 4% of the minimo in force at the signing and 173 hours a month, with extra_months false and tfr_relevant false: outside every percentage and the overtime hour; the mensa and the trasporto (Art. 26, Art. 36), codes 'mensa' and 'trasporto', outside the percentages and the overtime hour and inside the TFR.
    
    4 NOVEMBER OF THE OPERAI (Art. 57, text of 2004 and renewal of 2008, p. 12): eight hours of the elements of Art. 64 point 3, paid by themselves in November, outside the 4.95%, the 18.5% and the contributions of the Cassa Edile, which are on the festività of point 3 of the article alone: it is not in that list. At level 3 in 2026 90.86; a reading that put it in would add 4.50 in cash and 16.81 at the Cassa. The impiegati have 1/25 of the month (Art. 84). 4 OCTOBER: a holiday from 2026 (L. 151/2025); Art. 84 counts the days 'in seguito stabilite', and the list of Art. 57 is completed by the law it recalls ('a norma di legge').
    
    COOPERLAVORO (today Previdenza Cooperativa): 1.10% each on minimo, contingenza and EDR for who enrols (Art. 36 bis; accord of 26 April 2010, p. 27, from 1 July 2011), and a contractual contribution of the employer for every worker, 8.00 a month from 1 January 2015 (accord of 1 July 2014, p. 20) and 10.00 from 1 October 2019 (accord of 18 July 2018, p. 25) on base 100, by the parametri of the cooperative table: 10.00, 11.40, 12.70, 13.65, 15.30, 18.00, 21.00 and 25.00. DECLARED READING: the text sets a sum a month and no hourly table for the operai, no rule on part months, extra months or part time; the monthly sum is paid to operai and impiegati alike, with the fifteen days, the ratei of the 13th and 14th and the part time that the parties of the same clause use for Prevedi. An hourly table with the 18.5% in, as Prevedi has, would give an operaio of level 3 about 2.35 more a month, all of the cooperative.
    
    ALLOWANCES BY ROLE (Employment.roles): cassa 8% of minimo and contingenza (Art. 86) and galleria 25.82 (Art. 88 b), outside the overtime hour. Both are of the impiegati: the cassa for who normally handles money and answers for the errors, the galleria for who works there continuously in the conditions of the operai, absorbed by a superminimo given neither for merit nor for another reason of its own. The employer names neither role for an operaio, whose gallery work is a HardshipWorkEvent. PERSONALE DIRETTIVO (Art. 82): the indennità 'potrà essere riconosciuta', from 10% to 35% of minimo and contingenza, by a company or territorial accord: the employer states the sum agreed as a company or territorial SecondLevelElement of code 'indennita_direttivo', which stays out of the overtime and Saturday hour and in the 13th and the premio annuo. A cooperative that deducts it from a superminimo set for the same reason states the superminimo net of it. The indennità di funzione of a quadro (170.00, the least amount of Art. 15 of the renewal of 2010) is in the overtime and Saturday hour: Art. 90 names n. 7 of Art. 80. No clause gives a caposquadra or a graduate a supplement (Art. 14).
    
    SICK PAY OF THE IMPIEGATI (Art. 99, text of 2004): one illness, six months in full up to two years of service; nine, the last three at 50%, up to six; twelve above, three at 75% and three at 50%, on the elements 1 to 9 of Art. 80 (mensa and trasporto out). Several illnesses keep the job 9, 12 and 15 months in 15, 18 and 24. DECLARED READING: the text does not say what the three months more are paid; a new illness opens its own treatment, so they are paid in full (at level 5 6,813.60 for the three months; the crafts and PMI texts give the first in full and two at 50%, 4,542.40). No sick pay in the probation (Art. 78).
    
    SICKNESS OF THE OPERAI (Art. 66, text of 2004 with the coefficients and the days of the accord of 24 June 2008, p. 17): past the probation and within the months the job is kept (9 in 20 months, 12 in 24 above three years and a half), one sixth of the weekly hours for six days a week, without the holidays, on minimo, contingenza and ITS: 0.5495 on days 1-3 of an illness of more than 6 days, 1.0495 of more than 12, 0.3795 on the INPS days 4-20, 0.1565 on days 21-180, 0.5495 on days 181-365 without INPS. In the probation the pay and the 18.5% stop ('all'operaio non in prova'; before this reading the engine paid them: at level 3 124.82 for the days 1 to 3 of an illness of ten days, 172.41 for the days 4 to 10 and 134.47 to the Cassa Edile); the 4.95% on the waiting days of an illness of at most 6 days stays, as the clause gives it 'all'operaio'. Unjustified hours of the month before take 1/173 each off the pay of the firm. A missed check (Art. 24) takes ten days, then half.
    
    INJURY OF THE OPERAI (Art. 67, text of 2004). The day of the injury is paid by law; the days 1 to 3 have the whole pay of Art. 64 point 3: 'una prestazione collaterale della Cassa Edile [...] tale da garantire la retribuzione di cui al punto 3)', which the cooperative advances with the part of INAIL and gets back from the Cassa. DECLARED READING on who pays: the run has the whole of it as pay of the cooperative; the other reading, the coefficient 0.2538 alone from the day after the injury as in the other building CCNLs, gives 19.88 less for each of the three days at level 3, 59.65 at most for an injury. From the 4th day the coefficient 0.2538 and from the 91st 0.0574 on a seventh of the weekly hours for every day INAIL pays; INAIL's own part is advanced. The 4.95% of the riposi annui is whole on the day of the injury and 60% of it, 2.97%, on the days 1 to 3. No coefficient in the probation, the percentages only. An injury in the probation gives the same treatment only once the probation is passed and the operaio confirmed: the run pays nothing in the probation, and the employer states the sum due at the confirmation as an element of the worker. The pay of the firm is less by 1/173 for each hour of unjustified absence of the month before, which the caller states.
    
    MARRIAGE LEAVE OF THE OPERAI (Art. 68, 'all'operaio non in prova'): fifteen days in the calendar, whose hours of normal work the caller counts in PeriodFacts.ordinary_hours_worked: the clause gives them the pay of Art. 64 point 3 with the 4.95% and the 18.5% ('sono equiparate alle ore di lavoro normale contrattuale'). The EDR of those hours stays paid (4.78 for 80 hours), more than the clause: a declared simplification. PAID LEAVES in general (assemblies, study, exams, safety delegates, union office): their hours are counted in the hours of the month in the same way. DECLARED READING: they so take the 4.95% too, while for the assemblies and the union office Arts. 8 and 10 name the elements of point 3 and the 18.5% alone.
    
    WEATHER STOPS (Arts. 49 and 50): computed from WeatherStopEvent. Up to 30 minutes in the day are not counted; past two hours the cooperative pays the hours on the site up to the whole pay, the first two included; the integration is advanced for all the hours asked, as Art. 50 sets no limit (the other building CCNLs stop at 150 hours). An integration INPS refuses is recovered: the caller states it.
    
    TRASFERTA AND TRANSFERS (Arts. 61, 62, 91 to 93). Operai: 10% of the elements of Art. 64 point 3 for each hour worked past the local limits and out of the comune of residence, none with a night there, where board and lodging are refunded; railway workers 15% for every hour worked in its place (role armamento_ferroviario), in the TFR. DECLARED READING on the unit: the text says 'una diaria del 10%'; on the hours worked it is 9.09 for a day of eight hours at level 3. The local agreement may set more, and the difference of the 'indennità territoriale temporanea' when the place of work has a higher total is stated as an element. Impiegati: 15% of the board and lodging. Who is sent for good has the indemnity of Art. 92 when an impiegato; an operaio the sum agreed under Art. 62, stated as a BonusEvent. The accord of 21 February 2025 (Allegato 5) shares the contributions between the Casse and leaves the pay as it was.
    
    HARDSHIP (Arts. 60 and 63): stated by the caller with HardshipWorkEvent, on the hour of Art. 64 point 3, the higher rate absorbing the lower but for the rain; the higher column of the ten provinces of Art. 60 ('situazioni extra') when the work is there, 100% for the divers. Differences from the industry kept as printed: wells from 3.50 to 10 metres 17%, 35% in the ten provinces (19%), gallery lining at most 20% (26%), electric and telephone lines 15% (code linee_elettriche). In galleries, seagoing work, mountain and malaria zones and the local hardship the rate is the one the provincial agreement sets: the caller states it. Impiegati in the mountains and in caissons have the rate of the operai on the elements of Art. 88: stated as an element; in galleries they have the 25.82 of the role lavori_galleria.
    
    SHIFTS OF SIX HOURS ON SIX DAYS (Art. 47): 6% by day and by night (role turni_sei_per_sei), 36 hours paid as 40, with no 8% for the Saturday. The caller states the 40 hours paid with those of the month and the hours worked in the ShiftWorkEvent. DECLARED READING: the 6% takes the place of the 12% of the night too, 4.09 less for a night of six hours at level 3. A week of these shifts absorbs a fifty-second of the 88 hours of riposi annui: 1.6923 hours of pay off the 4.95%, 19.22 of the 22.49 of the week at level 3 (3.27 stay: the 4.95% is set on the weeks worked, the clause counts all the 52).
    
    PIECEWORK (Art. 53): the profit is stated as the individual element 'utile_cottimo' and enters the hour; the run refuses less than 23% of minimo and contingenza, for who follows the pace of pieceworkers too (0.23 x (1,445.31 + 519.54) / 173 = 2.61 an hour at level 3). TFR (Art. 36): the closed lists of the text; overtime and its premiums out, group A of the hardship out.
    
    A.P.E. (Art. 69; accord of 3 March 2022, PDF p. 12): the firm pays the Cassa the rate of the region, or the lower one of the province, set for all the building CCNLs of the Casse by the accord of 8 October 2025, which the cooperative associations signed; computed when the caller names the province of the work, on 160 hours a month at least (accord of 3 March 2022, p. 12). The benefit is paid to the operaio by the Cassa.
    
    RIGHTS: study leave 150 hours in three years (Art. 27); a fine of at most three hours (Art. 31), whose proceeds go to the Cassa Edile; union dues by delegation every month (Art. 74). An impiegato dismissed in the probation is paid to the half or the end of the month (accord of 2022, PDF p. 16); one who leaves, for the days served (declared reading). A late salary of an impiegato bears interest of the law plus 2% after ten days: a sum that arises after the run.
    
    PREMIO DI INGRESSO NEL SETTORE (accord of 3 March 2022, Allegato 5, PDF p. 10): from 1 March 2022, 100 euro once to an operaio under 29 at his first entry into the sector, at the end of 12 months with the same firm, outside every pay institute and the TFR ('Il suddetto premio, pari a 100 euro, sarà erogato una tantum, al termine dei predetti 12 mesi'). The run does not know the first entry into the sector: the employer states the premio with a BonusEvent in the month the 12 months end.
    
    APPRENTICE SENIORITY: the texts read rule no amount apart for the apprentices. They accrue the seniority increments of their level like the qualified workers, our reading: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1; parameters.seniority_increments.apprentice_level_amount).
    

## Raw data

The contract file this page is generated from: [`agreement/edilizia-cooperative-ancpl.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/edilizia-cooperative-ancpl.json).

## Usage example

```python
--8<-- "docs/examples/agreement/edilizia-cooperative-ancpl/example.py"
```
