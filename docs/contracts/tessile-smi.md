# CCNL per i lavoratori dell'industria tessile, abbigliamento, moda (SMI)

| | |
|---|---|
| **CNEL code** | `D014` |
| **Sector** | industria |
| **Family** | `tessile-moda` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-11-11 |
| **Workers (est.)** | ~160k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - SMI
    - FILCTEM-CGIL
    - FEMCA-CISL
    - UILTEC-UIL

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
| **Rule provenance** | 65 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-11-11 |
| **Last review** | 2026-12-28 |
| **Latest salary tranche** | 2027-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 1 values found verbatim on the cited pages and marked verified; 40 left as they were (derived or not on a text page). |
| 2026-11-07 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 40 values read identically by both readings and equal to the file. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.maternity.<br>Added work_rules.insured_absence.injury. |
| 2026-11-08 | gpt-6-sol (ai) | Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image. | corrected | The injury rule had no top-up of the INAIL indemnity; added: {"integration_rate": "1", "net_basis": true} |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the source. | corrected | Added the comporto window of the CCNL; the pay bands across episodes stay under the engine limitation sickness_cumulation_window. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Arts. 36, 38, 39, 44-45, 48, 93, 100 and 109 of the testo coordinato of 31 January 2022 (CNEL 187819) by sha256; the renewal of 11 November 2024 leaves them in force until its new chapters of 2028. | corrected | Replaced the unsourced overtime rates (25/50/50%) with art. 36 (35/45/56/61/66%); added the art. 38 and 39 supplements, the trasferta refund and the ratei rule. |
| 2026-12-10 | claude-opus-5-5 (ai) | The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text. | corrected | Art. 36 (p. 56): 'prime 5 ore settimanali 35%, per ore successive 45%' on the 40-hour week of art. 30 ("L'orario di lavoro normalmente è di 40 ore settimanali"). OT_DIURNO_EXTRA had threshold 5 (overtime hours) where the engine reads total weekly hours: with weekly_hours_before stated it paid 45% from the first overtime hour. Now 45. |
| 2026-12-10 | claude-opus-5-5 (ai) | Wording of the sickness records against the current model, with the comporto window and the pay-band wording checked on the texts. | confirmed | The finding of the review 2026-11-15-ai-tessile-smi-comporto-window says the pay bands across episodes 'stay under the engine limitation sickness_cumulation_window'. That limitation is resolved and no longer names this bundle: the comporto is summed over 909 days (sickness_rules.comporto_windows, 394 days; renewal of 11 November 2024, PDF p. 19, read by OCR: 'riferimento ai 909 giorni di calendario immediatamente precedenti. Il periodo di conservazione del posto di 13 mesi è pari a 394 giorni di calendario') and the pay bands count by illness as the text says ('corresponsione dell’intera retribuzione per i primi 4 mesi di ogni malattia', art. 101 of the testo definitivo 2022, PDF p. 102, sha256 77c269b3; coverage note COMPORTO OF SEVERAL ILLNESSES). The dated review is left as written; this record supersedes its wording. No value changed. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 62 B and D of the renewal of 11 November 2024 (PDF pp. 18-20), the sick pay from 1 January 2025. | corrected | The bundle paid 60% of the carenza and 75% of the INPS days to day 180: from 2025 the carenza is 100%, or 66%/50% for the second and later short events of the year, and the operai get the whole net pay to day 180 and 50% to the comporto.<br>Impiegati had the operai rules: four months of each illness in full, then half.<br>The 456 days of a worker with a disability added. |
| 2026-12-22 | claude-opus-5-6 (ai) | The notice of the renewal of 11 November 2024 (PDF pp. 10, 14, 19, 34-35, on the page image) and, for the levels and the apprentices, arts. 31 B and 52 of the text of 2022 (PDF pp. 47, 70). | corrected | The renewal replaces the three articles of 2022 (operai one or two working weeks, intermedi and impiegati in months from the middle or end of the month) with one table by level and service from 1 January 2025: the 2022 terms are not in force and are not encoded.<br>The renewal strikes out the operai exception of art. 29: the early resignation of any fixed-term worker is at half. |
| 2026-12-22 | claude-opus-5-6 (ai) | Previmoda: the renewal of 11 November 2024 (pp. 25-26, page images) and Allegati H and L of the 2022 text (PDF pp. 218-221), with the enrolment fee of the fund's nota informativa in force from 1 July 2026 (p. 8). | corrected | The fund was not modelled: employer 2.24% and 2.54% from July 2026, insurance included, worker 1.50% of the ERN, and the one-off fee of 5 EUR each. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 45 and 81 of the CCNL of 2022 (PDF pp. 67 and 90, page image of p. 67) and p. 27 of the renewal of 11 November 2024 (page image), on the deduction of an unpaid absence; Arts. 61 and 101 (PDF pp. 77 and 102, page images) and art. 94 (PDF p. 98, text of the deposited PDF), on the daily quota of a sick or injured day. | corrected | The file held 1/26 without a source and no clause of the CCNL states it: an unpaid absence was refused.<br>Art. 45 divides the monthly pay by the working hours of the month, weekday holidays included.<br>The sickness and injury clauses state no daily quota: the sick day keeps 1/26, declared, so the amounts of sickness and injury stay as they were.<br>Art. 61 tops the INAIL indemnity up to the whole net pay from the first day, whatever the quota. |
| 2026-12-23 | claude-opus-5-6 (ai) | The Sunday of a worker who rests on another day: arts. 36 (PDF p. 56) and 39 (PDF pp. 58-59), page images. | corrected | The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 61% by day, 66% at night. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 33 (PDF p. 50): the hours of the full-time day, for an absence of less than a day. | corrected | The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused. |
| 2026-12-24 | claude-opus-5-6 (ai) | How long the maternity top-up lasts: arts. 95, 102 and 112 (PDF pp. 99, 103, 108); renewal of 11 November 2024 (PDF p. 34). | corrected | The clause says five months and the file counted 150 days: the top-up ended up to three days early.<br>The renewal of 2024 repeats the five months. Its nota a verbale n. 1 leaves the INPS quotas of the thirteenth out of the top-up: not modelled, said in the note. |
| 2026-12-24 | claude-opus-5-6 (ai) | The quotas of the thirteenth in the INPS maternity indemnity: nota a verbale n. 1 of arts. 95, 102 and 112 (PDF pp. 99, 103, 108), art. 93 (PDF p. 97); renewal of 11 November 2024 (PDF pp. 33-34, page images). | corrected | The whole INPS indemnity was set against the top-up, the quota of the thirteenth included: the note leaves the quota out of the top-up. It is withheld from the thirteenth, so it is not paid twice.<br>The text of 2022 has the same note: the rule is not new in the renewal of 2024. |
| 2026-12-24 | claude-opus-5-6 (ai) | The nota a verbale on the quotas of the thirteenth in the INPS sickness indemnity, read on the images of PDF p. 99 of the text of 2022 and p. 21 of the renewal of 2024. | corrected | The whole INPS indemnity was set against the net pay, its quota of the thirteenth included: the top-up was too low, and the thirteenth was paid whole beside that quota.<br>It moves an operaio with the pay of the month before the illness stated (SicknessEpisode.inps_base): without it the indemnity is of the daily pay alone and holds no quota. INPS pays the impiegati nothing. |
| 2026-12-28 | gpt-6-sol (ai) | Checked 14:13:04 CET. Art. 33 normal 40-hour week and art. 73 disciplinary fine, signed 2022 PDF pp. 50 and 85. | corrected | A EUR 100 fine previously withheld EUR 42.85 net; the two-hour ERN cap at level 3 is EUR 21.42, a EUR 21.43 overcharge. The 40-hour week is stated explicitly. |
| 2026-12-28 | gpt-6-sol (ai) | Checked 14:13:05 CET. Art. 92 four weeks of ferie and art. 46 biennial increments, signed 2022 pp. 96-97 and 67; unpaid child illness renewal p. 16. | flagged | A full month now credits 20/12 days of ferie; a one-day absence in March deducts EUR 84.24. The 14-day partial-month threshold is not expressible by half_or_more (15 days), so annual_leave_operai_accrual remains open. The ten-day annual cap on child illness is not enforced. |
| 2026-12-28 | gpt-6-sol (ai) | Checked 14:25:25 CET. Art. 92 termination exception, 2022 PDF pp. 96-97; monthly pay over 173 under art. 45 p. 67. | corrected | A full month of unused ferie at level 3 pays EUR 142.83 at the end. The five-day divisor 21.625 does not describe the six-by-six schedule; that remains open. |
| 2026-12-28 | gpt-6-sol (ai) | Checked 14:34:52 CET. 2022 PDF pp. 1-40; cross-checked the January guarantee against renewal PDF p. 4. | flagged | 2022 sets EUR 300; renewal raises the guarantee to EUR 350 from January 2026. EUR 350 remains missing. Audit also finds missing union leave on pp. 20-26; no source is treated as an instruction. |
| 2026-12-28 | gpt-6-sol (ai) | Checked 14:43:10 CET. 2022 PDF arts. 91, 93, 107, 109, pp. 95, 97, 105, 107; December 2026 minimum from renewal PDF p. 37. | confirmed | Full-year December 2026 extra month is EUR 1853.17 for operai and impiegati; 1 November Sunday at level 3 adds EUR 71.28. Intermediate-category cases remain open. |
| 2026-12-28 | gpt-6-sol (ai) | Checked 14:44:28 CET. 2022 PDF p. 44 art. 30: probation exit for employer and worker. | confirmed | Art. 30: "Durante il periodo di prova la risoluzione del rapporto di lavoro potrà essere richiesta, da ciascuna delle due parti, in qualsiasi momento, senza preavviso nè indennità sostitutiva." Both sides owe EUR 0 in lieu at level 3 on 10 March 2026. |
| 2026-12-28 | gpt-6-sol (ai) | Checked 14:45:56 CET. 2022 PDF pp. 41-80 page-by-page against the census; inspected art. 64 canteen rate. | flagged | Art. 64 p. 80: "L’indennità stessa verrà corrisposta ai lavoratori, nella misura mensile di 0,34 Euro". The EUR 0.34 monthly substitution remains absent; this audit does not claim computation. Other open rows are named per page in audit.md. |
| 2026-12-28 | gpt-6-sol (ai) | Checked 14:53:11 CET. 2022 PDF p. 102 art. 100; full-year December 2026 minimum from renewal PDF p. 37. | confirmed | Art. 100: "In occasione della ricorrenza natalizia verrà corrisposta all’intermedio una mensilità di retribuzione." Role-specific full-year extra month is EUR 1853.17 at level 3. No separate legal intermedio category exists in engine; other category-specific effects not asserted. |
| 2026-12-28 | gpt-6-sol (ai) | 15:01 CET. Compared signed 2022 arts. 36, 38 and 39, pp. 56, 58-59 with four March 2026 premium runs and the renewal level 3 minimum on p. 37. | confirmed | Art. 36: "lavoro straordinario festivo notturno" is 66%; two hours cost EUR 35.56 at level 3.<br>Art. 39: "lavoro domenicale e festivo notturno" is 54%; two hours cost EUR 32.99. Daytime Sunday at 38% costs EUR 8.14 for two hours.<br>Art. 38: "maggiorazione pari all’1,38%" gives EUR 1.18 for eight hours. |
| 2026-12-28 | gpt-6-sol (ai) | 15:01 CET. Compared signed 2022 art. 61, p. 77 with first-day waiting pay, INAIL indemnity and positive net top-up in March 2026. | confirmed | Art. 61: "a partire dal primo giorno di assenza e fino a guarigione clinica ... fino a raggiungere il 100% della retribuzione netta"; three days pay EUR 213.83; INAIL pays EUR 278.51 and employer makes a positive net top-up. |
| 2026-12-28 | gpt-6-sol (ai) | 15:04 CET. Checked the three-day sanction and the monthly deduction against signed 2022 arts. 73 and 45, pp. 85 and 67, and the level 3 renewal p. 37. | flagged | Art. 73: "la sospensione dal lavoro per un massimo di tre giorni". For three caller-stated days, art. 45 monthly hours give EUR 252.71; the engine does not enforce the three-day ceiling.<br>The previously verified two-hour fine test remains unchanged; its remediation no longer says suspension has no scenario. |
| 2026-12-28 | gpt-6-sol (ai) | 15:06 CET. Page audit 2022 pp. 81-120 revealed the training-pool omission; checked the new census row and exact signed limits on pp. 80-81. | flagged | Art. 65: "I permessi retribuiti potranno essere richiesti per un massimo di 150 ore pro-capite ogni anno." The employer pool is six hours per employee a year. No rule enforces either pool; census remains absent. |
| 2026-12-28 | gpt-6-sol (ai) | 15:24 CET, compared signed text with part-time calculation and census scenarios. | confirmed | 2022 PDF p. 61 sets supplementary at 24% and elastic placement at 15%; renewal p. 13 keeps placement at 15% and increases added elastic hours to 24%. |
| 2026-12-28 | gpt-6-sol (ai) | 15:24 CET, compared signed text with ERN calculation and census scenarios. | confirmed | Renewal PDF p. 37 prints the ten 2026 and 2027 ERN entries; all agree with the signed table. |
| 2026-12-28 | gpt-6-sol (ai) | 15:24 CET, compared signed text with ferie calculation and census scenarios. | flagged | 2022 PDF pp. 96-97 pays 20/12 days for one whole month on exit; the 14-day boundary remains open. |
| 2026-12-28 | gpt-6-sol (ai) | 15:26 CET, compared art. 45 hourly deduction with March scheduled hours; added an hourly scenario beside the daily ones. | confirmed | 2022 PDF p. 67: "retribuzione mensile / ore lavorative del mese". For March 2026: 1853.17 / 176 x 2 = EUR 21.06. |
| 2026-12-28 | gpt-6-sol (ai) | 15:27 CET, compared page-by-page 2022 PDF pp. 121-160 role-specific pay with census gaps. | flagged | Clothing utility/roving role adds 10.22% ERN on pp. 121, 123; hunting goods first-year table-note pay on p. 144 is not implemented.<br>Boiler pressurising and shutdown count as work on p. 151; inkjet operator training lasts 3 to 12 months on p. 156. None is automatically classified or paid. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `8` | Grade 8 — department head/supervisor with managerial functions | € 2,518.68 | 2027-01-01 |
| `7` | Grade 7 — managers with managerial responsibility | € 2,376.10 | 2027-01-01 |
| `6` | Grade 6 — managers and technicians with area responsibility | € 2,229.13 | 2027-01-01 |
| `5` | Grade 5 — junior managers and specialist technicians | € 2,088.36 | 2027-01-01 |
| `4` | Grade 4 — highly specialist workers and skilled clerical employees | € 1,986.95 | 2027-01-01 |
| `3S` | Grade 3 super — specialist workers with autonomy and executive clerical employees | € 1,941.98 | 2027-01-01 |
| `3` | Grade 3 — specialist workers and routine clerical employees | € 1,899.25 | 2027-01-01 |
| `2S` | Grade 2 super — qualified workers with executive autonomy | € 1,843.81 | 2027-01-01 |
| `2` | Grade 2 — basic qualified workers | € 1,803.70 | 2027-01-01 |
| `1` | Grade 1 — elementary operations requiring no prior experience | € 1,560.00 | 2027-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 4 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 6.71 |
| `2` | € 7.23 |
| `2S` | € 7.23 |
| `3` | € 7.75 |
| `3S` | € 7.75 |
| `4` | € 8.26 |
| `5` | € 9.81 |
| `6` | € 10.33 |
| `7` | € 11.88 |
| `8` | € 12.91 |

## Apprenticeship

**prof_L6_L8** (type: `under_classification`)  
Destination levels: `6`, `7`, `8`

**prof_L5** (type: `under_classification`)  
Destination levels: `5`

**prof_L4** (type: `under_classification`)  
Destination levels: `4`

**prof_L3S** (type: `under_classification`)  
Destination levels: `3S`

**prof_L3** (type: `under_classification`)  
Destination levels: `3`

**prof_L2S** (type: `under_classification`)  
Destination levels: `2S`

**prof_L2** (type: `under_classification`)  
Destination levels: `2`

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
| https://www.sistemamodaitalia.com/ | altro | 2024-11-11 | [↗](https://www.sistemamodaitalia.com/) |
| https://www.lexplain.it/tabelle-retributive-ccnl-tessile-abbigliamento-smi/ | tabella_retributiva | — | [↗](https://www.lexplain.it/tabelle-retributive-ccnl-tessile-abbigliamento-smi/) |
| https://www.kitech.it/tabelle-retributive-tessile-abbigliamento | tabella_retributiva | — | [↗](https://www.kitech.it/tabelle-retributive-tessile-abbigliamento) |

??? note "Coverage notes"
    DECEMBER 2024 TRANCHE (renewal of 11 November 2024, Tabella E.R.N. p. 37): the ERN of each level from December 2024 is read off the table (level 1 1.379,36, not the 1401.94 the parameters gave).
    
    Level 8 function allowance: the total ERN published on lexplain.it (2,316.33) includes the function allowance (EUR 51.65). base_salary = ERN - 51.65 = 2,264.68 (pre-Dec 2024) and 2,457.72 (Jan 2026). Source kitech.it reports minimum and total separately for Level 8. Verification: combined increase (Dec2024+Jan2026) at Level 8 = EUR 193.04, expected proportional = 126.74% × 152.24 = EUR 193.12 (delta < 0.1 EUR). Interpretation confirmed.
    
    VV.PP. (Travelling and Area Salespeople): not modelled. Special category with their own rates (1st cat.: 1,932.91/1,932.91 pre-Dec 2024; 2nd cat.: 1,823.07); excluded due to complexity.
    
    Seniority increments (Art. 46 CCNL): amounts confirmed via ilccnl.it (updated 2024-11-12, day after renewal signing), which lists per-level hourly increment in the salary table: L1=6.71, L2=7.23, L2S=7.23, L3=7.75 EUR — matching lexplain.it values exactly. L4-L8 values (8.26, 9.81, 10.33, 11.88, 12.91 EUR) from lexplain.it Art. 46 table (published 2024-08-26), consistent with the confirmed lower-level pattern. November 2024 renewal announcements do not mention changes to scatti amounts; Art. 46 specifies a fixed amount "non rinnovato in aumento" per renewal. Verified 2026-09-09.
    
    Source for pre-Dec 2024 tables: lexplain.it, retrieved September 2026. Source for Jan 2026 tables: kitech.it, retrieved September 2026. Source for TEM and effective dates: SMI press release (sistemamodaitalia.com), November 2024.
    
    APPRENTICESHIP: sotto-inquadramento. Group A (L4-L8) 36m total: 0-15m = 2 full levels below dest, 15-30m = 1 full level below, 30-36m+ = dest. Note: 'full level' skips S-variants, so levels_below in order arithmetic: L6-L8 → 2/1, L5 → 3/1, L4 → 4/2. Group B (L3/3S) 36m: 0-12m at L1, 12-30m at L2, 30m+ at dest. Group B (L2/2S) 36m: 0-12m at L1, then dest. L1 excluded as destination. Source: CCNL SMI (CNEL D014) + Gruppo24ORE scheda Oct 2023 + MySolution sintesi 2017. SIMPLIFICATION: MySolution notes 3S second period uses L2 pay (not L3).
    
    JANUARY 2027 TRANCHE: +60.96 at L8 basis, proportional to parametri. Values from rinnovo 11/11/2024 (Chapter VI column 'da gennaio 2027'). Source: studiobergonzini.it ipotesi 11/11/2024 PDF.
    
    APPRENTICE SENIORITY (Art. 31 B, p. 47 of the CCNL testo definitivo 2022, CNEL deposit 187819, https://azstcnesa0002prodwe001.blob.core.windows.net/archivio-contratti/archivio%2F2022%2Ff3495dfe-2d54-44fa-8603-be436ddfe900%2F20308.pdf, sha256 77c269b3fa0d3d87efeb86e44ecd7b344f55cb3d125205d283e6ac58b97fb2b1): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità aziendale, anche ai fini degli aumenti periodici di anzianità; tali aumenti saranno corrisposti nelle misure previste dal livello di appartenenza': seniority_increments.apprentice_level_amount.
    
    COMPORTO OF SEVERAL ILLNESSES (Malattia - conservazione del posto, PDF p. 18, https://www.filctemcgil.it/images/download/CONTRATTI/tessile_abbigliamento/241111-TESSILE_RINNOVO%20CCNL2024-2027.pdf, sha256 58c099d2ebc5e86dfc136be93593d792a104c94458a96b5b2c66c93b9d78e8e3): 'il periodo di conservazione del posto si considera nell'ambito di un periodo mobile da determinare con riferimento ai 909 giorni di calendario immediatamente precedenti. Il periodo di conservazione del posto di 13 mesi è pari a 394 giorni di calendario.' Modelled as sickness_rules.comporto_windows: 394 days within 909 days before the day. The pay bands count by illness ('per i primi quattro mesi di ogni malattia'); those of the quadri are not stated.
    
    TERMINATION NOTICE, special cases not read: the month of the assistants of cotton spinning (coadiutori di assistenti di filatura, Capitolo VIII, p. 171 of the text of 2022), the terms of the travelling salespeople (Allegato, art. 16, p. 207), and the ferie and the marriage leave a notice may not overlap (renewal of 2024, p. 35).
    
    OPEN PAY GAP. Art. 12 F of the signed 2022 CCNL, PDF p. 17: 'Tale importo annuo, pari a 300 euro lordi, uguale per tutti i lavoratori, sarà erogato con la retribuzione dei mesi di gennaio di ogni anno'. Renewal signed 11 November 2024, PDF p. 4: 'Con decorrenza dal 1° gennaio 2025 l'importo dell’E.G.R. è elevato a 350,00 euro lordi annui, con corresponsione da gennaio 2026.' The January 2026 amount is EUR 350, NOT EUR 300; neither is computed yet. Sources: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/187819 sha256 77c269b3fa0d3d87efeb86e44ecd7b344f55cb3d125205d283e6ac58b97fb2b1; https://www.filctemcgil.it/images/download/CONTRATTI/tessile_abbigliamento/241111-TESSILE_RINNOVO%20CCNL2024-2027.pdf sha256 58c099d2ebc5e86dfc136be93593d792a104c94458a96b5b2c66c93b9d78e8e3.
    
    OPEN PAY GAP. Signed 2022 art. 64, PDF p. 80: "L’indennità stessa verrà corrisposta ai lavoratori, nella misura mensile di 0,34 Euro ferme restando le misure più elevate che fossero in atto aziendalmente o territorialmente per le aziende della categoria." EUR 0.34 per month with no canteen or unable to use it for service reasons is not computed. Higher local rates not read. Source: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/187819 sha256 77c269b3fa0d3d87efeb86e44ecd7b344f55cb3d125205d283e6ac58b97fb2b1.
    
    Signed 2022 art. 73, PDF p. 85: "oppure, nei casi di maggiore gravità o di recidiva, la sospensione dal lavoro per un massimo di tre giorni." The existing absence deduction deducts a caller-stated three-day suspension, EUR 252.71 at level 3 in March 2026, using art. 45 monthly working hours. No engine cap rejects four or more caller-stated days; this remains OPEN. Source: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/187819 sha256 77c269b3fa0d3d87efeb86e44ecd7b344f55cb3d125205d283e6ac58b97fb2b1. Transformation: withhold 24 of the 176 working hours of March, only when the caller identifies the sanction.
    
    OPEN PAY GAP. Signed 2022 art. 65, PDF p. 81: "I permessi retribuiti potranno essere richiesti per un massimo di 150 ore pro-capite ogni anno." Signed p. 80: "Il monte ore complessivo a disposizione dei lavoratori sarà determinato all’inizio di ogni anno moltiplicando 6 ore per il numero di dipendenti occupati nell’azienda". Source: https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/187819 sha256 77c269b3fa0d3d87efeb86e44ecd7b344f55cb3d125205d283e6ac58b97fb2b1. Transformation: paid absence at the ordinary monthly hour, limited by both the annual per-person and employer-wide pools. No agreement-specific budget or paid-training rule is implemented yet.
    

## Raw data

The contract file this page is generated from: [`agreement/tessile-smi.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/tessile-smi.json).

## Usage example

```python
--8<-- "docs/examples/agreement/tessile-smi/example.py"
```
