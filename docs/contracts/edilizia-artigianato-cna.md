# CCNL Edilizia e Affini Artigianato

| | |
|---|---|
| **CNEL code** | `F015` |
| **Sector** | edilizia |
| **Family** | `edilizia` |
| **Tax sector** | `artigianato` |
| **Last renewal** | 2025-05-20 |
| **Workers (est.)** | ~350k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - CNA Costruzioni
    - ANAEPA-Confartigianato
    - FIAE-Casartigiani
    - Feneal-UIL
    - Filca-CISL
    - Fillea-CGIL

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | base_salary |

1 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 117 verified / 17 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-05-20 |
| **Last review** | 2026-12-27 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-11-07 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 28 values found verbatim on the cited pages and marked verified; 1 left as they were (derived or not on a text page). |
| 2026-11-08 | gpt-6-sol (ai) | Data fixes proposed by one session from the signed text and confirmed by a second independent session. | corrected | Closed contractual_fund_uncovered. |
| 2026-11-08 | claude-opus-5-5 (ai) | FSBA ordinary contribution, art. 3 of the 2024 regulation, read on the text layer (analysis by a separate model session). | corrected | Added parameters.solidarity_fund FSBA: 0.45%+0.15% up to 15 employees, 0.75%+0.25% above, on the INPS base, fixed terms included. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 65 loyalty premium on cached consolidated PDF page 93. | corrected | Annual anniversary award for clerical employees after twenty years; termination pro rata remains unmodelled. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 65, the elements of the monthly pay and the TFR article, against the loyalty premium encoding, by a separate model session. | corrected | Confirmed the 20 years, the anniversary and the one monthly pay.<br>Corrected: the TFR article is art. 70; the excluded conventional seniority and the 29 February anniversary are recorded as limitation loyalty_service_count. |
| 2026-11-09 | claude-opus-5-5 (ai) | INPS circular 76/2022 p. 7 CIGO activity rates and apprentices. | corrected | Artisan construction operai owe 4.70% CIGO and office staff owe the 1.70%/2.00% headcount rate. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 65 uninterrupted actual service and hire anniversary against the cached PDF page 93. | corrected | A separate actual uninterrupted service start can exclude conventional military seniority without moving the hire anniversary; the common-year leap-day anniversary remains unspecified. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 65 whole-month loyalty twelfths on non-disciplinary dismissal, checked against the cached PDF text layer, page 93. | confirmed | After the preceding earned award, the clause pays whole-month twelfths on dismissal not for disciplinary reasons. |
| 2026-11-14 | claude-opus-5-5 (ai) | INPS circ. 140/2012 par. 3.3 on the apprentice contribution, against the research of a separate model session. | confirmed | The cuneo reductions (0.91) do not apply to apprentices: the artigianato apprentice rates of the bundle are confirmed. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses of the operai, against the research of a separate model session; quote checked on the source text. | corrected | Added the operai comporto windows (9 months in 20, 12 in 24 above three and a half years). |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses of the impiegati of art. 66, OCR of the scanned source, against the research of a separate model session. | corrected | Added the impiegato and quadro windows of several illnesses; the comporto of one illness and the reduced pay months stay a limitation. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[0:holiday], bands[1:night], bands[2:day_shift], bands[3:night_shift], bands[6:night_holiday], bands[7:sunday], bands[8:rest_day], bands[9:saturday_sixth_day], bands[10:holiday], bands[11:night], bands[12:night_shift], bands[13:night_holiday].<br>Left out: bands[4:night]: quote skipped; bands[5:night]: quote skipped; travel: kind share applied by hand. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (regolamento apprendistato, art. 7, PDF p. 168): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant CONTINGENZA = true: Contingenza inclusa espressamente; EDR e indennità quadri non compaiono fra gli elementi percentualizzati.<br>apprenticeship_pct_relevant EDR = false: Contingenza inclusa espressamente; EDR e indennità quadri non compaiono fra gli elementi percentualizzati.<br>apprenticeship_pct_relevant IND_FUN = false: Contingenza inclusa espressamente; EDR e indennità quadri non compaiono fra gli elementi percentualizzati.<br>Clause: La retribuzione dell’apprendista è determinata mediante l’applicazione delle per-
centuali sottoindicate sul minimo di paga, indennità di contingenza, indennità
territoriale di settore, E.v.r. e percentuale per i riposi annui spettante al lavoratore |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:holiday]: the bundle already has a holiday band; bands[1:night]: more night bands the engine cannot tell apart; bands[2:day_shift]: the bundle already has a day_shift band; bands[3:night_shift]: the bundle already has a night_shift band; bands[4:night]: more night bands the engine cannot tell apart; bands[5:night]: more night bands the engine cannot tell apart; bands[6:night_holiday]: the bundle already has a night_holiday band; bands[7:sunday]: the bundle already has a sunday band; bands[8:rest_day]: the bundle already has a rest_day band; bands[9:saturday_sixth_day]: the bundle already has a saturday_sixth_day band; bands[10:holiday]: the bundle already has a holiday band; bands[11:night]: the bundle already has a night band; bands[12:night_shift]: the bundle already has a night_shift band; bands[13:night_holiday]: the bundle already has a night_holiday band; travel: kind share applied by hand. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:holiday]: the bundle already has a holiday band; bands[1:night]: more night bands the engine cannot tell apart; bands[2:day_shift]: the bundle already has a day_shift band; bands[3:night_shift]: the bundle already has a night_shift band; bands[4:night]: more night bands the engine cannot tell apart; bands[5:night]: more night bands the engine cannot tell apart; bands[6:night_holiday]: the bundle already has a night_holiday band; bands[7:sunday]: the bundle already has a sunday band; bands[8:rest_day]: the bundle already has a rest_day band; bands[9:saturday_sixth_day]: the bundle already has a saturday_sixth_day band; bands[10:holiday]: the bundle already has a holiday band; bands[11:night]: the bundle already has a night band; bands[12:night_shift]: the bundle already has a night_shift band; bands[13:night_holiday]: the bundle already has a night_holiday band; travel: kind share applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority. | corrected | The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount). |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:holiday]: the bundle already has a holiday band; bands[1:night]: more night bands the engine cannot tell apart; bands[2:day_shift]: the bundle already has a day_shift band; bands[3:night_shift]: the bundle already has a night_shift band; bands[4:night]: more night bands the engine cannot tell apart; bands[5:night]: more night bands the engine cannot tell apart; bands[6:night_holiday]: the bundle already has a night_holiday band; bands[7:sunday]: the bundle already has a sunday band; bands[8:rest_day]: the bundle already has a rest_day band; bands[9:saturday_sixth_day]: the bundle already has a saturday_sixth_day band; bands[10:holiday]: the bundle already has a holiday band; bands[11:night]: the bundle already has a night band; bands[12:night_shift]: the bundle already has a night_shift band; bands[13:night_holiday]: the bundle already has a night_holiday band; travel: kind share applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | Whether the hours of the supplements are paid on top of the monthly pay, against the signed text. | corrected | 10 bands had no hours_paid_apart. |
| 2026-12-06 | claude-opus-5-5 (ai) | The INPS rates of the artigianato employees item by item against the statutes, the INPS tables of 2007 and the INPS circulars 140/2012, 70/2023 and 3/2006. | confirmed | INPS RATES (artigianato, contribution/2026/artigianato.json): sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2, ARTIGIANATO and ARTIGIANATO EDILE) and 2013 (Tabella 4.1), whose continuity to 2026 is the maintainer decision of 2026-12-05, and derived item by item from the statutes by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker), NASpI 1.31 + 0.30 less the 0.91 exemption = 0.40 + 0.30 (L. 92/2012 art. 2 c. 25-26, INPS circ. 140/2012 'Artigianato'), Fondo di garanzia TFR 0.20 (D.Lgs. 80/1992 art. 4, INPS circ. 70/2023), CUAF 0.43 and maternità 0.46 taken to zero by the exemptions of L. 388/2000 art. 120 and L. 266/2005 art. 1 c. 361-362, malattia 2.22 for the operai: employer 26.93 operai, 24.71 impiegati. The CIGO of the edili (4.70 operai, 1.70 impiegati, INPS circ. 76/2022) is added through meta.cigo_activities. Resting only on the derivation: the IVS split, the gross CUAF 0.43, the maternità 0.46 and the malattia 2.22. |
| 2026-12-07 | claude-opus-5-5 (ai) | Whether the FSBA applies to an artisan construction employer, which pays the CIGO of the edili. | corrected | An employer of the construction activity paid both the CIGO of the edili (4.70% operai, 1.70% impiegati) and the FSBA (0.60%, 1.00% above 15). Art. 10 c. 1 lett. m puts 'imprese industriali e artigiane dell'edilizia e affini' under the CIGO; art. 26 c. 1 sets up the funds 'per i settori che non rientrano nell'ambito di applicazione del Titolo I' and art. 27 is its alternative for the artigianato: the run now drops the fund for an activity of meta.cigo_activities.<br>Above 15 employees such an employer, covered by no fund, owes the CIGS (art. 20 c. 3-bis: 'datori di lavoro non coperti dai fondi di cui agli articoli 26, 27 e 40 e che [...] abbiano occupato mediamente più di quindici dipendenti'), 0.90% with 0.30% on the worker (art. 23 c. 1-bis), absent from the artigianato tables: now added. Apprentices keep the CIGO only. |
| 2026-12-07 | claude-opus-5-5 (ai) | Operai and impiegati of the artisan construction text: the hourly pay of the operai with the 4.95% and the 18.5% Cassa Edile accrual, the monthly payments by category, the hourly base and the overtime bands by category, against the signed text of 20 May 2025. | corrected | additional_months was an assumed 13 for every worker: the impiegati are owed 14 (Art. 63 tredicesima, Art. 64 premio annuo), the operai 12 with the ferie and the gratifica natalizia in the 18.5% of Art. 21.<br>The operai were paid by the month without the 4.95% riposi annui (Art. 7) and the 18.5% Cassa Edile accrual (Art. 21, net 14.20% of Allegato B): now paid by the hour like edilizia-ance.<br>The overtime bands (25% day, 50% night, 50% holiday, from a web page) were wrong: Art. 22 pays the operai 35%, 40% at night, 55% on holidays and 70% at night on holidays, Art. 57 the impiegati 35%, 47%, 55% and 70%.<br>The hourly base of the supplements took the scatti and the EDR: Art. 57 lists Art. 48 items 1-4, 7 and 8, without the scatti (item 6), and neither article lists the EDR. |
| 2026-12-07 | claude-opus-5-5 (ai) | The anniversary of a hire on 29 February for the premio fedeltà of Art. 65. | confirmed | The CCNL is silent; art. 2963 c.c., to which art. 1187 c.c. sends the terms of the obligations, ends a term on the last day of a month that lacks the day: 28 February, the earlier payment, as the engine already does (maintainer decision of 2026-12-07 (general criterion: worker-favourable reading)). |
| 2026-12-07 | claude-opus-5-5 (ai) | The holidays falling on a Sunday and 4 November, impiegati and operai. | corrected | The file had no clause for the holidays on a Sunday: Art. 61 pays the impiegati 1/25 of the monthly pay for each holiday of lett. b) and c) on a Sunday, Art. 47 lett. B 1/25 in November for 4 November.<br>The operai paid by the hour are paid each holiday as hours (Art. 20: 8 hours 'a norma di legge', on a Sunday too in the worker-favourable reading; maintainer decision of 2026-12-07 (general criterion: worker-favourable reading)): the engine no longer adds the Sunday quota of the monthly pay on top of the hours of the holiday treatment. |
| 2026-12-07 | claude-opus-5-5 (ai) | The sickness of the operai (Art. 27) and of the impiegati (Art. 66) against the signed text. | corrected | The operai took a full employer integration for 180 days from a web page: Art. 27 pays the hourly coefficients of the edili on top of the INPS indemnity, as edilizia-ance.<br>The impiegati kept 180 days in full for every seniority: Art. 66 keeps 6, 9 or 12 months with 50% and 75% steps; point 2) is 9 months, the single comporto under the 12 months of several illnesses less the three extra months.<br>The pay of the three extra months of several illnesses is not modelled (limitation impiegati_sickness_extra_months).<br>The absences were counted by 26 days from a web page: Art. 48 and Art. 14 set the hourly quota at 1/173, the day at 8 hours. |
| 2026-12-07 | claude-opus-5-5 (ai) | The trasferta of the operai (Art. 24 A) and of the impiegati (Art. 58). | corrected | The file had no travel allowance: Art. 24 A pays the operai 10% of the hourly elements, none with an overnight stay; Art. 58 pays the impiegati 15% of the documented board and lodging, or of the meals of a whole day away.<br>The 10% of the operai is read per hour worked (maintainer decision of 2026-12-07 (general criterion: worker-favourable reading)). |
| 2026-12-07 | claude-opus-5-5 (ai) | The Cassa Edile accrual and the riposi annui on the sick and injury days of the operai (Art. 21, Art. 27, Art. 28, Allegato B) against the FENEAL text of 22 December 2025. | corrected | The 18.5% Cassa Edile accrual and the 4.95% riposi annui were paid on the hours worked alone: the sick days within the comporto and the injury days now earn them at the Allegato B rates on the normal hours of the day.<br>A work injury of an operaio paid by the hour deducted the injury days from a pay already limited to the hours worked: the deduction is no longer posted for a worker paid by the hour. |
| 2026-12-07 | claude-opus-5-5 (ai) | The daily injury treatment of the operai (Art. 28 Trattamento in caso di infortunio sul lavoro o malattia professionale) against the text (text layer). | corrected | An injury of an operaio paid by the hour paid the statutory amounts only: the coefficients 0.2538 (from day 1 to day 90) and 0.0574 (from day 91) of the hourly base, on the weekly hours over seven for every day INAIL indemnifies, are now paid by the employer. |
| 2026-12-07 | claude-opus-5-5 (ai) | The pay of the three extra months of several illnesses of the impiegati (Art. 66) against the FENEAL text of 22 December 2025. | corrected | The days of several illnesses past the comporto of one illness were paid by the schedule of their illness: they are now paid in full for the first extra month and at 50% for the others, counted on the comporto of the window. The first month is 31 days (maintainer decision of 2026-12-07 (general criterion: worker-favourable reading)).<br>The single comporto from two to six years of seniority is 9 months, as the text reads (maintainer decision of 2026-12-07). |
| 2026-12-08 | claude-opus-5-5 (ai) | The INPS treatment of the sums paid to the Cassa Edile Artigiana (L. 153/1969 art. 12 c. 6, Normattiva HTML of the article in force from 1 January 1998, sha256 checked) and the enrolment of the operai only (FENEAL text of 22 December 2025, Art. 43 (PDF p. 76), text layer). | corrected | The INPS base of an operaio was missing 15% of the Cassa Edile Artigiana contributions the employer states with a BilateralFundEvent; now added (parameters.cassa_edile_inps_base_share).<br>An impiegato is not enrolled with the Cassa: a BilateralFundEvent of an impiegato or of a run of no stated category adds nothing to the INPS base. |
| 2026-12-08 | claude-opus-5-5 (ai) | The 15% of the Cassa Edile sums on the quote di adesione contrattuale the caller states with a BilateralFundEvent, against the Cassa documents that leave them out (Alessandria note alla tabella operai of March 2026, p. 1; Brescia contributi of January 2026, p. 2; text layer, sha256 checked). | corrected | Every event of an operaio took the 15%, quote di adesione contrattuale included; now an event stated with in_cassa_edile_share false takes no share, so the quote keep their withholding and stay out of the INPS base (user decision of 2026-12-08). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | Two texts called the 4.95% on short-illness waiting days and the Cassa Edile accrual on sick days unmodelled (limitation cassa_edile_sickness_accrual, removed); they are the absence rules of RIPOSI_ANNUI and CASSA_EDILE. |
| 2026-12-10 | claude-opus-5-5 (ai) | The worker's share of the sums paid to the Cassa Edile in the INPS base (L. 153/1969 art. 12 c. 6, Normattiva HTML in force from 1 January 1998, sha256 checked, both sentences of c. 6 and c. 4 lett. f located verbatim), against the worked payslip of the Cassa Edile di Vicenza of March 2026 (PDF pp. 1-2, sha256 checked, text extracted with pdftotext). | corrected | The engine kept the worker's share of a Cassa Edile sum in the INPS base in full, already in the gross it is withheld from, and added 15% of it on top: 85% of it too much in the base. Art. 12 c. 6 subjects the sums 'a carico del datore di lavoro e del lavoratore versate alle predette casse ad altro titolo' at 15% only; the worker's share now leaves the base and enters at the share, on the provincial fund rates and on the BilateralFundEvent alike.<br>c. 6 is the special rule of the Casse edili: c. 4 lett. f keeps in the ordinary base the worker's quotas to the other casse, fondi and gestioni, and a sum out of the 15% (a line the provincial Cassa leaves out, the quote di adesione contrattuale) keeps the worker's share in the base in full.<br>The Cassa Edile di Vicenza example, p. 1: '( 2.598,58 - 7,89 + 19,84) 2.610,53', the 0.375% (7.89) deducted, the 15% of the 6.285% of Cassa rates (19.84) added, the quote di adesione contrattuale (4.63 and 13.05) not deducted; note (*): 'sommando alla retribuzione imponibile del mese l'importo derivante dalla moltiplicazione dei primi 4 elementi della paga per il coefficiente percentuale 0,56775%', which is 15% of 6.285% less 0.375%. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of arts. 33 and 72 of the CCNL text of 20 May 2025. | corrected | Arts. 33 and 72: the notice was not encoded; levels 1 to 5 hold operai and impiegati, the impiegati of level 6 have the terms of 1ª super. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 66 of the CCNL of 2025 (PDF pp. 93-94): the seniority of the three points. | corrected | Corrected: 'fino a due anni compiuti', 'fino a sei anni compiuti' and 'superiore a sei anni compiuti': 25 and 73 to 24 and 72 months.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 77 of the testo integrale of 20 May 2025 (PDF pp. 102-109), the table of the levels and their declaratorie. | corrected | Art. 77 lists impiegati and operai at each level from 1 to 5; the file reserved them to operai, so an impiegato was refused although the note on the notice told him to state the category.<br>Art. 77 says the levels are common 'esclusivamente per i minimi di retribuzione contrattuale': the rest goes by category. |
| 2026-12-23 | claude-opus-5-6 (ai) | 4 October in the list of the holidays, print of December 2025, PDF p. 41. | confirmed | 4 October searched on 23 December 2026: the print of December 2025 (PDF p. 41, sha256 df6317b0...) has a closed list of holidays without it. Art. 20 pays the operaio the holidays 'a norma di legge': the caller counts 4 October among PeriodFacts.paid_holiday_days. |
| 2026-12-23 | claude-opus-5-6 (ai) | The maternity top-up: Art. 81 - Diritti, Tutela della maternità e paternità, PDF p. 122 (page image). | corrected | The file had no maternity rule: the leave had the indemnity of the INPS alone, and the clause gives 100% of the pay. |
| 2026-12-24 | claude-opus-5-6 (ai) | The accord of 4 July 2025 on the Prevedi contribution, tables A and B on the page images, and the addendum of 15 July 2025. | corrected | The accord starts from the hires of 1 October 2025; a fixed term of up to three months of a worker hired before owed the contribution and paid none.<br>A permanent hire paid the contribution from the first month instead of the fourth, and the sum at the end of an employment of up to three months was not paid. |
| 2026-12-24 | claude-opus-5-6 (ai) | Sanedil: rate, base, minimum hours and start for operai and impiegati. | corrected | The contribution of the employer to Sanedil was missing: 0.60% for the operai and 0.26% for the impiegati. |
| 2026-12-24 | claude-opus-5-6 (ai) | Ferie, permits and TFR of the impiegati and quadri, read on the images of the pages. | corrected | The ferie and the 88 hours of permits of the impiegati were missing: what was left at the end, and the permits left on 30 June, was not paid.<br>The 22 days of ferie after five years came from a website: art. 18 and art. 62 give four weeks to all. |
| 2026-12-24 | claude-opus-5-6 (ai) | The renewal of 20 May 2025 and the minimo before it, for the 5% of L. 199/2025 art. 1 c. 7, read on the image of PDF p. 156. | corrected | The renewal was not listed: a worker with employment income of 2025 up to 33,000 had ordinary IRPEF on the whole minimo and a provisional result.<br>DERIVED: the minimo before is the new minimo of 1 May 2025 less the increase of the same day, both printed in Allegato A (level 4: 1,485.23 - 104.25 = 1,380.98). The table of the earlier agreement was not read.<br>The renewal does not touch the 140.00 of the quadri, in force since 2008.<br>DECLARED LIMIT: the 18.5% for ferie and gratifica natalizia and the 4.95% for the riposi, paid with the hourly pay of the operai, also rise with the minimo; the 5% is counted only on the increment in the minimo of the hours paid. |
| 2026-12-24 | claude-opus-5-6 (ai) | The elements the sick pay of the impiegati and quadri is made of, read on the page images. | corrected | Art. 66 measures it on nn. 1 to 8 of art. 48: the sick pay also held the mensa and the trasporto of a second-level agreement, which the clause leaves out.<br>DECLARED READING: the EDR is not in the list of the elements of pay nor in the one of what is left out; the sick pay keeps it, as the clause owes the 'intero trattamento economico'. The other reading takes 10.33 a month away.<br>OPEN, not encoded: no sick pay in probation, and its loss after a missed medical check (whole for ten days, half after), which this text also provides. |
| 2026-12-24 | claude-opus-5-6 (ai) | Injury of the impiegati (art. 67), sickness in the probation (art. 66) and after a missed medical check (art. 87), read on the page images. | corrected | The injury of an impiegato was paid at the statutory amounts alone: 60% of the waiting days and no top-up of the INAIL indemnity. Art. 67 gives the pay of the sickness.<br>A sickness in the probation was paid: art. 66 leaves it out.<br>A missed medical check stopped the run: art. 87 says what is lost.<br>OPEN, not encoded: art. 87 is for the operai too, for the pay of the firm and of the fund of the sector. Their sick pay is by hourly coefficients, on which the loss is not computed: a missed check of an operaio still stops the run. |
| 2026-12-24 | claude-opus-5-6 (ai) | The pay an unpaid absence divides, apart from the base of the overtime premiums. | corrected | Art. 48 (pp. 84-85, page images) lists the seniority increments among the elements it divides by 173 (n. 6); the overtime premiums of art. 57 leave them out. The quota of an absence took the base of the premiums: the increments are now in. The EDR stays out, being in no number of the list.<br>Level 5 with increments, one day in March 2026: 100.30 before, 103.20 now. |
| 2026-12-26 | claude-opus-5-6 (ai) | The professional apprentices: groups, months, percentages and the level they apply to, Allegato D read in the FENEAL print and compared word by word with the FILCA one. | corrected | Two standard tracks mixed the groups with the levels: the 4th group (36 months) was paid towards level 4, and the percentages applied to the level reached. Allegato D applies them to level 3 for the groups 1 and 2 and to level 2 for the others. Level 3 is reached in 51 months by the operai and in 48 by the impiegati, levels 4 and 5 in 60 and 51, 6 and 7 (without a track before) in 60, level 2 (without a track before) in 36 or 48.<br>First semester in 2026, minimo and contingenza, the track named (without a name levels 3 to 5 were refused): level 5 operaio and impiegato 1,605.03 before, 1,438.98 now; level 4 1,519.96 before, 1,438.98 now; level 3 operaio 1,438.98, unchanged; level 3 impiegato 1,438.98 before, 1,328.61 now.<br>DECLARED READING: the impiegati take the level of the groups 1 and 2, because Art. 6 gives them their 'progressione retributiva' and Art. 7 defines it on level 3. The other reading, the level reached, would pay an apprentice to level 7 598.42 more a month in the first semester, one to level 5 166.05 more.<br>DECLARED READING: the 3 Sp of Art. 9 is on level 3, better for the worker than the level 2 of the 3rd group (116.34 less a month). |
| 2026-12-26 | claude-opus-5-6 (ai) | The fixed elements of the pay: ex contingenza, EDR, indennità di funzione, hourly divisor. | corrected | The ex contingenza came from a commercial site: level 5 was 522.92 and level 6 529.12. The signed table of 30 January 2020 and the text of 2004 print 522.91 and 529.11.<br>The superminimo now takes off up to half of the indennità di funzione of a quadro (Art. 78): with 100.00 of superminimo 70.00 less a month. |
| 2026-12-26 | claude-opus-5-6 (ai) | The contributions of the Cassa Edile the national text fixes, for the firm and for the operaio. | corrected | The run paid none of them. An operaio of level 3 with 173 hours in 2026 (base 1,944.57) has 7.29 of Cassa Edile and 4.32 of quota nazionale withheld from the net; the firm pays 36.46 + 4.32 + 19.45 + 3.89 + 3.89 + 1.95 + 2.00.<br>DECLARED READING: the quota nazionale is 0.18% from each side.<br>DECLARED READING: formazione e sicurezza and qualificazione del settore on the elements of Art. 25 point 3.<br>OPEN, not encoded: the A.P.E. rate of each region, not in this text. |
| 2026-12-26 | claude-opus-5-6 (ai) | The 4 November of the operai, Art. 20 and Art. 25. | corrected | The run paid the 4 November to the impiegati alone. Eight hours in 2026: level 1 74.44, level 2 83.03, level 3 89.93, level 4 94.98, level 5 100.30. |
| 2026-12-26 | claude-opus-5-6 (ai) | Overtime, night, holiday and part-time premiums, the TFR base and the sickness and injury bases, on Arts. 8, 22, 27, 28, 38, 47, 57, 70, 87 and 97. | corrected | The premiums printed were right; the part-time bands, the night guard, the continuous night, the Saturday of the impiegati and the quadri in the impiegati rows were missing.<br>The indennità territoriale di settore was out of the hour and of the sickness and injury bases.<br>DECLARED GAP: the scatti are not in the supplementary hour of an impiegato, 0.44 an hour at most at level 5. |
| 2026-12-26 | claude-opus-5-6 (ai) | Rarer pay of the operai: caposquadra, rail sites, higher duties, hardship, piecework, marriage leave, weather stops, courses, study. | corrected | None of these clauses was computed. Most are word for word the ones of the industry text.<br>DECLARED READING: the hardship shares add up, no clause saying that one absorbs the other.<br>The figures of nn. 6 and 8 of Art. 23 are blank in the print of 2025: taken from the text of 2004. |
| 2026-12-26 | claude-opus-5-6 (ai) | Allowances and rules of the impiegati: Arts. 46, 51, 53, 54, 57, 63, 64, 76 and 77. | corrected | The 8% of the cash, the 25% of the direttivi, the 7.75 of the tunnels, the 5% of the graduates and the 8% of the diplomati were missing.<br>DECLARED READING: the 8% of the diplomati is due at levels 3 and 4.<br>OPEN: Art. 53 a gives the impiegati the caisson rates of the operai, which Art. 23 of this text does not print. |
| 2026-12-26 | claude-opus-5-6 (ai) | The accord of 8 October 2025 (Allegato 49 of the coordinated text of the industry, PDF pp. 330-336), signed by the four crafts associations too: the regional rates of the APE and the FIO. | corrected | The APE contribution of the firm was stated by the caller alone: 107 provinces have now the rate of their region, 59.11 a month at level 3 in Veneto and 47.25 in Lazio.<br>The 0.10% of the FIO was charged in 2026: points 10 of the accord suspends it from 1 January 2026 to 31 December 2027.<br>DECLARED READING: the APE rate the firm pays to its Cassa Edile is the one the Cassa pays to the fund; no table of a crafts Cassa was read. |
| 2026-12-26 | claude-opus-5-6 (ai) | The clauses with no census row or an open one, article by article on the print of 20 May 2025: Arts. 5 to 26, 32, 40 to 42, 48 to 62, 65, 77, 78, 80 to 91, Allegati F, G (pp. 167-172), L (pp. 182-185), M, N, O, P, Q (pp. 202-206), R (pp. 209-214), S (pp. 215-218) and the annexes of 2025; the contribution for the union representatives in the text of 15 June 2000 (CNEL archive 4845). | corrected | The EVR and the allowances of the place entered the 4.95% and the 18.5% of an operaio: 20.28 on an EVR of 86.50.<br>A fine was cut to the four hours of the law, not to the three of Art. 88, nor to the three of the retribuzione base of Art. 87.<br>Note 9 named the FSBA as the fund of the sector: a building firm pays the CIGO.<br>OPEN: the minimi of the lettera b) of the table are in no signed text after 2004.<br>OPEN: the contribution for the union representatives of the territory (Art. 91) has no amount in force: 9,000 lire a year (4.65 euro) in the accord of 21 July 1988.<br>OPEN: the job retention of nine months of an occupational disease (Art. 28) is not counted. |
| 2026-12-26 | claude-opus-5-6 (ai) | The minimi of the lettera b), the nine months of an occupational disease, the activity of the employer for the CIGO, the contribution for the union representatives (Art. 91) and the paid hours of the operai among the clauses with no amount. | corrected | A custodian was paid the level 1 as if it were his minimo: the run of these roles is now not payable.<br>The treatment of an occupational disease went on after the nine months of Art. 28.<br>A firm that stated no activity was charged the FSBA and stopped: it is now a building firm, 102.63 a month more at level 3 (661.23 to 763.86, up to 15 employees).<br>OPEN: Art. 91 B now rests on the accord of 23 November 2016 (Allegato G), which has no amount; the 7,500 and 1,500 lire a year are in point 5 of the accord of 21 July 1988, attached to the CCNL of 15 June 2000 and to that of 2004. |
| 2026-12-26 | claude-opus-5-6 (ai) | The numbers of the elements of Art. 48 in the signed text and in the print, for the clauses that recall them (Arts. 47, 57 and 97), and the contribution for the union representatives (Art. 91). | corrected | The overtime, night, shift and holiday premiums of the impiegati and quadri left the scatti out, read as n. 6 in the print. The signed text (CNEL 224212, PDF p. 68, page image) numbers them 7, and Art. 57 names 7: they are in. Level 5 with three scatti, ten hours of overtime by day: 169.25 before, 172.19 now.<br>The 8% of the Saturday of an impiegato left out the indennità speciale of Art. 51, n. 6 of the signed text, which Art. 47 names: 8.02 before, 10.03 now for eight hours at level 5.<br>DECLARED READING: Art. 97 (part time) names the numbers 1 to 6, 8 and 9. The numbers of the print pay the scatti and the cassa too and are kept; those of the signed text would leave them out.<br>DECLARED READING: the elements 1 to 12 of Arts. 62 to 65 keep any other allowance, n. 12 of the print and n. 13 of the signed text.<br>The contribution for the union representatives has no amount in the text in force: the firm that owes it states it. |
| 2026-12-26 | claude-opus-5-6 (ai) | The rows a second reading of 26 December 2026 did not find supported, each settled on its page: the hardship table of Art. 23 on the scan of the signed text, the probation of the operai, the study hours of a part time, and the notes and provenance of the rules named below. Written at 2026-12-26T18:23:09Z and completed at 2026-12-26T18:37:25Z. | corrected | Art. 23 A n. 14, water or mud above 12 cm: 17% and 35% before, 16% and 28% now, as in the signed text (CNEL 224212, PDF p. 35, page image). Eight hours at level 3: 15.29 before and 14.39 now; 31.47 before and 25.18 now in the ten provinces of the extra column. Every other figure of the table is the same on the images of pp. 34-36, nn. 6 and 8 included, which the print leaves blank.<br>Arts. 27 and 28: an operaio in the probation got the coefficients of the sickness and of the injury, which are of who is 'non in prova'. Ill from 2 to 11 March 2026 at level 3: 294.16 of the firm before, nothing now, nor the 18.5% and the 4.95% of those days; injured from 9 to 29 March: 326.03 before, nothing now, the percentage of Art. 21 kept (p. 58).<br>Arts. 86 and 97: the 150 hours of study of a part time are in proportion: 75 on half the week.<br>Art. 46: the probation of an impiegato was right already; the sickness and the injury get no pay of the CCNL, and the 60% of the waiting days is of the law.<br>The readings that move money, with the size of the other one, are in the notes 1, 2, 3, 4, 6, 8, 9, 11, 14, 15 and 16 and in the provenance of the rules checked.<br>Allegato C-2025: for the first three periods of a transfer the A.P.E. of the home Cassa is stated with a BilateralFundEvent of fund ape; the province stays that of the works, which gives the extra column of Art. 23 (25.18 and not 14.39 at Ravenna for eight hours in water).<br>Art. 28: in the probation the 4.95% and the 2.97% of the first four days of an injury stay, a reading declared with its size (12.46 for the case above); readings of the notice, of the end of the probation, of the maternity, of the ferie paid at the end and of the funds have their size too. |
| 2026-12-26 | claude-opus-5-6 (ai) | Two rows of the last reading by another model, settled on their pages: the category of level 6 (Art. 77, PDF p. 103) and what the INPS table of 2007 prints (note 9). Written at 20:04. | corrected | Art. 77: 'Appartengono a questo livello gli impiegati sia tecnici che amministrativi con funzioni direttive': level 6 was open to an operaio too, who is now refused.<br>The table of 2007 has the CUAF and the maternità at zero and, for the building firms, 5.20 of CIG besides the 0.80 of DS speciale: words of the note, no rate changes. |
| 2026-12-26 | claude-opus-5-6 (ai) | The 4.95% of the waiting days of a short illness in the probation (Art. 27, PDF p. 56), after the reading of the same clause of Edilizia ANCE by another model. Written at 20:14. | corrected | The clause gives the 4.95% 'all’operaio', without 'non in prova': it is paid in the probation too, 13.35 for three days at level 3, nothing before. |
| 2026-12-27 | claude-opus-5-6 (ai) | The EDR and the function allowance of the quadri in the base of the TFR (Arts. 38 and 70, PDF pp. 63 and 96). | corrected | Art. 70 names the EDR for the impiegati, Art. 38 does not for the operai: out of their TFR, 0.77 a month less of quota.<br>The allowance of the quadri is not on the list of Art. 70 either: kept in, a declared reading. |
| 2026-12-27 | claude-opus-5-6 (ai) | The rows a second model found wrong or incomplete in the notes and in the allowances of the levels (print of 20 May 2025, pp. 53-56, 86-88, 102, 111-112, 134, 136-137 and 242). | corrected | Art. 77 puts impiegati at level 1 too: the 8% of who handles money and the 7.75 of who works in a gallery were missing there.<br>Which Cassa receives two contributions, the 2.70 of the impiegati in the table of 2007, the pages of the railway works, the words of Art. 91 B: wording, no amount moves. |
| 2026-12-27 | claude-opus-5-6 (ai) | Sentences completed after the final reading of the rules and notes. | corrected | The final reading by a second model found these sentences incomplete or wrong: they now say what the pages say; no amount of a payslip moves.<br>The hours away of the operai in sickness, injury, maternity, paternity and gender-violence leave are in the TFR base at the pay of an hour worked (art. 2120 c. 3 c.c.): before, only the 18.5% of the days was. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `7Q` | Quadro — manager with statutory Quadro status (Art. 2095 c.c., L. 190/1985) | € 2,358.36 | 2028-01-01 |
| `7` | Senior executive employee / site manager — site manager / senior technical staff | € 2,358.36 | 2028-01-01 |
| `6` | Technical employee / worker with supervisory duties — technical staff or team leader | € 2,097.48 | 2028-01-01 |
| `5` | Highly specialised worker — highly specialized worker | € 1,748.04 | 2028-01-01 |
| `4` | Specialised worker — specialized construction worker | € 1,628.40 | 2028-01-01 |
| `3` | First-category worker — skilled worker | € 1,515.12 | 2028-01-01 |
| `2` | Second-category worker — semi-skilled worker | € 1,358.35 | 2028-01-01 |
| `1` | Common worker — unskilled construction worker | € 1,165.30 | 2028-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 0.00 |
| `2` | € 9.86 |
| `3` | € 10.78 |
| `4` | € 11.54 |
| `5` | € 12.55 |
| `6` | € 15.42 |
| `7` | € 16.73 |
| `7Q` | € 16.73 |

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

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! warning "edilizia-artigianato-cna/minimi_letter_b_custodians · base_salary · impact unknown · unsourced"
    CUSTODI, GUARDIANI, PORTINAI, FATTORINI, USCIERI, INSERVIENTI (Art. 8 A, PDF p. 33: 'per i quali valgono i minimi di paga base oraria di cui alla lettera b) della medesima tabella'): no signed text after the one of 1 October 2004 prints those minimi. Employment.roles names them (custode, guardiano, portinaio, fattorino, usciere, inserviente) and the run is then not payable. The amounts shown are those of the level stated: at level 1 9.31 an hour in 2026, about 1.13 more than the 8.17 that the measure of 2004 (90% of the minimo, with the ex contingenza over 208 hours, both without the EDR) would give, about 235 a month on 208 hours; neither is a signed minimo of theirs. A custodian given as a plain level 1, without the role, is paid as level 1. The guardiano is one of them in the words of Art. 8 A, so the role that has the 8% of the night (Art. 22 n. 7) stops the run too.

    **Applies when:** `base_salary` applies; category in operaio.

    **Remediation:** Find the minimi of the lettera b) in force in a signed text (allegato A of the CCNL, or a Cassa Edile table that cites it) and pay them to these roles.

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

!!! note "cassa_edile_net_without_work · base_salary · impact yes · resolved"
    In a pay period without any hour worked (a month wholly of sickness or injury), the Allegato on the withholdings of the edilizia CCNLs (point 4: 'Il sistema convenzionale previsto dai punti precedenti non si applica per i periodi di paga nei quali non vi sia retribuzione diretta a carico del datore di lavoro per lavoro prestato per l'intero periodo (malattia e infortunio). Pertanto in tali casi le imposte ed i contributi effettivi sugli accantonamenti sono detratti dall'impresa dagli accantonamenti stessi.') accrues with the Cassa Edile the gross percentage less the real contributions and taxes on it, not the conventional net rate. The engine sets each accrual of such a run, once its contributions and IRPEF are known, to the gross percentage less its pro rata share of the employee contributions (over their base) and of the IRPEF of the period (over its taxable income), by maintainer decision of 2026-12-07; the worker's net pay keeps the rest.

    **Applies when:** `base_salary` applies; the run takes the engine code path.

    **Remediation:** Resolved: ccnl_engine.compensation.hourly.absence.services.attribute_accruals sets the accrual of a run without hours worked net of its real withholdings.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL dipendenti delle imprese artigiane e delle PMI industriali dell'edilizia e affini, testo integrale armonizzato 20 maggio 2025 (FENEAL-UIL) | associazione | 2025-05-20 | [↗](https://www.fenealuil.it/wp-content/uploads/2026/02/20251222_CCNL_EDILIZIA-ARTIGIANI-E-PMI.pdf) |
| CCNL edilizia artigianato, rinnovo del 30 gennaio 2020 (archivio CNEL, 117325) | associazione | 2020-01-30 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/117325) |

??? note "Coverage notes"
    PAY: the minimi of Allegato A (testo integrale 20 maggio 2025, PDF p. 156; May 2025, January 2026, 2027 and 2028), the ex contingenza and the EDR of the table of the renewal of 30 January 2020 (CNEL archive 117325, pp. 6 and 10), frozen since 1992: the later texts print the minimi alone.
    
    Level 7Q is the quadro of Art. 78 (PDF p. 121): the pay of level 7 and an indennità di funzione of 140.00 a month, which absorbs the individual superminimo up to half of it. No table prints a row of the quadro: that he is of level 7 is written in the CCNL of 15 June 2000 ('Quadro inquadrato al 7° livello', CNEL 4845), and the text in force sends him to the rules of the impiegati for the rest.
    
    SENIORITY (Art. 56, testo integrale 20 maggio 2025, pp. 87-88): one scatto per biennio, at most five, for the impiegato only: level 7 16.73, 6 15.42, 5 12.55, 4 11.54, 3 10.78, 2 9.86 (7Q takes level 7). The increment starts from the first of the month after the two years; the service in firms of the same group counts, and the caller states the date it starts from. After a passage to a higher category the increments accrued keep their amount: he states them as an individual element, and the part of a biennium already run counts in the new category. A rise of merit does not absorb the increments. The operai accrue the Anzianità professionale edile of Art. 31 (p. 59) through the Fondo Unico APE, out of a territorial employer contribution: the engine pays them no scatti (excluded_categories operaio); a run that does not state the category is paid the scatti of the level.
    
    CASSA EDILE: the operai are paid by the hour (Art. 25 point 1 and Art. 14: the monthly elements over 173 times PeriodFacts.ordinary_hours_worked) with the 4.95% riposi annui of Art. 7 in cash and the 18.5% of Art. 21 (8.50% ferie, 10% gratifica natalizia) as a gross earning accrued with the Cassa Edile, 14.20% of the base withheld from the net pay (Allegato B); both on the Art. 25 point 3 elements (with the 10% of a caposquadra, point 4, and the profit of piecework) of the ordinary hours and of the 8 hours of each holiday of Art. 20 point 3 (10 for the discontinui on 48 hours). Both percentages are also on the production premiums and the cottimi impropri, which are stated as individual elements. The impiegati are paid 14 months (Art. 63 and 64), the operai 12. The run pays the contributions the national text fixes (parameters.health_funds): 2.25% of Art. 43 (1.875% of the firm, 0.375% of the operaio), the quota nazionale of Allegato E, formazione e sicurezza 1%, qualificazione del settore 0.20%, prepensionamenti 0.20%, FIO 0.10% (nothing in 2026 and 2027, accord of 8 October 2025 point 10), FAQS 2.00 a month, Sanedil, and the A.P.E. of Art. 31 at the rate of the region of PeriodFacts.work_province (territorial tables edilizia-artigianato, on 160 hours at least). For a trasferta to a site opened after 1 October 2025 (Allegato C-2025, pp. 240-242) the A.P.E. is that of the home Cassa for the first three pay periods and that of the place of the works from the fourth: work_province stays the place of the works, which sets the premiums of Art. 23 too; for the first three periods the caller states the A.P.E. of the home Cassa with a BilateralFundEvent whose fund is ape, which takes the place of the one of the region, and the RLST of the same Cassa. The 0.75% of the running of the Cassa follows the A.P.E. from the fourth period, and 0.60% of the 1% of training and safety goes to the Cassa of the works from the first: the rates are the same, only who receives them changes. An employer that names its funds in EmployerProfile.contractual_funds pays those alone, and the A.P.E. besides. The RLST, the territorial quota di adesione and the lower rates of the virtuous firms are of each territory: the caller states them with a BilateralFundEvent that names the fund.
    
    APPRENTICES (Allegato D, PDF pp. 167-170): each group has its months, its percentages and the level they apply to, 3 for the groups 1 and 2 and 2 for the others, whatever the level reached. The groups of Art. 9 have their own percentages and no level named: level 3 for the three of them is our reading, for 3 Sp too (on level 2 it would have 116.34 a month less at 78% in 2026). For an impiegato that ends at level 2 or 3 the text gives the duration of group 3 alone; its percentages are our reading. The EDR, the mensa, the trasporto and the indennità di funzione, which the list of Art. 7 does not name, are paid whole: a reading too, 10.33 x 22% = 2.27 a month for the EDR at 78%. After the last semester the pay is that of the level reached; in the notice at the end the rules of the apprentice go on (Art. 16): the caller keeps the apprentice contract. An apprentice that comes from another firm starts from the semester he had reached (Art. 5): the caller states the months passed. Employment.category tells apart the operai and the impiegati of a level. Paid only when Apprentice.track names them: the 3rd group of the operai, which ends at level 2 like the 4th, and the three specialist groups of Art. 9. A prolongation for suspensions of 60 days (Art. 17) is a choice of the employer: he states the months that pass, the suspensions counting for the progression of the pay. The contracts signed before 1 October 2023 keep their old groups and months; only the percentage is brought to the new one, from the semester after the one that was running on 1 January 2024 (Art. 18): the caller states the months, and an old group that is longer than the new one is not modelled.
    
    INPS contribution rates from 2026-artigianato.json (artigianato sector). The 18.5% Cassa Edile accrual of the operai is in the INPS base (parameters.hourly_pay); the contributions a province adds to the national ones are stated by the employer.
    
    Layer 3: overtime is modelled by category (Art. 22 operai, Art. 57 impiegati), with the premiums on ordinary night, shift and holiday hours (work_rules.time_supplements). SHIFTS OF AN OPERAIO (signed text, p. 33): the premiums nn. 1, 2, 3, 4, 9 and 11 hold in the shifts too and absorb the 14% of n. 6: for overtime, a holiday or a night out of his turn the caller states that event alone, not the night shift one with it. The 12% of n. 5 is not named among the absorbed and n. 10 (50%) is not named among those of the shifts. DECLARED READING: the 12% adds to them, 10.79 for eight hours at level 3; the 28% of n. 4 is for the nights out of the turn, as otherwise the 14% would never be paid (12.59 more for eight hours). A rest day moved without notice has the 45% beside the 8% of the Sunday worked ('anche', Art. 10): two events; the operai Cassa Edile accrual is parameters.hourly_pay.
    
    APPRENTICE INPS RATES (artigianato): 10% of L. 296/2006 art. 1 c. 773 plus the 1.61% NASpI and integrativo, 11.61% for the employer (3.11% and 4.61% in the first two years of a firm up to 9 employees) and 5.84% for the worker. The 0.91 reduction of the artisan employers does not apply to apprentices: 'sul contributo per gli apprendisti non trovano applicazione le riduzioni del cuneo contributivo di cui alle leggi n. 388/2000 e n. 266/2005' (INPS circ. 140/2012 par. 3.3, https://servizi2.inps.it/servizi/Bussola/VisualizzaDoc.aspx?sVirtualURL=/Circolari/Circolare%20numero%20140%20del%2014-12-2012.htm, sha256 67d04317e66825fdb2cf6aa0b3106e644d76461e3e6ec17cd456b307948701a7). The wage-integration contribution of a firm of the building activity is the CIGO (D.Lgs. 148/2015 art. 10 c. 1 lett. m: 'imprese industriali e artigiane dell'edilizia e affini'), charged also when EmployerProfile.activity is not stated, with the notice cigo_activity_unknown (meta.cigo_activity_default); an employer that states another activity is charged the FSBA of the other crafts (paid outside INPS, F24, code EBNA). A crafts firm of the 'indotto' (more than 15 employees, INPS code 3X) that had the CIGS is under the FSBA too: it states its own activity.
    
    PREMIO FEDELTÀ OF A HIRE ON 29 FEBRUARY: Art. 65 (PDF p. 93) pays the premio 'nella ricorrenza della data di assunzione in servizio dell’impiegato' and does not say when that falls in a common year. The engine pays it on 28 February: art. 2963 c.c. ('Se nel mese di scadenza manca tale giorno, il termine si compie con l'ultimo giorno dello stesso mese', Normattiva page sha256 538cecb65f66f35e66d6f4a6d2db89f6fac0ef0cd96b4be3a3947869fe879da7), to which art. 1187 c.c. sends the terms of the obligations, ends a term in months on the last day of the month that lacks the day; it is also the earlier payment (maintainer decision of 2026-12-07 (general criterion: worker-favourable reading)).
    
    SICKNESS OF THE OPERAI (Art. 27, PDF pp. 55-56): the employer integration by the hour of edilizia-ance (coefficients 0.5495 for the first three days of an illness over six days, 1.0495 for them over twelve, then 0.3795, 0.1565 and 0.5495, on one sixth of the weekly hours, six days a week without the holidays), less 1/173 for each hour of unjustified absence of the month before (1/208 for the discontinui), which the caller states, nothing in the probation, the job kept 274 days within 20 months, 365 within 24 above 42 months of seniority (sickness_rules_by_category.operaio). The 4.95% on the waiting days of an illness of at most 6 days and the Cassa Edile accrual on the sick days are the absence rules of RIPOSI_ANNUI and CASSA_EDILE (parameters.hourly_pay.percentages). A regional agreement may set other coefficients for the first three days: the run pays the national ones.
    
    CASSA EDILE ARTIGIANA SUMS IN THE INPS BASE (L. 153/1969 art. 12 c. 6, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1969-04-30;153, Normattiva HTML, sha256 d740720b62ce6a0dffe40f59b044a13a6f3516040cfe532e81436200cad84ca2: 'Le somme a carico del datore di lavoro e del lavoratore versate alle predette casse ad altro titolo sono soggette a contribuzione di previdenza e assistenza nella misura pari al 15 per cento del loro ammontare'): 15% of the employer and worker shares of every BilateralFundEvent of an operaio (the Cassa Edile Artigiana contributions the employer states) joins the INPS base, rounded to the cent on each event (parameters.cassa_edile_inps_base_share); it enters neither the IRPEF nor the TFR base, and the IRPEF base falls by the worker INPS on it. Only the operai are enrolled with the Cassa Edile Artigiana (Art. 43 (PDF p. 76: 'La quota di contribuzione a carico dell’operaio deve essere trattenuta dal datore di lavoro sulla retribuzione di ogni singolo periodo di paga per il successivo versamento alla Cassa Edile Artigiana'), in the Parte Prima for the operai): an impiegato's BilateralFundEvent, or one of a run that states no category, takes no share. Maintainer decision of 2026-12-08 (general criterion: statutory INPS derivation), the literal reading of edilizia-ance; an event stated with in_cassa_edile_share false takes no share: the caller states so the quote di adesione contrattuale, which the Casse Edili leave out of their 15% (Alessandria, note alla tabella operai of March 2026, p. 1: 'nonché delle quote di adesione contrattuale'; Brescia, contributi of January 2026, p. 2: 'con esclusione di: - quote di adesione contrattuale'), and any line its own Cassa leaves out of its list (user decision of 2026-12-08: each Cassa Edile's own document governs its 15%). The worker's share of a sum in the 15%, withheld from a pay already in the INPS base in full, leaves it and enters at the 15% only (c. 6: 'Le somme a carico del datore di lavoro e del lavoratore versate alle predette casse ad altro titolo'; the Cassa Edile di Vicenza worked payslip of March 2026, p. 1, '( 2.598,58 - 7,89 + 19,84) 2.610,53', https://cevi.it/wp-content/uploads/2026/03/Esempio-di-busta-paga-operaio-dal-01.03.2026.pdf, sha256 848bc922b438de3d122d0a476077672a2309c19b4868fda203209a509d75975f); a sum out of the share keeps the worker's share in the base in full. DECLARED READINGS: with the impiegati in the 15%, the 2.00 of the FAQS would add 0.30 to their INPS base; with the share of the operaio left in it whole, his INPS would be about 0.53 a month more at level 3.
    
    TERMINATION NOTICE: art. 33 (operai, 7 or 10 working days) and art. 72 (impiegati by level and service, from the middle or the end of the month with the days before it added, halved on resignation; the years worked as an operaio count for the notice of who has become an impiegato, Art. 89, p. 134). Levels 1 to 5 hold operai and impiegati: Employment.category states the worker's (art. 77, PDF p. 102). Without it the run is priced as an impiegato, as in the other two CCNLs of the construction sector, and it is not payable: an issue asks for the category, and the notice is not computed. A greater notice ad personam kept from earlier contracts, and the receiving party's right to cut the notice short, are not modelled.
    
    STATED BY THE EMPLOYER: the hours of union bodies and of assembly of an operaio (Art. 91, PDF pp. 134-135: eight a month and ten a year), counted in PeriodFacts.ordinary_hours_worked. DECLARED READING: they so take the 4.95% too, while Art. 91 names the elements of Art. 25 point 3 and the 18.5% alone: 0.56 an hour, 4.45 on eight hours at level 3, for the worker; the damages withheld (Arts. 32, 60 and 88 F, pp. 61, 90 and 133; at most a tenth of the stipendio minimo a month for an impiegato, unless the parties agree otherwise or the employment ends) and an advance of the wage guarantee refused by INPS (Art. 12, p. 35), as a PersonalWithholding of kind EMPLOYER_ADVANCE; the EVR and the allowances of the local agreement (Art. 42, pp. 72-75), as second-level elements; the integration up to the pay of the province of the works (Art. 24 A, p. 48), as the ITS of that province. The resignation after a suspension of more than two weeks out of the wage guarantee (Art. 12, p. 35) has the notice indemnity with EmploymentPeriod.just_cause true; the run then charges the firm the NASpI contribution, which follows from the INPS rule on the resignations for just cause (L. 92/2012 art. 2 c. 31, INPS circ. 44/2013 par. 1), not from the CCNL. The contribution for the union representatives: Art. 91 B (pp. 135-137) and the accord of 23 November 2016 it recalls (Allegato G, pp. 180-185) set no amount, so the engine posts none; a firm that owes one states it with a BilateralFundEvent. 4.65 a year for each employee (7,500 and 1,500 lire) is the last amount found, point 5 of the accord of 21 July 1988 printed in the CCNL of 15 June 2000 (CNEL 4845) and still in that of 1 October 2004 (CNEL 656); Art. 91 B still orders the payment of 'gli importi di cui al punto 5) dell'Accordo medesimo' (p. 137), words left from the text of 2004, where they followed the accord of 1988; the accord now named before them has no such amounts. A holiday of the Church is not paid when the site has been suspended for more than two weeks, and the patron saint is paid once a year (Art. 20, pp. 41-42): the caller leaves it out of PeriodFacts.paid_holiday_days. The engine checks none of these limits.
    
    THE NUMBERS OF ART. 48: the text signed on 15 October 2025 (CNEL 224212, sha256 2f0ed6307013..., PDF p. 68) numbers the list of Art. 48 1 to 4 and then from 6 (6 indennità speciale, 7 scatti, 8 continuous premiums, 9 provvigioni, 10 cassa, 11 mensa, 12 gallery, 13 any other allowance); the print (PDF pp. 84-85) numbers it 1 to 15, and the clauses recall the same numbers in both. The overtime, night and holiday premiums (Art. 57) and the Saturday (Art. 47) follow the signed text: the scatti are in. The part time (Art. 97) follows the print, and the elements 1 to 12 of the extra months, the holidays and the premio di fedeltà (Arts. 62 to 65) keep any other allowance as in the print: readings chosen for the worker with scatti or a cassa allowance; a part-time worker with a continuous premium (n. 7 of the print, n. 8 of the signed text) has less under the print, by his hourly share of that premium. The scatti weigh at most 62.75 over 173, 0.36 an hour at level 5 before the percentage.
    
    APPRENTICE SENIORITY: the texts read rule no amount apart for the apprentices. They accrue the seniority increments of their level like the qualified workers, our reading (without them an apprentice of level 5 would have 12.55 a month less for each): the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1; parameters.seniority_increments.apprentice_level_amount).
    
    INPS RATES (artigianato, contribution/2026/artigianato.json): sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2, ARTIGIANATO and ARTIGIANATO EDILE) and 2013 (Tabella 4.1), whose continuity to 2026 is the maintainer decision of 2026-12-05, and derived item by item from the statutes by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker), NASpI 1.31 + 0.30 less the 0.91 exemption = 0.40 + 0.30 (L. 92/2012 art. 2 c. 25-26, INPS circ. 140/2012 'Artigianato'), Fondo di garanzia TFR 0.20 (D.Lgs. 80/1992 art. 4, INPS circ. 70/2023), CUAF 0.43 and maternità 0.46 taken to zero by the exemptions of L. 388/2000 art. 120 and L. 266/2005 art. 1 c. 361-362, malattia 2.22 for the operai: employer 26.93 operai, 24.71 impiegati. The CIGO of the edili (4.70 operai, 1.70 impiegati, 2.00 above 50 employees, INPS circ. 76/2022) is added through meta.cigo_activities. The table of 2007 prints all these items, the IVS 33.00 with 9.19 of the worker and the malattia 2.22 among them, and the CUAF and the maternità already at zero ('CUAF = 0,43 - 0,43 = 0', 'MATERNITA' = 0,46 - 0,46 = 0'); that they hold in 2026 rests on the derivation. The table of the crafts building firms had 6.00 more for the operai, 2.70 for the impiegati: the CIG of the time, 5.20 and 1.90, today the CIGO above, and 0.80 of DS speciale, the old special building unemployment contribution. INPS circ. 140/2012 says that the ASpI takes the place of that indemnity from 2013, not in so many words that the contribution ended: we leave it out because the table of the building firms of January 2026 (Assimpredil ANCE) no longer prints it and an independent payroll program has 9.19 and 26.41 for the clerks of these firms, the same as ours (24.71 and 1.70 of CIGO). With it the firm would pay 0.80 more on each 100.00 of pay.
    

## Raw data

The contract file this page is generated from: [`agreement/edilizia-artigianato-cna.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/edilizia-artigianato-cna.json).

## Usage example

```python
--8<-- "docs/examples/agreement/edilizia-artigianato-cna/example.py"
```
