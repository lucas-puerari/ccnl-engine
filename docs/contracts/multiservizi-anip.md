# CCNL Servizi di Pulizia e Servizi Integrati/Multiservizi (ANIP-Confindustria)

| | |
|---|---|
| **CNEL code** | `K511` |
| **Sector** | multiservizi |
| **Family** | `pulizia-multiservizi` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2021-06-08 |
| **Workers (est.)** | ~580k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - ANIP-Confindustria
    - Legacoop Lavoro e Servizi
    - Confcooperative Lavoro e Servizi
    - AGCI Servizi
    - Unionservizi Confapi
    - Filcams-CGIL
    - Fisascat-CISL
    - Uiltrasporti-UIL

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

2 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 143 verified / 16 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2021-06-08 |
| **Last review** | 2026-12-25 |
| **Latest salary tranche** | 2025-07-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-13 | claude-opus-5-5 (ai) | Signatories of the renewals behind the salary periods from July 2025. | flagged | The renewal of 13 June 2025 (CNEL K511, deposits 234754 and 234752) is not signed by ANIP; the file pays its minima from July 2025. Declared as the limitation renewal_not_signed_by_anip; values left unchanged pending an ANIP amount. |
| 2026-10-13 | claude-opus-5-5 (ai) | Limited scope, tier unchanged: the rules that do not depend on the missing ANIP amounts, read in the CNEL K511 deposits 105782 (2011 text) and 139292 (2021 renewal); the salary periods from July 2025 stay as they are. | corrected | 66 records verified: the 2021-2024 tabellare, contingenza and EDR of levels 1-7 and Q, the quadri allowance, the levels 1, 2par115, 4par125, 7 and Q, the divisor 173, the 14 monthly payments and their accrual rule, the overtime rates and 22 days of leave.<br>Added the payment days of the tredicesima (20 December) and quattordicesima (15 July, window July to June), arts. 20-21.<br>The 2par115 and 4par125 tabellare is computed (April 2013 amount plus the parametric increments): derived, descriptions corrected to the notes a verbale of art. 10.<br>Closed cigs_threshold_16_to_50: terziario.json already charges the CIGS above 15 employees (D.Lgs. 148/2015 arts. 20 and 23).<br>Closed apprentice_seniority: apprentices are paid tabellare, contingenza and EDR only (art. 12), apprentice_amount 0 (derived).<br>Corrected the notes on the July 2025 values (the 2021 fifth tranche is the operative ANIP amount), on scatti recomputed at every tranche, on the apprenticeship durations, on the 2025 signatories and on the worker estimate.<br>Separate limitations remain for seniority maturation and worker category, sickness basis and bands, variable time premiums, duty allowances and EDAR, pension historical base, and apprenticeship destinations. The ordinary five-day daily divisor is /22, with /26 on a six-day week.<br>hourly_base_method gross_incl_allowances: the art. 38 premiums are on tabellare plus contingenza.<br>Left derived: the periods from July 2025 (renewal not signed by ANIP, re-cited to CNEL 234752), the seniority block, the contingenza of the parametric positions, levels 2 to 6 (mixed categories), absence and sickness rules.<br>The aggregator sources (oristano summary, redigo, kitech, ccnlportatili) are replaced by the CNEL deposits. |
| 2026-11-05 | claude-opus-5-5 (ai) | The ferie days of the six-day week, Art. 42 Ferie (PDF p. 61), read by a separate research session and checked again on the text layer. | corrected | Art. 42 Ferie: 22 working days in the five-day week, 26 in the six-day week: work_rules.leave_rules.week_days_annual_days 6/26, read when Employment.full_time_week_days is 6. |
| 2026-11-05 | claude-opus-5-5 (ai) | Ferie accrual, permits and their settlement: arts. 19 (PDF p. 40), 41 and 42 (pp. 60-61) of the 2011 definitive text, read by a separate research session and checked again on the text layer; the 2021 renewal read for amendments. | corrected | Art. 42: twelfths with the month over 15 days, 40 hours of reduced time a year: work_rules.leave_rules.ferie_accrual and permits.<br>Art. 41: the ex festività are compensatory permits for the days worked, not a yearly bank.<br>The 2025 renewal (72 hours according to the union summary) was not read in a primary text. |
| 2026-11-05 | claude-opus-5-5 (ai) | Art. 66 (PDF p. 29) of the ipotesi of 8 June 2021, OCR of the scan. | corrected | ONBSI was not modelled: the contractual funds held no reduced worker share; the model now has reduced_employee. |
| 2026-11-07 | claude-opus-5-5 (ai) | Values a primary-text verification found different from the printed tables (text layer). | corrected | 31 values corrected to the amounts printed on the cited pages. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.maternity.<br>Added work_rules.insured_absence.injury. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | health_and_bilateral_funds: For modeled runs from July 2021, parameters.health_funds already contains ASIM employer EUR 4/month through 28 weekly hours and EUR 6 above, permanent workers only, and ONBSI EUR 0.25 per party under 20 weekly hours and EUR 0.50 per party otherwise, on ordinary months only (12, n |
| 2026-11-08 | claude-opus-5-5 (ai) | Cached CNEL 139292 PDF page 34, July 2025 tabellare for all eight printed levels; two parametric positions derived; later unsigned salary periods excluded. | corrected | Verified all eight printed monthly minima against PDF page 34; derived two unprinted parametric positions from prior signed periods and signed tranche increments.<br>Excluded all unsigned salary periods from May 2026 onward; the signed July 2025 tranche remains in force until further ANIP evidence. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 19 daily pay and art. 30 ordinary working week, cached signed CNEL 105782; separate limitations for the remaining clauses in CNEL 105782 and 139292. | corrected | Art. 19 prints 22 for a five-day week and 26 for six days; art. 30 makes five days the normal distribution. The historical pension base and the missing signed 2012 apprenticeship accord prevent assuming current pay bases or durations. |
| 2026-11-10 | claude-opus-5-5 (ai) | CNEL 139292 art. 33 pp. 16-17 and CNEL 105782 art. 18 p. 40, art. 38 p. 57; supplementary and ordinary holiday/night supplements and percentage bases. | corrected | The 2021 ANIP-signed part-time amendment governs supplementary hours in 2026; elastic hours remain a limitation.<br>The 2011 art. 38 continues to set ordinary holiday and night rates, on base pay, with non-cumulation not automatically enforced. |
| 2026-11-10 | claude-opus-5-5 (ai) | Category-specific seniority amounts and remaining limitations, CNEL 105782 art. 22 pp. 41-42, 90. | corrected | The printed sector amounts include levels 5 and 6. Impiegati scatti are priced at maturation and kept after promotion; the automatic freeze and ceiling remain unsupported. |
| 2026-11-10 | claude-opus-5-5 (ai) | Sickness art. 51 in cached CNEL 105782 pp. 67-68 and its replacement in CNEL 139292 pp. 22-24; category bands and remaining basis differences. | corrected | Operai receive 100% net global pay to day 180 and 50% global pay to day 270; the latter is not stated as net. Impiegati receive stipendio and contingenza in full for five months and half for seven; both share the rolling 36-month comporto.<br>Rule-wide net_basis cannot switch at day 181; global pay cannot restrict the impiegati base to stipendio and contingenza. Those differences remain open. |
| 2026-11-10 | claude-opus-5-5 (ai) | Allegato 8 pp. 119-123 of the 2021 compiled CCNL, reproducing the 19 July 2012 apprenticeship agreement: maximum terms and pay grades effective 20 July 2012. | corrected | The annex prints II 24, III-IV 30, V-VII 36 months; the first half pays two ordinary levels below, the second half one below, except destination II at I throughout. The CNEL renewal has no amendment to these clauses. Individual reductions and extensions remain outside the maximum-term tracks. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 54 pension rates, frozen per-level bases and fund eligibility in CNEL 105782 pp. 69-70, 90; membership routing remains limited. | corrected | Verified all ten configured level bases against the page 90 table and the 1% shares and twelve payments against pp. 69-70.<br>The printed Q and 7 illustrative 1% amounts (12.28) differ from 1% of the printed 1222.75 base (12.23); applied the stated percentage and base, not the inconsistent illustrative amount.<br>Association-dependent fund choice and six-month calendar-year fixed-term eligibility remain open. |
| 2026-11-10 | claude-opus-5-5 (ai) | CNEL 105782 art. 24, page 43, cash handling on the tabellare; art. 22 EDAR and remaining art. 24 event-dependent duties remain limited. | corrected | The cash-handling duty is normally assigned and carries error liability, so caller-stated role gates its 3% tabellare supplement. Collection thresholds and hardship and hourly duty events cannot be inferred from a monthly role. |
| 2026-11-15 | claude-opus-5-5 (ai) | Impiegati scatti of levels 2-4 in the appendix of the 2021 text, against the research of a separate model session. | corrected | Added the impiegati scatti of levels 2, 3 and 4 from July 2021 to July 2025 (the last provisional). |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: travel. |
| 2026-12-07 | claude-opus-5-5 (ai) | Arts. 22, 24, 33, 38, 51 and 54 and the apprenticeship annex, read on the cited PDFs by sha256, against the open limitations of the file. | corrected | Impiegati scatti priced at the month they matured and kept on promotion (art. 22 p. 41); the 50% ceiling cannot bind.<br>Apprenticeship tracks scale to a stated shorter term (Allegato 8 p. 120).<br>Added the collection allowance (5% of base pay) and the four hourly duty allowances (art. 24 pp. 43-44); EDAR is an individual element of a closed cohort.<br>Added the elastic-clause placement (10% global) and increase (28% + 1.5% base) bands (art. 33, CNEL 139292 p. 16); the 28% already holds the deferred incidence.<br>Impiegati sickness after the probation; 'intera retribuzione (stipendio e contingenza)' read as the whole pay (worker-favourable).<br>Continuous night premium stated as an individual element entering the institutes of art. 38 p. 57.<br>Hardship allowance (art. 24 p. 43) left open: the base of the day is not settled. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 24 hardship allowance and art. 19 daily divisor, CNEL 105782 pp. 40, 43. | corrected | Hardship allowance modelled as a daily presence allowance at 15% of the daily tabellare, per the maintainer decision on its base. |
| 2026-12-13 | claude-opus-5-5 (ai) | The termination notice of art. 57, from a proposal by gpt-6-sol on the signed texts of the CNEL archive. | corrected | The quote of art. 57 matches the signed text (sha256 recorded); the 2021 renewal refers to art. 57 without replacing it, and the 2025 renewal and the August integrative text are not signed by ANIP. |
| 2026-12-22 | claude-opus-5-6 (ai) | Previambiente enrolment fee: Allegato 18 of the 2021 text (PDF p. 183) and the fund's scheda 'I costi'. | corrected | The enrolment fee of Previambiente, 5.16 EUR of the employer and 5.16 of the worker, was not modelled. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 10 of the CCNL of 8 June 2021 (PDF pp. 22-34), the categories named under each level. | corrected | Art. 10 names impiegati and operai at each level from II to VI; the file reserved 2, 3 and 4 to operai and 5 and 6 to impiegati, so the other category was refused.<br>The scatti of the impiegati of levels 2 to 6 moved from the default to the impiegato amounts: a run without the category would have been paid them without a word. |
| 2026-12-23 | claude-opus-5-6 (ai) | The signatories of the renewal of 13 June 2025 and of the tables of 6 August 2025, first page of both. | confirmed | ANIP signed neither text: the minimi of this file do not change. The notice names the file of the four associations that signed. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 51, PDF pp. 23-24 of the 2021 text and pp. 9-10 of the renewal of 13 June 2025, on the page images: the pay of a work injury. | corrected | Art. 51 pays the operai 100% of the pay to the recovery and the impiegati the whole pay for five months and half for seven: the file held the waiting days alone, for everybody, and never topped up the INAIL indemnity. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 52 of the text of 31 May 2011, PDF p. 69, on the page image, and the renewals of 2021 and 2025. | corrected | The file topped up the maternity leave of everybody for 150 days; the clause is for the impiegate alone, for four months. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal that set the tables in force was signed before the window of L. 199/2025 art. 1 c. 7: no 5% tax and no notice.<br>Signed before 1 January 2024: the tranches of July 2024 and July 2025 are taxed as usual. ANIP did not sign the renewal of 13 June 2025. |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the cash allowance belongs to a common job of the level. | corrected | Art. 24 (p. 43): the worker 'che ha normalmente maneggio di denaro con oneri per errori'. The job lists name who sells tickets at levels III (p. 27), IV (p. 24) and V (p. 22): the block stays there for the 3%. No job collects 'bollette, fatture, note': the 5% has the notice at every level.<br>At the levels 1, 2, 2par115, 6, 7, Q a run without the roles has a notice in place of a block. No amount changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | The whole text of the CCNL and its renewals against the file: pay of the holidays worked, sickness of the quadri, promotion of the operai, fines, TFR, discontinuous workers, comporto, apprentices of 2par115. | corrected | Arts. 38 and 41 (pp. 57, 60): the hours worked on a public holiday are paid on top of the monthly pay, with the 50%; the file paid the 50% alone.<br>Art. 10, Quadri, point 7 (p. 20): the quadri have the sick pay of the impiegati; the file gave them that of the operai.<br>Art. 22 (pp. 41-42): only the impiegati keep the scatti of the old level; an operaio takes the quota of the new one.<br>Art. 46 c (p. 63): the fine is at most three hours of the minimo tabellare; the engine allowed the four of the law.<br>Arts. 19 and 32 (pp. 40, 50): 45 hours of a discontinuous worker are paid x 45/40.<br>Art. 51: the comporto of 12 months is 365 days, not 360. |
| 2026-12-24 | gpt-6-sol (ai) | Thirteen questions on the pages of the compiled text, asked without the answers of the file. | confirmed | Holiday worked: the CCNL alone does not settle whether the hours are paid apart, and its words lean to the 50% alone; with L. 260/1949 art. 5 the hours and the 50% are due.<br>Quadri: rule of the impiegati, gross pay. Operaio from level 2 to level 4: 63.15. Fine: three hours of the minimo tabellare.<br>TFR: the overtime is out and the continuous night work is in; the EDR is not in the list, which it reads as closed. The file keeps the EDR in and says so.<br>45 hours: art. 19 favours the pay x 45/40, the text does not settle it. Twelve months: the text does not say how many days.<br>IPCA: 181.83 less 45.75 is 136.08 at level 2; the check of the parties is asked, a new agreement is not. It did not have p. 81, with the scale to the other levels. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 8, 11, 29, 34 and 40 and 52-bis: the pay of the events the file did not compute, on the text of 31 May 2011 (CNEL 105782) and that of 8 June 2021 (CNEL 139292, art. 11 p. 10, art. 52-bis p. 25). | corrected | The 90 further days of the leave for gender violence, at 70% of the pay (art. 52-bis), were not in the file and a run with them was refused.<br>A dismissal in the probation is paid to the 15th or to the end of the month (art. 8); the file paid the days served.<br>The allowance of a transfer (art. 29) was not in the file: a third of the month, two thirds and a fifteenth for each dependant with a family.<br>The 7% of the day for a rest moved with short notice (art. 40) was not in the file.<br>The first day of a suspension not warned of in time is paid 70% of the tabellare to the operai (art. 34 n. 2); it could only be deducted whole.<br>The comporto of a fixed-term contract is a third of its length (art. 11); the file gave it the 365 days of a permanent one, with the pay of the firm to the end.<br>An absence of hours is deducted at the hourly quota (art. 19: 'il divisore mensile è 173'); a run with one was refused without a rate. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 31, 35, 36, 37, 61 and 69 and Allegato 8: the bank of the hours, the paid leaves, the study permits, the training of the apprentices and the health fund. | corrected | Art. 36: the 150 hours of the study permits were not in the file, so a run with them was refused.<br>Allegato 8: the training of an apprentice outside the shift is paid at the plain hour; the file had no rule and refused it.<br>Art. 69: the apprentices are enrolled in ASIM and the 0.50 of a new enrolment is owed; the file left both out.<br>Art. 31: the overtime a worker banks was refused; its premium is now paid whole. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, its pay, Art. 21 - Quattordicesima mensilità, p. 41 (page image). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.<br>The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 41 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the clause names the twelve months, 1 July to 30 June.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same. |
| 2026-12-25 | gpt-6-sol (ai) | Fourteen questions on the clauses of the events and of the leaves of the compiled text, asked without the answers of the file. | confirmed | Same amounts: 207.38 for five days of violence leave past the ninetieth, 434.50 and 1,129.70 for a transfer, 4.11 for a rest day moved, 22.60 for three hours of absence, 75.35 for ten hours of a union leader, 150 hours of study whole for a part-timer.<br>Probation: the half month, or the whole one, as in the file. It does not say how to count the days before the hiring: half a month would be 651.75, the file pays the working days to the 15th, 592.50 for who was hired on 2 March. |
| 2026-12-25 | claude-opus-5-6 (ai) | Art. 31, the month in which the banked hours not rested are paid, and arts. 11 and 51, the pay of a fixed term past a third of its length. | corrected | The hours of the bank were in no account, so those not rested were never paid. They are paid with June of the next year, a reading declared in the rule.<br>Art. 51 suspends the relation past the limit of the job kept, for every worker: the end of the pay of a fixed term at a third of its length rests on that sentence, now quoted. |
| 2026-12-25 | gpt-6-sol (ai) | The bank of the hours, the sick pay of a fixed term past the job kept, the ASIM share in the probation and the 70% of a day lost without notice, asked without the answers of the file. The points where the reader differs or finds the text silent: the file keeps its reading and declares the other. | flagged | Bank: the premium at once, the hours rested within six months and paid within twelve at the hour in force; the text names no month of payment.<br>Fixed term: the job is kept two months of a contract of six. The pay of the operai would go on to day 180 while the contract lasts: no sentence on the operai ties it to the limit. It did not quote the suspension of art. 51. For the impiegati the pay ends with the limit.<br>ASIM: 6.00, 4.00 and the 0.50 of a new member. Nothing in the probation and nothing for the month of a hiring on the 20th: the file charges both.<br>Day without notice: 24.79 as a 22nd of the tabellare, or 25.22 as eight hours, which it finds closer to the words "ore perdute". The file takes the day off as a 22nd and gives back 24.79. |
| 2026-12-25 | claude-opus-5-6 (ai) | Every article and annex of the text of 2021 read whole for a pay clause with no rule, and compared with the signed texts of 2011 and 2021. | corrected | Art. 41 (2021 text, p. 58): one of the four religious holidays that falls on the weekly rest day is paid like the others, a 22nd of the globale; the run paid nothing. It reaches who rests on a Thursday (19 March, 14 May and 4 June 2026) or on a Monday (29 June 2026), and who rests on a Sunday when 19 March or 29 June is one: none in 2026 and 2027, then 19 March 2028.<br>Art. 51: a check that does not find the worker takes the employer's part of the first ten days away; the run refused the case.<br>Art. 43: a recall to arms has the indemnity of the law; the run had no rule for it.<br>The clauses with no value of their own are listed in a note: higher duties, leaves without pay, resignations that owe the notice, penalties, refunds, sums of local agreements.<br>The 2021 text the union put together agrees word by word with the signed texts of 31 May 2011 and 8 June 2021, but for the updated references to the laws, the abrogated arts. 13 and 14, the amounts of art. 10 for the parameters 115 and 125, and art. 69, whose long wording (accord of 2014) is only there.<br>Art. 73-bis: the check of June 2026 on 2025 gives no rise: actual 1.9%, below the forecast of 2.0%.<br>Art. 42, the 40 hours of reduced time: the text has no rule for a month worked in part, and the file left it open, so the end of an employment begun or ended inside a month was an estimate. READING: a month over 15 days counts whole, as for the ferie of the same article, 25.12 at level 2 for who leaves on 20 March 2026. A second model (gpt-6-sol), without our answer, found the text silent and chose no monthly reading. |
| 2026-12-25 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the pages of the signed text (arts. 19 and 23, the short permits of p. 54): the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | A few hours stay at 1/173: 22.60 for three at level 2 in April 2026. The hours of one date had no limit: eight took off 60.28 where the day is 59.25. They stop at the day, our reading. A part-timer's day stated in hours takes his 1/22, 29.63 at 20 hours, and not 30.14.<br>The hours an operaio loses on the first day of a suspension announced too late (art. 34 n. 2) follow the same price; the 70% of the tabellare given back does not change.<br>Declared as our reading: no clause stops the hours of a date at the day; the other reading and its amount are in the note of the rule. |
| 2026-12-25 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | flagged | MATCH: the hour is the monthly pay over 173 and the day over 22 on five days (art. 19, p. 40): on 1,325.00 it finds 7.66 for one hour, 22.98 for three, 61.27 for eight at the hourly quota and 60.23 for the day.<br>OPEN: art. 23 speaks of the pay of a day, and the clause on the short permits does not price the hour. It lists the hour of art. 19, an eighth of the 22nd (7.53 on 1,325.00) and a whole day, and says that the pages do not choose. The file takes the hour the CCNL prints.<br>MATCH: no clause it read stops the hours of a date at the day, or says which of the two amounts a whole day stated in hours takes: declared in the file as our reading. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadri with high-responsibility managerial duties | € 1,572.70 | 2025-07-01 |
| `7` | Employees with managerial functions | € 1,436.88 | 2025-07-01 |
| `6` | Workers with specialist duties / Senior white-collar employees | € 1,243.86 | 2025-07-01 |
| `5` | Expert workers / White-collar employees | € 1,000.81 | 2025-07-01 |
| `4` | Specialist workers / Junior clerical employees | € 915.03 | 2025-07-01 |
| `4par125` | Skilled workers on painting booths and lines in service on 1 June 2001: level IV at parameter 125, closed group (nota a verbale) | € 893.60 | 2025-07-01 |
| `3` | Skilled workers / Clerical employees | € 843.55 | 2025-07-01 |
| `2par115` | Common workers on auxiliary support activities in school and healthcare settings: level 2 at parameter 115 (nota a verbale, profile 1.9) | € 822.11 | 2025-07-01 |
| `2` | General workers / Clerical employees (first 18 months) | € 779.21 | 2025-07-01 |
| `1` | General labourers | € 714.87 | 2025-07-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 8 increments

| Level | Increment (monthly) |
|---|---:|
| `7` | € 107.28 |
| `Q` | € 115.77 |

## Apprenticeship

**destinazione_2** (type: `under_classification`)  
Destination levels: `2`

**destinazione_2par115** (type: `under_classification`)  
Destination levels: `2par115`

**destinazione_3** (type: `under_classification`)  
Destination levels: `3`

**destinazione_4** (type: `under_classification`)  
Destination levels: `4`

**destinazione_5** (type: `under_classification`)  
Destination levels: `5`

**destinazione_6** (type: `under_classification`)  
Destination levels: `6`

**destinazione_7** (type: `under_classification`)  
Destination levels: `7`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! warning "multiservizi-anip/renewal_not_signed_by_anip · base_salary · impact yes · unsourced"
    SIGNATORIES AND LATER TRANCHES: ANIP is not among the signatories of the renewal of 13 June 2025 and its tables of 6 August 2025 (CNEL K511, deposits 234754 and 234752), whose level 2 tranches run from 1 July 2025 (+40.00, 819.21), 1 May 2026 (+35.00) and 1 October 2026 (+35.00). A search dated 2026-12-11 (Filcams, Uiltrasporti, Fisascat, Confindustria; anip.it unreachable) found no ANIP accession and no separate ANIP agreement, which are not excluded. The companies of the four associations that signed (AGCI Servizi, Confcooperative Lavoro e Servizi, Legacoop Produzione e Servizi, Unionservizi Confapi) are in multiservizi-cooperative-confapi. From July 2025 this file applies the ANIP-signed fifth tranche of the 8 June 2021 renewal (CNEL 139292 p. 34) and leaves out the unsigned tranches: at level 2 the tabellare since October 2026 is 779.21 here and 889.21 there. Whether an ANIP company owes the new minimi all the same (by accession, by its own practice or as the measure of a sufficient pay) is open: this file does not say so. One limitation from July 2025 covers the first unsigned tranche and the later ones (May and October 2026).

    **Applies when:** `base_salary` applies; from 2025-07-01.

    **Remediation:** A company of AGCI Servizi, Confcooperative Lavoro e Servizi, Legacoop Produzione e Servizi or Unionservizi Confapi uses multiservizi-cooperative-confapi: level 2 is 889.21 there against 779.21 here since October 2026. For an ANIP company, source an accession to the 13 June 2025 renewal, or an ANIP-signed later agreement, with its decorrenza; then add its minima from their dates (July 2025, May 2026, October 2026).

!!! warning "multiservizi-anip/anip_ipca_consuntivo · base_salary · impact unknown · unsourced"
    IPCA CONSUNTIVO: art. 73 (CNEL 139292 p. 34) makes the July 2025 table provisional: in June 2025, "indipendentemente dalla ultrattività", the parties check the IPCA net of imported energy of 2021-2024 against the 3.9% of the renewal, and "gli importi contenuti nella tabella 1 luglio 2025 verranno coerentemente modificati". The 3.9% is the sum of the ISTAT forecast of 4 June 2021 (0.5, 1.0, 1.2, 1.2); the actual rates are 0.7, 6.6, 6.9 and 1.3, 15.5 in all (ISTAT, communication of 12 June 2025). By the printed formula (3.9 : 45.75 = 15.5 : X, where 45.75 is 3.9% of the 1,173.17 of level 2 before the renewal) the balance is 136.08 a month at level 2, on the other levels by the scale 100-220 of art. 73 (p. 32). The file pays the table as printed, without the balance: no verbale of the check was found as of 2026-12-24, and the renewal of 13 June 2025, which folds the recovery into its own increases, is not signed by ANIP. Arts. 73-bis and 73-ter (pp. 34-36) add a rise from July 2025 on the forecast of 2025 (2.0%) and from July 2026 on the actual rate, for the years the contract goes on without a "disdetta": whether one was given is not known, so no rise is paid. On the forecasts of ISTAT the rise of 2025 would be 2.0% of 1,293.17 at level 2, 25.86 a month, and that of 2026 2.4%, about 31.66, more if the balance enters the base. The check of 2025 gives nothing: its actual rate is 1.9%, a tenth below the forecast (ISTAT, 15 June 2026), and art. 73-bis raises nothing on a negative difference.

    **Applies when:** `base_salary` applies; from 2025-07-01.

    **Remediation:** Source the verbale of the IPCA check of June 2025, any "disdetta" and any later IPCA adjustment for ANIP, then adjust the July 2025 minima. By the formula of art. 73 and the ISTAT actual rates the balance is 136.08 a month at level 2 from July 2025.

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
| https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/139292 | cnel | 2021-06-08 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/139292) |
| https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/105782 | cnel | 2011-05-31 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/105782) |
| https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/234754 | cnel | 2025-06-13 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/234754) |
| https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/234752 | cnel | 2025-08-06 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/234752) |

??? note "Coverage notes"
    Salary model: SPLIT. The tabellare is a time series; contingenza and EDR are frozen fixed_allowances. Tranches of July 2021 to July 2024: art. 73 tables of the renewal of 8 June 2021 (CNEL 139292, pp. 32-34, signed by ANIP). From July 2025: the ANIP-signed fifth tranche of CNEL 139292 p. 34. Later unsigned tables of 6 August 2025 (CNEL 234752) are excluded (see renewal_not_signed_by_anip). The tabellare of 2par115 and 4par125 is the April 2013 amount (CNEL 105782 pp. 30-31) plus the increases of the rows "Parametro 115" and "Parametro 125" of the signed renewal (CNEL 139292 p. 32). The compiled text of the union (Filcams copy p. 33) prints the sums with a cent of difference: 811.57 and 822.12 for 2par115 from July 2024 and July 2025 (811.56 and 822.11 here), 893.59 for 4par125 from July 2025 (893.60 here). The signed table prevails.
    
    hourly_divisor 173: 'Ai fini della determinazione della retribuzione oraria, il divisore mensile è 173' (art. 19, CNEL 105782 p. 40).
    
    additional_months 14: tredicesima by 20 December (art. 20) and quattordicesima by 15 July (art. 21), each one retribuzione globale mensile (CNEL 105782 p. 41). The quattordicesima accrues from 1 July to 30 June.
    
    Contingenza of 2par115 and 4par125: no text prints one. The notes a verbale of art. 10 (CNEL 105782 p. 30) classify these workers at level 2 with parameter 115 and at level IV with parameter 125, so the file applies the contingenza of levels 2 and 4.
    
    July 2025 values: the renewal of 8 June 2021 (CNEL 139292, signed by ANIP) sets a fifth tranche from 1 July 2025 (level 2 +10.00, tabellare 779.21, p. 34), provisional under the art. 73 consuntivo. The renewal of 13 June 2025 (CNEL 234754) and its tables of 6 August 2025 (CNEL 234752) raise level 2 to 819.21 from the same date, but ANIP signed neither. The file applies the ANIP-signed 2021 fifth tranche from July 2025 and excludes the later unsigned tranches (see renewal_not_signed_by_anip). No ANIP amount for the art. 73 consuntivo or the IPCA increments of art. 73-bis and 73-ter was found.
    
    ANIP CONTRACT STATUS (2025): the renewal of 13 June 2025 (CNEL 234754) and its tables of 6 August 2025 (CNEL 234752) are signed by AGCI Servizi, Confcooperative Lavoro e Servizi, Legacoop Produzione e Servizi and Unionservizi Confapi with Filcams-CGIL, Fisascat-CISL and Uiltrasporti-UIL; ANIP-Confindustria signed neither. ANIP companies keep the renewal of 8 June 2021 (this file). The companies of the four other associations are in multiservizi-cooperative-confapi.
    
    INPS: terziario regime. Cleaning contractors are CIGS employers above 15 employees: D.Lgs. 148/2015 art. 20 c. 1 d) ('imprese appaltatrici di servizi di pulizia, anche se costituite in forma di cooperativa, che subiscano una riduzione di attività') and, from 1 January 2022, art. 20 c. 3-bis and art. 23 c. 1-bis ('a carico dei datori di lavoro che, nel semestre precedente la data di presentazione della domanda, abbiano occupato mediamente più di quindici dipendenti [...] è stabilito un contributo ordinario nella misura dello 0,90 per cento'). contribution/2026/terziario.json already charges the CIGS 0.90% (0.30% on the worker, INPS circ. 117/2022 all. 1) above 15 employees and the FIS of art. 29 below.
    
    Workers covered: no sourced figure. The earlier note (~403,000, INPS-UNIEMENS 2025) and meta.workers_estimate (~580k) disagree and neither cites a document.
    
    OVERTIME AND NIGHT WORK (CNEL 105782 art. 38, p. 57): ordinary overtime hours use global pay, whereas percentage supplements use base pay (tabellare and contingenza). The hours worked on a public holiday are paid at the global hour on top of the monthly pay, which holds only the holidays "non lavorate" (art. 41, p. 60; L. 260/1949 art. 5 c. 3), with 50% of the base hour; on the words of art. 38 alone the 50% would be all: 29.90 in place of 92.69 for eight hours at level 2 with the sector quota (June 2026). A Sunday with the rest on another day is a working day (art. 40). ordinary night work attracts 20% in rotating shifts or 30% otherwise. The four overtime bands, the ordinary holiday band and the two night bands use the printed rates, with a separate tabellare-plus-contingenza premium base. Night work on a holiday takes the 50% alone (night_holiday bands: the higher absorbs the lower). Continuous night work ('Nei soli casi di prestazione notturna continuativa, la relativa maggiorazione dovrà essere computata nei seguenti istituti contrattuali: a) ferie; b) festività; c) 13a mensilità; d) 14a mensilità; e) TFR; f) indennità sostitutiva di preavviso; g) malattia e infortunio'): the worker on a recurring night schedule states its monthly premium as IndividualElement(code='notturno_continuativo', monthly=(tabellare + contingenza) / 173 x 20% or 30% x the night hours of the normal monthly schedule, absorbable=False, extra_months=True, tfr_relevant=True) and the run posts no night events for those scheduled hours; the engine then pays it in every month, in ferie and festività, in the sickness and injury top-up of global pay, in the extra months, the notice indemnity and the TFR, as the clause lists. Occasional night hours stay events, out of the deferred pay. The discontinuous workers of art. 32 (45 hours) are paid the monthly pay x 45/40: week_divisors. Maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): a recurring rotation including nights counts as continuous.
    
    PART-TIME (CNEL 139292 art. 33, pp. 16-17): supplementary hours (OT_SUPPLEMENTARE) are the ordinary global hour plus 28% of the retribuzione base, which is itself the conventional incidence on the indirect and deferred pay and the TFR, so nothing more enters them; the 28% is paid the month after the hours, so the caller posts the event in that month's run. Hours moved under an elastic (ex flexible) clause take 10% of the global hourly pay (OT_CLAUSOLA_FLESSIBILE, OvertimeKind.ELASTIC_PLACEMENT, premium only); hours added under an elastic clause take the supplementary treatment plus 1.5% (OT_CLAUSOLA_ELASTICA, ELASTIC_INCREASE, 29.5% of base pay). In a vertical part time the hours beyond the assigned daily hours are overtime of art. 38 (OvertimeKind by time of day). The written pact, the 48-hour notice and the full-time ceiling are facts of the request: the caller posts only the hours of a valid clause within the full time.
    
    LEAVE (artt. 19, 41, 42 of the 2011 text): 22 days of ferie on five days, 26 on six (Employment.full_time_week_days), in twelfths with the month over 15 days; 40 hours a year of reduced time (art. 42), in twelfths with the same count of the month, our reading. At termination a day of ferie is the monthly pay over 22 (26 on six days), an hour of permits over 173. The ex festività are compensatory permits for the abolished holidays worked (art. 41): not a bank, not accrued. The day of rest for one of them worked leaves the month whole; when it is not taken in the year the clause owes a daily quota, a 22nd of the globale (a 26th on six days), which the caller states as a BonusEvent. One that falls on the weekly rest day, the Sunday included (19 March 2028), pays the quota by itself (work_rules.sunday_holidays.ccnl_days): the clause sends it to comma 3, which names the holidays of letters b) and c) alone, and the run follows the sending, the reading that favours the worker; on the other nothing is owed, 59.25 less at level 2 in March 2026. The renewal of 2025, not signed by ANIP, does not touch arts. 41 and 42.
    
    LEAVES (arts. 35, 36, 37 and 61; CNEL 105782 pp. 54, 56, 77): the monthly pay holds the paid days, so the caller states no absence for them: a day for a birth; three for a bereavement (parent, child, sibling, spouse), of five when it happens out of the province; the rest of the shift in which the news comes; 15 working days for a marriage, 15 calendar days for who was hired from 1 June 2001 (INPS owes a marriage allowance in industry and craft alone, so the firms of this file, of the terziario, bear it all); two days for each university exam, 5, 8 and 10 for the three school diplomas; the union leaders of the firm 10 hours a month over 200 employees, two and a half hours a year for each employee up to 200. The two days unpaid of a bereavement out of the province are an AbsenceEvent. The hours of study are a StudyPermitEvent.
    
    BANK OF THE HOURS (art. 31, 2021 text p. 48): the premium of the banked hours is paid with the month of the work, the hours go to an account of their own. They are rested as leave of that account; those of a year still there are paid with the pay of June of the next year at the hour in force then, a reading: the clause gives six months to rest and twelve to be paid from each hour. The hours of January to May are so paid up to five months late. An hour is 7.53 on both days at level 2, no raise being known.
    
    SENIORITY (CNEL 105782 art. 22, pp. 41-42, 90): operai at levels 1-6 take one sector quota after four years (by declared category at mixed levels); impiegati up to eight biennial scatti of 6.25% of the tabellare 'in vigore al momento della maturazione dello scatto' plus EUR 279.60, each priced at the amount of the month it started (seniority_increments.priced_at_maturation) and kept at later tranches; on a promotion (SeniorityFact.promotion) the operai take the quota of the new level, the matured scatti of the impiegati and quadri keep the amount of the level of origin (on_promotion.kept_fixed) in force when each of them matured ('mantiene l'importo in cifra degli aumenti maturati'): a later tranche of the old level does not raise them. A worker paid another amount states EarnedIncrements. A scatto matured before July 2021 takes the July 2021 amount, the first of the series; a worker paid less states it through EarnedIncrements. The 50% ceiling cannot bind: eight scatti of 6.25% are 50%, each priced on a tabellare no higher than the current one. The impiegati scatti of levels 2-4 are those of the appendix signed on 8 June 2021 (PDF p. 85); its July 2025 column is provisional under art. 73 (anip_ipca_consuntivo). Recognised sector service across contract changes is SeniorityFact.
    
    SICKNESS (CNEL 139292 art. 51, pp. 22-24): operai 100% of the net global pay from the first day to day 180 and 50% of the gross global pay to day 270 (gross_basis); impiegati non in prova (after_probation) 100% for five months and 50% for seven; the quadri as the impiegati (art. 10, Quadri, point 7), so from day 151 to day 180 INPS alone, where the operai have the whole pay; rolling comporto of 12 months in 36, read as 365 days, the five months whole as 150. The impiegati base 'dell'intera retribuzione (stipendio e contingenza)' is read as the whole pay, the parenthesis naming its main items: maintainer decision of 2026-12-07 (general criterion: worker-favourable reading). The operai 'primo giorno lavorativo di assenza' is the first sick day the engine pays. The impiegati integration is not due for an illness from 'eventi gravemente colposi imputabili all'impiegato': a rare finding of the employer, which the run does not presume (worker-favourable); the INPS indemnity stays due in any case. A check of INPS that does not find the worker (CNEL 139292, p. 23: 'decade dal diritto all’integrazione da parte dell’azienda per lo stesso periodo per il quale l’INPS non erogherà l’indennità') takes the employer's part away for the first ten days of the illness, those INPS pays nothing for (D.L. 463/1983 art. 5 c. 14), and not after: INPS pays half on the later days (SicknessEpisode.missed_check_on). 'Per lo stesso periodo' is read as those days alone, the reading that favours the worker; on the other the worker loses the whole of the employer's part, 184.95 more in an illness from 9 to 27 March 2026 of an operaio of level 2.
    
    APPRENTICESHIP (Allegato 8, accordo 19 luglio 2012, pp. 119-123 of the 2021 compiled CCNL): the tracks describe the printed maximum terms (term_months 24, 30, 30, 36, 36, 36); the destination 2par115 has the track of the second level, which it belongs to (art. 10): level I for 24 months, a reading the text does not state. A contract that states a shorter term (Apprentice.programme_months: 6 months less with a relevant diploma, 12 with a relevant degree, destinations V-VII; both titles 18 months less, maintainer decision of 2026-12-07, general criterion: worker-favourable reading) moves the halves with it: months_elapsed scales to the printed term. An absence over 30 days extends the term by its length: Apprentice.months_elapsed counts the months of service, so the absence does not advance the track. SICKNESS OF AN APPRENTICE: Allegato 8 says only 'Si applica quanto previsto dalla legge n. 296/2006, articolo 1, comma 773' (p. 123), the INPS cover, and gives for the rest 'lo stesso trattamento normativo' of the qualified workers (p. 122). The run tops the indemnity up as art. 51 does for them, the reading that favours the worker; on the other the INPS indemnity is all.
    
    COMPLEMENTARY PENSION (CNEL 105782 art. 54, pp. 69-70): the frozen 1 January 2001 tabellare and contingenza bases, 1% employer and member shares and twelve monthly payments for the enrolled workers. The fund follows the employer association (Previambiente for FISE, Fondapi for CONFAPI, Cooperlavoro for cooperatives, the worker's choice otherwise) and a fixed-term worker joins at six months of work cumulated in the calendar year: both are facts of the enrolment, so the PensionFundEnrolment the caller states (fund and start) is the membership the run pays, and NoPensionFund a worker not (yet) a member. ASIM and ONBSI are addressed by the separate health_and_bilateral_funds note.
    
    VARIABLE ALLOWANCES (CNEL 105782 arts. 22 and 24, pp. 42-44): cash handling 3% of the tabellare (role maneggio_denaro); collection 5% of the retribuzione base, tabellare plus contingenza (role riscossione, COLLECTION); the hourly duties of a worker assigned to them as monthly amounts on 173 hours: slag removal EUR 0.05 (rimozione_scorie), industrial departments EUR 0.036 (reparti_industriali), controlled radioactive areas EUR 0.12 (zone_radioattive), underground or covered metro EUR 0.03 (sottosuolo, not cumulative). The EDAR of the 2007 CCNL kept ad personam by the workers in service on 31 May 2011 is a historical cohort: the caller states it as IndividualElement(code='edar', absorbable=False, extra_months=True, tfr_relevant=True) and drops it from the month of the first scatto after 31 May 2011 (impiegati) or of the four years of sector seniority (operai). The mezzi di locomozione, alta montagna, lontananza and aeroportuale allowances are set by territorial agreements.
    
    HARDSHIP ALLOWANCE (CNEL 105782 art. 24, p. 43): 15% of the daily tabellare for each day of cleaning with bilancino, ponte, scala aerea or romana (HARDSHIP, parameters.daily_presence_allowances). Maintainer decision of 2026-12-07: the day is the tabellare over the art. 19 divisor, 22 on five days a week and 26 on six. The worker states the role lavoro_disagiato and PeriodFacts.presence_days counts the qualifying days of the month (zero if none).
    
    TERMINATION NOTICE (art. 57 of the CCNL of 31 May 2011, CNEL 105782, kept by the ANIP renewal of 8 June 2021): operai 15 days on dismissal, 7 on resignation; impiegati and quadri by level and service (up to 5, up to 10, over 10 years), resignation half of the dismissal term, a half day rounded down (maintainer criterion of 2026-12-06); from the middle or the end of the month. The recipient's right to end the notice early, its counting in the seniority and the job-search leave are not modelled. The indemnity is the globale with a twelfth of the 13th and of the 14th: art. 57 names the 'retribuzione globale' alone, and art. 2121 c.c. counts 'ogni altro compenso di carattere continuativo'. Fifteen days at level 2 without seniority are 760.38; on the words of art. 57 alone 651.75.
    
    TFR (art. 55, CNEL 105782 p. 71): the list is closed ("tassativamente"): the overtime is out; the premiums of night and holiday work are in when regular (point 7, "indennità che abbiano carattere non occasionale"; art. 38 names the TFR for the continuous night work); the 28% of the supplementary hours already holds their TFR (art. 33). The EDR, which the list does not name, stays in as a pay of every month (point 7); on the other reading the TFR is 0.77 a month lower.
    
    EXTRA MONTHS IN THE PROBATION (arts. 20-21, CNEL 105782 p. 41): the twelfths for who starts or ends in the year are for "il lavoratore non in prova", while art. 8 gives the worker on probation "tutti i diritti e gli obblighi del presente contratto". The file pays them in the probation too; on the other reading a worker who leaves within the probation loses, for each month over 15 days, 108.63 of the 13th and as much of the 14th at level 2 without seniority.
    
    CATEGORIES (art. 10, PDF pp. 22-33): levels II to VI name 'Impiegati' and 'Operai', so Employment.category states the worker's: notice, sickness and seniority go by it. Level I, 2par115 and 4par125 are operai only, VII impiegati. A run with a seniority and no category is refused: the scatti differ by category.
    
    OTHER CLAUSES THE CALLER STATES (pages of the text of 2021): higher duties for some days, at the pay of the level (art. 17, p. 41), are the terms of those days, MonthSegment. A leave without pay is an AbsenceEvent: short permits (art. 35, p. 53), the four months after the job is no longer kept (art. 51, p. 64), the licence withdrawn (art. 44, p. 60), the therapy for an addiction (art. 50, p. 63), a public or union office (art. 61, p. 73). The notice is owed as to a dismissed worker on a death (art. 56, p. 68), a closure or a bankruptcy (art. 58, p. 70) and to who resigns for a pay late over fifteen days (art. 18, p. 41), a transfer refused (art. 29, p. 46) or a stop of over eight days (art. 34, p. 53): a resignation with just_cause. Ten days of absence without reason end the employment and the firm keeps the indemnity of a dismissal (art. 48 C, p. 62), fifteen days for an operaio: a PersonalWithholding of that sum, the resignation withholding seven. Refunds of costs (arts. 24, 27, 29 and 30), the interest on a late pay (art. 18) and the price of a uniform not given back (art. 26) pass through no payslip rule. The sums left to a local agreement (own vehicle, high mountains, distance, airports: art. 24, pp. 43-45) are an IndividualElement.
    

## Raw data

The contract file this page is generated from: [`agreement/multiservizi-anip.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/multiservizi-anip.json).

## Usage example

```python
--8<-- "docs/examples/agreement/multiservizi-anip/example.py"
```
