# CCNL Carta e Cartone — Aziende Industriali (Assocarta)

| | |
|---|---|
| **CNEL code** | `G022` |
| **Sector** | carta-cartone |
| **Family** | `carta-grafica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2026-02-10 |
| **Workers (est.)** | ~35k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Assocarta
    - Assografici
    - SLC-CGIL
    - Fistel-CISL
    - Uilcom-UIL
    - UGL-carta e stampa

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
| **Rule provenance** | 26 verified / 59 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-02-10 |
| **Last review** | 2026-12-25 |
| **Latest salary tranche** | 2028-09-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The minimi di stipendio (TEM + Elemento di Modernizzazione Contrattuale) of the 13 levels: the 1 July 2024 tranche against the table of the ipotesi of 28 July 2021, and the four tranches of the ipotesi of 10 February 2026 (1/4/2026, 1/1/2027, 1/1/2028, 1/9/2028) derived from its C1 increments and parameter scale; both texts as deposited at CNEL. | corrected | The four tranches of the 2026 renewal (52 periods) are corrected upward by the level's EMC: the file built them on the TEM-only minimo (C1 1835.11 + 125 = 1960.11), dropping the Elemento di Modernizzazione Contrattuale of EUR 20 at C1 (EUR 32.68 at Q, 13.07 at E) that the file's own 2024-07-01 value includes. The signed ipotesi of 10 February 2026 (CNEL 246200, 8-page scan read on the page images) neither abolishes nor conglobates the EMC (Art. 100 bis) and does not amend Art. 49, which defines the stipendio contrattuale as TEM + EMC; it only adds increments 'parametrati su livello C1' of 125 (aprile 2026), 45 (gennaio 2027), 45 (gennaio 2028) and 60 (settembre 2028), p. 8. The signatories' unitary communiqué of 10 February 2026 gives an overall increase of 14,8% (EUR 291 package, 275 on the minimi); ADAPT's analysis (not a signatory) gives +275 = 14,82% on the previous minimo, which is 275 / 1855.11 (with the EMC), not 275 / 1835.11 (14,99%). The values are derived as previous minimo + increment x parameter / 153, with the parameters of the Art. 48 table on p. 3 (Q 250 ... C1 153 ... E 100, the same scale as the 2021 table). On 1/4/2026 the difference from the file equals the level's EMC (e.g. C1 1960.11 -> 1980.11, Q 2882.91 -> 2915.59, B2S +23.82 against an EMC of 23.80 because of a 2-cent rounding in the file's TEM base); on the later dates it also includes the reparametrisation error below. C1 differs by exactly 20.00 on all four dates.<br>The future tranches of the file (1/1/2027, 1/1/2028, 1/9/2028) were also reparametrised on the ratio of the 2026 minimi (level / C1) instead of the contractual parameter scale (level / 153): e.g. Q +66.19 instead of 45 x 250/153 = 73.53 on 1/1/2027, E +33.44 instead of 29.41; the error grows with the distance from C1 and reaches -0.37 net at E on 1/9/2028 after the EMC offset. The derivation uses the parameter scale the ipotesi refers to.<br>Ipotesi 28 luglio 2021 (CNEL 138131, p. 46, table image): the 'Minimi dal 1.7.2024' column (TEM + EMC cumulated) matches 12 of the 13 file values; C1S is 1.924,37 against 1924.38 in the file and is corrected.<br>The coverage note of the file (EMC 'absorbed' into the 2026 paga base, net +105 at C1) is not supported by the signed text and will contradict the corrected values: the maintainer must rewrite it (base_salary = TEM + EMC throughout).<br>The ruleset now names the CNEL deposit of the text signed by Assocarta, Assografici, SLC-CGIL, Fistel-CISL, Uilcom-UIL and UGL carta e stampa: source_type contracting_party.<br>Corrected to the printed table: C1S 2024-07-01: 1924.38 -> 1924.37; Q 2026-04-01: 2882.91 -> 2915.59; Q 2027-01-01: 2949.10 -> 2989.12; Q 2028-01-01: 3015.29 -> 3062.65; Q 2028-09-01: 3103.54 -> 3160.69; AS 2026-04-01: 2873.55 -> 2906.09; AS 2027-01-01: 2939.52 -> 2979.33; AS 2028-01-01: 3005.49 -> 3052.57; AS 2028-09-01: 3093.45 -> 3150.22; A 2026-04-01: 2521.80 -> 2549.50; A 2027-01-01: 2579.70 -> 2611.85; A 2028-01-01: 2637.60 -> 2674.20; A 2028-09-01: 2714.79 -> 2757.34; B1 2026-04-01: 2292.49 -> 2317.07; B1 2027-01-01: 2345.12 -> 2372.36; B1 2028-01-01: 2397.75 -> 2427.65; B1 2028-09-01: 2467.92 -> 2501.38; B2S 2026-04-01: 2234.61 -> 2258.43; B2S 2027-01-01: 2285.91 -> 2311.96; B2S 2028-01-01: 2337.21 -> 2365.49; B2S 2028-09-01: 2405.61 -> 2436.86; B2 2026-04-01: 2159.89 -> 2182.63; B2 2027-01-01: 2209.48 -> 2233.81; B2 2028-01-01: 2259.07 -> 2284.99; B2 2028-09-01: 2325.19 -> 2353.23; C1S 2026-04-01: 2034.87 -> 2055.91; C1S 2027-01-01: 2081.59 -> 2103.26; C1S 2028-01-01: 2128.31 -> 2150.61; C1S 2028-09-01: 2190.60 -> 2213.75; C1 2026-04-01: 1960.11 -> 1980.11; C1 2027-01-01: 2005.11 -> 2025.11; C1 2028-01-01: 2050.11 -> 2070.11; C1 2028-09-01: 2110.11 -> 2130.11; C2 2026-04-01: 1826.94 -> 1845.10; C2 2027-01-01: 1868.88 -> 1885.98; C2 2028-01-01: 1910.82 -> 1926.86; C2 2028-09-01: 1966.74 -> 1981.37; C3 2026-04-01: 1732.11 -> 1748.97; C3 2027-01-01: 1771.88 -> 1786.91; C3 2028-01-01: 1811.65 -> 1824.85; C3 2028-09-01: 1864.67 -> 1875.44; D1 2026-04-01: 1656.25 -> 1672.07; D1 2027-01-01: 1694.27 -> 1707.66; D1 2028-01-01: 1732.29 -> 1743.25; D1 2028-09-01: 1782.99 -> 1790.70; D2 2026-04-01: 1561.08 -> 1575.58; D2 2027-01-01: 1596.92 -> 1608.23; D2 2028-01-01: 1632.76 -> 1640.88; D2 2028-09-01: 1680.55 -> 1684.41; E 2026-04-01: 1456.61 -> 1469.67; E 2027-01-01: 1490.05 -> 1499.08; E 2028-01-01: 1523.49 -> 1528.49; E 2028-09-01: 1568.08 -> 1567.71. |
| 2026-10-31 | claude-opus-5-5 (ai) | The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text. | corrected | Art. 70 of the 2021 renewal (CNEL 138131, pp. 40-42) and Art. 89 of the impiegati: comporto 12 months, 180 days of 100% of the net pay and 6 months of 50%, all counted over the 36 months before each day of absence. The file kept 180 days of one illness: corrected to a cumulation over three years. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:rest_day], bands[3:sunday], bands[4:day_shift], bands[5:night_shift].<br>Left out: travel: kind expenses_only applied by hand. |
| 2026-11-28 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Arts. 49 and 100 bis of the CCNL of 2021 (CNEL 138131) against the signed ipotesi of 10/02/2026 (CNEL 246200), read in full by sha256, and the unitary communiqué. | confirmed | The EMC stays in the minimi: no clause of the renewal absorbs it. The residual is resolved. |
| 2026-12-17 | claude-opus-5-5 (ai) | Art. 31 and art. 95 of the 2021 text (IPSOA reproduction) by sha256; the ipotesi of 10 February 2026 (CNEL 246200) by OCR, for work_rules.notice. | corrected | Art. 31 bands encoded as derived: the full text is a third-party reproduction, the 2026 renewal an ipotesi that leaves arts. 31 and 95 unchanged. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 11 of the 2021 text (IPSOA reproduction) by sha256, for work_rules.union_dues; the ipotesi of 10 February 2026 (CNEL 246200) checked by OCR for amendments. | corrected | The union dues of art. 11 were missing: 1% of the contractual salary each month, encoded as derived (third-party reproduction). |
| 2026-12-23 | claude-opus-5-6 (ai) | 4 October in the ipotesi of 10 February 2026, PDF pp. 1 and 4 (page images). | confirmed | 4 October searched on 23 December 2026: the ipotesi of 10 February 2026 (CNEL G022, 246200, PDF p. 4, sha256 6568c6df...) adds '4 ottobre' to the list of art. 43, 'per il ciclo continuo può essere sostituito con la giornata di Pasqua a livello aziendale'. It applies 'all'atto della firma definitiva', which was not found: the day stays out until then. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 21, PDF p. 35 and 36, and art. 41 of the renewal of 2026, p. 3 (page images); art. 49, p. 151 (text layer). | corrected | Overtime on a holiday was 80%, the rate of the Sunday with the rest on another day: 55%.<br>Overtime on that Sunday was 30%: 80%.<br>Overtime on a holiday at night had no rate and was refused: 55%.<br>30% by day and 55% at night match.<br>Not modelled: the minimum of three and four hours of the overtime apart from the normal time. |
| 2026-12-25 | claude-opus-5-6 (ai) | The sick days that count for the comporto and the pay: art. 70 of the signed renewal of 2021, p. 42, and the article of the impiegati of the printed text, p. 88 (page images). | corrected | The hospital stays, the therapies and the absences over a month (90 days at most) counted like the others: now out of both counts.<br>The absences of up to 3 days counted once: now twice from the fifth.<br>The half pay of the second six months topped up INPS: it is owed on the days INPS does not pay.<br>The sha256 of the renewal of 2021 in the review of 31 October 2026 was not that of the decoded PDF: corrected. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Q — executive manager, maximum technical or managerial responsibility | € 3,160.69 | 2028-09-01 |
| `AS` | AS — special level, senior technical manager | € 3,150.22 | 2028-09-01 |
| `A` | A — 6th category worker, production process supervisor | € 2,757.34 | 2028-09-01 |
| `B1` | B1 — 5th category worker, highly qualified technician | € 2,501.38 | 2028-09-01 |
| `B2S` | B2S — 4th category worker (super), plant-responsible technician | € 2,436.86 | 2028-09-01 |
| `B2` | B2 — 4th category worker, technician with advanced specialisation | € 2,353.23 | 2028-09-01 |
| `C1S` | C1S — 3rd category worker (super), highly specialised operator | € 2,213.75 | 2028-09-01 |
| `C1` | C1 — 3rd category worker (higher grade), specialised operator | € 2,130.11 | 2028-09-01 |
| `C2` | C2 — 3rd category worker, assigned to specialised processing | € 1,981.37 | 2028-09-01 |
| `C3` | C3 — 3rd category worker, assigned to semi-specialised processing | € 1,875.44 | 2028-09-01 |
| `D1` | D1 — 2nd category worker (higher grade), qualified operator | € 1,790.70 | 2028-09-01 |
| `D2` | D2 — 2nd category worker, auxiliary machinery operator | € 1,684.41 | 2028-09-01 |
| `E` | E — 1st category worker, simple and executive tasks | € 1,567.71 | 2028-09-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 15.49 |
| `AS` | € 15.49 |
| `A` | € 15.49 |
| `B1` | € 13.94 |
| `B2S` | € 13.69 |
| `B2` | € 13.69 |
| `C1S` | € 13.43 |
| `C1` | € 13.43 |
| `C2` | € 13.17 |
| `C3` | € 12.91 |
| `D1` | € 12.39 |
| `D2` | € 11.88 |
| `E` | € 11.62 |

## Apprenticeship

**triennale** (type: `percentage`)  
Destination levels: `C3`, `C2`, `C1`, `C1S`, `B2`, `B2S`, `B1`, `A`  
percentage: 0.95

**biennale_categoria_D** (type: `percentage`)  
Destination levels: `D2`, `D1`  
percentage: 0.95

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "carta-cartone-assocarta/emc_absorption_unconfirmed · base_salary · impact unknown · resolved"
    EMC CHECK: art. 49 of the CCNL of 2021 defines the stipendio as 'i valori del TEM e dell'Elemento di Modernizzazione Contrattuale dei minimi tabellari' (CNEL 138131, p. 44), and art. 100 bis keeps the EMC as a voce of the minimi. The signed ipotesi of 10/02/2026 (CNEL 246200, read in full, 8 pages by OCR) sets increments of the minimi and amends neither article; its only 'assorbono' is the coverage of the months of vacanza contrattuale. The unitary union communiqué of 10/02/2026 gives 275 of the 291 euro to the minimi tabellari. The 2026-2028 minimi are the minimi of 2024, EMC included, plus those increments: the model holds.

    **Applies when:** `base_salary` applies; from 2026-04-01.

    **Remediation:** Resolved on 2026-11-28: the signed renewal read in full has no clause absorbing or abolishing the EMC (sources in review 2026-11-28-ai-carta-emc).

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
| https://www.lexplain.it/tabelle-retributive-ccnl-carta-industria-anno-2024-e-precedenti/ | tabella_retributiva | 2024-07-01 | [↗](https://www.lexplain.it/tabelle-retributive-ccnl-carta-industria-anno-2024-e-precedenti/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx | tabella_retributiva | 2026-04-01 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx) |
| https://www.pisacaneboxes.com/wp-content/uploads/2022/02/ccnl-carta-industria2022.pdf | altro | 2021-07-28 | [↗](https://www.pisacaneboxes.com/wp-content/uploads/2022/02/ccnl-carta-industria2022.pdf) |
| https://www.zetaservice.com/wp-content/uploads/2026/02/RINNOVO-CCNL-CARTA-AZIENDE-INDUSTRIALI-G022.pdf | altro | 2026-02-10 | [↗](https://www.zetaservice.com/wp-content/uploads/2026/02/RINNOVO-CCNL-CARTA-AZIENDE-INDUSTRIALI-G022.pdf) |

??? note "Coverage notes"
    SALARY MODEL: base_salary is the stipendio of Art. 49, TEM + EMC (Elemento di Modernizzazione Contrattuale, EUR 20.00 at C1, parametrised). 2024-07-01: column 'Minimi dal 1.7.2024' of the ipotesi of 28/07/2021 (CNEL G022, deposit 138131, p. 46), which already includes the EMC. 2026-04-01 to 2028-09-01: previous minimo + the C1 increments of the ipotesi of 10/02/2026 (CNEL deposit 246200, p. 8: 125, 45, 45, 60) reparametrised by level parameter / 153 (Art. 48 table, p. 3). The 2026 ipotesi neither abolishes nor conglobates the EMC (Art. 100 bis) and keeps Art. 49 in force, so the EMC stays in base_salary; fixed_allowances=[] for all levels.
    
    FUTURE TRANCHES: +45 EUR at C1 from 01.01.2027, +45 from 01.01.2028, +60 from 01.09.2028 confirmed from rinnovo 10.02.2026 (zetaservice PDF). Per-level amounts are parametrically derived: each level increment = C1_increment × (level_2026-04-01 / C1_2026-04-01), rounded to cent. Math-verified all 13 levels × 3 tranches: all within ±0.02 EUR of parametric formula — consistent with the conglobated coefficient scale of the 2026 rinnovo.
    
    HOURLY DIVISOR: 173 (40h/week, Art. Orario di Lavoro CCNL 28/07/2021; confirmed ilccnl.it).
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Source: CCNL 28/07/2021 Art. Tredicesima mensilità. Quattordicesima not provided.
    
    SENIORITY: biennale (24 months), max 5 scatti. Per-level amounts from CCNL 28/07/2021 Art. Aumenti periodici di anzianità (pisacaneboxes.com PDF, verified). Amounts unchanged in rinnovo 10/02/2026.
    
    APPRENTICESHIP professionalizzante, percentage type (CCNL 28/07/2021 Art. Apprendistato professionalizzante, pisacaneboxes.com PDF): track 'triennale' (36 months, 6 semesters 70/75/80/85/90/95%) for destination levels C3, C2, C1, C1S, B2, B2S, B1, A; track 'biennale_categoria_D' (24 months, 6 quadrimestri with the same percentages) for D2 and D1. E, AS and Q are not apprenticeship destinations. The final 95% period is open-ended: after the contractual duration the worker is qualified and paid at 100% as a permanent employee.
    
    INPS: reuses 2026-industria.json (Confindustria/CIGO). Assocarta is a Confindustria federation; CIGO applicable per D.Lgs. 148/2015.
    
    APPRENTICE SENIORITY (Art. 18 e), p. 13 of the CCNL 28 July 2021): the seniority for the aumenti periodici runs from the conversion of the apprenticeship; no increment during it (seniority_increments.apprentice_amount 0.00).
    
    TERMINATION NOTICE (art. 31, derived): groups A (with Q by art. 95), B, C, D-E by service up to or over 5 years, from the 1st or the 15th of the month, in the TFR base. Read from an IPSOA reproduction of the 2021 text; the 2026 ipotesi does not amend it. Derived until the signed text (maintainer decision of 2026-12-17).
    

## Raw data

The contract file this page is generated from: [`agreement/carta-cartone-assocarta.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/carta-cartone-assocarta.json).

## Usage example

```python
--8<-- "docs/examples/agreement/carta-cartone-assocarta/example.py"
```
