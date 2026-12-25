# CCNL CED, ICT, Professioni Digitali e STP (Assoced-UGL)

| | |
|---|---|
| **CNEL code** | `H601` |
| **Sector** | Terziario |
| **Family** | `servizi-professionali` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2025-07-28 |
| **Workers (est.)** | ~22k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Assoced
    - LAIT
    - Confterziario
    - UGL Terziario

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

6 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 66 verified / 4 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-07-28 |
| **Last review** | 2026-12-25 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-08 | claude-opus-5-5 (ai) | Arts. 178-181 of the 2022 agreement and the 2025 renewal, cached primary PDFs pp. 112 and 32, plus effective dates. | corrected | Daily meal benefit €6 from 2022 and €8 from September 2025; transport and valuables are variable and remain a limitation; Art. 177 repealed. |
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 42 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page). |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 166 of the stesura of 9 March 2022 (PDF p. 106), text layer. | corrected | Modelled the scatti of the staff in service on 31 December 2018 (were none). |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 149 (PDF p. 97, text layer). | confirmed | Art. 149: the festività in a sickness or injury are topped up to 100% of the pay, net of the INPS and INAIL indemnity: sickness_rules.holiday rate 1; the injury part stays a limitation. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 157, PDF p. 102: holiday top-up during compulsory maternity. | confirmed | Verified the quoted clause against the cached PDF; encoded only the compulsory maternity holiday target. |
| 2026-11-08 | gpt-6-sol (ai) | The maternity holiday clause against the encoding, by a separate model session. | corrected | Confirmed the 100% target net of the INPS share on the holidays of the compulsory leave.<br>Recorded as limitation maternity_holiday_scope: the Sunday holidays, the patron saint and 4 October, the optional leave. |
| 2026-11-08 | claude-opus-5-5 (ai) | Holiday pay during work injury, including the applicable holiday calendar and the offset against statutory and contractual daily pay. | confirmed | Covered weekday holiday target reaches full daily pay after INAIL and ordinary CCNL integration; employer-specific holidays remain outside the national calendar. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 147 - Injury pay, ordinary injury integration and waiting days against the cached PDF. | corrected | The explicit numerical 75% is used rather than the contradictory parenthetical words (100%). The three days after the injury are paid at 60%; from offset 4 the INAIL benefit is topped up to 75% of net daily pay. The conflicting wording requires a clarification before a 100% target can be asserted. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 147 against the injury integration bands, by a separate model session. | flagged | Confirmed the waiting days at 60%, the bands from the INAIL indemnity and the day mapping from the injury day.<br>Flagged, kept as limitations: the 75% of the numeral against the '(cento per cento)' in words. |
| 2026-11-08 | claude-opus-5-5 (ai) | Local patron saint day in sickness and work injury holiday clauses. | confirmed | Art. 149 - Festività nel periodo di malattia o infortunio (p. 97): Ai sensi della L. 31 marzo 1954, n. 90, per le festività cadenti nel periodo di malattia o infortunio, il lavoratore ha diritto ad un'indennità integrativa di quella a carico rispettivamente dell'INPS e dell'INAIL, da corrispondersi a carico del datore di lavoro, in modo da raggiungere complessivamente il 100% (cento per cento) della retribuzione di fatto di cui all'art. 168. The stated local patron saint day is covered when the target opts in; unstated days leave other holidays unchanged. |
| 2026-11-09 | claude-opus-5-5 (ai) | Arts. 149 and 157 and the patron saint holiday list, cached 2022 PDF pp. 97 and 102. | corrected | Sickness and injury already include the stated patron saint day; maternity now includes it too. Optional parental leave was outside the maternity target at the time of this review. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 157, cached 2022 PDF p. 102: holidays during compulsory and optional leave. | corrected | The optional absence has the same daily holiday target as compulsory absence; the stated local patron is already a covered holiday. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 119 of the stesura of 9 March 2022 (permits, ROL ramp, deadline). | corrected | The file had the ferie but no permit: added the 32 hours of ex festivita, the 56/72 hours of ROL with the ramp of the hires after 9 March 2022, and the 30 June deadline of Art. 119. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 134, 170 and 171 of the stesura of 9 March 2022. | corrected | The file had no basis for the leave left at termination, so the ferie and permits left were not paid: added the 1/26 day and the 1/173 hour. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 116 (Festivita) (holiday on a Sunday). | corrected | The file had no clause for a holiday falling on a Sunday, so its further daily quota was not paid: added the clause with the holidays the text lists and 4 November. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 104, 106, 111, 117 and 118 of the stesura of 9 March 2022. | corrected | Corrected the weekday overtime band (15%, was 30%), added the tier beyond the 48th hour (20%), the night-holiday band, the holiday and rest-day premiums; recorded the Title XI shift premiums as a limitation. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 221, 266-269 of the stesura of 9 March 2022. | corrected | The file had no fund: added EBCE, EASI with their elements in place and the Il Mio Domani pension fund. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256. | corrected | Sourced: parameters.accrual_rule. |
| 2026-11-28 | claude-opus-5-5 (ai) | The holiday clauses of sickness, injury and maternity against L. 260/1949 as amended by L. 151/2025: open or closed list of festività. | corrected | 4 October covered from 2026 by 4 holiday clauses that name the festività without a closed list. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[0:day_shift], none.night_work; night shift band at the same 15% of art. 111 lett. a.<br>Travel: art. 138 diaria at twice the daily pay over 26, a third less without overnight, 10% less for long missions and habitual travel.<br>Art. 111 lett. b (25% for a fixed night or holiday shift) declared as a limitation: no fact for it. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 147 injury integration, art. 157 holidays in maternity and optional leave, art. 111 lett. b fixed-shift allowance, title XXIII conditional allowances and the INPS sector of the employers. | corrected | Art. 147 integration from the fourth day read as 100% (worker-favourable).<br>The art. 111 lett. b 25% allowance was missing.<br>Software production and data processing are INPS industria (CSC 10635): the employer states its sector. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of arts. 188, 193 and 194 of the CCNL CED as renewed on 28 July 2025. | corrected | Arts. 188, 193 and 194: the notice was not encoded; the resignation notice grows after the training the employer gave, now EmploymentPeriod.training_hours. |
| 2026-12-19 | claude-opus-5-5 (ai) | Elastic clauses of part time, art. 90. | corrected | The bundle had no premium for the hours of an elastic clause; art. 90 pays 15% of the hourly quota of art. 171. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 17 of the accordo on the apprenticeship (PDF pp. 191-192), the sickness of the apprentices. | corrected | The bundle gave the apprentices the ordinary 100% for 180 days; art. 17 integrates at most 12 days a year without a hospital stay, and treats a hospital stay as the ordinary sickness. |
| 2026-12-22 | claude-opus-5-6 (ai) | Artt. 266 and 268 (PDF p. 151, text layer): the fixed terms EASI covers. | corrected | 'Superiore a 12 mesi' was written as at least 13 months, which left out a term of 12 months and some days: it is more than 12. |
| 2026-12-23 | claude-opus-5-6 (ai) | The month served in part of the ferie and of the permits: Art. 161, PDF p. 104, and the clause of the permits, PDF p. 86 (page images). | corrected | Art. 161 counts as a whole month a fraction of 15 days or more 'a tutti gli effetti contrattuali': the file left it open or asked for a month served whole. |
| 2026-12-23 | claude-opus-5-6 (ai) | Sickness pay: arts. 144 and 145, p. 96, and art. 149, p. 97, on the page images; art. 33, p. 43; the agreement of 28 July 2025 read in full. | corrected | The file paid 100% of the gross pay from the first day for 180 days, from a web page. Art. 145 gives 100% on the three waiting days, 75% on days 4 to 20 and 100% from day 21, of the net pay.<br>The waiting days are paid at 50% in the fourth and fifth sickness of the year and not from the sixth: the file paid them whole every time.<br>The holiday of art. 149 is measured on the gross pay: without the flag the net measures of art. 145 would lower it.<br>An apprentice in hospital has the ordinary treatment, so 75% of the net pay on days 4 to 20: the engine still pays 100% there. |
| 2026-12-23 | claude-opus-5-6 (ai) | The una tantum of the renewal of 28 July 2025, p. 29, its day of effect, art. 273, p. 50, and the level of the apprentices, arts. 22-23 of the CCNL of 9 March 2022, pp. 40-41. | corrected | The one-off of September 2025 was missing: 120.00 for the quadri and levels 1 and 2, 80.00 for the others.<br>The sha256 of the Gazzetta Ufficiale n. 236 of 10 October 2025 had 70 characters: replaced with that of the file downloaded again, which starts with the same 54 characters. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 96, Ferie (tempo parziale), PDF page 80: the pay of the ferie of a part-time worker whose hours have changed. | corrected | The ferie matured at one working time and taken or paid at another took the pay in force. They now take the hours of the months they matured in. |
| 2026-12-24 | gpt-6-sol (ai) | How the ferie of a part-time worker are paid when the hours have changed, on the text of the clause alone, without the data nor our reading. | confirmed | MATCH: the pay follows the ordinary hours of the period the leave accrued in, not those of the day it is taken; ten days accrued at 20 hours and taken at 30 of 40 are paid at 20.<br>The text sets no limit to the current year and does not speak of permits nor of the indemnity at the end.<br>AMBIGUOUS in the text: whether a worker who was, or is now, at full time is covered. The file keeps the reading that pays more in both cases, declared in the rule. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 176 - Quattordicesima mensilità, p. 110 (text layer). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 110 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>A second reading it gives: 'suddetta data' may be the 30 June of the pay instead of the 1 July of the payment, and the twelve months are July to June on both.<br>Difference on the count, outside the months checked: from this page alone ('mesi interi di servizio prestato') it leaves March out and gives 3/12 to the worker hired on 17 March 2026; the file counts March, 4/12, on the rule of the fractions of 15 days (p. 104), which it was not shown. |
| 2026-12-25 | claude-opus-5-6 (ai) | The 13th, the 14th and the paid permits in the periods without pay: arts. 119, 161, 175 and 176 (renewal of 28 July 2025, PDF pp. 26 and 30; text of 9 March 2022, pp. 86, 104 and 110). | corrected | April 2026 without pay, level 4: 13th and 14th from 1,774.51 to 1,626.63; fifteen days paid keep the twelfth.<br>The same month gives no permit in place of 2.67 hours; a month of optional parental leave too. |
| 2026-12-25 | gpt-6-sol (ai) | Arts. 119, 161, 175 and 176 (renewal of 28 July 2025, PDF pp. 26 and 30; text of 9 March 2022, pp. 86, 104 and 110), on the text of the pages, without this file nor its answers. | flagged | Confirmed: eleven twelfths of the 13th and of the 14th for a month without pay and for a leave from the 1st to the 16th of April, nothing lost for a leave to the 15th nor for a day; the words decide, not a choice of the parties.<br>Confirmed: a month of unpaid leave and a month of optional parental leave mature no permit. For a leave to the 15th the reader takes the month kept with art. 161 before it, the month lost on the page of art. 119 alone.<br>OPEN: the compulsory maternity. By the words of the page its month matures no permit; the reader notes, as its own knowledge, that art. 22 of D.Lgs. 151/2001 leaves no such room to the agreement. The file keeps the month.<br>OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay.<br>OPEN: the reader sees a second measure for the 13th and the 14th, less supported where a rule on the month is written: a share of the days, 1,150 of 1,200 for a leave from the 1st to the 15th of April and 1,196.67 for a day. The file counts by month, as the clauses of these texts on the fractions of the month say. |
| 2026-12-25 | claude-opus-5-6 (ai) | Arts. 221 and 268 of the renewal of 28 July 2025 (pp. 37 and 45), and the pay of the hour, arts. 104, 167, 168 and 171 of the CCNL of 2022 (pp. 81 and 107). | corrected | The amounts were those of 2022. In force: EBCE 11 and 4 on twelve months from September 2025, and 30.00 for the firm outside it from August; EASI 17 and 2.50 from October, and 40.00 from September.<br>The two elements were paid as sums apart: the overtime, the notice and the sickness did not hold them. They are now pay of the month. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed, arts. 221 and 268 (pp. 37 and 45): 30.00 and 40.00 for 14 payments, both in the TFR; the shares 11.00 and 4.00 on 12 months from September 2025, 17.00 and 2.50 from October 2025; the EBCE whole for a part-timer; the EBCE and a superminimo in the hour of overtime and not in the maggiorazione (arts. 104, 167 and 168).<br>OPEN: the EASI, 'utile ai fini di tutti gli istituti contrattuali', is for the reader in the maggiorazione too, 0.35 on ten hours; the file leaves that part out and says so.<br>OPEN: the dates of the two new amounts. The reader finds better September 2025 for the 30.00 and October 2025 for the 40.00; the file reads 'dal mese successivo alla stipulazione', August, and the start of the renewal, September, the readings better for the worker.<br>OPEN: the clause of the EASI is silent on the part time, 40.00 whole for the reader; the engine follows the law, D.Lgs. 81/2015 art. 7 c. 2. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `QDIR` | Quadri di Direzione | € 3,186.49 | 2028-01-01 |
| `Q` | Quadri | € 2,895.91 | 2028-01-01 |
| `1` | 1° livello | € 2,486.32 | 2028-01-01 |
| `2` | 2° livello | € 2,225.94 | 2028-01-01 |
| `3S` | 3° livello Super | € 2,134.17 | 2028-01-01 |
| `3` | 3° livello | € 1,997.93 | 2028-01-01 |
| `4` | 4° livello | € 1,859.01 | 2028-01-01 |
| `5` | 5° livello | € 1,769.98 | 2028-01-01 |
| `6` | 6° livello | € 1,494.74 | 2028-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `QDIR` | € 52.00 |
| `Q` | € 47.00 |
| `1` | € 44.00 |
| `2` | € 40.00 |
| `3S` | € 36.00 |
| `3` | € 33.00 |
| `4` | € 30.00 |
| `5` | € 27.00 |
| `6` | € 24.00 |

## Apprenticeship

**professionalizzante_36** (type: `under_classification`)  
Destination levels: `2`, `3S`, `3`, `4`  
under-level: `1`

**professionalizzante_24** (type: `under_classification`)  
Destination levels: `5`  
under-level: `1`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "ced-assoced/conditional_allowances_title_xxiii · base_salary · impact yes · resolved"
    Title XXIII: the daily meal benefit (Art. 179) is valued only when the caller supplies verified eligible days; the caller must check the absence of a canteen and a lunch break or split shift. Only caller-confirmed electronic vouchers are posted as exempt welfare; paper vouchers (different tax limits) remain unmodelled. The municipal public-transport subscription cost (Art. 180) and the episodic custody or transport of valuables above EUR 250 (Art. 181) remain unmodelled. Art. 177 was a conditional April 2025 one-off payment, not a Title XXIII allowance; it was repealed from September 2025.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: rare cases through the closest existing input): the amounts are facts of the employer, stated as events: a paper meal voucher as WelfareEvent for the exempt EUR 4 a day and BonusEvent for the rest; the municipal public-transport pass of art. 180 at its actual cost as WelfareEvent when the employer buys it (art. 51 c. 2 lett. d-bis TUIR), as BonusEvent when paid in cash; the art. 181 custody or transport of valuables above EUR 250 as BonusEvent of 0.1% of the delivered value. Art. 177 is not recurring.

!!! note "ced-assoced/terziario_inps_rates_unverified · inps_employer · impact unknown · resolved"
    INPS SECTOR OF THE EMPLOYER: INPS classifies an employer by the activity it carries out (art. 49 L. 88/1989), not by the CCNL it applies. The Manuale di classificazione dei datori di lavoro of 2021 (annex 1 to INPS message 2185/2021) gives 62.01.00 Produzione di software CSC 10635 (industria) or 40635 (artigianato) and 63.11.11 / 63.11.19 Elaborazione elettronica di dati CSC 10635 (PDF pp. 218-219), 62.02.00 consulenza, 62.03.00 housing, 62.09 and 63.11.20 / 63.11.30 CSC 70708 (terziario, pp. 219-220). meta.inps_sectors lists terziario, industria and artigianato and EmployerProfile.inps_sector chooses; without it the run reads the terziario and has a missing_fact inps_sector blocker.

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved (review of 2026-12-07): the H601 code names the contract, not an INPS class; the employer's class comes from its activity (INPS manual of 2021, sha256 ad8704fb..., pp. 218-220), and each sector reads the statutory rates of its contribution file.

!!! note "ced-assoced/maternity_holiday_scope · maternity_leave · impact yes · resolved"
    Art. 157 (p. 102): every holiday of the compulsory and optional leave, Sundays included, is topped up to one daily quota; the art. 116 further quota of a listed holiday on a Sunday is paid apart; an optional-leave day INPS does not indemnify is topped up from zero; 4 October is covered from 2026 as a holiday by law (decision of 2026-11-17).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07): Maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): includes_sundays on the compulsory and optional leave targets; the optional leave tops up a day with INPS rate zero.

!!! note "ced-assoced/injury_rate_text_conflict · workplace_injury · impact yes · resolved"
    Art. 147 prints '75% (cento per cento)' for the injury integration from the fourth day; the bundle applies 100% (worker-favourable reading of 2026-12-07).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07): Maintainer decision of 2026-12-07 (general criterion: worker-favourable reading), the words '(cento per cento)'; no signed rectification was found (art. 147 of 2022, p. 97; art. 87 of 2015, p. 41).

!!! note "ced-assoced/shift_allowances · shift_work · impact yes · resolved"
    SHIFT WORK (Title XI, art. 111): the 15% of the hourly retribuzione di fatto on the shift hours outside the normal schedule (lett. a) is paid by the day_shift and night_shift bands; the 25% of the monthly retribuzione di fatto to a worker on a fixed night and/or holiday shift (lett. b) by the TURNO_FISSO_NOTTURNO_FESTIVO allowance of the role turno_fisso_notturno_festivo.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07): the 15% bands of lett. a and the 25% role allowance of lett. b are modelled; the employer states the role of a worker assigned to a fixed night or holiday shift.

!!! note "ced-assoced/fixed_night_shift_allowance · shift_work · impact yes · resolved"
    SHIFT WORK (Title XI, art. 111): the 15% of the hourly retribuzione di fatto on the shift hours outside the normal schedule (lett. a) is paid by the day_shift and night_shift bands; the 25% of the monthly retribuzione di fatto to a worker on a fixed night and/or holiday shift (lett. b) by the TURNO_FISSO_NOTTURNO_FESTIVO allowance of the role turno_fisso_notturno_festivo.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07): the 15% bands of lett. a and the 25% role allowance of lett. b are modelled; the employer states the role of a worker assigned to a fixed night or holiday shift.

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
| https://www.fondoeasi.it/fondo-easi/ccnl-ced-ced-ict-professioni-digitali-e-stp/stesura-ccnl-ced-09-marzo-2022.pdf | altro | 2022-03-09 | [↗](https://www.fondoeasi.it/fondo-easi/ccnl-ced-ced-ict-professioni-digitali-e-stp/stesura-ccnl-ced-09-marzo-2022.pdf) |
| https://www.redigo.info/ccnl-ced-ict-professioni-digitali-stp | tabella_retributiva | 2025-07-28 | [↗](https://www.redigo.info/ccnl-ced-ict-professioni-digitali-stp) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=62 | tabella_retributiva | 2025-07-28 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=62) |

??? note "Coverage notes"
    Salary model: paga base nazionale conglobata (Art. 172, 2022 stesura). Single TimeSeries per level, no separate contingenza or EDR.
    
    Unified classification covers CED, ICT, Professioni Digitali and STP workers (Art. 172 + Tabella A, one scale). No separate STP salary table exists in the 2022 stesura or 2025 renewal.
    
    Divisore convenzionale 173 h/month (Art. 171) and 26 d/month (Art. 170). Source: 2022 stesura fondoeasi.it.
    
    Mensilita supplementari: tredicesima (Art. 175) and quattordicesima (Art. 176). additional_months = 14.
    
    Indennita di funzione (Tabella A note, 2025 renewal): QDIR 287/296/306 EUR, Q 250/258/266 EUR per 14 mensilita. Tranche dates: 01/09/2025, 01/09/2026, 01/09/2027, distinct from base salary tranches.
    
    Apprenticeship (Art. 23-24, 2022 stesura, ccnlced.it allegato): under_classification. First half 2 levels below, second half 1 level below. Level 5 exception: stays at Level 6 throughout 24-month track. Destination L2 duration 36 months (studiocerbone.com: 240 h/36 months for 2° livello). Source ccnlced.it showed '6 months' for L2 — treated as parsing artifact; 36 months adopted from studiocerbone.com.
    
    Salary tranches: 01/09/2025 (source-confirmed, redigo.info and kitech.it), 01/06/2026 (source-confirmed, both sources agree), 01/03/2027 (redigo.info only, single-source), 01/01/2028 (redigo.info only, single-source).
    
    APPRENTICESHIP SCOPE (Art. 22, stesura 9 March 2022, p. 40): 'L'apprendistato professionalizzante è ammesso [...] per tutte le qualifiche e mansioni comprese nei livelli 2°, 3°S, 3°, 4° e 5°': the tracks cover exactly these destinations; levels 1, Q and QDIR take no apprentice. Level 6 is a pay level of the level 5 apprentices, not a destination.
    
    SCATTI (Art. 166, stesura 9 March 2022, p. 106): abrogated from 1 January 2019, they keep maturing for the staff in service on 31 December 2018: five biennial increments from the hire date, QDIR 52, Q 47, 1° 44, 2° 40, 3°S 36, 3° 33, 4° 30, 5° 27, 6° 24 EUR (parameters.seniority_increments.hired_until).
    
    PERMITS (Art. 119, stesura 9 March 2022, p. 86): 32 hours for the abolished holidays and 56 of ROL, 72 in the firms with more than 15 employees (authentic interpretation: 88 and 104 hours in all); for the workers hired after 9 March 2022 the ROL are 50% after two years and 100% after four (the norma transitoria keeps 104 hours for the staff in service before); a twelfth per whole month of service; not taken within the year paid with the retribuzione di fatto at the deadline or taken by 30 June of the next year, as the employer states (EmployerProfile.permit_carryover).
    
    LEAVE AT TERMINATION (Artt. 134, 170, 171): ferie in twelfths per month of service (the text gives no rule for a month in part), each day paid at the monthly pay over 26; the permit hours left at the hourly quota (1/173).
    
    HOLIDAY ON A SUNDAY (Art. 116 (Festivita), p. 85): a listed holiday falling on a Sunday pays a further daily quota (1/26 of the monthly pay); 4 November, celebrated on the first Sunday of November, takes the same treatment.
    
    OVERTIME AND ORDINARY PREMIUMS (stesura 9 March 2022): overtime 15% from the 41st to the 48th weekly hour, 20% beyond, 30% on holidays, 50% at night (24-6), not cumulative (Art. 104); holiday work as holiday overtime (Art. 117); rest-day work the premium of 30% alone (Art. 118); ordinary night work is forbidden outside the shift CED of Title XI (Art. 106). The bands previously had 30% for weekday overtime and no tier beyond the 48th hour.
    
    FUNDS (stesura 9 March 2022): EBCE (art. 221) 8 EUR by the employer and 3 by the worker a month for 14 months, every employee, in full for part time, else an element of 26 EUR for 14 months in the TFR base, not reproportioned; EASI (artt. 266-268) 15 + 2 EUR a month for the permanent workers, the fixed terms of more than 12 months and the apprentices, else an element of 36 EUR for 14 months in the TFR base; pension fund Il Mio Domani (art. 269) 1,55% by the employer and 0,55% by the enrolled worker of the TFR base.
    
    TERMINATION NOTICE: arts. 188 and 193, calendar days by level group and service from the 1st or the 16th; art. 194 adds days to a resignation after the training the employer gave in the 36 months before it (EmploymentPeriod.training_hours: 0 for none, unstated asks it). 'A partire dal 5° anno' of art. 194 is read as beyond five years; the Quadri and level 6, not named in art. 194, gain nothing.
    

## Raw data

The contract file this page is generated from: [`agreement/ced-assoced.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/ced-assoced.json).

## Usage example

```python
--8<-- "docs/examples/agreement/ced-assoced/example.py"
```
