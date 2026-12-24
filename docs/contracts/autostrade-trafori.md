# CCNL Autostrade e Trafori Concessionari

| | |
|---|---|
| **CNEL code** | `I192` |
| **Sector** | autostrade e trafori — addetti alle concessionarie autostradali |
| **Family** | `trasporti-logistica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2023-01-01 |
| **Workers (est.)** | ~15k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - AISCAT
    - FILT-CGIL
    - FIT-CISL
    - UILTRASPORTI

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | base_salary |

2 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 66 verified / 93 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2023-01-01 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | Art. 10 apprenticeship of the stesura of 5 July 2024 (pp. 20-21, OCR). Art. 32 c. 1 elements of the retribuzione (p. 54, OCR). | corrected | Apprentices are paid 80/85/95% over 36 months, not 100% and not by under-classification as the note claimed.<br>Apprentices accrue the level seniority increments, scaled by the apprenticeship percentage (art. 32 c. 1 a) puts them in the stipendio). |
| 2026-11-07 | claude-opus-5-5 (ai) | Minimi tabellari 2023-2025 (p. 168) and I.D.R. 2021 (p. 169) of the 5 July 2024 text, read on the page image. | corrected | The 2023-2024 minimums were shifted by one tranche (the 1/8/2023 amounts dated 1 January 2023, and so on) and the August tranches were missing: periods rebuilt on the printed dates 31/07/2023, 1/8/2023, 1/1/2024, 1/8/2024, 1/1/2025.<br>Cent errors on C plus, B1 plus and B plus corrected to the printed amounts.<br>I.D.R. 2021 is due from December 2021: before January 2024 it is the printed amount of the level, not zero (D 10,14, not 10,13). |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the OCR of the source. | corrected | Added the comporto window; the pay bands of the CCNL are recorded as a limitation. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (art. 6 e art. 22, PDF p. 33): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant CONTINGENZA = true: Art. 22 include contingenza e elemento differenziato 1997; gli altri elementi non vi figurano (IDR 2021 successivo, funzione separata); EDR 1991 non identificato nell’elenco art. 22.<br>apprenticeship_pct_relevant EDR_1997 = true: Art. 22 include contingenza e elemento differenziato 1997; gli altri elementi non vi figurano (IDR 2021 successivo, funzione separata); EDR 1991 non identificato nell’elenco art. 22.<br>apprenticeship_pct_relevant IND_FUNZIONE = false: Art. 22 include contingenza e elemento differenziato 1997; gli altri elementi non vi figurano (IDR 2021 successivo, funzione separata); EDR 1991 non identificato nell’elenco art. 22.<br>Clause: Per quanto concerne la retribuzione, come definita all’art. 22, la stessa sarà ero-
gata con le seguenti modalità:
    - 80% per i primi12 mesi;
    - 85% per i secondi 12 mesi;
    - 95% per i successivi mesi.

   Agli apprendisti, oltre l’indicato trattamento economico, spetta ogni altro isti-
   tuto economico — normativo, previsto dal presente c.c.n.l. per i lavoratori a
   tempo indeterminato |
| 2026-11-16 | claude-opus-5-5 (ai) | The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256. | corrected | Sourced: parameters.accrual_rule. |
| 2026-11-28 | claude-opus-5-5 (ai) | The elements the apprenticeship percentage applies to. | corrected | The percentage applies to the retribuzione of art. 32 c. 1 (stipendio and contingenza; the elemento differenziato 1997 in the earlier art. 22, review of 2026-11-16); the EDR 1991 and the IDR 2021 are not in it: apprenticeship_pct_relevant false, paid in full. |
| 2026-11-29 | claude-opus-5-5 (ai) | Art. 21 cc. 5 and 8 of the accordo of 26 June 2026 (PDF pp. 17-18, scan), as quoted in the sickness note. | corrected | Art. 21 c. 5: 100% for 183 (213) days and 75% for 182 (213) more within the comporto of 365 (426) days over 547 days: modelled as a cumulation with window_days, replacing the 180-day full pay. |
| 2026-11-29 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[0:holiday], bands[1:night_holiday], bands[2:night_shift], bands[3:night_holiday_shift]. |
| 2026-12-13 | claude-opus-5-5 (ai) | The notice, proposed by a separate model from the signed text in force in 2026 and checked on its pages. | corrected | Notice article read on PDF p. 64–65: every band of the table and the resignation rule checked against the proposal; 18 bands encoded. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>The tables of 2024 and 2025 are tranches of the CCNL of 18 July 2023, signed before the window: no 5% tax before August 2026. |
| 2026-12-23 | claude-opus-5-6 (ai) | The una tantum of the renewal of 26 June 2026, pp. 49-50, read on the page images, and art. 10 of the stesura of 5 July 2024, pp. 20-21. | corrected | The one-off of July 2026 was missing: 700.00 at level C for the months from July 2025 to June 2026, 60 or 70% to a part time.<br>Not a share of the hours: a part time of 20 hours takes 70%, one of 10 hours 60%. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 35, PDF p. 63, and art. 68, p. 133 (page images); artt. 67, 74, 75, 77 and 78, p. 132 and 155 to 159 (text layer). | corrected | The overtime hour left out 1/12 of the 13th and of the premio annuo (art. 35 c. 2).<br>The hour held the E.D.R. of 1992 and the I.D.R., which art. 74 c. 1 and art. 75 leave out.<br>No rule said that the superminimo enters the hour, and a worker with one was refused.<br>30%, 50%, 65% and 85% match the text. |
| 2026-12-24 | claude-opus-5-6 (ai) | The una tantum of 26 June 2026 of the five sezioni speciali, pp. 49-50, read on the page images, and the names of the sections, p. 3 of the stesura of 5 July 2024. | corrected | Every worker was paid the table of sezione 1: at level C 700.00 against 339.58 in sezione 2, 433.24 in sezione 3, 477.68 in sezione 4 and none in sezione 5.<br>Sections 2 to 5 have their own minimi and clauses too (pp. 23-24 and 47-48 of the renewal, pp. 178-197 of the stesura): not read into this file, so a run of those sections is not payable. |
| 2026-12-24 | claude-opus-5-6 (ai) | The hour of the workers on shifts and of the part-time staff, art. 35 cc. 1, 2 and 5, p. 63, page image. | corrected | Overtime of a worker on shifts was over 167 and not 170, and that of a part-time worker held 1/12 of the 13th and of the premio annuo, which c. 5 leaves out: a notice said so, the amount was wrong.<br>The note to art. 35 puts cc. 1, 2, 3 and 5 aside for the companies of ACAP. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `AQ` | Livello AQ (Quadro) | € 3,430.84 | 2028-01-01 |
| `A` | Livello A | € 3,430.84 | 2028-01-01 |
| `A1` | Livello A1 | € 3,065.88 | 2028-01-01 |
| `B+` | Livello B Superiore | € 2,803.04 | 2028-01-01 |
| `B` | Livello B | € 2,700.85 | 2028-01-01 |
| `B1+` | Livello B1 Superiore | € 2,569.52 | 2028-01-01 |
| `B1` | Livello B1 | € 2,467.30 | 2028-01-01 |
| `C+` | Livello C Superiore | € 2,262.89 | 2028-01-01 |
| `C` | Livello C | € 2,160.70 | 2028-01-01 |
| `C1` | Livello C1 | € 1,970.92 | 2028-01-01 |
| `D` | Livello D | € 1,459.92 | 2028-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 9 increments

| Level | Increment (monthly) |
|---|---:|
| `D` | € 24.17 |
| `C1` | € 25.49 |
| `C` | € 26.47 |
| `C+` | € 26.47 |
| `B1` | € 28.59 |
| `B1+` | € 28.59 |
| `B` | € 30.68 |
| `B+` | € 30.68 |
| `A1` | € 33.58 |
| `A` | € 36.48 |
| `AQ` | € 36.48 |

## Apprenticeship

**professionalizzante** (type: `percentage`)  
Destination levels: `D`, `C1`, `C`, `C+`, `B1`, `B1+`, `B`, `B+`, `A1`, `A`, `AQ`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "autostrade-trafori/apprenticeship_full_pay_passthrough · base_salary · impact yes · resolved"
    APPRENTICESHIP (Art. 10 cc. 7-8, pp. 20-21 of the stesura signed 5 July 2024): 36 months for every profile, paid 80% the first 12 months, 85% the next 12, 95% after; the renewal of 26 June 2026 does not amend art. 10.

    **Applies when:** `base_salary` applies.

    **Remediation:** Resolved: percentages of art. 10, read on 2026-11-06.

!!! warning "autostrade-trafori/sections_two_to_five_paid_as_section_one · base_salary · impact yes · open"
    SECTIONS 2 TO 5: only the una tantum of July 2026 follows the sezione speciale of the employer. The minimi, the seniority increments, the overtime, holiday and night percentages, the ferie, the extra months and the ASTRI fund of this file are those of sezione 1. At level C sezione 2 the minimo and the contingenza are 1,448.92 (renewal of 26 June 2026, p. 23), while the engine pays 2,593.63 of gross in July 2026 before the una tantum. Tables: renewal pp. 23-24 and 47-48; clauses: stesura of 5 July 2024 pp. 178-197.

    **Applies when:** `base_salary` applies.

    **Remediation:** Model the minimi and the clauses of sections 2 to 5, by EmployerProfile.subsector.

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
| 2023 CCNL: tranches 01/01/2023, 01/06/2023, 01/01/2024, 01/01/2025. 2026 CCNL renewal: tranches 01/08/2026, 01/01/2027, 01/08/2027, 01/01/2028. Fixed components: contingenza (frozen 1991), EDR 1991 (13m), EDR 1997 (frozen), IDR 2021 (from 01/08/2023). Research via AI-assisted extraction from AISCAT/CCNL sources. | tabella_retributiva | 2023-01-01 | [↗](https://www.aiscat.it/contratto-collettivo-autostrade-trafori) |

??? note "Coverage notes"
    CCNL I192 — Autostrade e Trafori Concessionari. Split model: paga base (minimo tabellare) + CONTINGENZA (frozen, 14m) + EDR 1991 (13m, EUR 10.33 uniform) + EDR 1997 (frozen, 14m, per-level) + IDR 2021 (14m, 2 tranches). AQ level has additional Indennità di Funzione EUR 72.30/month (14m). Seniority: 9 biennali.
    
    Contract covers two renewal periods: 2023 CCNL (01/01/2023–01/01/2025) and 2026 CCNL (01/08/2026–01/01/2028 open). Gap period 01/01/2025–01/08/2026 modeled at 2023 final-tranche values (inter-contract ultrattività).
    
    INPS: uses 2026-industria.json (TaxSector.INDUSTRIA). Divisor 167 derived from contract sources.
    
    Levels B+, B1+, C+ are parametrically derived as D × param/100 for the 2023 contract tranches (params: B+=192, B1+=176, C+=155). Verified against D values to within rounding. 2026 contract values taken from research agent sources.
    
    IDR 2021: modeled as 0.00 for 01/01/2023–01/08/2023 (element not yet established in first 2023 tranches). Period 1 values from 01/08/2023; period 2 from 01/01/2024 onwards.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 21 cc. 5, 8 (accordo 26 giugno 2026, scanned), PDF p. 17-18, https://www.filtcgil.it/images/CCNL_Filiera_AT_Accordo_rinnovo_26062026.pdf, sha256 17fb36b98ed7359b9b46111225a4cc30936fb97e8e62e6cbffbad71341bdddd7): 'per anzianità di servizio fino a 10 anni: conservazione del posto per 365 giorni e corresponsione dell'intera retribuzione per 183 giorni e del 75% di essa per altri 182 giorni; per anzianità di servizio oltre 10 anni: conservazione del posto per 426 giorni e corresponsione dell'intera retribuzione per 213 giorni e del 75% di essa per altri 213 giorni. [...] si terrà conto delle assenze complessivamente verificatesi nei 547 giorni continuativi precedenti ogni ultimo episodio morboso.' Modelled as sickness_rules.cumulation (365 or 426 days, with the pay bands, within the 547 days before the day).
    
    SICKNESS PAY BANDS (art. 21 c. 5): 100% for 183 days and 75% for 182 more (213 and 213 above 10 years of seniority), counted with the comporto over the 547 days before each last illness (sickness_rules.cumulation, bands with window_days 547).
    
    HOUR OF THE WORKERS ON SHIFTS (art. 35 c. 1): the hour is over 170 when the event states in_periodic_shift, over 167 when it does not. The companies of ACAP follow the protocol of 19 June 1976, not read: their hour is not modelled.
    

## Raw data

The contract file this page is generated from: [`agreement/autostrade-trafori.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/autostrade-trafori.json).

## Usage example

```python
--8<-- "docs/examples/agreement/autostrade-trafori/example.py"
```
