# CCNL per i lavoratori addetti all'industria orafa, argentiera e della gioielleria (Federorafi)

| | |
|---|---|
| **CNEL code** | `C021` |
| **Sector** | industria |
| **Family** | `metalmeccanica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2021-12-23 |
| **Workers (est.)** | ~18k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Federorafi
    - Fim-Cisl
    - Fiom-Cgil
    - Uilm-Uil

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
| **Rule provenance** | 46 verified / 31 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2021-12-23 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-06-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Disciplina speciale Parte prima, Art. 12 - Gratifica natalizia (operai); also Parte terza Art. 8 - Tredicesima mensilità, p. 93 (p. 85): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell’anno, il lavoratore ha diritto a tanti dodicesimi della gratifica natalizia quanti sono i mesi di anzianità di servizio presso l’azienda. La frazione di mese superiore ai 15 giorni viene considerata a questi effetti come mese intero.". Match: more_than 15. |
| 2026-11-01 | claude-opus-5-5 (ai) | Minimum pay from 1 October 2026 against the table of the signed 2026 renewal (scanned page 4 read as an image, checked against the FIOM-CGIL table of the same amounts). AI review only. | corrected | Added the minimums of 01/10/2026, 01/06/2027 and 01/06/2028 for levels 2 to 7 (7Q as 7); each equals the minimum of June 2025 plus the increment of the table 'Incrementi mensili' on the same page (2ª: 1574,39 + 42,85 = 1617,24).<br>Limitation renewal_2026_tables resolved. |
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 9 values found verbatim on the cited pages and marked verified; 21 left as they were (derived or not on a text page). |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (disciplina apprendistato, art. 6, PDF p. 119): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant IND_FUNZIONE = false: La retribuzione dell’apprendista è il minimo contrattuale del livello progressivo; qualifiche conseguibili solo dalla 3a alla 6a categoria: livello 7 e quadri 7Q non apprendibili.<br>apprenticeship_pct_relevant IND_FUNZIONE_QUADRI = false: La retribuzione dell’apprendista è il minimo contrattuale del livello progressivo; qualifiche conseguibili solo dalla 3a alla 6a categoria: livello 7 e quadri 7Q non apprendibili.<br>Clause: Il livello di inquadramento iniziale del lavoratore sarà inferiore di due livelli rispetto a quello di
destinazione. La retribuzione sarà corrispondente a quella minima contrattuale prevista per il livello
iniziale di inquadramento. Trascorso un terzo del periodo di apprendistato la retribuzione e
l’inquadramento saranno corrispondenti a quella minima contrattuale prevista per il livello superiore |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:night_shift], bands[2:night], bands[3:night_shift], bands[4:holiday], bands[5:sunday], bands[6:rest_day], travel. |
| 2026-12-10 | claude-opus-5-5 (ai) | The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text. | corrected | Art. 6, Parte prima (pp. 80-81) and Parte terza (p. 91): 'prime due ore 25%, ore successive 30%', with overtime 'contenuto in due ore giornaliere e otto settimanali'. OT_DIURNO_EXTRA had a weekly threshold of 8, which the engine read as 8 hours worked in the week (30% from the first overtime hour). The two hours are daily: the band now has hour_threshold_per_day 2 and no weekly threshold. |
| 2026-12-10 | claude-opus-5-5 (ai) | The night, holiday and Saturday overtime bands against art. 6 of the signed text. | corrected | Art. 6, Parte prima (PDF pp. 80-81) and Parte terza (p. 91), and the single article of the renewal of 23 December 2021 from 1 January 2022 (p. 14, read by OCR): overtime 25% for the first two hours and 30% after, work between 22 and 6 20% in rotating shifts and 30% outside them, holiday 45% (Parte terza 50%), holiday overtime 55%. No rate for night overtime and no clause on cumulation.<br>OT_NOTTURNO 0.50 had no source in the text (it matches the metalmeccanico table, not this one). Replaced by the overtime premium plus the 22-6 premium, by the turnista column: 55% and 60% past the second daily hour outside shifts, 45% and 50% in rotating shifts. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading); the reading of the higher premium alone (30%, or 20%) is the alternative, and the combined holiday-overtime row (55% < 25% + 45%) is the counterpoint, recorded in the provenance.<br>OT_FESTIVO 0.55 confirmed and sourced; it now also applies to Sunday overtime (art. 5: the Sundays are festivi), which the engine otherwise paid with the weekday bands.<br>Art. 6 (p. 81; Parte terza p. 91; renewal 2021 pp. 14-15): in a Monday-to-Friday week the Saturday overtime is paid 40% 'per tutte le ore lavorate nella giornata del sabato'. The bundle had no Saturday band, so the engine paid it with the weekday bands (25%): added OT_SABATO 0.40 (saturday kind).<br>Night-holiday overtime has no band (the text prints none); such an event still needs an explicit multiplier. |
| 2026-12-10 | claude-opus-5-5 (ai) | Whether the coverage notes say that night-holiday overtime is left to the caller. | corrected | Art. 6 (PDF pp. 80-81) prints overtime 25%/30%, 22-6 work 30% (20% in rotating shifts), holiday 45% and holiday overtime 55%, and no row for night holiday overtime. The bundle rightly holds no night_holiday band, but only the review of the overtime rates said so: added an info note on the overtime capability that the text is silent and the caller states the multiplier. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of Parte prima art. 7 (renewal of 10 February 2026) and Parte terza art. 11 (CCNL of 18 May 2017). | corrected | The notice was not encoded; the renewal of 2026 sets the operai notice in working days and the sickness and injury suspend a dismissal notice only. |
| 2026-12-22 | claude-opus-5-6 (ai) | The daily hour threshold of the overtime bands: which hours of the day it counts. | corrected | Overtime is the work 'eseguito dopo l'orario giornaliero' and row a) pays 25% for the 'prime due ore' and 30% for the 'ore successive' (2017 text, p. 81; art. 5 ter of the 2026 renewal, p. 19, read on the page): the hours of a day. The engine now places them from the events of the day; the notes that called the tier unpaid are corrected. |
| 2026-12-22 | claude-opus-5-6 (ai) | Cometa: art. 44 of the renewal of 23 December 2021 (p. 8, page image) and of the 2017 text (PDF pp. 69-70), with the fund's nota informativa Parte I and its vademecum for the employers, October 2026 (pp. 10-12). | corrected | The fund was not modelled: employer 2% (2.2% under 35), worker 1.2%, and the one-off fee of 5.16 EUR each of art. 44. |
| 2026-12-23 | claude-opus-5-6 (ai) | The passages from the second to the third category by the months at it (art. 4 C, points II and III, PDF pp. 37-38), and the two renewals for a change of them. | corrected | A worker past the months of a passage was paid at the level before with no word on it. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>The tables of December 2024 and June 2025 come from the CCNL of 23 December 2021, signed before the window: no 5% tax before October 2026. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `7Q` | Level 7Q — top-level quadri | € 2,624.22 | 2028-06-01 |
| `7` | Level 7 — quadri with significant managerial functions | € 2,624.22 | 2028-06-01 |
| `6` | Level 6 — employees with managerial functions or specialist technicians | € 2,413.48 | 2028-06-01 |
| `5S` | Level 5 Superior — workers with qualified executive autonomy | € 2,245.12 | 2028-06-01 |
| `5` | Level 5 — highly specialised workers and white-collar employees | € 2,103.47 | 2028-06-01 |
| `4` | Level 4 — specialist workers and qualified employees | € 1,968.91 | 2028-06-01 |
| `3` | Level 3 — skilled workers and employees | € 1,892.24 | 2028-06-01 |
| `2` | Level 2 — general workers and clerical employees | € 1,717.48 | 2028-06-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `2` | € 21.59 |
| `3` | € 25.05 |
| `4` | € 26.75 |
| `5` | € 29.64 |
| `5S` | € 32.43 |
| `6` | € 36.41 |
| `7` | € 40.96 |
| `7Q` | € 40.96 |

## Apprenticeship

**professionalizzante_standard** (type: `percentage`)  
Destination levels: `2`, `3`, `4`, `5`, `5S`, `6`, `7`, `7Q`  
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

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.uilmnazionale.it/wp-content/uploads/2022/01/20211223-CCNL-Orafi-ipotesi-di-rinnovo-apprendistato-firmato.pdf | altro | 2021-12-23 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2022/01/20211223-CCNL-Orafi-ipotesi-di-rinnovo-apprendistato-firmato.pdf) |
| https://www.fim-cisl.it/wp-content/uploads/2021/03/CCNL-orafi-argentieri-18-5-2017.pdf | altro | 2017-05-18 | [↗](https://www.fim-cisl.it/wp-content/uploads/2021/03/CCNL-orafi-argentieri-18-5-2017.pdf) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=51 | tabella_retributiva | — | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=51) |

??? note "Coverage notes"
    SALARY MODEL: conglobated (table minimum inclusive of contingenza and EDR). Source: CCNL 2021 PDF (UILM, signed 23/12/2021), pay tables pp. 4-5. Three tranches from primary source (Jun 2022, Jun 2023, Dec 2024); fourth tranche (Jun 2025) from kitech.it (secondary).
    
    LEVEL 1a REMOVED from 1 June 2022. Art. 4 of the 2021 renewal: workers at level 1a are reclassified to level 2a. The minimum active level post-June 2022 is level 2 (formerly 2a, €1363.86/month). Source: CCNL 2021 PDF Art. 4.
    
    HOURLY DIVISOR 173: confirmed by three independent primary sources — (1) CCNL 2021 PDF Annex 9 apprenticeship ('divisore 173'); (2) CCNL 2017 PDF Art. parental leave ('un centosettantreesimo 1/173'); (3) back-calculation on level 7a tables: 2083.89 / 173 = 12.05 EUR/h.
    
    ADDITIONAL MONTHS: 13 (tredicesima). Source: CCNL 2021 PDF, Annex 9 Art. 7 which refers to the CCNL provisions on the tredicesima.
    
    SENIORITY INCREMENTS: primary source — CCNL 2017 PDF (draft agreement 18/05/2017), General Provisions Section Three 'Aumenti Periodici di Anzianità', 'Valori mensili in vigore dal 1° gennaio 2002'. Confirmed: biennial cadence (24 months), maximum 5 bienniums per category. The 2021 renewal did not modify the increment amounts (not mentioned in the renewal economic clauses). Level Superior (5S) increment = 32.43 EUR confirmed from primary source — value 13.43 on secondary aggregators is incorrect. 7Q increment = 40.96 assumed equal to 7a (no explicit distinction in primary source).
    
    APPRENTICESHIP: three-period percentage (85%/90%/95%), standard duration 36 months. Primary source: CCNL 2021 PDF Annex 9 'Apprendistato professionalizzante'. Art. 4 Annex 9: 85% (months 1-12), 90% (months 13-24), 95% (months 25-36). Divisor 173 confirmed in the same Annex. The 36 months are stated as maximum duration; shorter individual contracts would pro-rate the bands — modelled as a fixed standard track (full 36 months).
    
    RENEWAL 2026 (ipotesi signed 10/02/2026, art. 47, p. 4): the minimums from 01/10/2026, 01/06/2027 and 01/06/2028; the 2021 tables govern until 30/09/2026. The agreement (p. 3) raises a year's minimums further when the IPCA adjustment exceeds its increments: the printed minimums are modelled. The welfare credit of art. 5 (200 EUR a year, 220 from 2028) is a benefit in kind outside the pay. The 2002 seniority increments and the function allowances of levels 7 and 7Q are not changed by the renewal.
    
    JUNE 2025 TRANCHE: values confirmed by two independent secondary sources — kitech.it (category 51) and ilccnl.it (tabelle retributive page, 2025-06-01 data). Both show identical amounts: 2=1574.39, 3=1734.59, 4=1804.87, 5=1928.22, 5S=2058.07, 6=2212.40, 7=2405.58, 7Q=2405.58. 10.54% increase consistent with IPCA+TEM mechanism in Art. 3 CCNL 2021. Cross-confirmed by FIOM-CGIL announcement (fiom-cgil.it, Jun 2025) citing the same mechanism.
    
    FUNCTION ALLOWANCE levels 7 and 7Q: Level 7=59.39 EUR/month, 7Q=114.00 EUR/month. Confirmed stable since 2017 by studiocerbone.com (tabella retributiva page, data from June 2017 onwards) and kitech.it. The 2021 renewal did not modify these allowances (not mentioned in the economic clauses). CCNL 2021 PDF Art. 4 and Annex 9 confirm the 7Q structure but do not re-state the allowance amounts (unchanged since prior contract).
    
    MINIMUM 7Q equals 7a for all tranches. The CCNL does not publish a separate tabular minimum for the 7Q (Quadri) level: quadri receive the same tabular minimum as 7a workers plus the INDENNITA_FUNZIONE_QUADRI allowance (114.00 EUR/month). This two-part structure (base=7a + separate allowance) is the standard model for quadri levels in Italian industrial CCNLs and is consistent with Art. 44 CCNL 2021 provisions on quadri.
    
    INPS: industry sector rates from contribution/2026/industria.json (existing file reused). Employee 9.19% up to 15 employees, 9.49% above; employer (operai): up to 15 employees 30.68%, 16-50 employees 31.28%, >50 employees 31.58% (impiegati and quadri 28.46%, 29.06%, 29.36%) (review of 2026-10-30)
    
    COMETA: supplementary pension fund (Art. 44 CCNL 2021 PDF). Employer 2.00% (from Dec 2024), employee 1.20%. Not modelled: parameters.employer_funds holds no COMETA fund for this CCNL, so a PensionFundEnrolment in it is rejected; the engine models CCNL pension funds on enrolment (COMETA in metalmeccanico-federmeccanica) (review of 2026-10-30)
    
     Art. 46 (p. 73) and Allegato 9 art. 9 (p. 120) still date the seniority from the qualification, an older wording; either way no increment accrues during the apprenticeship.
    
    NIGHT HOLIDAY OVERTIME. Art. 6 (Parte prima PDF pp. 80-81, Parte terza p. 91, renewal of 23 December 2021 p. 14) prints rates for overtime, work between 22 and 6, holiday work and holiday overtime, and none for overtime worked at night on a holiday; it says nothing on how the holiday-overtime and the night premiums combine. The text is silent, so the bundle holds no night_holiday overtime band and does not derive one: the caller states the amount the employer applies with OvertimeEvent.multiplier, and an event of that kind without it is rejected (MissingRuleError).
    
    TERMINATION NOTICE: Parte prima art. 7 (2026), operai 15, 20, 30 working days; Parte terza art. 11, impiegati and quadri by category and service; Parte seconda (role parte_seconda at 5 and 5S) takes the Parte terza table. Sickness and injury suspend a dismissal notice only. Levels 2 to 5S hold operai and impiegati: Employment.category selects the ladder, and Employment.roles is asked at 5 and 5S. Service under Parte prima counts 50% in Parte seconda and terza: state the seniority start that weighting gives. The working-day indemnity is a 26th (22nd on a five-day week) of the month per day, the CCNL pays the hours missing; the ferie are not moved out of the notice.
    

## Raw data

The contract file this page is generated from: [`agreement/orafi-argentieri-industria-federorafi.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/orafi-argentieri-industria-federorafi.json).

## Usage example

```python
--8<-- "docs/examples/agreement/orafi-argentieri-industria-federorafi/example.py"
```
