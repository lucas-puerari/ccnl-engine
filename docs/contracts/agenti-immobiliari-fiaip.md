# CCNL per i dipendenti da agenti immobiliari professionali e mandatari a titolo oneroso

| | |
|---|---|
| **CNEL code** | `H0B1` |
| **Sector** | agenzie immobiliari |
| **Family** | `servizi-immobiliari` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2025-05-19 |
| **Workers (est.)** | — |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - FIAIP — Federazione Italiana Agenti Immobiliari Professionali
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTUCS-UIL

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
| **Rule provenance** | 45 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-05-19 |
| **Last review** | 2026-12-25 |
| **Latest salary tranche** | 2027-05-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | The paga base nazionale conglobata of the seven levels against the signed ipotesi of 19 May 2025 and the final text of the CCNL 2025 (Ebnaip). | confirmed | Tabelle retributive of the signed ipotesi (p. 7, scan checked on the page image): the 28 minimi from 1/5/2025 to 1/5/2027 match the file and move from assumed to verified. The final text of the CCNL (Ebnaip copy, art. 162-163, PDF pp. 96-97) prints the same base at April 2025, increments and final amounts.<br>The ruleset names the signed ipotesi published by FIAIP, the employer signatory: source_type contracting_party instead of estimated. |
| 2026-11-01 | claude-opus-5-5 (ai) | The indennità di funzione of the quadri, Art. 162 note (*) (p. 97). | corrected | Art. 162 note (*) (p. 97): 250.00 a month for 12 months to the quadri responsible for operational or local units: levels[Q].fixed_allowances[IND_FUNZIONE], role responsabile_unita, months_per_year 12. |
| 2026-11-01 | claude-opus-5-5 (ai) | The una tantum of Art. 163 (pp. 97-98). | corrected | Art. 163 (pp. 97-98): two installments of the table (Q 149.47 ... IV 100.00 ... VI 87.28) from 1 September 2025 and 1 May 2026, full for a hire before 1 January 2024, by the months worked to 1 May 2025 for a hire from 1 January 2024: parameters.una_tantum[UT_2025]. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice clause (Art. 176 (table); art. 177 (indemnity); art. 178 (TFR); art. 181 (resignations), p. 102-104). | corrected | Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice. |
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: the CCNL Agenti immobiliari 2025 (apprenticeship and seniority articles). | corrected | The apprentice is classified one level below with 'lo stesso trattamento normativo'; 'Per l'anzianità di servizio maturata presso lo stesso datore di lavoro, il personale ha diritto a dieci scatti triennali': the increments of the level the apprentice is paid at. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | quadri_function_allowance: The agreement's Q fixed_allowances already contains IND_FUNZIONE at EUR 250.00/month from 2025-05-01, restricted to role responsabile_unita and months_per_year=12. compensation/element/rules.py gates on the worker's roles; element/types.py excludes 12-month allowances from extra- |
| 2026-11-08 | claude-opus-5-5 (ai) | EBNAIP contributions of art. 11 of the 2025 text, read on the text layer (analysis by a separate model session). | corrected | Added the QSC (1.60% employer, 0.30% worker of the monthly pay on 14 months; 2.40% E.A.R. to the worker when the employer does not pay, on 14 months, in the TFR) and the employer's flat quota of 12 EUR on twelve months. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 15 of the CCNL FIAIP 2025 (PDF p. 26, text layer). | corrected | Fon.Te.: employer 1.55% and worker 0.55% of the TFR base, the 0.05 quota associativa included (the old note added it on top); TFR 50% or 100% at the worker's choice; una tantum 15.50 EUR at enrolment. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 163, una tantum table and hire-date clause, PDF pp. 97-98. | confirmed | Verified both installments for all seven levels against the final PDF, including the 1 January 2024 full-payment cutoff and proportional payment for later hires through 1 May 2025. Removed an obsolete exclusion note. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 40 and 55, apprentice pay steps and the specialist track, PDF pp. 41 and 46. | confirmed | Read both pages on the page image: Art. 55 gives 24 months from level V to level III; Art. 40 gives two levels below for the first half and one below for the second to the apprentices of the CCNL, with no exception for Art. 55. Added the 24-month track and closed the specialist_apprenticeship_track limitation. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 105, 122, 125, 160 and 161 of the CCNL 2025 (ferie, permits, deadline, quotas). | corrected | The file had no leave rules: added the ferie, the 32 + 56 hours of permits with their whole-month accrual, the December/June deadline and the termination quotas. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 110 Riposo settimanale - Festivita; Art. 112 Festivita civile soppressa cadente di domenica (holiday on a Sunday). | corrected | The file had no clause for a holiday falling on a Sunday, so its further daily quota was not paid: added the clause with the holidays the text lists and 4 November. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 106, 109 and 161 of the CCNL 2025. | corrected | The file had no overtime band, so overtime events had no CCNL premium: added the four bands of Art. 109 and the flexibility permits of Art. 106. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 107 and 113 of the CCNL 2025. | corrected | Added the holiday and rest-day premiums of Art. 113. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: none.night_work, none.shift_work.<br>Left out: travel: kind bands applied by hand. |
| 2026-11-28 | claude-opus-5-5 (ai) | The trasferta clause of the research proposal, its quote found in the cited file by sha256. | corrected | Applied the trasferta rule. |
| 2026-11-28 | claude-opus-5-5 (ai) | The readings of the una tantum of art. 163, the daily quota of art. 160 and the scatti of art. 157 of the official edition of the CCNL of 19 May 2025. | corrected | Una tantum readings: the months of service from art. 163 and art. 152 (p. 93, a fraction of at least 15 days is a month); the part time from art. 64 (p. 61); the covered months, January 2024 to April 2025, as arrears from art. 193 (p. 107) with art. 158 and art. 178 keeping it out of the retribuzione and the TFR base. The una tantum leaves the engine limitation una_tantum_readings.<br>The signed ipotesi of 19 May 2025 published by FIAIP (p. 8, scan) prints other eligibility dates for the una tantum (hire before 1 January 2025; pro rata from 1 January 2023 to 1 September 2025); the official edition of the signatory unions prints 1 January 2024 and 1 May 2025, consistent with the end of the previous contract on 30 April 2025 (art. 193). The file keeps the official edition.<br>Absence: art. 160 (p. 96) sets the daily quota at the monthly pay over 26 for deductions and payments: work_rules.absence_rules by_26.<br>Seniority: art. 157 (p. 95) verified: ten scatti every 36 months, the per-level amounts unchanged; the apprentice is paid the amounts of the level of art. 40 (p. 41). |
| 2026-12-11 | claude-opus-5-5 (ai) | Ordinary INPS-recognised sickness, arts. 136-137, PDF pp. 84-85. | confirmed | The 180-day calendar-year limit and the 100%, 85%, 100% net target bands were checked with pdftotext against the signed edition. Employer top-up depends on the INPS indemnity being recognised. |
| 2026-12-19 | claude-opus-5-5 (ai) | The hiring windows of the una tantum in the definitive CCNL text and in the signed ipotesi of 19 May 2025. | confirmed | The definitive text (art. 163, p. 98) pays the whole una tantum to a hire before 1 January 2024 and a share by months to a hire from 1 January 2024 to 1 May 2025. The signed ipotesi (art. 13, p. 8) says a hire before 1 January 2025 takes the whole amount and a hire from 1 January 2023 to 1 September 2025 a share: the two windows overlap for 2023 and 2024, so the ipotesi cannot be applied as written. The bundle keeps the definitive text, which is internally consistent and is the text the bilateral body publishes as the CCNL. |
| 2026-12-22 | claude-opus-5-6 (ai) | Fon.Te. enrolment fee: art. 15 of the 2025 CCNL (p. 26) against the fund's operating instructions of 28 November 2025 (p. 11). | corrected | The enrolment fee of art. 15, 11.88 EUR of the employer and 3.62 of the worker, was recorded as not modelled: it is now charged in the month of joining. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 177 and 178 (PDF p. 103): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva). | corrected | The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause names both ratei. The amount does not change. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text. | confirmed | Art. 177 names the ratei of the 13th and the 14th for the employer and for the worker alike; art. 178 keeps the indemnity out of the TFR.<br>Open: art. 177 sends to art. 160, the daily quota, for a pay that art. 158 defines. |
| 2026-12-23 | claude-opus-5-6 (ai) | The month served in part of the ferie and of the permits: Art. 152, PDF p. 93, and the clause of the permits, PDF p. 71 (page images). | corrected | Art. 152 counts as a whole month a fraction of 15 days or more 'a tutti gli effetti contrattuali': the file left it open or asked for a month served whole. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 71, Ferie (tempo parziale), PDF page 62: the pay of the ferie of a part-time worker whose hours have changed. | corrected | The ferie matured at one working time and taken or paid at another took the pay in force. They now take the hours of the months they matured in. |
| 2026-12-24 | gpt-6-sol (ai) | How the ferie of a part-time worker are paid when the hours have changed, on the text of the clause alone, without the data nor our reading. | confirmed | MATCH: the pay follows the ordinary hours of the period the leave accrued in, not those of the day it is taken; ten days accrued at 20 hours and taken at 30 of 40 are paid at 20.<br>The text sets no limit to the current year and does not speak of permits nor of the indemnity at the end.<br>AMBIGUOUS in the text: whether a worker who was, or is now, at full time is covered. The file keeps the reading that pays more in both cases, declared in the rule. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 169 - Quattordicesima mensilità, p. 100 (text layer). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 100 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>A second reading it gives: 'suddetta data' may be the 30 June of the pay instead of the 1 July of the payment, and the twelve months are July to June on both.<br>Not settled by the page: whether the 15 days of March count, so 3/12 or 4/12; the file counts them, on the rule of the fractions (p. 99), which it was not shown. |
| 2026-12-25 | claude-opus-5-6 (ai) | The 13th, the 14th and the paid permits in the periods without pay: arts. 105, 152, 168 and 169 (text of 19 May 2025, PDF pp. 71, 93 and 99-100). | corrected | April 2026 without pay, level IV: 13th and 14th from 1,782.68 to 1,634.12; fifteen days paid keep the twelfth.<br>The same month gives no permit in place of 2.67 and 4.67 hours; a month of optional parental leave too. |
| 2026-12-25 | gpt-6-sol (ai) | Arts. 105, 152, 168 and 169 (text of 19 May 2025, PDF pp. 71, 93 and 99-100), on the text of the pages, without this file nor its answers. | flagged | Confirmed: eleven twelfths of the 13th and of the 14th for a month without pay and for a leave from the 1st to the 16th of April, nothing lost for a leave to the 15th nor for a day; the words decide, not a choice of the parties. The same for the permits: eleven months, twelve and eleven.<br>Confirmed: a month of optional parental leave, and a leave from the 1st to the 16th, mature no permit.<br>OPEN: the compulsory maternity is not named; the file keeps its month.<br>OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay.<br>OPEN: the reader sees a second measure for the 13th and the 14th, less supported where a rule on the month is written: a share of the days, 1,150 of 1,200 for a leave from the 1st to the 15th of April and 1,196.67 for a day. The file counts by month, as the clauses of these texts on the fractions of the month say. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadri — lavoratori con funzioni direttive e responsabilità di unità operative o locali (legge 190/85) | € 2,799.14 | 2027-05-01 |
| `I` | 1° livello — lavoratori con elevata professionalità e autonomia tecnica e gestionale | € 2,583.51 | 2027-05-01 |
| `II` | 2° livello — lavoratori con funzioni di coordinamento e autonomia operativa di rilievo | € 2,317.37 | 2027-05-01 |
| `III` | 3° livello — lavoratori con mansioni qualificate che richiedono specifica preparazione professionale | € 2,069.63 | 2027-05-01 |
| `IV` | 4° livello — lavoratori con mansioni esecutive richiedenti preparazione specifica o pratica acquisita | € 1,872.68 | 2027-05-01 |
| `V` | 5° livello — lavoratori con mansioni esecutive semplici o di supporto operativo | € 1,750.97 | 2027-05-01 |
| `VI` | 6° livello — lavoratori con mansioni elementari o di ausilio generale | € 1,623.19 | 2027-05-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 10 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 33.05 |
| `I` | € 30.99 |
| `II` | € 28.41 |
| `III` | € 25.31 |
| `IV` | € 23.24 |
| `V` | € 22.21 |
| `VI` | € 21.17 |

## Apprenticeship

**II-agenti-immobiliari-36m** (type: `under_classification`)  
Destination levels: `II`

**III-agenti-immobiliari-36m** (type: `under_classification`)  
Destination levels: `III`

**III-mediazione-specialistico-24m** (type: `under_classification`)  
Destination levels: `III`

**IV-agenti-immobiliari-36m** (type: `under_classification`)  
Destination levels: `IV`

**V-agenti-immobiliari-36m** (type: `under_classification`)  
Destination levels: `V`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "apprentice_seniority_simplified · seniority · impact unknown · resolved"
    Apprentices accrue only the CCNL apprentice-specific seniority increment, paid in full: the apprenticeship percentage no longer reduces it a second time. A CCNL that declares no apprentice amount pays none and carries its own open limitation <ccnl_id>/apprentice_seniority, recorded when the level pays matured increments.

    **Applies when:** `seniority` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the remaining CCNLs are tracked by their own apprentice_seniority limitation.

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
    SIMPLIFICATION: CatA and CatB (Art. 164) not modelled as levels. These are special mixed-salary categories for agencies with ≤15 employees where workers receive commission income, modelled at 90% of level II and III respectively with mandatory commission minimum and 2% guarantee. Conditional on employer size and pay structure; not standard classification levels.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.ebnaip.it/ | altro | 2025-05-19 | [↗](https://www.ebnaip.it/) |

??? note "Coverage notes"
    The art. 137 ordinary sickness targets assume INPS recognition. The contract denies employer sickness indemnities when INPS refuses payment and does not restore an INPS reduction; the existing sickness schema does not encode this conditional exception. Do not apply ordinary employer top-ups to denied or reduced INPS benefits without separate review.
    
    Salary model: CONGLOBATED. Art. 158 explicitly lists the composition: paga base nazionale conglobata comprising paga base + contingenza ex art. 98 CCNL 11/6/97 + EDR accordo interconfederale 21/07/92 + elemento economico di 2° livello ex art. 95 CCNL 11/6/97. Art. 162 title: 'Paga base nazionale conglobata'. Modelled as base_salary (TimeSeries per level) with fixed_allowances: [] for all levels.
    
    CatA/CatB cross-verification: Art. 164 defines CatA = 90% of level II and CatB = 90% of level III for agencies ≤15 employees with commission-based pay. Cross-check at 01/05/2025: 0.9×2156.50=1940.85 (CatA matches), 0.9×1925.95=1733.355≈1733.36 (CatB matches). This independently confirms all four tranche values for levels II and III.
    
    hourly_divisor: 168 — confirmed from Art. 161 explicit text ('La quota oraria della retribuzione, si ottiene dividendo l'importo mensile per 168'). Also consistent with Art. 67 (hourly divisor = 168) and Art. 103 (standard weekly hours = 40).
    
    additional_months: 14 — Art. 168 (tredicesima, December) and Art. 169 (quattordicesima, 1 July) both explicit in CCNL. Art. 7 ter also references tredicesima and quattordicesima as separate institutes.
    
    Seniority: 10 scatti triennali (cadence_months=36, maximum_count=10). Amounts from Art. 157 CCNL: Q=33.05, I=30.99, II=28.41, III=25.31, IV=23.24, V=22.21, VI=21.17 EUR.
    
    Tranche arithmetic verification: Art. 163 prints four tables. Q: 2500.20+104.63=2604.83, +59.79=2664.62, +59.79=2724.41, +74.73=2799.14. Level IV: 1672.68+70.00=1742.68, +40.00=1782.68, +40.00=1822.68, +50.00=1872.68. Both reconcile exactly. Tabelle retributive values treated as authoritative.
    
    Apprenticeship: apprendistato professionalizzante, under-classification model (Art. 40, 46, 48 CCNL 19/05/2025). Q and I excluded per Art. 46. Levels II-V eligible, all 36 months per Art. 48. Art. 40: first half 2 levels below, second half 1 level below. Special rule for dest=V: 1 level below throughout (Art. 40 'Per l'apprendistato al 5° livello l'inquadramento è di 1 livello inferiore per tutto il periodo formativo'). Source: signed CCNL 19/05/2025, Art. 40, 46, 48.
    
    tax_sector: terziario. Signatories include FILCAMS-CGIL, FISASCAT-CISL and UILTUCS-UIL — the three national federations that represent the commerce/services sector and sign terziario contracts. 2026-terziario.json exists; no new TaxSector needed.
    
    first valid_from is 2025-05-01 (decorrenza del rinnovo per le tabelle retributive). agreement_date 2025-05-19 is the signature date; these differ per precedent (IC91: agreement_date 2023-02-28, first tranche 2021-01-01). April 2025 table from Art. 162 is the previgente table — not modelled as a period.
    
    SPECIALIST APPRENTICESHIP (Art. 55, PDF p. 46): the apprendistato professionalizzante 'specialistico' for the mediazione immobiliare duties 'ha durata pari a 2 (due) anni con assunzione al 5° livello iniziale e conclusione al 3° livello'. Art. 40 (p. 41) sets the pay of every apprentice at '2 livelli inferiori [...] per la prima metà' and '1 livello inferiore [...] per la seconda metà': track III-mediazione-specialistico-24m pays V for months 0-11 and IV for months 12-23. Art. 55 states no middle level of its own; Art. 40 does not exempt it and its first half matches the hiring level V. The caller selects the track (Apprentice.track): a level III apprentice now needs it, between the 36-month Art. 48 track and this one. Eligibility (duties that require the CCIAA exam) is the caller's.
    
    Source provenance: values extracted from signed CCNL 19/05/2025 PDF distributed by FIAIP/EBNAIP. The direct PDF download URL was not recorded; the homepage https://www.ebnaip.it/ was used as the source anchor. All values verified page-by-page against the original document.
    
    Art. 15 (p. 26): Fon.Te., employer 1.55% and worker minimum 0.55% of the TFR base, the 0.05 quota associativa included in each (parameters.employer_funds FONTE); the TFR share, 50% or 100%, is the worker's choice. The una tantum of 15.50 EUR at enrolment is not paid by the engine.
    
    LEAVE (CCNL 2025, EBNAIP): ferie 26 working days on a week counted as six (Art. 122, p. 79), twelfths per month of service at termination (Art. 125); 56 hours of reduction and 32 of ex festività a year on both the 5- and 6-day week, a twelfth per whole month of service (Art. 105, pp. 70-71); not taken within the year paid with the December pay or, by agreement, taken by 30 June and the rest paid with the June pay (EmployerProfile.permit_carryover); daily quota 1/26 and hourly 1/168 (Artt. 160-161, p. 96), used for the leave left at termination.
    
    HOLIDAY ON A SUNDAY (Art. 110 Riposo settimanale - Festivita; Art. 112 Festivita civile soppressa cadente di domenica, p. 73-74): a listed holiday falling on a Sunday pays a further daily quota (1/26 of the monthly pay); 4 November, celebrated on the first Sunday of November, takes the same treatment.
    
    OVERTIME (Art. 109, pp. 72-73): on the hourly quota of the normal pay (1/168, Art. 161), 15% over the weekly hours, 30% on holidays, 30% at night (22-6), 50% at night on holidays. FLEXIBILITY (Art. 106, pp. 71-72): a week over 40 hours in a programme earns 45 minutes of permit up to 44 hours and 70 up to 48 (FlexibilityWeekEvent, EmployerProfile.flexibility_programme_month); the hours not taken are paid with the 15% premium in the sixth month after the programme year.
    
    ORDINARY PREMIUMS (Art. 113, p. 74): holiday work paid as holiday overtime (30%, Art. 109); rest-day work the premium alone, read as the 30% of holiday overtime. Ordinary night work is left to the single workplace (Art. 107): no CCNL premium.
    

## Raw data

The contract file this page is generated from: [`agreement/agenti-immobiliari-fiaip.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/agenti-immobiliari-fiaip.json).

## Usage example

```python
--8<-- "docs/examples/agreement/agenti-immobiliari-fiaip/example.py"
```
