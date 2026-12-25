# CCNL Esercizi Cinematografici e Cinema-Teatrali (ANEC)

| | |
|---|---|
| **CNEL code** | `G211` |
| **Sector** | cinema |
| **Family** | `spettacolo-media` |
| **Tax sector** | `spettacolo` |
| **Last renewal** | 2025-10-16 |
| **Workers (est.)** | ~6k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - ANEC
    - FISTel CISL
    - UILCOM UIL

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
| **Rule provenance** | 74 verified / 6 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-10-16 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 20 - Tredicesima mensilita' o gratifica natalizia (p. 27): "La frazione di mese superiore a 15 giorni sarà considerata, a tali effetti, come mese intero.". Match: more_than 15. |
| 2026-11-07 | claude-opus-5-5 (ai) | Verbale of 12 February 2026: the IPCA adjustment of the minimi from January 2026 (pp. 1-3). | corrected | The minimi rise 1.7% from January 2026 (26.58 EUR at level IV, reparametrised); the seniority amounts are unchanged. |
| 2026-11-07 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 60 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page). |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 61, cached PDF pp. 46-47, national weekday holidays and sickness paragraph. | confirmed | Art. 61 tops up sickness treatment to full daily pay on national weekday holidays; injury, maternity, Easter Sunday and the patron saint remain unmodelled. |
| 2026-11-08 | claude-opus-5-5 (ai) | Holiday pay during work injury, including the applicable holiday calendar and the offset against statutory and contractual daily pay. | confirmed | Covered weekday holiday target reaches full daily pay after INAIL and ordinary CCNL integration; employer-specific holidays remain outside the national calendar. |
| 2026-11-08 | claude-opus-5-5 (ai) | Local patron saint day in sickness and work injury holiday clauses. | confirmed | Art. 61 - Festività, sickness paragraph (p. 47): In caso di assenza dovuta a malattia, infortunio, gravidanza e puerperio, nei giorni festivi innanzi elencati l'azienda integrerà il trattamento economico corrisposto dagli istituti assistenziali ed assicurativi fino a raggiungere l'intera retribuzione giornaliera prevista dal 2° comma del presente articolo. The stated local patron saint day is covered when the target opts in; unstated days leave other holidays unchanged. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 61 pregnancy and puerperium holiday daily-pay target against the cached agreement PDF. | confirmed | Art. 61, PDF p. 47: pregnancy and puerperium holiday pay is integrated to the full daily pay. The list includes Easter Sunday and the local patron saint, but the current absence holiday mechanisms skip Sundays. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 64 hospital exclusions, printed p. 50 of the cached primary contract. | confirmed | Art. 64 excludes hospital stays including day hospital from both the job-protection and pay counts; therapies and qualifying serious-illness absences are additional exclusions not represented by hospital stays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[6:sunday], none.shift_work.<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[2:holiday]: more holiday bands the engine cannot tell apart; bands[3:holiday]: more holiday bands the engine cannot tell apart; bands[4:rest_day]: more rest_day bands the engine cannot tell apart; bands[5:rest_day]: more rest_day bands the engine cannot tell apart; travel: kind delegated applied by hand. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base; night, festività and rest day bands up to 8 hours a day (art. 60 c. 7 lett. c, e, g).<br>The bands past 8 ordinary hours a day (lett. d, f, h) are a declared limitation: the request has no fact for them.<br>Travel: art. 26 leaves the daily allowance to the agreement of the parties (employer_discretion). No shift supplement: art. 17 sets rest shifts, not a shift allowance; the bundle already says so. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis. | corrected | The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05). |
| 2026-12-05 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-12-06 | claude-opus-5-5 (ai) | FPLS fixed terms of cinema exhibition: IDIS, additional NASpI and the sickness and maternity ceiling. | corrected | The CCNL stays on the terziario approximation: the fixed-term IDIS 1%, the 1.10% additional NASpI and the 120 euro daily ceiling are named in the open limitation fpls_rates_approximated. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 12 c. 6 (FPLS) against the signed text, and the spettacolo sector rates and the fixed-term regime of INPS circ. 56/2024. | corrected | The CCNL read the terziario rates: it now reads the spettacolo sector, with the IDIS and the 1.10% NASpI of every fixed term.<br>INPS (Art. 12 c. 6 of this CCNL, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 21: 'vengono calcolati anche i contributi e versati dal datore di lavoro al Fondo Pensione Lavoratori dello spettacolo dell'INPS'): the cinema exhibition employees are insured with the FPLS, so the CCNL reads the spettacolo sector (contribution/<year>/spettacolo.json), whose rates are derived item by item from the statutes and the INPS circulars (maintainer criterion of 2026-12-07 on INPS rates): IVS 33% (23.81 employer, 9.19 worker) up to the annual massimale for the workers enrolled after 31 December 1995, the daily massimale of 892 euro in 2026 with the 5% solidarity above it for those enrolled before 1996 (INPS circ. 6/2026 p. 10), sickness 2.22% (circ. 124/2017 p. 6) and the FIS of the employers outside the CIGO (D.Lgs. 148/2015 art. 10 lett. e names only the noleggio, distribution, development and printing of films). FPLS FIXED TERM (D.Lgs. 175/2023 art. 7; INPS circ. 56/2024 pp. 3-8): every fixed term owes the IDIS of 1% and the additional NASpI at 1.10% in place of 1.40% (parameters.fpls_discontinuity: the qualification codes of cinema exhibition staff, 155, 157, 202 and 205, are none of the excluded ones, maintainer decision of 2026-12-06), and its sickness and maternity contributions fall on the daily pay up to 120 euro in 2026 (INPS circ. 6/2026 p. 11). |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 61 (festività in an absence) against the page image. | corrected | Easter Sunday was not paid and the holidays of a parental leave were not topped up.<br>HOLIDAYS IN AN ABSENCE (art. 61, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF pp. 46-47, read on the page image): the listed holidays, Easter Sunday and the local patron included, are paid 'per intero' also in ferie, permessi, parental leave, congedo matrimoniale, justified absences, reduced hours, suspensions and on a Sunday (lett. a-e); in a sickness, injury or maternity the employer tops the insurer up 'fino a raggiungere l'intera retribuzione giornaliera'. The engine pays: a weekday holiday in a sickness, injury or maternity up to the full daily pay (sickness_rules.holiday, insured_absence.injury.holiday and maternity.holiday), and in a parental leave the same (maternity.parental_holiday); a holiday on a Sunday, Easter Sunday included, by one further daily quota whatever the absence of the day (work_rules.sunday_holidays, maintainer decision of 2026-12-07, general criterion: worker-favourable reading); in an unpaid absence the deduction counts only the working days the caller states (AbsenceEvent.working_days), which a holiday is not, so the holiday stays paid in the monthly pay. Ferie, permessi and the congedo matrimoniale are paid days already. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 64 (sickness) against the page image. | corrected | From day 181 the engine paid 50% of the pay, not of the integration, and counted the therapy days and the long grave illnesses.<br>SICKNESS (art. 64, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 50, read on the page image): the employer tops the INPS indemnity up to 100% of the normal net pay for 180 days 'ed il 50% della integrazione datoriale per la seconda metà del periodo stesso (da 181 gg. a 360 gg.)', over the absences of the 36 months before each new episode: from day 181 the employer pays half of the gap between the INPS indemnity and the full pay (sickness_rules.rate_of_integration), so a day INPS no longer indemnifies is paid at half the pay. Both counts leave out the hospital stays and day hospital, the life-saving therapies, the recurring treatments in a hospital and the grave illnesses certified by a hospital (SicknessEpisode.excluded_comporto_days), and up to 90 days the continuous absences of more than a month for a grave pathology (SicknessEpisode.serious_illness), cumulation.excluded_from_counts; maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): a long episode is left out from its first day, and the certified grave illness of the second paragraph without the cap. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 60 (supplements beyond 8 hours a day) against the page image. | corrected | The ordinary hours past the 8th of a day were priced at the rates up to the 8th.<br>ORDINARY HOURS OVER 8 A DAY (art. 60, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 46, read on the page image): night work 20% up to 8 hours a day and 40% beyond, festivo (the weekly rest day) 80% and 100%, the festività of art. 61 55% and 65%, 'non cumulabili, intendendosi che la maggiore assorbe la minore'. The hours up to the 8th of the day are an event without a service, those beyond it an event of service beyond_8 (NightShiftEvent.service, HolidayWorkEvent.service), which takes the bands U_NIGHT_BEYOND_8, U_REST_DAY_BEYOND_8 and U_HOLIDAY_BEYOND_8. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 65 (p. 50) and art. 24 (p. 28) on the parental leave by the hour. | corrected | Art. 65 allows the leave 'anche per frazioni di giornata': the file applied the half day of the law and refused any other fraction. Corrected; the other reading is in the provenance. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>Tranche 1 (EUR 35.00 at level 4) is 'già corrisposto a decorrere dal 01/01/2023' under the accord of 31 May 2023, signed before the window, and is left out of the increment. The other reading, the whole increase of the 2025 agreement, would tax EUR 35.00 a month more at 5% at level 4. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 60, PDF p. 46 (page image); art. 61, p. 46 and 47 (text layer). | corrected | The four rates held, 35%, 60%, 70% and 80%, are not in art. 60.<br>Weekday 30%; at night 30%, and 40% past the 8th hour of the day; on a festività 55% and 65%; on the rest day 80% and 100%. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `QA` | Quadro A — Multiplex/Megaplex (parametro 240) | € 2,143.57 | 2026-01-01 |
| `QB` | Quadro B — Multiplex/Megaplex (parametro 220) | € 2,006.90 | 2026-01-01 |
| `Q` | Quadro — Monosala/Multisala (parametro 220) | € 2,006.90 | 2026-01-01 |
| `F` | Livello F — Multiplex/Megaplex (parametro 185) | € 1,767.40 | 2026-01-01 |
| `5S` | V livello superiore — Monosala/Multisala (parametro 185) | € 1,767.40 | 2026-01-01 |
| `5` | V livello — Monosala/Multisala (parametro 176) | € 1,706.74 | 2026-01-01 |
| `E` | Livello E — Multiplex/Megaplex (parametro 165) | € 1,630.75 | 2026-01-01 |
| `4` | IV livello — Monosala/Multisala (parametro 159) | € 1,590.07 | 2026-01-01 |
| `D` | Livello D — Multiplex/Megaplex (parametro 150) | € 1,528.69 | 2026-01-01 |
| `C` | Livello C — Multiplex/Megaplex (parametro 140) | € 1,460.35 | 2026-01-01 |
| `3` | III livello — Monosala/Multisala (parametro 132) | € 1,405.55 | 2026-01-01 |
| `B` | Livello B — Multiplex/Megaplex (parametro 122) | € 1,337.01 | 2026-01-01 |
| `2` | II livello — Monosala/Multisala (parametro 112) | € 1,268.67 | 2026-01-01 |
| `A` | Livello A — Multiplex/Megaplex (parametro 100) | € 1,186.72 | 2026-01-01 |
| `1` | I livello — Monosala/Multisala (parametro 100) | € 1,186.72 | 2026-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 13.26 |
| `A` | € 13.26 |
| `2` | € 14.37 |
| `B` | € 15.38 |
| `3` | € 16.34 |
| `C` | € 17.11 |
| `D` | € 18.07 |
| `4` | € 18.96 |
| `E` | € 19.52 |
| `5` | € 20.62 |
| `5S` | € 21.45 |
| `F` | € 21.45 |
| `Q` | € 24.82 |
| `QB` | € 24.82 |
| `QA` | € 26.75 |

## Apprenticeship

**standard** (type: `percentage`)  
Destination levels: `1`, `A`, `2`, `B`, `3`, `C`, `D`, `4`, `E`, `5`, `5S`, `F`, `Q`, `QB`, `QA`  
percentage: 0.90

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
| https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf | altro | 2025-10-16 | [↗](https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf) |
| Verbale di accordo ANEC, FISTel-CISL, UILCOM-UIL del 12 febbraio 2026, rivalutazione dei minimi tabellari (IPCA) | associazione | 2026-02-12 | [↗](https://anec.it/wp-content/uploads/2026/02/VerbaleTabelle-aggiornate-12-.02.2026.pdf) |

??? note "Coverage notes"
    Two parallel level systems in the same contract (one CNEL code G211): Monosala/Multisala (7 levels: 1,2,3,4,5,5S,Q with parametri 100/112/132/159/176/185/220) and Multiplex/Megaplex (8 levels: A,B,C,D,E,F,QB,QA with parametri 100/122/140/150/165/185/220/240). The 15 levels are interleaved by salary for ordering (non-decreasing constraint). Levels 1 and A share identical salaries (parametro 100), as do 5S and F (parametro 185) and Q and QB (parametro 220). Level QA (parametro 240) is Multiplex/Megaplex only. The 'order' field is a global salary rank across both classification scales and is not a promotion ladder.
    
    Level code aliases in the PDF: monosala Q is also written 'VI Qua' in the paga table header and '6' in Tabella B. Code 'Q' (Tabella A label) is used consistently here.
    
    Workers: 6,427 (ADAPT 18th Report, CNEL aggiornamento 31/12/2023).
    
    SICKNESS INPS REGIME: the employees insured with the Fondo pensioni lavoratori dello spettacolo, operai and impiegati alike, have their own INPS sickness indemnity (INPS circ. 132/2021): from the fourth day, 60% up to the 20th day and 80% from the 21st to the 180th (regime 'spettacolo'), with 40 daily contributions from 1 January of the year before (SicknessEpisode.daily_contributions).
    
    APPRENTICE SENIORITY (Art. 16, p. 25 of the CCNL 2023-2026): the seniority for the aumenti periodici runs from the conversion of the apprenticeship; no increment during it (seniority_increments.apprentice_amount 0.00).
    
    Primary source: CCNL Esercizi Cinematografici 2023-2026 (FISTel CISL, signed 16/10/2025). Art. 54: period 01/01/2023-31/12/2026. Three salary tranches: 01/01/2023, 01/11/2024, 01/07/2025 from salary tables (pages 59-65 of the PDF). Baseline (31/12/2022 column) used only for increment verification, not modelled as a separate period.
    
    Hourly divisor 173: Art. 63 Dichiarazione a verbale (explicit formula: 'la retribuzione oraria si ottiene dividendo quella mensile per il coefficiente 173'). Daily divisor 26 also from Art. 63.
    
    Additional months 14: Art. 20 (tredicesima, December) and Art. 21 (quattordicesima, paid 1 luglio each year).
    
    Seniority (Art. 22): biennale (cadence 24 months), maximum 5 scatti. Amounts from Tabella A (appended to CCNL). Cross-verified against Art. 62 (Indennita di Cassa 'Sola P.B.' table): Tabella A formula is 5% of frozen paga base (Art. 62 column) plus a fixed addend (3.62 for monosala L3, confirming 12.72+3.62=16.34). The salary table bottom row shows 16.26 for monosala L3 (IV scatto basis) — this is a typographic error; Tabella A value 16.34 is authoritative.
    
    Apprenticeship (Art. 16): percentage type, 70%/80%/90% for years 1/2/3 of the apprenticeship, calculated on the minimo salariale of the classification level. In vigore dal 01/01/2018. Applicable to all 15 levels (Art. 16 states no level exclusion).
    
    INPS (Art. 12 c. 6 of this CCNL, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 21: 'vengono calcolati anche i contributi e versati dal datore di lavoro al Fondo Pensione Lavoratori dello spettacolo dell'INPS'): the cinema exhibition employees are insured with the FPLS, so the CCNL reads the spettacolo sector (contribution/<year>/spettacolo.json), whose rates are derived item by item from the statutes and the INPS circulars (maintainer criterion of 2026-12-07 on INPS rates): IVS 33% (23.81 employer, 9.19 worker) up to the annual massimale for the workers enrolled after 31 December 1995, the daily massimale of 892 euro in 2026 with the 5% solidarity above it for those enrolled before 1996 (INPS circ. 6/2026 p. 10), sickness 2.22% (circ. 124/2017 p. 6) and the FIS of the employers outside the CIGO (D.Lgs. 148/2015 art. 10 lett. e names only the noleggio, distribution, development and printing of films). FPLS FIXED TERM (D.Lgs. 175/2023 art. 7; INPS circ. 56/2024 pp. 3-8): every fixed term owes the IDIS of 1% and the additional NASpI at 1.10% in place of 1.40% (parameters.fpls_discontinuity: the qualification codes of cinema exhibition staff, 155, 157, 202 and 205, are none of the excluded ones, maintainer decision of 2026-12-06), and its sickness and maternity contributions fall on the daily pay up to 120 euro in 2026 (INPS circ. 6/2026 p. 11).
    
    SICKNESS (Art. 64): the CCNL integrates up to 100% of the normal net pay ('normale retribuzione netta') without saying how the net pay is computed. The engine grosses up the INPS indemnity by the worker's INPS rate (the 'lordizzazione' of payroll practice, Ordine dei Consulenti del Lavoro di Salerno) and tops it up to the measure of the gross daily quota; IRPEF is left out, as it falls on both. Day bands, carenza by event, the yearly comporto and the exclusion of apprentices are modelled. The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).
    
    HOLIDAYS IN AN ABSENCE (art. 61, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF pp. 46-47, read on the page image): the listed holidays, Easter Sunday and the local patron included, are paid 'per intero' also in ferie, permessi, parental leave, congedo matrimoniale, justified absences, reduced hours, suspensions and on a Sunday (lett. a-e); in a sickness, injury or maternity the employer tops the insurer up 'fino a raggiungere l'intera retribuzione giornaliera'. The engine pays: a weekday holiday in a sickness, injury or maternity up to the full daily pay (sickness_rules.holiday, insured_absence.injury.holiday and maternity.holiday), and in a parental leave the same (maternity.parental_holiday); a holiday on a Sunday, Easter Sunday included, by one further daily quota whatever the absence of the day (work_rules.sunday_holidays, maintainer decision of 2026-12-07, general criterion: worker-favourable reading); in an unpaid absence the deduction counts only the working days the caller states (AbsenceEvent.working_days), which a holiday is not, so the holiday stays paid in the monthly pay. Ferie, permessi and the congedo matrimoniale are paid days already.
    
    SICKNESS (art. 64, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 50, read on the page image): the employer tops the INPS indemnity up to 100% of the normal net pay for 180 days 'ed il 50% della integrazione datoriale per la seconda metà del periodo stesso (da 181 gg. a 360 gg.)', over the absences of the 36 months before each new episode: from day 181 the employer pays half of the gap between the INPS indemnity and the full pay (sickness_rules.rate_of_integration), so a day INPS no longer indemnifies is paid at half the pay. Both counts leave out the hospital stays and day hospital, the life-saving therapies, the recurring treatments in a hospital and the grave illnesses certified by a hospital (SicknessEpisode.excluded_comporto_days), and up to 90 days the continuous absences of more than a month for a grave pathology (SicknessEpisode.serious_illness), cumulation.excluded_from_counts; maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): a long episode is left out from its first day, and the certified grave illness of the second paragraph without the cap.
    
    ORDINARY HOURS OVER 8 A DAY (art. 60, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 46, read on the page image): night work 20% up to 8 hours a day and 40% beyond, festivo (the weekly rest day) 80% and 100%, the festività of art. 61 55% and 65%, 'non cumulabili, intendendosi che la maggiore assorbe la minore'. The hours up to the 8th of the day are an event without a service, those beyond it an event of service beyond_8 (NightShiftEvent.service, HolidayWorkEvent.service), which takes the bands U_NIGHT_BEYOND_8, U_REST_DAY_BEYOND_8 and U_HOLIDAY_BEYOND_8.
    

## Raw data

The contract file this page is generated from: [`agreement/esercizi-cinematografici-anec.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/esercizi-cinematografici-anec.json).

## Usage example

```python
--8<-- "docs/examples/agreement/esercizi-cinematografici-anec/example.py"
```
