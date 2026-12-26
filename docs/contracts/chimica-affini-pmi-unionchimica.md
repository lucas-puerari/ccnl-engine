# CCNL Chimica e Affini PMI — Unionchimica Confapi

| | |
|---|---|
| **CNEL code** | `B018` |
| **Sector** | chimica |
| **Family** | `chimica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2026-02-23 |
| **Workers (est.)** | ~56k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Unionchimica — Unione Italiana Industria Chimica PMI (Confapi)
    - FILCTEM-CGIL — Federazione Italiana Lavoratori Chimica Tessile Energia Manifatturiero
    - FEMCA-CISL — Federazione Energia Moda Chimica Affini
    - UILTEC-UIL — Unione Italiana Lavoratori Tecnologie Energie Chimica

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

1 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 89 verified / 4 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-02-23 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2028-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The minimi of the 8 levels A-H of the chimica, concia e settori accorpati sector on 1 January 2026, derived from the minimi at 31/12/2025 and the 01/01/2026 increase printed in the signed ipotesi of 23 February 2026. | confirmed | Ipotesi 23 febbraio 2026 (22-page signed scan without text layer, published by Confapi Varese, territorial association of the Confapi system to which the signatory Unionchimica belongs; read on the page image of PDF p. 18; it bears the signatures of all parties and is linked from api.varese.it): the table 'Chimica - Concia e Settori accorpati' prints, for levels A (parametro 100,00) to H (178,79), the minimi al 31/12/2025 and the increases from 01/01/2026, 01/04/2027, 01/12/2027, 01/06/2028 and 01/12/2028. It does not print the resulting minimi, so the 2026-01-01 values are derived as minimo al 31/12/2025 + 01/01/2026 increase.<br>The file's levels A-H match the table (A lowest, H highest, same parameter order). All 8 file values equal the derivation to the cent: no correction. The same figures appear in the Confapi Varese illustrative circular of 24 February 2026 (p. 9).<br>The file's base_salary is the minimo tabellare, with the indennità di funzione (H) and the aggiunta personale (E, F, G) as fixed allowances; the table prints the minimi only, which matches.<br>The file's coverage note says 'Scala parametrale: H=100 reference, descending'; the signed table prints A = 100,00 rising to H = 178,79. The maintainer should fix the note.<br>The file models only the 2026-01-01 tranche: the four later tranches (1/4/2027, 1/12/2027, 1/6/2028, 1/12/2028) are printed in the same table and could be added by the maintainer.<br>The latest B018 text deposited at CNEL is the ipotesi of 5 December 2023 (deposito 194975); the 2026 renewal is not yet deposited. The ruleset now names the signed 2026 text: source_type contracting_party. |
| 2026-11-07 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 41 values read identically by both readings and equal to the file. |
| 2026-11-16 | claude-opus-5-5 (ai) | The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256. | corrected | Sourced: parameters.accrual_rule. |
| 2026-12-05 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-12-05 | claude-opus-5-5 (ai) | Overtime, night, holiday, Sunday, rest-day and shift supplements against the signed text. | corrected | The file had no supplement or overtime band. |
| 2026-12-07 | claude-opus-5-5 (ai) | Artt. 24, 25, 33, 37, 45 of the testo completo 2010 (Chimica - Concia e Settori accorpati), art. 46 of the renewal of 8 March 2019, art. 45 of the renewal of 5 December 2023 and the ipotesi of 23 February 2026, page images. | corrected | Art. 45: comporto of 215 or 260 working days over the last 1,095 days, paid 100% / 2/3 / 50% in working days; hospital stays out of the comporto up to 65 working days; the 2023 renewal leaves the life-saving therapies out of it. The file held a per-episode comporto of 365 days at 100%.<br>Art. 33: the tredicesima, the only additional month of the chimica-concia pay (art. 25).<br>Art. 46 (2019): the leave by the hour at half the average daily hours, the general criterion of art. 32 c. 1-ter.<br>Art. 17: overtime 10% from 38.5 to 48 weekly hours (from the average week from 1 May 2026), 30% beyond, holiday 50% and 70% past the 48th hour, night 50%, 60% the 49th hour and 75% the next; art. 24 divides the minimo, the scatti and the merit increases by 175. The file held 25%, 35% and 50% read from a secondary site.<br>Art. 37: 50% of the daily pay over 25 past 12 hours away, 35% after a month, 20% after two or for habitual travel, the level table without an overnight stay, travel hours at 50% absorbed by the indennità; coibenti diaria 46.48 / 77.47 from 2024. |
| 2026-12-11 | coding-agent (ai) | Condition of the AGG_PERSONALE of levels E, F, G. | corrected | Art. 22, PDF p. 156: the elemento aggiuntivo of levels E, F, G became 'elemento aggiuntivo ad personam' from 6 February 1987: paid only to workers in service on that day (in_service_on), no longer to every worker of those levels.<br>The amounts are not on a signed text found; they stay unverified. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of art. 62 of the CCNL text of 2010 (Chimica - Concia) and of the renewal of 23 February 2026. | corrected | Art. 62 (p. 261, checked on the page image: IV area 1 1/2, 2, 3 months): the notice was not encoded.<br>Renewal of 23 February 2026 (p. 15): one more month on a resignation after certified training paid by the company, now a training extension. |
| 2026-12-19 | claude-opus-5-5 (ai) | Daily divisor, art. 24. | corrected | The bundle divided the monthly pay by 26 from an unsigned web table; art. 24 deducts the unworked hours over the working hours of the month and sets the daily pay at 1/25, which art. 19 uses for the holiday pay.<br>The holiday on a Sunday paid the whole monthly pay over 26 for every holiday; the nota a verbale of art. 19 includes it in the minimum for Chimica-Concia since 1 May 1994, so only the statutory holidays of L. 260/1949 stay paid, at 1/25 of art. 25 A points 1-3.<br>The rest-day and coincident-holiday pay of art. 19 stays for every listed holiday: only the holidays on a Sunday are in the minimum (sunday_paid). |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 21 of the CCNL (Chimica - Concia, PDF pp. 149-150), the ferie by group and seniority. | corrected | The bundle gave every worker 25 days beyond ten years; art. 21 gives the operai (group 4) 23 days from ten to 18 years and 25 beyond.<br>Not modelled: 27 days for the workers of groups 1-3 hired up to 31 July 1990 with more than 18 years. |
| 2026-12-19 | claude-opus-5-5 (ai) | Punto 11 of the renewal of 8 March 2019 (PDF pp. 8-9): ENFEA and ENFEA Salute contributions and the element of a firm outside them; the renewals of 2023 and 2026 checked for changes. | corrected | The bundle had no contractual funds: ENFEA (72 EUR a year, 60 with an RLS) and ENFEA Salute (120 EUR a year) added, with the 25 EUR x 13 element owed by a firm outside either.<br>ENFEA Salute: the written renunciation and the end of cover are left to the fund's regulation, not modelled. |
| 2026-12-19 | claude-opus-5-5 (ai) | Tabelle retributive Chimica - Concia of the ipotesi of 23 February 2026 (PDF p. 18), every level at the five tranches. | confirmed | All 40 values match the minimo of 31/12/2025 plus the tranches of 01/01/2026, 01/04/2027, 01/12/2027, 01/06/2028 and 01/12/2028.<br>The 'aumento a regime' column is off by a cent on A, B, F and H against the sum of the tranches: a rounding of the text; the tranches govern. |
| 2026-12-22 | claude-opus-5-6 (ai) | Artt. 17, 21 and 62 of the text of 2010 (PDF pp. 146, 149, 261) and art. 45 of the ipotesi of 23 February 2026 (PDF p. 11), read on the page images. | corrected | Art. 45, from 1 January 2026: 90 more days of comporto for a certified disability, without pay; they were past the comporto.<br>Art. 17, note: the maggiorazioni of the quadri are a share of the monthly pay over 165; they were on 175. WITHDRAWN on 26 December 2026: the note stands under the heading Vetro, which opens on p. 144; the Chimica has one divisor, 175 (art. 17, p. 140; art. 24, p. 160).<br>Art. 21 C: 27 days of ferie for impiegati and quadri hired by 31 July 1990; they had 25.<br>Art. 62: one month of notice at the end of an apprenticeship; the band of the level applied. The month of a withdrawal during the training stays open.<br>Not modelled: the seniority the 90 days of art. 45 stop for every institute. |
| 2026-12-22 | claude-opus-5-6 (ai) | Artt. 11, 21 and 62 of the text of 2010 (PDF pp. 56, 149-150, 261) and the cover and artt. 62 and 77 of the ipotesi of 23 February 2026 (PDF pp. 1, 15, 17). | corrected | Art. 11 puts impiegati and operai in B, C and D, and the qualifica speciale in C and D; the file reserved B and C to operai and D to impiegati.<br>Art. 62 as renewed has no date of its own: with art. 77 the month added after a training starts on 1 January 2026; it started on 23 February.<br>Not read: allegato 10 of the CCNL of 5 October 2006, named by the Concia note of art. 21. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 24 and 45 (PDF pp. 160, 161 and 209, page images), on the daily quota of a sick or injured day. | corrected | The sick day followed the hours of the month: it goes to the daily pay of art. 24, 1/25. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 44, Infortunio e malattia professionale, Chimica - Concia; art. 45 B (PDF p. 200, 209, page image), on the pay of a work injury. | corrected | The file had no injury rule: the run paid the waiting days at the 60% of the law and no top-up.<br>Art. 44 writes the injury by sector. Chimica - Concia and Plastica e Gomma send to art. 45; Ceramica (p. 202) pays the net pay for 3, 4 or 6 months by seniority, Vetro has its own months (pp. 203-204) and Abrasivi art. 44 bis.<br>The apprentices have their own clause (p. 23): the net pay of a worker of the same qualification who is no apprentice. It stays open in the census. |
| 2026-12-25 | claude-opus-5-6 (ai) | Pay clauses read on the page images: text of 2009, arts. 12, 21, 22, 24, 45 B, 46 and 63 (PDF pp. 149, 150, 156, 209, 218, 266); renewal of 26 July 2016, arts. 1, 4 and 21 (pp. 4, 7, 8); renewal of 5 December 2023, art. 46 (p. 12); renewal of 23 February 2026, arts. 45 and 46 (pp. 11, 12). Arts. 12, 24 and 33 (pp. 116, 160, 186) on the text of the scan. | corrected | Art. 45 B: the sickness treatment is for the 'lavoratore non in prova'. The file paid it in the probation too: 634.76 too much on 7-18 September at level D, operaio.<br>Art. 46 B: the whole pay for the first five months of maternity was missing, 302.27 a month at level D.<br>Art. 46 B, renewal of 2023: one day of paternity leave after the ten of the law, paid by the employer from 1 January 2024, was refused.<br>Art. 21: the renewal of 2016 moves each band of the ferie by 12 months from 1 January 2017. The file kept 120 and 216 months.<br>Art. 21, nota a verbale: a day is a fifth of the average week, so 7.5 hours over 175. The ferie did not mature and those left at the end were not paid.<br>Art. 63: the closed list of the TFR base has neither the indennità di funzione nor overtime nor premiums. The file put the 160.00 of level H in it.<br>Art. 4, renewal of 2016: part-time supplementary hours at 16%, 50% past 30% of the year; elastic clauses at 10%, 20% on short notice. The engine refused them.<br>Reading declared, ferie of a month served in part: art. 21 is silent for the Chimica - Concia; a month of more than 15 days counts whole, as for the other sectors and for the tredicesima. |
| 2026-12-25 | claude-opus-5-6 (ai) | Read on the page images: renewal of 25 July 2013, art. 45 (PDF pp. 6, 7); renewal of 5 December 2023, art. 46 (p. 12); renewal of 23 February 2026, art. 46 (p. 12). The rest of the renewal of 2013 on the text of the scan. | corrected | Art. 45, renewal of 2013: the sickness pay starts anew after four months without illness, or 12 months after the full pay ended. The file counted every illness of the last 1,095 days.<br>Reading declared: the restart is applied although p. 6 of the renewal of 2013 ties an additional treatment to the income fund of ENFEA; no later text read confirms or removes it.<br>Art. 46: the parental leave is topped up to 50% from 1 January 2024 and to 60% from 1 March 2026, for three months. The file had no top-up. |
| 2026-12-25 | claude-opus-5-6 (ai) | Read on the page images: art. 32, renewal of 26 July 2016 (PDF pp. 8, 9) and of 8 March 2019 (pp. 12, 13); art. 35, text of 2009 (pp. 189, 190). Arts. 25 and 33 (pp. 162, 186) on the text of the scan. | corrected | Art. 32: the yearly amount of the firms without a company premium was missing.<br>Reading declared, level D: the table of 2019 leaves D out between C and E; 149.00, the last signed amount, stays.<br>Reading declared: the amount is paid by the twelfth, the way the clause regulates; it gives no month to the yearly payment.<br>Art. 35: the cash allowance of levels B to H was missing.<br>Neither amount is in the daily pay of a holiday on a rest day or of the trasferta, 1/25 of art. 25 A points 1-3. |
| 2026-12-25 | claude-opus-5-6 (ai) | Read on the page images: text of 2009, art. 29 (PDF p. 178), table of the increments and clause of the promotion; renewal of 8 March 2019, art. 3 (p. 11). | corrected | Art. 29: the eight amounts are those of the signed table. The increments matured before a promotion keep their amount and count in fractions of the new one; the file gave them all the new amount.<br>Art. 3: the comporto of a fixed-term contract is a quarter of its length, at most six months. The file gave it the whole comporto. |
| 2026-12-25 | claude-opus-5-6 (ai) | Text of 2009, art. 45 A and B for the Chimica - Concia (PDF pp. 208-209): the hospital stays, the worker without dependants, the recognition of INPS. | corrected | The stays change the pay past the comporto alone; the run said they were not modelled on every day paid under 100%.<br>The two fifths INPS pays in hospital to a worker without dependants were made up by the firm, against the clause.<br>The firm paid its part of an illness INPS denies to a worker it insures, against the clause.<br>A missed medical check, which takes the pay of the firm for the whole illness, was refused. |
| 2026-12-25 | claude-opus-5-6 (ai) | Apprenticeship of the Chimica - Concia, work injury (renewal of 26 July 2016, p. 4; text of 2009, PDF p. 23). | corrected | An injured apprentice was topped up on his own pay; the clause measures the top-up on the net treatment of a qualified worker. |
| 2026-12-25 | claude-opus-5-6 (ai) | Text of 2009, art. 16, discontinuous workers and night guardians of the Chimica (PDF pp. 136-137, on the page images); the words on the apprentice's sickness and injury (26 July 2016, p. 4). | corrected | A discontinuous worker on 48 hours was paid the month of 37.5 hours, and his overtime at the rates of the other workers.<br>A night guardian had the 50% of the night work of art. 17 in place of the 10% of art. 16.<br>The Concia follows annex 10 of the CCNL of 5 October 2006 that is not held: left open. |
| 2026-12-25 | claude-opus-5-6 (ai) | Text of 2009, arts. 8, 16 and 17 (PDF pp. 44, 137 and 140): higher duties and the note on the percentages, on the page images. | corrected | The night of a holiday or of a Sunday had no rate: two events paid a worker outside the shifts 100% and 80%, where art. 17 gives 50% once. |
| 2026-12-25 | claude-opus-5-6 (ai) | Text of 2009, art. 11 (I area, PDF p. 50) and art. 72 (PDF p. 276), on the page images. | corrected | No notice told that a worker on the tasks of the parameter B leaves the parameter A after twelve months.<br>The union dues of a delegation were refused; the amount is a fact of the caller. |
| 2026-12-25 | claude-opus-5-6 (ai) | Text of 2009, art. 1 (PDF p. 23, page image) on the sickness and injury of an apprentice, against the renewal of 26 July 2016 (p. 4); the dated sheets of Fondapi. | confirmed | The other reading of the apprentice's sickness gives him more than he earns at work: 927.63 against 805.39 for eleven days. |
| 2026-12-25 | claude-opus-5-6 (ai) | Text of 2009, arts. 9, 12, 16, 21, 45 B, 49, 51, 57, 62, 63 and 68, the renewals of 25 July 2013 (pp. 5-6), 26 July 2016 (pp. 6 and 8), 5 December 2023 (p. 5) and 23 February 2026 (pp. 13-14), on the page images: hours and shifts, permits, sick pay in a cassa integrazione, notice, change of ownership, passage to impiegato and what the concia has elsewhere. | corrected | The 16 hours of the semicontinuous shifts, the 10% of the 32 hours the Direzione sets and the hours of the conto ore were missing.<br>The permits paid at 30%, the 60% of a reinsertion of the INAIL, the leave for gender violence of five months and the study permits were missing.<br>The sick pay in a cassa integrazione was the whole percentage in place of its 80%.<br>An apprentice and a fixed-term worker who left had the notice of the level; the notice in the probation was not said.<br>Half of the service as an operaio counts for the ferie of an impiegato: the file counted all of it.<br>A quadro who leaves within 90 days of a change of ownership has a third of the notice and owes none: he owed four months.<br>The concia sends arts. 11, 16, 21 and 63 to annex 10 of the CCNL of 5 October 2006, which is not held; art. 62 has no such note, as the file said.<br>The 5% of the piecework needs a contingenza by level that no text held prints: left open. |
| 2026-12-25 | claude-opus-5-6 (ai) | Text of 2009, art. 45 A (PDF p. 208) and art. 34 (pp. 187-188), the renewals of 8 March 2019 (p. 8, the element of who does not join ENFEA) and of 23 February 2026 (p. 11, the days of a certified disability; p. 19, the increases of January and February), on the page images. | corrected | Past the 215 or 260 working days of the comporto the months of the 13th, the permits and the ferie above the four weeks went on maturing; they stop, in the 90 days of a certified disability too.<br>The average premium of the shifts was in no thirteenth, sickness, injury, maternity or ferie left at the end. The caller states it, and a run that pays one of these to a worker on shifts says when it is missing.<br>The 25 euro of who does not join ENFEA were paid beside the pay: 'incide su tutti gli istituti retributivi di legge e contrattuali [...] escluso il TFR'. They now enter the hour, the sick pay, the ratei, the notice and the leave left at the end. |
| 2026-12-25 | claude-opus-5-6 (ai) | Text of 2009, note 1 of arts. 16, 21 and 63 (PDF pp. 136, 149, 266) and art. 28 (p. 169), and the renewals from 2013 to 2026, for annex 10 of the CCNL of 5 October 2006 and the contingenza of the CCNL of 14 May 1994. | corrected | Neither text is printed in the documents held. The hours of piecework and the discontinuous workers of the concia are refused with the name of the missing text.<br>A tannery that stated no sub-sector was paid as chimica in silence. The run says so now, and 'chimica' is a sub-sector an employer can state.<br>Art. 22 of the text of 2009 (PDF p. 156): the element of 1983 of E, F and G. A search in the texts held and on the web found no signed text with its amount: the 5.16, 15.49 and 25.82 euro of a commercial web page are taken out of the pay and the run of who was in service before 6 February 1987 is not payable.<br>Art. 12 A3 (p. 116) and the note to art. 21 (p. 150): a day of ferie of the shifts 3x7 and 2x7 is 8 hours, 21.875 days a month, not 7.5. Ten days left at level D: 1,036.34 euro in place of 971.57.<br>The levels and their parametro are cited from the table of the renewal of 23 February 2026 (p. 18), no longer from a commercial web page; the notes on the divisor, the increments and the sectors are written again on the signed pages. |
| 2026-12-26 | claude-opus-5-6 (ai) | The CCNL of 14 May 1994 (art. 19) and of 5 October 2006 (arts. 14, 15, 18, 30, 31, 58, 59 and annexes 7 to 12), texts deposited at the CNEL (4513 and 3730), against the text of 2009 and the renewals of 2008 (5842, 5948), 2013, 2016, 2019, 2023 and 2026. | corrected | The two texts the review of 2026-12-25 on the refused cases did not find are in the archive of the CNEL. The piecework and the discontinuous workers of the concia are computed; what that review says of them no longer holds.<br>The note on the concia of 2009 prints annex 10 under arts. 16, 21 and 63; in 2006 the annexes are 10, 8 and 12. The renewals after 2006 change none of them. The 12 months the renewal of 2016 adds to the bands of art. 21 are not read on annex 8.<br>The minimum of a month of piecework is 59.06, 65.90, 75.87 and 87.37 euro at A, B, C and D in 2026. The five increments at most are in words in art. 18 of 2006.<br>OPEN, points no reader was asked: whether the notice of a fixed-term worker who resigns is paid in lieu. The perequativo of level D is 155.00 a year from 2019, given by two published editions and by no signed page: it is derived, not verified; the last signed amount, 149.00, is 0.50 a month less. |
| 2026-12-26 | gpt-6-sol (ai) | Reading by a separate model, on images of the signed pages (names and signatures cut away) and on text. First 66 questions in five packets, on the absences, the hours, the pay and the end of the employment, the groups, funds and dues, the tanneries and the piecework, with neither the values nor the readings of the file. Then the questions the first packets left out, again without the values. Last the notes of the file, one by one, against the pages: this part is not blind, as the reader sees what the file says. | corrected | One pay error found: the maggiorazioni of the quadri were on a divisor of 165, which the review of 22 December 2026 had taken from a note of the sector Vetro (PDF p. 146, under the heading of p. 144). For the Chimica - Concia the divisor is 175 for every group (arts. 17 and 24, pp. 140 and 160). Corrected: 18.11 and not 19.20 for an hour of level H in January 2026.<br>The same as the file: the minimi of the eight levels at the five dates, the increments, the percentages of the hours, nights, holidays and shifts, the part time, the ferie, the comporto of 215 and 260 working days, the bands of the sick pay, the notice by group, the travel table, the cash allowance, the perequativo, ENFEA, Fondapi and the TFR base. The line that cut the 25 euro of ENFEA for the apprentices is struck through in the renewal of 2019: the file pays them whole.<br>OPEN, pay, level D of 2026 at 2,267.00: the perequativo of D, 149.00 a year from the table of 2017 in the file, as the signed table of 2019 has lost the row of D: the reader does not take it as a figure of 2026; the cash allowance and the indennità di funzione outside the TFR, 70.24 a year at D and 154.07 at H if they were inside; the notice indemnity inside the TFR, by art. 62 against the closed list of art. 63; the apprentice started at the lowest level the clause allows, two below; a promotion keeps the euro of the increments matured, some cents apart on the fraction.<br>OPEN, ferie and shifts: ten days left are 971.57 by the hours of the note to art. 21 and 906.80 by the 25th, and 1,036.34 for the shifts 3x7 and 2x7 on the 40 hours of art. 12 A3, where 'orario medio' may mean the hours net of the reductions; the average of the shift premiums (14%, 317.38 a month, on two day shifts and a night) in the notice and in the ferie and permits left at the end, which art. 34 does not name: the file takes the readings more favourable to the worker.<br>OPEN, hours: the 16% and the 10% of a part time hold their effect on the other institutes, and whether the ordinary pay of those hours enters them is not said; the 20% of a short notice in place of the 10%; the hour of a discontinuous worker over 175; a rest day of a shift worker that is a Sunday and a holiday; the higher duties paid in every assignment; the travel time beside the indemnity of a transfer, which the clause says it absorbs ('assorbe anche l'eventuale trattamento per il tempo di viaggio'), 6.48 for an hour of level D past the normal ones; when the 10% of the 32 flexible hours is paid; the 'o' in the condition of the perequativo (art. 32: no premium in the firm 'o' none negotiated).<br>OPEN, absences: the pay of the sick, gross or net; what matures past the comporto; the day of the injury; months four and five of the violence leave, paid whole by the firm in the file (the reader prefers the firm too, and finds the amount unclear); the TFR past the comporto; the ten hours of 2026, not said to be paid; the study hours of a part-timer, not reduced.<br>The same as the file, tanneries and piecework: the annexes 10, 8 and 12 behind the notes; 20, 23 and 24 days for the operai of a tannery and 20, 24 and 25 for the others; 25 for who was hired in 1989; the 10% from 48 to 60 hours and from 45 to 54; the contingenza by level and the four minimums; 80%, 85% and the whole average; no piecework for an apprentice, in the premiums of art. 17 or in the TFR; no merit in the TFR of a tannery; five increments; the premiums of the conto ore paid at once.<br>On the bands of the ferie it prefers 10 and 18 years for a tannery, sure at a medium degree, and names 11 and 19 as the other reading. The file had the second and now has the first: the doubt goes to the worker.<br>OPEN: the hours past the 54th of a discontinuous worker with a week of 45, where the annex prints OMISSIS (the file has the 30% of art. 17), and whether who is hired today for 45 hours is of that group (the file says so); both amounts are in the note of the rule.<br>OPEN: half of the service as an operaio counts for the ferie of who becomes impiegato in a tannery (art. 9 of 2009): annex 9 of 2006 names the notice alone for that passage. In a tannery of furs the 13th of a pieceworker is on the average of twelve months (art. 33): the caller states the average.<br>The perequativo of level D has no row in the signed table of 2019: the reader does not confirm the 155.00 of the file, which is derived and declared as such.<br>OPEN: who pays months four and five of the leave for the victims of violence is not printed; how many union dues are withheld in a year is not printed (the file: twelve); the 90 days of 2026 for a worker with a disability are 'giorni', not said to be working days; the aspettativa for grave cases is not said to be unpaid; annex 11 of 2006 on the students of a tannery may still hold.<br>The amount of the element of art. 22 for the levels E, F and G is on no page: the file does not pay it and says so. The INPS sector and its rates are on no page either: they are a choice of the file, now said in the note.<br>In the 90 days for a worker with a disability the clause stops the seniority 'in riferimento ad ogni istituto': the file lets the increments go on and said so without the clause against it. The note now says it.<br>Notes put right after this reading: the renewal of 2026 is an ipotesi sent to the assemblies; the function allowance could be absorbed; the two years and the five increments are in words in the text of 2006; the notice table of the qualifica speciale; the graduates of the tanneries. A note that only sent to this log is removed. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `H` | Level H — senior managers, top technical executives (quadri) | € 3,388.30 | 2028-12-01 |
| `G` | Level G — managers, senior professionals, department heads | € 3,186.65 | 2028-12-01 |
| `F` | Level F — senior technical staff, team leaders | € 2,898.99 | 2028-12-01 |
| `E` | Level E — specialist workers, junior technical staff | € 2,629.54 | 2028-12-01 |
| `D` | Level D — highly skilled operai, senior impiegati | € 2,443.00 | 2028-12-01 |
| `C` | Level C — skilled operai, standard impiegati | € 2,195.76 | 2028-12-01 |
| `B` | Level B — semi-skilled operai and lower-grade impiegati | € 1,971.99 | 2028-12-01 |
| `A` | Level A — entry workers, unskilled, first-time employees | € 1,813.61 | 2028-12-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 10.33 |
| `B` | € 11.88 |
| `C` | € 12.91 |
| `D` | € 13.94 |
| `E` | € 15.49 |
| `F` | € 18.08 |
| `G` | € 20.66 |
| `H` | € 23.24 |

## Apprenticeship

**professionalizzante_C_H** (type: `under_classification`)  
Destination levels: `C`, `D`, `E`, `F`, `G`, `H`  
under-level: `1`

**professionalizzante_B** (type: `under_classification`)  
Destination levels: `B`  
under-level: `1`

**professionalizzante_A** (type: `under_classification`)  
Destination levels: `A`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! warning "chimica-affini-pmi-unionchimica/element_1983_ad_personam · base_salary · impact yes · unsourced"
    The element of E, F and G of art. 22 (text of 2009, PDF p. 156: 'l'elemento aggiuntivo della retribuzione di cui all'art. 17 del CCNL 07.04.1983 viene trasformato, con decorrenza dal 06.02.1987, in elemento aggiuntivo ad personam') is due, in our reading, to who was in service at those levels before 6 February 1987, counted in the TFR too (arts. 25 and 63, pp. 162 and 266), and its amount is not held: the table of art. 17 of the CCNL of 7 April 1983 is not in any signed text found. The pay shown is without it and lower than what is due, so the run is not payable. The amounts of a commercial web page (5.16, 15.49 and 25.82 euro) were paid before and are not used. A run whose recognised seniority alone reaches back before that day asks Employment.legacy_pay_element.

    **Applies when:** `base_salary` applies; level in E, F, G.

    **Remediation:** Find the table of art. 17 of the CCNL of 7 April 1983 (elemento aggiuntivo della retribuzione) in a signed text and pay the element to who was in service at E, F or G before 6 February 1987.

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
| Jan 2026 tabelle retributive for CNEL B018 Unionchimica Confapi | tabella_retributiva | 2026-02-23 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=181) |

??? note "Coverage notes"
    SALARY MODEL: base_salary is the minimo contrattuale, which holds the contingenza, the EDR and the holidays on a Sunday (art. 25, PDF p. 161). Level H has the indennità di funzione (IND_FUN, EUR 160.00, art. 22, p. 156; the 15 euro added on 1 January 2007 could be absorbed by what was paid for the same reason or by a superminimo: the run pays 160.00 whole), out of the TFR base (art. 63, closed list) and with contributions.
    
    RENEWAL: the ipotesi di accordo reached on 23 February 2026, in force from 1 January 2026 to 31 December 2028 (art. 77, PDF p. 17). Its cover (p. 1) sends it to the assemblies of the workers by 30 March 2026 and gives immediate effect to the pay, from January 2026; the document of the approval is not held. Five dates: 1 January 2026, 1 April 2027, 1 December 2027, 1 June 2028, 1 December 2028 (table of p. 18).
    
    LEVELS: eight, A (lowest) to H (highest), with parametro from 100 to 178.79 (art. 11 of the text of 2009, PDF pp. 50-56; table of the renewal of 23 February 2026, p. 18).
    
    CNEL CODE: B018, the agreement of Unionchimica Confapi, for the 'piccola e media industria' of its cover. B011 is another agreement, of Federchimica and Farmindustria (archive of the CNEL).
    
    TAX SECTOR: INDUSTRIA. The CCNL does not name the INPS rates: the run uses those of the industry in general (2026-industria.json), a choice of the file.
    
    ADDITIONAL MONTHS: 13, the tredicesima alone (art. 33, PDF p. 186). In the coibentazione the premio speciale was abolished, firm by firm, with a fourteenth paid by the rules of the thirteenth (note to art. 25, p. 162): an element of the firm, which the caller states.
    
    SENIORITY: an increment every two years, five at most, of 10.33 euro at A, 11.88 at B, 12.91 at C, 13.94 at D, 15.49 at E, 18.08 at F, 20.66 at G and 23.24 at H (art. 29, PDF p. 178). The two years and the limit of five are in words in art. 18 of the CCNL of 5 October 2006, which art. 29 takes up.
    
    SECTORS. The CCNL holds five: Chimica, Concia e settori accorpati, Plastica e Gomma, Abrasivi, Ceramica and Vetro, each with its levels, minimi, hours and divisor. The file holds the first alone, with the rules the Concia has apart (subsector_rules.concia).
    
    HOURLY DIVISOR 175 and daily divisor 25: 'La retribuzione oraria si ottiene dividendo la retribuzione mensile per 175' (art. 24, Chimica - Concia, PDF p. 160).
    
    APPRENTICESHIP (art. 1, renewal of 26 July 2016, PDF pp. 3-4). 36 months at most. The first level is not lower than two below the level of destination ('non potrà essere inferiore di più di due posizioni organizzative/livelli'), after ten months the next one, at the end the level of destination. The file pays the lowest level the clause allows: a firm that starts the apprentice higher owes the difference as an individual element. A destination of B starts at A, a destination of A stays there: no level is below. No later clause on it was found in the renewals of 2019, 2023 and 2026.
    
    APPRENTICE SENIORITY (Art. 1 Disciplina dell'apprendistato, p. 4 of the renewal of 26 July 2016): the apprenticeship does not count for the institutes tied to seniority; no increment during it (seniority_increments.apprentice_amount 0.00).
    
    SICKNESS 2026 (ipotesi of 23 February 2026, art. 45 Chimica - Concia, PDF p. 11, https://a0e3h6.emailsp.com/assets/1/All.%202%20Ipotesi%20di%20accordo%2023.02.2026.pdf, sha256 25943682585c00199c06bfdc8e6310e32d2d2742e5e61aa766176deca9f5a2c1): 'Per i lavoratori con disabilità certificata ai sensi della Legge n. 68/99 [...] il periodo di conservazione del posto di lavoro, è aumentato di 90 giorni. Durante tale ulteriore periodo [...] non decorrerà la retribuzione e l'anzianità in riferimento ad ogni istituto'. READING: the clause says "giorni" alone, and the 90 are taken as working days, as those of the comporto they lengthen; they are at rate 0, for a worker with the role certified_disability (cumulation.disability). Past the comporto, in those days too, the months of the 13th, the permits and the ferie above the four weeks of the law stop (art. 45 A, text of 2009, p. 208); the TFR goes on by law (art. 2120 c. 3 c.c.). By the words "ogni istituto" the increments stop too in the 90 days: the run does not stop them, so the next one comes up to 90 working days too early, and says so (issue sickness_disability_accrual_not_stopped). The aspettativa for grave cases (6 months, from 2026 10, renewable once for as long) is unpaid: a reading, as the clause of this sector does not say it.
    
    TERMINATION NOTICE: art. 62 (Chimica - Concia), operai of levels A to D 6 or 15 working days; impiegati (table C) and qualifica speciale (table B) by area and service, with the same terms in the areas II and III they share; quadri 4 months; the indemnity in the TFR base. Levels B, C and D hold operai and impiegati, C and D the qualifica speciale too (art. 11): Employment.category selects the terms, impiegato for a qualifica speciale; without it the notice is not computed. From 1 January 2026 a resignation after certified training paid by the company adds one month (EmploymentPeriod.training_hours above 0; 0 for none or when the company waives it). An apprentice has one month, during the training and at its end, whoever withdraws: a reading for the end, as art. 62 writes the month for who leaves before the passage to a permanent contract. The request refuses the other sectors of the unified CCNL (plastica e gomma, abrasivi, vetro, ceramica).
    
    CONCIA (EmployerProfile.subsector 'concia'). The minimi, the notice, the sickness, the 13th and the overtime are those of the Chimica. Of its own, by the annexes of the CCNL of 5 October 2006 (CNEL deposit 3730): the ferie (annex 8), the hours of a discontinuous worker with a week of 45 (annex 10) and the TFR without the increases of merit (annex 12). Annex 9 (service as an operaio) is not carried over: art. 9 of 2009 (PDF p. 44) has no note on the concia. STUDY: annex 11 gives a student past the probation 120 hours of leave a year, 40 of them paid. Art. 51 of 2009 (p. 250) is 'normativa comune a tutti i settori' and does not name the annex: whether it still holds is not written, and the reading more favourable to the worker is that it does. The 40 paid hours need no event, as the monthly pay holds them; the other 80 are an AbsenceEvent; the run counts neither. The 13th of the pieceworkers of the furs is on the average of twelve months (note to art. 33, p. 186): the caller states the average. OPEN: art. 11 of 2009 (p. 50) sends the classification to an annex, 7 in 2006, that names no parametro E and lets a firm pay a graduate, of a university or of a technical school of the tanning trade, 7% less for up to two years in the first job, in the IV area or above: the level is the one the caller states, and the reduction is a right of the firm the engine does not apply.
    
    WORK INJURY OF THE OTHER SECTORS: art. 44 writes the injury by sector and the file holds Chimica - Concia (p. 200). Plastica e Gomma sends to art. 45 too, but the hours and the daily pay of the file are those of Chimica - Concia; Ceramica (p. 202) pays the net pay for 3, 4 or 6 months by seniority, Vetro has its own months (pp. 203-204) and Abrasivi has art. 44 bis. The request accepts none of these sectors (EmployerProfile.subsector): a run that names one is refused, and a run without a sector is of Chimica - Concia.
    
    NIGHT ON A HOLIDAY OR A SUNDAY (arts. 16 and 17, PDF pp. 137 and 140): the percentages of art. 17 do not add up, so who is not on shifts has 50% once: HolidayWorkEvent of kind NIGHT_HOLIDAY (the rest day too) or NIGHT_SUNDAY, in one event for the hours. Two events for the same hours, a holiday and a night, are paid both, 100%: the run does not know they are the same hours. The shift workers add the 50% of the holiday or the 30% of the Sunday to that of the shift: two events. A night guardian (role guardiano) has 60% and 40%, a declared reading: the other is 50% and 30%.
    
    HIGHER DUTIES (art. 8, PDF p. 44): 'al lavoratore sarà corrisposta la retribuzione relativa alle nuove mansioni se queste afferiscono a livello superiore'. The days are a stretch at the higher level (EmploymentChange.level_code from the first day, back to the level of the contract on the day after the last). READING: the words follow a case of reorganisation, and hold for every assignment, as art. 2103 of the civil code pays the higher duties in all of them. The minimo and the amount of art. 32 are of the higher level; the increments keep the amount matured, as on a promotion (art. 29); a superminimo is kept whole, as no words absorb it. The 13th is on the pay in force when it is paid (art. 33, 'retribuzione globale di fatto percepita'): a stretch that has ended is not in it. The days of ferie do not change, and those taken in the stretch are paid at its level. No notice when the level is acquired: the caller states it after 45 days of actual service (operai and intermedi) or three months (impiegati and quadri, periods added up within 8 months, 12 for F and G); the days in place of an absent worker who keeps the job do not count.
    

## Raw data

The contract file this page is generated from: [`agreement/chimica-affini-pmi-unionchimica.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/chimica-affini-pmi-unionchimica.json).

## Usage example

```python
--8<-- "docs/examples/agreement/chimica-affini-pmi-unionchimica/example.py"
```
