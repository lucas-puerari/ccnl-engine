# CCNL Trasporto Aereo — Gestori Aeroportuali

| | |
|---|---|
| **CNEL code** | `I810` |
| **Sector** | trasporto aereo |
| **Family** | `trasporti-logistica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-06-04 |
| **Workers (est.)** | ~40k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Assaeroporti — Associazione Italiana Gestori Aeroporti
    - FILT-CGIL — Federazione Italiana Lavoratori Trasporti
    - FIT-CISL — Federazione Italiana Trasporti
    - Uiltrasporti
    - UGL Trasporto Aereo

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
| **Rule provenance** | 67 verified / 39 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-06-04 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-07-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. G29 - Tredicesima mensilità (p. 43): "Le frazioni di mese pari o superiori a 15 giorni saranno considerate come mese intero.". Match: at_least 15. |
| 2026-11-05 | claude-opus-5-5 (ai) | Artt. G6 and G23 of the 2025-2027 text (PDF pp. 40-41, 71, 82) and G6 of the 2025 text (p. 20), text layer. | confirmed | Level 9 has no amount in G23 and no worker stays there two years: 6 months under the 2025 G6, no classification at level 9 from 1 March 2026. The 0.00 of the file is the text. |
| 2026-11-07 | claude-opus-5-5 (ai) | The monthly values of the levels against the Parte specifica Gestori aeroportuali of 4 June 2025 (text layer). | confirmed | 66 printed monthly values found verbatim in the text and marked verified; 55 allowance values computed from a clause (maneggio denaro, contributo DPI) are not printed and keep their provenance. |
| 2026-11-08 | claude-opus-5-5 (ai) | Artt. G24-G26 daily presence allowances, 2025 and 2026 PDF pp. 41-42, text layers and SHA256 checks. | confirmed | G24: 2.73 and 3.97 per actual day, both increased by 3.00 from 1 July 2025; excluded from TFR, included in holiday pay from that date.<br>G25: 0.26 per shift-presence day, absorbed by the existing company allowance at the two named employers. G26: 0.21 up to 20 km and 0.26 beyond 20 km per airport-presence day. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. G34 points 6, 9 and 10, 2025 cached PDF pages 45-46; hospital exclusion and qualifying illnesses. | confirmed | Point 6 excludes hospital days from both counts and certified continuous convalescence up to 120 days overall.<br>Point 9 triples the overall limit for documented oncological illness, multiple sclerosis or muscular dystrophy.<br>Point 10 requires previously attested disability for the 30% increase. Convalescence and disability remain limited. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (Art. G14, comma 16, PDF p. 32): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant CONTINGENZA = true: Indennità di contingenza inclusa espressamente tra gli istituti percentualmente ridotti.<br>apprenticeship_pct_relevant CONTRIBUTO_DPI = false: Contributo condizionato al mancato servizio aziendale di lavaggio, non nella base percentuale: dovuto intero se spettante.<br>apprenticeship_pct_relevant IND_MANEGGIO_DENARO = true: Indennità del 10% calcolata anche su minimo e contingenza del livello effettivo: la base dell’apprendista è ridotta.<br>Clause: 16. Agli apprendisti si riconoscono gli istituti previsti dal presente CCNL, in quanto applicabili e, per
quanto concerne la retribuzione mensile, la stessa viene determinata applicando le percentuali di cui
alla tabella sotto riportata ai seguenti istituti: minimi tabellari in vigore, indennità di contingenza e
livello inquadramentale tempo per tempo previsto sulla base della legge e degli iter p |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night_shift], bands[1:night], bands[2:night_holiday_shift], bands[3:sunday], bands[4:holiday], bands[5:rest_day], bands[6:day_shift].<br>Left out: travel: kind share applied by hand. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. G34 points 6, 9, 10 and 12, Artt. G18, G24 and G25 of the Parte specifica of 4 June 2025, and the verbale of 23 March 2026 with the new Art. G6 and the G20 table of the 2025-2027 text, text layer. | corrected | G34 point 9 triples the limits 'aventi effetti sia sulla conservazione del posto di lavoro che sul relativo trattamento economico': the full pay of a qualifying illness is 549 days, not 183.<br>G34 point 6 leaves the certified continuous convalescence after a stay out of both counts up to 120 days: modelled per convalescence, the days past 120 counted (worker-favourable reading of 2026-12-07).<br>G34 point 10 raises both limits by 30% for absences attributable to a disability attested beforehand: 238 and 475 days, rounded up.<br>G24 c. 4 adds the daily allowance to the pay of each day of ferie taken from 1 July 2025 and to each residual day paid at the end of the employment; G25 is absorbed at SEA and Aeroporto FVG by a company allowance the caller states.<br>The verbale of 23 March 2026 renames the profiles and shortens the attestazione paths; levels and the G20 amounts are unchanged.<br>G31 c. 4 pays 10% of the hourly quota of minimo and contingenza for each hour of travel outside the working hours; no diaria, the costs refunded by company rules; not in the TFR (G19 c. 4). |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of art. G38 (days per year of service, minimum, maximum, halves on resignation, start) against the 2025-2027 Parte specifica of March 2026. | confirmed | Art. G38 (p. 48): "giorni 20 per ogni anno di anzianità, con un minimo di 2 mesi ed un massimo di 8 mesi per i livelli 1S, 1, 2A e 2B" and "un minimo di 1 mese ed un massimo di 7 mesi per gli altri livelli"; the part year in twelfths, a part month of 15 days a whole month; resignation halved; terms from the middle or the end of the month. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. G22 (PDF p. 39) and G37 ter (pp. 47-48): on how many months the EDR and the contribution for the washing of the DPI are paid, and which institutes count them. | corrected | The contribution was in the notice indemnity, in the pay of the leave left and in the daily quota of an absence or a sickness: it 'non inciderà in alcun modo sul calcolo di tutti gli istituti indiretti e differiti, contrattuali e legali'. It is now out of all of them.<br>The EDR was paid on 14 months and counted in the leave and notice indemnities and in the daily quota of an absence or a sickness: art. G22 c. 1 pays it 'per 12 mensilità annue e senza effetti sugli altri istituti/elementi retributivi contrattuali o di legge, fatta eccezione per il TFR'. It is now on 12 months and in the TFR alone.<br>The daily quota of a holiday on a Sunday held them too: now left out.<br>The hourly base held them too: now left out. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. G15 c. 10, G17, G19, G27, G28, G29, G30 and G38 (PDF pp. 34-48), read whole: which institutes count the cash handling allowance. | corrected | The allowance was paid on 14 months and counted in the hourly base and in the quota of a holiday on a Sunday. Art. G19 c. 3 (p. 37) closes the 'retribuzione mensile di fatto': 'è costituita dallo stipendio di fatto (minimo tabellare più aumenti periodici di anzianità più eventuali aumenti di merito o altre eccedenze sul minimo tabellare) e dalla contingenza'. The monthly pay of c. 1, which art. G28 divides by 26 and by 173, has the same elements. The article puts the 'eventuali ulteriori indennità' apart (c. 2 c). It is now on 12 months and out of the two quotas.<br>Level 5: 14th of June 2026 1753.58 and no longer 1928.94; 13th of December 2026 1810.17 and no longer 1991.19; hourly base from January to June 2026 10.14 and no longer 11.15; Sunday quota of November 2026 69.62 and no longer 76.58; monthly pay of the notice indemnity in March 2026 2221.20 and no longer 2250.43; TFR of that last month 296.21 and no longer 308.32.<br>It stays in the TFR base and, without ratei, in the leave and notice indemnities. The daily quota of a sickness is left as it was, 370.95 for five days in March 2026 where the text gives 337.23: see the provenance.<br>Notice: the opposite reading of art. G38 c. 9 on the TFR is now in the provenance; the value is unchanged. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the text alone: on how many months the EDR, the contribution for the washing of the DPI and the cash handling allowance are paid and which institutes count them. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text. | flagged | EDR, art. G22: confirmed. 12 months, in the TFR, out of the 13th, the 14th, the daily and hourly quotas, the Sunday quota, the leave, the sickness and the notice indemnity.<br>Cash handling allowance: out of the hourly and daily quotas by arts. G28 and G19 (the run still counts it in the daily quota of a sickness) and out of the Sunday quota. For the 13th and the 14th the model leaves open that the allowance be paid in them as an indemnity of its own (art. G19 c. 2 c): no clause does so. It also leaves open the TFR (a fixed amount, paid while the duty lasts), the notice indemnity, the leave and the sickness.<br>Contribution for the DPI: the text gives a monthly amount and not the number of months; its exclusion from the TFR is read in 'istituti indiretti e differiti'.<br>Open: art. G38 c. 9 counts the notice paid in lieu 'nell'anzianità agli effetti del TFR', which speaks of the service and not of the pay: the file reads the indemnity in the TFR base. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. G22 on the EDR (p. 39) and art. G37 ter on the contribution for the DPI (p. 47). Whether each is owed in a month wholly without pay. | corrected | EDR: It stays in a month wholly without pay (owed_without_pay): the clause owes it 'non legati alla presenza, per 12 mensilità annue'. On the other reading, that presence is one thing and a suspended contract another, that month pays none of its 27.23 to 59.93 by level.<br>CONTRIBUTO_DPI: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 10.00. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. G15, PDF p. 34 (page image); artt. G17 and G19, p. 35 and 38 (text layer). | corrected | Overtime on a holiday or a rest day was 30%, the rate of the feriale day not worked: 45%.<br>Overtime at night had no rate and was refused: 45%.<br>Overtime on the feriale day not worked was 25%: 30%.<br>No rule said that the aumenti di merito enter the hour, and a worker with one was refused.<br>25% and the 45% of a holiday night match.<br>Not modelled: the four hours paid for a call after the end of the day (c. 9). |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the cash allowance belongs to a common job of the level. | corrected | Art. G27 (p. 42): the worker 'la cui normale mansione consista nel maneggio di denaro'. The cassiere is at levels 6, 5 and 4 and the cassiere operativo at 7 and 6 (pp. 16-17, notes 8 and 13 of p. 19); the addetti di scalo of level 3 do 'operazioni di cassa' (p. 15). The block stays there.<br>At the levels 9, 8, 2B, 2A, 1, 1S a run without the roles has a notice in place of a block. No amount changes. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1S` | Livello 1S — Quadri | € 2,174.53 | 2027-07-01 |
| `1` | Livello 1 | € 1,973.18 | 2027-07-01 |
| `2A` | Livello 2A | € 1,804.05 | 2027-07-01 |
| `2B` | Livello 2B | € 1,691.30 | 2027-07-01 |
| `3` | Livello 3 | € 1,570.49 | 2027-07-01 |
| `4` | Livello 4 | € 1,417.47 | 2027-07-01 |
| `5` | Livello 5 | € 1,336.93 | 2027-07-01 |
| `6` | Livello 6 | € 1,256.39 | 2027-07-01 |
| `7` | Livello 7 | € 1,127.53 | 2027-07-01 |
| `8` | Livello 8 | € 1,014.78 | 2027-07-01 |
| `9` | Livello 9 | € 805.38 | 2027-07-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 8 increments

| Level | Increment (monthly) |
|---|---:|
| `1S` | € 37.29 |
| `1` | € 34.45 |
| `2A` | € 32.18 |
| `2B` | € 30.47 |
| `3` | € 29.33 |
| `4` | € 27.42 |
| `5` | € 26.65 |
| `6` | € 25.31 |
| `7` | € 24.22 |
| `8` | € 22.67 |
| `9` | € 0.00 |

## Apprenticeship

**professionalizzante_18m** (type: `percentage`)  
Destination levels: `9`, `8`, `7`, `6`, `5`, `4`, `3`, `2B`, `2A`, `1`  
percentage: 0.90

**professionalizzante_24m** (type: `percentage`)  
Destination levels: `9`, `8`, `7`, `6`, `5`, `4`, `3`, `2B`, `2A`, `1`  
percentage: 0.95

**professionalizzante_36m** (type: `percentage`)  
Destination levels: `9`, `8`, `7`, `6`, `5`, `4`, `3`, `2B`, `2A`, `1`  
percentage: 0.95

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "trasporto-aereo-assaeroporti/level_9_seniority_zero · seniority · impact unknown · resolved"
    LEVEL 9 SENIORITY (G23 c. 4, pp. 40-41 of the 2025-2027 text of March 2026): the table of the increments stops at level 8, and none accrues at level 9: the G6 of 4 June 2025 kept a worker at level 9 for 6 months before level 8 (p. 20 of the 2025 text: 'inizialmente assegnato al livello 9 e, dopo 6 mesi di servizio, al livello 8'), short of the biennio of G23 c. 1; the G6 in force from 1 March 2026 (verbale 23 marzo 2026, p. 71) makes level 9 'non utilizzabile ai fini inquadramentali' (p. 82). The amount 0.00 stands.

    **Applies when:** `seniority` applies; level in 9.

    **Remediation:** Resolved: level 9 accrues no increment (6 months at level 9 under the 2025 G6, no classification at level 9 from 1 March 2026), read on 2026-11-05.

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
| CCNL Trasporto Aereo — Parte Specifica Gestori Aeroportuali. Salary tables Art. G20–G22, seniority Art. G23, hourly divisor Art. G28, additional months Art. G29–G30, apprenticeship Art. G14. | altro | 2025-06-04 | [↗](https://assaeroporti.com/wp-content/uploads/2025/06/CCNL-Parte-Specifica-versione-accessibile.pdf) |
| Assaeroporti CCNL landing page confirming CNEL code I810 and contract scope (Quadri, Impiegati, Operai delle Aziende di Gestione Aeroportuale). | altro | 2025-06-04 | [↗](https://assaeroporti.com/ccnl-del-trasporto-aereo/) |
| CCNL Trasporto Aereo, Parte Specifica Gestori Aeroportuali 2025-2027 (March 2026 text): verbale di accordo of 23 March 2026 and the new Art. G6, G20 tables, G34 sickness. | altro | 2026-03-23 | [↗](https://assaeroporti.com/wp-content/uploads/2026/03/CCNL-2025-2027-accessibile.pdf) |

??? note "Coverage notes"
    APPRENTICESHIP TRACKS. Art. G14 §16 defines three professionalising tracks (18m, 24m, 36m) with percentage tables by semester. All three are implemented. Art. G14 does not restrict which track applies per destination level; employers and workers choose the duration per PFI. When calling compute() with Apprentice for any covered level, set Apprentice.track to 'professionalizzante_18m', 'professionalizzante_24m', or 'professionalizzante_36m'. Source: CCNL Parte Specifica Gestori Aeroportuali (assaeroporti.com, 04/06/2025), Art. G14 §16 table.
    
    EDR APPRENTICESHIP EXEMPTION. Art. G14 §16 limits the apprenticeship percentage to 'minimi tabellari in vigore, indennità di contingenza'. EDR (Art. G22) is not listed and is therefore paid at full value for apprentices. Modelled via apprenticeship_pct_relevant=false on all EDR allowances.
    
    SENIORITY CAP: maximum_count=8, as per 2025 rinnovo (signed 04/06/2025, FILT-CGIL comunicato) which recognized the 8th scatto from 01/01/2026 for all workers with ≥16 years seniority. Pre-1993 employees with 16+ years already captured under this rule. The engine ages the recognised seniority of the worker (Employment.seniority, a SeniorityFact as of a date), so the 8th biennial scatto matures after 16 years like the others. (review of 2026-10-30)
    
    APPRENTICE SENIORITY (Art. G14 c. 7, p. 31 of the Parte specifica): half of the apprenticeship counts for the aumenti periodici of the confirmed apprentice; no increment during it (seniority_increments.apprentice_amount 0.00).
    
    TERMINATION NOTICE: art. G38 is twenty days for each year of service within a minimum and a maximum in months, counted as 30 days each; a part of a day is rounded up on a dismissal and down on a resignation, an assumption the text does not settle.
    
    CASH HANDLING ALLOWANCE AND SICKNESS (arts. G27, G28 and G34): the daily quota of a sickness still counts the allowance, 370.95 at level 5 for five days of March 2026 where the pay of art. G19 c. 1 gives 337.23; at full sick pay the deduction and the top-up offset each other.
    
    DAILY PRESENCE ALLOWANCES (Artt. G24-G26, Parte specifica of 4 June 2025, https://assaeroporti.com/wp-content/uploads/2025/06/CCNL-Parte-Specifica-versione-accessibile.pdf, sha256 a9ea5e4a0d7c90bd3566c2858e2bdec2561f31824fa1710aadb996dd219465de, PDF pp. 41-42): the sourced rates are paid per stated presence day in regular runs, selected by shift, airport-distance and company-absorption role facts. G24 c. 4: 'A decorrere dal 1° luglio 2025 le indennità di cui ai commi 1 e 2 concorrono alla determinazione della retribuzione dei giorni di ferie': from that date the G24 rate of the worker is also paid on each working day of ferie taken in the month (LeaveTakenEvent of the ferie bucket, counted on the worker's own week as G18 counts the ferie: 20 days on five, coefficient 1.2 on six), never on a day already counted as presence; excluded from the TFR (c. 3). The indemnity of the ferie not taken at the end of the employment takes it too, the rate added to each residual day (SettlementTerms.ferie_day_extra): c. 3 makes the allowance 'omnicomprensiva' of the indirect institutes and c. 4 lifts that for 'la retribuzione dei giorni di ferie' 'nel rispetto dei principi europei e nazionali di riferimento', under which the indemnity in lieu equals the pay of the ferie (maintainer decision of 2026-12-07, general criterion: worker-favourable reading). The indemnity enters the TFR base whole, as the CCNL treats it; its G24 share, at most 23 x 6.97 = 160.31, is not taken out of it. G25 Nota a verbale: 'Per le Società SEA e Aeroporto Friuli Venezia Giulia S.p.A., l'indennità di cui al presente articolo si intende assorbita nella corrispondente indennità aziendale già in atto': the national 0.26 is not paid there (role shift_allowance_absorbed) and the company allowance, set by the company agreement and not by this CCNL, is stated by the caller as an individual element (Employment.individual_elements), the closest existing input (maintainer criterion of 2026-12-07 on rare cases). The G20 one-off of July 2025 precedes the engine window; G27 cash handling and G37 ter DPI are role allowances.
    
    ART. G6 RECLASSIFICATION (verbale di accordo of 23 March 2026 and the new Art. G6, CCNL 2025-2027 text of March 2026, https://assaeroporti.com/wp-content/uploads/2026/03/CCNL-2025-2027-accessibile.pdf, sha256 350fe520f50eda3ac9cf61b4c4ae0d820b0e483332bdc354f8c9944646048c7b): point 1, 'A partire dal 1° marzo 2026 l’art. G6 allegato al presente verbale sostituisce la versione dell’art. G6 sottoscritta il 4 giugno 2025' (PDF p. 71); point 3, the new system 'non comporta una modificazione delle mansioni già assegnate al personale né introduce modifiche di inquadramento per le figure professionali già presenti nel sistema di inquadramento, trattandosi di una mera variazione delle relative denominazioni (naming)' (p. 71). The levels stay 1S, 1, 2A, 2B and 3 to 9 (p. 73), level 9 'non utilizzabile ai fini inquadramentali ma esclusivamente per l’applicazione dei parametri di cui all’articolo G20' (p. 82), and the G20 table of the 2026 text (p. 38) prints the same amounts as the 2025 one: no level code or salary value changes. The shorter attestazione paths of point 5 (p. 82, from 1 March 2026, earlier months counted, effects never before that day, p. 72) depend on the job title and the months already served in it: the caller states the level reached and the date of the change (Employment.level_code, EmploymentChange.level_code and effective_on), the closest existing input (maintainer criterion of 2026-12-07 on rare cases and minimal caller input). Hourly divisor 173 from Art. G28 (p. 42); the text prints no hourly column.
    
    SICKNESS (Art. G34 points 6, 9 and 10, Parte specifica of 4 June 2025, https://assaeroporti.com/wp-content/uploads/2025/06/CCNL-Parte-Specifica-versione-accessibile.pdf, sha256 a9ea5e4a0d7c90bd3566c2858e2bdec2561f31824fa1710aadb996dd219465de, PDF pp. 45-46): hospital days are left out of both counts; 'il periodo di convalescenza continuativa successiva al ricovero ospedaliero, anche se trascorso senza ricovero, parimenti non viene preso in considerazione per il periodo di comporto e per gli aspetti retributivi, purché debitamente certificato dal proprio medico di base e a condizione che non superi complessivamente la durata di 120 giorni' (point 6): the caller states the certified convalescence (SicknessEpisode.convalescence) and its first 120 days are left out, the days past them counted (maintainer decision of 2026-12-07, general criterion: worker-favourable reading). Point 9 triples both limits for documented oncological illness, multiple sclerosis and muscular dystrophy (1095 days of comporto, 549 at full pay). Point 10: 'Ove, invece, le assenze siano riconducibili a condizioni qualificabili come disabilità ai sensi della normativa europea e nazionale di riferimento, i limiti complessivi di assenza di cui ai punti 6 e 8 sono aumentati del 30%, a condizione che la disabilità sia preventivamente attestata': an episode of SeriousIllnessKind.attested_disability has 238 days of full pay and 475 of comporto (183 and 365 plus 30%, rounded up). The 12-month unpaid aspettativa of point 12 pays nothing.
    

## Raw data

The contract file this page is generated from: [`agreement/trasporto-aereo-assaeroporti.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/trasporto-aereo-assaeroporti.json).

## Usage example

```python
--8<-- "docs/examples/agreement/trasporto-aereo-assaeroporti/example.py"
```
