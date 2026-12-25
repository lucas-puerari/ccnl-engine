# CCNL Igiene Ambientale — Servizi Ambientali e di Igiene Urbana

| | |
|---|---|
| **CNEL code** | `K540` |
| **Sector** | servizi ambientali |
| **Family** | `energia-utilities` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-12-09 |
| **Workers (est.)** | ~65k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Utilitalia — Federazione delle Imprese di Acqua, Ambiente, Energia
    - Cisambiente — Confindustria Cisambiente
    - FISE Assoambiente
    - Legacoop Produzione e Servizi
    - Confcooperative Lavoro e Servizi
    - AGCI Produzione e Lavoro
    - FP-CGIL — Federazione Poteri e Funzioni Pubbliche
    - Fit-CISL — Federazione Italiana Trasporti
    - Uiltrasporti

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
| **Rule provenance** | 140 verified / 41 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-12-09 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | Art. 65 lett. B FASDA (pp. 165-166) and the ipotesi of 9 December 2025 (p. 166). | corrected | FASDA was not modelled: 84.50 EUR a quarter on the employer from October 2023, 101.00 from October 2026. |
| 2026-11-07 | claude-opus-5-5 (ai) | The 2027 tranches of the table 'nuovi parametri e confluenze' of the ipotesi of 9 December 2025 (pp. 96-97, text layer). | corrected | The II-IV tranches are parametric by level (Q +60.89/+67.66/+67.66, D2 +24.91/+27.68/+27.68); the file applied the C2s increments (36/40/40) to every level: 45 values corrected. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.maternity.<br>Added work_rules.insured_absence.injury. |
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 84 values found verbatim on the cited pages and marked verified; 16 left as they were (derived or not on a text page). |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | fasda_health_fund: The agreement already has parameters.health_funds[code=fasda]: employer annual EUR 338 from 2023-10-01 and EUR 404 from 2026-10-01 (EUR 84.50 and EUR 101 per quarter), 10% solidarity, 12-month fixed-term minimum, 19-hour weekly minimum, and probation exclusion. fund.health.servic |
| 2026-11-08 | gpt-6-sol (ai) | Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image. | corrected | The injury rule had no top-up of the INAIL indemnity; added: {"integration_rate": "1", "net_basis": true, "carenza_rate": "1"} |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the source. | corrected | Added the comporto window of art. 43 B; the hospital and apprentice limits stay outside the model. |
| 2026-11-15 | claude-opus-5-5 (ai) | Apprentice seniority of artt. 14 and 30 against the research of a separate model session; quotes checked on the source. | corrected | The apprentice accrues the increments of the level (art. 14 c. 6 with art. 30 c. 1). |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:night_holiday], bands[3:sunday], bands[4:rest_day].<br>Left out: bands[5:day_shift]: more day_shift bands the engine cannot tell apart; bands[6:night_shift]: more night_shift bands the engine cannot tell apart; bands[7:day_shift]: more day_shift bands the engine cannot tell apart; bands[8:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind share applied by hand. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[2:night_holiday]: the bundle already has a night_holiday band; bands[3:sunday]: the bundle already has a sunday band; bands[4:rest_day]: the bundle already has a rest_day band; bands[5:day_shift]: more day_shift bands the engine cannot tell apart; bands[6:night_shift]: more night_shift bands the engine cannot tell apart; bands[7:day_shift]: more day_shift bands the engine cannot tell apart; bands[8:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind share applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[2:night_holiday]: the bundle already has a night_holiday band; bands[3:sunday]: the bundle already has a sunday band; bands[4:rest_day]: the bundle already has a rest_day band; bands[5:day_shift]: more day_shift bands the engine cannot tell apart; bands[6:night_shift]: more night_shift bands the engine cannot tell apart; bands[7:day_shift]: more day_shift bands the engine cannot tell apart; bands[8:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind share applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta allowance against the signed text. | corrected | The file had no travel allowance. |
| 2026-12-06 | claude-opus-5-5 (ai) | The Previambiente contractual amounts of art. 65 cc. 11 and 13 on a partly employed month; closes contractual_fund_partial. | corrected | Art. 65 c. 8 reaches the contributions of c. 5 only; no clause sets the amounts of cc. 11 and 13 for a partly employed month: the full amount, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading). |
| 2026-12-06 | claude-opus-5-5 (ai) | Previambiente on a month paid in part, art. 65 c. 8; closes fund_paid_month. | corrected | The contributions of c. 5 were owed in full on a month paid in part, an open limitation; c. 8 proportions them to the pay the month pays, now computed on the conventional base and the fixed 22 EUR (maintainer decision of 2026-12-06: the text is explicit). |
| 2026-12-06 | claude-opus-5-5 (ai) | The INPS sector of the employers and the Fondo di solidarietà dei servizi ambientali; closes industria_rates_proxy. | corrected | The file read the industria rates with CIGO and CIGS for every employer. The collection is industria (c.s.c. 1.16.01), the treatment and disposal terziario (c.s.c. 7.07.08): both sectors are listed and the employer states its own.<br>The employers are in the Fondo dei servizi ambientali, outside CIGO, CIGS and FIS: 0.45% up to 15 employees, 0.65% above, two thirds employer, plus 10 EUR a month for each permanent worker out of the probation. |
| 2026-12-06 | claude-opus-5-5 (ai) | January 2026, before the new classification: the 01-07-2025 base parametrale of the old levels under the new codes. | corrected | The tables started on 1 February 2026, leaving January 2026 without pay; the signed 01-07-2025 column of p. 96 and the confluence table cover it. |
| 2026-12-06 | claude-opus-5-5 (ai) | The shift allowance of art. 32 lett. g and of Appendix B. | corrected | The file had no shift band: the caller stated every amount. The four regimes of art. 32 lett. g and the Assoambiente one of Appendix B are now bands paid per turn on the monthly base salary. |
| 2026-12-06 | claude-opus-5-5 (ai) | The sickness treatment and comporto of art. 43 and art. 14 c. 14; closes comporto_exclusion_caps. | corrected | The file paid 60% of the gross on the waiting days and 70% after, up to 180 days, from a secondary source; art. 43 C c. 1 pays the whole net monthly pay for the whole comporto of 365 days.<br>The window counted every sick day: the hospital stays (120), the stays and therapies of a serious illness (300) and the apprentice comporto (240, 80 and 200) are now left out or applied. |
| 2026-12-06 | claude-opus-5-5 (ai) | The short-sickness deductions and double counting of art. 43 G. | corrected | The file did not model art. 43 G; it is now an employer option, unapplied by default with a notice. |
| 2026-12-06 | claude-opus-5-5 (ai) | The overtime bands of art. 19 c. 3 against the signed text. | corrected | The 20% and 33% tiers had weekly thresholds of 8 and 16 hours, read as 8 and 16 hours already worked in the week; the text sets yearly tiers of 75 and 150 overtime hours.<br>Holiday overtime was 50% (the ordinary festivo rate); the text pays 65% by day and 75% at night on a festivo, the latter missing.<br>The individual elements were not in the hourly base, though the text pays the retribuzione individuale oraria. |
| 2026-12-10 | claude-opus-5-5 (ai) | The ERAP of the firms without a premio di risultato (ipotesi 9/12/2025 p. 3, accordo 10 febbraio 2023 in Allegato 3), the C.R.A. of art. 2 lett. C cc. 12-16 and the ad personam of levels Q and A1 (ipotesi p. 6). | corrected | Neither the ERAP of the firms without a premio di risultato nor the C.R.A. of art. 2 lett. C c. 12 was modelled.<br>The ipotesi was read on the page images of the scan at the FP-CGIL URL above (sha256 1b78a829..., created 10 December 2025); another FP-CGIL scan of the same signed text (Ipotesi-Accordo-rinnovo-CCNL-servizi-ambientali_09.12.25.-firmato-ultimo.pdf, sha256 46bd2576..., created 11 December 2025) carries the same wording on pp. 2-3 and 6 (OCR compared).<br>The ERAP table is on p. 3 of the ipotesi, not p. 2: 216 EUR for 2026 and 2027 on the parametro medio 130,07.<br>The ad personam of Q and A1 is a fact of the worker the caller states in individual_elements; a coverage note gives the amounts.<br>A termination pays the C.R.A. and the ERAP of the year of the termination up to the last day (art. 2 lett. C c. 13; ERAP accord premessa): the engine element termination_ratei.<br>Approximations left in the transformation, not as open limitations: the ERAP is the full amount (c. 4 of the 2023 accord owes it when the firm does not communicate the indicators; the measured indicators have no input), and the C.R.A. counts every month in force and leaves out the art. 43 G adjustments of c. 14. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 69 notice, CCNL Servizi ambientali consolidated text 2026, PDF pp. 175-176; level mapping from the confluenze table. | confirmed | Ordinary regime by level group (J-5, 6-Q) and 10 years; the 2016 regime by service for the companies that applied that CCNL; 8 days for a worker meeting the old-age pension requirements. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 27 c. 4 and its Chiarimento a verbale (PDF pp. 91-92) and art. 31 (p. 101) of the testo consolidato of 9 December 2025: the payments a year of the EDR and of the indennità integrativa, for the 16 levels. | corrected | The EDR of 10.33 was stored with 12 payments a year: art. 27 c. 4 lett. d says 13 and art. 31 lett. A leaves only the indennità integrativa out of the thirteenth. Every level now has it there.<br>The indennità integrativa keeps its 12 payments (art. 27 c. 4 lett. c) and the fourteenth has neither (art. 31 lett. B). |
| 2026-12-23 | claude-opus-5-6 (ai) | How long the maternity top-up lasts: Art. 45 A(2), PDF p. 127 (page image). | corrected | The file counted 150 days of leave, which the clause does not say: "Durante il periodo di astensione obbligatoria dal lavoro per gravidanza e puerperio": the compulsory leave, with no length of its own.<br>The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Livello Q — Quadri (dirigenti di secondo livello) | € 3,714.62 | 2027-12-01 |
| `A1` | Livello A1 — tecnici e impiegati con responsabilita autonome di primo livello | € 3,376.93 | 2027-12-01 |
| `A2s` | Livello A2S — tecnici e impiegati con responsabilita autonome di secondo livello, posizione superiore | € 3,113.67 | 2027-12-01 |
| `A2` | Livello A2 — tecnici e impiegati con responsabilita autonome di secondo livello | € 2,960.90 | 2027-12-01 |
| `B1s` | Livello B1S — operai e impiegati altamente specializzati di primo livello, posizione superiore | € 2,817.02 | 2027-12-01 |
| `B1` | Livello B1 — operai e impiegati altamente specializzati con mansioni di primo livello | € 2,687.22 | 2027-12-01 |
| `B2s` | Livello B2S — operai e impiegati altamente specializzati di secondo livello, posizione superiore | € 2,554.49 | 2027-12-01 |
| `B2` | Livello B2 — operai e impiegati altamente specializzati con mansioni di secondo livello | € 2,445.92 | 2027-12-01 |
| `C1s` | Livello C1S — operai e impiegati specializzati di primo livello, posizione superiore | € 2,339.70 | 2027-12-01 |
| `C1` | Livello C1 — operai e impiegati specializzati con mansioni di primo livello | € 2,268.60 | 2027-12-01 |
| `C2s` | Livello C2S — operai e impiegati specializzati di secondo livello, posizione superiore | € 2,196.19 | 2027-12-01 |
| `C2` | Livello C2 — operai e impiegati specializzati con mansioni di secondo livello | € 2,144.36 | 2027-12-01 |
| `D1s` | Livello D1S — operai e impiegati qualificati con mansioni esecutive, posizione superiore | € 2,140.96 | 2027-12-01 |
| `D1` | Livello D1 — operai e impiegati qualificati con mansioni esecutive di primo livello | € 1,941.76 | 2027-12-01 |
| `D2s` | Livello D2S — operai e impiegati con mansioni di base non qualificate, posizione superiore | € 1,755.99 | 2027-12-01 |
| `D2` | Livello D2 — operai e impiegati con mansioni di base non qualificate | € 1,519.63 | 2027-12-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 10 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 39.17 |
| `A1` | € 29.05 |
| `A2s` | € 26.04 |
| `A2` | € 26.04 |
| `B1s` | € 24.65 |
| `B1` | € 24.65 |
| `B2s` | € 21.83 |
| `B2` | € 21.83 |
| `C1s` | € 20.92 |
| `C1` | € 20.92 |
| `C2s` | € 19.11 |
| `C2` | € 19.11 |
| `D1s` | € 17.66 |
| `D1` | € 17.66 |
| `D2s` | € 15.24 |
| `D2` | € 15.24 |

## Apprenticeship

**30m-80-90** (type: `percentage`)  
Destination levels: `D2`, `D1`  
percentage: 0.90

**30m-75-85-90** (type: `percentage`)  
Destination levels: `C2`  
percentage: 0.90

**36m-85-90-95** (type: `percentage`)  
Destination levels: `C1`, `B2`, `B1`, `A2`, `A1`, `Q`  
percentage: 0.95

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
| Salary tables at 01/02/2026, seniority increments and max counts for all 16 levels, hourly divisor 169. Retrieved 2026-09-04. | altro | 2025-12-09 | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=551) |
| Salary tables at 01/02/2026 cross-checked. Level amounts confirmed. Retrieved 2026-09-04. | altro | 2025-12-09 | [↗](https://www.leggeinchiaro.it/ccnl/K540) |
| Full CCNL text (Wolters Kluwer One Lavoro). Art. 14 apprenticeship table, Art. 28 hourly divisor 169, Art. 30 seniority (triennale), Art. 31 tredicesima + quattordicesima, Art. 32 allowances (EDR EUR 10.33, indennita integrativa EUR 50.00). Retrieved 2026-09-04. | altro | 2025-12-09 | [↗](https://www.wolterskluwer.com/it-it/solutions/oneline-lavoro) |

??? note "Coverage notes"
    CONGLOBATED SALARY. Salary amounts are modelled as a single conglobated figure (paga base parametrale inclusive of contingenza). No official hourly-rate column is published for K540 by the available sources; lavoro-economia.it returns a single Minimo column (not split Base/Contingenza as it does for contracts with split components). The conglobated model is consistent with the source format.
    
    APPRENTICESHIP OLD-TO-NEW LEVEL MAPPING. Art. 14 specifies tracks by old classification codes (1B-8, Q). New 16-level codes are mapped by parametric order: 1B to D2/D2s, 2B to D1/D1s, 3B to C2/C2s, 4B to C1/C1s, 5B to B2/B2s, 6B to B1/B1s, 7B to A2/A2s, 8 to A1, Q to Q. Three tracks are modelled with the exact periods and durations from the contract table.
    
    APPRENTICESHIP PERCENTAGE BASE. Art. 14 punto 8 (CCNL K540 testo consolidato 09/12/2025, fonte: utroppitu.eu) dispone che le indennità ex Art. 32 lett. D (indennità integrativa EUR 50.00) siano corrisposte per intero dal 1° periodo di formazione — pagamento a valore pieno, non soggetto alla percentuale. L'EDR (EUR 10.33, Art. 27 c.4 lett. d, Accordo interconfederale 31/07/1992) non è citato in Art. 14; per sua natura di elemento fisso interconfederale è trattato come esente dalla percentuale. Entrambi modellati con apprenticeship_pct_relevant=false.
    
    APPRENTICE SENIORITY (art. 14 cc. 1, 6 and art. 30 c. 1, CCNL 18 maggio 2022, PDF pp. 50-51, 97, https://www.fitcisl.org/wp-content/uploads/2022/05/2022.05.18_S.A._CCNL-SERVIZI-AMBIENTALI-2022_2024-1.pdf, sha256 f50a44aeda6969580ac4219f6f0325c56144655e6cf98475d5a529d3ac365e31): the apprenticeship is 'un contratto di lavoro a tempo indeterminato', the apprentice takes 'le norme del presente CCNL che disciplinano il rapporto di lavoro dei dipendenti con contratto a tempo indeterminato comparabili, intendendosi per tali quelli inquadrati nello stesso livello', and art. 30 gives 'Il lavoratore assunto a tempo indeterminato' an increment every three years by level: seniority_increments.apprentice_level_amount.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 43 B cc. 1-2, testo consolidato 24.07.2025, PDF p. 118, https://www.utroppitu.eu/wp-content/uploads/2026/03/igene-ambientale-testo-consolidato-1.pdf, sha256 57764d9dc31e831e38fca306b9d29c0978d21fefc5dab8e09593d75ab055f756): 'il lavoratore non in prova ha diritto alla conservazione del posto per un periodo complessivo di 365 giorni di calendario. [...] si intende riferito al cumulo delle assenze verificatesi durante l'arco temporale di 1.095 giorni precedenti ogni nuovo ultimo episodio morboso.' Modelled as sickness_rules.comporto_windows (365 days within the 1,095 days before the day).
    
    AD PERSONAM OF LEVELS Q AND A1 (ipotesi 9/12/2025, p. 6, https://www.fpcgil.it/wp-content/uploads/2025/12/accordo-di-rinnovo-CCNL-servizi-ambientali.pdf, sha256 1b78a829bbce209caa6bddfe0831eccc4111b4899a8704e123db1c4a266ca9df): 'I lavoratori inquadrati nei nuovi livelli A1 e Q mantengono la differenza rispetto all'attuale retribuzione base sotto forma di assegni ad personam in cifra fissa non rivalutabile ne' assorbibile, neanche in caso di passaggio di livello e/o di passaggio di gestione ai sensi dell'art. 6 del CCNL.' The parametri fall on 1 February 2026 from 230 to 220 (Q) and from 204,67 to 200 (old 8, now A1); the minimi of the file fall that day. The assegno is a fact of the worker: the caller states it in request.individual_elements as a fixed monthly element valid from 2026-02-01, kept across a change of level or a cambio appalto. The difference is read against the new base before the first tranche (TABELLA ECONOMICA, testo consolidato PDF p. 96): Q 3.526,29 - (3.518,41 - 145,46) = 153,34; old 8 into A1 3.137,93 - (3.198,56 - 132,24) = 71,61, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading; against the minimum with the tranche Q keeps 7,88 and A1 nothing, but the assegno is 'ne' assorbibile', so the tranche does not absorb it).
    
    JANUARY 2026 (testo consolidato, https://www.utroppitu.eu/wp-content/uploads/2026/03/igene-ambientale-testo-consolidato-1.pdf, sha256 57764d9dc31e831e38fca306b9d29c0978d21fefc5dab8e09593d75ab055f756): the 16-level classification (Q, A1, A2s, A2, B1s, B1, B2s, B2, C1s, C1, C2s, C2, D1s, D1, D2s, D2) takes effect on 1 February 2026; until then the old levels (Q, 8, 7A, 7B ... 1A, 1B, J) are paid the base parametrale 'nei valori vigenti al 1º luglio 2025' (p. 94). The TABELLA NUOVI PARAMETRI E CONFLUENZE (pp. 70-71, 96) maps each old level onto one new level, so January 2026 is modelled under the new codes with the 01-07-2025 value of the old level each one comes from; the seniority increments of art. 30, the conversion amounts of art. 65 lett. A bis, the EDR, the indennità integrativa, the divisor 169 (art. 28) and the fourteenth month (art. 31) are those of the old levels in January too. Both 1B and J flow into D2: D2 takes the 1B value (1.355,01), by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading); a level-J worker of January 2026 is paid the D2 (1B) minimum, 128,47 above the J minimum of 1.226,54, which no code of the file holds.
    
    INPS: the employers of the CCNL are in the Fondo di solidarietà bilaterale del settore dei servizi ambientali (D.I. 103594/2019; INPS circ. 85/2024, https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2024/07/Circolare_14643/Allegati/15267_Circolare-numero-85-del-26-07-2024.pdf, sha256 7ba80c4b79a5bf2f6b580e04582b09692037e06cd8cbe50728a0eb0ce449f514, p. 3: 'i datori di lavoro del settore dei servizi ambientali individuati in base alle caratteristiche riportate nella tabella di cui all’Allegato n. 2 della citata circolare n. 86/2021', c.a. 1Z). The table of that annex (circ. 86/2021 allegato 2, https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2021/06/Circolare_11767/Allegati/11045_Circolare-numero-86-del-17-06-2021_Allegato-n-2.pdf, sha256 e8792e471bd41cda9cb94a3017e95a26c1f0a0994db9f381be37cc757a88b118, p. 1) classifies the collection of waste (ATECO 38.11.00, 38.12.00) and composting and recovery (38.21.01, 38.32.30) in c.s.c. 1.16.01, industria, and the treatment and disposal of waste (38.21.09, 38.22.00) in c.s.c. 7.07.08, terziario: meta.inps_sectors lists both, EmployerProfile.inps_sector chooses (an employer that states none reads the industria, the collection of waste that is the core activity of the CCNL, with a notice that does not block the run and asks a treatment or disposal employer to state the terziario: maintainer decision of 2026-12-06, general criterion: an option without a contractual default applies a default with a non-blocking notice; meta.inps_sector_default). The run reads the 2026 and 2027 rates of the sector with the fund in place of their wage-integration shares (CIGO, CIGS, FIS): 0.45% up to 15 employees and 0.65% above, two thirds employer and one third worker, on every employee but the dirigenti (circ. 85/2024 p. 7; circ. 86/2021 pp. 12-13), and 10 EUR a month for each permanent worker or apprentice out of the probation (D.I. 103594/2019 art. 9 c. 4; parameters.solidarity_fund). The CA conditions of the 2021 annex ('3X solo tra +5 e ≤15', '5J e 5K solo se +5 e ≤15') sorted the employers between the fund and the FIS while those up to 5 employees stayed in the FIS: since 11 November 2023 every employer with at least one employee is in the fund (circ. 85/2024 p. 3), so they no longer change the rates. The CIGO addizionale and the additional 1.50% of the fund are due only on a benefit paid, not on the pay.
    
    Previambiente is due on the pay of the month (art. 65 c. 8, testo consolidato, PDF p. 160, https://www.utroppitu.eu/wp-content/uploads/2026/03/igene-ambientale-testo-consolidato-1.pdf, sha256 57764d9dc31e831e38fca306b9d29c0978d21fefc5dab8e09593d75ab055f756): 'In caso di assenza non retribuita per il mese, non sussiste l'obbligo del versamento dei contributi di cui al comma 5; mentre, in caso di assenza retribuita, il contributo di cui al comma 5 è commisurato alla retribuzione corrisposta'. The text is explicit (maintainer decision of 2026-12-06): a month without pay owes none of the contributions of c. 5, and a month paid in part (an unpaid absence, sickness, a partial month) owes them in the share of the pay the month pays, the gross the run pays over the gross of a fully employed regular month (paid_month_only): the 2.033% and the 1.30% on the conventional base of c. 6 and the 22 EUR (30.50 from 2027) of c. 5 lett. e. A sick day the payslip pays, by the employer or as an advance of the INPS indemnity (art. 43 C: 'l'intera retribuzione globale mensile netta mediante integrazione delle indennità [...] anticipate'), counts as paid, by maintainer decision of 2026-12-06: a month whose sick days are all within the comporto owes the contributions whole; a day past the comporto counts at what the payslip pays for it. The converted seniority of lett. A bis, the 10 EUR of c. 11 and the 5 EUR of c. 13 are not contributions of c. 5 and stay whole; a higher voluntary employee rate (c. 9) is on the TFR base of the month.
    
    The Previambiente contractual amounts of art. 65 (testo consolidato, PDF pp. 160-161, https://www.utroppitu.eu/wp-content/uploads/2026/03/igene-ambientale-testo-consolidato-1.pdf, sha256 57764d9dc31e831e38fca306b9d29c0978d21fefc5dab8e09593d75ab055f756): the 10 EUR of c. 11 for a worker on a permanent contract or an apprenticeship not enrolled voluntarily and the 5 EUR of c. 13 for every member ('per 12 mensilità'), not reproportioned to part time (Dichiarazione a verbale). C. 8 ('In caso di assenza non retribuita per il mese, non sussiste l'obbligo del versamento dei contributi di cui al comma 5') reaches the contributions of c. 5 only, not these amounts, and no clause states a rule for a partly employed month. By maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): a partly employed month owes the full monthly amount (whole_in_partial_month), the reading that does not cut the contractual adhesion of the worker.
    
    COMPORTO EXCLUSIONS (testo consolidato, https://www.utroppitu.eu/wp-content/uploads/2026/03/igene-ambientale-testo-consolidato-1.pdf, sha256 57764d9dc31e831e38fca306b9d29c0978d21fefc5dab8e09593d75ab055f756): art. 43 B c. 3 (PDF p. 118) leaves the hospital stays, day hospital and home hospitalisation included, out of the 365 days 'fino ad un massimo complessivo di 120 giorni di calendario nel medesimo arco temporale' of 1,095 days; c. 4 (pp. 118-119) leaves out, for the serious illnesses that need life-saving or invasive and prolonged therapies, the stays 'ed i giorni di assenza direttamente correlati alle citate terapie' up to 300; art. 14 c. 14 (p. 42) gives the apprentice 240 days with exclusions 'pari rispettivamente a 80 e 200 giorni nelle fattispecie di cui all'art. 43, lett B), commi 3 e 4'. Modelled as comporto_windows exclusions (the stays of SicknessEpisode.hospital_stays, the therapy days of excluded_comporto_days on a serious_illness episode) and the apprentice window (contract_type apprentice). The window stays of 1,095 calendar days: the days are left out of the count, not of the window. Each day counts once; the days of a serious illness count against the 300 only, so 120 and 300 are not summed for the same illness, while separate illnesses each use their own maximum, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading). The apprentice clause names 'ricovero ospedaliero e/o day hospital' but refers to the cases of cc. 3 and 4: home hospitalisation and therapy days count for the apprentice too, by the same decision.
    
    SHIFT ALLOWANCE (art. 32 lett. g, testo consolidato, PDF pp. 103-104, https://www.utroppitu.eu/wp-content/uploads/2026/03/igene-ambientale-testo-consolidato-1.pdf, sha256 57764d9dc31e831e38fca306b9d29c0978d21fefc5dab8e09593d75ab055f756): rotating continuous shifts on 24 hours, 3.65% of the monthly base parametrale with the Sunday rest moved, 2.45% with the Sunday rest, paid 1/22 a day on three shifts and 1/26 on four; the companies that apply the CCNL as the renewal of the Assoambiente CCNL of 6 December 2016 keep art. 33 lett. a of that CCNL (Appendix B, p. 195): 3.65% of the daily base parametrale, the monthly over 26 (art. 28 c. 2), for each day of a continuous cycle on three shifts over seven days. Modelled as supplement_bands of day_shift and night_shift paid per turn, each regime a service (ShiftWorkEvent.service) the employer states. Onnicomprensive: no hours paid apart; the Sundays worked take the 7 EUR of lett. c instead.
    
    SHORT SICKNESS (art. 43 G c. 1, testo consolidato, PDF p. 121, https://www.utroppitu.eu/wp-content/uploads/2026/03/igene-ambientale-testo-consolidato-1.pdf, sha256 57764d9dc31e831e38fca306b9d29c0978d21fefc5dab8e09593d75ab055f756): in the year after one whose company absence rate reached 4.7%, the short events (at most 5 days) cost 35 EUR from the 6th of the year (the 5th past 13 days), 45 EUR from the 9th, and count twice towards the comporto from the 12th, never touching the INPS indemnity, in proportion to part-time hours (work_rules.sickness_rules.short_absence_deductions). The rate is a fact of the employer: the option short_sickness_deductions (EmployerProfile.options) applies them; without a stated choice they are not applied, with a non-blocking notice on a short event (maintainer decision of 2026-12-06).
    
    OVERTIME (art. 19 c. 3, testo consolidato, PDF pp. 80-81, https://www.utroppitu.eu/wp-content/uploads/2026/03/igene-ambientale-testo-consolidato-1.pdf, sha256 57764d9dc31e831e38fca306b9d29c0978d21fefc5dab8e09593d75ab055f756): daytime weekday 13% on the first 75 hours of the year, 20% on the next 75, 33% beyond (yearly tiers placed by OvertimeEvent.yearly_overtime_hours_before); daytime festivo 65%, night weekday 50%, night festivo 75%; on the retribuzione individuale oraria (art. 27 c. 3 over 169), individual elements included.
    

## Raw data

The contract file this page is generated from: [`agreement/igiene-ambientale-utilitalia.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/igiene-ambientale-utilitalia.json).

## Usage example

```python
--8<-- "docs/examples/agreement/igiene-ambientale-utilitalia/example.py"
```
