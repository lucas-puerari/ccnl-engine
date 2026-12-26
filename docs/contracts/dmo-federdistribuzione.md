# Distribuzione Moderna Organizzata — Federdistribuzione

| | |
|---|---|
| **CNEL code** | `H008` |
| **Sector** | terziario |
| **Family** | `commercio` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2025-09-29 |
| **Workers (est.)** | ~460k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Federdistribuzione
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
| **Limits of this contract** | base_salary |

3 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 110 verified / 11 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-09-29 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2027-02-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-13 | claude-opus-5-5 (ai) | Every payable rule read again in the Testo Unico of 29 September 2025 (Federdistribuzione, 99 pages), for the production tier. | corrected | 90 records verified; the work rules cited an aggregator and now cite the Testo Unico. The 2025/01 URL of the sources returns 404: replaced by the 2026/04 one.<br>Night overtime 50%, not 30% (Art. 132 c. 3); added the 20% beyond the 48th weekly hour (c. 1). The premiums are on the normale retribuzione of Art. 189 (hourly_base_method gross_incl_allowances, which documents the rule: the caller states OvertimeEvent.hourly_rate).<br>Sickness: 75% for days 4-20 and 100% from day 21 of the net daily pay, carenza by event, apprentices excluded (Art. 170), not a flat 100%.<br>Seniority amounts in force since 1990 (Art. 188): the gap before 23 April 2024 removed.<br>Terzo elemento 2.07 due only without a provincial element (Art. 199): now gated.<br>Apprenticeship: second half of level VI at VII (Art. 46 c. 3); the 36-month end of levels II-V stated.<br>Added the payment days of the tredicesima and quattordicesima and Fon.Te. (Art. 95, 1.55% and 0.55%, apprentices 1.05%).<br>Night holiday overtime 0.50 stays derived: no clause sets it, Art. 132 c. 5 forbids cumulation.<br>No renewal after the Testo Unico through October 2026. |
| 2026-10-13 | claude-opus-5-5 (ai) | Scope of the declared limitations. | corrected | sickness_net_basis is recorded on every run with a sickness event (trigger run), not only documented. |
| 2026-10-17 | claude-opus-5-5 (ai) | The paga base, contingenza, terzo elemento, indennità di funzione and scatti of every level against the Testo Unico of 29 September 2025, and a year and a termination of a level IV worker against a hand oracle. | confirmed | Allegato 11 (PDF pp. 97-99): 47 of the 48 paghe base of the file are printed in the tables; the IV of 1 April 2023 prints 1112,46 in the paga base column, but its total 1646,68 less the contingenza 524,22 gives the 1122,46 of the file, which the CCNL Terziario Confesercenti also reaches (total 1646,68). The paga base column has a misprint; the file keeps 1122,46.<br>Contingenza + EDR of every level, the terzo elemento of 2,07 (Art. 195), the indennità di funzione of the Quadri (260,76) and of the VII (5,16) and the scatti (Quadri 25,46 to VII 19,47): match.<br>Art. 204 and 205 (PDF p. 59): tredicesima at Christmas, quattordicesima of the pay in force on 30 June paid on 1 July, in twelfths of the twelve months before. Match.<br>Hand oracle (tests/knowledge/ccnl_engine/period/sector, scenarios dmo-year and dmo-june): a level IV impiegato hired on 1 January 2026 by an employer with 50 employees where a provincial element is in force; every payment and the year (gross, contributions, tax, net, TFR, employer cost) match the engine to the cent. The CCNL now covers every total of the definition of done. |
| 2026-10-31 | claude-opus-5-5 (ai) | The basis of the indemnity for the leave not taken at the end of the employment, read in the Testo Unico of 29 September 2025 (Artt. 79, 141, 142, 191, 193, 194). | corrected | Art. 142 - Ferie, Chiarimento a verbale (p. 45): the indemnity of the ferie at the end of the employment is the retribuzione mensile di fatto divided by twenty-six: work_rules.leave_rules.termination; the accrual of the leave is not modelled, so the basis is not used yet. |
| 2026-10-31 | claude-opus-5-5 (ai) | The accrual of the ferie, the ex festività and the ROL read in the Testo Unico of 29 September 2025 (Artt. 141, 142, 145). | corrected | Art. 145 c.1 (p. 45): twelfths of the 26 days of Art. 142 per month of effective service, a fraction of 15 days or more a whole month (art. 187): work_rules.leave_rules.ferie_accrual.<br>Art. 141 cc.1, 3, 4, 7 (pp. 44-45): 32 hours of ex festività (4 festività in groups of 8 hours), 56 hours of permits up to 15 employees and 72 above, by whole months: work_rules.leave_rules.permits.<br>Art. 141 c.8 (p. 45): the 56/72 hours of a hire after 1 March 2011 at 0%, 50% after two years, 100% after four: permits[rol].ramp. |
| 2026-11-01 | claude-opus-5-5 (ai) | The indennità di cassa e maneggio denaro of Art. 202 (p. 59). | corrected | Art. 202 (p. 59): 5% of the paga base nazionale conglobata to the staff normally at the till with full responsibility for it: levels[*].fixed_allowances[IND_CASSA], role cassiere, one value per period of the base_salary. |
| 2026-11-01 | claude-opus-5-5 (ai) | The hourly divisors of the 42 and 45 hour weeks, Art. 194 - Quota oraria (p. 58). | corrected | Art. 194 - Quota oraria (p. 58): 168 for a normal week of 40 hours, 182 for 42, 195 for 45: work_rules.time_supplements.hourly_divisor_weekly_hours 40 and week_divisors 42/182, 45/195. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice of Artt. 231-236 (PDF pp. 64-66). | corrected | Artt. 231, 232, 233 c. 3, 236 c. 2 (pp. 64-66): calendar days by level and service for dismissal and resignation, from the 1st or the 16th, indemnity on the retribuzione di fatto with the 13th and 14th ratei, out of the TFR base: work_rules.notice. Found by a delegated search, checked again on the PDF text. |
| 2026-11-02 | claude-opus-5-5 (ai) | The premiums on ordinary hours of Artt. 134, 136, 138 and 139 and the hourly base of Artt. 189, 191 and 194 (PDF pp. 42-44 and 57-58). | corrected | Art. 134 (p. 43): ordinary night 15%; art. 136 c. 7 (p. 43): Sunday 30%; art. 139 (p. 44): weekly rest day 30%; art. 138 (p. 44): holidays as straordinario festivo 30% (art. 132), the hour paid apart: supplement_bands DMO_*, as Commercio artt. 151-156.<br>Art. 194 (p. 58) divisor 168 at 40 hours; art. 189 (p. 57, read on the page image) normale retribuzione: paga base, contingenza, terzi elementi, scatti, other bargained elements; art. 191 adds the continuative individual elements: hourly_base_provenance and individual_elements hour_only, as Commercio artt. 206-211. |
| 2026-11-05 | claude-opus-5-5 (ai) | Artt. 18-20 (PDF pp. 15-16), 191 and 233 of the Testo Unico of 29 September 2025, text layer. | corrected | The three funds and their alternative elements were not modelled: employer cost, worker shares and the EDR of an employer that does not pay them were missing. |
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: artt. 186 and 188 of the testo unico of 29 September 2025 (p. 56). | corrected | The apprentice is classified two then one level below with 'il conseguente trattamento economico'; 'il personale ha diritto a dieci scatti triennali' of fixed amounts per level, counting seniority 'dal giorno in cui il lavoratore è entrato a far parte dell'azienda, quali che siano le mansioni': the increments of the level the apprentice is paid at. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.maternity.<br>Added work_rules.insured_absence.injury. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | cashier_allowance: All eight levels have IND_CASSA gated by role cassiere; all 48 dated amounts equal 5% of the corresponding stored base_salary rounded to cents. compensation/element/rules.py activates the allowance for that role. The employer must supply cassiere only when continuous cash assignm |
| 2026-11-08 | gpt-6-sol (ai) | Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image. | corrected | The injury rule had no top-up of the INAIL indemnity; added: {"integration_bands": [{"day_from": 4, "rate": "0.90"}, {"day_from": 20, "rate": "1"}], "net_basis": true} |
| 2026-11-13 | claude-opus-5-5 (ai) | Art. 47 of the testo unico 2025 (printed p. 45, PDF p. 24), text layer. | corrected | Added work_rules.apprentice_sickness_rules: carenza at 60% for six events a year, 60% of the gross pay on the days of a hospital stay, after the probation; the apprentices were paid no employer treatment before. |
| 2026-11-13 | gpt-6-sol (ai) | Apprentice sickness clause, its encoding and the engine change, against the signed text, by a separate model session. | flagged | Confirmed: source, page and sha256; the 2024 renewal does not list the article among those changed.<br>Confirmed: 60% carenza for six events a year, 60% of the gross pay on hospital-stay days, nothing in the probation, gross basis, 180 days in the calendar year; hand amounts of the Commercio test case recomputed.<br>Flagged and corrected in the same change: quotes made verbatim; a relapse takes the rank of its event; no carenza past the comporto; missing-fact issues raised only when the fact can change the pay; the limitation states the 50-point difference of the alternative reading.<br>Flagged, kept as limitation apprentice_hospital_share: the text does not settle whether the hospital 60% adds to the INPS indemnity or is the total. |
| 2026-11-13 | gpt-6-sol (ai) | Sunday overtime outside the weekly rest day against the overtime, Sunday-work and rest-day articles, by a separate model session. | confirmed | Confirmed: overtime 'nei giorni festivi o la domenica' is paid 30% also when the weekly rest falls on another day; the 'salvo' clause reserves rest-day work, at the same 30% with a compensatory rest.<br>Confirmed: the Sunday-work article sends Sunday overtime to this article, so the two 30% do not add up; night overtime stays at 50%, the premiums are not cumulative.<br>Flagged and corrected: a typo in the transformation and the paragraph label of the unnumbered texts. |
| 2026-11-13 | claude-opus-5-5 (ai) | Allegato 11 (PDF p. 98) and allegato 3 artt. 1, 14 (PDF pp. 71, 74) of the TU 2025 | corrected | Added levels OV1 and OV2 of the operatori di vendita on their own ladder, six tables 2023-2027, and their seniority increments. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 189, 191, 198 and 199 of the Testo Unico 2025, PDF pp. 57-59. | confirmed | The provincial terzi elementi are frozen local amounts the national text does not print; the existing territorial second-level input carries them with the incidences of the normal pay, and provincial_pay_element removes the 2,07 national element. Closed the limitation, which asked for an input that exists. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 141 c. 6 of the Testo Unico DMO 2025, deadline of the permits. | corrected | The file had the permit buckets but no deadline: the hours left at year end were never paid or carried. Added permit_deadline (30 June, ex festivita and ROL) as Art. 141 c. 6 sets it, the same clause as Commercio art. 158. |
| 2026-11-14 | claude-opus-5-5 (ai) | Weekly threshold of the overtime band beyond the 48th hour. | corrected | OvertimeEvent.weekly_hours_before counts all the hours worked in the week: the 20% band 'eccedenti la 48a ora settimanale' starts at 48, not at 8 (which paid the 41st-48th hours at 20% instead of 15% when the caller stated the hours before). |
| 2026-11-15 | claude-opus-5-5 (ai) | Travel allowance of Art. 162 cc. 2-5, quote located in the cited file by sha256 and read against the model. | corrected | The diaria is a share (twice) of the daily retribuzione di fatto, a third less without overnight stay, 10% less for long missions or habitual travel. |
| 2026-11-16 | claude-opus-5-5 (ai) | Shift work: artt. 12, 115 and 134 read in the cited file by sha256. | corrected | Applied: shift work none_in_ccnl; the night hours keep the 15% of art. 134. |
| 2026-11-28 | claude-opus-5-5 (ai) | The minimum of the commission-paid staff, and the net basis of the sickness integration. | corrected | Art. 201 cc. 1-3 (PDF p. 59): the same clause as Commercio art. 217, 105% of the paga base of art. 195, paid monthly with a year-end conguaglio: modelled with the commission guarantee of #1924.<br>Art. 170 (PDF p. 52): the integration targets the net daily pay without a formula; no joint interpretation or INPS act found: sickness_net_basis declared an unsourced residual, as for Commercio. |
| 2026-11-29 | claude-opus-5-5 (ai) | Art. 70 of the Testo Unico of 29 September 2025 (PDF pp. 28-29), text layer. | corrected | Art. 70 cc. 5-7: the reduced level is the level the request states; c. 8: Fon.Te. at 1.05% for the contract and 24 months after the conversion, recorded as support_contract_rate. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis, apprentice_hospital_share. | corrected | The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).<br>The 60% of the gross pay on the days of a hospital stay is paid on top of the INPS indemnity ('oltre a quanto previsto dalla legislazione vigente', maintainer decision of 2026-12-05). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The operatori di vendita levels called commission pay and its guarantee unmodelled; work_rules.commission_guarantee holds them.<br>The sickness transformation called the exempt events of c. 3 unmodelled; they are an input (SicknessEpisode.short_absence_exempt), as coverage note 9 says. |
| 2026-12-13 | gpt-6-sol (ai) | Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked. | corrected | R1 — MATCH ferie / UNVERIFIABLE express hourly termination rule for permits. R2 — MISMATCH ferie part-month ≥15 days (missing 26/12 days); MATCH ex-festività/ROL figures and ramp. R3 — MISMATCH literal IV April 2023 printed base (+€0.50/month); source-internal arithmetic supports JSON; other rows MATCH. R4 — MATCH 42/182 and 45/195. R5 — MATCH 24 notice bands, start dates and TFR exclusion. R6 — MISMATCH ordinary-night 15% premium base for individual elements; other checked premiums/base MATCH. R7 — MATCH seniority values/count; UNVERIFIABLE express apprentice-level amount provision. R8 — MATCH apprentice sickness percentages, event cap and probation. R9 — MATCH OV1/OV2 tables and increments. R10 — MATCH provincial-elements note; provincial amounts not in national source. R11 — MATCH June optional carry limit; year-end payout is alternative. R12 — MATCH 48-hour threshold, 15%/20% weekday tiers. R13 — MATCH support-contract 1.05% and 24-month continuation. R14 — MATCH source-grounded corrected wording; runtime completeness UNVERIFIABLE from PDF.<br>Corrected: a fraction of month of 15 days or more accrues a twelfth of the ferie (art. 187: half_or_more); the night 15% is on the retribuzione di fatto, individual elements included (art. 134: premium_on_actual_pay). Kept: the IV base of April 2023 follows the total of the same row of Allegato 11 (1,646.68 less 524.22 = 1,122.46), the printed 1,112.46 being a misprint; it is before the window.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 24 to 19, out go what the packets of this file read in part or not at all and what is no value of a source (work_rules.time_supplements.hourly_base_provenance, coverage.notes, levels.8.provenance.transformation, levels.9.provenance.transformation, work_rules.sickness_rules.provenance.transformation). With them go 3 of the 14 ids of rechecks, whose list the entry no longer covers: 2026-11-02-ai-ordinary-premiums, 2026-11-14-ai-provincial-elements, 2026-12-10-ai-dmo-federdistribuzione-stale-notes. |
| 2026-12-22 | claude-opus-5-6 (ai) | Fon.Te. enrolment fee: the fund's operating instructions of 28 November 2025 (p. 11) against art. 95 of the testo unico of 29 September 2025 (p. 61). | corrected | The enrolment fee of Fon.Te., 11.88 EUR of the employer and 3.62 of the worker, was not modelled; the CCNL text is silent on it and the fund's instructions set it for all member employees. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: Art. 137 - Festività; Art. 193 - Quota giornaliera, PDF p. 44, 58. | corrected | Art. 137 lists 'La solennità del Patrono del luogo ove si svolge il lavoro' (item 9); c. 4 pays 'una delle festività sopra elencate' on a Sunday a daily quota; art. 193, divisor 26. |
| 2026-12-23 | claude-opus-5-6 (ai) | The month served in part of the ferie and of the permits: Art. 187 c. 1, PDF p. 56, and the clause of the permits, PDF p. 45 (page images). | corrected | Art. 187 c. 1 counts as a whole month a fraction of 15 days or more 'a tutti gli effetti contrattuali': the file left it open or asked for a month served whole. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime of the quadri: arts. 110, 129 and 132, PDF p. 38 and 42 (page images). | corrected | The quadri took the overtime of art. 132, the hour with 15%, 20% or 30%: art. 110 applies art. 129 to them, no pay on weekdays and the 30% alone on Sundays. Holidays and nights were right.<br>Art. 129 also names the heads of a department by their duties, at any level: not modelled below level Q. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 118 to 120, 194, 219 and 220 of the Testo Unico of 29 September 2025, on the page images (PDF pp. 40, 58 and 62): the hour of a week of 38 or 39 hours and the deduction of an hour of absence. | corrected | The weeks of 38 and 39 hours had no hourly divisor: the overtime and the night work of those workers were refused.<br>An absence of hours was refused at any week: art. 220 deducts the pay of the hours. |
| 2026-12-23 | claude-opus-5-6 (ai) | Regulation of Fondo Est, arts. 3, 4.1 and 4.2, on the contribution in a month without pay. | corrected | A month of 2026 wholly in an unpaid leave charged the employer 13.0 EUR and the 10% of solidarity, and the worker 2.0 EUR. Nothing is due: the regulation suspends the contribution. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker. |
| 2026-12-23 | claude-opus-5-6 (ai) | The overtime of the managers below quadro: arts. 99 and 129 (p. 33-34, 42). | corrected | The gerenti, capi ufficio and capi reparto of levels I and II had the weekday overtime and the Sunday hour the clause does not owe them. |
| 2026-12-23 | claude-opus-5-6 (ai) | The union dues: Art. 31 - Trattenuta contributo sindacale (p. 19). | corrected | A signed delegation withheld nothing and the run did not say so. |
| 2026-12-23 | claude-opus-5-6 (ai) | The interest of a TFR paid late. | corrected | Added: the interest of art. 235 on a TFR paid after 45 days, at the official rate the caller states plus two points.<br>OPEN: the text names the 'tasso ufficiale di sconto', abolished; D.Lgs. 213/1998 art. 2 covers five years from 1999 and the act after it was not read. |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the cash allowance belongs to a common job of the level. | corrected | Art. 202 (p. 59): who has the 'completa responsabilità della gestione di cassa'. The job lists name the cassiere principale at level II and sellers who take the payments at level III (p. 34), the cassiere comune at level IV and the 'funzioni di incasso' at level V (p. 35). The block stays there, and at level VI: it has the pompista 'senza responsabilità di cassa' (p. 36), and the text of Confcommercio it comes from a 'portapacchi con o senza facoltà di esazione', not looked for here.<br>At the levels VII, I, Q a run without the roles has a notice in place of a block. No amount changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 4, 169, 180 and 240 of the Testo Unico of 29 September 2025, on the page images (PDF pp. 11, 51 and 54; art. 240 on the text layer). | corrected | The comporto started again on 1 January: an illness across two years was topped up for more than 180 days in 365.<br>The maternity top-up stopped at 150 days: art. 180 covers the five months of the leave.<br>The runs from October 2027 did not say that the indennità di vacanza contrattuale of art. 4 may be due.<br>OPEN, read and not in the data: art. 170 for an illness INPS denies, art. 174 for the holidays in an illness, art. 176 for the 60 paid days of a serious illness past the 180. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 19, 20, 42, 45, 46, 49, 78, 137, 170, 172, 174-176, 183, 193, 219 and 233 of the Testo Unico of 29 September 2025, on the text layer read column by column (PDF pp. 16, 23, 24, 30, 44, 52, 53, 56, 58, 62 and 64). | corrected | An apprentice to level VI was paid at level VII for the whole 24 months: art. 46 c. 5 says the first half. From month 13 the pay of 2026 is 1,539.70 and was 1,395.89, 143.81 a month less.<br>Permits of an apprentice (art. 45 c. 2): the ROL followed the ramp of a qualified worker, none for 24 months, and not the 50% due from half the training: 18 hours less in 2026 for a hire of 1 January 2025 in a firm of more than 15.<br>An unpaid absence of 17 days in July 2026 deducted 16/26 at level IV, 1,121.85: art. 193 gives 17/26, 1,191.96. For 26 days of absence out of 27 nothing was left for the day worked.<br>A serious illness past the 180 days was unpaid: art. 176 pays the 100% for 60 days, 1,823.00 in July 2026 for an illness from 1 January.<br>The weekday holidays in an illness, an injury or a maternity leave stopped at the measure of the day: arts. 174 and 183 c. 12 bring them to the whole quota (21.32 for Easter Monday in an illness, 13.39 in the compulsory and 48.84 in the optional leave for 2 June).<br>An illness INPS denies was topped up from the fourth day, 140.23 for two weeks of March 2026: art. 170 c. 6 owes nothing.<br>An injured apprentice had the 90% and 100% of a qualified worker: art. 172 c. 5 gives 80% and 90%. The top-up, the 13th and the 14th went on past the 180th day, which c. 3 excludes: 646.23 of the paga base of the 13th for a whole year of injury.<br>Two quotas of November 2026, 142.92, were paid in a disciplinary suspension or an unjustified absence: art. 137 c. 3 owes nothing.<br>The ferie paid at the end entered the TFR base (151.92 at level IV in March 2026): art. 233 c. 3 leaves them out.<br>The element of an omitted fund was paid but left out of the notice, the extra months, the quotas and the residual leave: 36.82 more for the 16.00 of the Fondo EST at a dismissal of 31 March 2026. The operatori di vendita were not in the Fondo EST.<br>Declared readings: the quota for each day of absence holds for every unpaid absence; a holiday on a Sunday in the maternity is topped up beside the quota of art. 137; 'lavoro festivo' in the TFR list is the work of a holiday, not of every Sunday. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 83 c. 1, Ferie (tempo parziale), PDF page 30: the pay of the ferie of a part-time worker whose hours have changed. | corrected | The ferie matured at one working time and taken or paid at another took the pay in force. They now take the hours of the months they matured in.<br>The sales operators follow the same clause: art. 8 of their protocol, PDF p. 73. |
| 2026-12-24 | gpt-6-sol (ai) | How the ferie of a part-time worker are paid when the hours have changed, on the text of the clause alone, without the data nor our reading. | confirmed | MATCH: the pay follows the ordinary hours of the period the leave accrued in, not those of the day it is taken; ten days accrued at 20 hours and taken at 30 of 40 are paid at 20.<br>The text sets no limit to the current year and does not speak of permits nor of the indemnity at the end.<br>AMBIGUOUS in the text: whether a worker who was, or is now, at full time is covered. The file keeps the reading that pays more in both cases, declared in the rule.<br>On art. 8 of the protocol: the same words were put to this model on the text of the Commercio agreement (PDF p. 495), and it confirmed that the rule holds for a part-time sales operator. Not asked again on this text. |
| 2026-12-24 | claude-opus-5-6 (ai) | The clauses of the Testo Unico of 29 September 2025 the file did not have: arts. 15 bis, 19-20 with the declaration on Sanimpresa, 42, 61 bis, 86, 114, 115, 122, 140, 144, 149, 154, 161-165, 188, 197, 204-205, 213, 236 and the protocol of the operatori di vendita (Allegato 3), on the text layer read column by column; the circular 1/25 of Fondo Est and the regulation 2026 of QuAS for the amounts the text leaves to them. | corrected | The operatori di vendita (OV1, OV2) followed the articles of the other levels: a sickness topped up to 75% of the net pay and not to the whole pay for 5 or 8 months, the permits of art. 141 with their ramp and not the 13 days of the protocol, no notice of 30, 45 or 60 days, and the fine of four hours and not of half a day.<br>The fund QUADRIFOR was not in the file: 50.00 of the employer and 25.00 of the worker a year. Art. 114 rests it on a voluntary adhesion, so it is posted only when the employer names it, a reading written in the file.<br>The element of the omitted Sanimpresa was missing for the work in Rome and its province: 16.00 for 14 months, 224.00 a year. The sister file of the Commercio has 19.00 and the whole of Lazio: neither is of this text.<br>The first enrolment at the Fondo EST, 30.00 a worker when the firm joins, and at the Cassa QuAS, 340.00 for a new quadro, were notes only.<br>Motorway fuel stations: the 40-hour week absorbs 24 hours of the permits, 32 or 48 and not 56 or 72, and a Sunday is paid 10% and not 30%.<br>Arts. 85 and 86: the supplementary hours at 35% and the hours of the elastic clauses were refused, the file having no rate for them; art. 86 c. 12, the allowance of at least 155.00 a year, had no rule.<br>Art. 188 c. 3: the scatti of a promoted worker were priced at the new level at once; they keep the former amount until the next one, 41.32 and not 43.90 from level IV to III.<br>The una tantum of art. 197, 303.81 to 121.53 in July 2024 and again in July 2025, was missing.<br>The date of the 13.00 of the Fondo EST, 1 April 2025, is confirmed by the regulation of the fund and by its circular 1/25.<br>Readings carried over from the Commercio agreement, where the words are the same, are marked as declared readings in each rule; the amounts are those of this text. |
| 2026-12-24 | gpt-6-sol (ai) | The clauses of the reviews from 22 to 24 December 2026, read by a separate model on the pages of the Testo Unico and the documents of the funds in six groups of questions (absences, sales operators, pay, working time, end of the employment, funds) and a seventh on the points left out or answered without the page that settles them, without the data nor our reading. Its answers were compared with the data by claude-opus-5-6 and each difference settled on the text. The two documents of Sanimpresa were read by claude-opus-5-6 alone. | corrected | MATCH, sickness and injury (arts. 47, 169-176): 100/75/100% of the net pay with 66, 50 and 0% of the waiting days by event, nothing on the days INPS denies, 60 more days at 100% after the 180, holidays at 100% of the gross, the injury at 90% to the 20th day and 100% after, apprentices at 60, 80 and 90%, no 13th and 14th past the 180th day.<br>MATCH, maternity, gender violence, absences (arts. 142-144, 149, 154, 180-183, 193, 222): the five months topped up, an unpaid day at 1/26 and an hour at 1/168, study permits, the fine of four hours.<br>MATCH, permits (arts. 45, 141, 187): 32, 56 and 72 hours, 0/50/100% by service, a month of 15 days or more counted whole, also for the operatori di vendita. First asked without art. 187 the reader wanted a whole month; with it, a hire of 10 March has 10 twelfths and one of 20 March 9, as in the file.<br>MATCH, protocol of the operatori di vendita (Allegato 3): 8/5/3 and 12/8/4 months of sickness, 13 days of permits, notice of 30, 45 and 60 days, half-day and 10% fines, diaria and transfer, increments of 15.50 and 14.46.<br>MATCH, pay (arts. 46, 61 bis, 113, 188, 196-197, 201-202, 204-205, 213): minimi and increments of the ten levels, apprentices to level VI, function allowance, increments on a promotion, the offset of the extra months, una tantum, the guarantee of 105%, board and lodging, dual apprenticeship at 50/65/70%, cash allowance only for who has the 'completa responsabilità della gestione di cassa'.<br>DIFFERENT, settled on the text: the renewal is of 23 April 2024 for both, and the reader starts its increases on 1 April 2023. The 30.00 of that date were already due under the protocol of 12 December 2022 (Allegato 10, PDF p. 97), so the file starts them on 1 April 2024.<br>MATCH, working time (arts. 85-86, 115-120, 129-140, 194): 15, 20, 30 and 50%, no weekday overtime for the quadri and the managers of art. 129, 35, 1.5 and 36.5% of the part-time, the 155.00 a year, divisors 168, 182 and 195, 168 also at 38 and 39 hours, 24 hours absorbed and 10% on motorways, one quota for a holiday or a patron saint on a Sunday.<br>MATCH, commissions (arts. 132, 144, 201, 204-205): the half-year for the overtime, the colleagues or the twelve months for the ferie, the current year for the 13th, the twelve months before for the 14th. NOT ANSWERED: the three years for the notice (art. 2121 c.c.) and the twelve months of the other institutes, for which the text names no period.<br>MATCH, travel (arts. 162-165): twice the daily quota, a third less without a night away, 10% less past a month or for habitual travel, 50, 80 and 120% for the drivers by hours, 70% for the furniture, the diaria of a transfer.<br>MATCH, art. 4: the indennità di vacanza contrattuale six months after the end of the agreement, for 14 months, 30% of the forecast IPCA (note of the coverage).<br>MATCH, end of the employment (arts. 231-236): notice by level, overtime, holiday work, ferie and notice out of the TFR base, interest from the 46th day at two points over the official rate, which the text does not identify today.<br>MATCH, funds (arts. 18-20, 95, 114): Fondo EST 13.00 from 1 April 2025, nothing due in an unpaid leave, 30.00 for a firm that joins; QuAS 390.00 + 56.00 and 340.00; E.Bi.Di.M.; Quadrifor on a voluntary adhesion; Fon.Te. with 11.88 + 3.62; the elements of an omitted payment for 14 months.<br>CORRECTED: the late interest cited p. 126 and the sickness of the apprentices p. 45, printed numbers of a PDF of 99 pages: they are PDF pp. 65 and 24. The quote of the Fondo EST left out three words without a mark. Three readings were not declared in the file and now are: the day of notice, the base of the premiums of the quadri, the long mission without a night away. No amount changes.<br>DIFFERENT, kept: the 'anno solare' of art. 169 is the calendar year for the reader and 365 rolling days in the file (Cass. 5288/2023); a patron saint of 4 October on a Sunday is better read as one quota for the reader, 68.61 at level IV, and is two in the file, 137.21 (general criterion, note of the rule).<br>AMBIGUOUS in the text, our reading declared in each rule: Sunday 1 November 2026 with the 4 November, two quotas (137.21, the reading the first answer preferred) or one (68.61); the premiums of ordinary night and Sunday work in the TFR when regular, which art. 233 does not name; a day of notice at 1/30 or 1/26 (1,387.36 or 1,600.80 for 20 days at level IV); the function allowance in the base of the premiums of the quadri (5.33 or 4.87 a Sunday hour: the first reading left it out, the second, asked on art. 189 item by item, preferred it in); union dues on 12 or 14 payments.<br>NOT CONFIRMED: the 11.00 a month of Sanimpresa, and that every firm in Rome owes it. The text and the circular do not state it for this agreement; it stays a declared reading.<br>OPEN: in the first year of a quadro the regulation of QuAS (art. 3 and its table) splits by month the employer's share alone, the 56.00 of the worker being due whole; the run takes a twelfth a month, 28.00 for a quadro named on 1 July.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 33 to 31, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes, parameters.health_funds). With them go 3 of the 14 ids of rechecks, whose list the entry no longer covers: 2026-12-24-ai-dmo-federdistribuzione-sickness-year, 2026-12-24-ai-dmo-federdistribuzione-absences-apprentices, 2026-12-24-ai-dmo-federdistribuzione-census. |
| 2026-12-24 | claude-opus-5-6 (ai) | What QuAS charges in the year a quadro is enrolled: the regulations of 2026 and 2025 on the page images (art. 3 and the tables), the guide for the firms of November 2026 (pp. 13, 17, 19, 22), the FAQ of the fund and the article of the agreement. | corrected | The worker's yearly 56.00 is due whole in the year of the enrolment, not a twelfth a month: a quadro hired on 10 March 2026 bore 46.70 and bears 56.00, all in the payslip of March.<br>The employer's share follows the table of the regulation, by months left with the 15th as the last day: hired on 10 March 2026, 10 months, 325.00, charged in March; hired on 20 March, 9 months, 292.50, where the file charged 10.<br>A quadro enrolled in an earlier year is charged as before, a twelfth a month. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the first year in QuAS by a separate model, on the pages alone: regulations of 2026 and 2025 with the images of the tables, guide for the firms, FAQ and the article of the agreement. It saw neither our data nor our reading. | confirmed | MATCH: the worker's share of the first year is whole, 56.00, and the firm's is divided by the table: 10 months, 325.00, for 10 March, 9 for 20 March, 11 for 16 January, none from 16 December. It read the same rule in the regulation of 2025.<br>MATCH: nothing more and nothing back for who leaves in the year; part-timers, fixed terms and the trial period owe the same; a passage to quadro counts from its own day; the first employer of the year pays the year and a second one owes and withholds nothing.<br>MATCH: art. 20 (printed p. 29): silent on the first year; c. 8 refers to the 'apposito regolamento'.<br>NOT SETTLED for it: the payslip of the withholding. No text names it; it is sure only that the whole 56.00 is of the worker and that the firm pays it at once. The payslip of the enrolment stays a declared reading.<br>DIFFERENT, only on the cost of the firm: for a quadro enrolled in an earlier year whom a new firm hires on 15 June 2026 it prefers the whole 390.00 to the 228.00 of the table, on the words 'primo anno di iscrizione a QuAS', and calls the texts ambiguous. Kept on the table, as the guide counts every enrolment begun during the year (p. 19).<br>OPEN: a quadro of an earlier year who leaves in March still owes the fund the whole 56.00; no text says who bears the part not yet withheld. The run withholds a twelfth a month, as before. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 205 c. 2 - Quattordicesima mensilità, p. 59 (text layer). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 59 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>A second reading it gives: 'suddetta data' may be the 30 June of the pay instead of the 1 July of the payment, and the twelve months are July to June on both.<br>Difference on the count, outside the months checked: from this page alone ('mesi interi di servizio prestato') it leaves March out and gives 3/12 to the worker hired on 17 March 2026; the file counts March, 4/12, on the rule of the fractions of 15 days (p. 56), which it was not shown. |
| 2026-12-24 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | An absence of eight hours of one date without AbsenceEvent.working_days stops at the 1/26: 70.12 at level IV in April 2026, not 86.81.<br>Declared as our reading: no clause stops the hours of a date at the day; the other reading and its amount are in the note of the rule. |
| 2026-12-25 | claude-opus-5-6 (ai) | The 13th, the 14th and the paid permits in the periods without pay: arts. 141, 172, 187, 204 and 205 and art. 6 of the protocol (text of 29 September 2025, PDF pp. 45, 53, 56, 59-60 and 72). | corrected | April 2026 without pay, level IV, the minimum: 14th from 1,257.46 to 1,152.67, 13th from 1,292.46 to 1,184.76; the operatori di vendita from 1,187.00 to 1,088.08 and from 1,220.04 to 1,118.37; fifteen days paid keep the twelfth.<br>The same month gives no permit in place of 2.67 hours, and of 6.00 more for the operatori di vendita.<br>Art. 172 c. 3: injured on 1 January 2026, July gives no permit in place of 6.00 and 2.67 hours, June the whole; the ferie of the law and the TFR go on (maintainer criterion). |
| 2026-12-25 | gpt-6-sol (ai) | Arts. 141, 172, 187, 204 and 205 and art. 6 of the protocol (text of 29 September 2025, PDF pp. 45, 53, 56, 59-60 and 72), on the text of the pages, without this file nor its answers. | flagged | Confirmed: eleven twelfths of the 13th and of the 14th for a month without pay and for a leave from the 1st to the 16th of April, nothing lost for a leave to the 15th nor for a day; the words decide, not a choice of the parties. The same for the permits: eleven months, twelve and eleven.<br>Confirmed: no permit, 13th or 14th matures after day 180 of an injury.<br>OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay.<br>OPEN: the reader sees a second measure for the 13th and the 14th, less supported where a rule on the month is written: a share of the days, 1,150 of 1,200 for a leave from the 1st to the 15th of April and 1,196.67 for a day. The file counts by month, as the clauses of these texts on the fractions of the month say. |
| 2026-12-26 | claude-opus-5-6 (ai) | The clauses where the agreement differs from Commercio Confcommercio with no difference in the text, read on the page images before the agreement goes to production. | corrected | The cash allowance is 5% of the paga base (art. 202, p. 59), so the renewal raises it with the minimo: its share joins the increment taxed at 5% (Agenzia delle Entrate circ. 2/E of 24 February 2026, p. 5). Level IV, cashier, prior-year income of 25,000 EUR: net of January 2026 from 1,604.35 to 1,606.29, of November from 1,726.36 to 1,728.77, of the thirteenth from 1,337.89 to 1,339.42.<br>Declared, with no change of the pay: in a vertical part time by the week a waiting day of sickness or injury without work due is neither taken off nor paid. |
| 2026-12-26 | gpt-6-sol (ai) | Blind reading by a separate model of the clauses changed since the last recheck (cash allowance and increases, hours and days of absence, holidays in a sickness or an injury, sickness, injury, TFR base), on the page images alone, initials cut away. It saw neither our data nor our reading. | confirmed | MATCH: the cash allowance, 5% of the paga base alone, without contingenza, third element and increments; 1.75 more at level IV with each increase of 35.00, 8.50 from before 1 April 2024 to 1 November 2026; no exclusion from the thirteenth and the fourteenth is printed. High confidence.<br>MATCH: an hour late is 1/168 of the month, a day of absence 1/26: 10.24 and 66.15 on 1,720.00. That three or eight hours of absence follow the hour is our reading (medium), and that they stop at the price of the day too: no clause caps them, eight hours are 81.90 or 66.15. Both are declared in the file.<br>MATCH: a holiday in a sickness or in an injury reaches 100% of the retribuzione di fatto, the same words for the two causes and no 'netta', which the integration of the injury has instead. High confidence.<br>MATCH: sickness at 100%, 66% and 50% by the event for the first three days, 75% to the 20th, 100% from the 21st, of the net daily pay, the apprentices left out. High confidence. NOT STATED for the reader: the waiting days with no work due of a vertical part-timer. It leaves open 66% of a day for each, which it calls the reading for the worker; nothing for a day with no work due; a share by the schedule. The file keeps the monthly pay whole and pays nothing more: at the 66% on top a third illness of a level V, Thursday to Sunday, would have three days more.<br>MATCH: injury at 60%, 90% from the 5th to the 20th day, 100% from the 21st, 80% and 90% for the apprentices, nothing matured after the 180th. OPEN for the reader: the 60% of the apprentices in the first three days, which the file pays (art. 73 D.P.R. 1124/1965 owes it to every worker), and which of the three days count for who works some days of the week, declared in the file.<br>MATCH: the sums out of the TFR base, and the pay of the normal work in place of the indemnities of INPS and INAIL. OPEN for the reader (medium): that the commissions of the days away are in it; the file takes them in, the reading for the worker, since they are part of the pay the worker 'avrebbe avuto diritto' to.<br>The payslip of March 2026 at level III was computed by another payroll program on its Commercio Confcommercio table, equal to this agreement at that level and date: base salary, gross and TFR are the same to the cent, the other differences are in the validation packet. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: dmo-blind (absence, end, extra, funds, operators, pay, time) (7 packets, 72 questions; blind); dmo with confesercenti (overtime, sickness) (3 packets, 10 questions; blind); dmo corrections (4 packets, 10 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. Added at 11:46: a blind reading of the points that were left out (packet leftovers-9, one question each). | corrected | Readings that the second model contradicts and the file keeps, declared; open: note 0: misprint of the table (1,112.46); the file keeps 1,122.46, which the other two columns give; declared; note 11: the 5% over the base is an average of up to a year; month by month the text asks the base only, with a final settlement; the file pays 105% each month.<br>Words corrected on 26 December 2026, no value changed: work_rules.sickness_rules.provenance: the 60 paid days past day 180 need a request and certificates; note silent on the request.<br>Names of earlier entries that the file no longer has, listed here under the current one: parameters.renewals (was renewals); work_rules.leave_rules.permits (was work_rules.leave_rules.permits.ex_festivita.month_credit, work_rules.leave_rules.permits.rol.month_credit, work_rules.leave_rules.permits[ex_festivita] 32, work_rules.leave_rules.permits[rol] 56 / 72 above 15, work_rules.leave_rules.permits[rol].ramp).<br>Every note was read: a reading of ours counts as read when the second model had the clause and said whether its words allow it.<br>work_rules.sickness_rules: the second model did not find art. 78 c. 3 on PDF p. 30; read again, the page prints it in its right column, with the words of the file. That the 180 and the 240 days are counted over the 365 days that end on the sick day is our reading of 'anno solare', which no page says.<br>parameters.health_funds[sanimpresa], read twice blind, DISAGREEMENT, open: the second model accepts the page (who omits the payment owes a twelfth of the yearly quota plus 5.00 for fourteen months) and not our 11.00 a month: the circular raises the quota from 11 to 14 for H011 alone and leaves the other agreements as they are, but names no amount for H008. The file keeps 11.00, and 16.00 for the firm that does not pay, for the province of Rome alone, and declares it.<br>parameters.health_funds: Ebidim, Fondo Est, QuAS and Quadrifor (voluntary) were read blind on 24 December. assistenza_contrattuale holds no amount, so none was compared. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `OV1` | Operatore di vendita di I categoria | € 1,257.80 | 2027-02-01 |
| `OV2` | Operatore di vendita di II categoria | € 1,054.40 | 2027-02-01 |
| `Q` | Managers (Quadri) | € 2,313.29 | 2027-02-01 |
| `I` | First level | € 2,083.84 | 2027-02-01 |
| `II` | Second level | € 1,802.50 | 2027-02-01 |
| `III` | Third level | € 1,540.66 | 2027-02-01 |
| `IV` | Fourth level | € 1,332.46 | 2027-02-01 |
| `V` | Fifth level | € 1,203.83 | 2027-02-01 |
| `VI` | Sixth level | € 1,080.77 | 2027-02-01 |
| `VII` | Seventh level | € 925.31 | 2027-02-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 10 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 25.46 |
| `I` | € 24.84 |
| `II` | € 22.83 |
| `III` | € 21.95 |
| `IV` | € 20.66 |
| `V` | € 20.30 |
| `VI` | € 19.73 |
| `VII` | € 19.47 |
| `OV1` | € 15.50 |
| `OV2` | € 14.46 |

## Apprenticeship

**standard_II_V** (type: `under_classification`)  
Destination levels: `II`, `III`, `IV`, `V`  
under-level: `1`

**standard_VI** (type: `under_classification`)  
Destination levels: `VI`

**tabella_b_48_mesi** (type: `under_classification`)  
Destination levels: `II`, `III`  
under-level: `1`

**tabella_b_42_mesi** (type: `under_classification`)  
Destination levels: `IV`  
under-level: `1`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "dmo-federdistribuzione/commission_guarantee · base_salary · impact yes · resolved"
    Art. 201: the fixed part of the commission-paid staff is stated as CommissionFacts.fixed_part, and a regular run tops it and the commissions of the month up to 105% of the paga base (work_rules.commission_guarantee), as for Commercio art. 217. The una tantum of Art. 197 (July 2024 and 2025) is historic and outside the TFR base (c. 6).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: work_rules.commission_guarantee with CommissionFacts.fixed_part (review of 2026-11-28).

!!! note "dmo-federdistribuzione/health_and_bilateral_funds · bilateral_funds · impact yes · resolved"
    HEALTH AND BILATERAL FUNDS (artt. 18-20, pp. 15-16): E.Bi.Di.M. 0.10% + 0.05% of paga base and contingenza on 14 months, Fondo EST EUR 10 (13 from April 2025) + 2 a month for the permanent non-quadri, Cassa QuAS EUR 350/370/390 + 56 a year for the quadri; the elements of an employer that does not pay them (0.30%, EUR 16 and 37 on 14 months) when it states so in EmployerProfile.contractual_funds.

    **Applies when:** `bilateral_funds` applies.

    **Remediation:** Resolved: parameters.health_funds ebidim, fondo_est and quas, read on 2026-11-05.

!!! warning "dmo-federdistribuzione/vacancy_allowance_2027 · base_salary · impact yes · awaiting_publication"
    INDENNITÀ DI VACANZA CONTRATTUALE (art. 4 cc. 6-9, PDF p. 11): the CCNL expires on 31 March 2027 (art. 240). Without a renewal, 'dopo un periodo di sei mesi dalla data di scadenza del CCNL', or from the platform when later, the worker is owed 'un elemento provvisorio della retribuzione (c.d. indennità di vacanza contrattuale), per quattordici mensilità', 30% of the forecast IPCA net of imported energy of the year on the minimi and the ex contingenza. The forecast of 2027 is not published and the renewal is not known: the runs from 1 October 2027 do not hold it.

    **Applies when:** `base_salary` applies; from 2027-10-01.

    **Remediation:** Renewed by 30 September 2027: resolve it on the new text. Otherwise add the element of art. 4 from 1 October 2027 at 30% of the 2027 forecast.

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
| https://www.federdistribuzione.it/app/uploads/2026/04/Testo-Unico-CCNL-DMO.pdf | altro | 2025-09-29 | [↗](https://www.federdistribuzione.it/app/uploads/2026/04/Testo-Unico-CCNL-DMO.pdf) |

??? note "Coverage notes"
    Salary tables: 6 tranches from 01/04/2023 through 01/02/2027, Allegato 11 (PDF p. 98) of the Testo Unico CCNL DMO of 29/09/2025 (Federdistribuzione), Art. 196 for the tranche dates. Level IV on 01/04/2023 is printed 1112,46 in the PDF itself: the total 1646,68 less the contingenza 524,22, and 1192,46 less the 70,00 of Art. 196, give 1122.46, the value kept.
    
    Split model confirmed: total / 168 at L1 = 14.905, L4 = 10.605, L7 = 8.309 — all non-integer. Source: Art. 194 (divisore 168 for 40h/week), Allegato 11.
    
    Contingenza: frozen values from Allegato 11 column. EDR (lire 20,000 = 10.33 EUR) conglobated into contingenza on 01/01/1995 per Art. 190 — no separate EDR allowance modelled.
    
    PROVINCIAL TERZI ELEMENTI (Art. 198 (Testo Unico 29 September 2025, PDF p. 59)): the provincial elements 'in atto alla data del 30 giugno 1973 [...] rimangono ancora congelati' and are paid 'in aggiunta ai nuovi livelli retributivi', also to the workers hired after 31 January 1983. The national text prints no province and no amount: they are the frozen figures of each provincial agreement. The caller states them as a territorial second-level element (EmployerProfile.second_level_elements, agreement 'territorial', monthly amount, levels, dates), which enters the extra months and the TFR by default, as the normal and de facto pay of Artt. 189 and 191 (p. 57) include the 'terzi elementi nazionali o provinciali ove esistenti'; with EmployerProfile.provincial_pay_element true the 2,07 national element of Art. 199 is left out.
    
    Indennità di funzione Quadri (Art. 113): EUR 260.76/month for 14 months (cumulative increments: 51.65+77.47+51.65+70.00+10.00=260.77; 0.01 rounding from lire). Allegato 11 shows 260.76.
    
    Altri elementi of level VII: EUR 5.16/month, column 'altri elementi' of Allegato 11 (PDF p. 98), which gives no article for it.
    
    Seniority: 10 scatti triennali (Art. 188), amounts of the Art. 188 table, in force since 1 January 1990; paid from the month after the triennium (c. 4).
    
    Additional months: 14 (tredicesima Art. 204 + quattordicesima Art. 205).
    
    APPRENTICESHIP PROFILES OF TABELLA B (Art. 61): 48 months for the listed profiles ending at levels II and III (track tabella_b_48_mesi), 42 months for those ending at level IV (tabella_b_42_mesi), two levels below for the first half and one below for the second. An apprentice of levels II, III and IV states Apprentice.track: standard_II_V for the 36 months of the other profiles. Art. 55 leaves some jobs out of the apprenticeship.
    
    Art. 70 (Testo Unico 2025, PDF pp. 28-29), contratto a tempo determinato di sostegno all'occupazione: c. 5 'Il livello di inquadramento professionale e il conseguente trattamento economico sarà, per i primi sei mesi, di due livelli inferiori e per il restante periodo di un livello inferiore rispetto alla qualifica indicata nel contratto di assunzione' (c. 6: one level lower for 24 months after a conversion; c. 7: level 7 then 6 for the sixth level): the request states the level the worker is paid at (level_code). C. 8: the employer rate of Fon.Te. is 1.05% for the contract and the 24 months after its conversion, stated by PensionFundEnrolment.support_contract (employer_funds FONTE support_contract_rate).
    
    LEAVE, WEEKLY SCHEDULE: a 39-hour full-time week absorbs 36 hours of ROL and a 38-hour week 16 hours of ex festività and 56 of ROL, read from Employment.full_time_weekly_hours. The grandi magazzini, magazzini a prezzo unico, supermercati alimentari, cash&carry and ipermercati (Art. 119, EmployerProfile.subsector 'grande_distribuzione') on a 38-hour average absorb instead the 56 hours of Art. 141 c. 3 and the 16 of c. 4 and keep the ex festività.
    
    ORDINARY HOUR PREMIUMS (Testo Unico 29 September 2025, pp. 43-44): ordinary night 15% (art. 134), Sunday 30% (art. 136 c. 7, without a better second-level treatment), weekly rest day 30% (art. 139), holidays as straordinario festivo 30% with the hour paid apart (art. 138): work_rules.time_supplements.supplement_bands DMO_*.
    
    OPERATORI DI VENDITA (protocollo aggiuntivo, allegato 3 art. 14, TU 2025 PDF p. 74): ten three-year increments of 15,50 (I categoria) and 14,46 (II categoria) from 1 October 1986, the cadence and count of the other levels; levels OV1 and OV2, ladder operatori_vendita.
    
    LEAVE, DEADLINE (Art. 141 c. 6, PDF p. 44): the permits not taken within the year are paid with the retribuzione di fatto of art. 191 at the deadline, or taken by 30 June of the next year, as the employer states (EmployerProfile.permit_carryover).
    
    TFR PAID LATE (art. 235, PDF p. 65): past 45 days from the end of the employment a run that pays the TFR has a notice that does not block, tfr_late_interest_rate_unstated, and posts the interest when the caller states TerminationTFREvent.official_rate; the caller leaves it out for a delay of the worker. The text leaves open the rate that stands for the tasso ufficiale di sconto today and the year of the count (365 days are taken).
    
    SICKNESS (Art. 170): the CCNL integrates up to a share of the net daily pay ('retribuzione giornaliera netta') without saying how the net pay is computed. The engine grosses up the INPS indemnity by the worker's INPS rate and tops it up to the measure of the gross daily quota, as for the Commercio file. The exempt events of c. 3 are an input (SicknessEpisode.short_absence_exempt, read with carenza_by_event) (review of 2026-10-30). The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).
    
    Art. 47 b): the employer pays 60% of the gross pay on the days of a hospital stay, read as added to the INPS indemnity ('oltre a quanto previsto dalla legislazione vigente'); the text does not say whether the 60% is instead the whole treatment the employer tops the INPS share up to, which would pay 50 points of the gross daily pay less on days 4-20 (60% in all against 50% + 60%). INPS pays its indemnity at 2/5 during the stay, but for the day of the discharge, to a worker without dependants: the caller states has_dependants. The 60% of the gross pay on the days of a hospital stay is paid on top of the INPS indemnity ('oltre a quanto previsto dalla legislazione vigente', maintainer decision of 2026-12-05).
    

## Raw data

The contract file this page is generated from: [`agreement/dmo-federdistribuzione.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/dmo-federdistribuzione.json).

## Usage example

```python
--8<-- "docs/examples/agreement/dmo-federdistribuzione/example.py"
```
