# CCNL per i lavoratori delle Banche di Credito Cooperativo, Casse Rurali ed Artigiane

| | |
|---|---|
| **CNEL code** | `J271` |
| **Sector** | credito |
| **Family** | `credito` |
| **Tax sector** | `credito` |
| **Last renewal** | 2024-07-09 |
| **Workers (est.)** | ~33k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Federcasse
    - FABI
    - FIRST-CISL
    - FISAC-CGIL
    - UGL Credito
    - UILCA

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
| **Rule provenance** | 43 verified / 9 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-09 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-14 | claude-opus-5-5 (ai) | Second review of the credito group: stipendio of the eleven levels in the three tranches, scatti, number of monthly payments, against the testo coordinato signed on 19 December 2024. | corrected | The 33 stipendi match Allegato A (p. 149) except two 2026 values, one cent off: 3ª Area 1° livello 2742.35 corrected to 2742.34, 2ª Area 2° livello 2572.10 corrected to 2572.11.<br>13 monthly payments: verified (Art. 46, tredicesima; no further monthly payment in the text).<br>Scatti: amounts match Allegato A; at most 8 for the 1st and 2nd level of the quadri, not 12: the 12 apply only to staff in service on 31 December 1997 (Art. 101). Corrected; the 1997 cohort is noted.<br>The FABI URL of the text no longer serves the PDF; the same signed text is cited from its Eutekne reproduction.<br>Not reviewed here: the hourly pay of Art. 114 (90.66% of one twelfth of the annual pay, divided by 160) and the overtime rates, which stay derived. |
| 2026-10-31 | claude-opus-5-5 (ai) | The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text. | corrected | Art. 55 (p. 75) of the testo coordinato signed on 19.12.2024: the job and the whole pay are kept 6, 8, 12, one month per year up to 18, or 22 months by seniority, summing the absences of the 18 months before. The file kept 180 days of one illness: corrected to a cumulation over 18 months with ten seniority bands. The FABI copy cited before returns 404; the Eutekne copy of the same signed text is cited. |
| 2026-11-08 | claude-opus-5-5 (ai) | Artt. 101 and 113 (PDF pp. 117, 128) of the testo coordinato of 19 December 2024, text layer. | corrected | Art. 101: 'al personale in servizio alla data del 31.12.1997, gli scatti di anzianità competono nel numero massimo di 12 più un ulteriore aumento periodico'; for the 3rd and 4th level 'resta confermato il numero complessivo di 9 scatti'. Art. 113: 12 for the aree professionali. Encoded as seniority_increments.in_service_cohort. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 102, PDF p. 117: movement service, eligible levels, percentage and payment month. | corrected | 25 cumulative movement years; QD3/QD4 only; 90.66% of enumerated monthly items payable in the qualification month. The model uses caller-stated credited seniority and approximates the item base with run-chain monthly pay. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 30 c. 1 derogation of art. 3 c. 3 (PDF p. 38), against the research of a separate model session. | confirmed | The derogation follows the 18-month rule: the assumption is confirmed and the limitation closed. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:holiday], bands[1:rest_day], bands[2:day_shift], none.night_work.<br>Left out: bands[3:night_shift]: more night_shift bands the engine cannot tell apart; bands[4:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind bands applied by hand; none.sunday: skipped. |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:holiday]: the bundle already has a holiday band; bands[1:rest_day]: the bundle already has a rest_day band; bands[2:day_shift]: the bundle already has a day_shift band; bands[3:night_shift]: more night_shift bands the engine cannot tell apart; bands[4:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind bands applied by hand; none.night_work: skipped; none.sunday: skipped. |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta allowance against the signed text. | corrected | The file had no travel allowance. |
| 2026-12-06 | claude-opus-5-5 (ai) | The INPS rates of credito and assicurazioni item by item against the statutes, the INPS table of 2012 and the INPS circulars 140/2012 and 70/2023 and msg. 59/2001. | confirmed | INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.36% of D.I. 82761/2014 (parameters.solidarity_fund). |
| 2026-12-06 | claude-opus-5-5 (ai) | The scatti of artt. 100, 101, 112 and 113 and Allegato A punti 2, 3 and 5 against the signed testo coordinato, and the further increase of the 1997 cohort. | corrected | The scatti left out the importo ex ristrutturazione tabellare that artt. 100 and 112 (PDF pp. 115, 126) owe 'per ciascuno scatto di anzianità' (Allegato A punto 3, pp. 144-145): it is now part of each scatto.<br>SCATTI (artt. 101 and 113, Allegato A punto 5, testo coordinato of 19 December 2024, PDF pp. 115, 126 and 145, https://www.firstcisl.it/creditocooperativo/wp-content/uploads/sites/18/2025/10/20241219-CCNL-Federcasse-Testo-coordinato-AP-QD.pdf, sha256 3246e5ed065ca4a53d6369ff751e0b0314c86a8f7cdc685d588e8782dd01a429): at most 8 for the 1st and 2nd level of the quadri direttivi and for the aree professionali, 7 for the 3rd and 4th level of the quadri; 12 (9 for the 3rd and 4th level of the quadri) for the staff in service on 31 December 1997 (seniority_increments.in_service_cohort), read from the stated employment period. Each scatto carries the importo ex ristrutturazione tabellare (artt. 100 and 112, 'per ciascuno scatto di anzianità', Allegato A punto 3). The 1997 cohort is a closed historical group, so its residual items are stated by the caller (maintainer criterion of 2026-12-06 on rare and historical cases): the 'ulteriore aumento periodico' that artt. 101 and 113 grant 'più' the 12 scatti ('ULTERIORE SCATTO DOPO LA MATURAZIONE DEL 12°', 13 mensilità: 8.68 for the quadri direttivi and the 3a area, 7.35 for the 2a area 2nd level, 6.19 for the 1st level, 6.69 for the 1a area) is an IndividualElement with code 'ulteriore_aumento_periodico', not absorbable, on the extra months, from the month after the 12th scatto matures; the scatti matured before the triennial cadence of 2001 and the 30-month scatto in progress at that change are stated through SeniorityFact.earned. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'dopo la maturazione del 12°' gives no further wait, so the increase is due from the month after the 12th scatto matures, not one more cadence later; a quadro of the 3rd or 4th level (9 scatti by art. 101) is owed it when the 12th scatto matured before the promotion, which is why Allegato A lists those levels. |
| 2026-12-06 | claude-opus-5-5 (ai) | The loyalty award of art. 102 against the signed testo coordinato: the enumerated base and the service in the movement. | corrected | The award was valued on the whole monthly chain, any caller element included, and counted the service of the scatti.<br>LOYALTY AWARD (art. 102, testo coordinato of 19 December 2024, PDF p. 116, https://www.firstcisl.it/creditocooperativo/wp-content/uploads/sites/18/2025/10/20241219-CCNL-Federcasse-Testo-coordinato-AP-QD.pdf, sha256 3246e5ed065ca4a53d6369ff751e0b0314c86a8f7cdc685d588e8782dd01a429): 'Al compimento dei 25 anni di anzianità di servizio complessivamente maturati nel movimento, ai quadri direttivi di 3° e 4° livello' 90.66% of one month of the enumerated items, paid 'nel mese di maturazione' (parameters.loyalty_premium). The base is the stipendio and the scatti of the chain (the importo ex ristrutturazione included) and only the allowances the caller states under the codes of base_allowances: 'assegno_ex_differenza_valore_scatto' and 'assegno_ex_differenza_tabelle' (art. 45, ad personam for the staff in service on 31 December 2000), 'speciale_indennita_vice_direttore' and 'indennita_preposto_succursale' (Allegato A punti 7 and 8), 'ulteriore_aumento_periodico' (a scatto); any other element, a superminimo included, stays out. The service in the movement is SeniorityFact.career_months when stated (service_basis 'career'), else the recognised service of Employment.seniority. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'complessivamente' sums the service at every BCC and Cassa Rurale, breaks included, which the caller states in the career months. Explicit text: the award is owed only to a quadro of the 3rd or 4th level in the month of the 25th year; a later promotion does not pay it. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 83-85, CCNL Federcasse coordinated text of 19 December 2024, PDF pp. 101-103. | confirmed | Art. 84 sets the dismissal notice by ground (invalidity, justified reason, retirement), area and service; art. 85 the resignation notice by area. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime of the quadri direttivi: Artt. 98 e 128 and Art. 98, PDF pages 113, 114, 138 and 113 (page images read). | corrected | The four levels of the quadri direttivi took the overtime of the aree professionali, hour and premium, and the premiums of the ordinary hours on a holiday, a rest day or a Sunday, which stand in the same part of the text.<br>Past the normal hours of a working day nothing is due; the hours of a holiday, a rest day or a Saturday are stated only when they are not given back with time off, and are paid without a premium. A Sunday with the weekly rest on another day has been given back. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and holiday work of the aree professionali: artt. 126, 127 and 128, PDF p. 136, 137 and 138 (page images). | corrected | Overtime on a free Saturday took the 25% of a weekday: art. 128 has 30%. The 30% stood on the holidays, for which the article has no such rate: 25%, one premium for the day and the overtime.<br>Ordinary hours on the weekly rest day took the 25% alone: art. 127 gives the time off 'oltre che al compenso di cui all'art. 128', which is the hour with the 25%.<br>The bands were read from a secondary table: now from the signed text. 25%, 55% and 65% match. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `QD4` | Executive Managers - 4th pay level | € 5,160.06 | 2026-01-01 |
| `QD3` | Executive Managers - 3rd pay level | € 4,396.88 | 2026-01-01 |
| `QD2` | Executive Managers - 2nd pay level | € 3,965.48 | 2026-01-01 |
| `QD1` | Executive Managers - 1st pay level | € 3,743.21 | 2026-01-01 |
| `3AP4` | 3rd Professional Area - 4th pay level | € 3,341.90 | 2026-01-01 |
| `3AP3` | 3rd Professional Area - 3rd pay level | € 3,059.49 | 2026-01-01 |
| `3AP2` | 3rd Professional Area - 2nd pay level | € 2,890.41 | 2026-01-01 |
| `3AP1` | 3rd Professional Area - 1st pay level | € 2,742.34 | 2026-01-01 |
| `2AP2` | 2nd Professional Area - 2nd pay level | € 2,572.11 | 2026-01-01 |
| `2AP1` | 2nd Professional Area - 1st pay level | € 2,406.80 | 2026-01-01 |
| `1AP` | 1st Professional Area - single level | € 2,241.53 | 2026-01-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 8 increments

| Level | Increment (monthly) |
|---|---:|
| `QD4` | € 109.61 |
| `QD3` | € 109.61 |
| `QD2` | € 49.54 |
| `QD1` | € 49.54 |
| `3AP4` | € 49.54 |
| `3AP3` | € 49.54 |
| `3AP2` | € 49.54 |
| `3AP1` | € 49.54 |
| `2AP2` | € 42.40 |
| `2AP1` | € 34.66 |
| `1AP` | € 23.99 |

## Apprenticeship

**terza_area** (type: `under_classification`)  
Destination levels: `3AP1`, `3AP2`, `3AP3`, `3AP4`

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

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://apilavoro.eutekne.it/v1/notizie/allegato/f571390d-5db7-457d-bde1-59ed2112e1e9/CCNL%2009.07.2024.pdf/download | altro | 2024-07-09 | [↗](https://apilavoro.eutekne.it/v1/notizie/allegato/f571390d-5db7-457d-bde1-59ed2112e1e9/CCNL%2009.07.2024.pdf/download) |
| https://www.fabi.it/wp-content/uploads/2025/01/CCNL-BCC-testo-coordinato-19-dicembre-2024.pdf | altro | 2024-07-09 | [↗](https://www.fabi.it/wp-content/uploads/2025/01/CCNL-BCC-testo-coordinato-19-dicembre-2024.pdf) |
| https://www.kitech.it/tabelle-retributive/banche-credito-cooperativo/ | tabella_retributiva | 2024-07-09 | [↗](https://www.kitech.it/tabelle-retributive/banche-credito-cooperativo/) |

??? note "Coverage notes"
    Salary model is conglobated (stipendio per Art. 112 replaces paga base + scala mobile + EDR + other components). Modelled as base_salary with fixed_allowances: [].
    
    First period valid_from set to 2024-09-01 (first tranche date per Allegato A). Pre-tranche salaries belong to the previous CCNL and are not modelled.
    
    Seniority (Art. 113): first scatto after 4 years (48 months), then every 36 months; maximum 8 scatti for the Aree Professionali and the 1st and 2nd level of the Quadri Direttivi, 7 for the 3rd and 4th level (Art. 101), via maximum_count_by_level; each scatto includes the importo ex ristrutturazione tabellare of artt. 100 and 112 (review of 2026-12-06); 12 (9) only for the staff in service on 31 December 1997 (review of 2026-10-30).
    
    Apprenticeship (Art. 30) modelled for destination levels 3AP1-3AP4: months 0-18 one level below the destination, then the destination level. The Art. 3 comma 3 derogation keeps the same 18-month steps: 'le lavoratrici e/o i lavoratori di cui all'art. 3, comma 3, primo alinea del presente contratto sono inquadrati, per i primi diciotto mesi di apprendistato, nel primo livello retributivo della 2a area professionale e, per gli ulteriori diciotto mesi, al secondo livello retributivo della 2a area professionale' (CCNL 9 luglio 2024, art. 30 c. 1, PDF p. 38, https://apilavoro.eutekne.it/v1/notizie/allegato/f571390d-5db7-457d-bde1-59ed2112e1e9/CCNL%2009.07.2024.pdf/download, sha256 of the copy read 7e8c9343708f1005d92eb72a72e0af2f84a8a4e0b40378be80001bf9ff675f4d; the server returns copies with different hashes).
    
    Hourly divisor 160 in both periods per Art. 114 (rounding down to the nearest multiple of 5): 37.5h x 52 / 12 = 162.5 → 160 (pre-July 2025); 37h x 52 / 12 = 160.33 → 160 (from July 2025, Art. 118).
    
    Workers covered: approximately 36,000 (Federcasse / Banche di Credito Cooperativo, Casse Rurali ed Artigiane). Agreement signed 2024-07-09; valid until 2025-12-31 per Art. 9.
    
    INPS rates from 2026-credito.json (same sector as bancari-abi). IRPEF 2026 brackets applied (L. 199/2025).
    
    APPRENTICE SENIORITY (Art. 30 - Apprendistato professionalizzante, punto 4 Anzianità, p. 39): no increment during the apprenticeship; half of it counts for the increments when the employment continues, which the caller states in Employment.seniority.
    
    INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.36% of D.I. 82761/2014 (parameters.solidarity_fund).
    
    SCATTI (artt. 101 and 113, Allegato A punto 5, testo coordinato of 19 December 2024, PDF pp. 115, 126 and 145, https://www.firstcisl.it/creditocooperativo/wp-content/uploads/sites/18/2025/10/20241219-CCNL-Federcasse-Testo-coordinato-AP-QD.pdf, sha256 3246e5ed065ca4a53d6369ff751e0b0314c86a8f7cdc685d588e8782dd01a429): at most 8 for the 1st and 2nd level of the quadri direttivi and for the aree professionali, 7 for the 3rd and 4th level of the quadri; 12 (9 for the 3rd and 4th level of the quadri) for the staff in service on 31 December 1997 (seniority_increments.in_service_cohort), read from the stated employment period. Each scatto carries the importo ex ristrutturazione tabellare (artt. 100 and 112, 'per ciascuno scatto di anzianità', Allegato A punto 3). The 1997 cohort is a closed historical group, so its residual items are stated by the caller (maintainer criterion of 2026-12-06 on rare and historical cases): the 'ulteriore aumento periodico' that artt. 101 and 113 grant 'più' the 12 scatti ('ULTERIORE SCATTO DOPO LA MATURAZIONE DEL 12°', 13 mensilità: 8.68 for the quadri direttivi and the 3a area, 7.35 for the 2a area 2nd level, 6.19 for the 1st level, 6.69 for the 1a area) is an IndividualElement with code 'ulteriore_aumento_periodico', not absorbable, on the extra months, from the month after the 12th scatto matures; the scatti matured before the triennial cadence of 2001 and the 30-month scatto in progress at that change are stated through SeniorityFact.earned. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'dopo la maturazione del 12°' gives no further wait, so the increase is due from the month after the 12th scatto matures, not one more cadence later; a quadro of the 3rd or 4th level (9 scatti by art. 101) is owed it when the 12th scatto matured before the promotion, which is why Allegato A lists those levels.
    
    LOYALTY AWARD (art. 102, testo coordinato of 19 December 2024, PDF p. 116, https://www.firstcisl.it/creditocooperativo/wp-content/uploads/sites/18/2025/10/20241219-CCNL-Federcasse-Testo-coordinato-AP-QD.pdf, sha256 3246e5ed065ca4a53d6369ff751e0b0314c86a8f7cdc685d588e8782dd01a429): 'Al compimento dei 25 anni di anzianità di servizio complessivamente maturati nel movimento, ai quadri direttivi di 3° e 4° livello' 90.66% of one month of the enumerated items, paid 'nel mese di maturazione' (parameters.loyalty_premium). The base is the stipendio and the scatti of the chain (the importo ex ristrutturazione included) and only the allowances the caller states under the codes of base_allowances: 'assegno_ex_differenza_valore_scatto' and 'assegno_ex_differenza_tabelle' (art. 45, ad personam for the staff in service on 31 December 2000), 'speciale_indennita_vice_direttore' and 'indennita_preposto_succursale' (Allegato A punti 7 and 8), 'ulteriore_aumento_periodico' (a scatto); any other element, a superminimo included, stays out. The service in the movement is SeniorityFact.career_months when stated (service_basis 'career'), else the recognised service of Employment.seniority. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'complessivamente' sums the service at every BCC and Cassa Rurale, breaks included, which the caller states in the career months. Explicit text: the award is owed only to a quadro of the 3rd or 4th level in the month of the 25th year; a later promotion does not pay it.
    

## Raw data

The contract file this page is generated from: [`agreement/bcc-credito-cooperativo.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/bcc-credito-cooperativo.json).

## Usage example

```python
--8<-- "docs/examples/agreement/bcc-credito-cooperativo/example.py"
```
