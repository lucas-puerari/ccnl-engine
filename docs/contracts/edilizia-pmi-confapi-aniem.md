# CCNL Edilizia PMI CONFAPI ANIEM

| | |
|---|---|
| **CNEL code** | `F018` |
| **Sector** | Edilizia |
| **Family** | `edilizia` |
| **Tax sector** | `edilizia` |
| **Last renewal** | 2025-04-15 |
| **Workers (est.)** | ~70000 |
| **Ruleset version** | `2025.1` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - CONFAPI ANIEM
    - FENEAL UIL
    - FILCA CISL
    - FILLEA CGIL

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
| **Extraction review** | 🟢 Verified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 95 verified / 17 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-04-15 |
| **Last review** | 2026-12-27 |
| **Latest salary tranche** | 2027-03-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-14 | claude-opus-5-5 (ai) | Second review of the edilizia group: minimi of the seven levels in the two tranches and the monthly payments, against the testo armonizzato of the renewal of 15 April 2025. | corrected | The 14 minimi match Allegato A (operai, p. 187) and Allegato B (impiegati, p. 188) from 1 April 2025 and 1 March 2027: verified.<br>Monthly payments: the single file pays 13 to all levels, but the impiegati are owed 14 (Art. 63-64) and the operai a 18.5% to the Edilcassa instead of a tredicesima (Art. 16, 18). Both gaps were info notes; they are now limitations that block the runs they concern. The 13 stays assumed. |
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Articolo 63 - Tredicesima mensilita' (Parte II, impiegati) (p. 95): "La frazione di mese non superiore ai quindici giorni non va considerata mentre deve essere considerata come mese intero la frazione di mese superiore ai quindici giorni.". Match: more_than 15. |
| 2026-11-08 | claude-opus-5-5 (ai) | Artt. 63-64 of the harmonised text of 15 April 2025 (printed p. 95), via a research report; the quote checked on the text layer. | corrected | Added 14 monthly payments for impiegati and quadri; the premio annuo is the fourteenth, run in June (30 June is past the 1-28 range of PaymentDay). |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 65 loyalty premium on cached harmonised text PDF page 96. | corrected | Annual anniversary award for clerical employees after twenty years; termination pro rata remains unmodelled. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 65, the elements of the monthly pay and the TFR article, against the loyalty premium encoding, by a separate model session. | corrected | Confirmed the 20 years, the anniversary and the one monthly pay.<br>Corrected: the TFR article is art. 72; the excluded conventional seniority and the 29 February anniversary are recorded as limitation loyalty_service_count. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 65 uninterrupted actual service and hire anniversary against the cached PDF page 96. | corrected | A separate actual uninterrupted service start can exclude conventional military, combatant and similar seniority without moving the hire anniversary; the common-year leap-day anniversary remains unspecified. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses of the operai, against the research of a separate model session; quote checked on the source text. | corrected | Added the operai comporto windows (9 months in 20, 12 in 24 above three and a half years). |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of the impiegati of art. 66 against the research of a separate model session; quote checked on the source. | corrected | Added the impiegato rule: comporto of one illness and of several within 30 months by seniority; the reduced pay months are recorded as a limitation. |
| 2026-11-15 | claude-opus-5-5 (ai) | Fondapi contribution of Allegato Y against the research of a separate model session; text layer of the source. | corrected | The operai pay per ordinary hour worked; the impiegati 14 months with 15 days in the month, part time in proportion. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (regolamento apprendistato, lett. G, PDF p. 164): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant CONTINGENZA = true: Indennità di contingenza inclusa espressamente; EDR non compare nella base percentualizzata.<br>apprenticeship_pct_relevant EDR = false: Indennità di contingenza inclusa espressamente; EDR non compare nella base percentualizzata.<br>Clause: La retribuzione dell’apprendista è determinata mediante l’applicazione delle per-
centuali sottoindicate sul minimo di paga, indennità di contingenza, indennità ter-
ritoriale di settore. E.V.R. e percentuale per i riposi annui spettante al lavoratore |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority. | corrected | The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount). |
| 2026-12-07 | claude-opus-5-5 (ai) | The daily injury treatment of the operai (Art. 27 Trattamento in caso di infortunio sul lavoro o malattia professionale) against the text (text layer). | corrected | An injury of an operaio paid by the hour paid the statutory amounts only: the coefficients 0.2538 (from day 1 to day 90) and 0.0574 (from day 91) of the hourly base, on the weekly hours over seven for every day INAIL indemnifies, are now paid by the employer. |
| 2026-12-07 | claude-opus-5-5 (ai) | The pay by the hour of the operai, the Edilcassa accrual and the riposi annui (Art. 5, 11, 17, 18, 24, 26, 27, Allegato E) and the sick pay of the operai against the text of 15 April 2025 (text layer). | corrected | The operai were paid a monthly salary with a tredicesima: they are now paid by the hour worked with the 4.95% riposi annui in cash and the 18.5% accrued with the Edilcassa net of 14.20%, on the hours worked, the paid holidays and the sick and injury days, and 12 monthly payments.<br>The operai sickness was integrated to 100% of the pay for 180 days: the employer now pays the Art. 26 hourly coefficients, the job kept 270 or 365 days.<br>The daily quota of an absence was 1/26 of the month with no clause cited: it is now 8 hours at 1/173, the hourly quota of Art. 11 for every category. |
| 2026-12-07 | claude-opus-5-5 (ai) | The holidays falling on a Sunday and the 4 November (Art. 17, Art. 44, Art. 61) against the text of 15 April 2025 (text layer). | corrected | A holiday on a Sunday was paid by the statute alone: the impiegati now take 1/25 of the monthly pay for each holiday of Art. 61 lett. b) and c) on a Sunday, 4 October included, and 1/25 in November for 4 November; the operai take the 8 holiday hours of Art. 17 on a Sunday too. |
| 2026-12-07 | claude-opus-5-5 (ai) | The sick pay and the comporto of the impiegati (Art. 66) against the text of 15 April 2025 (text layer). | corrected | The impiegati were paid in full for every sick day of the comporto: one illness now takes 6 months in full and 3 at 50%, or 3 at 75% and 3 at 50%, by seniority, and the three extra months of several illnesses in 30 months the first in full and the others at 50%. |
| 2026-12-07 | claude-opus-5-5 (ai) | The apprenticeship tracks and the apprentice base (Art. 94 F, G, H) against the text of 15 April 2025 (text layer). | corrected | The operai of the 3rd group, who reach level 2 after 48 months, were paid by the 36-month track of the 4th group: they now have their own track, named by the caller.<br>The ITS and the EVR are in the apprentice base (maintainer decision of 2026-12-07: Art. 94 G prevails over Art. 39): the elements the employer states take the apprentice percentage.<br>The premio di fedeltà was not paid pro rata on a non-disciplinary dismissal: the whole months since the last award are now paid in twelfths (Art. 65). |
| 2026-12-07 | claude-opus-5-5 (ai) | The overtime, night, holiday and shift percentages (Art. 19, Art. 54) and the trasferta (Art. 21, Art. 56) against the text of 15 April 2025 (text layer). | corrected | The time supplements had no verified source and were left to the caller, with one rate for both categories and the ordinary night and holiday rates as overtime: they are now the Art. 19 percentages of the operai and the Art. 54 percentages of the impiegati, on the hour of Art. 24 point 3 and Art. 45 without the EDR.<br>The trasferta was not modelled: the operai take 10% of the hourly elements for each hour worked away without an overnight stay, the impiegati 15% of the board and lodging. |
| 2026-12-08 | claude-opus-5-5 (ai) | The INPS treatment of the sums paid to the Edilcassa (L. 153/1969 art. 12 c. 6, Normattiva HTML of the article in force from 1 January 1998, sha256 checked) and the enrolment of the operai only (CCNL Confapi Aniem text of 15 April 2025, Art. 18 (PDF p. 42) and Art. 36 (PDF pp. 69-70), text layer). | corrected | The INPS base of an operaio was missing 15% of the Edilcassa contributions the employer states with a BilateralFundEvent; now added (parameters.cassa_edile_inps_base_share).<br>An impiegato is not enrolled with the Cassa: a BilateralFundEvent of an impiegato or of a run of no stated category adds nothing to the INPS base. |
| 2026-12-08 | claude-opus-5-5 (ai) | The 15% of the Cassa Edile sums on the quote di adesione contrattuale the caller states with a BilateralFundEvent, against the Cassa documents that leave them out (Alessandria note alla tabella operai of March 2026, p. 1; Brescia contributi of January 2026, p. 2; text layer, sha256 checked). | corrected | Every event of an operaio took the 15%, quote di adesione contrattuale included; now an event stated with in_cassa_edile_share false takes no share, so the quote keep their withholding and stay out of the INPS base (user decision of 2026-12-08). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The impiegati comporto was called unmodelled under sickness_cumulation_window, resolved by this very bundle: sickness_rules_by_category.impiegato and quadro hold it.<br>The FONDAPI note named the resolved limitation contractual_fund_partial; Allegato Y rules are minimum_days_in_month, extra_months and part_time_proportional. |
| 2026-12-10 | claude-opus-5-5 (ai) | The worker's share of the sums paid to the Cassa Edile in the INPS base (L. 153/1969 art. 12 c. 6, Normattiva HTML in force from 1 January 1998, sha256 checked, both sentences of c. 6 and c. 4 lett. f located verbatim), against the worked payslip of the Cassa Edile di Vicenza of March 2026 (PDF pp. 1-2, sha256 checked, text extracted with pdftotext). | corrected | The engine kept the worker's share of a Cassa Edile sum in the INPS base in full, already in the gross it is withheld from, and added 15% of it on top: 85% of it too much in the base. Art. 12 c. 6 subjects the sums 'a carico del datore di lavoro e del lavoratore versate alle predette casse ad altro titolo' at 15% only; the worker's share now leaves the base and enters at the share, on the provincial fund rates and on the BilateralFundEvent alike.<br>c. 6 is the special rule of the Casse edili: c. 4 lett. f keeps in the ordinary base the worker's quotas to the other casse, fondi and gestioni, and a sum out of the 15% (a line the provincial Cassa leaves out, the quote di adesione contrattuale) keeps the worker's share in the base in full.<br>The Cassa Edile di Vicenza example, p. 1: '( 2.598,58 - 7,89 + 19,84) 2.610,53', the 0.375% (7.89) deducted, the 15% of the 6.285% of Cassa rates (19.84) added, the quote di adesione contrattuale (4.63 and 13.05) not deducted; note (*): 'sommando alla retribuzione imponibile del mese l'importo derivante dalla moltiplicazione dei primi 4 elementi della paga per il coefficiente percentuale 0,56775%', which is 15% of 6.285% less 0.375%. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of arts. 32 and 71 of the harmonised CCNL of 15 April 2025. | corrected | Arts. 32 and 71 (pp. 66, 99-100): the notice was not encoded; the days from the act to the middle or the end of the month add to the months of the impiegati. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 66 of the harmonised text of 15 April 2025 (PDF pp. 96-97): the seniority of the three points. | corrected | Corrected: 'fino a 2 anni compiuti', 'da oltre 2 anni fino a 6 anni compiuti' and 'superiore a 6 anni compiuti': 25 and 73 to 24 and 72 months.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-23 | claude-opus-5-6 (ai) | The maternity top-up: Art. 81 c) - Indennità di maternità e congedi parentali, PDF p. 133 (page image). | corrected | The file had no maternity rule: the leave had the indemnity of the INPS alone, and the clause gives 100% of the pay. |
| 2026-12-24 | claude-opus-5-6 (ai) | Sanedil: rate, base, minimum hours and start for operai and impiegati. | corrected | The contribution of the employer to Sanedil was missing: 0.60% for the operai and 0.26% for the impiegati. |
| 2026-12-24 | claude-opus-5-6 (ai) | Ferie, permits and TFR of the impiegati and quadri, read on the images of the pages. | corrected | The ferie and the 88 hours of permits of the impiegati were missing: what was left at the end, and the permits left on 30 June, was not paid. |
| 2026-12-24 | claude-opus-5-6 (ai) | The function allowance of the quadri, art. 76, read on the image of PDF p. 102. | corrected | The 140.00 a month of the quadri were missing: a quadro was paid like an impiegato di 1a super, in the month, in the extra months and in the TFR. |
| 2026-12-24 | claude-opus-5-6 (ai) | The renewal of 15 April 2025 and the minimo before it, for the 5% of L. 199/2025 art. 1 c. 7, read on the image of PDF p. 188. | corrected | The renewal was not listed: a worker with employment income of 2025 up to 33,000 had ordinary IRPEF on the whole minimo and a provisional result.<br>DERIVED: the minimo before is the new minimo of 1 April 2025 less the increase of the same day, both printed in Allegato B (level 4: 1,523.17 - 140.00 = 1,383.17). The table of the earlier agreement was not read. The row of 180 prints 'VII' for level VI: a misprint, the other rows run from I to VII.<br>The renewal does not touch the 140.00 of the quadri, in force since 2008.<br>DECLARED LIMIT: the 18.5% for ferie and gratifica natalizia and the 4.95% for the riposi, paid with the hourly pay of the operai, also rise with the minimo; the 5% is counted only on the increment in the minimo of the hours paid. |
| 2026-12-24 | claude-opus-5-6 (ai) | The elements the sick pay of the impiegati and quadri is made of, read on the page images. | corrected | Art. 66 measures it on nn. 1 to 9 of art. 45: the sick pay also held the mensa and the trasporto of a second-level agreement, which the clause leaves out.<br>DECLARED READING: the EDR is not in the list of the elements of pay nor in the one of what is left out; the sick pay keeps it, as the clause owes the 'intero trattamento economico'. The other reading takes 10.33 a month away.<br>OPEN, not encoded: no sick pay in probation, and its loss after a missed medical check (whole for ten days, half after), which this text also provides. |
| 2026-12-24 | claude-opus-5-6 (ai) | Injury of the impiegati (art. 67), sickness in the probation (art. 66) and after a missed medical check (art. 99), read on the page images. | corrected | The injury of an impiegato was paid at the statutory amounts alone: 60% of the waiting days and no top-up of the INAIL indemnity. Art. 67 gives the pay of the sickness.<br>A sickness in the probation was paid: art. 66 leaves it out.<br>A missed medical check stopped the run: art. 99 says what is lost.<br>OPEN, not encoded: art. 99 is for the operai too, for the pay of the firm and of the fund of the sector. Their sick pay is by hourly coefficients, on which the loss is not computed: a missed check of an operaio still stops the run. |
| 2026-12-27 | claude-opus-5-6 (ai) | Pay of the month: percentages of the operai, holidays and 4 November, overtime hour, part time, Saturday, allowances by role, Fondapi and the national funds, against the text of 15 April 2025. | corrected | The 4 November of the operai is paid by the hour, outside the percentages.<br>The 10% and 14% of the caposquadra, cassa, direttivo, galleria, graduates and diplomati were missing.<br>The national contributions were missing.<br>Holidays of the 48-hour week are 9.5 hours. |
| 2026-12-27 | claude-opus-5-6 (ai) | Absences of the operai: illness, injury, occupational disease, probation, marriage leave, weather stops, against the text of 15 April 2025. | corrected | An illness in the probation was paid.<br>An occupational disease was paid past the nine months of Art. 27.<br>The marriage leave and the weather stops had no rule. |
| 2026-12-27 | claude-opus-5-6 (ai) | Trasferta, transfers, hardship, rail sites, higher duties, apprenticeship, custodians, call-back, piecework, notice, probation, TFR, study, fines and dues, read clause by clause on the text of 15 April 2025. | corrected | The operai of the groups 1 and 2 had no track of their own: one bound for level 3 took the pay of level 2 for 48 months.<br>The hardship, the rail site, the transfers, the piecework, the study leave, the fines and the dues had no rule.<br>The untaken leave paid at the end was in the TFR base.<br>The custodians of row b) had no level. |
| 2026-12-27 | claude-opus-5-6 (ai) | The notice of an operaio of level 5, against Arts. 32 and 94 H. | corrected | An operaio of level 5 had the months of the impiegati: he has a week or ten days, as every operaio. |
| 2026-12-27 | claude-opus-5-6 (ai) | The points a second model found wrong or incomplete in the whole reading of the agreement, settled on the print of 15 April 2025: wording only, no value changed. | corrected | Articles of the pay split and of the divisor, who has the allowances by role, the diploma of the contracts of before April 2024, 4 October of the operai.<br>Kept as declared readings, with their size: the caposquadra out of the TFR, the contingenza of the discontinui over 173, the premio di produzione in two bases, the third specialist group. |
| 2026-12-27 | claude-opus-5-6 (ai) | The EDR in the base of the TFR (Arts. 33 and 72, PDF pp. 67 and 101). | corrected | Neither closed list names the EDR: out of the TFR, 0.77 a month less of quota, as in the ANCE and cooperative texts. The 13th month and the premio annuo keep it. |
| 2026-12-27 | claude-opus-5-6 (ai) | Conditions the second model found missing in the notes when it read the corrected parts again: wording only, no value changed. | corrected | The conditions are written: least hours, areas, who has a sum, which article sets it. No amount moves. |
| 2026-12-27 | claude-opus-5-6 (ai) | The 18.5% of the Cassa Edile in the maternity leave (Art. 18, the text of 15 April 2025, PDF p. 43). | corrected | The clause owes the 18.5% 'per congedo di maternità' as in the sickness: the run accrued none. 364.07 gross for the 176 hours of March 2026 at level 3 of the PMI. |
| 2026-12-27 | claude-opus-5-6 (ai) | Sentences completed after the final reading of the rules and notes. | corrected | The final reading by a second model found these sentences incomplete or wrong: they now say what the pages say; no amount of a payslip moves.<br>The hours away of the operai in sickness, injury, maternity, paternity and gender-violence leave are in the TFR base at the pay of an hour worked (art. 2120 c. 3 c.c.): before, only the 18.5% of the days was. |
| 2026-12-27 | claude-sonnet-5-6 (ai) | What another model compared with the texts on 26 and 27 December 2026, with our values in view as statements to be tried: the CCNL of 15 April 2025, the text of 2008 and the accord of 2014. The list is of the names of the statements, fixed before each reading. Entry written at 08:25. | corrected | No amount of the pay tables was contradicted.<br>CORRECTED on its reading: the 18.5% in the maternity leave, which was missing (364.07 a month at level 3), the EDR out of a closed TFR list, notes and census rows on the caposquadra, the notice, the holidays and the refunds of the Edilcassa.<br>CHOICE, declared in the notes with their size: the percentage of the caposquadra out of the TFR (14.33 a month of quota), the diaria on every hour, the 4.95% on the union hours, the net 14.2% in the maternity leave.<br>NOT ON THE PAGES it had: the rates of INPS, INAIL and of the funds of the law, hashes, dates and addresses of the sources.<br>It holds AGAINST THE WORDS of Art. 11 the 173 of a discontinuous worker on the lettera a): kept for the worker and declared (105.20 a month at level 3); and the TFR without the percentage of the caposquadra, which Art. 24 n. 4 names and the closed list of Art. 33 does not.<br>Written after its last reading, on its own words and not read again: the 13.95 at the divisor 208 in the note on the 4 November. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `D1` | Allegato A, lettera b) — custodi, guardiani, portinai, fattorini, uscieri e inservienti (art. 6): divisore 208 | € 1,258.40 | 2027-03-01 |
| `7` | Livello VII — impiegato di 1a categoria Super / Quadro | € 2,325.96 | 2027-03-01 |
| `6` | Livello VI — impiegato di 1a categoria | € 2,093.36 | 2027-03-01 |
| `5` | Livello V — impiegato di 2a categoria | € 1,744.48 | 2027-03-01 |
| `4` | Livello IV — operaio di 4o livello / assistente tecnico | € 1,628.17 | 2027-03-01 |
| `3` | Livello III — operaio specializzato / impiegato di 3a categoria | € 1,511.88 | 2027-03-01 |
| `2` | Livello II — operaio qualificato / impiegato d'ordine | € 1,360.69 | 2027-03-01 |
| `1` | Livello I — manodopera generica | € 1,162.99 | 2027-03-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 8.22 |
| `2` | € 8.22 |
| `3` | € 8.99 |
| `4` | € 9.61 |
| `5` | € 10.46 |
| `6` | € 12.84 |
| `7` | € 13.94 |

## Apprenticeship

**gruppo_1_operai** (type: `percentage`)  
Destination levels: `4`, `5`  
percentage: 1.00

**gruppo_2_operai** (type: `percentage`)  
Destination levels: `3`  
percentage: 1.00

**gruppo_4_operai** (type: `percentage`)  
Destination levels: `2`  
percentage: 1.00

**gruppo_3_operai** (type: `percentage`)  
Destination levels: `2`  
percentage: 1.00

**gruppo_3_impiegati** (type: `percentage`)  
Destination levels: `2`, `3`  
percentage: 1.00

**gruppo_2_impiegati** (type: `percentage`)  
Destination levels: `4`, `5`  
percentage: 1.00

**gruppo_1_impiegati** (type: `percentage`)  
Destination levels: `6`, `7`  
percentage: 1.00

**specialistico_1sp** (type: `percentage`)  
Destination levels: `4`, `5`  
percentage: 1.00

**specialistico_2sp** (type: `percentage`)  
Destination levels: `3`, `4`  
percentage: 1.00

**specialistico_3sp** (type: `percentage`)  
Destination levels: `3`  
percentage: 1.00

**contratto_ante_aprile_2024_livello_2** (type: `percentage`)  
Destination levels: `2`  
percentage: 1.00

**contratto_ante_aprile_2024** (type: `percentage`)  
Destination levels: `3`, `4`, `5`, `6`, `7`  
percentage: 1.00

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

!!! note "sickness_cumulation_window · sickness · impact unknown · resolved"
    The CCNL tier and the comporto are counted on the days of one episode and the relapses it continues. A CCNL that sums the sickness of separate episodes over a window (a calendar year, the last three years) can reach a lower tier or the end of the comporto earlier than the engine shows. The run is affected when an earlier episode outside the relapse chain is recorded. A CCNL whose comporto the engine counts over the calendar year (Commercio Art. 186 and the others with comporto_calendar_year) is not affected.

    **Applies when:** `sickness` applies; the run takes the engine code path.

    **Remediation:** Resolved: every bundled CCNL counts the sickness of several episodes (a cumulation, a comporto over the calendar year or over windows, by equity or of each illness); the last, edilizia-pmi-confapi-aniem, counts Art. 26 and Art. 66 over 20, 24 and 30 months. The code path stays for a CCNL added without such a count; a knowledge test keeps the bundle free of one.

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
| https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/EDILIZIA/CCNL%20_Aniem_Confapi%20Armonizzato_15042025.pdf | altro | 2025-04-15 | [↗](https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/EDILIZIA/CCNL%20_Aniem_Confapi%20Armonizzato_15042025.pdf) |

??? note "Coverage notes"
    SPLIT MODEL: paga_base (changes each tranche) + contingenza (frozen) + EDR (10.33, the sum of the protocol of 31 July 1992, printed in the older CCNL and named on p. 149; Art. 24 point 3 does not list it). Tranche 1: 01/04/2025; Tranche 2: 01/03/2027. Source: FILLEA CGIL testo armonizzato 15/04/2025 (Art. 24, the elements of the pay, and Allegati A and B).
    
    HOURLY DIVISOR: 173, from Art. 11 (PDF p. 35): 'dividendo per 173 i valori minimi mensili'; 208 for the discontinui, the guards and the custodians (same article). Confirmed by official hourly rate column in FILLEA CGIL salary table.
    
    STATED BY THE EMPLOYER (territorial sums of which the bundle holds no table): the indennità territoriale di settore of the operai (Art. 24 point 3), a territorial SecondLevelElement with code 'its', monthly = the hourly amount x 173, apprenticeship_pct true: paid on the hours, in the 4.95%, the 18.5%, the overtime hour, the sick pay, the injury and the TFR; the premio di produzione of the impiegati, code 'premio_produzione'; the EVR (Art. 12 and Art. 39, PDF pp. 35-37 and 76-80), code 'evr', at most 4% of the minimo in force at the signing and 173 hours a month, with extra_months false and tfr_relevant false: outside every percentage and the overtime hour; the mensa and the trasporto (Art. 86, Art. 33), codes 'mensa' and 'trasporto', outside the percentages and the overtime hour and inside the TFR.
    
    EDILCASSA: the operai are paid by the hour (Art. 11 and Art. 24: the monthly elements over 173 times PeriodFacts.ordinary_hours_worked) with the 4.95% riposi annui of Art. 5 in cash and the 18.5% of Art. 18 (8.50% ferie, 10% gratifica natalizia) as a gross earning accrued with the Edilcassa, 14.20% of the base withheld from the net pay (Allegato E); both on the Art. 24 point 4 elements (the 10% of the caposquadra in) of the hours worked and of the paid holidays (8 hours, 9.5 on the 48-hour week of Art. 6), and the 18.5% also on the normal hours of the sick and injury days within the comporto at the Allegato E rates (the 4.95% only on the waiting days of an illness of at most six days, on the day of the injury and at 60% on the three after); the 18.5% is also on the normal hours of the maternity leave (Art. 18, p. 43). Neither is on the EVR, the mensa, the trasporto, the reperibilità, the tools and the driving allowance: excluded by the lists (PDF pp. 30-31 and 42) or no element of point 4. A month without any hour worked, for illness or injury, accrues the gross less its real contributions and taxes (Allegato E point 4). The operai take 12 monthly payments. The run pays the contributions the national text fixes (parameters.health_funds, on Art. 24 point 3): 2.25% of Art. 36 (1.875% the firm, 0.375% the operaio), the quota nazionale of 0.22221% each (Art. 36 c), training and safety 1%, qualification 0.20% (Art. 93), prepensionamenti 0.20% (Art. 41), Sanedil 0.60% on minimo, contingenza, EDR and ITS, on 120 hours at least (Art. 90 bis, p. 149) and the employment fund 0.10% (Art. 95), which stays due in 2026 and 2027: Confapi Aniem did not sign the accord of 8 October 2025 that suspends it for the other building CCNLs. TRAINING AND SAFETY: Allegato D2025 (PDF p. 259) writes 'nella misura massima dell’1%', the table of Art. 21 (p. 55) '(1%) (aliquota fissata da CCNL)': the 1% is a declared reading, 0.4% (7.74 a month at level 3 on 173 hours, all of the firm) more than the 0.60% in force until 2024. A firm not registered leaves them out of EmployerProfile.contractual_funds. The territorial contributions are stated with BilateralFundEvent. Both percentages are also on the piecework profit and on the production premiums (Arts. 5 and 18): stated as individual elements, they are in the base.
    
    PREMIO DI FEDELTÀ (Art. 65, PDF p. 96): one month of the Art. 45 items 1-14 each year after twenty uninterrupted years, on the hire anniversary; on a dismissal not for disciplinary reasons after the first award, the whole months since the last award in twelfths (parameters.loyalty_premium.dismissal_pro_rata). Of the impiegati and quadri alone.
    
    SENIORITY: Art. 49 (p. 87) gives the scatti to 'L'impiegato' only; the operai accrue the Anzianità professionale edile of Art. 29 (p. 64) through the Fondo Unico APE, out of an employer contribution 'nella misura stabilita per ciascuna circoscrizione territoriale'. The engine pays no scatti to a worker stated as operaio (seniority excluded_categories). The APE contribution is an employer contribution to the provincial Edilcassa at the territorial rate: a territorial fund the employer states with BilateralFundEvent (bilateral_funds), like the other provincial Edilcassa contributions, as for edilizia-cooperative-ancpl. A run of levels 1-4 that does not state the category pays the impiegato scatti; level 1 takes the 8.22 of the Impiegati 4a (art. 49).
    
    INPS: reuses 2026-edilizia.json (the edilizia rates by employer size and worker category). The 18.5% accrued with the Edilcassa is pay of the operaio and not a contribution: it is separate and not included in INPS rates (review of 2026-10-30)
    
    APPRENTICESHIP (Art. 94 F to I, PDF pp. 163-165), contracts signed from 1 April 2024. Operai: group 1 60 months to levels 4 and 5 and group 2 51 months to level 3, on the pay of level 3; group 4 36 months and group 3 48 months to level 2, on level 2 (both reach it: Apprentice.track names the group 3; without it the shorter runs). Impiegati: levels 2 and 3 as group 3, levels 4 and 5 as group 2, levels 6 and 7 as group 1. Specialist: 54, 45 and 42 months at 78, 80 and 86% by year, then 91 and 96%, named by the caller. The rates are on the minimo, the contingenza, the ITS, the EVR and the 4.95% (Art. 94 G; the EVR though Art. 39 keeps it out of the other institutes); mensa, trasporto and the allowances by role whole. The semesters of the same training with another firm are stated in Apprentice.prior_periods. A contract signed before 1 April 2024 keeps the earlier pay (letter S, PDF p. 169): the signed accord of 12 November 2014, Art. 94 (PDF pp. 26-30), 75, 85, 87 and 95% by semester to level 2 and 80, 83, 85, 87, 90 and 95% to levels 3 to 7, on the pay of the level of destination, at most 24 and 36 months: the last ends in March 2027 but for the suspensions. The caller names it (track contratto_ante_aprile_2024_livello_2 or contratto_ante_aprile_2024): a run whose employment started before 1 April 2024 asks for it (signed_before); with no start stated it pays the tracks of 2024, 174.09 a month less at level 3 and 384.91 at level 5 in the 31st month. The earlier rules also give those contracts a probation of 35 working days, a resignation with 10, 20 and 30 working days in the first, second and later years, and 30 working days at the end of the training: the run does not hold them, and uses the notice of 2025. First and third level (Art. 94, PDF p. 161): left to further accords, no track. Before this reading an operaio bound for level 3 had the pay of level 2: at 74% 106.77 a month less in 2026. A contract of before April 2024 lasts six months less for who has a secondary diploma relevant to the job (accord of 2014, p. 29): the employer states the end of the training. DECLARED READING: the third specialist group, that ends at level 3, is paid on level 3; letter G gives level 3 by name to the groups 1 and 2 alone.
    
    FONDAPI (Art. 90, PDF pp. 147-148; Allegato Y, pp. 243-245): 1.10% each on the TFR pay for who enrols, and for every worker a contractual contribution of the employer, in force since 1 October 2019 on base 100: 10.00, 11.70, 13.00, 14.00, 15.00, 18.00 and 20.00 a month to an impiegato for 14 payments, whole with at least 15 calendar days worked, in proportion for a part time; 0.0685, 0.0801, 0.0890 and 0.0959 for each hour worked by an operaio (18.5% in), the total of the month rounded to the euro. Allegato Y announces values for the discontinui and the apprentices and prints none: they take those of their level, a declared reading (0.55 a month between the level 2 and the level 1 of an apprentice).
    
    PREMIO DI FEDELTÀ OF A HIRE ON 29 FEBRUARY: Art. 65 (PDF p. 96) pays the premio 'nella ricorrenza della data di assunzione in servizio dell’impiegato' and does not say when that falls in a common year. The engine pays it on 28 February: art. 2963 c.c. ('Se nel mese di scadenza manca tale giorno, il termine si compie con l'ultimo giorno dello stesso mese', Normattiva page sha256 538cecb65f66f35e66d6f4a6d2db89f6fac0ef0cd96b4be3a3947869fe879da7), to which art. 1187 c.c. sends the terms of the obligations, ends a term in months on the last day of the month that lacks the day; it is also the earlier payment (maintainer decision of 2026-12-07 (general criterion: worker-favourable reading)).
    
    COMPORTO OF SEVERAL ILLNESSES, OPERAI (Art. 26 (testo armonizzato 15 aprile 2025), PDF p. 60, https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/EDILIZIA/CCNL%20_Aniem_Confapi%20Armonizzato_15042025.pdf, sha256 25828567c377c4892c46d6e1c47734aef275933f4a3619ee74dc424fd080dcba): 'Nel caso di più malattie o ricadute nella stessa malattia, l'operaio ha diritto alla conservazione del posto per un periodo massimo complessivo di nove mesi nell'arco di 20 mesi consecutivi. L'operaio con un'anzianità superiore a tre anni e mezzo ha diritto alla conservazione del posto per un periodo massimo complessivo di 12 mesi nell'arco di 24 mesi consecutivi.' Modelled for the operai (sickness_rules_by_category.operaio, the base rule with the windows): 274 days within 20 months, 365 within 24 above 42 months of seniority. The impiegati and quadri have their own rule (sickness_rules_by_category.impiegato and quadro, a cumulation): 9, 12 and 15 months (274, 365 and 456 days) within 30 months by seniority, with their pay steps.
    
    SICK PAY OF THE IMPIEGATI (Art. 66, PDF pp. 96-97): one illness 6 months in full, 9 months (3 at 50%) or 12 months (3 at 75%, 3 at 50%) by seniority; several illnesses 9, 12 or 15 months in 30, the first extra month in full and the others at 50% (work_rules.sickness_rules_by_category).
    
    EDILCASSA SUMS IN THE INPS BASE (L. 153/1969 art. 12 c. 6, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1969-04-30;153, Normattiva HTML, sha256 d740720b62ce6a0dffe40f59b044a13a6f3516040cfe532e81436200cad84ca2: 'Le somme a carico del datore di lavoro e del lavoratore versate alle predette casse ad altro titolo sono soggette a contribuzione di previdenza e assistenza nella misura pari al 15 per cento del loro ammontare'): 15% of the employer and worker shares of every BilateralFundEvent of an operaio (the Edilcassa contributions the employer states) joins the INPS base, rounded to the cent on each event (parameters.cassa_edile_inps_base_share); it enters neither the IRPEF nor the TFR base, and the IRPEF base falls by the worker INPS on it. Only the operai are enrolled with the Edilcassa (Art. 36 (PDF pp. 69-70: 'In ciascuna circoscrizione territoriale è istituita la Edilcassa'; 'La quota di contribuzione a carico dell’operaio deve essere trattenuta dal datore di lavoro sulla retribuzione di ogni singolo periodo di paga per il successivo versamento della Edilcassa'), in the Parte I for the operai; Art. 18 (PDF p. 42) accrues the ferie and gratifica natalizia of the operai 'presso l’Edilcassa', which makes it a cassa edile of the statute): an impiegato's BilateralFundEvent, or one of a run that states no category, takes no share. Maintainer decision of 2026-12-08 (general criterion: statutory INPS derivation), the literal reading of edilizia-ance; an event stated with in_cassa_edile_share false takes no share: the caller states so the quote di adesione contrattuale, which the Casse Edili leave out of their 15% (Alessandria, note alla tabella operai of March 2026, p. 1: 'nonché delle quote di adesione contrattuale'; Brescia, contributi of January 2026, p. 2: 'con esclusione di: - quote di adesione contrattuale'), and any line its own Cassa leaves out of its list (user decision of 2026-12-08: each Cassa Edile's own document governs its 15%). The worker's share of a sum in the 15%, withheld from a pay already in the INPS base in full, leaves it and enters at the 15% only (c. 6: 'Le somme a carico del datore di lavoro e del lavoratore versate alle predette casse ad altro titolo'; the Cassa Edile di Vicenza worked payslip of March 2026, p. 1, '( 2.598,58 - 7,89 + 19,84) 2.610,53', https://cevi.it/wp-content/uploads/2026/03/Esempio-di-busta-paga-operaio-dal-01.03.2026.pdf, sha256 848bc922b438de3d122d0a476077672a2309c19b4868fda203209a509d75975f); a sum out of the share keeps the worker's share in the base in full.
    
    TERMINATION NOTICE: arts. 32 and 71, operai 7 or 10 days by service, impiegati by level group and service from the middle or the end of the month with the days before it added, halved on resignation. Levels 1 to 4 hold operai and impiegati: the worker's category (Employment.category) selects the ladder.
    
    4 NOVEMBER OF THE OPERAI (Art. 17, PDF p. 42): eight hours of the elements of Art. 24 point 4, paid by themselves in November, outside the 4.95%, the 18.5% and the contributions of the Edilcassa, which are on the festività of point 3 of the article alone; the A.P.E., which the caller states, is on every holiday of Art. 17. At level 3 in 2026 89.45, without an ITS. DISCONTINUI: the text gives them 9.5 hours; the run pays 8, as the hours of the 4 November have no week of their own: the employer states the hour and a half (16.77 at level 3, once a year, at the 173 the run divides by; 13.95 at the 208 of Art. 11) with a BonusEvent. The impiegati have 1/25 of the month (Art. 44, p. 85). 4 OCTOBER: the list of the operai (Art. 17, p. 41) does not name it, that of the impiegati does (Art. 61). Art. 17 pays the holidays 'a norma di legge': the employer counts it among PeriodFacts.paid_holiday_days, as in the other building texts. An impiegato whose work is tied to that of the site has the calendar of the operai (Art. 61, pp. 93-94).
    
    ALLOWANCES BY ROLE (Employment.roles): caposquadra 10% of the elements of Art. 24 point 3, never less than the operaio qualificato with his 10% (Art. 77, PDF p. 124), for who leads five or more operai and takes part in the work; 14% for more track-laying groups (p. 113, role caposquadra_armamento_piu_gruppi), on the pay of the operaio specializzato, as the 10% of who leads one track-laying group (stated at level 3), both in the 4.95% and in the 18.5% and outside the overtime premium; cassa 8% (Art. 50), direttivo 25% (Art. 48), galleria 25.82 (Art. 52 b), graduates kept in the 2nd category 5% and diplomati kept in the 3rd 8% of the minimo (Art. 77, pp. 123-124). Cassa (who answers for the errors), direttivo, galleria (continuous work, absorbed by a superminimo given neither for merit nor for another reason of its own) and the graduates' percentages (once the probation is over) are of the impiegati: the employer names none of these roles for an operaio. The direttivo is paid whole: a firm that deducts it from a superminimo set for those duties states the superminimo net of it. DECLARED READINGS: the premio di produzione of an impiegato is in the base of the caposquadra and of the direttivo, as the territorial element that for the operai is the ITS (Art. 48 names minimo, contingenza and an 'elemento economico territoriale'); the percentage of the caposquadra is out of the TFR, whose list is closed (Art. 33, 'esclusivamente'), though Art. 24 n. 4 names Art. 33 among the bases it enters: 14.33 a month of quota at level 3.
    
    SICKNESS OF THE OPERAI (Art. 26, PDF pp. 60-61): past the probation and within the months the job is kept (270 days running, nine months in 20; 365 days, twelve months in 24 above three years and a half), one sixth of the weekly hours for six days a week, without the holidays, on minimo, contingenza and ITS: 0.5495 on days 1-3 of an illness of more than 6 days, 1.0495 of more than 12, 0.3795 on the INPS days 4-20, 0.1565 on days 21-180, 0.5495 on days 181-365 without INPS. In the probation the pay and the 18.5% stop ('all’operaio e all’apprendista non in prova'); the 4.95% on the waiting days of an illness of at most 6 days stays, as the clause gives it 'all’operaio'. Unjustified hours of the month before take 1/173 each off the pay of the firm, 1/208 on the 48-hour week. A missed check (Art. 99) takes ten days, then half.
    
    INJURY OF THE OPERAI (Art. 27, PDF pp. 62-63): past the probation the coefficient 0.2538 from the day after the injury and 0.0574 from the 91st day, on a seventh of the weekly hours for every day INAIL pays, beside the 60% of the law on the first three; an occupational disease is paid nine months, also in all in twelve. In the probation the percentages alone, if the worker is then confirmed.
    
    MARRIAGE LEAVE OF THE OPERAI (Art. 28, PDF p. 63): 104 hours of the elements of Art. 24 point 3, the INPS allowance in them, outside the 4.95% and the 18.5%: the article names no percentage. OTHER PAID LEAVES of the operai (assemblies, study, safety delegates, bereavement): their hours are counted in PeriodFacts.ordinary_hours_worked. WEATHER STOPS (Arts. 8 and 9, PDF p. 33): computed from WeatherStopEvent, the integration advanced up to 150 hours not authorised yet; one INPS refuses is recovered and the caller states it.
    
    CUSTODIANS (Art. 6 and Allegato A, letter b): level D1, 5.66 euro an hour, over 208 as the contingenza (Art. 11). A discontinuous worker on row a), as the driver of a concrete mixer, is his level: Art. 6 pays his hours at the hourly minimi printed in the row a) of Allegato A, over 173. DECLARED READING: the contingenza over 173 too, as in the industry, while Art. 11 divides the pay of the discontinui by 208: 105.20 a month more at level 3 on 208 hours. DECLARED READING: the EDR over 208 too, as in the industry. The night guard has 8% (Art. 19 n. 7); an operaio di produzione asked in writing to sleep on the site has 0.52 euro a day, stated as a BonusEvent.
    
    TRASFERTA AND TRANSFERS (Arts. 21, 22, 56 to 58). Operai: 10% of the elements of Art. 24 point 3 for each hour worked past the local limits and out of the comune of residence, none with a night there, where board and lodging are refunded; railway workers 15% for every hour worked in its place (role armamento_ferroviario), in the TFR. DECLARED READING on the unit: the text says 'una diaria del 10%'; on the hours worked it is 8.95 for a day of eight hours at level 3. The 'indennità territoriale temporanea' due when the place of work has a higher total is stated as an element. Impiegati: 15% of the board and lodging, and the indemnity of Art. 57 for a transfer; an operaio the sum agreed under Art. 22, stated as a BonusEvent, as the refund of a home the impiegato cannot find (Art. 58).
    
    HARDSHIP (Arts. 20 and 23): stated by the caller with HardshipWorkEvent, on the hour of Art. 24 point 3, the higher rate absorbing the lower but for the rain; ten provinces have the higher column (inclined planes 23% and dangerous demolitions 22%, 22% and 23% in the other building texts). In galleries (at most 46, 26 and 18%), seagoing work, mountain and malaria zones and the local hardship the rate is the one the provincial agreement sets: the caller states it. Impiegati in the mountains and in caissons (Art. 52) state it as an element.
    
    PIECEWORK (Art. 13): the profit is stated as the individual element 'utile_cottimo' and enters the hour; the run refuses less than 8% of the minimo, 5% for the role concottimista (0.65 and 0.41 an hour at level 3). TFR (Arts. 33 and 72): the closed lists of the text; overtime and its premiums, the leave paid at the end and group A of the hardship out.
    
    A.P.E. (Art. 29, PDF p. 64; Allegato C, p. 189): the contribution of the firm is a rate the national parties set for each area (p. 64), by region with a lower local one where agreed (p. 55), paid by Edilcassa to the operaio. Confapi Aniem did not sign the accord of 8 October 2025 that lists the rates of the Casse Edili, and no table of its Edilcasse is published: the firm states it with BilateralFundEvent (fund 'ape'). The same event holds the 35 euro a firm owes for an operaio declared with fewer than 100 hours not justified (PDF p. 65).
    
    RIGHTS: study leave 150 hours in three years (Art. 92); a fine of at most three hours (Art. 100), and for an unjustified absence of 10% of the pay of its hours (Art. 99: 0.8 of an hour for a day, which the caller applies); union dues of the impiegati by delegation (Art. 75), those of the operai taken by the Edilcassa from what it holds. An impiegato dismissed in the probation is paid to the half or the end of the month (Art. 43); one who leaves, for the days served (declared reading). A late salary bears interest that arises after the run.
    
    APPRENTICE SENIORITY: the texts read rule no amount apart for the apprentices. They accrue the seniority increments of their level like the qualified workers, our reading: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1; parameters.seniority_increments.apprentice_level_amount).
    

## Raw data

The contract file this page is generated from: [`agreement/edilizia-pmi-confapi-aniem.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/edilizia-pmi-confapi-aniem.json).

## Usage example

```python
--8<-- "docs/examples/agreement/edilizia-pmi-confapi-aniem/example.py"
```
