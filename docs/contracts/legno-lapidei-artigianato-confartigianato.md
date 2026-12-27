# CCNL Area Legno-Lapidei — Artigianato

| | |
|---|---|
| **CNEL code** | `F060` |
| **Sector** | legno arredamento lapidei artigianato |
| **Family** | `legno-arredamento` |
| **Tax sector** | `artigianato` |
| **Last renewal** | 2024-03-05 |
| **Workers (est.)** | ~95k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - CNA Produzione
    - CNA Costruzioni
    - Confartigianato Legno e Arredo
    - Confartigianato Marmisti
    - Casartigiani
    - CLAAI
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
| **Core payroll path** | ✅ |
| **Limits of this contract** | — |

1 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 75 verified / 3 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-03-05 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2026-10-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 47 - Gratifica natalizia per il Settore Legno, Arredamento, Mobili; Art. 47 bis - Gratifica natalizia per il Settore Escavazione e Lavorazione di materiali Lapidei (p. 45): "il lavoratore non in prova ha diritto a tanti dodicesimi dell'ammontare della 13° mensilità quanti sono i mesi di servizio prestati presso l'azienda. La frazione di mese superiore ai 15 giorni sarà considerata come mese intero. [...] La frazione di mese superiore a 15 giorni sarà considerata come mese intero.". Match: more_than 15. |
| 2026-10-18 | claude-opus-5-5 (ai) | The conglobated retribuzione tabellare of the eight levels of the Imprese Artigiane, Settore Legno, Arredamento, Mobili table against the signed verbale integrativo of 15 March 2024, which prints the table after each of the four tranches (01/03/2024, 01/01/2025, 01/01/2026, 01/10/2026) of the renewal of 5 March 2024. | confirmed | The signed verbale integrativo of 15 March 2024 (signatures of CNA, Confartigianato Legno e Arredo, Confartigianato Marmisti, Casartigiani, CLAAI, Feneal, Filca, Fillea) prints, for the Imprese Artigiane Settore Legno, Arredamento, Mobili, the retribuzione tabellare before and after each tranche (PDF pp. 2-4). Image-only scan, read on the page images. The file models this table (not the PMI or Lapidei tables): all 32 values match.<br>The copy used is published by Confartigianato Imprese Vicenza, a territorial association of the signatory Confartigianato. Cross-checks: the signed ipotesi of 5 March 2024 (FILLEA-CGIL copy, PDF p. 7) prints the level D tranches 55/50/40/35; the FILLEA-CGIL leaflet prints the same 01/09/2022 base, per-level tranches and 01/10/2026 regime values for every level.<br>The printed item is the retribuzione tabellare (conglobated minimo, contingenza conglobata), matching the file's base_salary meaning.<br>Level C 01/03/2024 is printed '1639,4' (trailing zero dropped); recorded as 1639,40, equal to the file value.<br>The ruleset names a document of a signatory association: source_type contracting_party. |
| 2026-11-08 | claude-opus-5-5 (ai) | FSBA ordinary contribution, art. 3 of the 2024 regulation, read on the text layer (analysis by a separate model session). | corrected | Added parameters.solidarity_fund FSBA: 0.45%+0.15% up to 15 employees, 0.75%+0.25% above, on the INPS base, fixed terms included. |
| 2026-11-09 | claude-opus-5-5 (ai) | INPS circular 76/2022 p. 7 CIGO activity rates and apprentices. | corrected | Only artisan stone extraction and quarry-linked working incur CIGO; separate-workshop artisan stone working and wood activities retain sector rates. Industrial stone firms remain covered. The supplied headcount is not validated as the previous calendar year's average; 2027 rates are provisional. |
| 2026-11-09 | claude-opus-5-5 (ai) | INPS circular 76/2022 page 7 rates, with D.Lgs. 148/2015 art. 10(o) workshop exclusion. | corrected | Art. 10(o): con esclusione di quelle che svolgono tale attività di lavorazione in laboratori con strutture e organizzazione distinte dalla attività di escavazione. The circular's art. 13 rates apply only to employers covered by art. 10. |
| 2026-11-09 | claude-opus-5-5 (ai) | Wood-sector impiegati apprenticeship durations and percentages in art. 55 sections 6 and 8 of the signed 2014 agreement, checked on cached PDF pages 55–56. | confirmed | Art. 55 section 6 fixes impiegati apprenticeship at three years for wood and stone; section 8 prints separate wood impiegati percentage tables for groups 1–3. Group 3 has a sixth semester at 95%, unlike the five-semester operai table. |
| 2026-11-14 | claude-opus-5-5 (ai) | Lapidei tables of the integrative agreement of 15 March 2024 (pp. 5-7) and Art. 45 bis of the integrative agreement of 17 February 2025 (pp. 3-4). | confirmed | Read the 28 Lapidei amounts and the seniority table of Art. 45 bis on the page images; the Lapidei levels were absent, so a stone worker could only be classified on the Legno levels. Added levels 1-7 on the lapidei ladder with their seniority and closed lapidei_tables_not_modelled; recorded the Lapidei apprenticeship tracks as an open limitation. |
| 2026-11-14 | claude-opus-5-5 (ai) | INPS circ. 140/2012 par. 3.3 on the apprentice contribution, against the research of a separate model session. | confirmed | The cuneo reductions (0.91) do not apply to apprentices: the artigianato apprentice rates of the bundle are confirmed. |
| 2026-11-15 | claude-opus-5-5 (ai) | Nuovo art. 56 of the accordo of 13 March 2018 (PDF p. 6-7), read on the page images. | corrected | Added the lapidei apprenticeship tracks (groups 1-3, operai and impiegati). |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[6:holiday_compensatory_rest], bands[7:saturday_sixth_day].<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night_shift]: more night_shift bands the engine cannot tell apart; bands[2:night]: more night bands the engine cannot tell apart; bands[3:night_shift]: more night_shift bands the engine cannot tell apart; bands[4:holiday]: more holiday bands the engine cannot tell apart; bands[5:holiday]: more holiday bands the engine cannot tell apart; travel: kind share applied by hand; none.day_shift: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night_shift]: more night_shift bands the engine cannot tell apart; bands[2:holiday]: more holiday bands the engine cannot tell apart; bands[3:saturday_sixth_day]: the bundle already has a saturday_sixth_day band; bands[4:night]: more night bands the engine cannot tell apart; bands[5:night_shift]: more night_shift bands the engine cannot tell apart; bands[6:holiday]: more holiday bands the engine cannot tell apart; bands[7:holiday_compensatory_rest]: the bundle already has a holiday_compensatory_rest band; travel: kind share applied by hand. |
| 2026-12-04 | claude-opus-5-5 (ai) | Overtime and ordinary night, shift and holiday rates of arts. 29 and 29 bis, read on the page image of the signed 2014 text (CNEL 83, p. 32). | corrected | Overtime 28% in both sectors (was 0.25).<br>Night, shift and holiday bands by sub-sector (legno, lapidei); the festivo with compensatory rest 12% is lapidei only.<br>The 2022 and 2024 renewals do not change these rates (pi job w-src-legno-lapidei). |
| 2026-12-04 | claude-opus-5-5 (ai) | Sickness pay and comporto of art. 49 by sub-sector and category, read on the page images of the signed 2014 text (CNEL 83) and of the 2022 renewal (CNEL 151126); the 2024 renewal leaves them unchanged. | corrected | The file paid 100% for 180 days from a consulting page; art. 49 sets the carenza only past 7 (legno) or 6 (lapidei) days for the operai, full gross pay for the impiegati, 34% or 45% from day 181 to 270, and a comporto of 12 months over 18 or 24 months. |
| 2026-12-04 | claude-opus-5-5 (ai) | Trasferta of arts. 48 (legno) and 48 bis (lapidei) of the signed 2014 text (CNEL 83); the 2022 and 2024 renewals leave them unchanged. | corrected | The file had no trasferta; arts. 48 and 48 bis set a share of the daily or hourly pay by sector. |
| 2026-12-05 | claude-opus-5-5 (ai) | Readings the texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_sickness_after_180, travel_daily_divisor. | corrected | After the 180th day the apprentice takes the sickness pay of the category (maintainer decision of 2026-12-05).<br>The retribuzione giornaliera is the monthly pay over 26 (maintainer decision of 2026-12-05). |
| 2026-12-05 | claude-opus-5-5 (ai) | The INPS rates of the artigianato employees against the INPS tables of 2007 and 2013 and circ. 70/2023. | corrected | The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of arts. 91 and 99 of the renewal of 5 March 2024 and art. 86 of the CCNL of 2014. | corrected | The notice was not encoded; the levels that hold operai and impiegati now take the ladder of the worker's category. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 49, Trattamento di malattia ed infortunio, B) Trattamento economico (Legno, arredamento e mobili; Lapidei), PDF pp. 48-49, on the page images: the pay of a work injury. | corrected | Art. 49 pays a work injury in full to the recovery: it was not in the file, and a work injury was paid the measures of the law alone. |
| 2026-12-24 | claude-opus-5-6 (ai) | The top-up of the compulsory maternity leave: Art. 51 - Trattamento in caso di gravidanza e puerperio, PDF p. 50 (page image). | corrected | The file had no maternity rule: the run paid the INPS indemnity alone, with the notice that the treatment of the CCNL was not modelled. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1` | Lapidei level 1 (Settore Lapidei, Escavazione, Marmo) | € 2,392.27 | 2026-10-01 |
| `2` | Lapidei level 2 (Settore Lapidei, Escavazione, Marmo) | € 2,242.91 | 2026-10-01 |
| `3` | Lapidei level 3 (Settore Lapidei, Escavazione, Marmo) | € 1,953.16 | 2026-10-01 |
| `4` | Lapidei level 4 (Settore Lapidei, Escavazione, Marmo) | € 1,831.66 | 2026-10-01 |
| `5` | Lapidei level 5 (Settore Lapidei, Escavazione, Marmo) | € 1,762.71 | 2026-10-01 |
| `6` | Lapidei level 6 (Settore Lapidei, Escavazione, Marmo) | € 1,681.62 | 2026-10-01 |
| `7` | Lapidei level 7 (Settore Lapidei, Escavazione, Marmo) | € 1,563.38 | 2026-10-01 |
| `AS` | Level AS — quadro / senior technical manager (top level) | € 2,278.43 | 2026-10-01 |
| `A` | Level A — managerial employee / highly specialised technician | € 2,123.69 | 2026-10-01 |
| `B` | Level B — white-collar employees / expert skilled workers | € 1,941.22 | 2026-10-01 |
| `CS` | Level CS — expert skilled worker / senior white-collar employee | € 1,856.85 | 2026-10-01 |
| `C` | Level C — skilled worker / white-collar employee | € 1,771.64 | 2026-10-01 |
| `D` | Level D — qualified worker / employee | € 1,674.71 | 2026-10-01 |
| `E` | Level E — general worker / clerical staff | € 1,585.97 | 2026-10-01 |
| `F` | Level F — entry grade (transitional, max 12 months) | € 1,490.13 | 2026-10-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `AS` | € 20.49 |
| `A` | € 18.94 |
| `B` | € 16.88 |
| `CS` | € 16.18 |
| `C` | € 15.33 |
| `D` | € 14.30 |
| `E` | € 13.52 |
| `F` | € 0.00 |
| `1` | € 17.39 |
| `2` | € 16.36 |
| `3` | € 14.30 |
| `4` | € 13.26 |
| `5` | € 12.75 |
| `6` | € 12.23 |
| `7` | € 11.20 |

## Apprenticeship

**gruppo_1_legno** (type: `percentage`)  
Destination levels: `AS`, `A`, `B`  
percentage: 1.00

**gruppo_2_legno** (type: `percentage`)  
Destination levels: `CS`, `C`, `D`  
percentage: 1.00

**gruppo_3_legno** (type: `percentage`)  
Destination levels: `E`  
percentage: 1.00

**gruppo_1_legno_impiegati** (type: `percentage`)  
Destination levels: `AS`, `A`, `B`  
percentage: 0.80

**gruppo_2_legno_impiegati** (type: `percentage`)  
Destination levels: `CS`, `C`, `D`  
percentage: 0.88

**gruppo_3_legno_impiegati** (type: `percentage`)  
Destination levels: `E`  
percentage: 0.95

**gruppo_1_lapidei** (type: `percentage`)  
Destination levels: `1`, `2`, `3`  
percentage: 1.00

**gruppo_2_lapidei** (type: `percentage`)  
Destination levels: `4`, `5`  
percentage: 1.00

**gruppo_3_lapidei** (type: `percentage`)  
Destination levels: `6`  
percentage: 1.00

**gruppo_1_lapidei_impiegati** (type: `percentage`)  
Destination levels: `1`, `2`, `3`  
percentage: 0.80

**gruppo_2_lapidei_impiegati** (type: `percentage`)  
Destination levels: `4`, `5`  
percentage: 0.88

**gruppo_3_lapidei_impiegati** (type: `percentage`)  
Destination levels: `6`  
percentage: 0.95

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "legno-lapidei-artigianato-confartigianato/null_category_operaio_rate · inps_employer · impact unknown · resolved"
    LEVEL CATEGORY: the signed classifications give AS and stone 1 only quadri, A and stone 2 only impiegati, F and stone 7 only operai. Those six levels now carry their category. B, CS, C, D, E and stone 3–6 may hold both operai and impiegati; their null category must be supplied by the caller. A null there with no declaration remains provisional, not a licence to assume every worker is an operaio.

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved (review of 2026-10-30): a level without category takes the category the employment declares (employment/category/rules.py resolve_worker_category), and contribution/rate/rules.py inps_employer_rate applies employer_rate_by_category to it; a run that declares none gets the provisional issue employer_rate_category_assumed. Tests: tests/mutation/ccnl_engine/contribution/rate/test_rules_wiring.py::test_declared_category_needs_no_issue, ::test_level_without_category_gets_a_provisional_issue.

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
| SOURCE: Direzionelavoro.it — Base CCNL 2022. Tables: salary base values by level (Sep 2022), hourly divisor 174, seniority amounts pre-Jan-2025, apprenticeship percentages (3 gruppi), mensilita=13, conglobated model confirmed ('Contingenza: conglobata nei minimi retributivi'). | altro | 2022-09-01 | [↗](https://www.direzionelavoro.it/files/ccnl_legno_lapidei_artigianato_2022.pdf) |
| SOURCE: StudioDalmaschio.it — 2024 rinnovo summary (signed 5 marzo 2024). Agreement date, salary increases per tranche (Mar 2024, Jan 2025, Jan 2026, Oct 2026), new seniority amounts from Jan 2025 per level, new apprentice seniority EUR 8.00 from Jan 2025, signatories confirmed. | altro | 2024-03-05 | [↗](https://www.studiodalmaschio.it/rinnovo-ccnl-legno-lapidei-artigianato-2024) |
| SOURCE: Kitech.it — CNEL code F060 confirmed. Jan 2026 salary table cross-validated: AS=2230.81, A=2079.31, B=1900.65, CS=1818.04, C=1734.61, D=1639.71, E=1552.82, F=1458.99. All 8 levels match computed values exactly. | tabella_retributiva | 2024-03-05 | [↗](https://www.kitech.it/ccnl/legno-arredo-artigianato) |

??? note "Coverage notes"
    SALARY MODEL: conglobated (minimi tabellari conglobati). Confirmed by primary source ('Contingenza: conglobata nei minimi retributivi'). Back-calculation at Jan 2025: AS=2176.39/174=12.508 EUR/h, D=1599.71/174=9.194 EUR/h, F=1423.40/174=8.180 EUR/h — all consistent with hourly divisor 174, confirming conglobated model.
    
    CNEL CODE: F060 confirmed from kitech.it page text ('Area Legno Lapidei (CNEL: F060)') and from direzionelavoro.it PDF URL slug.
    
    TRANCHE DATES: four tranches — 2024-03-01 (retroactive from renewal 5 Mar 2024), 2025-01-01, 2026-01-01, 2026-10-01. Source: studiodalmaschio.it rinnovo summary, cross-validated Jan 2026 values against kitech.it.
    
    HOURLY DIVISOR: 174. Source: primary CCNL text ('Coefficiente orario = 174'). Derived: 40h/week x 52/12 = 173.33, rounded to 174 per contract clause.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). No quattordicesima in this CCNL. Source: direzionelavoro.it base CCNL PDF (mensilita aggiuntive clause).
    
    SENIORITY: biennale (every 24 months), maximum 5 scatti. Per-level amounts pre-Jan-2025 from 2022 base CCNL: AS=15.494, A=13.944, B=11.879, CS=11.181, C=10.329, D=9.296, E=8.522, F=none. From Jan 2025 (2024 rinnovo): AS=20.49, A=18.94, B=16.88, CS=16.18, C=15.33, D=14.30, E=13.52, F=none. Level F: transitional level (max 12 months), no seniority applies.
    
    APPRENTICE SENIORITY: EUR 8.00 from Jan 2025. New clause introduced by 2024 rinnovo. Source: studiodalmaschio.it rinnovo summary.
    
    LEVEL F: transitional insertion level, maximum duration 12 months. No seniority and no apprenticeship track apply. Workers in F are re-levelled to E or higher after the transitional period.
    
    APPRENTICESHIP: 3 gruppi from base CCNL 2022 (unchanged in 2024 rinnovo). Gruppo 1 (dest AS, A, B — operai 5 years = 60m), Gruppo 2 (dest CS, C, D — operai 5 years = 60m), Gruppo 3 (dest E — operai 2.5 years = 30m). Level F has no apprenticeship track.
    
    LAPIDEI (Settore Lapidei, Escavazione, Marmo, imprese artigiane): seven levels 1-7 on a ladder of their own ('lapidei'), retribuzione tabellare of the signed integrative agreement of 15 March 2024 (CNA, pp. 5-7): from 1 March 2024, 1 January 2025, 1 January 2026 and 1 October 2026, e.g. level 5 1628,71, 1678,71, 1718,71, 1762,71. The October 2026 table runs on until the next renewal ('continuerà a produrre i suoi effetti', renewal of 5 March 2024 p. 2). Seniority (Art. 45 bis, integrative agreement of 17 February 2025, pp. 3-4): every two years up to five, 12,39 (level 1) to 6,20 (level 7), from 1 January 2025 17,39 to 11,20, read on the same switch date as the Legno amounts. The Piccole e Medie Imprese tables (pp. 7-12) apply with employer subsector `lapidei_pmi`; wood PMI uses `legno_pmi`. With no subsector, the level selects the craft material table; `pmi` alone is not valid.
    
    LAPIDEI APPRENTICES: nuovo art. 56 of the accordo of 13 March 2018 (CNEL, PDF p. 4-7): groups 1st (levels 1-3) and 2nd (4-5) of 5 years, 3rd (level 6) of 2 years 6 months, impiegati 3 years; the semester percentages equal the Legno ones (tracks gruppo_*_lapidei on the lapidei ladder). Apply to contracts signed from 13 March 2018.
    
    APPRENTICESHIP: Art. 55 sections 6 and 8 of the signed 2014 CCNL (PDF pp. 55–56) distinguish operai and impiegati in the wood sector. Impiegati use three-year tracks: group 1 pays 70%, 73%, 80% by year; group 2 pays 70%, 75%, 88% by year; group 3 pays 70%, 75%, 80%, 90%, 95%, 95% by semester. For overlapping destination levels set Apprentice.track to gruppo_1_legno_impiegati, gruppo_2_legno_impiegati or gruppo_3_legno_impiegati for clerical apprentices; use the existing gruppo_*_legno tracks for operai. The caller ends the apprentice contract at its agreed end; the last rate remains available for qualifying extensions. The six-month reduction for relevant post-compulsory qualifications and the SME reduction of durations above three years are not derived from these tracks. Lapidei pay tables remain unmodelled.
    
    INPS: reuses 2026-artigianato.json (ARTIGIANATO sector).
    
    APPRENTICE INPS RATES (artigianato): 10% of L. 296/2006 art. 1 c. 773 plus the 1.61% NASpI and integrativo, 11.61% for the employer (3.11% and 4.61% in the first two years of a firm up to 9 employees) and 5.84% for the worker. The 0.91 reduction of the artisan employers does not apply to apprentices: 'sul contributo per gli apprendisti non trovano applicazione le riduzioni del cuneo contributivo di cui alle leggi n. 388/2000 e n. 266/2005' (INPS circ. 140/2012 par. 3.3, https://servizi2.inps.it/servizi/Bussola/VisualizzaDoc.aspx?sVirtualURL=/Circolari/Circolare%20numero%20140%20del%2014-12-2012.htm, sha256 67d04317e66825fdb2cf6aa0b3106e644d76461e3e6ec17cd456b307948701a7). The wage-integration contribution of the sector is the FSBA, paid outside INPS (F24, code EBNA), not part of the INPS employer rate.
    
    TERMINATION NOTICE: wood operai art. 91 (2024), wood impiegati art. 86 (2014), stone art. 99 (2024). Levels B, CS, C, D, E, F and stone 3 to 6 hold operai and impiegati: Employment.category selects the ladder. Art. 91 lists AS and A among the ex operai; AS takes its 2 months whatever the category, A (impiegato by the classification) art. 86.
    
    INPS RATES: the employer and worker INPS rates of the sector (artigianato) are totals no 2026 INPS or association table confirms: the only component split found is the INPS guide of 2012 and the 2026 totals come from a software house page that does not prove its year. The contributions of every run rest on them. The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json).
    
    APPRENTICE SICKNESS (art. 54 § 13, p. 58): the apprentice takes the sickness pay of the category up to the 180th day of the illness; the text is silent after it, so the engine applies the 34% / 45% of the category. The comporto of the apprentice (9 months, or 9 over 12 months in the legno and over 18 in the lapidei) is not modelled: the rules of the category hold. After the 180th day the apprentice takes the sickness pay of the category (maintainer decision of 2026-12-05).
    
    TRAVEL DAILY PAY (arts. 48 B d and 48 bis): the 20% is of the "retribuzione giornaliera", which the CCNL does not define; the engine takes the monthly pay over 26. The retribuzione giornaliera is the monthly pay over 26 (maintainer decision of 2026-12-05).
    

## Raw data

The contract file this page is generated from: [`agreement/legno-lapidei-artigianato-confartigianato.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/legno-lapidei-artigianato-confartigianato.json).

## Usage example

```python
--8<-- "docs/examples/agreement/legno-lapidei-artigianato-confartigianato/example.py"
```
