# CCNL Acconciatura ed Estetica — Confartigianato/CNA

| | |
|---|---|
| **CNEL code** | `H515` |
| **Sector** | acconciatura ed estetica |
| **Family** | `servizi-persona` |
| **Tax sector** | `artigianato` |
| **Last renewal** | 2024-05-20 |
| **Workers (est.)** | ~95k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Confartigianato Benessere-Acconciatori
    - CNA Unione Benessere e Sanità
    - Casartigiani
    - CLAAI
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

0 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 50 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-05-20 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2026-10-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 20 values read identically by both readings and equal to the file. |
| 2026-11-08 | claude-opus-5-5 (ai) | FSBA ordinary contribution, art. 3 of the 2024 regulation, read on the text layer (analysis by a separate model session). | corrected | Added parameters.solidarity_fund FSBA: 0.45%+0.15% up to 15 employees, 0.75%+0.25% above, on the INPS base, fixed terms included. |
| 2026-11-14 | claude-opus-5-5 (ai) | INPS circ. 140/2012 par. 3.3 on the apprentice contribution, against the research of a separate model session. | confirmed | The cuneo reductions (0.91) do not apply to apprentices: the artigianato apprentice rates of the bundle are confirmed. |
| 2026-11-15 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text. | confirmed | work_rules.sunday_holidays: 01-01, 01-06, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, patron; divisor 26 |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:rest_day], bands[3:sunday], none.shift_work. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: travel.<br>Left out: bands[0:night]: quote skipped; bands[1:holiday]: quote skipped; bands[2:rest_day]: quote skipped; bands[3:sunday]: quote skipped; none.shift_work: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (prospetto apprendistato professionalizzante, PDF p. 1): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant RESPONSABILE_TECNICO = false: La tabella percentualizza la retribuzione tabellare, non l’indennità separata di responsabile tecnico; quest’ultima richiede designazione e qualifica.<br>Clause: mesi          %        retribuzione tabellare            tot.mese          %      retrib. tabellare            mensile |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[2:rest_day]: the bundle already has a rest_day band; bands[3:sunday]: the bundle already has a sunday band; travel: kind none applied by hand; none.shift_work: skipped.<br>Night band U_NIGHT_0: hours_paid_apart set to false. Art. 14 (PDF p. 22) fixes 40 weekly hours and the hourly pay as the monthly pay divided by 173, so an ordinary night hour is already in the monthly pay; art. 16 (PDF p. 23) adds 35%, not a second hourly pay. |
| 2026-12-05 | claude-opus-5-5 (ai) | The INPS rates of the artigianato employees against the INPS tables of 2007 and 2013 and circ. 70/2023. | corrected | The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 38 notice, verbale integrativo of 21 May 2024, PDF p. 3. | confirmed | Read on the OCR of the page: 20 working days for levels 1-3, 15 for level 4, from any day of the month, for a dismissal or a resignation. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 16, PDF p. 23 (page image). | corrected | Overtime on a Sunday with the rest on another day took the 25%: the Sunday is festivo, 50%.<br>Night overtime on a holiday had no rate and was refused: 50%.<br>25% and 50% match the text; they were cited to a secondary table. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 13: the category each level admits, on the page images of the agreement of 20 May 2024 (pp. 10-13, 15 and 16) and of the CCNL of 2011 (pp. 18-19). | corrected | Level 1 was reserved to the impiegati and levels 2 and 3 to the operai: a hairdresser of level 1 stated as operaio and a receptionist of level 2 stated as impiegato were refused, and an unstated category was taken for the one of the level.<br>The allowance of the Responsabile Tecnico was also at level 2 and ran from 1 February 2023: art. 13 has it at level 1 alone, from the signing of 20 May 2024. |
| 2026-12-25 | claude-opus-5-6 (ai) | The clauses that change a pay: arts. 9, 9 bis, 14, 17, 19, 25 point 7, 28, 31, 33, 37 and 61 bis, on the CCNL of 3 October 2011 and the renewals of 8 September 2014, 10 October 2022 and 20 May 2024, with the accordo interconfederale of 17 December 2021. The renewal of 2014 had not been read whole before. | corrected | The renewal of 8 September 2014 rewrites arts. 17, 19, 25 and 31 and was in no list of the texts in force: the supplementary hours of a part time have 20%, and the kind was refused.<br>Missing and not signalled: the 10% of the cashier (art. 37), the two funds and the E.A.R. of a firm outside them (30 and 25 a month on 13 months), the net cap of the apprentice at the pay of the qualified worker.<br>The tracks did not say how long the training lasts (2024, p. 4: 5 years, 4 and a half with a diploma, 18 months, 3 years for the impiegati): a clerk kept on at level 2 stayed at 85% of the minimo.<br>Missing and refused or blocked: the injury at 100% of the net, the 16 and the 32 hours of permits, the accrual and the settlement of the ferie, the 10% of the flexible weeks, the two months at 30% of the violence leave.<br>A day of absence was a 26th of the month from a web table: art. 14 pays the hour at 1/173, so a day of the week on five days is 8 hours. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, read on the pages alone in four groups (funds, hours, absences, apprentices), with questions that did not give our amounts. | flagged | Confirmed, on 1,495.25 a month: the hour at 1/173, eight unpaid hours 69.14, ten hours of overtime 108.04, four supplementary hours 41.49, the 10% of eight flexible hours 6.91, the 16 and the 32 hours of permits (25.36 on six days), the ferie of 20, 22, 24 and 26 days.<br>Confirmed: the cashier 155.27 on the minimo alone; the waiting days whole from the first day only past eight days of sickness; the injury at 100% of the net; the two added months of the violence leave 441.60 each, with no 13th and no ferie; the lengths of the training, 5 years, 4 and a half, 18 months and 3 years; the net cap of the apprentice, 1,419.63.<br>OPEN, art. 9 bis (2022, p. 3): the clause of SAN.ARTI. does not say that its 25.00 enter the other institutes, nor that they follow the hours of a part-timer or the percentage of an apprentice. The reader finds better grounded a sum apart, whole. The file gives it the effects of the element of art. 9 point 4, which has the same name, and the proportion of the pay (D.Lgs. 81/2015 art. 7 c. 2): 12.50 at half time.<br>OPEN: a day of absence. Art. 14 gives the hour alone; the reader finds eight hours at 1/173 better grounded than 1/26, as the file does. Half a month of the violence leave would be 220.80 for the reader; the file counts its days at the daily quota.<br>OPEN: eight hours worked on a weekday holiday, 1.35 beside the monthly pay for the reader; the part of a starter in the 32 hours of compensatory rest, whose twelfths the text does not state.<br>Read again after the report: its 12.65 for the bilateral fund is an error of the text layer. The page image of the agreement of 17 December 2021 has 11.65, as the file. |
| 2026-12-25 | claude-opus-5-6 (ai) | The clauses left after the ones that change a pay: arts. 12, 18, 19 lett. b, 20, 25 points 13 and 14, 30, 31, 32, 39, 42, 44, 54 and 67, on the same four texts. | corrected | Missing, with a notice of a clause not modelled: the maternity and the parental leave at the INPS indemnity alone, the marriage leave with the seven days INPS owes to the operai, the recall to arms.<br>Missing and refused: the overtime put in the bank of hours, the hours of a part time moved or added under an elastic clause (10% and 15%), the notice at the end of an apprenticeship.<br>Missing and not signalled: the twelve months more of comporto of a serious illness, the comporto of a vertical part time, the cap of the fine at three hours, the 150 hours of study, the 1% a side of Fon.Te. |
| 2026-12-25 | claude-opus-5-6 (ai) | Every article of the four signed texts, against the file and its census: the clauses with no rule, the records with no verified source, the notes. | corrected | Art. 40 of 2014 has the firm top up the share of the thirteenth INPS pays in the compulsory leave: 20% of those months, where the file paid them whole.<br>Missing: the training lengthened by suspensions of sixty days in all, the leaves out of the seniority (rehabilitation, training, personal reasons), and the days of tuberculosis out of the comporto.<br>Seniority, classification, thirteenth, sickness, Sunday holidays and hourly parental leave, overtime and the premiums rested on a summary, an unsigned copy or an earlier renewal: each now cites the signed page. No amount changes.<br>The notes quoted web pages of third parties for the pay and the percentages: rewritten on the signed texts.<br>One illness was held to 365 days, below the 639 and 730 of a serious illness: a worker with cancer was reported past the comporto from the second year. |
| 2026-12-25 | claude-opus-5-6 (ai) | Art. 19 lett. b) and c) of the renewal of 8 September 2014 (pp. 4-5): the premium of the hours an elastic clause adds, after the blind reading. | corrected | The hours added take the 20% of the supplementary work, with either notice, and no more the 10% and 15% that lett. b) prints for the hours moved: ten hours at level 3 with three increments are 103.72 and not 95.07 or 99.40. |
| 2026-12-25 | gpt-6-sol (ai) | Every clause that moves money, in seven blind packets (pay, months, days, leave, notice and apprentices, two of open choices), read on the text and the image crops of the pages alone, without our values nor our readings; the pages with names, addresses or signatures were left out or cut. The INPS rates of the apprentices were read by the same model on 24 December 2026 for another artisan CCNL, on circ. 108/2018 and 140/2012. The answers were compared with the file by claude-opus-5-6. | flagged | MATCH: the minimi of the four levels from February 2023 to October 2026 and the part of the renewal of 2024 in them (163.00 at level 3 in January 2026); the increments of 9.30, 8.26, 7.75 and 7.23; the 100 euro of the technical manager at level 1; the cashier at 10% of the minimo; the two elements of 30 and 25 euro as two obligations; the percentages and the lengths of the four apprentice tracks; the notice of 20 and 15 working days; the fine of three hours; the 150 hours of study; Fon.Te. at 14.72; FSBA at 0.15% and 0.45%, 0.25% and 0.75%; the INPS rates of the apprentices.<br>MATCH: the twelfths of the thirteenth past 15 days (1,246.04 for a hire on 16 March, 1,121.44 on the 17th); a holiday on a Sunday at 57.51; the marriage leave; the sickness and its comporto; the injury at 100% of the net from the first day; the 16 hours of permits, the 32 and 25.36 of rest; the bank at ten hours for eight; the 10% of the flexible weeks; the 20% of the supplementary hours, the 10% and 15%, 3% and 4% of the hours moved in a part time; the 441.60 a month of the violence leave.<br>MATCH on the readings, 1,495.25 a month: a day of absence is eight hours at 1/173, 69.14, better grounded than 1/26, 57.51 (two packets, medium); the firm owes 1,010.17 of a thirteenth of 1,515.25 after five months of maternity, the whole twelfths worked and 20% of the others (high); the five days of the father leave 75.75 less than the month (medium in one packet, open in two, which had no INPS day); twenty days of ferie left are 1,382.89 (high); the element of SAN.ARTI. at 25 euro, 12.50 at half time.<br>CORRECTED after the reading: ten hours ADDED to a part time by an elastic clause were paid with the 10% or 15% of lett. b), 95.07 or 99.40, a premium the clause prints for the hours moved. One packet gives 103.72, the 20% of the supplementary work (medium), another 86.43, no premium (medium). The text does not settle it, and the file now pays 103.72, the reading for the worker.<br>THE READER LEANS THE OTHER WAY, for the worker. (1) 4 October 2026, a Sunday: 57.51 due by L. 260/1949 art. 5 (medium, two packets); the file pays nothing, since art. 28 point 4 names 'quelle di cui al punto 3', a closed list. (2) The four rests of who is hired in the year: all four in one packet (medium), open in another; the file counts twelfths, two for a hire on 1 July, 138.29 less. (3) The element of SAN.ARTI. in the TFR: art. 9 bis does not take it out (low); the file does, as art. 9 point 4 for the element of the same name: 24.07 a year.<br>THE READER LEANS THE OTHER WAY, against the worker; the file keeps the reading for the worker. (1) Three days of cures of a disability: 0.00, the waiting days of the sickness (medium); the file 207.43. (2) Four hours of overtime at night alone, or on a holiday alone: 46.67 at 35% in one packet (low), 51.86 at 50% in another (medium); the file 51.86. (3) Eight ordinary hours on a holiday: 24.20, the premium alone (medium); the file 93.34, the hours again, which L. 260/1949 art. 5 owes to who has a fixed pay. (4) The ferie of who is hired on 14 January: the months run from the day of hire (medium) or are calendar months served whole (low); the file counts January, 1.67 days. (5) The hours of a bank whose agreement is silent on the premium: eight hours and 17.29 (medium); the file ten hours.<br>THE READER LEANS THE OTHER WAY, with no side: the comporto of a vertical part time by the calendar year (high); the file counts the 365 days that end on the day, its reading of 'anno solare' in every CCNL. A day of a part time of three days a week: eight hours at the hour of the full time, 69.14 (medium); the engine divides the reduced pay, less taken off.<br>OPEN for the reader and declared in the file: the months of the violence leave run on from the first day, with no accrual (low); the special illnesses and the tuberculosis out of the common comporto (medium); the seniority in an unpaid personal leave; the day the sum of the hours of one date stops at; the indemnity of a notice not worked, 1,495.25 or 1,380.23 on 260 days a year, 1,472.59 in the file for the notice of 31 March 2026, on the working days of the period. Not asked to the reader: the INPS minimum on the months of the violence leave, 142.64 withheld of 441.60.<br>The payslip of March 2026 at level 3 was computed by another payroll program from its own table: base salary, gross and TFR are the same to the cent, the other differences are in the validation packet.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 23 to 22, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes). With them go 2 of the 9 ids of rechecks, whose list the entry no longer covers: 2026-11-14-ai-artigianato-apprentice-inps, 2026-12-25-ai-acconciatura-whole-text. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: accbl (4 packets, 21 questions; blind); accbl2 (7 packets, 70 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. Added at 11:46: a blind reading of the points that were left out (packet leftovers-9, one question each). | corrected | parameters.health_funds, EBNA: the reader gave 12.65 a month, the file has 11.65: read again on the image, 11.65 is printed. No money moves.<br>The second model contradicts these notes; read again on the page, the file is right: note 1: the reader had single pages, not the whole texts; whether each was read whole is no fact of the pages; note 5: the note says the old tables are not in the file; the reader took it as not on the pages.<br>Names of earlier entries that the file no longer has, listed here under the current one: parameters.renewals (was renewals).<br>INPS RATES, read blind: the tables of 2007 (circ. 136/2007, p. 14) and of 2014 (circ. 194/2014, Tabella 4.1) give the same figures: worker 9.19, employer 26.93 for an operaio and 24.71 for an impiegato; Fondo di garanzia 0.20 (circ. 70/2023). The second model finds no table of the sector after 2014: the continuity to 2026 is our decision, not on a page. The words of the note were corrected, no value changed. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1` | Level 1 — technical director / senior supervisor | € 1,722.76 | 2026-10-01 |
| `2` | Level 2 — specialist worker / technical supervisor | € 1,573.78 | 2026-10-01 |
| `3` | Level 3 — qualified worker (hairdresser/beautician) | € 1,492.00 | 2026-10-01 |
| `4` | Level 4 — auxiliary worker / entry-level apprentice | € 1,406.73 | 2026-10-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `4` | € 7.23 |
| `3` | € 7.75 |
| `2` | € 8.26 |
| `1` | € 9.30 |

## Apprenticeship

**gruppo_1** (type: `percentage`)  
Destination levels: `3`  
percentage: 1.00

**gruppo_1_ridotto** (type: `percentage`)  
Destination levels: `3`  
percentage: 1.00

**gruppo_2** (type: `percentage`)  
Destination levels: `3`  
percentage: 1.00

**gruppo_3** (type: `percentage`)  
Destination levels: `2`  
percentage: 0.85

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
| Ipotesi di accordo per il rinnovo del CCNL Area Acconciatura ed Estetica, 20 maggio 2024 (scansione firmata) | associazione | 2024-05-20 | [↗](https://confartigianatomarcatrevigiana.it/wp-content/uploads/2024/05/CCNL-AREA-BENESSERE-22.5.2024-NR.9-H515.pdf) |
| Accordo di rinnovo del CCNL Acconciatura ed Estetica, 10 ottobre 2022, con le tabelle del 14 ottobre (scansione firmata) | associazione | 2022-10-10 | [↗](https://confartigianatomarcatrevigiana.it/wp-content/uploads/2022/10/CCNL-ACCONCIATURA-CON-TABELLE-10.10.2022.pdf) |
| Accordo di rinnovo del CCNL Acconciatura ed Estetica, 8 settembre 2014 (scansione firmata, copia CNA) | associazione | 2014-09-08 | [↗](https://www.cna.it/wp-content/uploads/2021/01/Accordo-di-rinnovo-CCNL-Acconciatura-ed-Estetica-8-settembre-2014.pdf) |
| CCNL per i dipendenti dalle imprese di acconciatura, estetica, tricologia non curativa, tatuaggio, piercing e centri benessere, 3 ottobre 2011, stesura del 7 maggio 2012 (copia UILTuCS) | associazione | 2011-10-03 | [↗](https://uiltucsemiliaromagna.it/wp-content/uploads/2019/11/CCNL-Acconciatura-ed-estetica-2010.pdf) |
| Accordo interconfederale artigianato sulla bilateralità, 17 dicembre 2021 (scansione firmata, copia CNA) | associazione | 2021-12-17 | [↗](https://www.cna.it/wp-content/uploads/2022/02/Accordo-interconfederale-Bilateralita-17-dicembre-2021.pdf) |

??? note "Coverage notes"
    SCOPE: the hairdressers, beauty centres, tricologia, tattoo and piercing firms, wellness centres and pet groomers whose associations are Confartigianato, CNA, Casartigiani and CLAAI (art. 1; art. 13 of 2024, pp. 10-16).
    
    TEXTS: the CCNL of 3 October 2011 (stesura of 7 May 2012), the renewals of 8 September 2014 (arts. 2, 12, 17, 19, 22, 25, 31 and 40), 10 October 2022 (arts. 2, 9, 9 bis, 11, 13, 22, 25, 32, 44, 46, 59 and 61) and 20 May 2024 (arts. 2, 13, 22, 25, 38 and 61 bis), each read whole on the signed copy, with the accordo interconfederale of 17 December 2021 on the bilateral fund and the verbale of 21 May 2024 on the notice. Each renewal names the one before.
    
    SALARY: one conglobated tabellare, without contingenza nor EDR. The renewal of 20 May 2024 raises level 3 by 183.00: 70.00 in May 2024, 50.00 in January 2025, 43.00 in January 2026, 20.00 in October 2026 (tables, pp. 17 and 20-21). Before it, the last tranche of the renewal of 2022, from February 2023: 1,511.46, 1,380.74, 1,309.00 and 1,234.19. The contract ends on 31 December 2026 and goes on until the next renewal (art. 2). The lump sum of 80 euro of 2024 (p. 17) was paid in June and July 2024: a run of those months does not hold it.
    
    HOURLY DIVISOR: 173 (art. 14 of 2011, p. 22), for 40 hours a week.
    
    ADDITIONAL MONTHS: thirteen. The firm may pay the twelfths of the thirteenth by the month with the consent of the worker (art. 40 of 2014, p. 15): the run pays it once, for the same sum in the year.
    
    APPRENTICES (art. 25 of 2024, pp. 3-9): the percentages of the four tables from 1 October 2024, for the contracts in force too (p. 6); level 3 is the destination of several tracks, so state Apprentice.track. The training ends at the months of the group, moved by the suspensions of ten days or more that reach sixty together (Apprentice.suspension_days; empty for none, asked only when the months are over). State Apprentice.training_ends_on for the months served with another firm and for the three years at most of a small or medium firm that is not artisan. The tables before October 2024 (renewal of 2022, p. 9) had the first year at 65% and the first half-year of the second group at 63%: they are not in the file.
    
    PAID LEAVES WITHOUT AN EVENT: three working days for the serious illness of a relative (art. 48), three for a bereavement or a calamity (art. 49), the day of a gift of blood (art. 51), the days of exam (art. 55), twenty hours a year of professional training (art. 58), the hours of the union officers (art. 8: two for each employee, eight a year at least, none in a firm with one qualified employee): all 'retribuiti', so the month stays whole and the caller states nothing. The run does not check their number.
    
    RESPONSABILE TECNICO: at least 100 EUR a month for 13 months to a worker of level 1 with that role (role 'responsabile_tecnico'), from 20 May 2024; a higher amount agreed is an individual element.
    
    INPS: reuses 2026-artigianato.json (ARTIGIANATO sector).
    
    APPRENTICE INPS RATES (artigianato): 10% of L. 296/2006 art. 1 c. 773 plus the 1.61% NASpI and integrativo, 11.61% for the employer (3.11% and 4.61% in the first two years of a firm up to 9 employees) and 5.84% for the worker. The 0.91 reduction of the artisan employers does not apply to apprentices: 'sul contributo per gli apprendisti non trovano applicazione le riduzioni del cuneo contributivo di cui alle leggi n. 388/2000 e n. 266/2005' (INPS circ. 140/2012 par. 3.3, https://servizi2.inps.it/servizi/Bussola/VisualizzaDoc.aspx?sVirtualURL=/Circolari/Circolare%20numero%20140%20del%2014-12-2012.htm, sha256 67d04317e66825fdb2cf6aa0b3106e644d76461e3e6ec17cd456b307948701a7). The wage-integration contribution of the sector is the FSBA, paid outside INPS (F24, code EBNA), not part of the INPS employer rate.
    
    INPS RATES: the employer and worker rates of the artigianato come from the INPS tables of 2007 (circ. 136/2007, allegato 2) and 2014 (circ. 194/2014, allegato 1, Tabella 4.1), with the Fondo di garanzia TFR at the 0.20% of circ. 70/2023. No INPS table of the sector later than 2014 was found: that the same rates hold in 2026 is a maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). The contributions of every run rest on them.
    

## Raw data

The contract file this page is generated from: [`agreement/acconciatura-estetica-confartigianato.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/acconciatura-estetica-confartigianato.json).

## Usage example

```python
--8<-- "docs/examples/agreement/acconciatura-estetica-confartigianato/example.py"
```
