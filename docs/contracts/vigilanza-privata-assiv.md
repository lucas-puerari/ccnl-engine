# CCNL Istituti e Imprese di Vigilanza Privata e Servizi Fiduciari — ASSIV/ANIVP/UNIV (GPG)

| | |
|---|---|
| **CNEL code** | `HV17` |
| **Sector** | vigilanza-privata |
| **Family** | `vigilanza` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2023-05-30 |
| **Workers (est.)** | ~85k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - ASSIV
    - ANIVP
    - UNIV
    - Legacoop Produzione e Servizi
    - AGCI Servizi
    - Confcooperative Lavoro e Servizi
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

2 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 67 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2023-05-30 |
| **Last review** | 2026-12-28 |
| **Latest salary tranche** | 2026-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The paga base tabellare conglobata of the GPG section (levels Q and 1-6), six tranches from 1/6/2023 to 1/12/2026, against the ipotesi di accordo of 16 February 2024 and the cost-of-labour tables of Ministry of Labour D.D. n. 50 of 8 August 2024. | confirmed | Ipotesi di accordo 16/02/2024 (p. 2, page image checked): the table printing the 4th and 6th level paga base tabellare conglobata from 1/6/2024 to 1/12/2026 matches the file; these 10 minimi move to verified. The other levels follow, per the same page, by applying the conventional parameters of the CCNL to the 4th level increments; the 6th level is set conventionally.<br>Ministry of Labour D.D. n. 50 of 8/8/2024 (tables for the Servizio tecnico-operativo, PDF pp. 18-23; same values on the amministrativo pages 12-17) prints the annual paga base tabellare conglobata per level at 6/2023, 6/2024, 6/2025, 12/2025, 4/2026 and 12/2026; the decree states the signatory parties formally shared the final tables on 7/8/2024. Divided by 12, all 42 values equal the file: the 32 periods not printed monthly in the ipotesi are recorded as derived.<br>FILCAMS CGIL publishes the same monthly table online (page 'Vigilanza privata e Servizi di sicurezza - 16 febbraio 2024'); it matches the file for every tranche from 1/6/2024 and for levels 1, 3, 4, 6 at 1/6/2023, but prints Q 2049,04, level 2 1660,39 and level 5 1261,86 at 1/6/2023 (file and decree: 2049.03, 1660.38, 1261.87). Its own 1/6/2024 values (2097,24, 1696,09, 1285,44) build on the file's figures, so the difference is a 0.01 rounding in that column; the decree values are kept.<br>The base_salary of the file is the paga base tabellare conglobata (salario unico nazionale, art. 106 CCNL 2013), the item both sources print; scatti, the una tantum and the 13th/14th are separate.<br>The ruleset now names the ipotesi of 16/02/2024 published via the FILCAMS CGIL contract page: source_type contracting_party instead of the aggregator page.<br>Maintainer decision: all 42 periods are derived from the Ministry of Labour D.D. n. 50 of 08/08/2024 (cost tables, annual paga base / 12); the unsigned ipotesi of 16/02/2024 is only a cross-check for levels 4 and 6. |
| 2026-11-07 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 42 values read identically by both readings and equal to the file. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.injury. |
| 2026-11-08 | gpt-6-sol (ai) | Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image. | corrected | The injury rule had no top-up of the INAIL indemnity; added: {"integration_rate": "1", "net_basis": true} |
| 2026-11-14 | claude-opus-5-5 (ai) | Comporto over the calendar year and paid days, against the research of a separate model session; quotes checked on the source. | corrected | Comporto of 240 days over the calendar year; pay ends after 180 days. |
| 2026-11-14 | claude-opus-5-5 (ai) | INPS sector of the private security employers in the INPS classification manual, from the targeted research of a separate model session; text layer. | confirmed | ATECO 80.10.00 is CSC 70708, settore 7 terziario. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[2:holiday], bands[3:sunday], none.shift_work.<br>Left out: bands[0:night]: work/role/rate not applicable (GPG: zona stradale e trasporto-scorta valori); bands[1:night]: work/role/rate not applicable (GPG: piantonamento fisso, sala conta e centrale operativa); bands[4:rest_day]: more rest_day bands the engine cannot tell apart; bands[5:rest_day]: more rest_day bands the engine cannot tell apart; travel: kind share applied by hand. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Arts. 100, 105, 108, 115 and 116 of the CCNL 2013-2015 (UNIV PDF, OCR) by sha256; the parental leave by the hour of the shared texts of 30 May 2023 (OCR); the renewal of 30 May 2023 and the agreement of 16 February 2024 do not amend the GPG articles. | corrected | Overtime re-sourced from art. 116: rest day 35% and holidays 40% (the old bands cited another CCNL and mapped them to holiday and night holiday).<br>Hourly base: the normale retribuzione of art. 105 over 173.<br>Night: the daily allowance by service of art. 108; trasferta: 30% of the daily normale retribuzione over 26.<br>Parental leave by the hour regulated by the CCNL, no hours to a day of leave. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority. | corrected | The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount). |
| 2026-12-10 | claude-opus-5-5 (ai) | Leave, absences, sickness and apprenticeship of the GPG section against the CCNL of 8 April 2013 (ADAPT searchable copy, quotes checked with pdftotext), the renewal of 30 May 2023 and the agreement of 16 February 2024. | corrected | Leave: art. 85, 25/23/22 days by rota (5+1, 6+1+1, 5+2); the file had 26 days cited to a page of another CCNL.<br>Absences: art. 115, the daily quota over 26 (unchanged value, re-sourced).<br>Sickness: art. 124, 100% of the net pay from day 1 for 180 days; the file had 75% cited to a page of another CCNL.<br>Apprenticeship: the art. 86 quoted was of another CCNL; the HV17 annex was not found; the 100% is kept as a declared residual (assumed).<br>The official UNIV text that includes the agreement of 28 February 2014 (OCR of PDF pp. 60, 80) has the same wording of the ferie by rota and of arts. 124-125. |
| 2026-12-10 | claude-opus-5-5 (ai) | Sources of the GPG salary tables, levels and seniority, the CNEL code note and the accrual of ferie, against the signed texts of the CCNL (8 April 2013), the renewal of 30 May 2023 and the agreement of 16 February 2024, and the CNEL list of CCNL in force. | corrected | meta.sources, the level provenance and the seniority provenance cited olympus.uniurb.it pages of other CCNL and a UNIV page; they now cite the signed tables and agreements and the CCNL text.<br>The 42 monthly paga conglobata values (levels Q and 1-6, 1/6/2023 to 1/12/2026) were read again on a 150 dpi render of the signed table of 16/2/2024, PDF p. 1: all equal the file, including level 5 at 1/4/2026 (1393,87, which OCR misreads as 1393,37). The transformation now states the direct monthly read.<br>Seniority: art. 111 (PDF p. 77) prints the seven amounts of the file; the agreements of 30/5/2023 and 16/2/2024 do not change them.<br>CNEL code: the CNEL list of CCNL in force gives HV17 to this CCNL (ANIVP, ASSIV, UNIV and the cooperative associations with FILCAMS, FISASCAT, UILTUCS and UGL); the note naming HV40 is corrected.<br>Leave: the file had no accrual and no termination basis, so no ferie accrued; art. 87 (PDF p. 61) accrues a twelfth a month with fractions over 15 days as a month, and art. 115 (p. 79) gives the daily quota over 26.<br>The ruleset now names the signed table of 16/2/2024 (contracting_party) instead of the Ministry cost-of-labour decree. |
| 2026-12-10 | api (ai) | GPG art. 73 daily rest-day premiums and HV17 signatory scope against ADAPT 2013 text, ASSIV scan, CNEL list and signed renewals of May 2023 and February 2024. | corrected | GPG art. 73 (ADAPT PDF p. 55, pdftotext checked): 30% of normal daily pay with rest recovered within seven days; 40% instead after seven consecutive days of effective work. Added two per-day service-selected bands.<br>The CNEL list names UGL SICUREZZA CIVILE for HV17, but the signed 30 May 2023 renewal (PDF p. 3) and 16 February 2024 agreement (PDF p. 4) name/sign FILCAMS, FISASCAT, UILTUCS, not UGL. CNEL archive also lists a separate 2013 UGL agreement (id 6164). No evidence that UGL signed or adopted the February 2024 tables: leave meta.signatories limited to parties of the modelled renewal. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 139 of the CCNL of 8 April 2013 (PDF p. 96, page image) against the bands of the bundle. | corrected | The bands are those of the article; the note that called the notice not modelled was older than them and is replaced. |
| 2026-12-22 | claude-opus-5-6 (ai) | The notice article read a second time by an independent reader, and the clauses outside it that touch the notice (page images). | confirmed | The terms agree with the second reading.<br>The coverage did not name the ferie during a dismissal notice nor the dismissal past the comporto without notice, nor the end after 180 days without the decree or the licence. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, its pay and its day of payment, Art. 117 - Mensilità supplementari (13ma e 14ma), p. 81 (text layer). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.<br>The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June.<br>Added the day of payment of the same clause, by 15 July: a year plan paid it in June. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 81 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the clause names the twelve months, 1 July to 30 June.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same.<br>MATCH: paid by 15 July. |
| 2026-12-27 | gpt-6-sol (ai) | 2026-12-27 15:58:41 +0100: GPG monthly minimum, part-time, seniority, fourteenth, Sunday and holiday rest overlap | confirmed | 2024 p. 2 prints 4th level EUR 1468.88 and 1528.88 and 6th EUR 1293.87 and 1350.44 for April and December 2026; payroll test passes.<br>2013 p. 77 prints 21.13 per triennium at level 4, six steps at most; p. 81 awards a normal month for the fourteenth; pp. 74-75 print 0.71 per Sunday hour; p. 62 grants a daily quota for holiday overlapping weekly rest without substitute. Five corresponding census tests pass. |
| 2026-12-27 | gpt-6-sol (ai) | 2026-12-27 16:01:21 +0100: arts. 113 and 115, unpaid day and hour | confirmed | Art. 113 p. 79 deducts daily or hourly quotas for unpaid time; art. 115 p. 79 sets daily quota to monthly pay over 26. Level 4 April 2026: 1468.88 / 26 = 56.50; two hours at 1468.88 / 173 = 16.98. Both scenario tests pass. |
| 2026-12-27 | gpt-6-sol (ai) | 2026-12-27 16:03:36 +0100: renewal pages 1-40, probation end and corrected full-text survey references | confirmed | Replacement probation clause p. 22 owes accrued extra months and leave without notice; level 4 March 2026 1418.88 / 12 = 118.24 for each extra month, tested.<br>Survey mistakenly mapped 23 replacement clauses to the 2023 pay-tables file rather than the signed 43-page replacement text; mapped them to CNEL 229029 and corrected parent leave page numbers. |
| 2026-12-27 | gpt-6-sol (ai) | 2026-12-27 16:09:20 +0100: 2023 renewal arts. 3, 6, health fund; source compared to shares and default elements | confirmed | Bilateral body: employer and employee 0.10% each, omission 0.30% of minimum including extra pays; contractual assistance 0.15%/0.10%.<br>FASIV EUR 10 full time, EUR 7 part time, omitted EUR 30 per month and additional month.<br>DECLARED READING: full omitted FASIV EUR 30 also to part-timer, EUR 15 more than half-time proration. |
| 2026-12-27 | gpt-6-sol (ai) | 2026-12-27 16:11:50 +0100: 2013 art. 102 maximum fine and disciplinary suspension | confirmed | Four hourly wages as the maximum fine; suspension of one to six working days without pay. DECLARED READING: four hourly wages not four daily quotas, EUR 192.04 smaller at level 4. |
| 2026-12-27 | gpt-6-sol (ai) | Ordinary holiday hours, 2013 art. 116(a), PDF p. 79, 16:18:59 +0100 | confirmed | Eight ordinary holiday hours on level 4 April 2026 add EUR 23.77, not eight additional base hours. |
| 2026-12-27 | gpt-6-sol (ai) | Hourly parental leave; 2023 replacement p. 41; 16:20:20 +0100 | flagged | Two half days each four hours deduct EUR 67.93 at level 4 April 2026. INPS indemnity unresolved: insured_absence_ccnl_not_modelled; keep census open. |
| 2026-12-27 | gpt-6-sol (ai) | April and December 2026 GPG level minima, 2024 p. 2 and 2013 p. 74, 16:21:29 +0100 | confirmed | IV EUR 1468.88 and EUR 1528.88, VI EUR 1293.87 and EUR 1350.44; other levels scaled using printed 2013 parameters. Seven level pairs pass. |
| 2026-12-27 | gpt-6-sol (ai) | Study permits, 2013 pp. 64-65, 16:26:24 +0100 | confirmed | Six days converted at eight hours per day; 150 hours over three years remains subject to employer-wide and course attendance checks. |
| 2026-12-27 | gpt-6-sol (ai) | Unpaid serious family leave, 2013 p. 68, 16:28:45 +0100 | confirmed | Art. 98 explicitly suspends all accrual and pay; two-year eligibility is caller-checked. |
| 2026-12-27 | gpt-6-sol (ai) | Paid family, blood and marrow donor, election and marriage time in the 2023 replacement, pp. 23 and 25-27. | confirmed | Full ordinary pay remains when a qualifying paid leave is authorised; an unpaid absence would wrongly subtract EUR 56.50 for one day at level 4 in April 2026. Eligibility, including no marriage leave during probation, must be checked by the caller. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 138 p. 96, termination for just cause and notice. | confirmed | Dismissal for just cause has no notice indemnity; employee resignation with just cause and death require a separate source-grounded treatment. |
| 2026-12-27 | gpt-6-sol (ai) | Art. 121: paid time, 2013 signed PDF p. 82. | confirmed | Treat qualifying service-related testimony as paid working time; the caller checks eligibility and sends no unpaid absence. A wrongly unpaid day costs EUR 56.50 at level 4 in April 2026; two unpaid hours cost EUR 16.98. |
| 2026-12-27 | gpt-6-sol (ai) | Art. ... - Assemblee: paid time, 2023 signed PDF p. 4. | confirmed | Keep full monthly pay for an authorised assembly hour within the thirteen-hour annual cap; caller tracks the cap per unit. A wrongly unpaid day costs EUR 56.50 at level 4 in April 2026; two unpaid hours cost EUR 16.98. |
| 2026-12-27 | gpt-6-sol (ai) | Art. 129 n. 6: paid time, 2013 signed PDF p. 87. | confirmed | Keep ordinary wage for documented prenatal visits during working hours, without an unpaid absence. A wrongly unpaid day costs EUR 56.50 at level 4 in April 2026; two unpaid hours cost EUR 16.98. |
| 2026-12-27 | gpt-6-sol (ai) | Art. ... - Congedi e permessi per handicap (2): paid time, 2023 signed PDF p. 27. | confirmed | Keep normal pay for up to three authorised monthly disability-care leave days; statutory INPS financing and eligibility checked upstream. A wrongly unpaid day costs EUR 56.50 at level 4 in April 2026; two unpaid hours cost EUR 16.98. |
| 2026-12-27 | gpt-6-sol (ai) | Art. ... - Congedi e permessi per handicap (4): paid time, 2023 signed PDF p. 27. | confirmed | Keep normal pay for two authorised hours (one under six daily hours) or three days monthly for the disabled worker; caller verifies the choice. A wrongly unpaid day costs EUR 56.50 at level 4 in April 2026; two unpaid hours cost EUR 16.98. |
| 2026-12-27 | gpt-6-sol (ai) | 2023 replacement p. 42, first-year daily nursing rests and INPS advance. | confirmed | Ten hours at level 4 April 2026 deduct EUR 84.91 and advance the same amount from INPS; the employer does not bear the indemnity.<br>The same p. 42 limits short shifts under six hours to one nursing rest hour; at half time level 4, April 2026, EUR 8.49 is advanced for that hour. |
| 2026-12-27 | gpt-6-sol (ai) | Historical 2013 art. 22 p. 28 union dues, superseded by signed 2023 renewal p. 6; see subsequent correction review. | corrected | 2013 text uses current bundled minimum: April 2026 would yield EUR 14.69, but that text is replaced and this value does not govern April 2026. Signed 2023 p. 6 sets January minimum EUR 1418.88, hence EUR 14.19. |
| 2026-12-27 | gpt-6-sol (ai) | Ten working days of mandatory paternity leave, signed 2023 replacement pp. 40-41. | confirmed | Signed clause provides ten working days, doubled for multiple births; at level 4 April 2026 ten days deduct EUR 564.95 and produce EUR 571.23 statutory INPS indemnity. |
| 2026-12-27 | gpt-6-sol (ai) | Audit 2023 p. 6 union dues replacement of 2013 art. 22; corrected current-month base to January base. | corrected | January 2026 level 4 minimum EUR 1418.88 gives EUR 14.19; current April minimum EUR 1468.88 would wrongly withhold EUR 14.69, an error of EUR 0.50 each payment. |
| 2026-12-27 | gpt-6-sol (ai) | Five calendar months of compulsory maternity, 2023 replacement p. 40. | confirmed | The signed replacement promises a top-up to whole net daily pay, including supplementary monthly entitlements, for five months. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 127 PDF p. 85: whole net wage and INAIL advanced, including carenza. | confirmed | For four payable days in April 2026, the level 4 wage deduction is EUR 225.98, three employer carenza days EUR 169.49 and the advanced INAIL day EUR 39.62. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 61 PDF pp. 49-50: immediate 38% settlement on supplementary work up to 120 annual hours. | confirmed | A level 4 April 2026 supplementary hour costs EUR 11.89 including the normal hour and the immediate 38% settlement. The extra 50% above 120 annual hours remains open. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 31 table B PDF p. 40: three GPG daily operational function allowances. | confirmed | Coordinating EUR 3, central room EUR 4.50, airport screening EUR 2 per qualifying work day; none enters TFR. Head escort EUR 0.50 per hour remains open. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 137 p. 96, military recall; earlier referenced agreements not supplied. | flagged | Recall pay cannot be verified from these four texts; adding a fabricated rate would be unsafe. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 108 p. 75: administrative daily presence rate and qualification | confirmed | EUR 0.63 per administrative presence day; ten days yield EUR 6.30. The source does not extend the GPG extra-month exception to the administrative item. |
| 2026-12-27 | gpt-6-sol (ai) | 2023 p. 28 conditional protected transfer, not a payroll allowance | confirmed | The signed clause creates a request and an availability-dependent transfer; it does not prescribe a relocation payment. No amount has been invented. |
| 2026-12-27 | gpt-6-sol (ai) | 2024 p. 2 GPG level 4 June increase and pre-renewal minimum for the 5% tax | confirmed | The signed June level 4 minimum is EUR 1353.88; the first EUR 25.00 tranche makes the preceding minimum EUR 1328.88. December 2026 EUR 1528.88 less EUR 1328.88 is EUR 200.00. Other levels and the 2023 renewal are not inferred from this row. |
| 2026-12-27 | gpt-6-sol (ai) | Signed 2023 replacement p. 28, first and additional ninety days of protected leave | confirmed | The signed extension pays 70% of current wages, not 100%; the first ninety working days are advanced and offset against INPS contributions. |
| 2026-12-27 | gpt-6-sol (ai) | All seven June 2023 signed GPG minimum figures against the 2024 replacement for the five percent increment tax | confirmed | The signed 2023 p. 38 table gives the seven minima before the 2024 renewal. Level 6 changes by EUR 242.38 at December 2026, versus EUR 200 for level 4. |
| 2026-12-27 | gpt-6-sol (ai) | Replacement child illness leave on signed renewal page 42 versus the unpaid absence treatment | confirmed | The signed text excludes ferie, extra months and TFR accrual, not seniority. It states no salary during the leave. |
| 2026-12-27 | gpt-6-sol (ai) | Military recall cross-reference against the only signed supplied base text | flagged | Article 137 states no amount, rate or duration. The previous agreements that it incorporates are not supplied, so the recall calculation remains unverified. |
| 2026-12-27 | gpt-6-sol (ai) | Second pass over renewal pages 1-40, identifying previously omitted unpaid leave on page 26 | flagged | A three-month unpaid family rehabilitation leave had no census row; accrued benefits remain unstated and the row remains open. |
| 2026-12-27 | gpt-6-sol (ai) | Family rehabilitation unpaid leave and worker-favourable deferred-accrual reading against signed 2023 page 26 | flagged | The signed clause specifies unpaid leave but does not disallow deferred accrual; one April level 4 month loses EUR 1468.88 salary and retains EUR 244.81 nominal deferred months. |
| 2026-12-27 | gpt-6-sol (ai) | Voluntary complementary pension rates, enrolment and initial fees on signed renewal page 29 | flagged | No voluntary contribution should be charged without enrolment; employer and worker rates are 0.5% each of the TFR base, and the initial fee is EUR 15.50. The agreement has no implemented pension contribution mechanism. |
| 2026-12-27 | gpt-6-sol (ai) | Page 41 conflicting parental accrual clauses, signed 2023 renewal | flagged | Two consecutively printed paragraphs (4) disagree on accrual. Worker-favourable continued accrual is EUR 244.81 for level 4 April 2026; INPS indemnity remains open. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 31 p. 40 head-escort hourly function allowance | confirmed | The EUR 0.50 head-escort rate applies to actual service hours only at levels 4-6 and does not enter other contractual institutes. Eight hours pay EUR 4.00. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 138 p. 96 resignation for just cause and art. 139 p. 96 notice | flagged | DECLARED READING: just-cause resignation earns the indemnity despite no worked notice; at level 4 with no steps a half-month minimum is EUR 734.44 more than ordinary resignation. Art. 138 does not explicitly grant the indemnity. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 33 p. 43, annual QuAS shares for Quadri; 2023 renewal p. 29 excludes Quadri from FASIV. | confirmed | Annual EUR 350 employer and EUR 56 employee apply at Q, not FASIV EUR 10. Annual amounts are prorated monthly by the existing fund model. |
| 2026-12-27 | gpt-6-sol (ai) | 2023 renewal p. 5 unpaid elected public and national/provincial union-office leave. | flagged | DECLARED READING: no exclusion of accrual stated. A level 4 April 2026 whole month removes EUR 1,468.88 cash but keeps EUR 244.81 of two deferred twelfths rather than EUR 0. Eligibility remains caller-verified. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 102 p. 72 paid precautionary suspension versus art. 101 pp. 70-71 unpaid disciplinary suspension. | confirmed | Precautionary suspension keeps EUR 338.97 more than six unpaid disciplinary days at level 4 in April 2026; no absence deduction is submitted for precautionary time. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 74 p. 56 GPG paid break and interrupted-break recovery. | confirmed | A ten-minute break on a shift longer than six hours does not deduct EUR 1.42 at level 4 April 2026; the 30-day compensatory rest requires separate scheduling. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 120 p. 82 licence suspension and termination, partial payroll coverage. | flagged | Optional unpaid suspension for a full April at level 4 deducts EUR 1,468.88. The 180-calendar-day dismissal without notice cannot yet be calculated from this absence alone; left open. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 GPG art. 116 p. 79 against SF art. 11 p. 112, no cross-section overtime rates. | confirmed | Two GPG weekday hours at level 4 April 2026 pay EUR 22.08 at 30%, rather than EUR 21.23 at the SF 25% tier. |
| 2026-12-27 | gpt-6-sol (ai) | 2026-12-27 18:30:40 +0100; signed 2023 renewal p. 4 paid committee meeting leave, replacing the old 2013 art. 16. | confirmed | A committee member retains EUR 16.98 for two authorised meeting hours at level 4 in April 2026; the signed text caps paid meeting leave at 70 hours per year. |
| 2026-12-27 | gpt-6-sol (ai) | 2026-12-27 18:32:42 +0100; 2013 arts. 85 and 87 pp. 60-61 and art. 115 p. 79, one month and a fifteen-day fraction at exit. | confirmed | The signed text awards 25 days a year on the 5+1 rota and credits only fractions of a month exceeding 15 days. One full April month settles unused ferie at 25/12 x EUR 1,468.88/26 = EUR 117.70; fifteen days settle EUR 0. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 128 PDF pp. 85-86; insured capital for GPG death and permanent disability, reviewed 2026-12-27 18:39:07 +0100 | confirmed | EUR 51,650 death and EUR 103,300 disability capital above 50% are insurer-paid benefits upon claim, not wages; no premium amount appears in the agreement. No payroll row is computed. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 118 PDF p. 81, local cash handling rate, reviewed 2026-12-27 18:39:59 +0100 | confirmed | Cash handling is due when locally established, but the national agreement supplies no numerical rate. A local agreement must be provided before calculating this worker-specific allowance. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 27 c. 4 PDF p. 30; retain conventional tenure but not TFR tenure at contractor handover, reviewed 2026-12-27 18:40:44 +0100 | confirmed | A worker hired by the incoming employer in January 2026 with conventional service since 2004 receives six EUR 21.13 steps in April, EUR 1,595.66 against EUR 1,468.88 without retained steps. The employment period still starts January 2026. TFR for this row is not asserted. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 Art. 59 PDF p. 49, elasticity premium and written consent, reviewed 2026-12-27T18:44:43.044940+01:00 | confirmed | 20% of normal pay on every shifted hour; four level-4 hours at 1468.88 / 173 x 20% yield EUR 6.79. Written consent and ten days notice are eligibility requirements verified by caller. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 arts. 137 and 141, signed PDF pp. 96-97, death and military recall blockers reviewed 2026-12-27T18:46:57.496141+01:00 | flagged | Death does not remove accrued TFR under art. 141; no recipient or separate amount is stipulated in the supplied text. The post-1990 annual base is not yet fully verified.<br>Military recall refers to earlier agreements not supplied. No payroll amount or accrual is claimed; the row remains unverified. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 85 declaration signed PDF p. 61, distinct public holiday during annual leave, reviewed 2026-12-27T18:47:35.246860+01:00 | flagged | A listed holiday during annual leave owes an additional daily quota on top of monthly pay, EUR 56.50 for level 4 in April 2026. A weekly-rest overlap is not proof of this separate condition; the row remains absent. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 arts. 31 and 110, PDF pp. 41 and 76; reviewed 2026-12-27T18:53:02+01:00 | confirmed | The individual personal element is paid in the month and thirteenth; employer supplies the matured and indexed amount. Art. 110 caps the converted third element at EUR 20.66 for a worker employed at the end of 1995. No old classification tables were inferred. |
| 2026-12-27 | gpt-6-sol (ai) | 2023 renewal PDF p. 32, elected safety representative paid time, reviewed 2026-12-27T18:55:36+01:00 | flagged | Paid elected-representative time preserves EUR 16.98 for two hours at level 4. OCR of annual quotas is uncertain and eligibility must be verified by employer. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 120 PDF p. 82, elected unpaid suspension, reviewed 2026-12-27T18:55:36+01:00 | confirmed | Employer-elected unpaid absence removes EUR 1,468.88 in a level-4 April month; optional no-notice end after 180 calendar days is not automatic and may be changed by local agreement. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 111 PDF p. 77, six-step maximum, reviewed 2026-12-27T19:01:06+01:00 | confirmed | Pre-2013 hire at six steps receives level-4 2026 pay EUR 1,595.66: EUR 1,468.88 plus six times EUR 21.13. Historical fractions need an employer-supplied amount. |
| 2026-12-27 | gpt-6-sol (ai) | 2023 renewal PDF p. 41, holiday within maternity or parental leave, reviewed 2026-12-27T19:01:06+01:00 | confirmed | The two listed April holidays inside maternity yield EUR 21.60 employer integration after the INPS daily share at level 4. Parental leave uses the same holiday target; 4 October is excluded by the closed holiday list. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 80 PDF pp. 58-59, overtime rate on unanswered union request, reviewed 2026-12-27T19:01:06+01:00 | confirmed | The caller's stated multiplier 1.50 pays two level-4 overtime hours EUR 25.47, EUR 3.39 more than normal overtime. Employer must establish the missed 30-day deadline. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 108 PDF pp. 74-75, GPG risk assignment daily rates | confirmed | Risk on ten fixed-watch days is EUR 6.50; road-zone days EUR 31.20 at any GPG level. Other risk assignments in the same table cannot be cumulated. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 art. 61 PDF pp. 49-50 supplementary hours past 120 yearly | confirmed | Two excess hours at level 4 in April 2026: EUR 31.92 if the optional immediate 38% settlement was elected, including the 50% extra. |
| 2026-12-27 | gpt-6-sol (ai) | 2023 parental leave PDF p. 41 | confirmed | Eight hours of parental leave at level 4 April 2026 deduct EUR 67.93 and pay EUR 45.70 statutory INPS on a stated base in the tested reading; eligibility and local agreement still require caller facts. |
| 2026-12-27 | gpt-6-sol (ai) | 2013 historical TFR PDF pp. 98-99 | confirmed | The 1982-1989 accrual is an historical balance, not a 2026 wage rule. |
| 2026-12-28 | gpt-6-sol (ai) | Voluntary complementary pension rates and joining fee, signed renewal PDF p. 29 | confirmed | Each enrolled worker owes 0.5% on the TFR base from each side; first enrolment adds the printed fixed fee. No voluntary contribution is inferred without enrolment. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 art. 84 PDF p. 60, GPG and administrative permits and January settlement | flagged | Six replaced holidays and six GPG days, plus one for the GPG 5+1 rota; administrative workers receive three instead of six GPG days. Employee roles must identify administrative and 5+1 staff; the existing rota field does not itself assign a role. |
| 2026-12-28 | gpt-6-sol (ai) | September 2025 GPG one-off eligibility and full-time level 4 amount, signed 2 December 2024 p. 1 and 30 May 2023 p. 43 | flagged | Third tranche is conditional on service on 30 May 2023 and September 2025; transfer early exits need pro-rata settlement not covered by the existing instalment field. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 art. 141 PDF p. 99, the closed annual TFR list and statutory IVS deduction | corrected | "Per determinare la base annua utile per il calcolo del TFR si devono computare esclusivamente i seguenti elementi: stipendio o salario unico nazionale [...] Eventuali scatti di anzianità Tredicesima e quattordicesima [...] Eventuali superminimi ed assegni ad personam"; "Rimborsi spese, compensi per lavoro straordinario [...] non sono in ogni caso computabili" (p. 99). The EUR 0.22 discrepancy comes from statutory 2026 IVS minimum EUR 1,511.00: 0.50% is EUR 7.56, not EUR 7.34 on monthly pay. Overtime raises the IVS deduction but not the gross TFR base. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 art. 34 guaranteed pay and annual commission average for subordinate producers and collectors (checked at 2026-12-28T13:32:21.635684+01:00) | corrected | The signed 2013 art. 34 requires at least the level minimum each month, and the annual commission average for ferie and extra months. The caller must state the fixed pay and annual average; other classifications at the same levels are not commission workers. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 art. 34 annual-average minimum for additional months and ferie (checked at 2026-12-28T13:44:24.539658+01:00) | demoted | Correction: art. 34 makes extra-month and ferie pay the greater of the average commissions alone and the level minimum, not the fixed part plus the average. Only the monthly floor is implemented; the census row is demoted to absent until a correct extra-month and ferie mechanism exists. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 art. 85 holiday crossed during ferie, checked at 2026-12-28T13:52:12+01:00 | corrected | Art. 85 p. 61 grants another daily quota to a worker taking ferie across an art. 88 weekday holiday. April 2026 level 4: EUR 56.50; distinct from art. 89 rest-day quota. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 art. 108 p. 75 GPG daily allowances in the thirteenth; checked at 2026-12-28T14:14:44+01:00 | corrected | The two GPG daily allowances enter only the thirteenth: ten nights at EUR 5.61 plus ten risk days at EUR 3.12 each month average EUR 87.30; administrative EUR 0.63 does not enter. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 art. 34 p. 44 annual commission floor, checked 2026-12-28T14:32:05.899428+01:00 | corrected | Annual commissions EUR 12,000/12 below level 4 minimum EUR 1,468.88 in June 2026: fourteenth EUR 1,468.88, not EUR 2,000; two April ferie days add EUR 36.07 relative to fixed EUR 1,000. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 art. 125 PDF p. 84, certified episode preservation; checked 2026-12-28T14:45:48.439977+01:00 | corrected | A certificate before day 240 extends job preservation to day 300 only for one illness; day 301 ends it. The employer top-up still ends at 180 days. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 art. 72 PDF p. 55, recovered daily rest after thirty days; checked 2026-12-28T14:54:31.564501+01:00 | corrected | Two hours recovered late pay EUR 6.79 at level 4 in April 2026; no premium for the same hours if recovered by day 30. |
| 2026-12-28 | gpt-6-sol (ai) | 2013 arts. 81-82 PDF p. 59, five-percent bank and unused hours; checked 2026-12-28T14:59:07.878194+01:00 Art. 141 p. 99 excludes this compensation from TFR. | corrected | Two separately stated April weekday hours pay EUR 0.42 each (EUR 0.84); one unspent weekday hour in December 2026 pays EUR 11.93 with its own 30% tier and another 5%.<br>Art. 141 excludes the art. 82 damages and overtime from TFR: two June hours EUR 22.92 of bank payout add EUR 0 to TFR. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | GPG Senior Manager (Quadro) — maximum operational and managerial responsibility | € 2,434.74 | 2026-12-01 |
| `1` | GPG Grade 1 — security guard with operational responsibilities | € 2,086.89 | 2026-12-01 |
| `2` | GPG Grade 2 — highly specialist security guard | € 1,946.09 | 2026-12-01 |
| `3` | GPG Grade 3 — specialist security guard | € 1,723.31 | 2026-12-01 |
| `4` | GPG Grade 4 — qualified security guard (contractual reference level) | € 1,528.88 | 2026-12-01 |
| `5` | GPG Grade 5 — security guard with specific qualification | € 1,450.44 | 2026-12-01 |
| `6` | GPG Grade 6 — security guard, basic duties | € 1,350.44 | 2026-12-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 31.30 |
| `1` | € 26.12 |
| `2` | € 23.83 |
| `3` | € 22.46 |
| `4` | € 21.13 |
| `5` | € 20.52 |
| `6` | € 19.66 |

## Apprenticeship

**professionalizzante** (type: `percentage`)  
Destination levels: `6`, `5`, `4`, `3`, `2`, `1`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "vigilanza-privata-assiv/terziario_tax_sector_unverified · inps_employer · impact unknown · resolved"
    INPS SECTOR: the INPS Manuale di classificazione dei datori di lavoro (May 2021, PDF p. 246, https://www.inps.it/content/dam/inps-site/pdf/allegati/3212KEY-manuale_di_classificazione_dei_datori_di_lavoro_maggio_2021.pdf, sha256 ad8704fbb47ccf22b7f3728a2537351294a12b2aa031a7bb2cce88121d884678) classes '80.10.00 Servizi di vigilanza privata' under CSC 70708, settore 7 'TERZIARIO (COMMERCIO, SERVIZI, PROFESSIONI E ARTI)' (p. 36): the terziario contribution table. An employer's own matricola may carry other authorisation codes, which the caller states.

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved: INPS classification manual read on 2026-11-14.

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

### Without monetary impact

!!! note ""
    COMPORTO OF ONE ILLNESS: up to 300 days of the same illness in the calendar year when certified as such before the 240 days; the engine ends the comporto at 240 days. The days past 180 are unpaid either way.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Tabelle retributive dell'accordo integrativo del 16 febbraio 2024, Vigilanza privata, Paga Conglobata dal 1/6/2023 al 1/12/2026 (firmate) | tabella_retributiva | 2024-02-16 | [↗](https://www.univigilanza.it/download.aspx?file=/public/ccnl/Tabelle_Retributive_Accordo_Integrativo_Filcams_Fisascat_UILTuCS_16_Febbraio_2024.pdf) |
| Ipotesi di accordo del 16 febbraio 2024, CCNL Vigilanza privata e servizi di sicurezza (firmata) | associazione | 2024-02-16 | [↗](https://www.univigilanza.it/download.aspx?file=/public/ccnl/Accordo_Integrativo_Vigilanza_Privata_e_Servizi_di_Sicurezza_Filcams_Fisascat_UILTuCS_16_Febbraio_2024.pdf) |
| Ipotesi di accordo del 30 maggio 2023, CCNL Vigilanza privata e servizi di sicurezza (firmata) | associazione | 2023-05-30 | [↗](https://www.univigilanza.it/download.aspx?file=/public/ccnl/Accordo_Vigilanza_Privata_e_Servizi_di_Sicurezza_Filcams_Fisascat_UILTuCS_30_Maggio_2023.pdf) |
| Tabelle dell'accordo del 30 maggio 2023 (firmate) | tabella_retributiva | 2023-05-30 | [↗](https://www.univigilanza.it/download.aspx?file=/public/ccnl/Tabelle_Accordo_Vigilanza_Privata_e_Servizi_di_Sicurezza_Filcams_Fisascat_UILTuCS_30_Maggio_2023.pdf) |
| CCNL Istituti e Imprese di Vigilanza Privata e Servizi Fiduciari 8 aprile 2013 (ASSIV, FILCAMS, FISASCAT, UILTUCS), copia ricercabile ADAPT | altro | 2013-04-08 | [↗](https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf) |
| CCNL Istituti e Imprese di Vigilanza Privata e Servizi Fiduciari 8 aprile 2013, copia ASSIV (scansione con timbro di deposito al Ministero) | associazione | 2013-04-08 | [↗](https://www.assiv.it/wp-content/uploads/2018/11/CCNL_Filcams_Fisascat_.pdf) |
| CNEL, CCNL di settore vigenti e ultrattivi (foglio '1 - CCNL settore - elenco', riga 91: HV17) | cnel | — | [↗](https://www.cnel.it/media/docs/default-source/archivio-contratti---cartelle-excel/ccnl-di-settore-vigenti-e-ultrattivi.xlsx?sfvrsn=eb19a03c_18) |
| Signed 30 May 2023 renewal and replacement shared clauses, CNEL deposit 229029 | associazione | 2023-05-30 | [↗](https://www.cnel.it/Archivio-Contratti) |

??? note "Coverage notes"
    SCOPE: GPG section only (Guardie Particolari Giurate, livelli Q e 1-6). The Servizi Fiduciari/Sicurezza section (livelli A-E, 9 tranches from 01/08/2022) is a distinct salary table and would be a separate data file.
    
    CNEL CODE: HV17. The CNEL list of the CCNL in force (https://www.cnel.it/media/docs/default-source/archivio-contratti---cartelle-excel/ccnl-di-settore-vigenti-e-ultrattivi.xlsx?sfvrsn=eb19a03c_18, sha256 b7c4a7c4f10b13a789b467c73c319c54fe8f623a65c53be725f74fd7a7ead2c4, sheet '1 - CCNL settore - elenco', row 91) reads 'HV17 | CCNL vigilanza privata e servizi di sicurezza | ANIVP; ASSIV; UNIV; LEGACOOP PRODUZIONE E SERVIZI; AGCI SERVIZI; CONFCOOPERATIVE LAVORO E SERVIZI | FILCAMS CGIL; FISASCAT CISL; UILTUCS UIL | UGL SICUREZZA CIVILE'. The UNIV page that named HV40 as the code of the sector is not followed: HV40 is not the code the CNEL list gives this CCNL.
    
    SALARY MODEL: conglobated (paga base tabellare conglobata). Sources: (1) 2024 integrative accord salary table header reads 'Paga Conglobata' explicitly; (2) Art. 112 base CCNL 2013: 'stipendio o salario unico nazionale (paga base tabellare conglobata).' Back-calculation: 4° livello 01/06/2023 = 1328.88 / 173 = 7.68 EUR/h; 1° livello = 1772.60 / 173 = 10.25 EUR/h; Q = 2049.03 / 173 = 11.84 EUR/h. Non-integer results confirm conglobated total (not an integer-multiple hourly rate), consistent with historical accumulation of contingenza increments. fixed_allowances=[] for all levels.
    
    SALARY TRANCHES: 6 tranches modelled (01/06/2023 to 01/12/2026), read directly from the signed table of the integrative agreement of 16 February 2024 (https://www.univigilanza.it/download.aspx?file=/public/ccnl/Tabelle_Retributive_Accordo_Integrativo_Filcams_Fisascat_UILTuCS_16_Febbraio_2024.pdf, sha256 d98f968443033cd953e1a50f6019004eb576292532aea6a89d1c8b105e454d5b, PDF p. 1, 'Paga Conglobata' by level Q and 1-6). The agreement itself (https://www.univigilanza.it/download.aspx?file=/public/ccnl/Accordo_Integrativo_Vigilanza_Privata_e_Servizi_di_Sicurezza_Filcams_Fisascat_UILTuCS_16_Febbraio_2024.pdf, sha256 fd68b1595ce13a6013a9d37035311d2466d681eab93c85659ff3e9e0061ab14c, PDF p. 2) replaces the tables of art. 106 CCNL 2013 as modified on 30 May 2023 and prints levels 4 and 6, the others following by the conventional parameters. The column at 01/03/2016 predates the renewal and is not modelled.
    
    LEVEL ORDERING: CCNL numbering is counter-intuitive — level '6' is the entry level (lowest salary) and 'Q' (Quadro) is the highest. order=1 corresponds to level 6 (lowest), order=7 to level Q (highest). Salary strictly monotone across all 6 tranches: verified.
    
    HOURLY DIVISOR: 173. Source: Art. 115 base CCNL 2013 — 'dividendo convenzionalmente la retribuzione stessa per 173.' Consistent with 40h/week standard (Art. 71, base CCNL 2013).
    
    ADDITIONAL MONTHS: 14 (tredicesima + quattordicesima). Source: Art. 117 base CCNL 2013. Confirmed applicable to part-time workers too (Art. 64, base CCNL 2013).
    
    COMPORTO AND PAID DAYS (Artt. 124-125, CCNL 2013 (unchanged by the renewal of 30 May 2023), PDF p. 83-84, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): 'ha diritto alla normale retribuzione netta mensile [...] per un periodo massimo di 180 giorni'; 'ha diritto alla conservazione del posto di lavoro per i seguenti periodi: - fino a 240 (duecentoquaranta) giorni di malattia riferibile a più episodi morbosi, nell'arco di un anno solare'. Modelled as sickness_rules.comporto_calendar_year with max_duration_days 240; a tier at 0 from the seventh month of 30 days ends the pay on day 180 of the relapse chain.
    
    REST-DAY WORK (GPG art. 73, ADAPT PDF p. 55, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): 30% of normal daily pay when rest is recovered within seven days, or 40% in its place after seven consecutive days of work. Bands GPG_RIPOSO_SETTIMANALE and GPG_RIPOSO_SETTIMANALE_OLTRE_7 select by event service, once per day; monthly minimum and scatti /26 (arts. 105, 115). Third pay elements are not inferred.
    
    TERMINATION NOTICE (art. 139 of the CCNL of 8 April 2013): Quadro and level 1 2, 3, 4 months up to 5, up to 10, over 10 years; level 2 1 month; the others 15 days. Over ten years the article names the Quadro and the first level alone: the others keep the term before it. From the next 1st or 16th, the same for resignation.
    
    TERMINATION NOTICE, special cases not read: 'le ferie non possono essere concesse durante il periodo di preavviso di licenziamento' (p. 61), which the caller keeps to; past the comporto the employer may dismiss 'senza obbligo di preavviso' (p. 84): the run pays the notice there too, since art. 2110 c. 2 c.c. lets the employer withdraw 'a norma dell'art. 2118', the article of the notice (worker-favourable reading); 180 days without the decree of guard or the licence end the employment 'senza preavviso o indennità sostitutiva' (p. 82): the employer then requests no NoticeIndemnityEvent.
    
    PAID BEREAVEMENT LEAVE (2023 renewal PDF p. 25, Permessi per decessi e gravi infermità, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "hanno diritto a tre giorni complessivi di permesso retribuito all'anno" Transformation: Three working days per year; no unpaid absence. The caller verifies the qualifying event and sends no unpaid AbsenceEvent; ordinary fixed pay and accrual continue.
    
    PAID BLOOD LEAVE (2023 renewal PDF p. 26, Permessi per donatori di sangue, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "hanno diritto ad un riposo di 24 (ventiquattro) ore decorrente dal momento in cui si sono assentati dal lavoro ed alla corresponsione della retribuzione" Transformation: Twenty-four hours of paid rest from the start of the absence; no unpaid absence. The caller verifies the qualifying event and sends no unpaid AbsenceEvent; ordinary fixed pay and accrual continue.
    
    PAID MARROW LEAVE (2023 renewal PDF p. 26, Permessi per donatori di midollo osseo, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "hanno diritto alla retribuzione per le giornate di degenza ospedaliera occorrenti al prelievo del sangue midollare nonché per le successive giornate di convalescenza necessarie ai fini del completo ripristino dello stato fisico del donatore" Transformation: Pay preliminary assessments, hospital days and certified recovery without an unpaid absence. The caller verifies the qualifying event and sends no unpaid AbsenceEvent; ordinary fixed pay and accrual continue.
    
    PAID ELECTION LEAVE (2023 renewal PDF p. 27, Permessi per elezioni, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "I giorni di assenza dal lavoro compresi nel periodo di cui al comma precedente sono considerati, a tutti gli effetti, giorni di attività lavorativa." Transformation: Treat election duty as days worked; ordinary pay and accrual continue. The caller verifies the qualifying event and sends no unpaid AbsenceEvent; ordinary fixed pay and accrual continue.
    
    PAID MARRIAGE LEAVE (2023 renewal PDF p. 23, Congedo per matrimonio, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "Il personale, che non sia in periodo di prova, ha diritto ad un congedo straordinario retribuito di quindici giorni di calendario per contrarre matrimonio o unione civile." Transformation: Pay fifteen calendar days for an employee outside probation; no unpaid absence. The caller verifies the qualifying event and sends no unpaid AbsenceEvent; ordinary fixed pay and accrual continue.
    
    JUST-CAUSE DISMISSAL (2013 PDF p. 96, art. 138, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): "senza preavviso, per giusta causa;" Transformation: employer dismissal for just cause is without a notice period or its indemnity; caller supplies EmploymentPeriod.just_cause=True. No NoticeIndemnityEvent is owed.
    
    PAID PAID_TIME_OFF_COURT_WITNESS (2013 PDF p. 82, Art. 121, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): "La G.P.G. chiamata a testimoniare in processi inerenti il servizio prestato (non in conflitto con gli interessi dell’Istituto), è da considerarsi in servizio a tutti gli effetti con diritto alla normale retribuzione" Transformation: Treat qualifying service-related testimony as paid working time; the caller checks eligibility and sends no unpaid absence.
    
    PAID UNION_LEAVE_ASSEMBLY_THIRTEEN_HOURS (2023 PDF p. 4, Art. ... - Assemblee, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "Le riunioni potranno essere tenute fuori dall'orario di lavoro nonché, entro il limite di 13 ore annue, regolarmente retribuite, durante l'orario di lavoro, compatibilmente con le esigenze di servizio." Transformation: Keep full monthly pay for an authorised assembly hour within the thirteen-hour annual cap; caller tracks the cap per unit.
    
    PAID PRENATAL_LEAVE_PAID_VISITS (2013 PDF p. 87, Art. 129 n. 6, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): "Le lavoratrici gestanti hanno diritto a permessi retribuiti per l’effettuazione di esami prenatali, accertamenti clinici o visite mediche specialistiche, nel caso in cui questi debbono essere eseguiti durante l’orario di lavoro." Transformation: Keep ordinary wage for documented prenatal visits during working hours, without an unpaid absence.
    
    PAID DISABILITY_LEAVE_THREE_DAYS_MONTHLY (2023 PDF p. 27, Art. ... - Congedi e permessi per handicap (2), https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "il lavoratore ha diritto a fruire di tre giorni di permesso mensile retribuito coperto da contribuzione figurativa" Transformation: Keep normal pay for up to three authorised monthly disability-care leave days; statutory INPS financing and eligibility checked upstream.
    
    PAID DISABILITY_LEAVE_HOURLY_DAILY (2023 PDF p. 27, Art. ... - Congedi e permessi per handicap (4), https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "può usufruire alternativamente di due ore di permesso giornaliero retribuito (se l'orario di lavoro è inferiore a 6 ore giornaliere, il permesso retribuito è pari a un’ora) oppure di tre giorni di permesso retribuito mensile, anche frazionabile in ore." Transformation: Keep normal pay for two authorised hours (one under six daily hours) or three days monthly for the disabled worker; caller verifies the choice.
    
    NURSING REST (signed 2023 renewal PDF p. 42, Articolo ... - Riposi giornalieri, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "Il riposo è uno solo quando l'orario giornaliero di lavoro è inferiore a sei ore." "Per detti riposi, è dovuta dall'INPS un'indennità pari all'intero ammontare della retribuzione relativa ai riposi medesimi. L'indennità è anticipata dal datore di lavoro." Transformation: In the first year, the employer advances the full pay for daily nursing rest hours and offsets the wage deduction with the INPS indemnity. At level 4 April 2026 ten hours are EUR 84.91 in each direction; the payroll gross includes the advance separately. On a four-hour shift one hour is EUR 8.49 deducted and advanced, not two.
    
    PATERNITY LEAVE (signed 2023 renewal PDF pp. 40-41, Art. ... - Congedo di paternità obbligatorio, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "Il padre lavoratore dipendente si astiene dal lavoro per un periodo di 10 giorni lavorativi (non frazionabili a ore e fruibili anche in via non continuativa), nell'arco temporale che va dai 2 mesi precedenti la data presunta del parto fino ai 5 mesi successivi alla nascita. Il congedo è fruibile, entro lo stesso arco temporale, anche in caso di morte perinatale del figlio. In caso di parto plurimo, la durata del congedo è aumentata a 20 giorni lavorativi." Transformation: ten working days of INPS-funded mandatory leave, twenty for multiple births. One worker states the dates, not the engine. At level 4 April 2026 ten working days deduct EUR 564.95 from ordinary pay and the INPS indemnity is EUR 571.23, on the statutory 14/12 base.
    
    2013 art. 137, PDF p. 96, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79: "In caso di richiamo alle armi o di istituzione di un servizio civile obbligatorio tornano in essere le normative già previste nei precedenti CCNL per il servizio militare obbligatorio." Transformation: the agreement refers the amount and accrual rules to earlier agreements not among the supplied signed texts; no safe payroll amount can be computed without those texts. Do not treat recall as ordinary paid leave or as unpaid leave by inference.
    
    2023 signed renewal, PDF p. 28, gender-violence leave and transfer, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e: "Il dipendente inserito nei percorsi di protezione di cui alcomma 1, può presentare domanda di trasferimento presso altro servizio/ appalto, anche ubicato in altro comune. Entro 7 giorni dalla suddetta comunicazione, l’azienda, verificata la disponibilità di posizioni lavorative in altri servizi/appalti, si impegna a trasferire il dipendente." Transformation: the transfer is conditional on a vacant position, with a seven-day response, and specifies no relocation allowance, expense reimbursement, or change in wage; do not generate a lump sum. Existing wage and leave rights remain distinct.
    
    Military recall (2013 Art. 137, PDF p. 96, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): "In caso di richiamo alle armi o di istituzione di un servizio civile obbligatorio tornano in essere le normative già previste nei precedenti CCNL per il servizio militare obbligatorio." Transformation: the clause incorporates the earlier agreements without stating a benefit or rate; those agreements are not among the signed supplied texts. Do not invent a recall indemnity or close the census row. Euro impact cannot be determined from the supplied sources.
    
    Page-by-page audit of the signed 2023 renewal, PDF p. 26, https://www.cnel.it/Archivio-Contratti, sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e: "aspettativa non retribuita per concorrere al programma terapeutico e socio-riabilitativo del tossicodipendente" and "per un periodo massimo di tre mesi non frazionabile e non ripetibile." Transformation: model the unpaid month separately from paid marrow donor leave. DECLARED READING: accrue deferred months because this article does not exclude them (EUR 244.81 per month at level 4); the caller verifies the three-month limit and certification. Payroll method: AbsenceEvent(no_pay_due=True, suspends_accrual=False), using the verified daily divisor under work_rules.absence_rules.
    
    Supplementary pension, signed 2023 renewal PDF p. 29, https://www.cnel.it/Archivio-Contratti, sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e: "L’associazione ai predetti Fondi pensioni avviene mediante adesione volontaria"; "0,50% della retribuzione utile per il computo del TFR a carico del lavoratore"; "0,50% della retribuzione utile per il computo del TFR a carico del datore di lavoro"; "una quota una tantum, non utile ai fini pensionistici, da versarsi all’atto dell’iscrizione, pari a euro 15,50 di cui euro 11,88 a carico dell’azienda e euro 3,62 a carico del lavoratore." Transformation: no voluntary wage deductions or employer contributions absent affirmative enrolment; if enrolled, 0.5% each side of the TFR base and the stated initial fees. At level 4, EUR 1,468.88 x 0.5% = EUR 7.34 each if the TFR base equals the monthly minimum. Silent worker election after six months is distinct from voluntary contributions: the clause redirects TFR only. TFR diversion options are 3.45% or 6.91% of the TFR base, but no election or base can be inferred. No pension contribution mechanism is wired in this agreement; the census row remains open.
    
    Page-by-page audit of the signed 2023 renewal PDF p. 41, https://www.cnel.it/Archivio-Contratti, sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e, section Congedo parentale, two contradictory paragraphs both numbered (4): "I periodi di congedo parentale sono computati nell’anzianità di servizio, esclusi gli effetti relativi alle ferie e mensilità supplementari." and "I periodi di congedo parentale sono computati nell’anzianità di servizio e non comportano riduzione di ferie, riposi, mensilità supplementari." Transformation: DECLARED READING in favour of the worker preserves accrual; one April 2026 month at level 4 retains EUR 244.81 in thirteenth and fourteenth nominal credit (2 x 1468.88 / 12). This conflict is not settled by the signed text; parental INPS amount still uncomputed. Do not mark the parental_hourly census row implemented.
    
    2013 Art. 138 - Recesso, PDF p. 96, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79: "senza preavviso, per giusta causa;" and "per dimissioni con le modalità di cui alla Legge 92/2012." Transformation: DECLARED READING in favour of the employee: the resignation with just cause requires no notice worked but pays the indemnity in place of notice; plain resignation does not. Art. 139 p. 96 sets 15 days for level 4. With only the EUR 1,468.88 April 2026 minimum and no seniority increment the half-month difference is EUR 734.44 versus EUR 0 for an ordinary resignation. The signed article does not explicitly say whether the employer owes it; the engine general termination mechanism applies.
    
    2023 unpaid elected public/union office leave, PDF p. 5, https://www.cnel.it/Archivio-Contratti, sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e: "I lavoratori che siano eletti membri del Parlamento nazionale o di assemblee regionali ovvero siano chiamati ad altre funzioni pubbliche elettive possono, a richiesta, essere collocati in aspettativa non retribuita per tutta la durata del loro mandato; la medesima disposizione si applica ai lavoratori chiamati a ricoprire cariche sindacali, provinciali e nazionali." Transformation: Unpaid elected public or provincial/national union office leave deducts the unworked days at the normal daily wage over 26. DECLARED READING: the text does not exclude accrual; preserve deferred months and ferie rather than suspending them. At level 4 in April 2026 a whole month deducts EUR 1,468.88; the two extra-month twelfths of EUR 244.81 remain versus EUR 0 under non-accrual. Caller certifies elected office and duration.
    
    2013 Art. 102 - Sospensione cautelare, PDF p. 72, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79: "Durante il periodo di sospensione cautelare il lavoratore avrà comunque diritto alla normale retribuzione." Transformation: the precautionary absence retains the full monthly normal wage (no unpaid AbsenceEvent). Unlike an unpaid disciplinary suspension of six days, level 4 April 2026 keeps EUR 338.97 more. Caller distinguishes the two suspensions.
    
    2013 Art. 74 - Pause, PDF p. 56, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79: "Qualora l’orario giornaliero ecceda il limite di sei ore consecutive, il personale del ruolo tecnico operativo, beneficerà di un intervallo per pausa retribuita da fruirsi sul posto di lavoro della durata di minuti dieci"; "al lavoratore dovranno essere concessi riposi compensativi di pari durata, da godersi entro i trenta giorni successivi." Transformation: for a GPG shift exceeding six consecutive hours the ten-minute break remains paid: submit no unpaid absence. If interrupted without later break on the shift, ten minutes of compensatory rest are due within 30 days. For level 4 April 2026 retaining ten minutes of pay is EUR 1.42 compared to unpaid time. The engine does not track the compensatory-rest deadline; the caller must track it.
    
    2013 Art. 120 - Rinnovi, PDF p. 82, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79: "Nel caso di sospensione o di mancato rinnovo del decreto di nomina a guardia particolare giurata e/o della licenza di porto d’ armi, il datore di lavoro potrà sospendere dal servizio e dalla retribuzione il lavoratore." "Trascorso un periodo di 180 giorni di calendario senza che il lavoratore sia ritornato in possesso dei documenti di cui sopra, il datore di lavoro potrà risolvere il rapporto di lavoro per tale motivo senza preavviso o indennità sostitutiva." Transformation: only when the employer elects suspension on the GPG licence loss, an unpaid absence removes the monthly wage (EUR 1,468.88 for April 2026 level 4); after 180 calendar days the employer may end without notice, subject to different local terms. The present rule has no 180-day validation or special end cause, so the census row remains open. The text does not state whether deferred wages accrue during suspension: no unverified deduction is inferred.
    
    2013 Art. 116(c) GPG, PDF p. 79, and separately Servizi Fiduciari Art. 11, PDF p. 112, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79: "30% dal primo aprile 2006 per le ore prestate in giorni feriali" (GPG); "STRAORDINARIO FERIALE        DIURNO                 fino 48a ora settimanale 25% - dalla 49a ora 30%" (SF only). Transformation: two weekday GPG hours use 130% of the EUR 1,468.88/173 hourly minimum, EUR 22.08, never SF 125% (EUR 21.23). The SF section begins at PDF p. 102; it is not applicable to HV17 GPG.
    
    PAID UNION COMMITTEE LEAVE (signed 2023 renewal PDF p. 4, Art. ... - Permessi sindacali retribuiti, https://www.cnel.it/Archivio-Contratti sha256 97aec007982a8bbc0e439f38d12c9422e1104034cc26290981559061cfec8a8e): "I componenti dei Consigli o Comitati di cui alla lettera a) dell’art. ... hanno diritto a permessi retribuiti per partecipare alle riunioni degli organi suddetti nella misura massima di settanta ore annue." Transformation: authorised committee members retain their ordinary pay for meeting hours, up to 70 per year; the caller checks membership and tracks hours. Two paid hours at level 4 in April 2026 retain EUR 16.98 compared to unpaid absence.
    
    2013 art. 141, signed PDF p. 97, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79: "In ogni caso di cessazione del rapporto di lavoro subordinato, il prestatore di lavoro ha diritto al trattamento di fine rapporto." Transformation: death is a cessation too; do not suppress accrued TFR merely because the worker died. The signed clause does not state a recipient or a separate death indemnity; do not invent one. Post-1990 TFR remains absent until its entire wage base and the EUR 0.21 discrepancy are resolved. 2013 art. 137, PDF p. 96: "In caso di richiamo alle armi o di istituzione di un servizio civile obbligatorio tornano in essere le normative già previste nei precedenti CCNL per il servizio militare obbligatorio." Transformation: no amount or accrual can be verified without the earlier signed CCNL; military recall remains unverified, not incorrectly treated as paid or unpaid absence.
    
    2013 art. 85 dichiarazione a verbale, signed PDF p. 61, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79: "Qualora nel corso delle ferie venga a cadere una festività nazionale e infrasettimanale di cui al successivo art. 88, spetterà al lavoratore in aggiunta alla normale retribuzione una quota giornaliera di tale retribuzione." Transformation: a listed public holiday within annual leave pays another day of normal wage on top of the month, not just preservation of the month. At level 4 April 2026 this is EUR 1,468.88 / 26 = EUR 56.50 per qualifying holiday. The paid_in_ferie rule separately tests Easter Monday within three days of leave. A span starting in a prior month requires another leave event for this month.
    
    SENIORITY triennale (36 months), max 6 scatti; per-level amounts from Art. 111 base CCNL 2013 (Q=31.30, 1°=26.12, 2°=23.83, 3°=22.46, 4°=21.13, 5°=20.52, 6°=19.66), effective 01/02/2013 and assumed current: the 2023 accord (30/05/2023) covers salary tranches and una tantum only, the 2024 integrative accord salary tables only. The 2023 clause on 'permanenza nei Livelli VI e V ... da 24 a 18 mesi' concerns classificatory progression, not seniority.
    
    APPRENTICESHIP professionalizzante, 100% of the destination level for the whole period, GPG levels 6 to 1 (Quadri are not a destination). Texts not found: the CCNL of 8 April 2013 (PDF p. 46, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79) leaves arts. 35-51 to an annex 'Riordino della disciplina del rapporto di apprendistato' that no copy read holds (CNEL HV17 archive, ASSIV, ANIVP, UNIV, UILTUCS, the agreements of 2023 and 2024). The 'CCNL 21/11/2024 Art. 86' quoted before is another CCNL. Without a signed clause that under-grades the apprentice or pays a percentage, the apprentice is paid the level of the job: 100% is also the ceiling D.Lgs. 81/2015 art. 42 c. 5 b allows. The track length is not modelled; the law caps it at three years (art. 44 c. 2, https://www.gazzettaufficiale.it/eli/gu/2015/06/24/144/so/34/sg/pdf, sha256 3a019a68a39ea23241f145e96ea144fecd2d1dd4aae290921c3d62100c8901db, PDF p. 30).
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own, and no apprentice amount is modelled. The engine pays no increment during the apprenticeship (provisional); the run is affected when the apprentice has matured increments the level pays. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    

## Raw data

The contract file this page is generated from: [`agreement/vigilanza-privata-assiv.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/vigilanza-privata-assiv.json).

## Usage example

```python
--8<-- "docs/examples/agreement/vigilanza-privata-assiv/example.py"
```
