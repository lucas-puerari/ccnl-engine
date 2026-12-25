# CCNL RSA e Strutture Residenziali Socio-Assistenziali (AIOP)

| | |
|---|---|
| **CNEL code** | `T091` |
| **Sector** | residenze sanitarie assistenziali — personale non medico |
| **Family** | `socio-sanitario` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2012-03-22 |
| **Workers (est.)** | ~17k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - AIOP
    - FP-CGIL
    - CISL-FP
    - UIL-FPL
    - UGL Sanità
    - FISMIC-CONFSAL
    - FIALS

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
| **Rule provenance** | 95 verified / 4 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2012-03-22 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 24 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page). |
| 2026-11-10 | claude-opus-5-5 (ai) | AIOP signed agreement: signing, validity, seniority premium, TFR, thirteen payments and ratification; renewal provision inspected. | confirmed | Premium verified on PDF page 11; ratification on page 12, start date on page 8, signing date on page 7. No later replacement verified. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the source text. | corrected | Added the comporto window of the CCNL. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (art. 23, PDF p. 12): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant PREMIO_ANZIANITA_2023 = false: Percentuale sul minimo contrattuale della retribuzione base; premio anzianità legato a dieci anni di servizio alla firma 2023 non spettante agli apprendisti di nuova assunzione.<br>Clause: Il trattamento dell'apprendista viene fissato sulla base del minimo contrattuale della retribuzione
base previsto per livello, secondo le percentuali della seguente tabella: |
| 2026-11-28 | claude-opus-5-5 (ai) | Whether and how apprentices accrue seniority increments. | corrected | Articolo 23 - Apprendistato (PDF p. 11): Per quanto non espressamente contemplato dalle disposizioni normative, valgono le norme previste dal presente articolo contrattuale o, in carenza, quelle relative al personale assunto a tempo indeterminato.<br>The apprentice_seniority limitation is replaced by the rule the text gives. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base and divisor, night, holiday and shift supplements, travel allowance, apprentice pay: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[0:night], bands[1:holiday], bands[2:sunday], none.shift_work.<br>Hourly divisor 165 corrected to 173 (art. 51, p. 26); the base is the minimo conglobato of art. 52.<br>Sunday: art. 12 and art. 52 conflict; the file follows the 15% of art. 52.<br>Travel: art. 45 c. 3 leaves the forfait to the employer (employer_discretion).<br>Apprentice pay: art. 23 percentages (80% then 90%) replace the 100% passthrough; 'Dal 13° mese' read as month 19. |
| 2026-12-05 | claude-opus-5-5 (ai) | Readings the signed text leaves open, settled by the maintainer decisions of 2026-12-05: seniority_premium_2023. | corrected | The service in the Azienda or Gruppo is a fact of the employer: the caller states it as the start of service (maintainer decision of 2026-12-05). |
| 2026-12-16 | claude-opus-5-5 (ai) | The termination notice of art. 66 and the TFR base of art. 67, from a proposal by gpt-6-sol on the signed text of 10 December 2026, against art. 60 of the CCNL of 2012. | corrected | The quotes match the text layer of the signed PDF (sha256 recorded), p. 40 and p. 5. The proposal applied the new start to every act and listed level D4: the start now applies from 11 December 2026 (starts_from), and D4 is left out because the bundle has no such level and art. 54 gives it no pay. |
| 2026-12-16 | claude-opus-5-5 (ai) | Arts. 4, 54 and 56 of the signed CCNL of 10 December 2026: the pay tables of 1 January 2027 and 2028 and the hourly divisor. | corrected | The bundle stopped at the 2023 bridge tables, open-ended: art. 54 sets the minimo totale of every level from 1 January 2027 and 1 January 2028 (pp. 36-37); no table applies before 2027.<br>The hourly divisor was 173 of the 2012 CCNL: art. 56 sets 165, in force from 11 December 2026 (art. 4: effects from the day after the signature). |
| 2026-12-16 | claude-opus-5-5 (ai) | Arts. 43, 57 and 60 of the signed CCNL of 10 December 2026: sickness top-up, weekday overtime and holiday allowance. | corrected | Sickness top-up 90% for days 1-17 and 100% for days 18-180 from 11 December 2026 (art. 43, p. 30); the 2012 rules stay for the earlier months.<br>Weekday daytime overtime at 20% (art. 57, p. 38), was 15%.<br>Holiday allowance of 17.82 or 8.91 EUR per turn (art. 60, p. 39) replaces the 15% hourly supplement. |
| 2026-12-16 | claude-opus-5-5 (ai) | Art. 48 of the CCNL RSA AIOP 2012 and art. 53 of the CCNL of 10 December 2026: the position allowance by years in the same company and level. | corrected | Art. 48 of 2012 (p. 25): 40.00 euro at 5 years in the same company and level, for 13 months and TFR-relevant, levels A to E3; it was not encoded.<br>Art. 53 of 2026 (p. 36): the same 40.00 at 5 years, 20.00 more at 10 and at 20, from 11 December 2026; not for D4, F, G, H. |
| 2026-12-16 | claude-opus-5-5 (ai) | The pronta disponibilità of art. 53 of 2012, the agreement of 22 October 2013 as AIOP's integrated text records it, and art. 58 of the CCNL of 10 December 2026. | corrected | The pronta disponibilità was not encoded: 12.00 euro per 12 hours from 2012 (p. 26), 15.00 from the agreement of 22 October 2013 (AIOP integrated text, p. 63, note 11), 17.00 from 11 December 2026 with a shorter turn paid pro rata plus 10% (p. 38).<br>The agreement of 22 October 2013 itself was not found; its amount rests on AIOP's integrated text. |
| 2026-12-16 | claude-opus-5-5 (ai) | The residential standby of art. 55 of the CCNL of 2012 and art. 60 of the CCNL of 10 December 2026. | corrected | Art. 55 of 2012 (p. 27) and art. 60 of 2026 (p. 39): the residential standby was not encoded; 79.47 a month, 6.16 a day up to 10 days a month. |
| 2026-12-16 | claude-opus-5-5 (ai) | The sickness and injury treatment of art. 39 of the CCNL of 2012 and art. 43 of the CCNL of 10 December 2026. | corrected | Art. 39 a of 2012: 100% of the net pay up to the 180th day, where the bundle had 50% and 75% from an unverified record.<br>Art. 43 of 2026: the net cap makes days 18-180 100% of the net pay; the 90% bands stay gross.<br>Arts. 39 b and 43: the injury top-up to 100% of the net pay up to the 180th day was not encoded. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 52 of the CCNL of 2012, PDF p. 26, and art. 57 of that of 10 December 2026, p. 38 (page images). | corrected | 15%, then 20% from 11 December 2026, 30% and 50% match the texts; the source had no page. |
| 2026-12-24 | claude-opus-5-6 (ai) | The working week and the hourly divisor, PDF pages 8 and 37, on the page images. | corrected | The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 38 hours. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `H` | Livello H | € 3,624.15 | 2028-01-01 |
| `G` | Livello G | € 3,024.44 | 2028-01-01 |
| `F` | Livello F | € 2,305.05 | 2028-01-01 |
| `E3` | Livello E3 | € 1,986.60 | 2028-01-01 |
| `E2` | Livello E2 | € 1,920.60 | 2028-01-01 |
| `E1` | Livello E1 | € 1,705.62 | 2028-01-01 |
| `D3` | Livello D3 | € 1,645.67 | 2028-01-01 |
| `D2` | Livello D2 | € 1,609.66 | 2028-01-01 |
| `D1` | Livello D1 | € 1,561.78 | 2028-01-01 |
| `C` | Livello C | € 1,561.78 | 2028-01-01 |
| `B` | Livello B | € 1,442.85 | 2028-01-01 |
| `A` | Livello A | € 1,345.93 | 2028-01-01 |

## Seniority increments

**Cadence:** every 60 months  
**Maximum:** 1 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 40.00 |
| `B` | € 40.00 |
| `C` | € 40.00 |
| `D1` | € 40.00 |
| `D2` | € 40.00 |
| `D3` | € 40.00 |
| `E1` | € 40.00 |
| `E2` | € 40.00 |
| `E3` | € 40.00 |
| `F` | € 0.00 |
| `G` | € 0.00 |
| `H` | € 0.00 |

## Apprenticeship

**professionalizzante - livelli A-D** (type: `percentage`)  
Destination levels: `A`, `B`, `C`, `D1`, `D2`, `D3`  
percentage: 0.90

**professionalizzante - livelli E-F** (type: `percentage`)  
Destination levels: `E1`, `E2`, `E3`, `F`  
percentage: 0.90

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "rsa-aiop/apprenticeship_under_classification · base_salary · impact yes · resolved"
    Apprenticeship: art. 23 pays the apprentice a share of the minimo of the destination level, 80% then 90% (A-D: 18 + 18 months; E-F: 21 + 21 months); the earlier note read it as sotto-inquadramento. (review of 2026-12-04)

    **Applies when:** `base_salary` applies.

    **Remediation:** Resolved: percentage tracks of art. 23 (review of 2026-12-04).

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
| Original CCNL signed 22/03/2012, effective 01/04/2012. Art. 49 salary table, Art. 51 hourly divisor, Art. 54 tredicesima. | altro | 2012-03-22 | [↗](https://acopnazionale.it/wp-content/uploads/2022/03/ccnl-rsa-aiop-2012.pdf) |
| Accordo ponte 03/10/2023, effective 01/10/2023, valid to 30/06/2024. Full salary table confirmed. | altro | 2023-10-03 | [↗](https://www.frgeditore.it/images/cop/pdf/titolo-6/ccnl/rsa/63_accordo_3-10-2023_aiop.pdf) |
| AIOP RSA bridge agreement signed 3 October 2023, ratified 24 October 2023 | associazione | 2023-10-03 | [↗](https://www.aiop.it/Portals/0/documenti/CCNL/Accordo%20ponte%20RSA%202021-2023.pdf) |

??? note "Coverage notes"
    CCNL T091 — AIOP RSA. Conglobated. 12 levels: A-B-C-D1-D2-D3-E1-E2-E3-F-G-H. Divisor 173 (art. 51 of 2012) until 10 December 2026, 165 from 11 December 2026 (art. 56 of the CCNL of 10 December 2026), 13 months. Original 2012 contract, updated by the accordo ponte of October 2023 and renewed on 10 December 2026.
    
    Accordo ponte (Oct 2023) table in force until 31 December 2026: the CCNL of 10 December 2026 (effects from 11 December, art. 4) gives no 2026 table; its art. 54 sets the minimo totale from 1 January 2027 and 1 January 2028. Not modelled from the 2026 CCNL yet: level D4 (assistente infermiere, classification of p. 33, no minimum in art. 54); the collective superminimo of art. 54 (individual, for holders of the 2012 one); the further comporto of a disabled worker (art. 43); meal, lodging and split-shift amounts. Modelled from 11 December 2026: the sickness top-up at 90% of the gross pay then 100% of the net pay (art. 43), weekday overtime at 20% (art. 57), the holiday allowance of 17.82 or 8.91 EUR per turn (art. 60, HolidayWorkEvent.service over_half_shift or half_shift, asked when not stated), the indennità di posizione of art. 53 (40 EUR after 5 years in the same company and level, already in art. 48 of 2012, 20 more after 10 and after 20, levels A-E3; Employment.level_started_on), the pronta disponibilità of art. 58 (17.00 EUR per 12 hours, a shorter turn pro rata plus 10%) and the residential reperibilità of art. 60, already in art. 55 of 2012 (StandbyEvent residential_month at 79.47 EUR, residential_day at 6.16 for up to 10 occasional days a month; beyond 10 days report the month). (review of 2026-12-16)
    
    APPRENTICE SENIORITY (art. 23, PDF p. 11): what the apprenticeship article does not rule follows the rules of the staff hired without a term, so an apprentice accrues the seniority award of art. 48 of the level (40 euro after five years in the same firm and level), which a 36- or 42-month apprenticeship does not reach on its own.
    
    COMPORTO OF SEVERAL ILLNESSES (Malattia - conservazione del posto, PDF p. 39, https://www.aiop.it/Portals/0/documenti/CCNL/ccnl_AiopRSA_v1_0.pdf, sha256 278e7c71b2b22f866dedd0aa4b89357df908966b3ce80d7c39fa58dc39744e4e): 'Il datore di lavoro può recedere dal rapporto allorquando il lavoratore si assenti oltre il limite dei dodici mesi complessivi (sommando tutti gli eventi) nell'arco di un quadriennio mobile.' Modelled as sickness_rules.comporto_windows: 365 days within the 48 months before the day; 12 months as 365 days; the 2 more months of a relapse with a long hospital stay are not modelled.
    
    TERMINATION NOTICE (art. 66 of the CCNL of 10 December 2026, same lengths as art. 60 of 2012): 15 days of actual work for levels A, B and C, 30 calendar days for the others, dismissal and resignation alike; from the next 16th or 1st for an act received from 11 December 2026, the day after before; the indemnity is in the TFR base (art. 67). Level D4 (assistente infermiere) of art. 45 is not in the bundle: the signed text sets no pay for it.
    
    SICKNESS AND INJURY (art. 39 of 2012, art. 43 of 2026): before 11 December 2026 sickness is topped up to 100% of the net pay up to the 180th day, counted per episode, not over the two years the clause names (repeated episodes are paid more); from 11 December 2026 90% of the gross pay to day 17 and 100% of the net pay from day 18 to day 180, the net cap of the clause. A work injury: full pay up to the INAIL indemnity, then 100% of the net pay up to the 180th day.
    
    Seniority: CCNL RSA-AIOP provides a flat EUR 40/month after 5 years of service (levels A-E3 only; F/G/H excluded). Modelled as cadence_months=60, maximum_count=1 — correct for new hires (single increment at month 60). The separate October 2023 seniority premium is modelled for employees with ten years at the same employer or group at signing (3 October 2023), using the caller-supplied employment start date as the start of group service. Earlier service at another group company must be reflected in that date; without a known start date the premium is not paid. Ratification is confirmed by the signed AIOP copy. The premium clause does not separately state a start date; 1 October 2023 is inferred from the agreement's effective date. No later replacement agreement has been verified; the 2023 agreement provides for continuation or annual renewal pending replacement, so the allowance remains open-ended pending evidence of a later change or absorption. The service in the Azienda or Gruppo is a fact of the employer: the caller states it as the start of service (maintainer decision of 2026-12-05).
    

## Raw data

The contract file this page is generated from: [`agreement/rsa-aiop.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/rsa-aiop.json).

## Usage example

```python
--8<-- "docs/examples/agreement/rsa-aiop/example.py"
```
