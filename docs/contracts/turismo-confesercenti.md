# CCNL Turismo (Assoturismo-Confesercenti)

| | |
|---|---|
| **CNEL code** | `H058` |
| **Sector** | turismo — alberghi, campeggi, pubblici esercizi, agenzie di viaggi |
| **Family** | `turismo` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-07-22 |
| **Workers (est.)** | — |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Assoturismo-Confesercenti
    - Assohotel
    - Assocamping
    - Assoviaggi
    - FIEPET
    - FIBA
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTuCS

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
| **Rule provenance** | 63 verified / 7 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-22 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-11-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: art. 58 c. 1 of the accordo of 18 July 2018 (CNEL 90033, p. 116, OCR); the definition of the retribuzione read in the unified CCNL Turismo of 22 July 2003 (art. 140 c. 1 d) and its Federalberghi successor of 20 February 2010 (art. 148 c. 1 d). | corrected | The apprentice is paid a percentage of 'la normale retribuzione dei lavoratori qualificati di pari livello' (art. 58); the retribuzione 'è distinta nelle seguenti voci [...] eventuali scatti di anzianità' in the 2003 parent text, a clause the Federalberghi successor keeps; 'A tutto il personale verranno riconosciuti sei scatti' for uninterrupted service: the level increments, scaled by the percentage. The Confesercenti 2010 text itself was not read. |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 50 values read identically by both readings and equal to the file. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.injury.<br>Added work_rules.insured_absence.maternity (checked on the page image, no text layer). |
| 2026-11-13 | claude-opus-5-5 (ai) | Ristorazione collettiva tables of the ipotesi of 22 July 2024 (CNEL 194334, pp. 42-45, scanned pages read on the images). | corrected | Added base_salary_by_subsector.ristorazione_collettiva, five tranches per level (June 2024, September 2025, September 2026, June 2027, December 2027); limitation other_subsectors_tables removed. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 54 and 58 of the signed renewal 2018 (three sections) and the apprentice reference of the 2024 renewal. | confirmed | Read Art. 58 and Art. 54 on the page images (pp. 74, 76): 80/85/90% of the same level, 95% only beyond 36 months; destinations 2-6. Replaced the 100% passthrough over all levels, which overpaid every apprentice, and closed apprenticeship_under_classification; recorded the Art. 58 c. 3 net cap as a limitation. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the source. | corrected | The 180 days of art. 165 count over the calendar year. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause of the CNEL deposited text, read from the OCR of the page of the file with the cited sha256. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-29 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[2:holiday], bands[3:sunday].<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: work/role/rate not applicable (personale con qualifica notturna); travel: kind share applied by hand; none.shift_work: skipped.<br>Art. 223 cc. 1-2 (p. 162, OCR checked on the page): ordinary night 25%, 12% for the staff with a night qualification (role qualifica_notturna); art. 222: one or two daily shifts with no shift premium (none_in_ccnl); the trasferta of the proposal (15% of 1/26, 10% under 24 hours past 6, 10% for habitual travel). |
| 2026-12-04 | claude-opus-5-5 (ai) | Overtime and seniority cadence by comparto (CNEL 246905, a scan): arts. 226 and 298 read on the page images; the other comparti from the OCR of a pi job. | corrected | Overtime was {'OT_DIURNO': 0.15, 'OT_DIURNO_EXTRA': 0.2, 'OT_FESTIVO': 0.3, 'OT_NOTTURNO': 0.5}: none of these rates had a source. Now 30% daytime, 60% night, festivo at the daytime rate; the 41-48 hour band removed.<br>Seniority cadence by comparto and agenzie overtime declared as a limitation. |
| 2026-12-04 | claude-opus-5-5 (ai) | Seniority cadence of the pubblici esercizi, art. 320 (CNEL 246905, OCR of a pi job). | corrected | Pubblici esercizi and aziende minori: 48-month increments from 2018 (were 36). |
| 2026-12-05 | claude-opus-5-5 (ai) | Seniority by comparto and agenzie overtime, read on the page images of CNEL 246905 (arts. 164, 320, 339, 364, 385, 394, 395, 407, 408, Allegato G) and of the renewal of 18 July 2018, CNEL 90033 (PDF p. 64). | corrected | Ristorazione collettiva: 48-month increments from 2018 (were the 36 of the alberghi); its own rule is the service at the outgoing contractor (art. 339 c. 2), a seniority start the caller states.<br>Stabilimenti balneari and alberghi diurni: the increments of arts. 364 and 385 match those of the sub-sector pubblici_esercizi they are paid with.<br>Agenzie di viaggio: sub-sector agenzie_viaggio with 36-month increments (eight for the staff in service on 30 April 1990), festivo overtime 40%, night overtime 50% and ordinary festivo 40% (were 30%, 60% and 20%).<br>Still open: the increment in progress on 31 December 2017 at 36 months, and the agenzie increments matured before 1 July 1993. |
| 2026-12-06 | claude-opus-5-5 (ai) | Seniority transition of 1 January 2018 for the pubblici esercizi, aziende minori, stabilimenti balneari, alberghi diurni and ristorazione collettiva, read on the page image of the renewal of 18 July 2018, CNEL 90033 (PDF p. 64, cc. 3-4), against CNEL 246905 arts. 320, 364 and 385 c. 2. | corrected | Sub-sectors pubblici_esercizi, aziende_minori and ristorazione_collettiva: the increments matured by 31 December 2017 and the one in progress on that day every 36 months, the later ones every 48 (were every 48 for the whole service).<br>The alberghi and campeggi and the agenzie di viaggio keep the 36-month cadence.<br>Still open: the agenzie increments of the staff in service on 30 April 1990 matured before 1 July 1993 (art. 317 of the CCNL of 22 July 2003). |
| 2026-12-06 | claude-opus-5-5 (ai) | Agenzie di viaggio staff in service on 30 April 1990: art. 408 c. 2 of CNEL 246905 (p. 264) and the art. 317 it refers to, read in the plain text of the CCNL of 22 July 2003 (CNEL 715). | corrected | The limitation agenzie_pre_1993_reproportioning is closed by the maintainer decision of 2026-12-06: the matured amount of the 1990 cohort is the caller's SeniorityFact.earned, later increments at the art. 407 amounts up to eight.<br>Art. 317 is not applied: art. 78 of the CCNL of 16 February 1987 is available only as an untranscribed scan, and no re-proportioning event falls after about 2015. |
| 2026-12-16 | claude-opus-5-5 (ai) | The termination notice of arts. 193-195, 217 and 263, from a proposal by gpt-6-sol on the signed text of 22 July 2024. | confirmed | The three tables and art. 194 c. 4 match the page images of pp. 139-140; arts. 217 and 263 (OCR of pp. 161 and 185) set 15 days for the seasonal hotels and campsites. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday or on the weekly rest day: Art. 117 c.1, c.4 - Festività; Art. 118 c.4 - 4 novembre; Art. 142 - Determinazione della retribuzione giornaliera, PDF p. n/a (plain text). | corrected | Art. 117 c. 1 and c. 4, art. 142: the list of the festività holds the 'S. Patrono della città', and 'a tutto il personale assente nelle giornate di festività, per riposo settimanale' a day of pay is owed: the weekly rest day, whatever day it is, over 26. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 157 cc. 1-2 of the signed text of 22 July 2024 (p. 110, OCR of the scan) and art. 142 of the 2003 text: the daily quota and the deduction of an unpaid absence. | corrected | The divisor came from a web table and was derived: an unpaid absence was refused. The signed text states it.<br>An unpaid absence of 1 to 20 July 2026 (17 working days) now deducts 17/26, 1,173.55 EUR at the 4th level.<br>The note took the pay of the day worked from the clause: it is our reading, from art. 36 Cost. and art. 2094 c.c., and the note now says so. The clause taken alone deducts 26/26 for 26 days of absence. No amount changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime on a holiday, at night on a holiday and on the weekly rest day: arts. 226-227 (p. 163), 272-273, 298-299, 357-358, 381-382 and, for the travel agencies, 394-395 (pp. 257-258), page images. | corrected | Overtime on a festività was paid 30%: 50% by day and 80% at night, by maintainer decision of 2026-12-23.<br>Night overtime on a festività had no band and stopped the run, in the travel agencies too (50%).<br>The rest day took the holiday band: it has its own, at the rate it had, 30% and 40% in the travel agencies. |
| 2026-12-23 | claude-opus-5-6 (ai) | Sickness and maternity of every section of the CCNL, the holidays on a rest day and the daily pay, read on the page images of the signed text (PDF pp. 96-97, 110, 127, 129, 134, 166-167, 176, 190, 215, 233, 238-239, 249-250, 265-266). | corrected | The file paid every sickness 100% from day 1 to 180, on a commercial site and with no page: no section of the CCNL says so. Arts. 236, 281, 322, 366, 387 and 412 set six different treatments, now one for each sub-sector.<br>Beaches and day hotels are no longer pubblici_esercizi: arts. 366 and 387 give them the general INPS indemnity plus 28%, and the beaches 44 hours a week (art. 356), so 190 hours a month in place of 172 for the non clerical staff.<br>Art. 134 c. 1 names 4 October: the holiday on a rest day is paid from 2026, and so is the one in a sickness.<br>Not found in the text: a sickness clause for the rifugi alpini.<br>Art. 183 gives the maternity top-up for five months: the file counted 150 days and ended it up to three days early.<br>Art. 157 divides the month by 26, unpaid absences included: the file had the value from a commercial site.<br>The text is dated 22 July 2024 on its first page; its PDF at the CNEL was last changed on 19 October 2026, so it is the drafted text of that renewal and it came out later. |
| 2026-12-23 | claude-opus-5-6 (ai) | Pay tables of the travel agencies, of the small agencies and of the small hotels and campsites, every level and date, read on the page images (PDF pp. 111, 116, 164, 171, 187-188, 261-262, 421, 435-436). | corrected | The agencies were paid the table of the hotels, whose increases come earlier: their own is lower from July 2024 to November 2027 and equal from December 2027.<br>The small agencies and the small hotels and campsites had no table.<br>The table of the small agencies after art. 404 and the one in Allegato Z3 differ by cents from June 2027: the first is paid. |
| 2026-12-23 | claude-opus-5-6 (ai) | The work injury in every section and the holidays in an injury and in the maternity leave, read on the page images (PDF pp. 96-97, 127-128, 168, 191, 215, 239, 250, 266). | corrected | Arts. 323, 367 and 388 top the INAIL indemnity up to 100% from the day of the injury in the pubblici esercizi, the beaches and the day hotels: the file paid INAIL alone.<br>Art. 134 cc. 4 and 5: a holiday in a work injury or in the compulsory maternity is paid whole. The file had neither. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the page images alone (PDF pp. 96-97, 110, 126-130, 166-167, 190, 215, 238-239, 249-250, 265-266 and the index): the sickness of the hotels and campsites, of the pubblici esercizi, beaches and day hotels, of the agencies and of the refuges, and the holidays in a sickness. The model was not given the values of this file; its answers were then checked on the pages. | confirmed | Confirmed: the rates, the waiting days and the denial of every section, and a day of pay for a holiday in a denied sickness. No value moved.<br>Readings it prefers and the file does not take, now declared: the first waiting day in a denied sickness of the hotels, the holiday on top of the indemnity, nothing for 4 November in a denied sickness.<br>No clause found for the alpine refuges, as the file records.<br>Two of its answers were wrong on the page: art. 366 is of the beaches and not of the catering, whose title pages it was not given, and art. 412 c. 2 says 'non è tenuto ad integrare'. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 169 of the text of 22 July 2024 (CNEL 246905, pp. 123-125), read on the page images. | corrected | Missing: Fondo ASTER, 12.00 a month and 15.00 from January 2027, the fee at the hiring, the 16.00 of an employer that does not pay it. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Quattordicesima mensilità (artt. 225 e 269 CCNL 4 marzo 2010) cc. 3-4, p. 84 (text layer). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 84 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `QA` | Quadro A | € 2,495.22 | 2027-11-01 |
| `QB` | Quadro B | € 2,310.11 | 2027-11-01 |
| `1` | Livello 1 | € 2,152.32 | 2027-11-01 |
| `2` | Livello 2 | € 1,967.20 | 2027-11-01 |
| `3` | Livello 3 | € 1,855.32 | 2027-11-01 |
| `4` | Livello 4 | € 1,750.69 | 2027-11-01 |
| `5` | Livello 5 | € 1,641.85 | 2027-11-01 |
| `6S` | Livello 6S | € 1,578.72 | 2027-11-01 |
| `6` | Livello 6 | € 1,556.35 | 2027-11-01 |
| `7` | Livello 7 | € 1,458.42 | 2027-11-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `7` | € 30.47 |
| `6` | € 30.99 |
| `6S` | € 31.25 |
| `5` | € 32.54 |
| `4` | € 33.05 |
| `3` | € 34.86 |
| `2` | € 36.15 |
| `1` | € 37.70 |
| `QB` | € 39.25 |
| `QA` | € 40.80 |

## Apprenticeship

**professionalizzante** (type: `percentage`)  
Destination levels: `2`, `3`, `4`, `5`, `6S`, `6`  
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
| Full alberghi sector table, all 5 tranches. Jul 2024 - Nov 2027. | tabella_retributiva | 2024-07-22 | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=257) |
| Confirms alberghi table at 01/05/2026. | tabella_retributiva | 2024-07-22 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=82) |
| Tranche schedule and seniority cadence confirmed. | altro | 2024-07-22 | [↗](https://www.redigo.info/2024/07/24/ccnl-turismo-confesercenti-il-rinnovo-consolida-il-contratto-unico/) |

??? note "Coverage notes"
    CCNL H058 — Assoturismo-Confesercenti. Conglobated. 10 levels: 7-6-6S-5-4-3-2-1-QB-QA. Divisor 172, 14 months. Seniority 36-month cadence, max 6. 5 tranches: Jul-2024 to Nov-2027.
    
    SUB-SECTORS: the file's own table is that of the alberghi and campeggi; the pubblici esercizi (EmployerProfile.subsector pubblici_esercizi), the stabilimenti balneari (stabilimenti_balneari; third and fourth category: stabilimenti_balneari_terza_quarta_categoria, art. 363) and the alberghi diurni (alberghi_diurni), the aziende minori of the pubblici esercizi (aziende_minori, arts. 291 and 345) and the ristorazione collettiva (ristorazione_collettiva, pp. 42-45: the same amounts as the pubblici esercizi, with the 2025 and 2026 tranches in September) are paid the tables of the ipotesi of 22 July 2024. The agenzie di viaggio (agenzie_viaggio) have their own seniority, overtime and festivo rules and their own table (art. 159, CNEL 246905, PDF p. 116); the agenzie minori of art. 403 (agenzie_viaggio_minori: "imprese di viaggi e turismo che svolgono prevalentemente attività di organizzazione e vendita diretta al pubblico senza il tramite di altre agenzie") have the lower table of p. 262. The hotels with one or two stars, the pensioni and locande (art. 229, p. 164) and the campeggi with up to 1.200 presenze-licenza (art. 275, pp. 187-188) are alberghi_minori, with the lower table of p. 421 and every other rule of the hotels. That reduction does not apply to the cuoco, cameriere and barista of level 5 (c. 2 of both articles) nor to the ostelli (art. 241, p. 171): state no sub-sector for them. Each has its own sickness treatment; the rifugi alpini (rifugi_alpini) have none, and are paid the INPS indemnity alone.
    
    Indennita di funzione for QA (EUR 75/month) and QB (EUR 70/month) conglobated into base_salary. Consistent with turismo-federalberghi.json modeling for the same allowances. The CCNL H058 does not publish them as separate line items in the tabella retributiva; absorption into base_salary matches the conglobated model.
    
    APPRENTICESHIP (Art. 58 c. 1 of the signed renewal 2018, CNEL archive 90033, PDF p. 76 for Assohotel/Assocamping, same clause p. 16 Fiepet/Fiba and p. 116 Assoviaggi; the 2024 renewal, CNEL 194334 p. 81, refers back to Art. 58): the apprentice is paid on 'la normale retribuzione dei lavoratori qualificati di pari livello': 80% the first year, 85% the second, 90% the third, 95% 'nei casi in cui la durata massima [...] è superiore a 36 mesi e per la quarta annualità dei percorsi di apprendistato in cicli stagionali'. Destinations of Art. 54 (p. 74): levels 2, 3, 4, 5, 6S (36 months) and 6 (24 months); the longer profiles (48 months, Addetto alle prenotazioni 42) are the caller's. The text has no under-classification: the earlier two-levels-below reading came from secondary sources. Months elapsed are the caller's, also for the seasonal cycles.
    
    TRATTAMENTO INTEGRATIVO SPECIALE (L. 199/2025 art. 1 cc. 18-21): for the work of 1 January - 30 September 2026 of a worker who asked for it (PriorYearTaxFacts.special_supplement_requested) with 2025 employment income up to 40,000 EUR, in an employer of food service, tourism or thermal establishments (EmployerProfile.activity), the engine pays 15% of the gross pay of the night hours and of the holiday overtime (AdE circ. 26/E/2023 par. 2: 'calcolata sulla retribuzione lorda'), outside income, as a credit the employer recovers in F24 (capability special_supplement).
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 165 cc. 1-2, CCNL 2003 as deposited at CNEL (RTF in base64; the 2024 renewal leaves the article unchanged), https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/715, sha256 of the decoded RTF 1486bf5d6b3347b61638a9146bbbdc527bad9b65ba5d4688614d67317597e651): 'il personale che non sia in periodo di prova o di preavviso ha diritto alla conservazione del posto per un periodo di 180 giorni per anno, intendendosi per tale il periodo compreso tra il 1° gennaio e il 31 dicembre. 2) Ove il lavoratore si ammali o si infortuni più volte nel corso dell'anno i relativi periodi di assenza sono cumulabili'. Modelled as sickness_rules.comporto_calendar_year with max_duration_days 180.
    
    SENIORITY BY COMPARTO (CNEL 246905: art. 164, PDF p. 120; arts. 320, 364, 385, 407, 408): six increments at the same amounts by level in every comparto. The alberghi and campeggi (the file's own rule) every 36 months; the pubblici esercizi and their aziende minori (art. 320, p. 213), the stabilimenti balneari (art. 364, p. 237) and the alberghi diurni (art. 385, pp. 248-249), each its own sub-sector, and the ristorazione collettiva (ristorazione_collettiva, art. 320) every 48 months from 1 January 2018; the agenzie di viaggio (agenzie_viaggio, art. 407, p. 263) every 36 months, eight for the staff in service on 30 April 1990 (art. 408, in_service_cohort, read from the stated employment period). The special rule of the ristorazione collettiva is that of the cambi di gestione (art. 339 c. 2, p. 222): the incoming contractor counts 'l'intero periodo di servizio prestato senza interruzione presso la gestione uscente', which the caller states as the start of the recognised seniority (SeniorityFact.since). The agenzie overtime (art. 394, pp. 257-258: 30% daytime, 40% festivo, 50% night from 22 to 6, 'non sono cumulabili fra loro') and ordinary festivo (art. 395, p. 258: 40%) replace the bands of the other comparti; the 22-6 window and the exclusion of regular night shifts are the caller's classification of the hours. The increment in progress on 31 December 2017 in the comparti that turned quadriennial still matures after three years (arts. 320, 364, 385 c. 2: 'resta valida la disciplina di cui all'articolo 158 del CCNL Turismo 4 marzo 2010'; renewal of 18 July 2018, CNEL 90033, PDF p. 64, cc. 3-4), modelled as the cadence_change of those sub-sectors: the increments matured by 31 December 2017 and the one in progress on that day every 36 months, the later ones every 48; the start of the service is read back from the stated seniority (SeniorityFact months and as_of).
    
    TERMINATION NOTICE (art. 193 of the text of 22 July 2024): the same for resignation; Quadri 4, 5, 6 months; 1st 2, 3, 4; 2nd-3rd 1 month, 45 days, 2 months; 4th-5th 20, 30, 45 days; 6S-7th 15, 20, 20 days; up to 5, 10, over 10 years; a dismissal notice starts after sickness or ferie (art. 194); seasonal hotels and campsites 15 days (option seasonal_business, arts. 217 and 263).
    
    FUNDS NOT IN THE FILE YET: the bilateral body EBN Turismo (art. 25: 0.20% of the employer and 0.20% of the worker, 0.60% of pay when omitted) and the health and training funds of the quadri (arts. 150-154). A run has no charge for them.
    
    AGENZIE STAFF OF 1990: art. 408 c. 2 (CNEL 246905, p. 264) re-proportions the increments of the agenzie staff in service on 30 April 1990 matured before 1 July 1993 by art. 317 of the CCNL of 22 July 2003 (CNEL H058, agreement 715, plain text, sha256 18cd59a16ab6d5d5b5a152b0502cda95218d83faf50c5adb05032f314e856171). Art. 317 c. 3: at each new increment 'il numero degli scatti maturati così ragguagliato, compresa l'eventuale frazione, sommato al nuovo scatto maturato, moltiplicato per il valore fisso dello scatto' of art. 78 of the CCNL of 16 February 1987 or of art. 151 of 2003 'darà l'importo complessivo degli scatti spettante'. The caller states the matured amount of such a worker in SeniorityFact.earned and the engine pays it instead of the art. 407 amounts; art. 317 is not applied, because art. 78 of 1987 is available only as an untranscribed scan (CNEL 92818); every member of the cohort had matured all eight increments by about 2015 (288 months from 30 April 1990 at the latest, or from the eighteenth or twenty-first birthday of art. 151 c. 2), so no re-proportioning event falls in a run on the current tables; later increments, if any, add at the amounts of art. 407 up to the eight of art. 408 (maintainer decision of 2026-12-06).
    

## Raw data

The contract file this page is generated from: [`agreement/turismo-confesercenti.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/turismo-confesercenti.json).

## Usage example

```python
--8<-- "docs/examples/agreement/turismo-confesercenti/example.py"
```
