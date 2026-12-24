# CCNL per i lavoratori dell'industria conciaria (UNIC)

| | |
|---|---|
| **CNEL code** | `B101` |
| **Sector** | industria |
| **Family** | `pelli-calzature` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-03-07 |
| **Workers (est.)** | ~22.6k |
| **Ruleset version** | `2026.1` |
| **Readiness** | 🔍 Reviewed |

[← Contracts index](index.md)

??? note "Signatories"
    - UNIC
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

1 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🟢 Verified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 70 verified / 1 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🔍 Reviewed | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-03-07 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-10 | claude-opus-5-5 (ai) | Whole file. The values checked were not recorded; no value was marked verified. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-11 | claude-opus-5-5 (ai) | Every payable rule of the file (98 records) read again in the signed texts: the renewal of 7 March 2024 and the CCNL testo definitivo of 21 January 2021 deposited at CNEL (B101), which the 2024 renewal leaves unchanged for these articles. | corrected | 96 records match their source and are verified; the two corrected rules below are verified too. The 34 records that cited the mysolution.it summary sheet now cite the CNEL testo definitivo. Pages are physical PDF pages (the printed page of the CNEL text is two lower).<br>Corrected: the leave tiers of Art. 42 start after the 10th and the 15th year (120 and 180 months), not 132 and 192.<br>Corrected: Art. 51 b) deducts unworked hours by the ratio 173 / working hours of the month, and Art. 50 keeps 1/25 for Sunday holidays, so the absence rule is by_month_hours instead of by_25.<br>Not modelled, each underpaying: night overtime after the first hour (76%), the 25% and 35% bands for daytime overtime beyond 48 hours, and the sickness tiers of 10 and 12 months for longer service.<br>The IND_FUNZIONE clause is Art. 46 g), not Art. 47.<br>No renewal signed after 7 March 2024; the contract expired on 30 June 2026 and a renewal is under negotiation. |
| 2026-10-12 | claude-opus-5-5 (ai) | Overtime bands of art. 35 and the sickness rule of art. 60, follow-ups of the review of 2026-10-11. | corrected | Overtime: the 25% (49th weekly hour), 35% (beyond) and 76% (night after the first hour) bands were missing; added, the night threshold read per day.<br>Sickness: only the band up to 3 years was modelled, per episode and on the gross pay; now three seniority bands within 36 months, on the net pay, with the restart after 4 months without sickness (derived: months of 30 days, band edges read on completed months). |
| 2026-10-12 | claude-opus-5-5 (ai) | Special cases of the comporto (art. 60 B as rewritten on 7 March 2024). | corrected | The longer comporto of the malattie invalidanti (+2, +3, +4 months) and the hospital stays over 5 days left out of the comporto (60 days at most) are now modelled; the restart from the 16th day of a hospital stay and the periodic checks stay a limitation. |
| 2026-10-12 | claude-opus-5-5 (ai) | Restart of the sickness treatment from the 16th day of a hospital stay (art. 60 C). | corrected | From the 16th day of a hospital stay the treatment starts anew (full pay again): modelled with hospital_restart_day 16. |
| 2026-10-12 | claude-opus-5-5 (ai) | Restart 12 months after the end of the full pay and periodic checks (art. 60). | corrected | The last special cases of art. 60 are modelled: the restart 12 months after the full pay ended and the periodic checks out of the comporto; the limitation sickness_special_cases is closed. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice clause (Art. 83 (preavviso); Art. 26 (classificazione), PDF p. 51, p. 88). | corrected | Notice bands by level, category and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice. |
| 2026-11-08 | gpt-6-sol (ai) | Data fixes proposed by one session from the signed text and confirmed by a second independent session. | corrected | Closed rol_not_accrued. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 31 b) and Art. 35 weekly weekday overtime bands, CNEL B101 PDF physical pp. 56, 58. | corrected | The 25% band begins after 48 actual weekly hours and the 35% band after 49. The first eight overtime hours follow the 40-hour weekly standard; night daily tiers are not split by the weekly resolver. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:night], bands[2:holiday], bands[3:rest_day], bands[4:sunday], bands[5:day_shift], bands[6:night_shift], bands[7:night_holiday_shift], bands[8:night_holiday_shift_compensatory_rest].<br>Art. 54 (PDF pp. 70-71): the trasferta allowance as a share of the daily pay, 50% over 12 hours, 35% after a month, 20% after two months or for habitual travel, reduced without an overnight stay; out of every institute. |
| 2026-11-28 | claude-opus-5-5 (ai) | The overtime tiers of art. 35 against the engine's handling of weekly and daily tiers. | corrected | The weekly and daily tiers are all in the overtime bands; the engine splits the weekly ones from weekly_hours_before and flags overtime_tier_not_applied when a tier cannot be placed, as for Federmeccanica. The CCNL limitation described that run-level behaviour, not a missing rule: turned into an info note. |
| 2026-12-13 | gpt-6-sol (ai) | Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked: Art. 31 b) and Art. 35 weekly weekday overtime bands, CNEL B101 PDF physical pp. 56, 58. | confirmed | R1 (2026-11-10-ai-weekly-overtime) — **MATCH**: 15% weekly hours 41–48, 25% hour 49, 35% from hour 50; CNEL SHA-256 matches; 2024–2026 renewal does not modify these clauses. Night per-day interpretation in the same array is **UNVERIFIABLE** (outside R1's weekly scope). |
| 2026-12-22 | claude-opus-5-6 (ai) | The daily hour threshold of the overtime bands: which hours of the day it counts. | confirmed | Art. 35 row 8 (p. 58) pays night overtime 61% '1a ora' and 76% 'ore successive' without saying over what the first hour is counted. The daily count of the review that added the band is kept and the engine now applies it; the possible weekly count is recorded in the provenance as the alternative. |
| 2026-12-22 | claude-opus-5-6 (ai) | Previmoda: art. 56 of the CCNL of 21 January 2021 (PDF pp. 72-73), which the renewal of 7 March 2024 does not touch (read by OCR), with the enrolment fee of the fund's nota informativa in force from 1 July 2026 (p. 8). | corrected | The fund was not modelled: employer 2.00% plus 0.20% of insurance, worker 1.50% of the minimi tabellari, and the one-off fee of 5 EUR each. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 83 and 84 (PDF pp. 88-89): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva). | corrected | The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause does not name the 13th: the rateo rests on the civil code. The amount does not change.<br>tfr_base was unset, as if the text were silent: the CCNL lists the TFR pay without the indemnity. It stays out of the base. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text. | flagged | Not confirmed by the text, nor denied: the clause does not say whether the ratei of the extra months enter. The run counts them by art. 2121 c.c., which the model was not given. Art. 46 (PDF p. 65) does list the 13th among the 'elementi aggiuntivi alla retribuzione'.<br>Confirmed: the TFR list of art. 84 is closed ('esclusivamente') and leaves the indemnity out. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 83, table c) and the sentence below it (PDF p. 88, read on the page image); art. 26, categories A and B (PDF pp. 48-49). | corrected | The bands of levels A, B1 and B2 were for a dismissal only: a resignation reported a missing band. The text halves the terms on a resignation: 1 month up to 5 years, 1 month and a half up to 10, 2 months beyond. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: Art. 38 - Riposo settimanale e giorni festivi; Art. 46; Art. 50, PDF p. 60, 67-69. | corrected | Art. 38 letter c) item 8) lists the 'giorno del Santo Patrono del luogo ove ha sede lo stabilimento' and pays 'una delle festività di cui alle lettere b) e c)' on a Sunday; art. 50, divisor 25 on the pay of art. 46 c. 1. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 50, 51 b) and 60 (PDF pp. 69, 70 and 75-78, page images of pp. 69 and 77, the rest in the text of the PDF), on the daily quota of a sick or injured day. | corrected | The sick day followed the hours of the month, which no clause gives it: it goes to 1/26, declared.<br>Art. 60 is silent on the quota of a sick, injured, maternity or paternity day, so the reading is ours. The other one is the working hours of the month: at level D1 in 2026 the maternity leave of 10-31 March leaves 1,989.08 instead of 1,981.42, and the injury of 4-13 March 1,612.58 instead of 1,667.72. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 25 b (PDF p. 40) and 26 (p. 48) of the definitive text of 21 January 2021 and art. 25 b of the consolidated text 2023-2026 (CNEL 216342, PDF p. 17), read on the images of the pages; the renewal of 7 March 2024 searched on its OCR for a change of art. 25. | corrected | The periods of the apprentices came from a summary of 2017 and lasted 18, 17, 16 and 14 months. The signed table gives 12 months to every destination but E2, which has 10. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 31 a1) (PDF p. 56): the hours of the full-time day, for an absence of less than a day. | corrected | The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A` | Livello A — quadri, direttivi con elevata autonomia decisionale | € 2,937.60 | 2026-01-01 |
| `B1` | Livello B1 — operai e impiegati con elevata specializzazione | € 2,494.04 | 2026-01-01 |
| `B2` | Livello B2 — operai e impiegati specializzati | € 2,494.04 | 2026-01-01 |
| `C1` | Livello C1 — operai e impiegati qualificati con funzioni di coordinamento | € 2,234.82 | 2026-01-01 |
| `C2` | Livello C2 — operai e impiegati qualificati | € 2,234.82 | 2026-01-01 |
| `D1` | Livello D1 — operai e impiegati con mansioni di concetto specializzate | € 2,041.99 | 2026-01-01 |
| `D2` | Livello D2 — operai e impiegati con mansioni di concetto | € 2,041.99 | 2026-01-01 |
| `E1` | Livello E1 — operai e impiegati qualificati con mansioni operative specializzate | € 1,783.71 | 2026-01-01 |
| `E2` | Livello E2 — operai e impiegati con mansioni operative qualificate | € 1,783.71 | 2026-01-01 |
| `E3` | Livello E3 — operai e impiegati con mansioni operative generiche specializzate | € 1,783.71 | 2026-01-01 |
| `F1` | Livello F1 — lavoratori in periodo di prima formazione (parametro 100) | € 1,689.30 | 2026-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 19.63 |
| `B1` | € 19.63 |
| `B2` | € 17.56 |
| `C1` | € 14.46 |
| `C2` | € 13.94 |
| `D1` | € 13.94 |
| `D2` | € 12.65 |
| `E1` | € 11.88 |
| `E2` | € 11.88 |
| `E3` | € 10.33 |
| `F1` | € 10.33 |

## Apprenticeship

**professionalizzante_36** (type: `under_classification`)  
Destination levels: `A`, `B1`, `B2`, `C1`, `C2`, `D1`, `D2`, `E1`

**professionalizzante_E2** (type: `under_classification`)  
Destination levels: `E2`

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

### Without monetary impact

!!! note ""
    DAILY DIVISOR: Art. 51 b) of the CCNL testo definitivo 21/01/2021 (CNEL B101, physical pp. 69-70) deducts the normal hours not worked by the ratio 173 / working hours of the month; Art. 50 keeps the quota of 1/25 for the holidays falling on a Sunday. Modelled as by_month_hours: one share per Monday to Friday out of the Mondays to Fridays of the month.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.filctemcgil.it/images/download/CONTRATTI/concia/240307_CONCIA_RINNOVO%20CCNL%202023-2026.pdf | altro | 2024-03-07 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/concia/240307_CONCIA_RINNOVO%20CCNL%202023-2026.pdf) |
| https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/148617 | altro | 2021-01-21 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/148617) |

??? note "Coverage notes"
    SALARY MODEL: split. base_salary = minimo tabellare (Allegato n. 1, CCNL 07/03/2024). EDR = 10.33 EUR (Accordo 31/07/1992, all levels). IPO = Indennità di posizione organizzativa, level-specific time series per tranche (levels B1, C1, D1, E1, E2). IND_FUNZIONE = 25.82 EUR (level A only, Indennità di funzione, art. 47 CCNL 2017). Back-calculation: D1 total 01/01/2026 = 2041.99+123.67+10.33 = 2175.99; kitech confirms 2176.00 (rounding). B1 total = 2494.04+222.01+10.33 = 2726.38; kitech confirms 2726.38. A total = 2937.60+25.82+10.33 = 2973.75; kitech confirms 2973.75.
    
    DECORRENZA: economic decorrenza 01/07/2023; first tranche 01/03/2024. Arretrati for 2023-07-01 to 2024-03-01 paid as lump sum. Series starts at 2024-03-01. SIMPLIFICATION: pre-tranche salary not modeled.
    
    HOURLY DIVISOR: contract states 'quota oraria = retribuzione mensile / 173' (Allegato n. 1). Cross-check: 40h/week × 52 / 12 = 173.3; divisor 173 verified. Source: primary CCNL PDF filctemcgil.it.
    
    IPO CROSS-CHECK: MySolution 2017 IPO at 01/05/2019: B1=182.63, C1=91.62, D1=103.98, E1=128.23, E2=73.02. Allegato n.1 pre-renewal (30/06/2023): B1=192.63, C1=96.62, D1=108.98, E1=135.73, E2=75.52. Deltas B1+10.00, C1+5.00, D1+5.00, E1+7.50, E2+2.50 — all clean round figures consistent with 2019-2023 renewal cycle.
    
    APPRENTICESHIP (art. 25 b, PDF p. 40 of the definitive text of 21 January 2021): three periods of 12 months, of 10 to E2. Two steps below, then one, then the pay of the destination; a step is a category with its organisational position (art. 26, p. 48). In the third period the apprentice is still classified one step below: only the pay is that of the destination.
    
    OVERTIME: Art. 35 weekday weekly bands (15% through the 48th hour, 25% for the 49th, 35% after) split automatically when OvertimeEvent.weekly_hours_before is supplied. Night overtime is 61% for the first hour of the day and 76% after (OT_NOTTURNO_EXTRA, hour_threshold_per_day 1), split from the overtime events of the day. Holiday overtime is 71%. Premiums do not accumulate ('la maggiore assorbe la minore', p. 57).
    
    SICKNESS: seniority bands of art. 60 modelled as a cumulation (8, 10, 12 months of comporto within 36 months; 3, 4, 5 months in full and the rest at half, on the net pay); restarts after 4 months without sickness, from the 16th day of a hospital stay (within the episode) and 12 months after the end of the full pay; comporto 2, 3, 4 months longer for an invalidating disease; hospital stays over 5 days (60 at most) and periodic checks of an oncological illness left out of the comporto.
    
    APPRENTICE SENIORITY (Art. 25, p. 41 of the CCNL testo definitivo 21 January 2021, CNEL B101 n. 148617, sha256 e5f478479583edd9fd8614480cc5ee5d6dc130ad29271067522ed444c8bd9cde): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità aziendale, anche ai fini degli aumenti periodici di anzianità; tali aumenti saranno corrisposti nelle misure previste dal livello di appartenenza': seniority_increments.apprentice_level_amount. The renewal of 2024 was not read for a change of the article.
    
    SENIORITY: biennial (cadence_months=24), maximum 5 increments, amounts per level from Art. 48 of the CCNL testo definitivo 21/01/2021 (CNEL B101, physical p. 67), which the 2024 renewal leaves unchanged.
    

## Raw data

The contract file this page is generated from: [`agreement/concia-unic.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/concia-unic.json).

## Usage example

```python
--8<-- "docs/examples/agreement/concia-unic/example.py"
```
