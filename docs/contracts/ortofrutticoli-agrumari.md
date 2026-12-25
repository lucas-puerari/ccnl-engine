# CCNL Ortofrutticoli ed Agrumari (Import-Export)

| | |
|---|---|
| **CNEL code** | `H341` |
| **Sector** | ortofrutticoli ed agrumari import-export |
| **Family** | `commercio` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-07-19 |
| **Workers (est.)** | ~60000 |
| **Ruleset version** | `2024.1` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Fruitimprese
    - FLAI-CGIL
    - FISASCAT-CISL
    - UILTUCS-UIL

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
| **Rule provenance** | 66 verified / 0 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-19 |
| **Last review** | 2026-12-25 |
| **Latest salary tranche** | 2027-08-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | The paga nazionale conglobata of the nine levels against Allegato 1 of the CCNL of 19 July 2024 published by FLAI-CGIL. | corrected | Allegato 1 (PDF pp. 58-59, printed pp. 113-114, text layer): the 45 paghe conglobate from 31/08/2024 to 01/08/2027 move from assumed to verified; the file had them from aggregators (lavoro-economia.it, ilccnl.it, kitech.it).<br>The ruleset names this source, published by FLAI-CGIL, a signatory: source_type contracting_party instead of estimated.<br>Corrected to the printed table: 4 2025-06-01: 1728.12 -> 1728.13; Q 2026-06-01: 2396.59 -> 2396.58; 1 2026-06-01: 2286.83 -> 2286.84; 4 2026-06-01: 1750.00 -> 1750.01; 7 2026-06-01: 1538.26 -> 1538.27; Q 2027-08-01: 2486.49 -> 2486.48; 1 2027-08-01: 2372.61 -> 2372.62; 4 2027-08-01: 1815.64 -> 1815.65; 7 2027-08-01: 1595.96 -> 1595.97. |
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | corrected | Art. 79 - Anzianità di servizio (general clause), applied to Art. 77 - 13ª mensilità (p. 43) (p. 44): "le frazioni di anno saranno computate, a tutti gli effetti contrattuali, per dodicesimi computandosi come mese intero le frazioni di mese superiori o uguali a 15 giorni.". Added: at_least 15 (the file applied the engine default, at least 15 days). |
| 2026-10-31 | claude-opus-5-5 (ai) | The sick pay and the comporto of the CCNL (work_rules.sickness_rules), read on the signed text. | corrected | Art. 22 (pp. 27-28): the integration reaches 100% for the three days of carenza, 75% for days 4-20 and 100% for days 21-180 of the normale retribuzione; Art. 25: 180 days of comporto. The file had assumed 100% for every day: corrected to day bands of 75% and 100%. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice clause (Artt. 94–95, p. 49-50). | corrected | Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice. |
| 2026-11-13 | claude-opus-5-5 (ai) | Artt. 22, 25, 30, 77, 78 and 81 of the 2024-2027 text deposited at the CNEL (H341, allegato 210360), text layer. | corrected | IND_FUN corrected from 154.94 (aggregator) to 154.93 for 14 months (art. 30).<br>Seniority amounts confirmed against the art. 81 table of 1 July 2017.<br>14 monthly payments sourced (artt. 77-78).<br>Sickness rates already verified on the FLAI text match art. 22 of the CNEL text: the assumed-rates limitation was stale. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 56, 61 and 62 of the CCNL 2024-2027 (permits, suppressed holidays, ferie). | corrected | The file had no leave rules and a note saying the text was not accessible; the ruleset source is that text. Added ferie (26 days, six-day week, divisor 26), the 66 hours of permits with their whole-month accrual and the 30 June deadline. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 72 of the CCNL 2024-2027 (seasonal staff). | corrected | Seasonal workers were paid like permanent ones (monthly pay, leave, extra months). Added fixed_term_pay for the seasonal fixed terms: hours, 34,45% indemnity without overtime, twelve payments, TFR 7,40%. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 55 - Festivita; Art. 61 - Festivita soppresse (holiday on a Sunday). | corrected | The file had no clause for a holiday falling on a Sunday, so its further daily quota was not paid: added the clause with the holidays the text lists and 4 November. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 48, 50, 54 and 55 of the CCNL 2024-2027. | corrected | The overtime bands were labelled assumed: confirmed on Art. 50 and sourced; removed the 40-hour weekly threshold of the base band (every overtime hour is beyond the 40th); added the shift night, Sunday, rest-day and holiday premiums. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 6, 16, 23 and 31 of the CCNL 2024-2027. | corrected | The file had no fund: added Fondo EST and Fon.Te.; the EBO contribution is suspended; the QuAS amount of the quadri is not in the CCNL (limitation). |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 39-42 and Allegato 8 of the CCNL 2024-2027. | corrected | The file modelled no apprenticeship, saying the text was not accessible; the ruleset source is that text. Added the under-classification tracks of Art. 42 and the apprentice seniority at the level's amounts; durations other than 24 and 36 months recorded as a limitation. |
| 2026-11-15 | claude-opus-5-5 (ai) | QuAS contribution of the H341 quadri in the QuAS rules 2025 and 2026, against the research of a separate model session. | corrected | Added the QuAS fund of the quadri: 370 + 56 in 2025, 390 + 56 from 2026; 2024 derived from the H011 amount. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[0:night_shift].<br>Left out: travel: kind share applied by hand. |
| 2026-11-28 | claude-opus-5-5 (ai) | The trasferta clause of the research proposal, its quote found in the cited file by sha256. | corrected | Applied the trasferta rule. |
| 2026-11-28 | claude-opus-5-5 (ai) | Arts. 42 and 70 of the CCNL 2024-2027 (CNEL 210360) by sha256: the halves of the apprenticeship of levels 5 and 4, and the daily quota. | corrected | Replaced the fixed 24 and 36 month tracks with one track by the half of the programme. |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The sickness note said the engine does not sum episodes (sickness_cumulation_window, resolved); the bundle counts the 180 days over the calendar year (comporto_calendar_year). The CCNL's 'anno solare' of 365 days from the first episode is not the model: recorded as the approximation, no value changed. |
| 2026-12-10 | claude-opus-5-5 (ai) | Art. 25 (PDF p. 17): the 'anno solare' of the comporto of 180 days. | corrected | The comporto of 180 days was summed over the calendar year from 1 January (comporto_calendar_year); art. 25 defines the 'anno solare' as '365 giorni computati o dalla data del primo episodio morboso o dalla data del licenziamento'. Now comporto_windows: 180 days over an anchored window of 12 months from the first day of the first episode, as ANAS art. 48. Two illnesses across 1 January within 12 months of the first are now summed; the calendar year reset them.<br>Kept: max_duration_days 180 for one illness and the day bands of art. 22. The reckoning back from the dismissal date is not modelled, recorded in the note.<br>An illness that runs over the end of the 365 days opens the next year on that day (worker-favourable reading, maintainer decision of 2026-12-06); the engine raised on such a day before, now fixed for every anchored window (ANAS too). |
| 2026-12-22 | claude-opus-5-6 (ai) | Fon.Te. enrolment fee: the fund's operating instructions of 28 November 2025 (p. 11) against art. 16 of the CCNL 2024-2027 (pp. 19-20). | corrected | The enrolment fee of Fon.Te., 11.88 EUR of the employer and 3.62 of the worker, was not modelled; the CCNL text is silent on it and the fund's instructions set it for all member employees. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 94 and 95 (PDF pp. 49-50): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva). | corrected | The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause names both ratei. The amount does not change. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text. | confirmed | Confirmed: art. 94 names the ratei of the 13th and the 14th, art. 92 gives the debt of the worker the same amount, art. 95 keeps the indemnity out of the TFR. |
| 2026-12-23 | claude-opus-5-6 (ai) | The month served in part of the ferie and of the permits: Art. 79, PDF p. 44, and the clause of the permits, PDF 36 (page images). | corrected | Art. 79 counts as a whole month a fraction of 15 days or more 'a tutti gli effetti contrattuali': the file left it open or asked for a month served whole. |
| 2026-12-23 | claude-opus-5-6 (ai) | Regulation of Fondo Est, arts. 3, 4.1 and 4.2, on the contribution in a month without pay. | corrected | A month of 2026 wholly in an unpaid leave charged the employer 10.00 EUR and the 10% of solidarity. Nothing is due: the regulation suspends the contribution. |
| 2026-12-24 | claude-opus-5-6 (ai) | The pay an unpaid absence divides, apart from the base of the overtime premiums. | corrected | Art. 70 (p. 58, page image) divides by 26 a pay of two items, the paga base conglobata and the increments. The quota of an absence took the base of the overtime premiums, the paga base alone: the increments are now in.<br>Level 3 with increments, one day in March 2026: 73.39 before, 77.59 now. |
| 2026-12-24 | claude-opus-5-6 (ai) | What QuAS charges in the year a quadro is enrolled: the regulations of 2026 and 2025 on the page images (art. 3 and the tables), the guide for the firms of November 2026 (pp. 13, 17, 19, 22), the FAQ of the fund and the article of the agreement. | corrected | The worker's yearly 56.00 is due whole in the year of the enrolment, not a twelfth a month: a quadro hired on 10 March 2026 bore 46.70 and bears 56.00, all in the payslip of March.<br>The employer's share follows the table of the regulation, by months left with the 15th as the last day: hired on 10 March 2026, 10 months, 325.00, charged in March; hired on 20 March, 9 months, 292.50, where the file charged 10.<br>A quadro enrolled in an earlier year is charged as before, a twelfth a month. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the first year in QuAS by a separate model, on the pages alone: regulations of 2026 and 2025 with the images of the tables, guide for the firms, FAQ and the article of the agreement. It saw neither our data nor our reading. | confirmed | MATCH: the worker's share of the first year is whole, 56.00, and the firm's is divided by the table: 10 months, 325.00, for 10 March, 9 for 20 March, 11 for 16 January, none from 16 December. It read the same rule in the regulation of 2025.<br>MATCH: nothing more and nothing back for who leaves in the year; part-timers, fixed terms and the trial period owe the same; a passage to quadro counts from its own day; the first employer of the year pays the year and a second one owes and withholds nothing.<br>MATCH: art. 30 (printed p. 43): no amount, silent on the first year; it joins QuAS 'come previsto dall'art. 2 del Regolamento della Cassa'.<br>NOT SETTLED for it: the payslip of the withholding. No text names it; it is sure only that the whole 56.00 is of the worker and that the firm pays it at once. The payslip of the enrolment stays a declared reading.<br>DIFFERENT, only on the cost of the firm: for a quadro enrolled in an earlier year whom a new firm hires on 15 June 2026 it prefers the whole 390.00 to the 228.00 of the table, on the words 'primo anno di iscrizione a QuAS', and calls the texts ambiguous. Kept on the table, as the guide counts every enrolment begun during the year (p. 19).<br>OPEN: a quadro of an earlier year who leaves in March still owes the fund the whole 56.00; no text says who bears the part not yet withheld. The run withholds a twelfth a month, as before. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 78 - 14^ mensilità, p. 60-61 (text layer). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 60-61 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months. |
| 2026-12-25 | claude-opus-5-6 (ai) | The 13th, the 14th and the paid permits in the periods without pay: arts. 56, 77, 78 and 79 (text of 19 July 2024, PDF pp. 49 and 60-61). | corrected | April 2026 without pay, level 4: 13th and 14th from 1,750.01 to 1,604.18; fifteen days paid keep the twelfth.<br>The same month gives no permit in place of 5.50 hours. The page does not name the parental leave: its month is kept, as the law says. |
| 2026-12-25 | gpt-6-sol (ai) | Arts. 56, 77, 78 and 79 (text of 19 July 2024, PDF pp. 49 and 60-61), on the text of the pages, without this file nor its answers. | flagged | Confirmed for the permits: eleven months for a month without pay and for a leave from the 1st to the 16th of April, twelve for a leave to the 15th and for a day.<br>OPEN: the 13th and the 14th. The reader prefers them whole unless the absence is one of the causes of the agreement, and then eleven twelfths for the month. The file takes every absence without pay as such a cause.<br>OPEN: the reader sees a second measure for the 13th and the 14th, less supported where a rule on the month is written: a share of the days, 1,150 of 1,200 for a leave from the 1st to the 15th of April and 1,196.67 for a day. The file counts by month, as the clauses of these texts on the fractions of the month say. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadro | € 2,486.48 | 2027-08-01 |
| `1` | Primo livello | € 2,372.62 | 2027-08-01 |
| `2` | Secondo livello | € 2,096.50 | 2027-08-01 |
| `3` | Terzo livello | € 2,004.71 | 2027-08-01 |
| `4` | Quarto livello | € 1,815.65 | 2027-08-01 |
| `5` | Quinto livello | € 1,737.47 | 2027-08-01 |
| `6S` | Sesto livello superiore | € 1,700.37 | 2027-08-01 |
| `6` | Sesto livello | € 1,659.53 | 2027-08-01 |
| `7` | Settimo livello | € 1,595.97 | 2027-08-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 13 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 30.45 |
| `1` | € 29.40 |
| `2` | € 27.30 |
| `3` | € 27.30 |
| `4` | € 26.25 |
| `5` | € 26.25 |
| `6S` | € 25.20 |
| `6` | € 25.20 |
| `7` | € 25.20 |

## Apprenticeship

**professionalizzante_meta** (type: `under_classification`)  
Destination levels: `5`, `4`  
under-level: `1`

**professionalizzante_2_sotto** (type: `under_classification`)  
Destination levels: `3`, `2`, `1`  
under-level: `2`

**professionalizzante_1_sotto** (type: `under_classification`)  
Destination levels: `3`, `2`, `1`  
under-level: `1`

**professionalizzante_0_sotto** (type: `under_classification`)  
Destination levels: `5`, `4`, `3`, `2`, `1`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "ortofrutticoli-agrumari/quas_contribution · contractual_funds · impact yes · resolved"
    QUADRI (art. 30): the quadri join QuAS 'come previsto dall'art. 2 del Regolamento della Cassa'; the contribution of the QuAS rules (370 + 56 in 2025, 390 + 56 from 2026) is parameters.health_funds quas.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: QuAS rules 2025 and 2026 read on 2026-11-15.

!!! note "ortofrutticoli-agrumari/apprenticeship_other_durations · base_salary · impact yes · resolved"
    APPRENTICESHIP DURATION: levels 5 and 4 are paid two levels below for the first half of the stated duration (6 months to 3 years) and one level below for the second half (Art. 42): Apprentice.programme_months.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved on 2026-11-28: track professionalizzante_meta pays the first and second half of Apprentice.programme_months.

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
| CCNL Ortofrutta e Agrumi (Import-Export) — tabella retributiva CNEL H341 (lavoro-economia.it) | tabella_retributiva | 2024-07-19 | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=72) |
| CCNL Ortofrutta ed Agrumi — tabella settembre 2024 con Contingenza=0 e EDR=0 (ilccnl.it) | tabella_retributiva | 2024-09-01 | [↗](https://ilccnl.it/contratto/ccnl/ortofrutticoli-ed-agrumari) |
| Kitech tabella retributiva CCNL Ortofrutta ed Agrumari — giugno 2026 | tabella_retributiva | 2026-06-01 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=72) |
| CCNL Ortofrutticolo — accordo di rinnovo 2024-2027 (Fisascat-CISL comunicato) | associazione | 2024-07-19 | [↗](https://www.fisascat.it/news/ccnl-ortofrutticolo) |
| Aziende ortofrutticole e agrumarie — siglato il rinnovo del CCNL (edotto.com) | associazione | 2024-07-19 | [↗](https://www.edotto.com/articolo/ortofrutticoli-agrumari-rinnovo-ccnl) |
| CCNL per i dipendenti da aziende ortofrutticole ed agrumarie, 1 gennaio 2024 - 31 dicembre 2027 (testo depositato al CNEL, codice H341, allegato 210360) | cnel | 2024-07-19 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/210360) |

??? note "Coverage notes"
    IND_FUN livello Q: 154,93 EUR per 14 mensilità (art. 30, testo CNEL H341 p. 31). La tabella dell'aggregatore (154,94, 300.000 lire) non coincide con il testo firmato.
    
    BASE SALARY: every base_salary period of the nine levels is verified against Allegato 1 of the FLAI text (p. 58, review 2026-10-17-ai-tables); no value is derived by the proportional rule any more (review of 2026-10-30).
    
    LEAVE (CCNL 2024-2027): ferie 26 working days on a week counted as six days (Art. 62, p. 74), twelfths per month of service at termination and an indemnity of a twenty-sixth of the monthly pay per day (Chiarimento a verbale, p. 75); 66 hours of permessi retribuiti a year, a twelfth per whole month of service (Art. 56, p. 68), not taken within the year paid 'con la retribuzione in atto al momento della scadenza' or taken by 30 June of the next year, as the employer states (EmployerProfile.permit_carryover); the hours left at termination are paid at the hourly quota on the same clause. The suppressed holidays of Art. 61 are not a bucket of hours: the day is paid if worked or falls on the weekly rest. Seasonal staff (Art. 72): see fixed_term_pay.
    
    SEASONAL STAFF (Art. 72, p. 81): the 'personale assunto con contratto a tempo determinato stagionale' (FixedTerm.naspi_exclusion seasonal, Employment.category stated) is paid the paga conglobata of the hours worked and an indemnity of 34,45% on it, overtime excluded, for the ferie (8,33), tredicesima (8,33), quattordicesima (8,33), festività (5,44), preavviso (0,85) and permessi (3,17); no leave accrues and no extra month is paid; the TFR is 7,40% of all the sums paid. Other fixed-term workers keep the ordinary rules.
    
    OVERTIME AND ORDINARY PREMIUMS (CCNL 2024-2027): overtime on the paga conglobata at 35% beyond the 40th weekly hour, 42% on holidays, 50% at night, 60% at night on holidays (Art. 50); night hours in normal shifts 15% (Art. 48); work on the Sunday rest day 30% premium alone (riposo settimanale); work on a holiday the hours with 30% (Art. 55, read for every worker: the sentence also names the seasonal treatment of Art. 72).
    
    HOLIDAY ON A SUNDAY (Art. 55 - Festivita; Art. 61): a listed holiday on a Sunday pays a further daily quota, 1/26 of the normal pay (paga conglobata and scatti, p. 81); 4 November, on the first Sunday of November, too.
    
    FUNDS: Fondo EST (art. 23) 10 EUR a month by the employer for the permanent workers and the fixed terms and seasonal workers of at least 5 months, 13 EUR from 1 May 2027; an employer that does not enrol pays the benefits itself (no element). Fon.Te. (art. 16) 1% by the employer and 1% by the enrolled worker of the TFR base. The Ente Bilaterale Ortofrutta contribution of art. 6 is suspended (nota a verbale).
    
    APPRENTICESHIP (CCNL 2024-2027, artt. 39-42, PDF pp. 27-29): the professionalizzante for levels 5, 4, 3, 2 and 1 (coordination duties excluded), 6 months to 3 years as the individual contract states (Allegato 8, p. 86). The apprentice 'può essere inquadrato fino a due livelli inferiori'; for level 5 'al sesto livello per la prima metà del periodo e al sesto super per la seconda metà', for level 4 'al sesto super per la prima metà [...] e al quinto per la seconda metà': track professionalizzante_meta, by the half of Apprentice.programme_months; for levels 3-1 the individual contract sets the level, tracks _2_sotto, _1_sotto, _0_sotto. The caller states the track (Apprentice.track). Seniority: the whole apprenticeship counts and the increments are paid 'nelle misure previste dal livello di appartenenza' (apprentice_level_amount).
    
    Salary model: conglobato. ilccnl.it Sept 2024 table shows Contingenza=0.00 e EDR=0.00 per tutti i livelli. Divisore orario 173 confermato da lavoro-economia.it c=72 (CNEL H341) quota diretta: 'L'importo della retribuzione oraria si ottiene dividendo l'importo della retribuzione mensile per il divisore convenzionale 173'. Verifica aritmetica su 4 livelli: 1 (2286.83/13.22=173), 2 (2020.70/11.68=173), 3 (1932.23/11.17=173), 6 (1599.53/9.25=173).
    
    Identità c=72 = CNEL H341 = Fruitimprese: tabella giugno 2026 su lavoro-economia.it c=72 forward-verified su 9 livelli con tranches Fruitimprese (65+20+20 EUR a livello 6, da edotto.com e fisascat.it) con match al centesimo. Un tavolo Confsal/Fesica non riprodurrebbe questa struttura. Stipendianti: Fruitimprese + FLAI-CGIL, FISASCAT-CISL, UILTUCS-UIL (da ilccnl.it e consulentidellavoro.fi.it).
    
    14 mensilità (tredicesima + quattordicesima): lavoro-economia.it c=72 quote 'I lavoratori hanno diritto alla corresponsione di 14 mensilità'. Quattordicesima corrisposta entro luglio (fisascat.it comunicato 2024).
    
    Scatti anzianità: 13 aumenti triennali, lavoro-economia.it c=72 quote 'i lavoratori hanno diritto a maturare 13 aumenti triennali'. Importi mensili da kitech.it CodiceCateg=72 (tabella giugno 2026): Q=30.45, 1=29.40, 2=27.30, 3=27.30, 4=26.25, 5=26.25, 6S=25.20, 6=25.20, 7=25.20.
    

## Raw data

The contract file this page is generated from: [`agreement/ortofrutticoli-agrumari.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/ortofrutticoli-agrumari.json).

## Usage example

```python
--8<-- "docs/examples/agreement/ortofrutticoli-agrumari/example.py"
```
