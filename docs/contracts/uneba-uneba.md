# CCNL Istituzioni Socio-Assistenziali — UNEBA

| | |
|---|---|
| **CNEL code** | `T141` |
| **Sector** | servizi socio-assistenziali |
| **Family** | `socio-sanitario` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2025-01-24 |
| **Workers (est.)** | ~130k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - UNEBA
    - FP-CGIL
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

0 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 71 verified / 1 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-01-24 |
| **Last review** | 2026-12-27 |
| **Latest salary tranche** | 2026-03-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 44 - Tredicesima mensilità (p. 44): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell’anno la lavoratrice ed il lavoratore avranno diritto a tanti dodicesimi dell’ammontare della 13° mensilità per quanti sono i mesi di servizio prestato. Le frazioni di mese pari o superiori ai 15 giorni saranno considerate come mese intero.". Match: at_least 15. |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 34 values read identically by both readings and equal to the file. |
| 2026-11-15 | claude-opus-5-5 (ai) | Art. 22 apprenticeship pay of the CCNL UNEBA 2023-2025 (PDF p. 32), text layer; the 2025 accordo (OCR, 30 pages) does not touch it. | corrected | The apprentice bands are 85% and 90% split at half of the duration, not 90/95/100% in three thirds: apprentices were overpaid. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night_shift], bands[1:night], bands[2:sunday], bands[3:holiday_compensatory_rest], bands[5:night_holiday_compensatory_rest].<br>Left out: bands[4:holiday]: quote quote_not_in_file; travel: kind share applied by hand. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 73 notice, the dismissal supplement for levels 4–6 and first-or-sixteenth start; checked the later signed renewal for changes. | confirmed | The later signed 2025 renewal cited in the agreement does not replace art. 73. The older source includes the former seventh level although it is not present in the current agreement level list; the notice table retains the source's row without inventing pay for that level. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 52, PDF p. 59 and 60 (page images). | confirmed | The four rates match the text; they were cited without a page or a quote.<br>Not modelled: the overtime put in the Banca ore, whose premiums are those of art. 53, and the hours of a worked holiday without the rest (art. 54). |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 69, PDF pp. 75-76, on the page images: the sickness pay. | corrected | The file paid 100% from the first day; the text gives 90% to the 17th day and 100% from the 18th. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 69, Malattia ed infortunio (printed pp. 74-75), PDF pp. 75-76, on the page images: the pay of a work injury. | corrected | Art. 69 pays a work injury 90% and then 100% of the pay to the 180th day and has 80% of the INAIL indemnity advanced: neither was in the file, and a work injury was paid the measures of the law alone. |
| 2026-12-24 | claude-opus-5-6 (ai) | The working week and the hourly divisor, PDF pages 52 and 57, on the page images. | corrected | The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 38 hours. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 46 - Quattordicesima mensilità, p. 55-56 (text layer). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 55-56 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months. |
| 2026-12-27 | claude-opus-5-6 (ai) | Pay clauses on the text layer of the signed text: art. 22 (pp. 34-39) and All. 4 (pp. 102-118), art. 23 (p. 41), art. 37 (pp. 47-49), arts. 42 and 43 (pp. 52-54), art. 45 (p. 56), art. 48 (p. 57), art. 80 (p. 85), with the CCNL 2017-2019 for the table before the renewal, the suspension of the increments and the day it was signed. | corrected | The file had no suspension of the increments from 1 June 2020 to 31 December 2022: a worker of level 4S hired on 1 January 2017 was paid the third increment, 28.41 a month, 31 months early.<br>The coordination allowance (50.00 on fourteen months), the home care allowance (0.50 a day) and the minimo before the renewal were not in the file.<br>The OSS apprentice of level 4 has the 18 months of the profile, not 24.<br>Table B of the CCNL 2017-2019 plus the increases gives the Tabella A of every level: 70.00 at 4S.<br>The quattordicesima was run in June: art. 46 pays it by July, on the pay of 30 June. A worker of level 4S leaving on 30 June 2026 lacked 1,542.86 in the last payslip. |
| 2026-12-27 | claude-opus-5-6 (ai) | Working time and leave on the text layer of the signed text: art. 21 G and H (PDF pp. 32-33), art. 35 (p. 44), art. 42 (p. 52), arts. 50 to 57 (pp. 57-63), art. 66 (pp. 72-73), art. 71 (p. 77), art. 76 (pp. 81-82). Art. 52 compared with the text of 2017-2019 and with that of 2010-2012. | corrected | The file had none of the part-time premiums, no pay for a worked holiday without rest, no ROL, no payment of the leave left at the end and no bank of hours: a run asked for them stopped or paid nothing.<br>A holiday on a Sunday pays its day to who rests on a weekday too; one on a weekday of rest gives a banked day of rest and no pay.<br>The premium of a banked overtime hour is read as that of art. 52, against a reference of the text to art. 53. |
| 2026-12-27 | claude-opus-5-6 (ai) | Arts. 12, 22 (sickness of apprentices), 49, 58, 59, 61, 62, 69, 72, 73, 78, 79 and Allegato 7 | corrected | The top-up of a sickness follows the indemnity of INPS: it stopped with the 180th day of an illness over two years and went on when INPS denied the days.<br>The file had no top-up of the maternity to the whole pay, no health fund and no element in its place, no cap of the fine, no union dues and no price of the meals and the lodging.<br>A transfer of residence pays the diaria for the family too, three fifths for a child. The bands of the notice, the hourly parental leave and the diaria of a mission keep their values.<br>Art. 79 (PDF pp. 83-84) names no national pension fund. Laborfonds takes these workers in Trentino-Alto Adige at the 1.05% of the clause. |
| 2026-12-27 | claude-sonnet-5-6 (ai) | What another model compared with the texts on 27 December 2026, with our values in view as statements to be tried: the text in force of 24 January 2025, the CCNL 2017-2019 and the pages of the Laborfonds note that name UNEBA. The list is of the names of the statements, fixed before each reading. Entry written at 10:09. | corrected | No amount of the pay tables was contradicted.<br>CORRECTED on its reading: a holiday on a weekly rest day other than the Sunday was paid at once (59.34 at level 4S) while the clause banks a day of rest; the home care allowance left out who was hired on 14 February 2020; notes and census rows on level 7, the probation, the marriage leave, the 30% of the parental leave, the pension fund, the notice, the hours taken back, the plan of the hours. The corrected statements were read once more.<br>CHOICE, declared in the notes with their size: the 2.00 euro of the health fund from 2026 added to the 6.00 (14.00 a year); the home care allowance from the hires of 2020; the first three days of an illness INPS denies (160.22) and the illness in the probation; the longer notice in the indemnity (900.00) and its day as a 30th of the month; the ratei withheld from who resigns (214.28); level 4S among the levels 'dal 4 al 6'; the premium of a banked overtime hour; the nights of a Sunday and of a holiday; the pay of July for the fourteenth; the divisor of the hourly parental leave; the premiums and the on-call pay in the TFR; the recall to arms; the lodging at 23.00.<br>WRITTEN after the last reading, on its words, with no amount moved: the page of art. 23 in the CCNL 2017-2019, the parent who resigns, the whole TFR to Laborfonds, the eight days of the earlier text, the part time planned in shifts and the holidays of a plan on the year.<br>HELD INCOMPLETE and left so: the father on leave in the place of the mother has up to three months, or four (PDF p. 121), and the caller states the days; the ten workers of the assembly can be counted over several institutes of one body.<br>NOT ON THE PAGES it had: the CCNL 2010-2012, the rates of INPS and INAIL, hashes and addresses of the sources, and the 5% tax base of the increases. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Senior Manager (Quadro) — executive / top-level manager (with function allowance) | € 2,057.15 | 2026-03-01 |
| `1` | Level 1 — director / facility manager | € 1,934.70 | 2026-03-01 |
| `2` | Level 2 — service manager / coordinator | € 1,824.49 | 2026-03-01 |
| `3S` | Level 3 Super — professional educator / qualified technician | € 1,689.78 | 2026-03-01 |
| `3` | Level 3 — specialist technical worker / educator | € 1,628.56 | 2026-03-01 |
| `4S` | Level 4 Super — social health care worker (OSS) | € 1,542.86 | 2026-03-01 |
| `4` | Level 4 — social care worker | € 1,493.89 | 2026-03-01 |
| `5S` | Level 5 Super — qualified care worker | € 1,469.42 | 2026-03-01 |
| `5` | Level 5 — basic care worker | € 1,432.66 | 2026-03-01 |
| `6S` | Level 6 Super — qualified auxiliary worker | € 1,395.94 | 2026-03-01 |
| `6` | Level 6 — generic auxiliary worker | € 1,359.20 | 2026-03-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 10 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 34.09 |
| `1` | € 32.54 |
| `2` | € 30.99 |
| `3S` | € 29.95 |
| `3` | € 28.92 |
| `4S` | € 28.41 |
| `4` | € 27.89 |
| `5S` | € 27.37 |
| `5` | € 26.86 |
| `6S` | € 26.34 |
| `6` | € 25.82 |

## Apprenticeship

**oss** (type: `percentage`)  
Destination levels: `4S`, `4`  
percentage: 1.00

**standard_36** (type: `percentage`)  
Destination levels: `3`, `3S`, `2`  
percentage: 1.00

**standard_24** (type: `percentage`)  
Destination levels: `4`, `4S`  
percentage: 1.00

**standard_18** (type: `percentage`)  
Destination levels: `6`, `5`, `5S`  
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
| https://www.uneba.org/wp-content/uploads/2025/01/contratto-uneba-2025-testo-firmato.pdf | altro | 2025-01-24 | [↗](https://www.uneba.org/wp-content/uploads/2025/01/contratto-uneba-2025-testo-firmato.pdf) |
| https://olympus.uniurb.it/index.php?Itemid=139&catid=242&id=21943%3A2020uneba&option=com_content&view=article | altro | 2020-01-20 | [↗](https://olympus.uniurb.it/index.php?Itemid=139&catid=242&id=21943%3A2020uneba&option=com_content&view=article) |

??? note "Coverage notes"
    SALARY MODEL: conglobated (minimi retributivi mensili conglobati per Art. 43 CCNL Jan 2025). All base_salary values are the conglobated tabular minimums; contingenza and EDR are fully absorbed. Back-calculation: Oct 2024 level 4S = 1467.86 / 164 = 8.95 EUR/h; level 2 = 1735.81 / 164 = 10.58 EUR/h; level Q = 1957.15 / 164 = 11.93 EUR/h — consistent across all levels, confirming divisor 164 and conglobated model.
    
    TRANCHE DATES: three tranches — Oct 2024, Jul 2025, Mar 2026. Renewal signed 24 Jan 2025 (CCNL 2023-2025). Level 7 was suppressed on 1 February 2025 (art. 43, PDF p. 53) and its staff placed at level 6 (art. 37); not modelled.
    
    HOURLY DIVISOR: 164, derived from Art. 50 (38-hour week). Formula: 38 h/week × 52/12 = 164.67, rounded to 164 per contract usage.
    
    ADDITIONAL MONTHS: 14 (tredicesima + quattordicesima). Quattordicesima confirmed by Art. 46 CCNL 2025 (erogata in luglio). Applies to all levels.
    
    SENIORITY: every 36 months, at most ten increments, amounts of art. 48 (PDF p. 57). The seniority is suspended from 1 June 2020 to 31 December 2022 for who was hired by 14 February 2020, the day the CCNL 2017-2019 was signed; the later hires, of the TEP of its art. 80, are out of the suspension, and from 1 February 2025 their hire date counts (art. 80, p. 85).
    
    LEVEL Q — IND_FUN: fixed allowance EUR 100.00/month (Art. 43, 'indennità di funzioni pari a EUR 100,00 mensili lorde'). Paid over 14 mensilità, non-absorbable. Applied to all Q-level workers.
    
    APPRENTICESHIP OF THE OSS (art. 22, PDF p. 37; All. 4 profile 10, p. 107): 18 months, 85% for nine and 90% for nine, at level 4S and at level 4. Select it with Apprentice(track='oss'): the two levels are covered by the 24-month track of the other profiles too.
    
    APPRENTICESHIP (art. 22, text 2023-2025, PDF p. 32): two bands, 85% and 90% of the minimo conglobato of the destination level, split at half of the duration: 36 months for 2, 3S, 3 (18 + 18), 24 months for 4S and 4 (12 + 12), 18 months for 5S, 5, 6 and the OSS 4S (9 + 9). The earlier 90/95/100% in three bands was wrong.
    
    TEP REPEALED: the Trattamento Economico Progressivo of the CCNL 2017-2019 (20%, 45% and 70% of the quattordicesima, no ROL and then half of it, first increment counted from the 37th month) ended with the renewal: from 1 February 2025 all of it is whole (art. 80, PDF p. 85). No run of 2026 has it.
    
    ERMT (art. 43, PDF p. 54): 'È fatto salvo il trattamento già riconosciuto da ciascun ente o istituzione ai sensi delle disposizioni di cui all’art. 42 paragrafo 4 (elemento retributivo mensile territoriale ERMT) di cui al CCNL 2010-2012 nonché all’art. 43 del CCNL 2017-2019'. The amount is the one each ente already pays, not a national table: the caller states it as a territorial second-level element (EmployerProfile.second_level_elements, agreement 'territorial'), on the extra months and in the TFR by default.
    
    INPS: reuses 2026-terziario.json (TERZIARIO sector). No separate INPS circular rate published for UNEBA; rate is consistent with general terziario sector (same as Commercio and Cooperative Sociali).
    
    APPRENTICE SENIORITY (art. 22, PDF p. 36): the apprenticeship does not count for the increments of art. 48; none during it (seniority_increments.apprentice_amount 0.00). The months of an unpaid leave of art. 68 do not count for anyone: the caller states the months of service without them.
    
    GRADUALITY (art. 43 bis, PDF pp. 54-55): a company agreement signed with the unions may spread the increases after the first tranche, never past 31 December 2026. Without one the tables hold; a pay below them is not computed.
    
    TABLE B (art. 43, PDF p. 53): in the regions with a second-level agreement on the elemento di garanzia the increases are counted from the Tabella B of the CCNL 2017-2019 (level 4S 1397.86), the same table that held everywhere else from 1 January 2022: 1397.86 + 70.00 = 1467.86. The minimi of Tabella A 2024-2026 are therefore those of every region. Before the renewal a region with an agreement paid part of the same sum as an element of its own: the 5% tax is on 70.00, 120.00 and 145.00 at level 4S everywhere.
    

## Raw data

The contract file this page is generated from: [`agreement/uneba-uneba.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/uneba-uneba.json).

## Usage example

```python
--8<-- "docs/examples/agreement/uneba-uneba/example.py"
```
