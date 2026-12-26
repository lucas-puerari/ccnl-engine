# CCNL Industria Turistica (Federturismo Confindustria)

| | |
|---|---|
| **CNEL code** | `H05B` |
| **Sector** | turismo: alberghi, campeggi e villaggi, imprese di viaggi, parchi, porti, stabilimenti balneari, intrattenimento, pubblici esercizi |
| **Family** | `turismo` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-12-21 |
| **Workers (est.)** | ~40k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Federturismo Confindustria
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

2 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 71 verified / 5 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-12-21 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2027-04-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The paga base nazionale conglobata (art. 110) of the nine levels against the Federturismo circular of 16 January 2025 that prints the tables agreed in the renewal of 21 December 2024. | corrected | Federturismo Confindustria, a signatory, prints in its circular of 16 January 2025 the paga base nazionale conglobata of art. 110 'condivise' by the parties for 01/01/2025, 01/06/2025, 01/05/2026 and 01/04/2027 (PDF pp. 1-2, rows A1-D1 on p. 1, D2 on p. 2): the 36 minimi of the file are checked against the general table, not the separate tables of the imprese di viaggi e turismo e congressi (different tranches) or the aziende alberghiere minori (art. 178).<br>The file's values were derived parametrically from A1 and D2 (an aggregator); 11 of them differ by one cent from the printed table and are corrected.<br>The ruleset names this source, published by Federturismo Confindustria, a signatory: source_type contracting_party.<br>Corrected to the printed table: A2 2025-01-01: 2164.27 -> 2164.26; A2 2027-04-01: 2315.87 -> 2315.88; B1 2025-01-01: 2016.87 -> 2016.88; B1 2027-04-01: 2158.18 -> 2158.17; C1 2025-06-01: 1771.22 -> 1771.21; C1 2027-04-01: 1861.27 -> 1861.28; C3 2025-01-01: 1540.03 -> 1540.02; C3 2025-06-01: 1568.17 -> 1568.16; C3 2027-04-01: 1647.90 -> 1647.91; D1 2025-01-01: 1481.04 -> 1481.05; D1 2027-04-01: 1584.79 -> 1584.80. |
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: artt. 40 and 106 of the testo definitivo of 14 November 2016 (pp. 56, 88). | corrected | The apprentice's retribuzione is 'quella minima contrattualmente prevista' for his level, apart from the scatti of art. 106: none during the apprenticeship. |
| 2026-11-10 | claude-opus-5-5 (ai) | Grandfathered seniority prize in Art. 182 and hotel awards in Annex 9 of the cached agreement; current-renewal status remains unconfirmed. | corrected | Art. 182 (PDF p. 160) preserves rights of workers in service on 31 May 1986. Annex 9 (PDF p. 316) lists one-off hotel milestones and departure fractions after year 10. A continuously employed 2026 worker has passed year 30; accrued rights and settlement require worker-specific facts. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 40 and 40 bis of the CCNL of 14 November 2016, apprentice classification and pay. | confirmed | Read Artt. 40 and 40 bis in the text PDF (pp. 55-57): classification up to two levels below the destination, chosen by the individual contract, paid at the minimum of that level; destinations B2-D1. Replaced the 100% passthrough over all levels with three named tracks (2, 1, 0 below) and closed apprenticeship_under_classification. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: quote quote_not_in_file; bands[2:sunday]: quote skipped; bands[3:holiday]: quote quote_not_in_file; bands[4:holiday]: more holiday bands the engine cannot tell apart; none.shift_work: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-28 | claude-opus-5-5 (ai) | Artt. 85, 106, 116-117, 174, 176, 182, 194, 196, 237, 263, 265, 337, 339, the porti catch-all and Allegato 9 of the testo definitivo of 14 November 2016 (text layer) by sha256; the renewal of 21 December 2024 (scanned, OCR) for what it amends. | corrected | Added the night and holiday supplement bands of each comparto by EmployerProfile.subsector, the Sunday allowance of art. 85 and the trasferta of the imprese di viaggi (art. 196, habitual travel 10% in every case).<br>Shift work: the CCNL organises shifts and pays no allowance (none_in_ccnl).<br>additional_months 14 sourced on artt. 116-117; the renewal replaces only their last comma.<br>Premio di anzianità (art. 182, Allegato 9): still in force for the cohort in service on 31 May 1986; left open for the input of a one-off termination sum. |
| 2026-12-13 | claude-opus-5-5 (ai) | The notice of arts. 137-140 and 331, proposed by a separate model from the CCNL of 14 November 2016 and checked against it and the renewal of 21 December 2024. | corrected | Art. 138 (PDF pp. 103-104) read; the 2024 renewal (OCR of all 38 pages) amends no notice term. Encoded: 15 bands over the levels; art. 331 recorded as an outside_input limitation. |
| 2026-12-13 | claude-opus-5-5 (ai) | Art. 331, the notice of the seasonal businesses. | corrected | PDF p. 202: fifteen days for the permanent staff of the Aziende Stagionali; encoded as seasonal_bands selected by the employer option seasonal_business, default ordinary. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday or on the weekly rest day: Art. 86 - Festività nazionali ed infrasettimanali; Art. 87 - Festività soppressa; Art. 108 - Determinazione della retribuzione giornaliera, PDF p. 108-109, 121. | corrected | Art. 86 (PDF pp. 104-105) and art. 108 (PDF p. 117): the list of the festività holds the 'Patrono della Città', and 'a tutto il personale assente nelle giornate di festività, per riposo settimanale' a day of pay is owed: the weekly rest day, whatever day it is, over 26. |
| 2026-12-23 | claude-opus-5-6 (ai) | The overtime bands: arts. 175-176 (PDF pp. 158-159), 193 (p. 173), 236-237 (p. 201), 264-265 (p. 225) and 338-339 (pp. 254-255) of the text of 14 November 2016. | corrected | The four bands cited a table of a secondary site, without an article: arts. 175 and 176 confirm 30% and 60%.<br>Overtime on a festività was paid 30% by day and 60% at night: 50% and 80%, by maintainer decision of 2026-12-23.<br>The travel agencies took the general bands: art. 193 gives them 40% on a holiday and 50% at night, which do not add up. |
| 2026-12-23 | claude-opus-5-6 (ai) | Sickness, work injury and maternity of every section, the holidays in them, the daily pay and the hours of the beaches, read on the definitive text of 14 November 2016 (text layer, PDF pp. 104-106, 117-118, 127-130, 133, 160-162, 180-181, 187, 193, 200, 203-204, 213-214, 232-233, 256-258) and on the renewal of 21 December 2024 (scan, pp. 24-37). The agreement of 25 June 2019 was not found: see the coverage note. | corrected | The file paid every sickness 100% for 180 days on a commercial site with no page. Arts. 183, 212, 220, 242, 248, 288 and 346 give six treatments, all lower.<br>The renewal amends the text of 14 November 2016 by name, keeps it in force and does not touch those articles.<br>Arts. 243, 249 and 289 top the INAIL indemnity up to 100% from the day of the injury: the file had no rule.<br>The renewal owes 100% of the net pay for five months of maternity: the file had no rule.<br>Art. 234: the non clerical staff of the beaches works 44 hours, so its hour is over 190. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the page images alone (text of 14 November 2016, PDF pp. 29-30, 104-106, 117-118, 127-131, 133 and the articles of titles X to XVII on sickness and injury; renewal, pp. 33-34 and 37): the sickness of the eight sections, the holidays in a sickness and in an injury, the injury, the maternity and the hours of the beaches. The model was not given the values of this file; its answers were then checked on the pages. | confirmed | No value moved. The model read 70% on days 4 to 20 for the hotels and the campsites: the page images of pp. 161 and 257 say 'settantacinque per cento'.<br>It reached alone the whole carenza in the injury of the three special parts, the 0 of the travel and entertainment firms when INPS denies, and the maternity at 100% net for five months.<br>The readings it left open are declared in the notes with their amounts. |
| 2026-12-23 | claude-opus-5-6 (ai) | Pay tables of the travel firms, small agencies, small hotels and small campsites, every level and date, and the increments of the travel firms: circular of 16 January 2025 (text layer, and the image of p. 3), renewal of 21 December 2024 (image of p. 37), text of 2016 (PDF pp. 121-122, 159-160, 176-177, 255). | corrected | The travel firms were paid the general table, whose increases come earlier: at C2 from 15 to 70 EUR a month too much until November 2027.<br>The small agencies, small hotels and small campsites had no table: they were paid the full one.<br>The increments of the travel firms differ from the general ones at B1, B2, C2 and D2. |
| 2026-12-24 | claude-opus-5-6 (ai) | The sickness of the small travel agencies: arts. 203 and 212 of the CCNL of 14 November 2016, PDF pp. 176 and 180. | corrected | The code agenzie_viaggio_minori had no sickness of its own and took the rule of the hotels, whose top-up is on the net pay. It is a travel firm: art. 212 tops up the gross. Level C2 operaio, sick from 2 to 31 March 2026, top-up from day 4: 143.86 before, 248.52 now. |
| 2026-12-24 | claude-opus-5-6 (ai) | Every article of the text of 14 November 2016 (pp. 35-350, text layer; the tables that are images read by eye), of the renewal of 21 December 2024 (scan, OCR checked on the page images) and of the circulars of 16 and 28 January 2025, against the file. | corrected | Entertainment firms were paid the general table: art. 246 (p. 211) has its own, 124.97 euro a month higher at C2.<br>Pubblici esercizi and beaches of the third and fourth category were paid the full table: arts. 240 and 270 lower it by 2.58 to 5.68 euro.<br>4 November worked was paid with the holiday rise: art. 87 (p. 105) pays the hours 'senza alcuna maggiorazione'.<br>4 October was paid in sickness and in injury: the list of art. 86 (p. 104) is closed and does not hold it.<br>Every seasonal employer was given the fifteen days of notice of art. 158 and art. 331, which are of the hotels and of the open-air firms.<br>An apprentice past the 36th month matured no increment: 'a tutto il personale' (art. 114, p. 121) and art. 43 (p. 77) give it to him. It replaces the reading of 2026-11-06.<br>The function allowance of art. 103 (p. 115) was paid on top of the individual elements that absorb it.<br>Added: una tantum, extra staff, funds, guarantee element, seasonal supplement, permits, part-time premiums, cash allowance, commissions, service percentage, fixed-term end, gender-violence leave, fines, union dues, board prices.<br>Permits matured in the absences without pay: art. 71 (p. 98) excludes them, the maternity, paternity and parental leaves apart (renewal, p. 24).<br>Nothing told that a D2 of the hotels passes to D1 after 24 months (art. 154, p. 151): the run now gives a notice. |
| 2026-12-24 | claude-opus-5-6 (ai) | The measure of the paid permits in an absence without pay: art. 71, the two last paragraphs (text of 14 November 2016, PDF p. 98). | corrected | The absence was measured on the working days of the month, where the article counts a month worked in part in twenty-sixths: one day of April 2026 left 8.254 hours, now 8.333; five days left 6.603, now 7.000. A whole month still matures nothing, a parental leave the whole twelfth.<br>OPEN: the article does not say how the days of a week of five become twenty-sixths; the file takes one for each day absent, as in Turismo. |
| 2026-12-24 | claude-opus-5-6 (ai) | The 13th and the 14th in the periods without pay: Art. 116 c. 3 and art. 117 c. 5 (text of 14 November 2016, PDF pp. 123-124). | corrected | April 2026 without pay, level C2: 13th and 14th from 1,706.59 to 1,564.37; a strike day to 1,701.12; from the 1st to the 15th to 1,635.48. Before, the caller had to state the suspension, and then a day of February cost three twenty-sixths and one of July none.<br>Art. 88 (PDF p. 106): the ferie of a month worked in part mature in twenty-sixths. A day that suspends the accrual now takes 1/26 off the rateo, 2.0833 days of 2.1667; before it cost three twenty-sixths in February and nothing in July. The pages do not name the unpaid leave for the ferie: that it suspends them stays for the caller to state. |
| 2026-12-24 | gpt-6-sol (ai) | Hotel, arts. 116 and 117 (2016 text, PDF pp. 123-124), on the text of the pages with nine cases, without this file nor its answers. | flagged | Confirmed: eleven twelfths for a month without pay, in the 13th and in the 14th; 13/26 and 12/26 of April to the 15th and to the 16th; five twenty-sixths for a week, one for a day; for a day of February and one of July the reader prefers two twenty-sixths to the count of the days served; the words decide, not a choice of the parties.<br>OPEN: art. 117 c. 5 sends the quattordicesima to the second paragraph of art. 116, where the rule on the unpaid periods is the third; the reader finds a reference to the third plausible. The file reads it so.<br>OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay.<br>Ferie: the reader prefers the days served over 26, a day of February 1.9167 and a day of July 2.1667, and gives as its other reading the share of the days of the month, 2.0764 and 2.0864. OPEN: the file takes 1/26 for each day, 2.0833 in every month, as for the permits. The pages do not say whether an unpaid leave suspends the ferie. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading in seven packets of questions on the pay, the time, the absences, the ends, the funds, the apprentices and the special staff, without the data nor our answers, on text pages and printed tables of the CCNL of 2016, of the renewal of 21 December 2024 and of the two circulars of its amounts. | confirmed | 216 monthly amounts compared by a script, nine levels at four dates from January 2026 to December 2027, for hotels, small hotels, travel firms, small agencies, small campsites and the bars of the third and fourth category: none differs.<br>Confirmed: the increments of every level, in the hotels and in the travel firms, and their new sum after a passage; the una tantum of 225 and 225 and of 100, 110 and 110; the function allowance of 75 and 70 absorbed by the individual pay; the extra staff at 15.30 and 13.95 with four hours at least; the 13th, and the 14th at 70% for the percentualisti.<br>OPEN: 'mese intero quello con più di 15 giorni di attività lavorativa prestata' is for the reader of days worked. A hire of 14 October 2024 in a hotel has 225.00 in the file and 150.00 for it. The file counts the days in service, the more favourable reading.<br>OPEN: the table of the night venues stops at April 2013 and the text does not say how to bring it to date. For the reader no figure of today is established. The file adds every increase given since: C2 1,796.56 in March 2026, against 1,708.56 with those of 2024 alone.<br>OPEN: the beaches of the third and fourth category, by reference to a clause of 1999 that is not in the text. The file takes the sums of art. 270, 3.36 a month at C2.<br>Confirmed: the notice of every level and the fifteen days of the seasonal hotels, the seasonal supplement of 20%, 15% and 8%, the fines, the seniority award, the relocation of one month and of half a month, the leave for gender violence, the end of a fixed term by either side.<br>Confirmed: the divisors 26, 172, 190 and 192, the hours of each comparto, the permits of 104, 108, 116 and 128 hours, the holidays without 4 October, 4 November without a rise, Sunday at 10%, overtime at 30% and 60% and 30%, 50% and 60% in the travel firms, night work at 25%, holidays at 20% and 40%, the part time at 30% and 31.5%, the diarie of the travel firms.<br>Confirmed: EBIT at 0.20% and 0.20% and 0.60% if omitted, FONTUR at 10 and 2 euro, 13 and 2 from 2027, 16 if omitted and 15 at the first enrolment, Qu.A.S., Quadrifor, Marco Polo at 1.65% and 0.55%, the guarantee element of 186, 158, 140 and 112 euro, the union dues of 1%.<br>Confirmed: the apprentices, up to two levels below, 36 months and 30 at D1, 54 in the travel firms at C2; the sickness of the travel firms, small agencies included, at 100%, 75% and 100% of the gross pay and nothing when INPS refuses the event.<br>Confirmed: a D2 of the hotels passes to D1 after 24 months without an act of the employer (art. 154): hired on 1 May 2024, 1,539.69 from May 2026. The text says it for the hotels alone.<br>OPEN: overtime on a holiday. The reader finds no clause that adds the 20% of the holiday to the 30% and 60% and prefers no addition. The file pays 50% and 80%, decision of the maintainer for the tourism agreements: an hour at C2 in March 2026, 9.72, has a rise of 4.86 and not of 2.92.<br>OPEN: art. 271 denies the contingenza to the staff paid by percentage, art. 285 lists it in the pay of their institutes. The file takes the whole table: a 13th of 1,671.59 at C2, 1,146.95 without the 524.64 of the contingenza.<br>OPEN: silent for the reader, declared readings of the file: the overtime of parks and entertainment, whether the increment of an apprentice is that of the level he is paid at, the commissions in the ferie and in the overtime of the travel firms, the days of the notice (calendar or working) and the day it starts, the holiday of an absence paid by INPS.<br>Confirmed: the permits in an absence without pay, in twenty-sixths: five weekdays of April 2026 leave 7 hours of 8.67, a day without pay 8.33, the half month 4.33, the whole month none, the parental leave all of them. The reader calls these readings, since the clause does not say how a day of a week of five is counted.<br>The annex on the craft figures prints 42 months at C2 and the agreement 48: the engine sets no length, the caller states the programme.<br>OPEN: a holiday in the compulsory maternity. Art. 86 owes 'una indennità integrativa di quella a carico dell'INPS' and gives no amount. The file reaches a whole day of gross pay: on 2 June 2026, C2, 65.64 less the 53.09 of INPS, 12.55. Without a day of its own nothing is added, as the INPS indemnity of the month passes the net pay; paid on top of the INPS day it would be 65.64.<br>The maternity was asked twice. On 23 December, one question: what is owed, for how long, on which pay, what for a holiday in it. Answer: 100% of the net daily pay for five months, the INPS indemnity within it, and for a holiday a top-up to a whole day of pay, the reading of the file. On 24 December, one question more: also the 13th, the 14th, the ferie and the seasonal worker. Answer: they accrue whole, the 14th from 1 July 2024; for a holiday the clause gives no amount; for a seasonal worker INPS pays directly and the text does not say that the top-up changes.<br>The sickness of the eight sections, the injury, the holidays in both, 4 November and the hours of the beaches (40 and 44, divisors 172 and 190) are the other questions of 23 December (2026-12-23-gpt-industria-turistica-federturismo-sickness): no value moved.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 44 to 39, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes, levels.*.base_salary_by_subsector.agenzie_viaggio_minori, levels, parameters, work_rules). With them go 5 of the 12 ids of rechecks, whose list the entry no longer covers: 2026-11-10-ai-legacy-awards, 2026-11-28-ai-industria-turistica-federturismo-close, 2026-12-23-ai-industria-turistica-federturismo-sickness, 2026-12-23-ai-industria-turistica-federturismo-pay-tables, 2026-12-24-ai-industria-turistica-federturismo-whole-text. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 117 - Quattordicesima mensilità, p. 124 (text layer). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 124 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>Not settled by the page it was shown: the day of the pay the quattordicesima is computed on. |
| 2026-12-24 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | One hour of absence, until now refused without AbsenceEvent.hourly_rate, deducts 1/172: 10.70 at level C1 in April 2026. Eight hours of one date stop at the 1/26, 70.81, not 85.62.<br>Declared as our reading: no clause stops the hours of a date at the day; the other reading and its amount are in the note of the rule. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | confirmed | MATCH: the hour is the monthly pay over 172 for the 40-hour week (art. 109, pp. 117-118): on 1,720.00 it finds 10.00 for one hour, 30.00 for three and 80.00 for eight at the hourly quota.<br>MATCH: art. 108 names the deductions for unpaid absences for the 26th, 66.15, and art. 109 names no purpose for the hour.<br>DIFFERS, declared: it lists as possible the hour as an eighth of the 26th, 8.27 on 1,720.00, and says that no page prints it.<br>MATCH: no clause it read prices an unpaid absence of some hours, and none stops the hours of a date at the day or says which of the two amounts applies: both are declared in the file as our reading. |
| 2026-12-25 | claude-opus-5-6 (ai) | The sums a firm that omits the EBIT and the Fontur owes: art. 111 of the agreement of 21 December 2024 (p. 26). | corrected | The 0.60% and the 16.00 a month were paid as sums apart: the overtime, the notice and the sickness did not hold them. They are now pay of the month: at level C2 ten hours of daytime overtime are 1.21 more for the 16.00. The 13th and the 14th do not change. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed, art. 111 (p. 26): 'I predetti importi' are both, the 16.00 of the Fontur and the 0.60% of the EBIT: 132.55 and 132.10 for ten hours of overtime, the 13th and the 14th, the ferie, the notice, the sickness and the TFR; 4.00 and 12.00 of ratei at the end of March.<br>The 13th and the 14th hold the two sums by the words on every institute: the sums themselves are due 'per ciascun mese di calendario' and 'per ogni mese di mancata contribuzione', twelve a year. For the EBIT the reader leaves open fourteen, as the contribution is.<br>OPEN: the clause does not proportion the 16.00 to the hours of a part-timer, and the reader finds better grounded that they are whole. The run pays 8.00 at half time, as before this review. |
| 2026-12-25 | claude-opus-5-6 (ai) | The 16.00 of the Fontur for a part-timer: art. 111 of the agreement of 21 December 2024 (p. 26). | corrected | The note said that a part-timer has the 16.00 whole, while the run pays 8.00 at half time. The clause has no word on the part time, so the rule of the law holds, in proportion to the hours: the note is corrected, no amount changes. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, on the text of the pages with open questions, without this file nor its answers. | flagged | OPEN, art. 111 (2024, p. 26): the clause is silent on the part time. The reader finds the 16.00 better grounded whole, 'senza distinguere l'orario'; the engine follows the law, D.Lgs. 81/2015 art. 7 c. 2. At half time 8.00 in place of 16.00. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: federturismo (pay, time, funds, end, apprentices, rest) (8 packets, 75 questions; blind); federturismo sickness (3 packets, 23 questions; blind); federturismo pay tables (2 packets, 8 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. Added at 11:29: two more blind readings, on the hourly pay of the extra staff, the base of the TFR, the study hours, the day the notice starts and the guarantee element. | corrected | levels and parameters.renewals, entertainment firms, not settled: the table of 2013 was read and is the same; the later steps are derived. The other reading gives C2 1,708.56 a month against the 1,796.56 of the file, 88.00 less.<br>Readings that the second model contradicts and the file keeps, declared; open: note 15: declared reading: contingenza (524.64 at C2) in the institutes of the staff paid by percentage; art. 285 for, art. 271 against. The 70% of the 14th is in the file; note 17: hotel chains only: 8.64% of the compenso against 1/13.5 (7.41%). 8.64% is 1/13.5 x 14/12, the TFR of a plain hour with its 13th and 14th: on the plain hour the file (9.63%) is above it. If the compenso holds the 30% the clause gives 11.23% of the plain hour, 1.60 points more than the file.<br>The second model contradicts these notes; read again on the page, the file is right: note 3: the note speaks of the file, not of the contract.<br>Every note was read: a reading of ours counts as read when the second model had the clause and said whether its words allow it.<br>Cut on 26 December 2026, a note on our search and not on the contract: the agreement of 25 June 2019, named by the review of 23 December, was not found; the union that signed it and a bulletin describe it as a common notice to the Government on seasonal work, with no pay. No value depends on it.<br>Note 7, the seniority prize of the hotels: whether its ratei at the end of the job are in the INPS base, and whether they accrue past the thirtieth year, is on no page: open. The file puts them in both bases.<br>'parameters' and 'work_rules' are listed whole, as every part of them was read; the parts are listed too. The nine amounts of the entertainment firms in parameters.renewals are read and not settled, as said above.<br>work_rules.notice, not settled in one part: arts. 137 to 139 name no day from which the notice runs. The file starts it on the day after the act.<br>work_rules.supplement_tfr: art. 148 sends to L. 297/1982, so overtime and premiums enter the TFR base when they are not occasional; no threshold is on the pages. The same as the file.<br>parameters.una_tantum, declared reading: the second model prefers the days worked for a month of 'piu di 15 giorni di attivita lavorativa prestata'; the file counts the days in service, in favour of the worker: hired on 14 October 2024, 225.00 against 150.00 once.<br>parameters.employer_funds: the shares of the joining fee, 11.88 and 3.62, make 15.50 where the text prints 15.49. work_rules.absence_fine_cap: whether the 10% for an absence of up to five days takes in the first three is not settled; the file takes 5% up to three. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A1` | Livello A1 | € 2,500.91 | 2027-04-01 |
| `A2` | Livello A2 | € 2,315.88 | 2027-04-01 |
| `B1` | Livello B1 | € 2,158.17 | 2027-04-01 |
| `B2` | Livello B2 | € 1,973.12 | 2027-04-01 |
| `C1` | Livello C1 | € 1,861.28 | 2027-04-01 |
| `C2` | Livello C2 | € 1,756.59 | 2027-04-01 |
| `C3` | Livello C3 | € 1,647.91 | 2027-04-01 |
| `D1` | Livello D1 | € 1,584.80 | 2027-04-01 |
| `D2` | Livello D2 | € 1,464.57 | 2027-04-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `D2` | € 30.47 |
| `D1` | € 31.25 |
| `C3` | € 32.54 |
| `C2` | € 33.05 |
| `C1` | € 34.86 |
| `B2` | € 36.15 |
| `B1` | € 37.70 |
| `A2` | € 39.25 |
| `A1` | € 40.80 |

## Apprenticeship

**professionalizzante_2_sotto** (type: `under_classification`)  
Destination levels: `B2`, `C1`, `C2`, `C3`  
under-level: `2`

**professionalizzante_1_sotto** (type: `under_classification`)  
Destination levels: `B2`, `C1`, `C2`, `C3`, `D1`  
under-level: `1`

**professionalizzante_0_sotto** (type: `under_classification`)  
Destination levels: `B2`, `C1`, `C2`, `C3`, `D1`

**cicli_stagionali** (type: `under_classification`)  
Destination levels: `B2`, `C1`, `C2`, `C3`, `D1`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "industria-turistica-federturismo/seniority_cadence_unconfirmed · seniority · impact unknown · resolved"
    SENIORITY CADENCE (Art. 114, p. 91 of the 2016 definitive text): 'A tutto il personale verranno riconosciuti sei scatti triennali [...] Gli scatti triennali decorreranno dal primo giorno del mese immediatamente successivo a quello in cui si compie il triennio': 36 months, six increments; the renewal of 21 December 2024 does not amend art. 114.

    **Applies when:** `seniority` applies.

    **Remediation:** Resolved: six triennial increments (art. 114); read on 2026-11-06.

!!! note "industria-turistica-federturismo/seasonal_business_notice · termination_notice · impact yes · resolved"
    SEASONAL BUSINESSES (art. 331, PDF p. 253, of the open-air firms, and art. 158, p. 153, of the hotels): 'Il periodo di preavviso per il personale assunto a tempo indeterminato nelle Aziende Stagionali è di quindici giorni.' A seasonal employer states EmployerProfile.options['seasonal_business'] = 'seasonal'; otherwise the notice of art. 138 applies. Of the hotels and the open-air firms alone: the other special parts set no such term and keep art. 138.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: the employer option seasonal_business selects the 15 days of art. 331 (notice.seasonal_bands).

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
| CCNL Industria Turistica, testo definitivo of 14 November 2016: every article the renewal does not replace. | altro | 2016-11-14 | [↗](https://www.federturismo.it/it/documenti/news-2019/12031-ccnl-industria-turistica-federturismo-testo-ufficiale-2016/file.html) |
| Renewal of 21 December 2024 (scan): arts. 23, 24, 38, 101, 111, 116-118, 130-bis, 131, 149, 152 and the una tantum. | altro | 2024-12-21 | [↗](https://www.federturismo.it/it/documenti/documenti/12209-accordo-rinnovo-ccnl-industria-turistica-2024/file.html) |
| Circular of 16 January 2025: the tables of the paga base, general, of the travel firms and of the minor hotels, campsites and agencies. | tabella_retributiva | 2025-01-16 | [↗](https://www.federturismo.it/it/documenti/documenti/12210-circolare-tabelle-retributive-ccnl-news-16-gennaio-2025/file.html) |
| Circular of 28 January 2025: the hourly pay of the extra staff (art. 54). | tabella_retributiva | 2025-01-28 | [↗](https://www.federturismo.it/it/documenti/documenti/12211-ccnl-tabelle-extra-2025/file.html) |

??? note "Coverage notes"
    CCNL H05B, Federturismo Confindustria. Paga base conglobata, nine levels from D2 to A1, fourteen payments, month over 172 at 40 hours. The special parts of the comparti change hours, supplements, sickness, notice and some tables: state EmployerProfile.subsector.
    
    INPS: the rates of the terziario (contribution/2026/terziario.json), the sector of the tourist activities (art. 49 c. 1 d L. 88/1989: 'commerciali, ivi comprese quelle turistiche').
    
    PAY TABLES: every minimo is read from the circular of 16 January 2025 of Federturismo Confindustria, a signatory. Only the table of the aziende di intrattenimento is computed (note on the pay tables by comparto).
    
    PERIOD COVERED: the pay tables start on 1 January 2025, the first tranche of the renewal of 21 December 2024. A month before it has no table.
    
    APPRENTICESHIP (CCNL 14 November 2016, Art. 40, PDF p. 72): 'l’apprendista potrà essere inquadrato fino a due (2) livelli inferiori' to the destination and 'la retribuzione sarà corrispondente a quella minima contrattualmente prevista per tale livello di inquadramento'; the written contract states 'il livello di inquadramento iniziale e finale' (Art. 40, p. 72). Art. 40 bis (p. 74): destinations B2, C1, C2 and C3 for up to 36 months, D1 for 30; art. 190 (p. 172) 54 months at C2 in the travel firms; allegato 4 ter (p. 306) 48 months for capo cuoco, capo barman, cuoco unico, coordinatore housekeeping, primo barman, governante unica and addetto prenotazioni, 42 for gastronomo, gelatiere, pizzaiolo and cuoco capo partita. The text sets no step in time, so the caller picks the track of the individual contract: professionalizzante_2_sotto (not for D1, which has only D2 below), _1_sotto or _0_sotto; a classification changed during the apprenticeship is a new track from that date, and Apprentice.training_ends_on dates the qualified pay. An apprentice hired for the seasons (Apprentice.fixed_term, allegato 5, pp. 307-308) has the track cicli_stagionali. The increments of art. 114 mature in the apprenticeship too, at the level of classification (art. 43, p. 77). The renewal of 2024 does not amend arts. 40 to 43.
    
    TRATTAMENTO INTEGRATIVO SPECIALE (L. 199/2025 art. 1 cc. 18-21): for the work of 1 January - 30 September 2026 of a worker who asked for it (PriorYearTaxFacts.special_supplement_requested) with 2025 employment income up to 40,000 EUR, in an employer of food service, tourism or thermal establishments (EmployerProfile.activity), the engine pays 15% of the gross pay of the night hours and of the holiday overtime (AdE circ. 26/E/2023 par. 2: 'calcolata sulla retribuzione lorda'), outside income, as a credit the employer recovers in F24 (capability special_supplement).
    
    PREMIO DI ANZIANITÀ of the hotels (Titolo X): art. 182 (PDF p. 160) abolishes the prize from 31 May 1986 and keeps it for the workers then in service; Allegato 9 (PDF p. 316) pays 1, 1.5, 2 and 3 monthly pays (on the pay worked out by the criteria of art. 109) after 10, 15, 20 and 30 years of continuous service and, on a termination after the tenth year, "i ratei ulteriori maturati in frazione di anni". The renewal of 21 December 2024 leaves art. 182 and Allegato 9 untouched and keeps the agreement in force to 31 December 2027 (art. 152, PDF p. 37 of the renewal, scanned: "L’articolo 152 del CCNL Industria Turistica 14 novembre 2016 è sostituito dal seguente: “Il presente CCNL decorre dal 1° gennaio 2025 e, fatte salve le specifiche decorrenze espressamente previste per i singoli istituti, avrà termine il 31 dicembre 2027"; the quote is read from the OCR of the page). Every milestone of the protected cohort fell on or before 31 May 2016 (30 years from 31 May 1986 at the latest): no award falls due in the window of the engine. What can still arise is (a) an award of an earlier year left unpaid, a fact of the payroll history (ArrearsEvent, with the reference period of the year it fell due), and (b) the ratei on a termination, a sum paid once because of the termination (art. 17 c. 1 lett. a TUIR, taxed at the TFR rate of art. 19 c. 2). The text does not settle whether ratei accrue after the 30th year. The ratei of a termination are stated as ArrearsEvent with on_termination=True and the TFR rate as separate_tax_rate: taxed separately (art. 17 c. 1 lett. a TUIR), in the INPS base and, by the maintainer's decision of 2026-11-29, in the TFR base. New hires and recurring milestones are not paid.
    
    COMPARTI (arts. 81, 83 and 86 hand the night, overtime and holiday rates to each special part): state EmployerProfile.subsector; a run that states none has the rules of the hotels. strutture_alberghiere (Titolo X) and porti_turistici (Titolo XIII, on the hotel rules): night 24-6 25%, 12% for the role qualifica_notturna, holidays 20% (arts. 174, 176). imprese_viaggi_turismo and agenzie_viaggio_minori (Titolo XI): holidays 40% (art. 194), no ordinary night rate, a table, sickness, increments, commissions and a trasferta of their own. stabilimenti_balneari and stabilimenti_balneari_terza_quarta_categoria (Titolo XIV): holidays 20% (art. 237), 44 hours for the staff other than the clerks, 108 hours of permits. pubblici_esercizi and pubblici_esercizi_terza_quarta_categoria (Titolo XVI): night 25%, holidays 20% (arts. 263, 265); the waiting staff paid by the service percentage has the role percentualista, percentualista_locale_notturno in the night venues. aria_aperta and aria_aperta_minori (Titolo XVII): night 25%, holidays 20% (arts. 337, 339). parchi (Titolo XII): no night or holiday rate, 108 hours of permits. aziende_intrattenimento (Titolo XV, p. 205): the hours from 20 to 6 are the normal hours paid in a table of their own, no band; its day venues that apply the pubblici esercizi state pubblici_esercizi. The Sunday allowance of art. 85, 10% of the hourly paga base, is of every comparto. No allowance for shift work. The special part of the parks and that of the entertainment firms print no overtime rate: the engine pays them the hotel ones, 30% and 60%, our reading of a clause that is silent, in favour of the worker (art. 83 hands the rate to the special part and D.Lgs. 66/2003 art. 5 c. 5 leaves it to the CCNL). The 35% of the hotel chains on the flexible regime (art. 173, p. 158) is set by the company agreement that opens it: state OvertimeEvent.multiplier, Decimal("1.35").
    
    PAY TABLES BY COMPARTO. imprese_viaggi_turismo has the table of the circular of 16 January 2025, p. 2: the end value of the general one, reached later (December 2027). Five smaller tables have a code of their own, which keeps every other rule of its comparto: agenzie_viaggio_minori (art. 203, p. 176: letter B of art. 2 of the L.R. Lombardia 39/1983), alberghi_minori (art. 178, p. 159: one or two stars, pensioni and locande), aria_aperta_minori (art. 341, p. 255: campsites with up to 1.200 presenze-licenza), pubblici_esercizi_terza_quarta_categoria (art. 270, p. 226) and stabilimenti_balneari_terza_quarta_categoria (art. 240, p. 202). Out of the smaller table and paid in full: a cuoco, cameriere or barista of C3 in the minor hotels and campsites, who state strutture_alberghiere or aria_aperta. The reductions of arts. 203, 240 and 270 are flat sums the renewal leaves as printed, which the circular (p. 3) confirms for the agencies; an editorial site raises them with the increases. aziende_intrattenimento is the table of April 2013 (p. 211) plus the increases of 2016 and of 2024: a reading, no source prints it after 2013 but an editorial site that gets the same totals. DECLARED READING: the printed table stops at April 2013, and the increases of 2016 and of 2024, written for the whole CCNL, are added to it, the reading more favourable to the worker: C2 1,796.56 from June 2025, against 1,708.56 with the increases of 2024 alone. The table is paid only when the employer states aziende_intrattenimento: a run that states no comparto has the general one (1,671.59). The beaches: DECLARED READING: art. 240 names a clause of the CCNL of 1999 ('le riduzioni della paga base prevista dall’articolo 257') that is not in our texts; the sums are those of art. 270 of this text, for the pubblici esercizi of the same categories, as printed. At C2 3.36 a month: without the reduction the pay is 1,671.59 in place of 1,668.23.
    
    UNA TANTUM (renewal, p. 38): 450 euro in January and June 2025, 320 for the travel firms in February, June and November, by sixths of July to December 2024 and in proportion to a part time.
    
    GUARANTEE ELEMENT (renewal, art. 24, pp. 16-17): owed when the platform of a second-level agreement stays without one for six months. The employer states EmployerProfile.platform_presented_on; a firm that received none owes nothing. The premio di risultato (art. 23) is of the company agreement: a caller's amount.
    
    FUNDS: FONTUR (12 euro a month, 15 from January 2027), Qu.A.S. and Quadrifor for the quadri, EBIT, the income support of art. 8 (firms of up to five employees, when stated) and Marco Polo for its members. An employer that omits FONTUR or EBIT pays the worker 16 euro or 0.60% a month (art. 111 as replaced, renewal p. 26).
    
    COMMISSIONS (travel firms, arts. 193, 204, 210, 211): the caller states the averages; each month tops up to 1.05 times the paga base. The settlement over the reference period of art. 204, up to a year, and its exception for a worker who earned more in the months before are the caller's.
    
    SERVICE PERCENTAGE (pubblici esercizi, arts. 271-286): the engine is given the percentage due to the worker. The shares of the staff (arts. 273-281, 292-296) and the stations' own rules (art. 297) come from the provincial agreements. DECLARED READING: the institutes of these workers (ferie, holidays, sickness, 13th and 14th) are on the whole pay of the table, where the contingenza is conglobated: art. 285 lists the 'indennità di contingenza' in the pay of the level, while art. 271 says it is not owed to them. Without it, 524.64 at C2 (p. 211), the 13th on the table of March 2026 would be 1,146.95 and not 1,671.59.
    
    EXTRA STAFF (art. 54, pp. 84-85): role extra, an all-inclusive hourly pay, at least four hours a service. The waiting days and the top-up in sickness stay theirs, as in the other tourism agreements.
    
    SUPPLEMENTARY HOURS (art. 45, pp. 79-80): the 30% settles the 13th, the 14th and the ferie, not the TFR, which accrues on these hours. Art. 168 (p. 155) prints 8.64% for the hotel chains; the engine accrues the pay over 13.5, which is not less.
    
    LIMIT: an absence of some hours needs AbsenceEvent.hourly_rate (C2 in March 2026: 1,671.59 / 172 = 9.72): the pay is taken off by 26ths of the month (art. 108), and without the hourly amount the engine asks for whole working days. A part-timer with days of 6 and of 2 hours who misses only a short day keeps that day in the 13th, the 14th and the permits, 1/26 of a rateo each: a day counts the weekly hours over the days of the week.
    

## Raw data

The contract file this page is generated from: [`agreement/industria-turistica-federturismo.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/industria-turistica-federturismo.json).

## Usage example

```python
--8<-- "docs/examples/agreement/industria-turistica-federturismo/example.py"
```
