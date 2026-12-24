# CCNL Industria Turistica (Federturismo Confindustria)

| | |
|---|---|
| **CNEL code** | `H05B` |
| **Sector** | turismo — alberghi, campeggi, villaggi e strutture ricettive |
| **Family** | `turismo` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2025-01-01 |
| **Workers (est.)** | ~40k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Federturismo Confindustria
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTuCS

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
| **Rule provenance** | 55 verified / 8 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-01-01 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-04-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The paga base nazionale conglobata (art. 110) of the nine levels against the Federturismo circular of 16 January 2025 that prints the tables agreed in the renewal of 21 December 2024. | corrected | Federturismo Confindustria, a signatory, prints in its circular of 16 January 2025 the paga base nazionale conglobata of art. 110 'condivise' by the parties for 01/01/2025, 01/06/2025, 01/05/2026 and 01/04/2027 (PDF pp. 1-2, rows A1-D1 on p. 1, D2 on p. 2): the 36 minimi of the file are checked against the general table, not the separate tables of the imprese di viaggi e turismo e congressi (different tranches) or the aziende alberghiere minori (art. 178).<br>The file's values were derived parametrically from A1 and D2 (an aggregator); 11 of them differ by one cent from the printed table and are corrected.<br>The ruleset names this source, published by Federturismo Confindustria, a signatory: source_type contracting_party.<br>Corrected to the printed table: A2 2025-01-01: 2164.27 -> 2164.26; A2 2027-04-01: 2315.87 -> 2315.88; B1 2025-01-01: 2016.87 -> 2016.88; B1 2027-04-01: 2158.18 -> 2158.17; C1 2025-06-01: 1771.22 -> 1771.21; C1 2027-04-01: 1861.27 -> 1861.28; C3 2025-01-01: 1540.03 -> 1540.02; C3 2025-06-01: 1568.17 -> 1568.16; C3 2027-04-01: 1647.90 -> 1647.91; D1 2025-01-01: 1481.04 -> 1481.05; D1 2027-04-01: 1584.79 -> 1584.80. |
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: artt. 40 and 106 of the testo definitivo of 14 November 2016 (pp. 56, 88). | corrected | The apprentice's retribuzione is 'quella minima contrattualmente prevista' for his level, apart from the scatti of art. 106: none during the apprenticeship. |
| 2026-11-10 | claude-opus-5-5 (ai) | Grandfathered seniority prize in Art. 182 and hotel awards in Annex 9 of the cached agreement; current-renewal status remains unconfirmed. | corrected | Art. 182 (PDF p. 160) preserves rights of workers in service on 31 May 1986. Annex 9 (PDF p. 316) lists one-off hotel milestones and departure fractions after year 10. A continuously employed 2026 worker has passed year 30; accrued rights and settlement require worker-specific facts. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 40 and 40 bis of the CCNL of 14 November 2016, apprentice classification and pay. | confirmed | Read Artt. 40 and 40 bis in the text PDF (pp. 55-57): classification up to two levels below the destination, chosen by the individual contract, paid at the minimum of that level; destinations B2-D1. Replaced the 100% passthrough over all levels with three named tracks (2, 1, 0 below) and closed apprenticeship_under_classification. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: quote quote_not_in_file; bands[2:sunday]: quote skipped; bands[3:holiday]: quote quote_not_in_file; bands[4:holiday]: more holiday bands the engine cannot tell apart; none.shift_work: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-28 | claude-opus-5-5 (ai) | Artt. 85, 106, 116-117, 174, 176, 182, 194, 196, 237, 263, 265, 337, 339, the porti catch-all and Allegato 9 of the testo definitivo of 14 November 2016 (text layer) by sha256; the renewal of 21 December 2024 (scanned, OCR) for what it amends. | corrected | Added the night and holiday supplement bands of each comparto by EmployerProfile.subsector, the Sunday allowance of art. 85 and the trasferta of the imprese di viaggi (art. 196, habitual travel 10% in every case).<br>Shift work: the CCNL organises shifts and pays no allowance (none_in_ccnl).<br>additional_months 14 sourced on artt. 116-117; the renewal replaces only their last comma.<br>Premio di anzianità (art. 182, Allegato 9): still in force for the cohort in service on 31 May 1986; left open for the input of a one-off termination sum. |
| 2026-12-13 | claude-opus-5-5 (ai) | The notice of arts. 137-140 and 331, proposed by a separate model from the CCNL of 14 November 2016 and checked against it and the renewal of 21 December 2024. | corrected | Art. 138 (PDF pp. 103-104) read; the 2024 renewal (OCR of all 38 pages) amends no notice term. Encoded: 15 bands over the levels; art. 331 recorded as an outside_input limitation. |
| 2026-12-13 | claude-opus-5-5 (ai) | Art. 331, the notice of the seasonal businesses. | corrected | PDF p. 202: fifteen days for the permanent staff of the Aziende Stagionali; encoded as seasonal_bands selected by the employer option seasonal_business, default ordinary. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday or on the weekly rest day: Art. 86 - Festività nazionali ed infrasettimanali; Art. 87 - Festività soppressa; Art. 108 - Determinazione della retribuzione giornaliera, PDF p. 108-109, 121. | corrected | Art. 86 (PDF pp. 104-105) and art. 108 (PDF p. 117): the list of the festività holds the 'Patrono della Città', and 'a tutto il personale assente nelle giornate di festività, per riposo settimanale' a day of pay is owed: the weekly rest day, whatever day it is, over 26. |
| 2026-12-23 | claude-opus-5-6 (ai) | The overtime bands: arts. 175-176 (PDF pp. 158-159), 193 (p. 173), 236-237 (p. 201), 264-265 (p. 225) and 338-339 (pp. 254-255) of the text of 14 November 2016. | corrected | The four bands cited a table of a secondary site, without an article: arts. 175 and 176 confirm 30% and 60%.<br>Overtime on a festività was paid 30% by day and 60% at night: 50% and 80%, by maintainer decision of 2026-12-23.<br>The travel agencies took the general bands: art. 193 gives them 40% on a holiday and 50% at night, which do not add up. |
| 2026-12-23 | claude-opus-5-6 (ai) | Sickness, work injury and maternity of every section, the holidays in them, the daily pay and the hours of the beaches, read on the definitive text of 14 November 2016 (text layer, PDF pp. 104-106, 117-118, 127-130, 133, 160-162, 180-181, 187, 193, 200, 203-204, 213-214, 232-233, 256-258) and on the renewal of 21 December 2024 (scan, pp. 24-37). The agreement of 25 June 2019 was not found: see the coverage note. | corrected | The file paid every sickness 100% for 180 days on a commercial site with no page. Arts. 183, 212, 220, 242, 248, 288 and 346 give six treatments, all lower.<br>The renewal amends the text of 14 November 2016 by name, keeps it in force and does not touch those articles.<br>Arts. 243, 249 and 289 top the INAIL indemnity up to 100% from the day of the injury: the file had no rule.<br>The renewal owes 100% of the net pay for five months of maternity: the file had no rule.<br>Art. 234: the non clerical staff of the beaches works 44 hours, so its hour is over 190. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the page images alone (text of 14 November 2016, PDF pp. 29-30, 104-106, 117-118, 127-131, 133 and the articles of titles X to XVII on sickness and injury; renewal, pp. 33-34 and 37): the sickness of the eight sections, the holidays in a sickness and in an injury, the injury, the maternity and the hours of the beaches. The model was not given the values of this file; its answers were then checked on the pages. | confirmed | No value moved. The model read 70% on days 4 to 20 for the hotels and the campsites: the page images of pp. 161 and 257 say 'settantacinque per cento'.<br>It reached alone the whole carenza in the injury of the three special parts, the 0 of the travel and entertainment firms when INPS denies, and the maternity at 100% net for five months.<br>The readings it left open are declared in the notes with their amounts. |
| 2026-12-23 | claude-opus-5-6 (ai) | Pay tables of the travel firms, small agencies, small hotels and small campsites, every level and date, and the increments of the travel firms: circular of 16 January 2025 (text layer, and the image of p. 3), renewal of 21 December 2024 (image of p. 37), text of 2016 (PDF pp. 121-122, 159-160, 176-177, 255). | corrected | The travel firms were paid the general table, whose increases come earlier: at C2 from 15 to 70 EUR a month too much until November 2027.<br>The small agencies, small hotels and small campsites had no table: they were paid the full one.<br>The increments of the travel firms differ from the general ones at B1, B2, C2 and D2. |
| 2026-12-24 | claude-opus-5-6 (ai) | The sickness of the small travel agencies: arts. 203 and 212 of the CCNL of 14 November 2016, PDF pp. 176 and 180. | corrected | The code agenzie_viaggio_minori had no sickness of its own and took the rule of the hotels, whose top-up is on the net pay. It is a travel firm: art. 212 tops up the gross. Level C2 operaio, sick from 2 to 31 March 2026, top-up from day 4: 143.86 before, 248.52 now. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A1` | Livello A1 | € 2,500.91 | 2027-04-01 |
| `A2` | Livello A2 | € 2,315.88 | 2027-04-01 |
| `B1` | Livello B1 | € 2,158.17 | 2027-04-01 |
| `B2` | Livello B2 | € 1,973.12 | 2027-04-01 |
| `C1` | Livello C1 | € 1,861.28 | 2027-04-01 |
| `C2` | Livello C2 | € 1,756.59 | 2027-04-01 |
| `C3` | Livello C3 | € 1,647.91 | 2027-04-01 |
| `D1` | Livello D1 | € 1,584.80 | 2027-04-01 |
| `D2` | Livello D2 | € 1,464.57 | 2027-04-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `D2` | € 30.47 |
| `D1` | € 31.25 |
| `C3` | € 32.54 |
| `C2` | € 33.05 |
| `C1` | € 34.86 |
| `B2` | € 36.15 |
| `B1` | € 37.70 |
| `A2` | € 39.25 |
| `A1` | € 40.80 |

## Apprenticeship

**professionalizzante_2_sotto** (type: `under_classification`)  
Destination levels: `B2`, `C1`, `C2`, `C3`  
under-level: `2`

**professionalizzante_1_sotto** (type: `under_classification`)  
Destination levels: `B2`, `C1`, `C2`, `C3`, `D1`  
under-level: `1`

**professionalizzante_0_sotto** (type: `under_classification`)  
Destination levels: `B2`, `C1`, `C2`, `C3`, `D1`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "industria-turistica-federturismo/seniority_cadence_unconfirmed · seniority · impact unknown · resolved"
    SENIORITY CADENCE (Art. 114, p. 91 of the 2016 definitive text): 'A tutto il personale verranno riconosciuti sei scatti triennali [...] Gli scatti triennali decorreranno dal primo giorno del mese immediatamente successivo a quello in cui si compie il triennio': 36 months, six increments; the renewal of 21 December 2024 does not amend art. 114.

    **Applies when:** `seniority` applies.

    **Remediation:** Resolved: six triennial increments (art. 114); read on 2026-11-06.

!!! note "industria-turistica-federturismo/seasonal_business_notice · termination_notice · impact yes · resolved"
    SEASONAL BUSINESSES (art. 331, PDF p. 202): 'Il periodo di preavviso per il personale assunto a tempo indeterminato nelle Aziende Stagionali è di quindici giorni.' A seasonal employer states EmployerProfile.options['seasonal_business'] = 'seasonal'; otherwise the notice of art. 138 applies.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: the employer option seasonal_business selects the 15 days of art. 331 (notice.seasonal_bands).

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
    A thirteenth or a fourteenth paid by a run of its own is contributed on its pay, and the ordinary run of the same month is still raised to the minimum daily pay of D.L. 463/1983 art. 7 c. 1 when it is below it. No source found says for every employee whether the extra month counts toward the minimum of the month it is paid in. Reading not taken: it counts, as INPS circ. 196/1995 says for the Fondo Volo, so all or part of the raise of the ordinary run is not due and the contributions shown are too high. The base of the run of the extra month is the same in both readings. Largest difference measured in 2026 (full time, no apprentices): sistemazioni-idraulico-forestali-impiegati level I1, June and December, 438 euros of base each, 38.72 for the worker and 112.26 for the employer.

    **Applies when:** `inps_employee` applies; the run takes the engine code path.

    **Remediation:** Closed as a declared reading, not by a source: general criterion for a silent text. The run of the extra month and the raised ordinary run carry the notice inps_minimum_base_extra_month, which does not block. An INPS text for every employee that counts the extra month in its month would lower the raise of the ordinary run. An adjustment and the ratei settled at termination stay blocked, since there the reading can move the base of the run.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| A1 and D2 confirmed at 01/05/2026. Intermediate levels derived via parametric ratio and independently verified to <EUR 0.02. | tabella_retributiva | 2025-01-01 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=H05B) |

??? note "Coverage notes"
    CCNL H05B — Federturismo Confindustria. Conglobated model. 9 levels: D2-D1-C3-C2-C1-B2-B1-A2-A1. Divisor 172, 14 months. Function allowances: A1+75 EUR, A2+70 EUR (14 months). Seniority 36-month cadence, max 6.
    
    INPS: uses 2026-terziario.json (TaxSector.TERZIARIO). Same classification as H052 turismo-federalberghi.
    
    SALARY VALUES: parametric derivation verified to <0.02 EUR accuracy across all levels. A1 and D2 taken directly from source; all others derived via stable level-coefficient ratios.
    
    PRE-2025 NOT MODELLED: the CCNL H05B renewal starts Jan 2025; series begins 2025-01-01. Prior CCNL salary tables exist but are out of scope for the current engine version (coverage starts at renewal date). This is a deliberate scope decision.
    
    APPRENTICESHIP (CCNL 14 November 2016, Art. 40, PDF p. 56): 'l’apprendista potrà essere inquadrato fino a due (2) livelli inferiori' to the destination and 'la retribuzione sarà corrispondente a quella minima contrattualmente prevista per tale livello di inquadramento'; the written contract states 'il livello di inquadramento iniziale e finale' (Art. 40, p. 55). Art. 40 bis (p. 57): destinations B2, C1, C2, C3 and D1 (ex 2°-6s), 36 months (D1 30). The text sets no step in time, so the caller picks the track of the individual contract: professionalizzante_2_sotto (not for D1, which has only D2 below), _1_sotto or _0_sotto; a classification changed during the apprenticeship is a new track from that date. The 2024 renewal (OCR searched) does not amend Artt. 40 and 40 bis.
    
    TRATTAMENTO INTEGRATIVO SPECIALE (L. 199/2025 art. 1 cc. 18-21): for the work of 1 January - 30 September 2026 of a worker who asked for it (PriorYearTaxFacts.special_supplement_requested) with 2025 employment income up to 40,000 EUR, in an employer of food service, tourism or thermal establishments (EmployerProfile.activity), the engine pays 15% of the gross pay of the night hours and of the holiday overtime (AdE circ. 26/E/2023 par. 2: 'calcolata sulla retribuzione lorda'), outside income, as a credit the employer recovers in F24 (capability special_supplement).
    
    PREMIO DI ANZIANITÀ of the hotels (Titolo X): art. 182 (PDF p. 160) abolishes the prize from 31 May 1986 and keeps it for the workers then in service; Allegato 9 (PDF p. 316) pays 1, 1.5, 2 and 3 monthly pays (the pay of art. 109) after 10, 15, 20 and 30 years of continuous service and, on a termination after the tenth year, "i ratei ulteriori maturati in frazione di anni". The renewal of 21 December 2024 leaves art. 182 and Allegato 9 untouched and keeps the agreement in force to 31 December 2027 (art. 152, PDF p. 37 of the renewal, scanned: "L’articolo 152 del CCNL Industria Turistica 14 novembre 2016 è sostituito dal seguente: “Il presente CCNL decorre dal 1° gennaio 2025 e, fatte salve le specifiche decorrenze espressamente previste per i singoli istituti, avrà termine il 31 dicembre 2027"; the quote is read from the OCR of the page). Every milestone of the protected cohort fell on or before 31 May 2016 (30 years from 31 May 1986 at the latest): no award falls due in the window of the engine. What can still arise is (a) an award of an earlier year left unpaid, a fact of the payroll history (ArrearsEvent, with the reference period of the year it fell due), and (b) the ratei on a termination, a sum paid once because of the termination (art. 17 c. 1 lett. a TUIR, taxed at the TFR rate of art. 19 c. 2). The text does not settle whether ratei accrue after the 30th year. The ratei of a termination are stated as ArrearsEvent with on_termination=True and the TFR rate as separate_tax_rate: taxed separately (art. 17 c. 1 lett. a TUIR), in the INPS base and, by the maintainer's decision of 2026-11-29, in the TFR base. New hires and recurring milestones are not paid.
    
    COMPARTI (artt. 81, 83, 86 of the parte generale hand the night and holiday rates to each special part): state EmployerProfile.subsector. strutture_alberghiere (Titolo X) and porti_turistici (Titolo XIII, which takes the hotel rules): night 24-6 25%, 12% for the role qualifica_notturna (Employment.roles must be stated), festività 20% (artt. 174, 176); imprese_viaggi_turismo (Titolo XI): festività 40% (art. 194), no ordinary night rate, and the only comparto with a trasferta allowance (art. 196); stabilimenti_balneari (Titolo XIV): festività 20% (art. 237), no ordinary night rate; pubblici_esercizi (Titolo XVI): night 25% and festività 20% for the staff paid a fixed pay (artt. 263, 265), the staff paid by the service percentage is not modelled; aria_aperta (Titolo XVII): night 25%, festività 20% (artt. 337, 339). The parchi (Titolo XII) set no night or holiday rate, and the aziende di intrattenimento (Titolo XV, PDF p. 212) count the hours from 20 to 6 as normal hours paid inside their table: no band, so the caller states the amount; so does a run that states no sub-sector. The Sunday allowance of art. 85 (10% of the hourly paga base nazionale conglobata) is of every comparto. Shift work: no allowance in the CCNL. The sickness and the work injury follow the comparto as well: the codes parchi and aziende_intrattenimento are there for them, and a run with no sub-sector has the rules of the hotels.
    
    TEXT NOT FOUND. An editorial site lists two agreements between the text of 14 November 2016 and the renewal of 21 December 2024. The one of 25 June 2019 is described by UILTuCS, which signed it (uiltucs.it, 26 June 2019), as an 'avviso comune' on the 'interventi normativi sulla stagionalità': requests to the Government on seasonal contracts, meant to become part of the renewal. The Bollettino ADAPT sums it up in the same way: no additional contribution on seasonal contracts, better cover for seasonal workers out of work, a longer season; no pay. The one of 5 August 2021 is on the bilateral body. Neither text was read: not at the CNEL (code H05B), nor on the sites of Federturismo and of the unions. The values of this file start in January 2025, from the renewal, which names the text of 2016 and keeps it in force (p. 37). Open item before production: read the agreement of 25 June 2019.
    
    PAY TABLES BY COMPARTO. imprese_viaggi_turismo has the table of the circular of 16 January 2025, p. 2: the same end value of the general one, reached later (December 2027). Three smaller tables have a code of their own, which keeps every other rule of its comparto: agenzie_viaggio_minori (art. 203, PDF p. 176: agencies that sell to the public, letter B of art. 2 of the L.R. Lombardia 39/1983), alberghi_minori (art. 178, p. 159: hotels with one or two stars, pensioni and locande) and aria_aperta_minori (art. 341, p. 255: campsites with up to 1.200 presenze-licenza). A cuoco, cameriere or barista of C3 in the last two has the full pay: state strutture_alberghiere or aria_aperta. A run with no sub-sector has the general table. The una tantum of 2025 (renewal, p. 38: 450 EUR, 320 for the travel firms) is not modelled.
    

## Raw data

The contract file this page is generated from: [`agreement/industria-turistica-federturismo.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/industria-turistica-federturismo.json).

## Usage example

```python
--8<-- "docs/examples/agreement/industria-turistica-federturismo/example.py"
```
