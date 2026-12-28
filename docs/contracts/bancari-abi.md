# CCNL per i lavoratori dipendenti dalle aziende di credito (ABI)

| | |
|---|---|
| **CNEL code** | `J241` |
| **Sector** | credito |
| **Family** | `credito` |
| **Tax sector** | `credito` |
| **Last renewal** | 2023-11-23 |
| **Workers (est.)** | ~270k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - ABI
    - FABI
    - FIRST-CISL
    - FISAC-CGIL
    - UILCA
    - UNISIN

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | base_salary, sunday_holiday |

1 documented simplification(s) and 2 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 401 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2023-11-23 |
| **Last review** | 2026-12-28 |
| **Latest salary tranche** | 2026-03-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-14 | claude-opus-5-5 (ai) | P1 audit: stipendio of the nine levels in the four tranches, scatti, number of monthly payments and term, against the renewal of 23 November 2023. | corrected | The 36 stipendi match the tables to the cent; they were cited to a union news page and are now verified against the tables of the renewal (pp. 35-38).<br>The first tranche runs from 1 July 2023 (the tables), not from the signing date 23 November 2023: corrected.<br>13 monthly payments: verified ('Importi mensili per 13 mensilità').<br>Scatti amounts match; cadence and maximum counts not in the tables: derived.<br>Importo ex ristrutturazione not modelled: declared. The agreement expired on 31 March 2026 (Art. 1). |
| 2026-10-15 | claude-opus-5-5 (ai) | Registry check: CNEL code, name, signatories and term against the 21st CNEL report of CCNLs in force (30 June 2025) and the term clause of the text read in the P1 review. | confirmed | CNEL J241 matches (ABI with FABI, FIRST CISL, FISAC CGIL, UILCA, UNISIN; the report adds Intesa Sanpaolo as a depositor).<br>Term: Art. 1 of the renewal 'scadrà [...] il 31 marzo 2026'. The report shows 31/12/2028, which no text or party source supports; the parties suspended the deadlines to 31 July 2026 and the renewal is still open. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'straordinario, notturno, festivo, turni e maggiorazioni cumulabili': the overtime bands and the night, holiday and shift premiums of the file against the text read in the P1 review. | flagged | The overtime bands (25%, 55% night, 65% holiday) stay derived: the CCNL of 19 December 2019 that sets them is not published by a party in full, and the renewal of 23 November 2023 does not amend them. The hourly base of the ABI CCNL was not read: the BCC CCNL computes it on 90.66% of one twelfth of the annual pay, which the engine does not apply. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'scatti di anzianità, indennità e altri elementi fissi', re-read on the full text published by a party, found on 15 October 2026. | corrected | Scatti: the 48-month first scatto, the 36-month cadence and the maxima (8; 7 for QD3 and QD4) match Art. 94 and 103: verified. The freeze of 1 January 2013 - 31 July 2014 (Art. 103 c. 3) is declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'straordinario, notturno, festivo, turni e maggiorazioni cumulabili', re-read on the full text published by a party, found on 15 October 2026. | corrected | Art. 114 c. 15 (p. 152): 25% weekday and 55% night match; 65% is the night overtime of the rest days and festività, not the daytime holiday overtime: moved to night_holiday. Art. 115 (p. 153): holiday work 30% and rest-day work 25%: added; the daytime holiday band was 65%, corrected. Saturday 30% and the 1/360 / 7,4 hourly base are declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'ferie, permessi, festività, assenze, malattia e comporto', re-read on the full text published by a party, found on 15 October 2026. | corrected | Sickness (Art. 66, p. 101): full pay for 6 to 24 months by seniority, not a flat 180 days: modelled on the 48-month count of c. 2 with six seniority bands; the c. 1 count and the extended periods are declared.<br>Ferie (Art. 60, p. 89): 20/22/25 days of the aree match; the quadri have 26 (noted). Tredicesima accrual: a fraction of month counts (Art. 51, p. 77): verified. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'part-time, tempo determinato, apprendistato e periodo di prova', re-read on the full text published by a party. | corrected | Art. 36 (p. 53): one level below for 18 months, then the destination; all 3a area profiles are destinations: 3A1 added (from 1e2A); the apprenticeship_destination_levels limitation is resolved. |
| 2026-10-17 | claude-opus-5-5 (ai) | Periodic review due 2026-12-31: the stipendi from 2023 and the scatti against the CCNL ABI of 23 November 2023, the hourly divisor, and the readiness of the file. | flagged | The 36 stipendi of the nine levels from 2023 and the scatti (QD4 and QD3 95,31, QD2 to 3A1 41,55, 1a and 2a area 29,07) are printed in the texts read. Match.<br>Flagged: the hourly divisor of the file (162, then 160) has no provenance. Art. 114 c. 15 of the testo coordinato computes the paga oraria 'secondo il comune criterio (1/360 della retribuzione annua per ogni giornata diviso 7,4)': on thirteen monthly payments the monthly pay over 204,92, not over 160. Every amount the engine derives from the hourly divisor (absence deductions, the hourly rate of the overtime bands) is affected; the elements of the 'retribuzione annua' were not read.<br>Not promoted to reviewed: verification.confidence is unverified and the hourly divisor is unsourced. The two derived rules (the solidarity fund rates and the absence rule) stay derived. |
| 2026-10-31 | claude-opus-5-5 (ai) | The sick pay and the comporto of the CCNL (work_rules.sickness_rules), read on the signed text. | corrected | Art. 66 (p. 99): c. 1 keeps the job and the whole pay for 6, 8, 12, 15, 18, 22 months by seniority; c. 2 lets the bank count instead over the 48 months before the last day, with 8 to 24 months. The file stored the option of c. 2 as the rule: corrected to the bands of c. 1 for one illness, the option of c. 2 in the note. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 103 c. 3 of the coordinated text (p. 142), text layer. | corrected | Added seniority_increments.freezes 2013-01-01 to 2014-08-01: 'Nel periodo 1° gennaio 2013 – 31 luglio 2014 non matura l'anzianità ... ai fini degli scatti di anzianità'. |
| 2026-11-08 | claude-opus-5-5 (ai) | Artt. 50, 90, 93, 94, 102, 103 and Allegato 2 (PDF p. 165) of the CCNL ABI 23 November 2023 (FABI text). | corrected | The importo ex ristrutturazione tabellare is owed for each scatto matured ('per ciascuno scatto di anzianità'), with the scatto: added to the amount of each scatto by level.<br>It enters the TFR base (art. 90) and is frozen with the scatti (art. 103).<br>A separate reading corrected the article of the exclusion (art. 68 c. 7, not 72) and recalled the older cohorts of art. 103 and art. 100. |
| 2026-11-08 | gpt-6-sol (ai) | Artt. 68, 93, 94, 100, 102, 103 and Allegato 2 of the CCNL ABI 23 November 2023 against the importo ex ristrutturazione added to each scatto, by a separate model session. Checked at 2026-11-08. | corrected | Confirmed the amounts per scatto by level and their place in the TFR base.<br>Corrected: the exclusion is art. 68 c. 7, not art. 72; the older cohorts (art. 103 c. 2, art. 100) are recalled in the note. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 66 cc. 4-6, PDF p. 101, diagnosis-specific comporto and pay periods and dialysis exclusion. | corrected | The selected ordinary or 48-month period rises by 50% (12 to 30 months) for the listed cases, or doubles for oncological illness (36 months maximum); days necessary for dialysis do not count. |
| 2026-11-15 | claude-opus-5-5 (ai) | Maximum scatti of the staff in service on 19 December 1994, artt. 94 and 103, text layer. | corrected | The aree professionali in service on 19 December 1994 reach 12 scatti; the quadri of that cohort stay at the later caps until the 1994 number is sourced. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour: appendice 4 (verbale 15 dicembre 2015) located in the cited file by sha256, PDF pp. 202-203. | corrected | Applied: 7.5 hours a day of leave from 1 February 2016. |
| 2026-12-02 | claude-opus-5-5 (ai) | Overtime of art. 114 c. 15 (PDF p. 152) and the trattamento economico of art. 102 (PDF p. 142), located in the cited file by sha256. | corrected | Applied: Saturday overtime (or Monday with a Tuesday-Saturday week) at 30%.<br>Applied: the hourly base on the stipendio, the scatti and the fixed allowances of art. 102 (gross_incl_allowances).<br>The reading of art. 102 as the elements of the 'retribuzione annua' of art. 114 c. 15 is an inference: art. 102 lists the trattamento economico and does not name that sum. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:rest_day], bands[1:sunday], bands[2:holiday], bands[3:day_shift], bands[4:night_shift], none.night_work.<br>Left out: travel: kind quotas applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:rest_day]: the bundle already has a rest_day band; bands[1:sunday]: the bundle already has a sunday band; bands[2:holiday]: the bundle already has a holiday band; bands[3:day_shift]: the bundle already has a day_shift band; bands[4:night_shift]: the bundle already has a night_shift band; travel: kind quotas applied by hand; none.night_work: skipped. |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta allowance against the signed text. | corrected | The file had no travel allowance. |
| 2026-12-06 | claude-opus-5-5 (ai) | The INPS rates of credito and assicurazioni item by item against the statutes, the INPS table of 2012 and the INPS circulars 140/2012 and 70/2023 and msg. 59/2001. | confirmed | INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.20% of D.I. 83486/2014 (parameters.solidarity_fund). |
| 2026-12-06 | claude-opus-5-5 (ai) | Art. 66 cc. 1-3, 8, 12-13 and the Chiarimento a verbale against the testo coordinato, and art. 6 of R.D.L. 1825/1924 on the Gazzetta Ufficiale. | corrected | The statutory pay of the last illness past a summed comporto was not paid; the comporto of c. 1 was flagged as possibly summed over a window.<br>SICKNESS EXCEPTIONS (art. 66, testo coordinato of the CCNL of 23 November 2023, https://www.fabi.it/wp-content/uploads/2025/07/ccnl-23-nov-2023_fabi.pdf, sha256 4d92bc5226736682ddb1eedfaf7940df989fdc3cbbd99d0fa6347fd91979a933, PDF pp. 101-103): c. 3 'per l'ultimo periodo, non può essere praticato un trattamento meno favorevole di quello stabilito dal R.D.L. 13 novembre 1924, n. 1825', which the Chiarimento a verbale refers to the comporto per sommatoria and to the pay 'per il periodo di aspettativa non retribuita': with the 48-month counting (EmployerProfile.sickness_window_counting) a day of the illness past the comporto is paid as R.D.L. 1825/1924 art. 6 (https://www.gazzettaufficiale.it/atto/serie_generale/caricaArticolo?art.versione=1&art.idGruppo=0&art.flagTipoArticolo=0&art.codiceRedazionale=024U1825&art.idArticolo=6&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=1924-11-22&art.progressivo=0, sha256 c2778b2503a6b99e837737c27571499365221534d2effd6d460747894eeb7897: 'alla intera retribuzione per il primo mese e alla metà di essa per i successivi due mesi' up to 10 years, 'nei primi due mesi e alla metà di essa per i successivi' four above), counted from the first day of the illness and its relapses, as the two examples of the Chiarimento (sickness_rules.last_period_minimum: 30 days in full and 60 at half, 60 and 120 from 120 months of seniority). Maintainer decision of 2026-12-06 (general criterion: ask the caller as little as possible): the worker is taken to request the aspettativa of c. 12, the only way the guarantee is paid, so those days keep the job; past them the comporto ends as before. 'Oltre 10 anni' from 120 completed months (worker-favourable reading). c. 12-13: the aspettativa itself is unpaid, nothing to compute. c. 8, the end of the treatment six months after an over-sixty worker meets the old-age pension requirements, is a rare case the caller states through the end of the employment (EmploymentPeriod.ended_on), maintainer criterion of 2026-12-06 on rare cases. The comporto of c. 1 is that of each illness and the relapses it continues: c. 1 sums no separate illnesses and c. 2 offers the summed counting as the alternative (maintainer decision of 2026-12-06, general criterion: worker-favourable reading), so the engine limitation sickness_cumulation_window does not concern this CCNL (sickness_rules.comporto_per_illness). |
| 2026-12-06 | claude-opus-5-5 (ai) | The assegno temporaneo of art. 36 c. 1 against the testo coordinato and the apprentice rate of INPS circ. 108/2018. | corrected | The engine paid the destination gross, so the apprentice netted more than the qualified worker: the assegno now gives the qualified net.<br>APPRENTICESHIP (art. 36 c. 1, testo coordinato of the CCNL of 23 November 2023, https://www.fabi.it/wp-content/uploads/2025/07/ccnl-23-nov-2023_fabi.pdf, sha256 4d92bc5226736682ddb1eedfaf7940df989fdc3cbbd99d0fa6347fd91979a933, PDF pp. 53-54): the apprentice of a 3a area profile is placed one level below the destination for the first 18 months; then 'viene attribuito il trattamento economico tabellare, da riconoscere con assegno temporaneo, corrispondente, al netto, a quello del livello retributivo al cui conseguimento è finalizzato il contratto stesso'; at most 3 years. Every 3a area level is a destination: an apprentice to 3A1 starts at the Area unificata (1e2A). Maintainer decision of 2026-12-06 ('al netto' is explicit): from the 19th month the apprentice is paid the gross whose net equals the net of a qualified worker of the destination level. With the same taxable pay the IRPEF is the same, so the gross is the destination tabellare times (1 - 9.19% - 0.067%) / (1 - 5.84% - 0.067%) = 0.964397: the worker IVS rate of the credito (contribution/2026/credito.json) and of the apprentice (INPS circ. 108/2018 par. 3.3, https://servizi2.inps.it/CircolariZIP/Circolare%20numero%20108%20del%2014-11-2018.pdf, sha256 093ea76917b2898c8d464384db0521fec5f927009c38ad1ffc75676008372711: 'pari al 5,84%'), both with the 0.067% of the solidarity fund, which the apprentices owe as permanent workers (apprenticeship period percentage). Example, 3A1 from 1 March 2026: 2,742.34 x 0.964397 = 2,644.70, the Area unificata 2,479.45 plus an assegno of 165.25; taxable pay 2,488.48 for both. The share rests on the 2026 rates and must follow them. |
| 2026-12-06 | claude-opus-5-5 (ai) | The scatti of the quadri direttivi in service on 19 December 1994 (art. 94 c. 2) against the testo coordinato. | corrected | The scatti of the CCNL of 1994 are not printed: the historical cohort states them.<br>SCATTI: the freeze of 1 January 2013 - 31 July 2014 (Art. 103 c. 3, testo coordinato of the CCNL of 23 November 2023, https://www.fabi.it/wp-content/uploads/2025/07/ccnl-23-nov-2023_fabi.pdf, sha256 4d92bc5226736682ddb1eedfaf7940df989fdc3cbbd99d0fa6347fd91979a933, PDF p. 142) is modelled (seniority_increments.freezes). The aree professionali in service on 19 December 1994 keep 'il numero massimo complessivo di 12 scatti' (Art. 103 c. 2, PDF p. 142): seniority_increments.in_service_cohort, read from the stated employment period. The quadri direttivi in service on 19 December 1994 (1 July 1995 for ACRI) keep 'il numero degli scatti ivi stabilito' by the CCNL of 1994 (Art. 94 c. 2, PDF p. 131), which no text at hand prints: a closed historical cohort, whose scatti beyond the caps of the later hires the caller states through SeniorityFact.earned (maintainer criterion of 2026-12-06 on rare and historical cases). |
| 2026-12-07 | claude-opus-5-5 (ai) | Overtime bands of arts. 114-115 (FABI coordinated text, PDF pp. 150-151): codes the engine reads. | corrected | The holiday and rest-day bands were coded FESTIVO and RIPOSO: the engine reads only OT_* overtime bands, so daytime overtime on those days was rejected. Renamed OT_FESTIVO and OT_RIPOSO. |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The sickness note called the 48-month counting of art. 66 c. 2 unmodelled (limitation sickness_cumulation_window, resolved); it is sickness_rules.window_alternative, chosen by EmployerProfile.sickness_window_counting. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 86-87 and allegato 6, CCNL 23 November 2023, PDF pp. 121, 171-172. | confirmed | Allegato 6 point 3 gives the notice of a dismissal for justified reason by area and four service bands; points 1-2 depend on the supplementary pension treatment and are left out. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 66 cc. 1 and 2 of the coordinated text (PDF p. 101): the seniority of the two tables of months. | corrected | Corrected: 'da oltre 5 anni e fino a 10 anni' to 'oltre i 25 anni', in both tables: 61, 121, 181, 241 and 301 to 60, 120, 180, 240 and 300 months. The minimum of the last period already changed at 120.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime of the quadri direttivi: Artt. 44 c. 2, 96 c. 2 e 114 and Art. 96 c. 5, PDF pages 70, 132, 151 and 132 (page images read). | corrected | The four levels of the quadri direttivi took the overtime of the aree professionali, hour and premium, and the premiums of the ordinary hours on a holiday, a rest day or a Sunday, which stand in the same part of the text.<br>Past the normal hours of a working day nothing is due; the hours of a holiday, a rest day or a Saturday are stated only when they are not given back with time off, and are paid without a premium. A Sunday with the weekly rest on another day has been given back. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal that set the tables in force was signed before the window of L. 199/2025 art. 1 c. 7: no 5% tax and no notice.<br>Signed before 1 January 2024: the tranches of September 2024, June 2025 and March 2026 are taxed as usual. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 62 cc. 1, 2 and 10, Malattie e infortuni (art. 66 of the coordinated text of the CCNL of 23 November 2023), PDF pp. 136-137, on the page images: the pay of a work injury. | corrected | Art. 62 keeps the whole pay in a work injury less what INAIL pays (c. 10): it was not in the file, and a work injury was paid the measures of the law alone. |
| 2026-12-27 | gpt-6-sol (ai) | Nine monthly minima of the signed renewal, table page 43 Checked at 2026-12-27T16:48:19+01:00. | confirmed | Nine March 2026 minima match the signed renewal; all levels have period-gross tests. |
| 2026-12-27 | gpt-6-sol (ai) | Hourly pay and night-overtime tiers, article 114 page 271 Checked at 2026-12-27T16:48:19+01:00. | confirmed | A 3A1 hour is 2742.34 / 204.92; four night hours pay 82.97, or 88.32 on a holiday. |
| 2026-12-27 | gpt-6-sol (ai) | Christmas month, article 51 page 129 Checked at 2026-12-27T16:48:19+01:00. | confirmed | The thirteenth consists of the items paid thirteen times and falls due by 20 December. |
| 2026-12-27 | gpt-6-sol (ai) | Common wage rate for unpaid absence, arts. 60 and 114, signed PDF pp. 155 and 271. Checked at 2026-12-27T16:50:08+01:00. | corrected | The former divisor 26 came from an unsigned web page. DECLARED READING: 1/360 of thirteen payments per day, divided by 7.4 per hour; at 3A1 a day costs EUR 99.03 instead of EUR 105.47. |
| 2026-12-27 | gpt-6-sol (ai) | pay signed clause review at 2026-12-27T16:58:55+01:00 | confirmed | Renewal pp. 42-43: 3A1 February EUR 2715.28, March EUR 2742.34; EUR 27.06 monthly rise. |
| 2026-12-27 | gpt-6-sol (ai) | part-time signed clause review at 2026-12-27T16:58:55+01:00 | confirmed | Art. 38 c. 12 p. 97: half of EUR 2742.34 is EUR 1371.17. |
| 2026-12-27 | gpt-6-sol (ai) | ordinary-days signed clause review at 2026-12-27T16:58:55+01:00 | confirmed | Art. 115 cc. 3-5 p. 273: four hours at 3A1 earn EUR 10.71 on an ordinary Sunday, EUR 66.91 on the weekly rest day, EUR 69.59 on a worked holiday; the holiday may instead be banked as paid leave. |
| 2026-12-27 | gpt-6-sol (ai) | Art. 41 c. 3, signed coordinated PDF p. 112, checked at 2026-12-27T17:00:41+01:00 | confirmed | Durante il periodo di prova ciascuna delle Parti può recedere senza preavviso. This verifies zero notice only; art. 41 c. 4 employer pay through month-end is still not computed, EUR 1828.23 more than ten thirtieths at March 2026 3A1. |
| 2026-12-27 | gpt-6-sol (ai) | Signed coordinated pages 41-80 audited at 2026-12-27T17:01:57+01:00; source citations for four open wage clauses corrected; not marked implemented. | flagged | EUR 258 yearly guarantee p. 65 is not computed. FOC costs 7.5 hours of leave p. 70; bridge is 25% lost pay p. 77; training hours keep normal wage p. 78. None is closed by this audit. |
| 2026-12-27 | gpt-6-sol (ai) | Signed standard week and daily divisor checked at 2026-12-27T17:07:06+01:00. | confirmed | Art. 108 c. 3, signed PDF p. 255: "l’orario settimanale sarà distribuito su 37 ore." Five workdays give 7.4 hours; 13 monthly payments divided by 360 days produces the tested daily rate. Special 36-hour and guarding schedules remain open. |
| 2026-12-27 | gpt-6-sol (ai) | Full-month leave settlement at 2026-12-27T17:07:50+01:00; hire-month and permits not verified. | flagged | Signed art. 60 c. 12 p. 155 specifies full months served and 1/360 annual salary per unused day. Hiring fractions count under c. 2 on p. 153, but the available month-credit mechanism does not distinguish hiring from exit. |
| 2026-12-27 | gpt-6-sol (ai) | Signed coordinated pages 81-120 audited at 2026-12-27T17:09:29+01:00; five stale citations replaced and open clauses flagged. | flagged | Apprentice half-seniority, 25-hour floor and one-month ending indemnity remain uncomputed. On-call pay is EUR 30.68 per day with EUR 13.95 floor; precautionary suspension keeps full wages. Other missing clauses are listed in audit.md. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the signed probation resignation clause with the one-month termination accrual at 2026-12-27T17:14:40+01:00. | confirmed | Art. 41 c. 4, signed p. 112, pays the Christmas fraction on a worker resignation in probation: EUR 228.53 at 3A1 for a ten-day March spell. Employer continuation to month end remains open. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the complete signed art. 49 sanction list with the fine and suspension institutes at 2026-12-27T17:15:39+01:00. | confirmed | No monetary disciplinary fine is authorised by the exhaustive list on p. 123. A suspension of up to ten days without pay is authorised and remains unimplemented. |
| 2026-12-27 | gpt-6-sol (ai) | Audited signed coordinated pages 121 through 160 at 2026-12-27T17:16:58+01:00, replacing five stale unsigned citations. | flagged | Cash risk absent over one month except ferie or illness; meal voucher EUR 4 per qualifying day; QD annual leave 26 days and area service boundaries still not computed. Unused ex-holiday permits settle by February. Missing clauses are tracked page by page outside the worktree. |
| 2026-12-27 | gpt-6-sol (ai) | Checked the strict service boundaries in signed art. 60 c. 2. | flagged | 22 days apply after 5 years, not at exactly 5; 25 days after 10, not at exactly 10. The 3A4 and quadri exceptions remain open. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the one-day suspension deduction with art. 49 c. 1(c) at 2026-12-27T17:21:57+01:00. | flagged | One 3A1 unpaid day deducts EUR 99.03; the signed maximum is ten days and the caller remains responsible for not entering a longer sanction. |
| 2026-12-27 | gpt-6-sol (ai) | Audited signed coordinated pages 161-200 at 2026-12-27T17:22:51+01:00; remaining missing clauses are in audit.md. | flagged | Five open census rows now point to their signed clauses. None was claimed implemented; sickness, maternity, paternity and employer long-term-care funding still need payroll tests. |
| 2026-12-27 | gpt-6-sol (ai) | Compared area 3A4 and quadri leave bands with signed art. 60 cc. 2-3 at 2026-12-27T17:26:27+01:00. | flagged | The existing quadro role selects 26 leave days after twelve months. No invented area role was kept. Both leave rows remain open because first-year and calendar-year boundary calculations are missing. |
| 2026-12-27 | gpt-6-sol (ai) | Compared recall and conscription separately under signed art. 68 pp. 178-179 at 2026-12-27T17:28:18+01:00. | flagged | Recall preserves employment and band service, but suspends ordinary work; no statutory INPS indemnity payer or amount is sourced by the signed CCNL. The two-month conscription payment is suspended from 2005, not a recall payment. New row remains absent. |
| 2026-12-27 | gpt-6-sol (ai) | Audited signed coordinated PDF pp. 201-240 at 2026-12-27T17:29:34+01:00; remaining clauses are marked MISSING in audit.md. | flagged | 13 training hours are paid during scheduled work and 13 outside work are unpaid from 2024; no automatic deduction of monthly pay for hours outside the schedule. Just-cause employee termination also owes four or six monthly salaries plus notice. All three rows remain open. |
| 2026-12-27 | gpt-6-sol (ai) | Signed art. 66 cc. 1-5, pp. 172-173, compared at 2026-12-27T17:35:21+01:00. | confirmed | Ten days within each tested period pay EUR 1,000 at EUR 100/day; four formerly unverified rows have passing tests. |
| 2026-12-27 | gpt-6-sol (ai) | Signed arts. 86-87 and annex 6 point 3, pp. 214, 216, 304, compared at 2026-12-27T17:35:21+01:00. | confirmed | Employer notice tested at four tenures in each of three areas; unified area seven-year notice is two months and eight days. |
| 2026-12-27 | gpt-6-sol (ai) | Compared ordinary resignation art. 88 cc. 1-2, signed PDF p. 217, at 2026-12-27T17:38:36+01:00. | flagged | One-month band applies across three areas; an employer early-release payroll run produced no notice indemnity, so the census row remains absent. Just-cause resignation remains separate. |
| 2026-12-27 | gpt-6-sol (ai) | Audited signed coordinated PDF pp. 241-280 clause by clause at 2026-12-27T17:41:25+01:00; MISSING clauses retained in audit.md. | flagged | Signed art. 113 pays normal pay in high and low periods and ordinary hourly pay for hours over the balance at exit; both rows remain absent. Other uncovered pay clauses are listed by page in audit.md. |
| 2026-12-27 | gpt-6-sol (ai) | Compared signed art. 88 cc. 1-2, PDF p. 217, at 2026-12-27T17:44:58+01:00. | corrected | Employer may stop service during a resignation notice but must pay through its expiry; the notice mechanism supports the early-end indemnity. |
| 2026-12-27 | gpt-6-sol (ai) | Compared approved unpaid family leave against signed art. 64 c. 3 at 2026-12-27T17:47:34+01:00. | flagged | One day deducts the common rate; admission and annual aggregate cap are not computed. Keep this census requirement absent. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the QD3 September 2024 entry against signed annex 2 PDF p. 295 at 2026-12-27T17:47:59+01:00. | corrected | The signed coordinated table reads 4.297,64; the existing numeric amount 4297.64 was right but its quote was malformed. Only this cell was rechecked, not the entire table. |
| 2026-12-27 | gpt-6-sol (ai) | Compared professional-area supplementary hours with signed art. 38 c. 16, pp. 99-100 at 2026-12-27T17:51:47+01:00. | flagged | Full-time hourly rate without a premium; 50 per calendar year. Two hours daily and worker election of recovery are not enforced by this band. |
| 2026-12-27 | gpt-6-sol (ai) | Compared end-of-probation salary to art. 41 c. 4, signed p. 112 at 2026-12-27T17:55:55+01:00; ran a temporary clause test without keeping the defective rule. | flagged | A whole-month dismissal cannot use by_hourly weekday proration: observed EUR 2,178.67 instead of the full signed March 2026 3A1 table of EUR 2,742.34. Keep the row absent. |
| 2026-12-27 | gpt-6-sol (ai) | Compared ordinary contribution split in signed annex 10 art. 6, p. 321 at 2026-12-27T17:57:29+01:00; amendment commencement still to verify. | corrected | 0.2% ordinary contribution with 2/3 employer and 1/3 employee on pension-taxable pay of permanent workers; old provenance was from an external circular. Additional employer contribution remains open. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the unpaid, off-schedule half of annual training with signed art. 80 c. 3 at 2026-12-27T18:02:21+01:00. | confirmed | 13 off-schedule hours are unpaid without a deduction from scheduled monthly wages; 13 in-schedule paid training hours are a distinct open clause. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the Sunday holiday compensation and optional agreed bank to art. 59 c. 4, signed p. 152 at 2026-12-27T18:03:42+01:00. | flagged | The signed text lists only 25 April, 1 May and 2 June. When the employee has not agreed to bank the day, the additional day of pay is still absent. The old survey cited an unsigned page. |
| 2026-12-27 | gpt-6-sol (ai) | Compared historical renewal source with signed table p. 42 at 2026-12-27T18:08:31+01:00. | corrected | July 2023 and September 2024 3A1 stipendio values in signed renewal are EUR 2599.29 and EUR 2676.62. The earlier citation was not a signed source. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the open travel census row with the signed mission table and conditions at 2026-12-27T18:09:28+01:00. | flagged | The prior provenance cited an unsigned source and a conditional travel clause as if it were an unconditional amount; the 1e2A level actually has EUR 62.75 for centres up to 200,000. Travel row remains unverified. |
| 2026-12-27 | gpt-6-sol (ai) | Compared three open fund contribution rows with signed renewal art. 6 p. 14 at 2026-12-27T18:10:45+01:00. | flagged | Ordinary rate is 0.2% split two-thirds employer, one-third employee on pensionable wages; additional employer rate is at least 1.5% of lost wages when eligible. Effective legal fund rate and implementation remain open. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the complete annual limits field and supplementary row with signed art. 38 c. 16 on p. 99 and its clarification on p. 100 at 2026-12-27T18:16:22+01:00. | flagged | The signed 50-hour annual cap is already present; the new boundary test confirms hour 50 is paid without a warning and hour 51 is paid with a warning. The daily two-hour limit and qualifying reasons remain unenforced. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the complete recall row to signed art. 68 cc. 1-2 on p. 178 at 2026-12-27T18:16:55+01:00. | flagged | The signed text counts recall toward service bands governing ferie, not ferie-day accrual. The earlier census row incorrectly promised ferie accrual; amended without asserting a statutory payer not specified by the signed agreement. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the whole contribution row with signed renewal art. 22 cc. 2-3 on p. 46 at 2026-12-27T18:17:47+01:00. | flagged | The EUR 10 employee contribution is default-on from 2023, withheld from the thirteenth unless the worker opts out; the employer pays EUR 10 per participating worker. The existing row remains absent until these payroll effects are computed. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the new one-off wage row with signed renewal art. 20 p. 41 at 2026-12-27T18:18:36+01:00. | flagged | Full-service 3A1 receives EUR 966.60 once; it is prorated for paid service and part-time and included in TFR but excluded from other contractual institutes. No computed rule yet. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the vertical leave census row with signed art. 38 c. 2(a), p. 93, at 2026-12-27T18:24:10+01:00. | flagged | A three-day week still accrues 20 rather than the signed 12 days. No computed entitlement is claimed; horizontal part-time must not be reduced. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the marriage leave census clause to signed art. 64 c. 6, p. 168, at 2026-12-27T18:25:54+01:00. | flagged | A normal unpaid absence deducts EUR 1,089.33 for eleven March workdays after rounding EUR 99.03 daily; no marriage-leave entitlement or 15-calendar-day validation exists. Do not mark the clause implemented. |
| 2026-12-27 | gpt-6-sol (ai) | Compared annual and semiannual union meeting eligibility and paid permits to the signed coordinated text pp. 35 and 37 at 2026-12-27T18:26:52+01:00. | flagged | Both clauses have an existing census row; annual meetings permit up to three, semiannual meetings three or four per union depending on 300-worker threshold. No computed entitlement yet. |
| 2026-12-27 | gpt-6-sol (ai) | Compared signed art. 38 c. 2(a), PDF p. 93, with half-time termination pay at 2026-12-27T18:32:08+01:00. | flagged | One month of half-time unused leave at 3A1 pays EUR 82.52; midyear schedule conversion and leave taken are not tested, so the row stays unverified. |
| 2026-12-27 | gpt-6-sol (ai) | Compared signed art. 64 c. 3, PDF p. 168, with a fully unpaid March at 2026-12-27T18:35:27+01:00. | flagged | A whole unpaid March at 3A1 withholds the full EUR 2,742.34, not 22 isolated daily rates. Duration limits and accrual still need rules; the row remains absent. |
| 2026-12-27 | gpt-6-sol (ai) | Re-audited the coordinated signed PDF pp. 41-80, especially art. 35 cc. 7-22 on pp. 70-76, at 2026-12-27T18:37:27+01:00. | confirmed | Employer hiring grants go directly from FOC to the firm; post-employment support goes from FOC to an unemployed former worker. Neither is salary paid by a current employer. The separate national wage-bridge and paid-training clauses on pp. 77-78 remain open. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the whole apprenticeship source note with the signed art. 36 c. 1, PDF p. 85, at 2026-12-27T18:44:20+01:00. | corrected | The former note cited an unsigned website and the wrong article. Signed art. 36 distinguishes the initial lower-level pay from the temporary net-parity allowance after 18 months. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the cash-deficit row against signed art. 43 c. 4, PDF p. 115, at 2026-12-27T18:44:20+01:00. | flagged | An actual cash shortfall may be recovered only after the worker is heard. The signed text gives no fixed amount, so the new row is open rather than computing a default deduction. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the substitution pay for an expressly assigned higher level with art. 106 c. 3 at 2026-12-27T18:50:24+01:00. | confirmed | Seven substituted April weekdays raise pay by EUR 83.64 at the sampled levels; level vesting remains untested. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the base_salary_criminal_case_detention clause in the signed coordinated text on page 120. Compared the cited clauses to the signed coordinated pages during the page audit at 2026-12-27T18:52:17+01:00. | corrected | The open row cited an unsigned copy; the same clause is on signed page 120. Conditions remain untested. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the legal_costs_work_related_advance clause in the signed coordinated text on page 121. Compared the cited clauses to the signed coordinated pages during the page audit at 2026-12-27T18:52:17+01:00. | corrected | The open row cited an unsigned copy; the same clause is on signed page 121. Conditions remain untested. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the annual_leave_sickness_absence clause in the signed coordinated text on page 155. Compared the cited clauses to the signed coordinated pages during the page audit at 2026-12-27T18:52:17+01:00. | corrected | The open row cited an unsigned copy; the same clause is on signed page 155. Conditions remain untested. |
| 2026-12-27 | gpt-6-sol (ai) | Compared arts. 21, 37, 52, 55 and 56 on signed pages 45, 92, 130-132, 135 and 137 with caller-provided gross awards. Checked at 2026-12-27T18:59:08+01:00. | confirmed | Company agreements set entitlement and amounts; the national text fixes no universal value. Tested six single-event variants and the two-event detached case. Eligibility, exclusions and the actual company agreement are not validated by these scenarios. |
| 2026-12-27 | gpt-6-sol (ai) | Compared arts. 29, 50 and 91 on signed pages 56, 125-126 and 224 with personally recorded monthly elements. Checked at 2026-12-27T18:59:08+01:00. | confirmed | Tested three personal elements and the pre-crisis reduction by the caller-supplied agreement amount; no company agreement or 1999 individual amount is supplied by the national text. |
| 2026-12-27 | gpt-6-sol (ai) | Compared the formation and weekly-scheduling restrictions on signed pages 86 and 98. Checked at 2026-12-27T18:59:08+01:00. | confirmed | These limits govern agreed working hours and training eligibility, not additional pay; caller supplies the contracted working time. |
| 2026-12-27 | gpt-6-sol (ai) | Compared signed arts. 52 and 84, pages 131-132 and 211, with the three award scenarios. Checked at 2026-12-27T19:06:46+01:00. | confirmed | The employer supplies BonusEvent after its result and rating decisions. A negative decision supplies no event; last available positive rating admits the stated award. |
| 2026-12-27 | gpt-6-sol (ai) | Compared signed art. 4, art. 91, art. 100 and appendix 1 with the stated personal element scenarios. Checked at 2026-12-27T19:06:46+01:00. | confirmed | IndividualElement pays protected employer-recorded amounts. Seniority-step and promotion absorption and legacy eligibility are not derived from this scenario. |
| 2026-12-27 | gpt-6-sol (ai) | Compared signed art. 106 p. 252 with a QD2-to-QD3 seven-day assignment. Checked at 2026-12-27T19:06:46+01:00. | confirmed | MonthSegment pays EUR 137.26 extra; the vesting threshold is not tested. |
| 2026-12-28 | gpt-6-sol (ai) | Compared arts. 94, 103 and annex 2, and part-time art. 38 c. 2(c), against hand-priced March 2026 increments. Checked at 2026-12-28T13:07:47+01:00. | confirmed | The 1986 hire has 12 steps worth EUR 594.48, a 1995 hire has 8 worth EUR 396.32; four years yield EUR 49.54, halved to EUR 24.77 for 18.5h/week. |
| 2026-12-28 | gpt-6-sol (ai) | Compared annex 10 art. 6 ordinary permanent-worker contribution with 3A1 March 2026 pensionable pay. Checked at 2026-12-28T13:07:47+01:00. | confirmed | On EUR 2,742.34, the worker pays EUR 1.84 and employer EUR 3.65; benefit-based surcharge is a separate open row. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed arts. 38 and 60 to the existing leave and supplementary-pay scenarios. Checked at 2026-12-28T13:07:47+01:00. | confirmed | The test prices EUR 82.52 on half-time leave payout, 26 days of established quadro leave and EUR 26.76 on two extra hours; listed boundary gaps remain. |
| 2026-12-28 | gpt-6-sol (ai) | Compared arts. 69, 70, 77 with gross award tests at 2026-12-28T13:19:08+01:00. | confirmed | Four documented worker and dependent awards use the existing BonusEvent. The employer supplies eligibility and the netted second instalment. |
| 2026-12-28 | gpt-6-sol (ai) | Compared arts. 38 and 52 with bank award and induction scenarios at 2026-12-28T13:20:58.745517+01:00. | confirmed | Absence-adjusted EUR 1,200 pays EUR 1,000 after two absent months; three induction hours pay EUR 40.15. Eligibility and applicable limits remain employer-decided. |
| 2026-12-28 | gpt-6-sol (ai) | Compared arts. 47 and 60 expense provisions with the signed text at 2026-12-28T13:21:34.377826+01:00. | confirmed | Four expense or liability obligations are not salary or payroll wage elements; no contractual reimbursement amount is fixed. They remain payable as documented costs outside this engine. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed arts. 2, 91, 99 and 101 to the employer-classified levels and March 2026 renewal table at 2026-12-28T13:35:44+01:00. | confirmed | Caller level_code and MonthSegment pay the signed grade when the firm has classified the employee. The engine does not count branch staff or infer actual job duties; April 3A1 to 3A4 adds EUR 599.56. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed art. 35(30-31), p. 78, with regular-pay scenario at 2026-12-28T13:36:52+01:00. | confirmed | Scheduled training retains the ordinary EUR 2,742.34 monthly wage at 3A1; the EUR 90 per person-day subsidy goes to the firm, not the employee. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed post-exit expense, employer insurance and fund-payment provisions at 2026-12-28T13:38:08+01:00. | confirmed | Arts. 97 and 119 reimburse documented expenses after termination. Art. 72 sends EUR 100 to the insurer; annex 10 states the fund pays the elected lump sum, outside employer wage runs. |
| 2026-12-28 | gpt-6-sol (ai) | Art. 41 c. 4, signed coordinated p. 112: employer probation dismissal wage to calendar month end. Checked at 2026-12-28T13:50:16+01:00. | corrected | March 2026 3A1 pays EUR 2,742.34, not 22 hourly-divisor weekdays EUR 2,178.67. |
| 2026-12-28 | gpt-6-sol (ai) | Compared annex 7 p. 306 with three small-city level payments and nine larger-city employer-stated amounts at 2026-12-28T13:57:47.380359+01:00. | corrected | Unified area EUR 62.75 per day rather than EUR 79.40; larger cities require TravelAllowanceEvent.daily_amount. QD table is EUR 133.665 but the stored two-decimal amount is EUR 133.66. |
| 2026-12-28 | gpt-6-sol (ai) | Compared art. 38 c. 2(a) PDF p. 93 to March three-day and horizontal-week entitlement and exit pay at 2026-12-28T14:00:13.901573+01:00. | corrected | Three worked days of five produce 12 not 20 leave days, EUR 59.42 for one accrued March day with a 60% current salary. |
| 2026-12-28 | gpt-6-sol (ai) | Compared the monthly allowance and assignment against signed art. 53(4) p. 133 and annex 3 p. 298 at 2026-12-28T14:12:40.029056+01:00. | confirmed | Role sottosuolo adds EUR 45.99 monthly at each level, EUR 2837.87 at 3A1 with two EUR 24.77 seniority steps in March 2026. |
| 2026-12-28 | gpt-6-sol (ai) | Compared the night shift rate and two-hour boundary in signed arts. 96 and 110 pp. 231, 260 and annex 3 p. 298 at 2026-12-28T14:14:17.136234+01:00. | confirmed | Night shift EUR 30.68, short turn EUR 15.34. The employer must classify the duration using NightShiftEvent.service. |
| 2026-12-28 | gpt-6-sol (ai) | Compared annex 3 p. 298, art. 109 p. 257 and art. 110 p. 260 to the six duty rates at 2026-12-28T14:15:50.228485+01:00. | confirmed | Unified area: EUR 18.42 overnight, EUR 24.52 or EUR 14.71 night security, EUR 49.04 Saturday guarding; daytime shifts EUR 4.30, late exit EUR 3.68. |
| 2026-12-28 | gpt-6-sol (ai) | Art. 60 area 3A4 annual leave versus other area personnel, signed p. 153. Compared at 2026-12-28T14:25:22+01:00; next-calendar-year threshold approximated by 12 service months. | corrected | 3A4 gets 22 rather than 20 days after the hire year, a difference of two days worth EUR 198.06 at 3A1 pay (13 * 2742.34 / 360 per day). |
| 2026-12-28 | gpt-6-sol (ai) | Compared maternity top-up and early interdiction with signed art. 67 cc. 1-2 pp. 176-177 at 2026-12-28T14:27:26+01:00. | corrected | Full gross wage is due over the whole maternity period, including early interdiction after 23 November 2023; do not cap at five months. |
| 2026-12-28 | gpt-6-sol (ai) | Compared excluded dialysis dates against signed art. 66 c. 6 PDF p. 173 at 2026-12-28T14:29:29+01:00. | confirmed | Ten medically necessary dialysis days stated by the caller do not consume the 180 paid comporto days; EUR 1,000 remains due on the next ten days at EUR 100/day. |
| 2026-12-28 | gpt-6-sol (ai) | Compared Appendix 4 pp. 360-361 and the ordinary 7.5-hour daily equivalence at 2026-12-28T14:40:41+01:00. | flagged | Five 1.5-hour periods form one 7.5-hour day, withholding EUR 100.37 at level 3A1. Complementary contracts use an eight-hour day, not supported as a second configured day_hours. |
| 2026-12-28 | gpt-6-sol (ai) | Compared approved unpaid family/personal leave art. 64(3) PDF p. 168 to passed deductions at 2026-12-28T14:41:09+01:00. | confirmed | Caller supplies an approved AbsenceEvent with no_pay_due. At 3A1 one day loses EUR 99.03, one hour EUR 13.38, full March EUR 2,742.34; the one-year cap remains unchecked. |
| 2026-12-28 | gpt-6-sol (ai) | Compared scheduled multiperiod pay in art. 113(1-3), PDF p. 267 at 2026-12-28T14:42:38+01:00. | confirmed | An eight-hour longer programme week adds EUR 0 to EUR 2,742.34 monthly 3A1 wage; the caller identifies programme hours. Roster and headcount caps are not validated. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed arts. 46(7), 47(2-3), 64(7),(9), pp. 119, 120, 168-169 at 2026-12-28T14:55:07+01:00. | confirmed | Approved paid days keep EUR 2,742.34 monthly salary; an unpaid 3A1 day instead deducts EUR 99.03. Eligibility and duration must be verified by the firm. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed arts. 14(2), 17(5), 67(5), pp. 35, 40, 176 at 2026-12-28T14:56:27+01:00. | confirmed | Approved union hours leave EUR 2,742.34 intact, unlike a five-hour unpaid deduction of EUR 66.91; the seven paid paternity days are absorbed by the statutory allowance, not added to it. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed arts. 38(2)(e), 69(2),(4-5), pp. 95, 180-181 at 2026-12-28T14:57:52+01:00. | confirmed | Unpaid study day deducts EUR 99.03; five approved study hours retain EUR 2,742.34; 24 paid training hours are not prorated for half-time workers, with EUR 1,371.17 month retained. |
| 2026-12-28 | gpt-6-sol (ai) | Compared arts. 38(2)(d), 69(3), 87(2), signed pp. 95, 180, 216 on 2026-12-28 at 15:10 local time. | confirmed | A qualifying approved exam day and two-hour job-search permission keep the EUR 2,742.34 month; half-time five-hour study permission keeps EUR 1,371.17. Approval and caps remain caller-certified. |
| 2026-12-28 | gpt-6-sol (ai) | Compared annex 4 on signed p. 299 and art. 53(5), p. 133 on 2026-12-28T15:12:13.389332+01:00. | confirmed | Eligible grades receive EUR 1.11 in Verona and EUR 2.92 in Milano for 12 months; QD3/QD4 excluded; employer supplies workplace-city role. |
| 2026-12-28 | gpt-6-sol (ai) | Compared annex 5 signed pp. 300-301, art. 53(1-2) p. 133 on 2026-12-28T15:13:26.911284+01:00. | confirmed | Profile a is EUR 126.62 or EUR 94.95; busy-centre >5h is EUR 151.94 and >6h EUR 169.67. Employer certifies one active cash role.<br>Risk allowance ceases after more than a month without qualifying duties unless ferie or sickness; past absence is not inferred by the run. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed renewal art. 20 p. 41 on 2026-12-28T15:21:33+01:00. | confirmed | EUR 966.60 for 3A1 full paid service; actual paid-service share and payment date are caller facts. The signed article gives no settlement month; the explicit arrears event enters the TFR. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed coordinated art. 76 p. 190 on 2026-12-28T15:27:12.718981+01:00. | confirmed | EUR 7 per qualifying day on a five-day week, EUR 6 on a six-day week; role and qualifying days supplied by employer. |
| 2026-12-28 | gpt-6-sol (ai) | Compared signed coordinated art. 78(8) p. 197 and annex 7 p. 306 on 2026-12-28T15:27:56.956956+01:00. | confirmed | Foreign per diem starts only past day five of the calendar month. Caller counts qualifying days and supplies the actual rate: 3A1 small-city floor EUR 39.70 per eligible day. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `QD4` | Executive Managers - 4th level | € 5,160.06 | 2026-03-01 |
| `QD3` | Executive Managers - 3rd level | € 4,396.88 | 2026-03-01 |
| `QD2` | Executive Managers - 2nd level | € 3,965.48 | 2026-03-01 |
| `QD1` | Executive Managers - 1st level | € 3,743.21 | 2026-03-01 |
| `3A4` | 3rd Professional Area - 4th level | € 3,341.90 | 2026-03-01 |
| `3A3` | 3rd Professional Area - 3rd level | € 3,059.49 | 2026-03-01 |
| `3A2` | 3rd Professional Area - 2nd level | € 2,890.41 | 2026-03-01 |
| `3A1` | 3rd Professional Area - 1st level | € 2,742.34 | 2026-03-01 |
| `1e2A` | 1st and 2nd Professional Area (Unified Area) | € 2,479.45 | 2026-03-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 8 increments

| Level | Increment (monthly) |
|---|---:|
| `QD4` | € 109.61 |
| `QD3` | € 109.61 |
| `QD2` | € 49.54 |
| `QD1` | € 49.54 |
| `3A4` | € 49.54 |
| `3A3` | € 49.54 |
| `3A2` | € 49.54 |
| `3A1` | € 49.54 |
| `1e2A` | € 34.66 |

## Apprenticeship

**terza_area** (type: `under_classification`)  
Destination levels: `3A1`, `3A2`, `3A3`, `3A4`  
percentage: 0.964397

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "bancari-abi/inps_credit_rate_unverified · inps_employer · impact unknown · resolved"
    INPS employer_rate 26.76% flat from kitech.it (Credito e Assicurazioni 2026); the Fondo di solidarietà del credito (bilateral) is presumed included in the aggregate rate. Verify against the annual INPS circular.

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved as a duplicate of bancari-abi/inps_sector_rates_unsourced (review of 2026-10-30), itself closed on 2026-12-06 by maintainer decision: both say the credito employer rate is not confirmed by a 2026 INPS source. contribution/2026/credito.json now takes 26.76 from the INPS 2012 table and keeps the Fondo di solidarietà out of the totals, in parameters.solidarity_fund.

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
| https://www.first-cisl.it/rinnovo-ccnl-bancari-2023/ | altro | 2023-11-23 | [↗](https://www.first-cisl.it/rinnovo-ccnl-bancari-2023/) |
| https://www.ccnlbancari.it/ | tabella_retributiva | — | [↗](https://www.ccnlbancari.it/) |

??? note "Coverage notes"
    Hourly divisor 207,69 for the 37.5h/week period (2023-11-23 to 2024-06-30) and 204,92 from 2024-07-01 (37h/week): 360 x daily hours / 13 (Art. 114 c. 15, Art. 108).
    
    Seniority: first scatto after 48 months, then every 36 months; maximum 8 scatti for the Aree Professionali and 7 for QD3/QD4 (maximum_count_by_level).
    
    APPRENTICE SENIORITY (Art. 36 - Apprendistato professionalizzante, punto 5 Anzianità, p. 54): no increment during the apprenticeship; half of it counts for the increments when the employment continues, which the caller states in Employment.seniority.
    
    Importo ex ristrutturazione tabellare (artt. 93, 102; Allegato 2 p. 165): owed for each scatto matured, 14.30 (QD3, QD4), 7.99 (QD1, QD2, 3a Area), 5.59 (Area Unificata) a month on 13 payments, in the TFR base (art. 90), frozen with the scatti from 1 January 2013 to 31 July 2014 (art. 103): it is part of the amount of each scatto (parameters.seniority_increments). Art. 68 c. 7 (PDF p. 104) leaves it out in the case of that article ('con l'esclusione pertanto dell'importo ex ristrutturazione tabellare'). The staff in service on 19 December 1994 keep up to 12 scatti (art. 103 c. 2) and the former 1a and 2a areas keep the 'Integrazione stipendio ex ccnl 2019' (art. 100): see the limitations on the scatti.
    
    Signed coordinated CCNL, art. 36 c. 1, PDF p. 85, CNEL 221747, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/221747, sha256 f9b413d3c01fb0b7aa9d642d5f627b229f93a88b5e64e5325b24b339ff763b76: 'trascorsi i primi 18 mesi viene attribuito il trattamento economico tabellare, da riconoscere con assegno temporaneo, corrispondente, al netto'. The initial lower level and later net parity temporary allowance are distinct stages; the allowance is not the higher-level gross table. No additional amount is inferred from this note.
    
    INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.20% of D.I. 83486/2014 (parameters.solidarity_fund).
    
    SCATTI: the freeze of 1 January 2013 - 31 July 2014 (Art. 103 c. 3, testo coordinato of the CCNL of 23 November 2023, https://www.fabi.it/wp-content/uploads/2025/07/ccnl-23-nov-2023_fabi.pdf, sha256 4d92bc5226736682ddb1eedfaf7940df989fdc3cbbd99d0fa6347fd91979a933, PDF p. 142) is modelled (seniority_increments.freezes). The aree professionali in service on 19 December 1994 keep 'il numero massimo complessivo di 12 scatti' (Art. 103 c. 2, PDF p. 142): seniority_increments.in_service_cohort, read from the stated employment period. The quadri direttivi in service on 19 December 1994 (1 July 1995 for ACRI) keep 'il numero degli scatti ivi stabilito' by the CCNL of 1994 (Art. 94 c. 2, PDF p. 131), which no text at hand prints: a closed historical cohort, whose scatti beyond the caps of the later hires the caller states through SeniorityFact.earned (maintainer criterion of 2026-12-06 on rare and historical cases).
    
    SICKNESS EXCEPTIONS (art. 66, testo coordinato of the CCNL of 23 November 2023, https://www.fabi.it/wp-content/uploads/2025/07/ccnl-23-nov-2023_fabi.pdf, sha256 4d92bc5226736682ddb1eedfaf7940df989fdc3cbbd99d0fa6347fd91979a933, PDF pp. 101-103): c. 3 'per l'ultimo periodo, non può essere praticato un trattamento meno favorevole di quello stabilito dal R.D.L. 13 novembre 1924, n. 1825', which the Chiarimento a verbale refers to the comporto per sommatoria and to the pay 'per il periodo di aspettativa non retribuita': with the 48-month counting (EmployerProfile.sickness_window_counting) a day of the illness past the comporto is paid as R.D.L. 1825/1924 art. 6 (https://www.gazzettaufficiale.it/atto/serie_generale/caricaArticolo?art.versione=1&art.idGruppo=0&art.flagTipoArticolo=0&art.codiceRedazionale=024U1825&art.idArticolo=6&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=1924-11-22&art.progressivo=0, sha256 c2778b2503a6b99e837737c27571499365221534d2effd6d460747894eeb7897: 'alla intera retribuzione per il primo mese e alla metà di essa per i successivi due mesi' up to 10 years, 'nei primi due mesi e alla metà di essa per i successivi' four above), counted from the first day of the illness and its relapses, as the two examples of the Chiarimento (sickness_rules.last_period_minimum: 30 days in full and 60 at half, 60 and 120 from 120 months of seniority). Maintainer decision of 2026-12-06 (general criterion: ask the caller as little as possible): the worker is taken to request the aspettativa of c. 12, the only way the guarantee is paid, so those days keep the job; past them the comporto ends as before. 'Oltre 10 anni' from 120 completed months (worker-favourable reading). c. 12-13: the aspettativa itself is unpaid, nothing to compute. c. 8, the end of the treatment six months after an over-sixty worker meets the old-age pension requirements, is a rare case the caller states through the end of the employment (EmploymentPeriod.ended_on), maintainer criterion of 2026-12-06 on rare cases. The comporto of c. 1 is that of each illness and the relapses it continues: c. 1 sums no separate illnesses and c. 2 offers the summed counting as the alternative (maintainer decision of 2026-12-06, general criterion: worker-favourable reading), so the engine limitation sickness_cumulation_window does not concern this CCNL (sickness_rules.comporto_per_illness).
    
    APPRENTICESHIP (art. 36 c. 1, testo coordinato of the CCNL of 23 November 2023, https://www.fabi.it/wp-content/uploads/2025/07/ccnl-23-nov-2023_fabi.pdf, sha256 4d92bc5226736682ddb1eedfaf7940df989fdc3cbbd99d0fa6347fd91979a933, PDF pp. 53-54): the apprentice of a 3a area profile is placed one level below the destination for the first 18 months; then 'viene attribuito il trattamento economico tabellare, da riconoscere con assegno temporaneo, corrispondente, al netto, a quello del livello retributivo al cui conseguimento è finalizzato il contratto stesso'; at most 3 years. Every 3a area level is a destination: an apprentice to 3A1 starts at the Area unificata (1e2A). Maintainer decision of 2026-12-06 ('al netto' is explicit): from the 19th month the apprentice is paid the gross whose net equals the net of a qualified worker of the destination level. With the same taxable pay the IRPEF is the same, so the gross is the destination tabellare times (1 - 9.19% - 0.067%) / (1 - 5.84% - 0.067%) = 0.964397: the worker IVS rate of the credito (contribution/2026/credito.json) and of the apprentice (INPS circ. 108/2018 par. 3.3, https://servizi2.inps.it/CircolariZIP/Circolare%20numero%20108%20del%2014-11-2018.pdf, sha256 093ea76917b2898c8d464384db0521fec5f927009c38ad1ffc75676008372711: 'pari al 5,84%'), both with the 0.067% of the solidarity fund, which the apprentices owe as permanent workers (apprenticeship period percentage). Example, 3A1 from 1 March 2026: 2,742.34 x 0.964397 = 2,644.70, the Area unificata 2,479.45 plus an assegno of 165.25; taxable pay 2,488.48 for both. The share rests on the 2026 rates and must follow them.
    
    Art. 69(7-8), signed PDF p. 182: "un premio di € 133,51" "€ 136,35 al conseguimento della laurea;" "€ 85,22 al conseguimento della laurea magistrale." Transformation: the employer checks the documented entitlement and submits the contract amount as BonusEvent; the first-year advance is deducted from the later award. Signed source: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/221747 (sha256 f9b413d3c01fb0b7aa9d642d5f627b229f93a88b5e64e5325b24b339ff763b76).
    
    Art. 70(1-2), signed PDF p. 183: "€ 74,89 agli studenti" "€ 105,87 agli studenti" "€ 216,91 agli studenti universitari." Transformation: the employer checks the documented entitlement and submits the contract amount as BonusEvent; the first-year advance is deducted from the later award. Signed source: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/221747 (sha256 f9b413d3c01fb0b7aa9d642d5f627b229f93a88b5e64e5325b24b339ff763b76).
    
    Art. 70(6-7), signed PDF p. 184: "un importo pari a € 116,20." "un importo pari alla differenza tra quanto spettante" Transformation: the employer checks the documented entitlement and submits the contract amount as BonusEvent; the first-year advance is deducted from the later award. Signed source: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/221747 (sha256 f9b413d3c01fb0b7aa9d642d5f627b229f93a88b5e64e5325b24b339ff763b76).
    
    Art. 77(9-10), signed PDF p. 193: "corrisposta una provvidenza annuale di € 103,29." "non oltre il compimento del ventiseiesimo anno" Transformation: the employer checks the documented entitlement and submits the contract amount as BonusEvent; the first-year advance is deducted from the later award. Signed source: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/221747 (sha256 f9b413d3c01fb0b7aa9d642d5f627b229f93a88b5e64e5325b24b339ff763b76).
    
    Art. 52 c. 9, signed PDF p. 132: "il premio aziendale viene ridotto di tanti dodicesimi quanti sono i mesi interi di assenza"; "la riduzione non si applica per i primi tre mesi"; "non si applica peri periodi di assenza per ferie e per congedo di maternità". Transformation: the employer reports the prorated company-agreed award through BonusEvent; EUR 1,200 minus two monthly twelfths is EUR 1,000. Signed source: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/221747 (sha256 f9b413d3c01fb0b7aa9d642d5f627b229f93a88b5e64e5325b24b339ff763b76).
    
    Art. 38 c. 2(b), signed PDF p. 94: "la parte eccedente verrà compensata con la paga oraria calcolata secondo i criteri stabiliti all’art. 114 del presente contratto e non si applicheranno i limiti stabiliti ai comma 15 e 16 che seguono." Transformation: submit actual induction hours above the individual schedule as supplementary hours without premium; three 3A1 hours cost 3 x 2,742.34 / 204.92 = EUR 40.15. Signed source: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/221747 (sha256 f9b413d3c01fb0b7aa9d642d5f627b229f93a88b5e64e5325b24b339ff763b76).
    
    Art. 38 c. 2(a), signed coordinated CCNL PDF p. 93, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/221747, sha256 f9b413d3c01fb0b7aa9d642d5f627b229f93a88b5e64e5325b24b339ff763b76: "il computo delle ferie viene effettuato proporzionando previamente lo scaglione annuale dell’interessato al minor numero di giornate lavorative mediamente prestate nella settimana". Transformation: with a stated three-day WorkPattern of a five-day full-time week, scale the 20-day annual bracket to 12 days; a horizontal schedule keeps 20 days.
    
    Renewal art. 20, signed PDF p. 41, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/173022, sha256 144b070a9c43abad31923ad7932a6cf39dd5c1cd591138546b15b87059e096d2: '32 Area 1° Livello 966,60'; 'spetta alle lavoratrici/lavoratori in servizio alla data di sottoscrizione del presente Accordo'; 'è computato, pro quota, in relazione all’eventuale minor servizio retribuito'; 'è sterilizzato ai fini degli istituti contrattuali, tranne che per il trattamento di fine rapporto'. Transformation: caller supplies the one-off EUR 966.60 (or actual proportional amount) as ArrearsEvent at the employer's settlement date; the signed text does not specify a payment month. This pays once and enters TFR; it does not change the recurring monthly minimum.
    
    Art. 78(8), signed coordinated PDF p. 197, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/221747, sha256 f9b413d3c01fb0b7aa9d642d5f627b229f93a88b5e64e5325b24b339ff763b76: "AI personale inviato in missione all’estero, spetta, nel caso di superamento dei 5 giorni di missione nel mese [...] una diaria non inferiore alla metà di quella prevista dal presente contratto." Annex 7 signed PDF p. 306: "200.000 133,665 79,40 62,75". Transformation: after five foreign mission days in a calendar month, caller submits only eligible days in TravelAllowanceEvent.days, sets abroad=True and daily_amount no lower than half the eligible domestic rate. At 3A1 in a small city, EUR 79.40 / 2 = EUR 39.70 on the sixth day. The employer determines eligible day count, reimbursed costs and any higher contractual rate. No allowance is automatically due for the first five days.
    

## Raw data

The contract file this page is generated from: [`agreement/bancari-abi.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/bancari-abi.json).

## Usage example

```python
--8<-- "docs/examples/agreement/bancari-abi/example.py"
```
