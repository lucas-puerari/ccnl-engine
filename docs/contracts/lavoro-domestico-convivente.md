# CCNL Lavoro Domestico — DOMINA/FIDALDO/ASSINDATCOLF (conviventi)

| | |
|---|---|
| **CNEL code** | `H501` |
| **Sector** | lavoro domestico |
| **Family** | `lavoro-domestico` |
| **Tax sector** | `lavoro-domestico` |
| **Last renewal** | 2026-01-01 |
| **Workers (est.)** | ~900k |
| **Ruleset version** | `2026.3` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - DOMINA — Associazione Nazionale Famiglie Datori di Lavoro Domestico
    - FIDALDO — Federazione Italiana Datori di Lavoro Domestico
    - ASSINDATCOLF — Associazione Nazionale dei Datori di Lavoro Domestico
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTUCS-UIL
    - FEDERCOLF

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

9 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 47 verified / 16 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-01-01 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2026-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-12 | claude-opus-5-5 (ai) | Every payable rule of the file: minimums, hourly divisor, additional months, seniority, Cas.Sa.Colf, overtime, absences, leave and the accrual of the tredicesima, read in the signed text of 28 October 2025 and its 2026 table (p. 59); the sickness rule of Art. 27 stays derived (readings in its transformation). | corrected | Overtime: the file held 10% and 20%; Art. 15 c. 3 sets 25% by day, 50% by night and 60% on a holiday or Sunday. The 20% of Art. 14 c. 6 is the supplement of ordinary night work, not of overtime.<br>accrual_rule was missing: chiarimento a verbale 4 counts a fraction of a month of at least 15 calendar days as a whole month.<br>Citations moved from the DOMINA table and section labels without page to the signed text with page and quote.<br>Seniority of levels D and D super: the file held 4% of the minimum without the indennità di funzione (56.18, 58.99); Art. 34 c. 2 a) makes the indennità part of the retribuzione minima contrattuale on which Art. 37 c. 1 computes the 4%: 64.49 and 67.30.<br>Tabella A, the indennità di funzione and Tabella F match the signed table (p. 59) and the DOMINA table of 2026. |
| 2026-10-16 | claude-opus-5-5 (ai) | Limitation hourly_inps_bracket_unvalidated: the band of the hourly INPS contribution up to 24 weekly hours against the worked quarters of a signatory of the CCNL (DOMINA) and INPS circ. 9/2026. | flagged | INPS circ. 9/2026 downloaded again on 2026-10-16: same sha256 as the bundle, no rectification in the text; the 2026 amounts of the file stand.<br>DOMINA states that the paga oraria effettiva includes the hourly share of the tredicesima and prints four quarters of 2026 (13 weeks): colf 10 h at 8.00 an hour, 1.70, 221.00 (worker 55.90); colf 10 h at 9.00, 1.92 because 9 x 13 / 12 = 9.75 is above 9.61, 249.60 (62.40); colf 25 h, 1.24, 403.00 (100.75); badante convivente 54 h, 1.24, 870.48 (217.62). The engine's effective pay and band match all four (tests/mutation/ccnl_engine/contribution/domestic/services/test_effective_hourly_pay.py::test_the_band_of_the_published_quarters_of_a_signatory): the raise by 13/12 is validated.<br>Still unvalidated, so the limitation stays: the share of board and lodging in the effective pay of a convivente up to 24 weekly hours. DOMINA states it ('per chi ha vitto e alloggio, il loro valore convenzionale'), as the engine computes it, but prints no worked case with board and lodging, and no worked example of a convivente up to 24 hours was found. |
| 2026-11-01 | claude-opus-5-5 (ai) | The accrual of the ferie and their indemnity at the end of the employment, Art. 17 and Chiarimenti a verbale (PDF pp. 29-30, 56). | corrected | Art. 17 c. 9 and Chiarimenti point 4: twelfths for each month of service, a month of 15 days or more whole: work_rules.leave_rules.ferie_accrual. Art. 17 c. 6: a day of ferie is paid 1/26 of the monthly pay, read as the indemnity of a day left: work_rules.leave_rules.termination. Found by a delegated search, read again in the PDF text layer. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 34 cc. 3, 4, 7 (PDF pp. 44-45) and the Tabelle H, I, L of the minimi from 1 January 2026 (PDF p. 59), text layer. | corrected | Tabella H: B super baby sitter 138.54 a month (live-in), 97.06 (Tabella B workers), 0.84 an hour; Tabella I: C super and D super assisting more than one non self-sufficient person 119.66 a month, 0.70 an hour; Tabella L: B, B super and C super with the UNI 11766:2019 certification 30.27 a month: role allowances of the levels of this ruleset. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 34 cc. 3, 4, 7 and the Tabelle H, I, L (PDF pp. 44-45, 59) against the role allowances, by a separate model session. | corrected | Confirmed the amounts, levels and roles of the Tabelle H, I and L.<br>Corrected: the quotes now hold the article text alone (the table amounts are in the transformation); the certification needs a copy handed over; the allowance of c. 7 is absorbed by any better treatment received overall, not only a superminimo. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 34 cc. 3, 4, 7 (PDF pp. 44-45) against caller-gated role allowances and offsets. | corrected | Role-gated monthly allowances work; independent eligibility checks and automatic offsets remain outside the model. |
| 2026-11-09 | claude-opus-5-5 (ai) | INPS circolare 9/2026 table A (PDF p. 3) and published DOMINA quarters against the existing domestic rate test. | confirmed | The example-validation gap was already closed by four published DOMINA quarters in the bundled mutation test. |
| 2026-11-14 | gpt-6-sol (ai) | Proposed proportional scaling of Tabella A for a convivente below 54 agreed hours, against art. 14 of the CCNL and art. 7 D.Lgs. 81/2015; text layer. | flagged | Art. 14 c. 1 makes the agreed hours the normal ones with 54 as a maximum; art. 7 c. 2 names no comparator, so linear scaling on 54 hours is not established: the note stays a declared residual. |
| 2026-11-15 | claude-opus-5-5 (ai) | Night, holiday, Sunday-holiday, travel and shift rules of the CCNL of 28 October 2025 (artt. 14 c. 6, 16, 33, 34 c. 2; chiarimenti a verbale 1 and 5) against the Cas.Sa.Colf text; text layer. | corrected | The hourly base of the supplements is the retribuzione globale di fatto, with the board and lodging value (chiarimento 5): verified, with the existing divisor of art. 14 and chiarimento 1.<br>Art. 14 c. 6 pays 20% on ordinary night hours; art. 16 c. 3 pays the holiday hours on top of the day's pay at +60%; art. 16 c. 4 pays 1/26 of the monthly global pay for a holiday on a Sunday, the ex holidays of L. 54/1977 being compensated (c. 5).<br>Art. 33 binds the live-in worker of art. 14 c. 1 only: a diaria of 20% of the daily minimum, none when the hiring letter provides for the travel. No article organises shift work. |
| 2026-12-05 | claude-opus-5-5 (ai) | The residual part_time_scaling, settled by the maintainer decision of 2026-12-05. | corrected | Fewer agreed weekly hours than 54 proportion Tabella A linearly on the hours, as a part time against the 54-hour full time (maintainer decision of 2026-12-05). |
| 2026-12-13 | gpt-6-sol (ai) | Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked. | corrected | - R1 — **MATCH**: 26 days, monthly twelfths, >=15 days, 1/26 daily valuation; termination valuation derived from linked clauses. - R2 — **MATCH**: 2026 H/I/L €138.54/€119.66/€30.27, gates and absorption flags; other fixed allowances also agree. - R3 — **MISMATCH**: `coverage.notes` incorrectly denies automatic offset and asks for already-net individual pay; engine now offsets supplied elements automatically; allowances match. - R4 — **MISMATCH**: recorded DOMINA HTML SHA differs (`0df958…` vs downloaded `5ef688…`); live 2026 band rates and all four quarter examples MATCH. - R5 — **UNVERIFIABLE** against Cas.Sa.Colf PDF (HTTP 526, zero bytes); Assindatcolf corroborates positive clauses but does not conclusively establish negative shift claim or an express travel-TFR rule.<br>Corrected: the note on the allowances of art. 34 now says the engine offsets them against the individual elements the caller states; the DOMINA page hash refreshed (its 2026 examples unchanged). Where the Cas.Sa.Colf PDF was unreachable (HTTP 526), the Assindatcolf edition of the same CCNL confirmed the rates, holidays and allowances.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 7 to 6, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes). With them go 2 of the 5 ids of rechecks, whose list the entry no longer covers: 2026-11-09-ai-domestic-role-audit, 2026-11-09-ai-domestic-band-audit. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of art. 40 c. 1 by weekly hours and service, its halving on resignation, and the suspension by sickness (art. 27 c. 10) and work injury (art. 29 c. 8), against the signed CCNL of 28 October 2025. | confirmed | Art. 40 c. 1 (PDF pp. 45-46): 15/30 days from 25 weekly hours, halved on resignation; 8/15 days below 25 hours.<br>Art. 27 c. 10: 'La malattia in periodo di prova o di preavviso sospende la decorrenza degli stessi'; art. 29 c. 8: 'L'infortunio e la malattia professionale in periodo di prova o di preavviso sospendono la decorrenza degli stessi'.<br>Chiarimento a verbale 4 (PDF p. 56): a part month of 15 calendar days or more counts as a whole month in the service that selects the band. |
| 2026-12-22 | claude-opus-5-6 (ai) | Weekly rest and Sunday work (art. 13), the first three days of a work injury (art. 29), the ferie left at the end of the employment (art. 17) and the board and lodging in the termination indemnities, against the signed CCNL of 28 October 2025. | corrected | Art. 13 c. 4 (PDF p. 23): Sunday work at 60% with an equal unpaid rest the next day; no band held it before.<br>Art. 13 c. 2 (PDF p. 23): work in the 12 hours of non-Sunday rest at 40%. A rest_day OvertimeEvent took the 60% of the holiday band until now.<br>Art. 29 c. 6 (PDF p. 40): the first three days of an injury in full; the bundle held no injury rule and paid 60%.<br>Art. 17 c. 6 with chiarimento a verbale 5 (PDF pp. 29, 56) and art. 2121 c. 3 c.c.: the ferie left and the notice indemnity left out the EUR 199.80 of board and lodging; the engine now counts a benefit in kind of the retribuzione globale di fatto.<br>The coverage note on the notice cited art. 24 c. 5 for the resignation in the protected period: the clause is art. 25 c. 5. |
| 2026-12-22 | claude-opus-5-6 (ai) | The leaves INPS pays (arts. 21 and 25), the unpaid parental leave, the tredicesima of a work injury (arts. 29 and 39), the notice of new parents, of the probation and of housed workers (arts. 12, 25 and 40), the diaria (art. 33), against the signed CCNL of 28 October 2025 and Normattiva. | corrected | D.L. 663/1979 art. 1 c. 6, D.P.R. 1403/1971 art. 4 and CCNL art. 21 c. 4: INPS pays domestic workers the maternity, paternity and gender-violence indemnities itself. The run posted them as advanced by the family until now.<br>Art. 25 c. 7 (PDF p. 36): the leave of four months after the maternity leave is unpaid and accrues nothing; the run paid the INPS parental indemnity of 30%, which does not reach domestic work.<br>Art. 39 c. 3 with art. 29 cc. 1-2 (PDF pp. 40, 45): the tredicesima of a work injury stops after 10, 45 or 180 days by seniority.<br>Art. 25 c. 5 (PDF p. 36) with D.Lgs. 151/2001 arts. 55 and 62: a resignation in the protected period owes no notice either way; the run charged the family the indemnity of a dismissal.<br>Art. 40 c. 2 (PDF p. 46) and art. 12 c. 4 (PDF p. 23): the doubled notice after the maternity leave and the three days within the probation were not held.<br>Art. 40 c. 3 (PDF p. 46): 30 and 60 days of notice for a worker housed with the family in an independent dwelling.<br>Art. 33 c. 2 with art. 34 c. 2 a) (PDF p. 42): the diaria of the levels D and D super left out the indennità di funzione, which their minimum comprises. |
| 2026-12-23 | claude-opus-5-6 (ai) | The night assistance, the night presence, the relief carers, the transfer and the holidays of the hourly worker (arts. 10, 11, 14, 16 and 32, Tabelle D, E and G) against the signed CCNL of 28 October 2025. | corrected | Arts. 10, 11 and 14 c. 9 with Tabelle D, E and G (PDF pp. 21, 22, 26, 59): the night assistance, the night presence and the relief carers had no level.<br>Art. 14 c. 6 (PDF p. 26): the 20% of night work leaves out the workers of arts. 10 and 11.<br>Art. 16 c. 2 (PDF p. 28): the worker by the hour is paid a holiday on a day without hours too.<br>Art. 32 c. 2 (PDF p. 41): the diaria of a transfer, 20% of the global pay of the first 15 days, was not held. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the tables on the page image (p. 59) and of arts. 10, 11, 12 c. 4, 14, 16, 25, 29, 32 to 34, 39, 40 and 41, with D.Lgs. 151/2001 arts. 55 and 62 and D.L. 663/1979 art. 1 on Normattiva. The model was asked what each says and leaves open, without the reading of this file; every difference was then looked up on the page. | flagged | Confirmed cell by cell on the image of p. 59: Tabelle A, D, E, F, G, H, I and L.<br>Confirmed: the five or eight hours a day of arts. 10 c. 3 and 11 c. 3 are set for the contributions alone; the articles name no weekly hours nor an hourly pay, so 48 and 30 hours stay an open reading.<br>Open: art. 40 c. 3 does not say whether its 30 and 60 days hold for a resignation, nor whether c. 2 doubles them after a maternity leave; the 50% of c. 1 may reach the table under 25 hours.<br>Open: art. 32 c. 2 says 'giorni' alone, not calendar or working days, and no clause puts its diaria in the TFR or leaves it out. Its 15 days are those of the assignment: a transfer stated in two events does not have them twice.<br>Open: D.Lgs. 151/2001 art. 62 c. 1 lists the articles for domestic work without art. 55 and does not exclude the others, so the indemnity of a dismissal on a protected resignation is not settled by the text. |
| 2026-12-23 | claude-opus-5-6 (ai) | The corrections of the independent recheck: the unpaid absence of a worker with board and lodging, the notice of a housed worker, and the readings the text leaves open (arts. 19, 32 and 40), against the signed CCNL of 28 October 2025. | corrected | The unpaid absence (art. 19 c. 6, PDF p. 32; chiarimento a verbale 1, PDF p. 56): the deduction took the value of board and lodging in kind from the cash pay.<br>Art. 32 c. 2 (PDF p. 41): the provenance gave 'calendar days' as the text of chiarimento 2, which explains another phrase of the contract; it is a reading. |
| 2026-12-23 | claude-opus-5-6 (ai) | The taxes of the TFR a household pays: art. 41 c. 1 of the signed CCNL of 28 October 2025 (PDF p. 47), art. 11 D.Lgs. 47/2000 and art. 23 D.P.R. 600/1973 on Normattiva, text in force on 2026-06-01. | corrected | The TFR settlement asked for the facts of a separate taxation the household does not withhold, and blocked.<br>It took 17% off the revaluation of the year: art. 11 c. 4 D.Lgs. 47/2000 has the worker pay it with the tax return. |
| 2026-12-23 | claude-opus-5-6 (ai) | The advance on the TFR of art. 41 c. 2, against the signed CCNL of 28 October 2025 (PDF p. 47) and art. 2120 c.c. on Normattiva. | confirmed | Open: the text does not say how the revaluation of the year treats an advance; the general criterion favourable to the worker gives it the months before its payment. |
| 2026-12-23 | claude-opus-5-6 (ai) | The work asked for in a night of presence: arts. 11 c. 2, 13 c. 4, 14 c. 6 and 16 c. 3 and Tabella C of the signed CCNL of 28 October 2025 (PDF pp. 22, 23, 26, 28 and 59). | corrected | The work was not computed: an OvertimeEvent on level PRESENZA_NOTTE paid it at the pay of the presence with the premiums of overtime, outside the TFR, against art. 11 c. 2.<br>Open: the text does not name the premiums due; the reading favourable to the worker pays the 20% of the hours between 22 and 6 (17.88 EUR for two hours at level BS, 14.90 without it). |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and premiums in the TFR base: art. 41 c. 1 of the signed CCNL of 28 October 2025 (PDF p. 47). | corrected | Every overtime and premium stayed out of the TFR base, with a notice, while art. 41 c. 1 takes the whole pay received in the year. |
| 2026-12-23 | claude-opus-5-6 (ai) | The rows of the census still open, against the signed CCNL of 28 October 2025, the 2026 table and minutes on the site of the Ministero del Lavoro and the notes of Laborfonds. | corrected | Art. 15 c. 3: 60% is due on overtime of a Sunday too; the band covered the kind holiday alone, so an event of kind sunday took the 25% and one of kind night_sunday the 50%.<br>Reading, not settled by the text: overtime by night on a holiday or a Sunday takes 60%, not 50%.<br>Art. 52 c. 2 and the Laborfonds sheet give the same 1% and 0.55% on the TFR pay. The act that admits the domestic workers to the fund was not found; the sheet cites the CCNL of 20 February 2014.<br>The minimi of 2026 in the file are those of the table the Ministero del Lavoro publishes with the minutes of 11 February 2026, signed under art. 38 c. 2.<br>Pages 27, 32, 46 and 53 of the CCNL, the table, the minutes and p. 71 of the Laborfonds sheet read as page images; the sheet of the costs too. |
| 2026-12-23 | claude-opus-5-6 (ai) | The points a separate reading of the signed CCNL of 28 October 2025 left open: the tredicesima in a long sickness, a shared job, the resignation in the protected period and the readings not yet declared. | corrected | Art. 39 c. 3 ends the tredicesima with the job protection in a sickness as in an injury: the sick days past the comporto accrued it.<br>Art. 8 c. 4: a live-in worker who shares a job is paid the share of the hours of the job, which the run now reads from SharedWeeklyHours.job_hours.<br>Art. 25 c. 1 with D.Lgs. 151/2001 art. 55 c. 1 gives the resignation in the protected period the notice indemnity; by the other reading, applied until now, art. 62 c. 1 does not list art. 55 and nothing is owed.<br>Readings declared with both amounts: the days of a transfer, the rateo in the notice indemnity, board and lodging, the allowances of art. 34.<br>The fee of Laborfonds, 2.58 each, rested on the sheet in force from 1 November 2026: the sheet in force from 1 July 2025 (p. 1, an Internet Archive copy) and the accounts of 2025 (PDF p. 62), read as page images, have the same amount. The months between are inferred.<br>Pages 22, 32, 36, 38, 40, 41, 45, 46 and 56 of the CCNL read as page images, the others from its text; arts. 55 and 62 of the decree on Normattiva, text in force (https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2001-03-26;151~art55). |
| 2026-12-23 | gpt-6-sol (ai) | Recheck by a separate model in eleven parts, each with its pages of the CCNL and the laws, and no value of this file: hours; night and special work; holidays and leave; absences; end of the job; pay and allowances; contributions; pension fund and 2027; sickness and notice; other readings; the sum on joining the fund. Each difference was then read on the page image by the process that keeps this file. | corrected | The first eight parts found the tredicesima of a sickness past the job protection and the share of the hours of a job, and the source of the fund fee, in force only from November 2026: corrected in 2026-12-23-ai-domestic-recheck-fixes. The last three read those points again and give the same amounts.<br>Same amounts: pay tables (Tabella B, level B: 702,35 on the printed CCNL, settled at 702,25 by the table signed on 11 February 2026), overtime and night bands, leave, sickness, injury, notice, TFR and its advance, INPS and Cassacolf contributions, 1% and 0.55% to the fund, 2.58 each on joining.<br>The reader prefers, on a text that leaves it open: no 10% on the fee of the employer; days of 1/26 for the transfer; the baby-sitter allowance once for each child; two payments for a holiday on a Sunday of an hourly worker, which its first reading paid once. The notes declare them with their amounts. Fifteen days of transfer at 1/26 are more than the pay of the period, of which art. 32 c. 2 takes the 20%; for the Sunday of the hourly worker the signatory Assindatcolf (21 September 2026) states the sixth of the week alone.<br>A protected resignation: the reader chooses the indemnity, 15 days and not doubled, and names the reading by which nothing is owed.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 16 to 15, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes). With them go 11 of the 11 ids of rechecks, whose list the entry no longer covers: 2026-12-16-ai-domestic-notice, 2026-12-22-ai-domestic-rest-injury-leave, 2026-12-22-ai-domestic-direct-benefits, 2026-12-23-ai-domestic-night-tables, 2026-12-23-ai-domestic-recheck, 2026-12-23-ai-domestic-tfr-tax, 2026-12-23-ai-domestic-tfr-advance, 2026-12-23-ai-domestic-presence-work, 2026-12-23-ai-domestic-supplement-tfr, 2026-12-23-ai-domestic-open-rows, 2026-12-23-ai-domestic-recheck-fixes. |
| 2026-12-23 | claude-opus-5-6 (ai) | The tredicesima of a maternity leave, paid whole: the choice, the other reading and its amount. | corrected | Art. 39 c. 3 (PDF p. 45) accrues the tredicesima in the maternity 'per la parte non liquidata dagli enti preposti' and gives no rule to take a part off. The maintainer chose the whole amount on 23 December 2026; the amounts do not change.<br>D.P.R. 1403/1971 arts. 4 and 5 read on Normattiva, text in force (https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1971-12-31;1403~art4 and https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1971-12-31;1403~art5). |
| 2026-12-23 | gpt-6-sol (ai) | The tredicesima in a compulsory maternity leave and in an injury, read by a separate model on the pages of the CCNL and the laws, with no value of this file. The one difference was then read on the page image by the process that keeps this file. | confirmed | Same reading of the accrual: five months of maternity leave are five twelfths, also when the contract ends in the leave or after it.<br>The reader has the household pay what the public body has not paid as tredicesima, and takes nothing off without proof of such an amount: no text it was given separates it, and D.P.R. 1403/1971 art. 5 says only that the conventional pay holds a share. The file pays the whole, as the maintainer chose, and declares the other reading.<br>The estimate of the INPS share is the same as here (one thirteenth, 26 days a month): 446.40 at 54 weekly hours, 330.67 at 40, 248.00 at 30. The reader calls it a hypothesis and not a rule.<br>An injury: the same words, up to the end of the job protection; the part of INAIL is not quantified.<br>One difference, settled on the text: the reader took board and lodging for 26 days a month (173.16). Its pages did not include art. 36 c. 3 (PDF p. 44), which sets 30: 'I valori mensili si ottengono moltiplicando per 30 quelli giornalieri', 199.80. No amount changes.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 1 to 1, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes). The entry read one note, on the tredicesima in the maternity leave: the list names it. With them go 1 of the 1 ids of rechecks, whose list the entry no longer covers: 2026-12-23-ai-domestic-maternity-thirteenth. |
| 2026-12-24 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | One hour of absence, until now refused without AbsenceEvent.hourly_rate, deducts 1/234: 8.05 at level DS in April 2026.<br>Declared as our reading: no clause stops the hours of a date at the day; the other reading and its amount are in the note of the rule. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | confirmed | MATCH: from the chiarimento a verbale 1 (p. 56) the hour is the monthly pay over the weekly hours x 52 / 12: on 1,720.00 and 40 hours it finds 9.92 for one hour, 29.77 for three and 79.38 for eight, and 66.15 for the day.<br>MATCH: 54 weekly hours are 234 a month: on 1,884.32 it finds 8.05 for one hour, 24.16 for three and 72.47 for the day.<br>DIFFERS, declared: it lists as possible the hour as an eighth of the 26th, 8.27 on 1,720.00, and says that no page prints it.<br>MATCH: no clause it read prices an unpaid absence of some hours, and none stops the hours of a date at the day or says which of the two amounts applies: both are declared in the file as our reading. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: domestic-recheck (12 packets, 95 questions; blind); the 180 days of the INPS (1 packet, 6 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. | corrected | levels and parameters.seniority_increments: the hourly rates and the 4% were read; the monthly amounts are derived from them.<br>Readings that the second model contradicts and the file keeps, declared; open: note 17: 365 days 'decorrenti dall'evento'; the file ends them on the sick day; declared in the rule; note 13: the TFR base holds board and lodging for every live-in worker; the text ties it to who takes them; note 28: reading decided by the maintainer; declared.<br>Words corrected on 26 December 2026, no value changed: note 15: first sentence reversed: the value is owed for the days it is not taken (arts. 17, 18, 27, 29). The rest of the note and the pay are right; note 21: omits the +30.00 from 1 January 2027 (BS, in proportion for the others), printed on p. 47. A run of 2027 is not payable, so no amount goes out.<br>Every note was read: a reading of ours counts as read when the second model had the clause and said whether its words allow it. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `DS_RIPOSI` | Livello D super, sostituto nei riposi dei titolari dell'assistenza (art. 14 c. 9, Tabella G) | € 2,515.50 | 2026-01-01 |
| `CS_RIPOSI` | Livello C super, sostituto nei riposi dei titolari dell'assistenza (art. 14 c. 9, Tabella G) | € 2,084.94 | 2026-01-01 |
| `PRESENZA_NOTTE` | Livello unico, presenza notturna d'attesa tra le 21 e le 8 (art. 11, Tabella E) | € 811.09 | 2026-01-01 |
| `DS_NOTTE` | Livello D super, assistenza notturna discontinua tra le 20 e le 8 (art. 10, Tabella D) | € 1,695.99 | 2026-01-01 |
| `CS_NOTTE` | Livello C super, assistenza notturna discontinua tra le 20 e le 8 (art. 10, Tabella D) | € 1,372.91 | 2026-01-01 |
| `BS_NOTTE` | Livello B super, assistenza notturna discontinua tra le 20 e le 8 (art. 10, Tabella D) | € 1,211.38 | 2026-01-01 |
| `DS` | Level DS — senior caregiver / household manager with seniority | € 1,474.73 | 2026-01-01 |
| `D` | Level D — senior caregiver / household manager | € 1,404.51 | 2026-01-01 |
| `CS` | Level CS — specialised domestic worker with seniority | € 1,193.84 | 2026-01-01 |
| `C` | Level C — specialised domestic worker / assistant caregiver (badante) | € 1,123.63 | 2026-01-01 |
| `BS` | Level BS — qualified domestic worker with seniority | € 1,053.39 | 2026-01-01 |
| `B` | Level B — qualified domestic worker (colf qualificata) | € 983.16 | 2026-01-01 |
| `AS` | Level AS — domestic worker with seniority qualification | € 958.55 | 2026-01-01 |
| `A` | Level A — entry-level domestic worker (colf generica) | € 908.10 | 2026-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 7 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 36.32 |
| `AS` | € 38.34 |
| `B` | € 39.33 |
| `BS` | € 42.14 |
| `C` | € 44.95 |
| `CS` | € 47.75 |
| `D` | € 64.49 |
| `DS` | € 67.30 |
| `BS_NOTTE` | € 48.46 |
| `CS_NOTTE` | € 54.92 |
| `DS_NOTTE` | € 67.84 |
| `PRESENZA_NOTTE` | € 32.44 |
| `CS_RIPOSI` | € 83.40 |
| `DS_RIPOSI` | € 100.62 |

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! warning "lavoro-domestico-convivente/tranches_from_2027 · base_salary · impact yes · awaiting_publication"
    SINGLE PERIOD 2026-01-01. Pre-2026 tranches out of scope. Post-2026 CCNL 2025-2028 tranches not yet modelled: +30 on BS convivente from Jan 2027, +15 from Jan 2028, +15 from Sep 2028 (other levels proportional — exact amounts require official ASSINDATCOLF/DOMINA table for those periods).

    **Applies when:** `base_salary` applies; from 2027-01-01.

    **Remediation:** Add the 2027 and 2028 tranches from the official ASSINDATCOLF/DOMINA tables.

!!! note "lavoro-domestico-convivente/seniority_frozen_at_2026 · seniority · impact unknown · resolved"
    SENIORITY: Art. 37 c. 1 (p. 44) gives 'un aumento del 4% sulla retribuzione minima contrattuale' every two years, at most 7; the minimum includes the indennità di funzione of levels D and D super (Art. 34 c. 2 a). The amounts are stored per minimum period, and a test holds them at 4% of every minimum, so a new ISTAT minimum fails until its increments are added.

    **Applies when:** `seniority` applies; from 2027-01-01.

    **Remediation:** Resolved: art. 37 read on 2026-11-15; the 4% share is enforced by tests/knowledge/ccnl_engine/seniority/test_domestic_seniority_share.py.

!!! note "lavoro-domestico-convivente/hourly_inps_bracket_unvalidated · inps_employer · impact unknown · resolved"
    INPS BAND: the engine chooses the band of up to 24 weekly hours on the paga oraria effettiva of INPS (circ. 9/2026; INPS page Contributi e agevolazioni fiscali per chi assume un lavoratore domestico): the monthly pay with board and lodging over the hours of the employment (weekly hours x 52 / 12), raised by the tredicesima (x 13 / 12). The caller must still state the actual monthly pay and contributable hours.

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved: the effective hourly pay and rate selection match the published 2026 worked quarters of CCNL signatory DOMINA.

!!! note "lavoro-domestico-convivente/board_lodging_substitute · base_salary · impact unknown · resolved"
    The cash indennità sostitutiva of board and lodging is owed for the days on which the convivente does not take them: ferie (Art. 17 c. 7), sospensioni extraferiali (Art. 18 c. 1), congedo matrimoniale (Art. 24 c. 2), malattia and infortunio outside hospital (Art. 27 c. 9, Art. 29 c. 7). The request states those days with BoardLodgingEvent, and the engine pays the value in kind over 30 for each of them.

    **Applies when:** `base_salary` applies; run kind in regular, termination.

    **Remediation:** Resolved: BoardLodgingEvent states the days without board and lodging of the month; the engine pays the value in kind over 30 times the days (Art. 36 c. 3).

!!! note "lavoro-domestico-convivente/extra_month_hours · assistance_contribution · impact unknown · resolved"
    The INPS and Cas.Sa.Colf contributions of the tredicesima are paid on the hours of the year: INPS bands them on the paga oraria effettiva, which spreads the tredicesima over the hours (INPS, scheda "Contributi e agevolazioni fiscali per chi assume un lavoratore domestico", sha256 c24c2b4d...: "la tredicesima mensilità (gratifica natalizia), ripartita per ore"), and Cas.Sa.Colf charges the hours of the same quarterly INPS bollettino (Cas.Sa.Colf, "Versamento contributi", text sha256 56f318e6...: "La quota dei contributi si calcola moltiplicando il numero di ore retribuite nel trimestre per 0,06€"; Regolamento Lavoratori art. 5, text sha256 b8612cf6...: "codice F2 (FONDO COLF) all’interno del bollettino trimestrale dell’INPS"). A tredicesima run charges neither.

    **Applies when:** `assistance_contribution` applies; run kind in thirteenth.

    **Remediation:** Resolved: an extra-month run charges no INPS and no Cas.Sa.Colf hours; the regular runs of the year carry them (review of 2026-11-16).

!!! note "lavoro-domestico-convivente/oncological_comporto · sickness · impact unknown · resolved"
    Art. 27 c. 6: the comporto is 50% longer for an oncological illness certified by the ASL. The sickness bands carry it (serious_comporto_days 15, 68 and 270 days, the periods of c. 4 raised by 50%) and apply it when the episode states SicknessEpisode.serious_illness.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: the bands carry the comporto of an oncological illness (serious_comporto_days 15, 68 and 270 days, the periods of c. 4 raised by 50%), applied when the episode states SicknessEpisode.serious_illness; 45 x 1.5 = 67.5 is read as 68, the 68th day being still in part within the period.

!!! note "lavoro-domestico-convivente/sick_board_lodging · sickness · impact unknown · resolved"
    Art. 27 c. 9: the conventional value of board and lodging is added to the sick pay only when the worker is not in hospital or in the employer's home. The sick pay is thirtieths of the cash monthly pay, without the value in kind; the sick days spent elsewhere are stated with BoardLodgingEvent, which pays that value in cash. BoardLodgingEvent pays the whole daily value, 6.66, on the days at 50% too: 66.60 for ten days. The other reading halves it on the first three days, 56.61.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: the sick pay leaves the value in kind out, and BoardLodgingEvent pays it for the sick days outside hospital and the employer's home.

!!! warning "lavoro-domestico-convivente/annual_minimi_not_updated · base_salary · impact yes · awaiting_publication"
    ANNUAL MINIMI: the minimi of the CCNL are updated every year from 1 January by the Commissione nazionale (Art. 38, ISTAT variation of the consumer prices); the bundle holds the table of 2026. Art. 55 c. 1 (PDF p. 47) also prints the increases of the renewal: for level B super of Tabella A 30.00 from 1 January 2027, 15.00 from 1 January 2028 and 15.00 from 1 September 2028, in proportion for the other levels and tables. They are not in the bundle, since the amounts of 2027 depend on the ISTAT variation too. The text asks the new amounts from 1 January 2027: until the table of 2027 is published and added, a run of 2027 shows those of 2026 and is not payable. The hourly values of work_rules.presence_work (Tabella C, art. 11 c. 2) are those of the 2026 table too.

    **Applies when:** `base_salary` applies; from 2027-01-01.

    **Remediation:** Add the minimi of 2027 set by the Commissione nazionale with their source, and the 2027 hourly values of Tabella C in work_rules.presence_work, then remove this note.

!!! note "lavoro-domestico-convivente/art34_role_conditions · base_salary · impact yes · resolved"
    Art. 34 cc. 3, 4, 7: the engine pays the level-specific allowances only while the caller states the qualifying roles. It cannot independently verify a child's age, the number of persons assisted, or certification validity, written notice and delivery of its copy. When the caller states the individual elements (an absorbable superminimo, or the better treatment received overall), the engine offsets the allowances against them as art. 34 allows (cc. 3-4 against an absorbable individual superminimo, c. 7 against any individual element); it does not infer a better treatment the caller does not state. The baby-sitter allowance is paid once, EUR 138.54 a month, whatever the number of children: c. 3 speaks of 'ciascun bambino assistito', and the other reading pays it twice for two children under six.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: the allowances of art. 34 are paid while the caller states the role (Employment.roles: baby_sitter_under_6 until the child is six, assistenza_piu_non_autosufficienti, certificazione_uni_11766 while valid and communicated in writing), facts of the employment the engine cannot see; the individual elements of the worker absorb them: the absorbable superminimi for cc. 3-4 ("assorbibile da eventuali superminimi individuali di miglior favore", c. 5 keeping whole the treatment "ad personam non assorbibile"), every better treatment for c. 7 ("assorbibile da eventuali trattamenti retributivi di miglior favore complessivamente percepiti") (review of 2026-11-16).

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
| https://associazionedomina.it/wp-content/uploads/2026/02/TABELLA-minimi-retributivi-2026.pdf | tabella_retributiva | 2026-01-01 | [↗](https://associazionedomina.it/wp-content/uploads/2026/02/TABELLA-minimi-retributivi-2026.pdf) |

??? note "Coverage notes"
    SALARY MODEL: conglobated retribuzione globale (Tabella A, lavoratori conviventi, art. 14 c. 1 lett. a CCNL of 28 October 2025). Values of 2026 from the table of the Commissione nazionale signed on 11 February 2026 and published by the Ministero del Lavoro.
    
    TAX SECTOR: lavoro-domestico (TaxSector.LAVORO_DOMESTICO). Flat per-hour INPS contributions from INPS Circ. 9/2026. A household employer is not a withholding agent: it is not among the sostituti d'imposta of art. 23 c. 1 D.P.R. 600/1973 (art. 33 c. 1 D.Lgs. 33/2025 from 2027), so the engine withholds no IRPEF or surtax and pays no trattamento integrativo, ulteriore detrazione or somma esente.
    
    HOURLY DIVISOR: 234 = 54 x 52 / 12: 54 h/week contractual maximum for conviventi (Art. 14 c. 1 lett. a CCNL 28/10/2025) and monthly pay = hourly pay x weekly hours x 52 / 12 (chiarimento a verbale 1). Convivente and non-convivente are independent pay scales (different tables, different hourly divisors).
    
    ADDITIONAL MONTHS: 13 (tredicesima mensilita, Art. 39 CCNL 28/10/2025). The CCNL names no quattordicesima.
    
    SENIORITY: biennale (24 months), maximum 7 scatti (Art. 37). Per-level amounts = 4% of the retribuzione minima contrattuale of Tabella A; for levels D and D super it includes the indennità di funzione (Art. 34 c. 2 a): 4% x (1,404.51 + 207.69) = 64.49 and 4% x (1,474.73 + 207.69) = 67.30. Amounts frozen at 2026 values: future ISTAT tranches require a manual update.
    
    APPRENTICESHIP: none. The CCNL of 28 October 2025 has no apprenticeship: no title, duration or pay for it.
    
    D/DS INDENNITÀ DI FUNZIONE: 207.69 EUR/month (Art. 34 CCNL) for levels D and DS only. Modelled as fixed_allowance (no role restriction — applies to all workers at those levels). The amount is that of the table of the Commissione nazionale of 11 February 2026.
    
    CNEL CODE: H501, archive of the CNEL, deposit 245143 (CCNL of 28 October 2025) and deposit 245798 (table of the minimums of 2026).
    
    LIVELLO UNICO: the 811.09 of Tabella E is the monthly pay of the presenza notturna (art. 11), carried by the level PRESENZA_NOTTE. It is no level of Tabella A.
    
    BOARD AND LODGING: every level carries the allowance vitto_alloggio, the valore convenzionale of board and lodging provided in kind (Art. 36 c. 3, Tabella F 2026: 2,33 + 2,33 + 2,00 per day, x 30 = 199,80 per month: 'I valori mensili si ottengono moltiplicando per 30 quelli giornalieri', PDF p. 44). A regular run pays no cash for it and counts it in the TFR base (Art. 41 c. 1); the tredicesima pays it in cash (Art. 39 c. 1, chiarimento a verbale 5). It is not reduced for reduced hours (Art. 14 c. 2: intera retribuzione in natura). A shared job (Art. 8): each worker keeps the whole value, right when both live in: level B at 30 of 54 hours has 746.00 of tredicesima and 55.26 of TFR a month. Scaled by the hours, the other reading, they are 657.20 and 48.68. The run is not told who lives in: a worker who does not is owed no such value.
    
    CAS.SA.COLF: contributi di assistenza contrattuale of Art. 54 c. 2, 0,06 EUR per paid hour, 0,02 withheld from the worker and 0,04 paid by the employer, charged on the contributable hours of the run. A published example agrees to the cent (Centro Fiscale, a tax consultancy, https://centrofiscale.com/busta-paga-badante-come-leggerla/, sha256 b8e44b7dfa383db8f2be5c70586ebeb28258017102c4f071dbe243b48c931a74, 22 November 2026): CS, 54 hours, one seniority increment, 234 hours: gross 1241.59, INPS 72.54 and Cas.Sa.Colf 4.68 of the worker, net 1164.37, 217.62 and 9.36 of the employer.
    
    SICKNESS (Art. 27): INPS pays no indemnity to domestic workers; the employer pays 50% of the retribuzione globale di fatto up to the third day and 100% from the fourth, for at most 8, 10 or 15 days in the 365 days that end on the sick day, within a comporto of 10, 45 or 180 days, for up to 6 months of seniority, up to 2 years and over 2 years. A sick day is a thirtieth of the monthly pay (chiarimento a verbale 2). The tredicesima accrues only within that comporto (Art. 39 c. 3: 'nei limiti del periodo di conservazione del posto'), as in an injury.
    
    NIGHT WORK (Art. 14 c. 6): ordinary work between 22.00 and 6.00 is paid with a 20% supplement of the hourly retribuzione globale di fatto; the engine takes its amount as a NightShiftEvent stated by the caller. The overtime bands are those of Art. 15 c. 3 (25% by day, 50% by night, 60% on a holiday or Sunday); night overtime on a holiday or a Sunday takes the 60%, since the clause does not say which of the two rates comes first; the other reading pays 50%.
    
    TERMINATION NOTICE: art. 40 c. 1 by weekly hours (25 and more, or fewer) and service. The terms of c. 1 double for a dismissal before the 31st day after the maternity leave (c. 2, NoticeIndemnityEvent.maternity_leave_ended_on). A worker housed with the family in an independent dwelling of the employer (Employment.service_lodging) has 30 days up to one year and 60 beyond (c. 3). A worker first hired from another region (role first_hire_other_region) has 3 days within the probation (art. 12 c. 4). A resignation in the protected period owes no notice (art. 25 c. 5) and has the notice indemnity of a dismissal, for the father after a paternity leave alone (D.Lgs. 151/2001 art. 55 cc. 1 and 2): a reading, since art. 25 c. 1 applies the law 'con le limitazioni ivi indicate' and art. 62 of the decree does not name art. 55. By the other nothing is owed; the run names both amounts. The service counts a fraction of a month of 15 days or more as a whole month and drops a shorter one (chiarimento a verbale 4): 60 months and 10 days is 5 years, 60 months and 20 days is beyond. The indemnity holds the rateo of the tredicesima, which Art. 40 does not name: 15 days at level CS are 754.89, against 696.82 without it, 58.07 less.
    
    WORK INJURY (Art. 29 c. 6): the employer pays the injury day and the three days after it in full; INAIL pays the worker from the fourth day, nothing being advanced on the payslip.
    
    WEEKLY REST (Art. 13): work in the 12 hours of rest that do not fall on Sunday is an OvertimeEvent of kind rest_day, the hour plus 40% (c. 2); ordinary Sunday work with as many unpaid hours of rest the next day is a HolidayWorkEvent of kind sunday, 60% (c. 4); overtime on a Sunday or a holiday is an OvertimeEvent of kind sunday or holiday, the hour plus 60% (Art. 15 c. 3).
    
    TERMINATION INDEMNITIES: the notice indemnity (Art. 40 c. 4) and the ferie left (Art. 17 c. 6) are measured on the monthly pay with the conventional value of board and lodging (chiarimento a verbale 5; art. 2121 c. 3 c.c.: 'Fa parte della retribuzione anche l'equivalente del vitto e dell'alloggio dovuto al prestatore di lavoro').
    
    LEAVES PAID BY INPS: maternity, paternity (ten working days) and gender-violence leave are paid to the worker by INPS (D.L. 663/1979 art. 1 c. 6; Art. 21 c. 4): the payslip deducts the days and advances nothing, while the tredicesima, the ferie and the TFR accrue. The leave of up to four months after them (Art. 25 c. 7) is a ParentalLeaveEvent without pay or accrual.
    
    TREDICESIMA IN MATERNITY AND INJURY (Art. 39 c. 3): it accrues whole and the family pays it whole (maintainer decision of 23 December 2026 for the maternity: the clause sets no deduction, and the reading favours the worker). The other reading takes off the part in the INPS indemnity, since the tredicesima is due 'per la parte non liquidata dagli enti preposti': five months of leave of level C super on 54 hours are 580.68 as here, 134.28 by the other. That amount is an estimate: INPS pays 80% of a sixth of the weekly conventional pay (D.P.R. 1403/1971 art. 4), 6.20 an hour above 24 weekly hours (INPS circ. 47/2026, point 4 of part A, p. 3), which holds 'la quota della tredicesima mensilità' (art. 5), taken as one thirteenth of it on 26 days a month: no text gives the share. The same reading holds for an injury, whose INAIL part is not known to the family: no amount is given for the other.
    
    TRANSFER (Art. 32): TravelAllowanceEvent with relocation pays 20% of the global pay of the first 15 calendar days, once for the whole transfer. The refund of the travel and transport costs is not computed. The 15 days are thirtieths of the month (chiarimento a verbale 2): level CS, 139.36. The other reading counts days of 1/26, 15 days being 160.80, 21.44 more: c. 2 does not say how the day is found.
    
    NIGHT CARE AND RELIEF (Arts. 10, 11, 14 c. 9; Tabelle D, E, G): levels BS_NOTTE, CS_NOTTE and DS_NOTTE (night assistance, 20-8), PRESENZA_NOTTE (night presence, 21-8) and CS_RIPOSI, DS_RIPOSI (cover of the rests of the full-time carers, paid by the hour). The night levels have monthly values: state the conventional weekly hours, 48 and 30 (eight and five a day on six days); the 20% of night work does not apply to them (Art. 14 c. 6). A reading: arts. 10 c. 3 and 11 c. 3 give eight and five hours a day, for the contributions alone, and no weekly figure; the 48 and 30 hours rest on six days a week.
    
    HOLIDAYS OF THE HOURLY WORKER (Art. 16 c. 2): a holiday from Monday to Saturday on a day without hours pays 1/26 of the monthly pay on top of the month, for the relief carers of Tabella G; the days are read from Employment.work_pattern, and a notice says when it is missing.
    
    UNPAID ABSENCE (Art. 19 c. 6): AbsenceEvent with working_days deducts 1/26 of the cash pay a day, and the value of board and lodging in kind leaves the TFR base for those days. A reading: the clause does not say whether the family still gives board and lodging. If it does, two days leave the TFR of the month 1.14 higher (199.80 x 2 / 26 / 13.5).
    
    TAXES OF THE TFR: the household is not a withholding agent (D.P.R. 600/1973 art. 23), so the settlement is paid without the separate tax and without the 17% on the revaluations, which the worker settles with the tax return (D.Lgs. 47/2000 art. 11 c. 4). The tfr_revaluation decision gives the 17% on the revaluation of the year as worker_substitute_tax, for information; the 17% on the revaluations of the earlier years and the separate tax are not computed.
    
    TFR (Art. 41): a TfrAdvanceEvent pays an advance of c. 2, takes it off the settlement of the year, revalues it up to its payment (a month counts from its 15th day), and reports one above 70% of the TFR accrued or a second one in the year.
    
    WORK IN A PRESENCE (Art. 11 c. 2): a PresenceWorkEvent on level PRESENZA_NOTTE pays the hours of other work at Tabella C, by the level of that work, plus 20% between 22 and 6, or 60% on a Sunday or a holiday; an OvertimeEvent on that level is rejected. The hours of contribution of such work (Art. 11 c. 3) are stated with the others in contributable_hours. Not computed: the unpaid rest of the next day after Sunday work (Art. 13 c. 4), which changes no amount of the run; the 40% of work in the 12 hours of weekly rest that are not on Sunday (Art. 13 c. 2).
    
    PENSION FUND (Art. 52): a worker who joins Laborfonds, the fund of those who work in Trentino-Alto Adige, pays at least 0.55% of the TFR pay and the employer 1%, from the month after the enrolment, plus 2.58 EUR each once. The employer also owes the 10% solidarity contribution on its part (D.Lgs. 252/2005 art. 16 c. 1). Two limits: the fund covers that region alone, and the act that admits the domestic workers was not found (the note of the fund, filed with COVIP on 30 October 2026, cites the CCNL of 20 February 2014, not the one in force). No fund was found for the workers of the other regions, so a run that does not state the enrolment takes the worker as not enrolled. The 2.58 from January to October 2026 is inferred from the equal amounts of the sheets of July 2025 and November 2026; nothing is due for the contractual contribution alone, which this CCNL does not have. The 10% is taken on the 2.58 of the employer too: 1.65 in the month of the fee for level CS who joins in March 2026. A reading: art. 16 c. 1 does not name a fee, and by the other the month has 1.39.
    
    REDUCED HOURS UNDER ART. 14 C. 1: a convivente may agree fewer than 54 weekly hours (art. 14 c. 1: 'La durata normale dell'orario di lavoro è quella concordata fra le parti e comunque [...] con un massimo di [...] 54 ore settimanali'). The CCNL gives Tabella A as monthly values and no rule to proportion them to the agreed hours, and since the agreed hours are the normal ones, art. 7 c. 2 D.Lgs. 81/2015 does not settle whether such a convivente is part time against a 54-hour comparator. The engine scales the pay linearly on the full time the employment states. The art. 14 c. 2 regime (levels C, B, B super up to 30 hours, Tabella B) is the separate file lavoro-domestico-convivente-orario-ridotto. Fewer agreed weekly hours than 54 proportion Tabella A linearly on the hours, as a part time against the 54-hour full time (maintainer decision of 2026-12-05).
    

## Raw data

The contract file this page is generated from: [`agreement/lavoro-domestico-convivente.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/lavoro-domestico-convivente.json).

## Usage example

```python
--8<-- "docs/examples/agreement/lavoro-domestico-convivente/example.py"
```
