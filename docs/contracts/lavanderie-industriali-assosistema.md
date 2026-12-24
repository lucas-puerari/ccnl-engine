# CCNL Lavanderie Industriali (Assosistema Confindustria)

| | |
|---|---|
| **CNEL code** | `D0L1` |
| **Sector** | lavanderie-industriali |
| **Family** | `pulizia-multiservizi` |
| **Tax sector** | `industria` |
| **Last renewal** | 2026-05-19 |
| **Workers (est.)** | ~17k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Assosistema Confindustria
    - Filctem-CGIL
    - Femca-CISL
    - Uiltec-UIL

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
| **Rule provenance** | 49 verified / 52 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-05-19 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-10-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the source. | corrected | Added the comporto window of art. 84; the 455-day oncological limit stays outside the model. |
| 2026-11-15 | claude-opus-5-5 (ai) | Increases of October 2027 and 2028 against the table of the signed renewal, from the research of a separate model session. | confirmed | Every level's increase of October 2027 and 2028 matches the signed table. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-29 | claude-opus-5-5 (ai) | Arts. 111 (PDF p. 132) and 120 (p. 139) of the testo coordinato of 28 March 2023; renewal of 19 May 2026 checked. | corrected | Art. 111: operai, a fraction of at least two weeks counts whole; art. 120: impiegati, a fraction over 15 days. Recorded as accrual_rule_by_category[operaio] and accrual_rule. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:sunday], bands[3:rest_day], bands[4:day_shift], bands[5:night_shift], travel. |
| 2026-12-04 | claude-opus-5-5 (ai) | Overtime and supplements of art. 67 and 69 of the signed CCNL 2023 (CNEL 245795). | corrected | The derived overtime paid 50% on holidays and 60% at night on holidays; art. 67 pays 55% and 75%, and 40% past the 8th weekly overtime hour.<br>The night shift of the workers in teams adds the 35% on the pay increased by 1.05%. |
| 2026-12-04 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-12-04 | claude-opus-5-5 (ai) | RCC tables of 2025 of the settore turismo (Tabella B, p. 146) and sanitario (Tabella 2/B, p. 149) of the CCNL 2023 (CNEL 245795). | corrected | The pay tables started on 1 May 2026; the window needs the 2025 tranches, different for the turismo (May and October 2025) and sanitario (April 2025) sectors. |
| 2026-12-10 | claude-opus-5-5 (ai) | The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text. | corrected | Art. 67 (p. 90): 'Lavoro straordinario diurno (prime 8 ore sett. per i lavoratori a regime normale, prime 10 ore sett., per i discontinui) 30% successive 40%'; art. 62: 'L'orario contrattuale di lavoro è di 40 ore settimanali'. OT_DIURNO_OLTRE_8 had threshold 8 (overtime hours) where the engine reads total weekly hours: now 48. The discontinui and the 36-hour week of the turnisti stay unmodelled as before. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 114 and 124 notice, CCNL Lavanderie industriali 28 March 2023 (CNEL testo unico), PDF pp. 135, 141; 2026 renewal OCR checked. | confirmed | Operai and impiegati tables by area, modulo and service; operai from any day, impiegati from the 16th or the 1st; B1 operaio one month, B1 impiegato 1, 1.5 or 2 months. |
| 2026-12-19 | claude-opus-5-5 (ai) | Artt. 45, 84, 112 and 122 of the CCNL of 28 March 2023 (CNEL text, PDF pp. 63, 115-116, 132-133, 139), unchanged by the renewal of 19 May 2026: sick pay and comporto. | corrected | The bundle paid every worker in full for 180 days: the operai carenza is 50% (art. 112), the days past 180 are paid at 50%, at 100% for a serious oncological illness.<br>Impiegati: four months of each illness in full, then half (art. 122).<br>Comporto 455 days for a serious oncological illness added. |
| 2026-12-22 | claude-opus-5-6 (ai) | Previmoda: arts. 71, 102, 104 and Protocollo n. 3 of the 2023 text (PDF pp. 105, 125-127, 277), arts. 102 and 104 of the renewal of 19 May 2026 (pp. 10-11, OCR), with the enrolment fee of the fund's nota informativa in force from 1 July 2026 (p. 8). | corrected | The fund was not modelled: employer 2.24% insurance included, worker 2.00%, and the one-off fee of 2.58 EUR of the worker. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 73 and 105 of the CCNL of 28 March 2023 (PDF pp. 106 and 127, page image of p. 106), with the articles the renewal of 19 May 2026 amends, on the deduction of an unpaid absence; Arts. 85, 112 and 122 (PDF pp. 116, 132 and 139, page images), on the daily quota of a sick or injured day. | corrected | The file held 1/26 without a source and no clause of the CCNL states it: an unpaid absence was refused.<br>Art. 73 divides the monthly pay by the working hours of the month, weekday holidays included.<br>The sickness and injury clauses state no daily quota: the sick day keeps 1/26, declared, so the amounts of sickness and injury stay as they were.<br>Art. 85 tops the INAIL indemnity up to the whole net pay from the first day: the file has no injury rule yet. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 85, Infortunio sul lavoro e malattie professionali (PDF pp. 116-117), on the page images: the pay of a work injury. | corrected | The top-up of the INAIL indemnity to the whole net pay was not in the file: a work injury was paid the measures of the law alone. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 45 of the text of 28 March 2023 (PDF pp. 63-64) with the conversion table (p. 88), and of the renewal of 19 May 2026 (pp. 1, 3, 6-7), read on the images of the pages; art. 54 (p. 79) read on the text layer. | corrected | The apprentice for A2 passed to A2 after 12 months. The renewal of 2026 sets 20, and 12 only for who is found fit, for who is hired from 1 January 2026; the text of 2023 has no first period for A2, so who was hired before is at A2 from the hire; the note said that the renewal left the rules of 2023 unchanged. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 62 (PDF p. 90): the hours of the full-time day, for an absence of less than a day. | corrected | The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `D2` | Livello D2 — quadri, executive management (L. 190/1985) | € 3,232.81 | 2028-10-01 |
| `C3` | Livello C3 — senior managers, strategic operational responsibility | € 3,232.81 | 2028-10-01 |
| `C2` | Livello C2 — area managers, planning and operational leadership | € 2,736.13 | 2028-10-01 |
| `C1` | Livello C1 — senior specialists, supervisory and quality-control functions | € 2,416.20 | 2028-10-01 |
| `B3` | Livello B3 — highly qualified workers, team coordination and process oversight | € 2,340.08 | 2028-10-01 |
| `B2` | Livello B2 — specialist workers, multi-task roles with technical responsibility | € 2,131.67 | 2028-10-01 |
| `B1` | Livello B1 — skilled workers, complex laundry and sterilisation operations | € 2,027.54 | 2028-10-01 |
| `A3` | Livello A3 — qualified workers, autonomous standard operations | € 1,989.87 | 2028-10-01 |
| `A2` | Livello A2 — semi-skilled workers, assisted operations | € 1,887.33 | 2028-10-01 |
| `A1` | Livello A1 — entry-level workers, basic laundry operations | € 1,666.62 | 2028-10-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `A1` | € 6.71 |
| `A2` | € 6.97 |
| `A3` | € 7.23 |
| `B1` | € 7.23 |
| `B2` | € 8.00 |
| `B3` | € 8.26 |
| `C1` | € 8.26 |
| `C2` | € 9.81 |
| `C3` | € 11.88 |
| `D2` | € 11.88 |

## Apprenticeship

**professionalizzante_36** (type: `under_classification`)  
Destination levels: `A3`, `B1`, `B2`, `B3`, `C1`, `C2`

**professionalizzante_24** (type: `under_classification`)  
Destination levels: `C3`, `D2`

**professionalizzante_A2** (type: `under_classification`)  
Destination levels: `A2`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "lavanderie-industriali-assosistema/tranches_2027_2028_rounding · base_salary · impact unknown · resolved"
    TRANCHES OF OCTOBER 2027 AND 2028: the increases of the table published by the signatory Filctem-CGIL with the renewal of 19 May 2026 (PDF p. 1, https://www.filctemcgil.it/images/download/CONTRATTI/lavanderie_industriali/260519_LAVANDERIE_ACCORDO%20DI_%20RINNOVO_2026_2028_TABELLE.pdf, sha256 473dd3315bc26d500f6e41193fe7559a0dd66bd5ed3c79282f6b7d260cc0d024) match to the cent those of circular 113/26 the data follows (B1: 50.00 in October 2027, 60.00 in October 2028).

    **Applies when:** `base_salary` applies; from 2027-10-01.

    **Remediation:** Resolved: union table of the renewal read on 2026-11-15, no cent differs.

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
| https://www.assosistema.it/11527-2/ | altro | 2026-05-19 | [↗](https://www.assosistema.it/11527-2/) |
| https://ilccnl.it/contratto/ccnl/lavanderie---industria | tabella_retributiva | 2026-05-19 | [↗](https://ilccnl.it/contratto/ccnl/lavanderie---industria) |
| https://www.iqnotizie.it/notizia/IQ47433/ | tabella_retributiva | 2026-05-19 | [↗](https://www.iqnotizie.it/notizia/IQ47433/) |
| https://previdenza-professionisti.it/ | tabella_retributiva | 2026-05-19 | [↗](https://previdenza-professionisti.it/) |
| Assosistema Confindustria, circolare prot. 113/26-FI, rinnovo CCNL Lavanderie industriali e centrali di sterilizzazione 2026-2028 (accordo 19 maggio 2026) | associazione | 2026-05-20 | [↗](https://www.assosistema.it/wp-content/uploads/2026/05/Rinnovo-CCNL-lavanderie-industriali-centrali-di-sterilizzazione-e-servizi-medici-affini.Circ_.n.prot_.113_26.pdf) |

??? note "Coverage notes"
    SECTOR SCOPE: both turismo and sanitario comparti. Pre-2026 the two sectors had distinct tranche dates (sanitario ~9 months behind turismo), but converged to identical minimi by Apr 2025 (sanitario) / Oct 2025 (turismo). The 2026-2028 rinnovo (19 May 2026) applies a single undifferentiated table labelled SANITARIO_TURISMO by Assosistema — confirmed by Assosistema circular title 'Costo medio orario CCNL Lavanderie industriali SANITARIO_TURISMO Aree ABCD tranche 2026'. This contract covers workers in both comparti from 2026-05-01.
    
    SALARY MODEL: split. base_salary = minimo tabellare (contingenza conglobata since 2008, confirmed in CCNL text). fixed_allowances per level = INCENTIVO_DI_MODULO (frozen, level-specific constant). D2 also receives INDENNITA_FUNZIONE 130.00 EUR/month. A1 has no incentivo di modulo (0 EUR). Verified: B1 May 2026 = 1897.54; B1/173 = 10.97 (non-integer, consistent with split). C2 May 2026 = 2535.98; (2535.98+93.44)/173 = 15.20 (matches ilccnl.it hourly for C2).
    
    AGREEMENT DATE: 2026-05-19 is ipotesi di accordo date. Ratification (scioglimento della riserva) was due by 2026-06-19 per Assosistema circular. Definitive signing date not independently confirmed; 2026-05-19 used in sources.
    
    SENIORITY: biennale (cadence_months=24), maximum 5 scatti. Per-level amounts from previdenza-professionisti.it (Assosistema D0L1 table): A1=6.71, A2=6.97, A3=7.23, B1=7.23, B2=8.00, B3=8.26, C1=8.26, C2=9.81, C3=11.88, D2=11.88. Cross-confirmed by lavoro-economia.it (identical amounts). Amounts from previgente CCNL assumed unchanged in 2026 renewal.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Source: ilccnl.it and lavoro-economia.it. No quattordicesima.
    
    INPS: uses 2026-industria.json (industria sector, Assosistema Confindustria). Bilateral funds FASIIL (health) and PREVIMODA (pension) are supplementary to INPS, not substituting. Employer INPS rate unaffected.
    
    APPRENTICESHIP (art. 45 of the text of 28 March 2023, PDF pp. 63-64; renewal of 19 May 2026, PDF pp. 6-7): to A3, B1, B2, B3, C1 and C2 12 months two levels below, 12 one below, 12 at the destination; to C3 and D2 12 months one below, 12 at the destination. To A2 the renewal of 2026 sets, from 1 January 2026, 20 months at A1 and 4 at A2, and the passage at 12 months for who is found fit: stated in Apprentice.valuation_passed; unstated, the 20 months are paid and a notice gives the two amounts from the 13th month. The 20 months are of 'effettivo lavoro': the caller leaves the months of absence out of months_elapsed. Who was hired before 2026 keeps the periods of 2023, which put A2 at its own level from the hire (work_rules.hire_cohorts); without the hire date the run applies the 20 months and says so. Alta formazione and qualifica/diploma apprenticeship not modelled.
    
    DERIVED TRANCHE: Dec 2026 amounts derived from B1+20 using level coefficients (A1=0.7936, A2=0.9126, A3=0.9762, B1=1.0000, B2=1.0794, B3=1.2540, C1=1.2778, C2=1.5396, C3=D2=1.9762). Coefficients verified as identical across all 4 historical tranches of the 2023-2025 agreement, confirming a stable parametric scale. Not independently confirmed from a published Dec 2026 official table (that table has not been released as of 2026-09-09).
    
    INCENTIVO DI MODULO: per-level amounts cross-confirmed from lavoro-economia.it and previdenza-professionisti.it for the previgente CCNL. Assumed unchanged in 2026 renewal: no published 2026 contract text or renewal summary indicates a change to these allowances.
    
    SENIORITY AMOUNTS: previgente CCNL values retained for 2026 renewal. 2026 renewal public summary does not mention changes to scatti amounts — consistent with the standard Italian CCNL practice of not modifying frozen seniority increments in renewals.
    
    APPRENTICESHIP ALLOWANCES: engine draws INCENTIVO_DI_MODULO from the effective pay level, not the destination level. An apprentice at A3 destination (month 6, pay level A1) receives 0.00 allowances because A1 has no incentivo. An apprentice at B1 destination (month 18, pay level A3) receives 57.00 EUR (A3 incentivo). Verified by compute sweep across all five boundary cases (A3/m6, A2/m6, B1/m18, C2/m30, D2/m18).
    
    SOURCE CAVEAT: previdenza-professionisti.it entry uses a domain-level URL; the exact deep-link page was not captured. Data cross-confirmed by lavoro-economia.it for seniority amounts.
    
    APPRENTICE SENIORITY (Art. 45, p. 63 of the CCNL testo definitivo 28 March 2023, CNEL deposit 245795, https://azstcnesa0002prodwe001.blob.core.windows.net/archivio-contratti/archivio%2F2026%2F1785247097907%2FCCNL%20Lavanderie%20industriali%2028%20marzo%202023.pdf, sha256 cdfa2207cd7010a97b45d65123fccd7822632475cc14e7b4eef5b5e6cf705aa7): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità aziendale, anche ai fini degli aumenti periodici di anzianità; tali aumenti saranno corrisposti nelle misure previste dal Modulo/Area professionale di appartenenza': seniority_increments.apprentice_level_amount.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 84, CCNL 28 marzo 2023, PDF pp. 115-116, https://azstcnesa0002prodwe001.blob.core.windows.net/archivio-contratti/archivio%2F2026%2F1785247097907%2FCCNL%20Lavanderie%20industriali%2028%20marzo%202023.pdf, sha256 cdfa2207cd7010a97b45d65123fccd7822632475cc14e7b4eef5b5e6cf705aa7): 'L'obbligo di conservazione del posto per l'azienda cesserà comunque ove nell'arco di 30 mesi si superi il predetto limite di 395 gg. anche con più malattie, con esclusione, per entrambi i limiti, dei periodi di ricovero ospedaliero.' Chiarimento a verbale: 'il periodo di conservazione del posto si considera nell'ambito di un periodo mobile da determinare con riferimento ai 912 giorni di calendario immediatamente precedenti.' Modelled as sickness_rules.comporto_windows (395 days within 912, hospital stays left out); the 455 days of a serious oncological illness are not modelled.
    
    SECTORS: the level table is that of the settore turismo (Tabella B); the settore sanitario (EmployerProfile.subsector settore_sanitario, Tabella 2/B) had its own tranches until April 2025 (1 June 2024, 1 April 2025); from October 2025 the two coincide. The 2026 tranches come from the Assosistema circular of the renewal of 2026.
    
    PARAMETERS FROM 2025: the divisor 173 (art. 73, PDF p. 104 "La retribuzione oraria si ottiene dividendo la retribuzione mensile per 173"), the 13th month (art. 111) and the increments of art. 50 (Base € 6,71 ... Consolidato € 11,88) are in the CCNL 2023 (CNEL 245795) as in the 2026 renewal: their periods start on 1 January 2025. The incentivo di modulo (Tabelle B and 2/B, e.g. 52,68 for A2 and 103,25 for C3 and D2) and the indennità di funzione of 130,00 are the same in the CCNL 2023.
    

## Raw data

The contract file this page is generated from: [`agreement/lavanderie-industriali-assosistema.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/lavanderie-industriali-assosistema.json).

## Usage example

```python
--8<-- "docs/examples/agreement/lavanderie-industriali-assosistema/example.py"
```
