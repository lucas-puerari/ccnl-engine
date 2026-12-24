# CCNL per i lavoratori addetti alle industrie delle pelli e dei succedanei della pelle (Assopellettieri)

| | |
|---|---|
| **CNEL code** | `D111` |
| **Sector** | industria |
| **Family** | `pelli-calzature` |
| **Tax sector** | `industria` |
| **Last renewal** | 2023-12-22 |
| **Workers (est.)** | ~17k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Assopellettieri
    - Confindustria Moda
    - Filctem-Cgil
    - Femca-Cisl
    - Uiltec-Uil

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

2 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 50 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2023-12-22 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2025-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 28 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page). |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 72 (PDF p. 106) and art. 101 (PDF p. 137) of the testo definitivo of 22/12/2023, read on the page images. | corrected | Destination 2 takes the final level from the first period from 1 January 2024.<br>Level 1 has no minimo from 1/12/2024 in the signed table: the 1,345.76 and 1,379.86 of the file are unsourced and stay under the narrowed limitation. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-29 | claude-opus-5-5 (ai) | Arts. 79 (PDF p. 121), 87 (p. 126) and 95 (p. 132) of the testo sottoscritto of 22 December 2023, OCR. | corrected | Art. 79: operai, a fraction of at least two working weeks counts whole (12 days Monday to Saturday); art. 95: impiegati and quadri, at least two weeks. Recorded as accrual_rule_by_category[operaio] and accrual_rule. |
| 2026-12-04 | claude-opus-5-5 (ai) | Every rule cited from the CNEL PDF 2023/20098, which is a CCNL of UNIPEL, UNILAVORO PMI, FILP and Confsal Fisals, moved to the signed Assopellettieri text CNEL 2023/20201; values read against the scanned pages. | corrected | Minimi, scatti, 13 monthly pays and apprenticeship periods equal to the signed text.<br>Overtime 27/40/50/70% (was 25/50/60/70%) on the retribuzione normale di fatto over 173; ordinary night 30%, festivo 45%, night festivo 55% added (art. 38, p. 71, read on the page image).<br>Level 1 abolished from 1 January 2024 (art. 48, art. 102): the minimi of December 2024 and 2025 came from the 2023 ipotesi and are removed.<br>Unpaid absences deducted by the hours of the month (art. 46, coefficiente mobile), not 1/26.<br>Declared: fifth week of leave for impiegati and quadri only; ombrelli minimi not held.<br>Ombrelli minimi (art. 101 p. 137) added as the sub-sector 'ombrelli'. |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[2:sunday], bands[3:rest_day], bands[5:night_holiday_compensatory_rest], none.shift_work.<br>Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[4:night_holiday]: the bundle already has a night_holiday band; travel: kind delegated applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta basis from a pi proposal with its quote checked on the signed text. | corrected | The file had no travel allowance and no basis for its absence. |
| 2026-12-05 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-12-05 | claude-opus-5-5 (ai) | The leave of the operai (art. 78) and of the impiegati and quadri (art. 94) against the signed text. | corrected | Every worker took the fifth week after 96 months; only the impiegati and quadri do. |
| 2026-12-05 | claude-opus-5-5 (ai) | The level 1 minimo the signed table leaves blank from 1/12/2024, settled by the maintainer decision of 2026-12-05. | corrected | The level 1 takes the increases of the other levels. |
| 2026-12-13 | claude-opus-5-5 (ai) | The termination notice of artt. 81, 89 and 98, from a proposal by gpt-6-sol on the OCR of the signed definitive text. | corrected | The quotes of the proposal match the OCR of the signed text (sha256 recorded); the operai tables apply to both causes, the impiegati and intermedi tables to the dismissal only. |
| 2026-12-19 | claude-opus-5-5 (ai) | Previmoda and Sanimoda, arts. 105 and 106. | corrected | Neither fund was in the bundle. Art. 105: employer 2.30% from July 2025 plus 0.20% insurance on the ERN (read on the page image: 0,20%, not the 1,20% of the OCR), worker 1.50%. Art. 106: Sanimoda 15 euro from January 2024 plus 2 euro LTC from October 2023, employer only. |
| 2026-12-19 | claude-opus-5-5 (ai) | The clauses cited from 20098.pdf, a CCNL signed by UNILAVORO PMI, UNIPEL, FILP and CONFSAL, checked against the Assopellettieri definitive text of 22 December 2023. | corrected | The overtime divisor 173 and the premiums for Sunday, rest-day and night rest-day work (45%, 45%, 55%) are the same in arts. 38, 43 and 44 of the Assopellettieri text; only the citation changes.<br>The Assopellettieri text has no daily travel allowance (art. 50 refunds expenses) and no general shift premium (only Parte Sellerie art. 104, 1.05%): both capability bases become none_in_ccnl. |
| 2026-12-19 | claude-opus-5-5 (ai) | The Elemento di Garanzia Retributiva of art. 10 of the Assopellettieri definitive text. | corrected | Art. 10 sets an EGR of 230 euro, raised to 310 from 2024, paid in February for the year before, in twelfths and in proportion to the hours, to workers of firms without second-level bargaining who receive no other individual or collective treatment; the bundle had none. |
| 2026-12-19 | claude-opus-5-5 (ai) | Arts. 81, 89 and 98 of the official text of 22 December 2023 (PDF pp. 123-124, 128, 133-134, page images) and the ipotesi of 1 March 2021 (pp. 19-20), the notice. | corrected | Impiegati of levels 5, 4S and 4 beyond ten years had 3 months 15 days of notice; art. 98 says 2 months and a half.<br>Intermedi and impiegati had no resignation notice; the 2021 ipotesi halves the dismissal terms, kept by the worker-favourable reading although the 2023 text omits the sentence.<br>The operai bands of art. 81 match the text: 4, 5, 6 weeks for levels 4 and 4S, 2, 3, 4 for levels 2 and 3. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 31 of the definitive text of 22/12/2023 (PDF p. 55): the notice of a fixed-term worker who resigns before the term. | corrected | The engine refused the notice on a fixed-term contract; art. 31 applies the notice of arts. 81, 89 and 98 to an early resignation, one working week for the operai.<br>Art. 31 still reads 'confermato il preavviso di una settimana lavorativa come previsto dall'art. 81' while the 2023 art. 81 has tiered weeks: the one week, shorter for the worker who owes it, is taken. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 50 of the definitive text of 22 December 2023 (PDF pp. 83-84), checked against the 2017 renewal (p. 47): the trasferta. | corrected | The bundle had no trasferta: the hours of travel beyond the working hours now pay 100% of the hourly minimo. |
| 2026-12-19 | claude-opus-5-5 (ai) | Parte Sellerie art. 104 and Parte generale art. 76 of the definitive text of 22/12/2023 (PDF pp. 117-118, 151-152): the premium of squad work. | corrected | The 1.05% of the retribuzione di fatto on the hours of squad work of the saddlery was not modelled; now two supplement bands of the subsector sellerie.<br>Art. 76 extends the 1.05% to the discontinuous workers of every sector on rotating shifts over the 24 hours: two bands of the role discontinuo.<br>The 2021 text (art. 104, p. 87) has the same 1.05%. |
| 2026-12-22 | claude-opus-5-6 (ai) | Previmoda enrolment fee: the fund's nota informativa in force from 1 July 2026 (p. 8) against art. 105 of the CCNL (PDF pp. 154-155, page images). | corrected | The enrolment fee of Previmoda, 5 EUR of the employer and 5 of the worker, was not modelled; art. 105 is silent on it. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 106 point 1 (PDF p. 155, page image): the fixed terms Sanimoda covers. | corrected | A fixed term of exactly 12 months owes nothing: the contribution of art. 106 starts 'dal 13mo mese'. The start from the 13th month of a longer term stays unmodelled. |
| 2026-12-23 | claude-opus-5-6 (ai) | The note 'Mensilizzazione del salario', letters C, E and F, and art. 56 (PDF pp. 116 and 92-93, page images), on the daily quota of a sick or injured day. | confirmed | Letter F names sickness and injury: the quota of the hours of the month is confirmed for them and stated in the sickness rule. No amount changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | The minimo of level 1 from 1 December 2024, read on the image of the renewal signed on 26 May 2023 (PDF p. 12), and the blank cells of the definitive text (p. 137). | corrected | The review of 2026-12-05 wrote the two increases of level 1 in the note and not in the data, which stayed at 1,311.66: 1,345.76 from 1 December 2024 and 1,379.86 from 1 December 2025. |
| 2026-12-23 | claude-opus-5-6 (ai) | Search for the signed text of the renewal of 9 November 2026: the sites of Assopellettieri, Filctem, Femca and Uiltec, and the CNEL archive for D111. | corrected | No signed text found: the renewal is declared as awaited, no amount is written.<br>The minimi are those of December 2025 and are too low from December 2026. |
| 2026-12-23 | claude-opus-5-6 (ai) | The Sunday of a worker who rests on another day: the rate table of art. 38 (PDF p. 71) and arts. 43 and 44 (PDF p. 76), page images. | corrected | The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 50% by day, 70% at night.<br>The ordinary hours of that Sunday were paid a second time on top of the monthly pay: art. 43 gives 'oltre alla paga normale, la maggiorazione' and another day of rest, and the monthly pay is the 'paga normale' of a week worked. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 36 A (PDF p. 66): the hours of the full-time day, for an absence of less than a day. | corrected | The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `6` | Level 6 — top-level quadri and sector executives | € 2,412.21 | 2025-12-01 |
| `5` | Level 5 — white-collar employees with managerial functions and specialist technicians | € 2,185.24 | 2025-12-01 |
| `4S` | Level 4 Super — technicians and white-collar employees with advanced duties | € 2,047.33 | 2025-12-01 |
| `4` | Level 4 — highly specialised workers | € 2,000.26 | 2025-12-01 |
| `3` | Level 3 — specialist workers | € 1,911.70 | 2025-12-01 |
| `2` | Level 2 — skilled workers | € 1,814.00 | 2025-12-01 |
| `1` | Level 1 — general workers (classification removed from 31/12/2023; table pay retained as apprenticeship reference Art. 55) | € 1,379.86 | 2025-12-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 4 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 6.71 |
| `2` | € 7.41 |
| `3` | € 7.95 |
| `4` | € 8.39 |
| `4S` | € 8.91 |
| `5` | € 9.68 |
| `6` | € 11.88 |

## Apprenticeship

**dest_6** (type: `under_classification`)  
Destination levels: `6`

**dest_5** (type: `under_classification`)  
Destination levels: `5`

**dest_4S** (type: `under_classification`)  
Destination levels: `4S`

**dest_4** (type: `under_classification`)  
Destination levels: `4`

**dest_3** (type: `under_classification`)  
Destination levels: `3`

**dest_2** (type: `under_classification`)  
Destination levels: `2`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "pelli-cuoio-industria-assopellettieri/ombrelli_minimi · base_salary · impact yes · resolved"
    OMBRELLI (Art. 101, PDF p. 137): the ombrelli and ombrelloni sector has its own minimi, base_salary_by_subsector 'ombrelli' (EmployerProfile.subsector); the table has no level 4S, which keeps the pelletteria minimo.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: ombrelli table as a sub-sector (review of 2026-12-04).

!!! warning "pelli-cuoio-industria-assopellettieri/renewal_2026_2029 · base_salary · impact yes · awaiting_publication"
    RENEWAL 2026-2029: Assopellettieri, Filctem, Femca and Uiltec signed an ipotesi on 9 November 2026, 1 April 2026 to 31 March 2029, which raises the minimi in three steps, the first in December 2026 (joint press release of the three unions, 10 November 2026, https://uiltec.it/wp-content/uploads/2026/11/com-st-ccnl-pelli-10_11_2026.pdf, sha256 7d18beb3629277dec5fcab02ef99d51174de403231ac42793522535808c83338). The signed text was not published when this ruleset was checked (23 December 2026): the CNEL archive for D111 stops at the CCNL of 26 May 2023, and the pages of the parties hold no copy. The minimi here are those of December 2025, so a pay from December 2026 is too low. Other clauses (leave, permits, time bank, welfare, funds) change too and are not modelled.

    **Applies when:** `base_salary` applies; from 2026-12-01.

    **Remediation:** Read the signed ipotesi of 9 November 2026 when the parties or the CNEL publish it: minimi of pelletteria and ombrelli from December 2026, then every other clause it changes, with page and hash.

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
| CCNL pelli e succedanei, ombrelli e ombrelloni (Assopellettieri, Filctem, Femca, Uiltec), testo definitivo 22/12/2023 | cnel | 2023-12-22 | [↗](https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2023//20201.pdf) |

??? note "Coverage notes"
    SALARY MODEL: conglobato (table pay inclusive of base pay, former contingenza, E.d.r.). Art. 32 CCNL (CNEL PDF): 'Sono conglobati in un unica voce denominata Retribuzione tabellare i seguenti istituti: paga base, ex indennita di contingenza, E.d.r.' PELLETTERIA table with 7 levels and 4 tranches (Apr 2023, Dec 2023, Dec 2024, Dec 2025) from primary source CNEL PDF Art. 32.
    
    HOURLY DIVISOR 173: Art. 35 CCNL (CNEL PDF): 'La retribuzione e oraria e si ottiene dividendo la retribuzione mensile per 173'.
    
    ADDITIONAL MONTHS 13: tredicesima (thirteenth month). Source: ANCL summary CCNL D111.
    
    SENIORITY INCREMENTS: Art. 54 CCNL (CNEL PDF). 'quattro aumenti biennali periodici di anzianita' — 24-month cadence, maximum 4. Per-level amounts from Art. 54 CNEL PDF table.
    
    APPRENTICESHIP: Art. 55 CCNL (CNEL PDF). Under-classification model, maximum duration 36 months. Six distinct tracks (one per destination level) with specific pay progression for each level, as per Art. 55 table. Special note for level 2: 'Gli apprendisti con destinazione finale al secondo saranno inquadrati al livello di destinazione finale con decorrenza dall'inizio del secondo periodo di apprendistato' (from month 11 onwards at level 2).
    
    INPS: industry sector rates from 2026-industria.json (existing file reused). Employee 9.19% up to 15 employees, 9.49% above; employer (operai): <=15 employees 30.68%, 16-50 employees 31.28%, >50 employees 31.58% (impiegati and quadri 28.46%, 29.06%, 29.36%). (review of 2026-10-30)
    
    LEVEL 6Q: not present in the CCNL table of the CNEL PDF (August 2023). Excluded from the model.
    
    APPRENTICE SENIORITY (Art. 72 E, PDF p. 106, CNEL archive https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2023//20201.pdf, sha256 f81f9d1fb9118271af0d597ec48802c931af6f063e8ae16c89f90fe1cc4ca954, scanned page): 'L'intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell'anzianità aziendale, anche ai fini degli aumenti periodici di anzianità: tali aumenti saranno corrisposti nelle misure previste dal livello di appartenenza': seniority_increments.apprentice_level_amount.
    
    TERMINATION NOTICE (artt. 81, 89, 98 of the CCNL of 26 May 2023, definitive text 22 December 2023): operai of levels 4 and 4S 4, 5, 6 weeks, of levels 2 and 3 2, 3, 4 weeks, up to 5, 10, over 10 years of service, from any day, for dismissal and resignation; intermedi (role 'intermedio') of levels 5, 4S, 4 one month and a half, 2, 2 and a half; impiegati of level 6 (and quadri) 2, 3, 4 months, of levels 5, 4S, 4 one month and a half, 2, 3 and a half, of levels 3 and 2 1, 1 and a half, 2, from the middle or the end of the month, dismissal only: their resignation is not stated.
    
    LEVEL 1 (testo definitivo 22/12/2023, CNEL 20201, https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2023//20201.pdf, sha256 f81f9d1fb9118271af0d597ec48802c931af6f063e8ae16c89f90fe1cc4ca954): level 1 is no longer a classification level for permanent workers (art. 102), but art. 72 (PDF p. 106) keeps 'due livelli sotto quello di destinazione finale' in the first period, so an apprentice destined to the 3rd starts at level 1; apprentices destined to the 2nd 'dal 01 gennaio 2024 saranno inquadrati al livello di destinazione finale sin dal primo periodo' (modelled). The pelletteria table (art. 101, PDF p. 137) gives level 1 only up to 1,311.66 from 1/12/2023 and leaves the columns from 1/12/2024 and 1/12/2025 blank: the 1,345.76 and 1,379.86 of the renewal signed on 26 May 2023 are not in this text, and pay the first period of an apprentice destined to the 3rd. The level 1 follows the increases of the other levels (+34.10 a tranche): 1,345.76 from 1/12/2024 and 1,379.86 from 1/12/2025 (maintainer decision of 2026-12-05). Source of both amounts: the renewal signed on 26 May 2023 (CNEL 20042, PDF p. 12).
    
    LEAVE BY CATEGORY (Art. 78 c. 1, PDF p. 120; Art. 94 c. 1, PDF p. 130): the operai have four weeks a year; the impiegati and quadri four weeks up to eight years of service and five weeks beyond. Modelled: the operai keep 20 days (leave_rules), the impiegati and quadri take 25 after 96 months (leave_rules_by_category).
    

## Raw data

The contract file this page is generated from: [`agreement/pelli-cuoio-industria-assopellettieri.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/pelli-cuoio-industria-assopellettieri.json).

## Usage example

```python
--8<-- "docs/examples/agreement/pelli-cuoio-industria-assopellettieri/example.py"
```
