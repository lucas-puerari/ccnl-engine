# CCNL Laterizi e Manufatti Cementizi - Industria

| | |
|---|---|
| **CNEL code** | `F021` |
| **Sector** | industria |
| **Family** | `materiali-estrattive` |
| **Tax sector** | `industria` |
| **Last renewal** | 2022-05-31 |
| **Workers (est.)** | ~17k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Confindustria Ceramica Raggruppamento Laterizi
    - Assobeton
    - FENEAL-UIL
    - FILCA-CISL
    - FILLEA-CGIL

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
| **Rule provenance** | 62 verified / 62 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2022-05-31 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-07-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 26 - Tredicesima mensilità (p. 42): "Nel caso di inizio o di cessazione del rapporto di lavoro nel corso dell'anno, saranno corrisposti tanti dodicesimi della 13ª mensilità per quanti sono i mesi di servizio prestato presso l'azienda. La frazione di mese superiore ai 15 giorni sarà considerata agli effetti della 13ª mensilità come un mese intero.". Match: more_than 15. |
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 19 values found verbatim on the cited pages and marked verified; 66 left as they were (derived or not on a text page). |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 32 values read identically by both readings and equal to the file. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | level_e_first_period_one_below: Art. 9 expressly specifies F pay for E-destination apprentices in the first 6 months and E pay in the next 6 months; the general two-level rule is expressly qualified for E. The existing professionalizzante_12 track uses levels_below=1 then 0, and level_below selects F (order 1)  |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Whether and how apprentices accrue seniority increments. | corrected | Art. 9 - Apprendistato (PDF p. 25): il periodo di apprendistato, per il lavoratore confermato a tempo indeterminato, verrà computato nell’anzianità di servizio, oltre che ai fini previsti dalla legge, ai fini di tutti gli istituti disciplinati dal contratto collettivo nazionale di lavoro.<br>The apprentice_seniority limitation is replaced by the rule the text gives. |
| 2026-11-29 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[1:night], bands[2:night_early], bands[4:holiday], bands[5:holiday], bands[6:rest_day], bands[7:rest_day], bands[8:sunday], bands[9:sunday], bands[10:night_holiday], bands[11:night_holiday], bands[12:night_shift], bands[13:night_shift], bands[14:day_shift], bands[15:day_shift].<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[3:night]: more night bands the engine cannot tell apart; travel: kind share applied by hand. |
| 2026-12-19 | claude-opus-5-5 (ai) | Pension fund ARCO and health fund ALTEA, art. 55 (2020) and its renewal of 31 October 2025. | corrected | The bundle had no ARCO and no ALTEA. Art. 55 sets ARCO at 1.80% employer and 1.50% worker, 1.90% employer from July 2026 and 2% from January 2028; ALTEA 3 euro worker and 6 employer, 7 from January 2025 and 12 from January 2026. |
| 2026-12-19 | claude-opus-5-5 (ai) | Annual leave, arts. 81 and 88. | corrected | The bundle gave 20 days to every worker; art. 88 gives the impiegati 21 days beyond 10 years and 25 beyond 16. |
| 2026-12-19 | claude-opus-5-5 (ai) | Sickness pay and comporto, arts. 77 and 93. | corrected | The bundle paid 180 days in full per episode with no half-pay band; arts. 77 and 93 pay 6 months in full and 6 at half, the episodes summed over 30 months, the operai on the net pay. |
| 2026-12-19 | claude-opus-5-5 (ai) | The overtime premiums of arts. 67 (operai) and 87 (impiegati and quadri) of the CCNL of 12 February 2020, unchanged by the renewals of 2022 and 2025. | corrected | The bundle paid every overtime hour 30% weekday, 50% night, 60% holiday and 80% night holiday for all categories, on an unverified derived source; the text pays 27% up to 48 weekly hours and 30% beyond, with night, holiday and night-holiday rates that differ between operai (37/50, 47/50, 57/60) and impiegati (47/50, 52/55, 72/75). |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 88 of the signed CCNL of 12 February 2020 (p. 79), the ferie of the impiegati by seniority. | corrected | The bundle gave every worker 20 days; art. 88 gives the impiegati one more day after 10 years and five weeks after 16. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 35 ter of the renewal of 31 May 2022 (p. 10), the maternity top-up. | corrected | The bundle had no maternity top-up: INPS 80% alone. The 2022 renewal tops it up to 100% of the ordinary pay. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 33 of the renewal of 31 October 2025 (p. 10), the sick pay of the serious illnesses. | corrected | The bundle paid a serious illness like any other (6 + 6 months); the 2025 renewal gives 8 months at 100% and 6 at 50%. |
| 2026-12-19 | claude-opus-5-5 (ai) | The minimi of the 2025 renewal (ipotesi, p. 9), every level from October 2025 to July 2028. | corrected | AS and ASQ were one cent above the sum of the increases from July 2026 (2491.60, 2580.57, 2588.66): corrected to 2491.59, 2580.56, 2588.65. The other levels match. The tranches cited the 2022 text: now the 2025 table of increases. |
| 2026-12-19 | claude-opus-5-5 (ai) | Arts. 23 and 68 of the CCNL of 12 February 2020 (PDF pp. 40 and 70-71), the pay and the hourly quota of the discontinuous workers. | corrected | The bundle paid a discontinuous worker the 40-hour pay and divided it by 174. Art. 68 adds an hourly quota for each weekly hour beyond 40, art. 23 divides by 217.5 at 50 hours: the minimo and contingenza are now times hours/40 and the divisor 4.35 x hours, the hourly quota unchanged.<br>Not modelled: the 27% and 30% for the hours beyond 50 and 60 (they need a discontinuous role on the overtime bands) and the 5% of the workers 'collegate col ciclo produttivo' between 40 and 50 hours. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 68 of the CCNL of 12 February 2020 (PDF pp. 70-71): the overtime of the discontinuous operai beyond 50 and 60 weekly hours. | corrected | The discontinuous operai were paid the 30% of art. 67 from the 49th weekly hour; art. 68 pays 27% to the 60th and 30% beyond.<br>The 5% for the hours from the 41st to the 50th of the workers linked to the production cycle is not modelled: it needs to know which discontinuous workers are so linked. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 68 of the CCNL of 12 February 2020 (PDF p. 71), the 5% of the discontinuous workers tied to the production cycle. | corrected | The bundle paid the discontinuous long week without the 5% of minimo and contingenza on the hours from 41 to 50 that art. 68 adds for the 'mansioni collegate col ciclo produttivo': now an allowance to the role ciclo_produttivo. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arco enrolment fee: the fund's scheda 'I costi' in force from 2 November 2026 (p. 1) and its manual for the employers 02/2026 (pp. 4, 11, 21), against art. 55 of the CCNL (pp. 66-67). | corrected | The enrolment fee of Arco, 10.33 EUR withheld from the worker who pays the ordinary contribution, was not modelled; the employer owes no share. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 83 and 96 of the CCNL of 12 February 2020 (PDF pp. 76, 81-82) with arts. 6, 7, 9 and 54 (pp. 16-17, 25, 64-65); art. 83 as printed again by the renewal of 31 May 2022 (PDF p. 11, page image); the renewal of 2025, which does not touch either article. | corrected | The bundle levels B, C, D and E hold impiegati (first declaratoria) and operai (second): the bands of those levels name the category.<br>The renewal of 2022 strikes out the halving of the resignation notice of the operai; the text of 2020 alone would give 3, 4 and 5 days. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 5 (PDF p. 16), 7 (p. 17) and 9 (pp. 24-25) of the CCNL of 12 February 2020, read on the images of the pages. | corrected | The apprentice for quadro counted ASQ as a level above AS: the second period paid the whole minimum of the destination. |
| 2026-12-23 | claude-opus-5-6 (ai) | How long the maternity top-up lasts: Art. 35 ter - Maternità Obbligatoria, PDF p. 10 (page image). | corrected | The file counted 150 days of leave, which the clause does not say: The clause sets no length: its title, "Maternità Obbligatoria", is the only words that say which leave it is for, and the part above the sentence is an "Omissis". The whole compulsory leave is our reading. The text of 12 February 2020 (PDF pp. 54-55) has no top-up.<br>The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>The table of February 2025 precedes this agreement and is part of the minimo before the renewal. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `ASQ` | Quadri AS — Impiegati inquadrati al livello AS con responsabilita di coordinamento e gestione di settori fondamentali | € 2,588.65 | 2028-07-01 |
| `AS` | AS — Impiegati con funzioni direttive e discrezionalita di poteri | € 2,588.65 | 2028-07-01 |
| `A` | A — Impiegati con funzioni autonome di guida e coordinamento | € 2,176.82 | 2028-07-01 |
| `B` | B — Impiegati e Operai con mansioni di concetto o manutenzione impianti con coordinamento | € 1,776.77 | 2028-07-01 |
| `CS` | CS — Operai specializzati con interventi elettrici/elettronici o coordinamento squadra | € 1,681.04 | 2028-07-01 |
| `C` | C — Impiegati e Operai con autonomia esecutiva e conoscenze professionali specifiche | € 1,599.23 | 2028-07-01 |
| `D` | D — Impiegati con mansioni d'ordine e Operai con capacita tecnico-pratiche | € 1,485.67 | 2028-07-01 |
| `E` | E — Impiegati con mansioni esecutive generiche e Operai con capacita pratica di mestiere | € 1,377.67 | 2028-07-01 |
| `F` | F — Operai con semplici conoscenze conseguibili con breve pratica (incl. superminimo 4.13 EUR) | € 1,178.55 | 2028-07-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `ASQ` | € 14.72 |
| `AS` | € 14.72 |
| `A` | € 11.71 |
| `B` | € 9.60 |
| `CS` | € 8.70 |
| `C` | € 8.32 |
| `D` | € 7.87 |
| `E` | € 7.23 |
| `F` | € 6.79 |

## Apprenticeship

**professionalizzante_36_quadri** (type: `under_classification`)  
Destination levels: `ASQ`

**professionalizzante_36** (type: `under_classification`)  
Destination levels: `AS`, `A`, `B`

**professionalizzante_30** (type: `under_classification`)  
Destination levels: `CS`, `C`

**professionalizzante_24** (type: `under_classification`)  
Destination levels: `D`

**professionalizzante_12** (type: `under_classification`)  
Destination levels: `E`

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
| https://www.filcacisl.it/sindacato/wp-content/uploads/2022/06/Ccnl-laterizi-manufatti-industria-31-5-2022.pdf | altro | 2022-05-31 | [↗](https://www.filcacisl.it/sindacato/wp-content/uploads/2022/06/Ccnl-laterizi-manufatti-industria-31-5-2022.pdf) |
| https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/LATERIZI/Ipotesi_di_Accordo_Rinnovo_CCNL_Laterizi_e_manufatti_31.10.2025.pdf | altro | 2025-10-31 | [↗](https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/LATERIZI/Ipotesi_di_Accordo_Rinnovo_CCNL_Laterizi_e_manufatti_31.10.2025.pdf) |
| https://www.filcacisl.it/sindacato/wp-content/uploads/2025/02/Tabella-retributiva-CCNL-Laterizi-INDUSTRIA-DA-FEBBRAIO-2025.pdf | tabella_retributiva | 2022-05-31 | [↗](https://www.filcacisl.it/sindacato/wp-content/uploads/2025/02/Tabella-retributiva-CCNL-Laterizi-INDUSTRIA-DA-FEBBRAIO-2025.pdf) |
| https://lawinsider.com/it/contracts/euRWxUzbye9 | altro | 2020-02-12 | [↗](https://lawinsider.com/it/contracts/euRWxUzbye9) |
| https://www.thaler.it/assets/files/Transparenzdekret/Laterizi_-_Aziende_industriali.pdf | tabella_retributiva | — | [↗](https://www.thaler.it/assets/files/Transparenzdekret/Laterizi_-_Aziende_industriali.pdf) |

??? note "Coverage notes"
    SALARY MODEL: split. base_salary = paga tabellare (TEM), varying by level and tranche. fixed_allowances per level: CONTINGENZA (frozen since 1993 Protocol) + EDR (10.33 EUR, all levels). Level AS also carries Indennita di funzione quadri (51.65 EUR) — applied to ASQ level only. Source: FILCA-CISL tabella retributiva (2022 and 2025 renewals); thaler.it parametri contrattuali.
    
    SALARY TABLE: 2022 contract (decorrenza 01/04/2022, signed 31/05/2022): 3 tranches at 01/07/2022, 01/10/2023, 01/02/2025. 2025 contract (decorrenza 01/10/2025, signed 31/10/2025): 4 tranches at 01/10/2025, 01/07/2026, 01/07/2027, 01/07/2028. Sources: FILCA-CISL salary tables (primary).
    
    HOURLY DIVISOR: 174. Source: thaler.it parametri contrattuali ('Divisori Giornaliero: 174'). Consistent with 40h/week standard (40 x 52 / 12 = 173.33 rounded to 174) and confirmed by filleacgil.it lapidei CCNL text referencing the same divisor.
    
    APPRENTICESHIP: under_classification, Art. 9 Apprendistato professionalizzante from 12/02/2020 CCNL organic text (lawinsider.com/it/contracts/euRWxUzbye9). Checked 2022 renewal (modified articles: 13, 14, 21, 31, 33, 35bis, 35ter, 52 — Art. 9 absent) and 2025 renewal (modified articles: 3, 4, 9bis, 13, 21, 32, 33, 35bis, 35ter, 53, 55, 66 — Art. 9 absent). Art. 9 unchanged in both renewals; 2020 text governs. The levels below are counted on the 8 levels of art. 5 (PDF p. 16): CS is one of them, ASQ is AS with the allowance of the quadri and is not.
    
    ASQ SENIORITY: the art. 22 table (CCNL 12/02/2020, PDF pp. 38-39, https://www.filleacgil.net/images/MORELLO/CCNL12.2.2020laterizi-manufatti-industria.pdf, sha256 d26fb2b0ebd79c0562f7e786d77cc25d97b894369b0a34841163a46acd6e1e0b) lists AS, A, B, CS, C, D, E, F and no quadro row; art. 7 (PDF p. 17) gives the quadro 'le caratteristiche della declaratoria di cui alla categoria AS' and 'Salvo quanto di seguito specificatamente previsto, ai quadri si applicano le norme contrattuali e di leggi relative agli impiegati con funzioni direttive': the ASQ takes the AS scatto, 14.72 EUR a biennio, up to five. Read on 2026-11-29.
    
    LEVEL F SUPERMINIMO: FILCA-CISL table note: 'Nel livello F e compreso l'importo di euro 4,13 a titolo di superminimo.' The 4.13 EUR is already embedded in the base_salary values for level F across all tranches. No separate fixed_allowance added.
    
    ASQ LEVEL: distinct classification from AS. Quadri (ASQ) hold the same paga tabellare as AS but additionally receive the Indennita di funzione quadri (51.65 EUR/month). Source: thaler.it 'Livelli e Qualifiche' table and 'Indennita funzione quadri: 51.65 euro mensili lordi'. FILCA-CISL salary table groups AS+quadri in a single row labelled 'A S' with Supermin.individ.=51.65; lavoro-economia.it c=131 shows separate ASQ and AS totals.
    
    ARCO FUND: employer complementary pension contribution from 01/07/2026 = 1.90%, from 01/01/2028 = 2.00% (2025 renewal Art. 55). The ARCO base is: paga tabellare + contingenza + EDR + indennita funzione quadri (where applicable). Not modelled: parameters.employer_funds holds no ARCO fund, so a PensionFundEnrolment in ARCO is rejected; the schema holds CCNL pension funds on enrolment (employer_funds), as other CCNLs do (review of 2026-10-30)
    
    APPRENTICE SENIORITY (art. 9, PDF p. 25): during the apprenticeship the pay is the minimum of the level of each period (minimo, ex contingenza, EDR), without increments (apprentice_amount 0); for a worker kept on, the whole apprenticeship counts in the seniority for every institute (apprenticeship_credit_share 1).
    
    TAX SECTOR: industria. Brick and tile makers are classified in the industria, class 11 'Lavorazione dei minerali non metalliferi' (category 08 'Produzione di materiali da costruzione in laterizio'; ATECO 23.32.00 'Fabbricazione di mattoni, tegole ed altri prodotti per l'edilizia in terracotta' takes CSC 11108), and concrete products in category 11, not in the class 13 of the edilizia: INPS, Manuale di classificazione dei datori di lavoro ai fini previdenziali e assistenziali, maggio 2021 (https://www.inps.it/content/dam/inps-site/pdf/allegati/3212KEY-manuale_di_classificazione_dei_datori_di_lavoro_maggio_2021.pdf, sha256 ad8704fbb47ccf22b7f3728a2537351294a12b2aa031a7bb2cce88121d884678), pp. 29 and 96. Their CIGO is the 1.70% / 2.00% of the industrial firms (D.Lgs. 148/2015 art. 13 c. 1 (Normattiva, text in force on 2026-10-14, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-09-14;148~art13!vig=2026-10-14, snapshot sha256 3f7019a244e01d36ac8e7c9e25bcf058c777c8ed758418ba261d83867672c46a), lett. a-b), not the 4.70% of the 'operai delle imprese dell'industria e artigianato edile' (lett. c) the edilizia table carries.
    
    TERMINATION NOTICE: operai (art. 83, as amended on 31 May 2022) 6, 8, 10 working days up to 5, 10, over 10 years, the same for resignation, from any day; impiegati and quadri (art. 96) AS and A 2, 3, 4 months, B and C 1.5, 2, 2.5, D and E 1, 1.5, 2, from the next 1st or 16th. Levels B, C, D and E hold operai and impiegati: Employment.category selects the ladder. The notice may not overlap the ferie (arts. 82, 96), which the engine does not move. A worker who resigns past the comporto owes no notice (art. 33): the withholding is asked by the caller.
    

## Raw data

The contract file this page is generated from: [`agreement/laterizi-industria-f021.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/laterizi-industria-f021.json).

## Usage example

```python
--8<-- "docs/examples/agreement/laterizi-industria-f021/example.py"
```
