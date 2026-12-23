# CCNL Attivita Minerarie (ASSORISORSE)

| | |
|---|---|
| **CNEL code** | `B282` |
| **Sector** | Industria estrattiva - Miniere, cave, saline, metallurgia estrattiva |
| **Family** | `materiali-estrattive` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-07-11 |
| **Workers (est.)** | ~3000 |
| **Ruleset version** | `2026.1` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - ASSORISORSE
    - FILCTEM-CGIL
    - FEMCA-CISL
    - UILTEC-UIL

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

3 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 93 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-07-11 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | The minimi of the nine levels against Art. 17 of the renewal of 13 July 2022. | corrected | Art. 17 (p. 9 of the scan, read by OCR and on the page image): the 36 minimi of the nine levels at 1-1-2022, 1-1-2023, 1-12-2023 and 1-1-2025 move from assumed to verified.<br>Corrected: level 8 at 1-1-2022 is printed 1.557,23, and 1.557,23 + 33,33 (the first tranche at parameter 100) gives the 1.590,56 printed for 1-1-2023; the file held 1.557,28. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | seniority_not_modelled: The 2017 renewal abolishes new scatti from 1 April 2017. The agreement sets maximum_count=0 and amount_by_level={}, so no new increments accrue. For a worker with a documented post-absorption residual, SeniorityFact.earned.monthly is returned unchanged by earned_seniority (zero r |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-29 | claude-opus-5-5 (ai) | Arts. 8 (impiegati) and 11 (operai) and n. 10 (apprentices) of the testo integrale of 20 December 2000; renewals 2008-2025 and the accordo interconfederale of 27 October 1946 checked. | corrected | Art. 8: impiegati, a fraction over 15 days counts whole; recorded as accrual_rule_by_category[impiegato].<br>Art. 11: operai, no fraction rule; declared residual accrual_fraction_silent. |
| 2026-11-29 | claude-opus-5-5 (ai) | The scatti di anzianità across the texts of 2000 and 2004 and the renewals of 2002-2025. | corrected | Renewal of 15 February 2017, p. 16: the scatti are abolished from 1 April 2017; no later renewal restores them. seniority_increments (none) is now sourced. |
| 2026-11-29 | claude-opus-5-5 (ai) | Art. 24 (parte comune), artt. 10 and 14 (operai), artt. 6 and 10 (impiegati) of the testo coordinato of 6 July 2004; the 2017 renewal checked. | corrected | Hourly divisor 173.33 (not 173); overtime, night, holiday and shift premiums of art. 24; trasferta 15% of the daily pay over 25; absences over 25. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: accrual_fraction_silent. | corrected | A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule). |
| 2026-12-06 | claude-opus-5-5 (ai) | The daily quota of 1/25 and the partial month of the operai (art. 9 c. 3-5, art. 10), impiegati (art. 6) and intermedi (art. 8) on the CNEL 605 text. | corrected | The engine had no 25-day rule: a partly employed month, the sick days and an unpaid absence were refused. The text counts daily quotas of presences and absences (art. 9 c. 5) at a 25th (art. 10 c. 2, art. 6 c. 2): now derived on the Mondays to Saturdays, capped at the monthly pay.<br>Operai: past half the month the absent days are deducted (half_month_categories operaio); impiegati and intermedi (art. 8 refers to art. 6 of the impiegati) are paid the days present.<br>The unpaid-absence deduction at a 25th per stated day is supported by art. 9 c. 5 and art. 10 c. 2: a fix, not a side effect. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 40 sickness, CCNL Attività minerarie 2004 coordinated text (CNEL 605); renewals 2008-2025 checked for changes. | confirmed | Full net pay then half, 8/10/12 months over 36 by service; pay restarts after 5 months without sickness, at day 21 of a hospital stay, 12 months after full pay ended. |
| 2026-12-16 | claude-opus-5-5 (ai) | The termination notice of parte operai art. 20, parte intermedi art. 6 and parte impiegati art. 14, from a proposal by gpt-6-sol on the CNEL text and the renewals to 2025. | confirmed | The quotes and the two tables match the decoded CNEL text (sha256 of the original recorded); the level mapping follows parte comune art. 12. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 40 c. 13 of the coordinated text of 6 July 2004 (CNEL 605): the seniority of the three treatments. | corrected | Corrected: 'fino a 3 anni', 'fino a 6 anni' and 'oltre 6 anni': 37 and 73 to 36 and 72 months.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-23 | claude-opus-5-6 (ai) | The whole ipotesi of renewal of 11 July 2025 (8 pages, read on the page images): minimi, quadri, pension and health funds, classification, duration. | corrected | The tables stopped at 1 January 2025: the four tranches of the renewal (December 2025, March 2026, January 2027, January 2028) are added. Level 5 was paid EUR 80.00 a month too little from March 2026.<br>The indennità di funzione of level 1S was missing: 70.00 from 2020, 90.00 with the renewal.<br>Fondenergia is added: employer 4%, worker 1.20%.<br>The base of the first tranche differs by one to five cents from the table of 2025 stored for levels 1S, 3, 4 and 6 (2022 text, p. 9): both are kept as printed.<br>The commission on the classification was to end by April 2026 (p. 5): no result was found, the levels stay as they are. No una tantum in the text.<br>The increases of the minimi are measured against the table of January 2025, for the 5% tax of L. 199/2025 art. 1 c. 7. The 20.00 of the quadri stay under ordinary tax: the engine measures the minimo alone. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1S` | Livello 1 Super - Quadri direttivi e tecnici di alta specializzazione | € 3,412.16 | 2028-01-01 |
| `1` | Livello 1 - Impiegati direttivi e tecnici specializzati | € 3,345.32 | 2028-01-01 |
| `2` | Livello 2 - Impiegati di concetto e operai altamente specializzati | € 3,093.22 | 2028-01-01 |
| `3` | Livello 3 - Impiegati d ordine e operai specializzati | € 2,742.56 | 2028-01-01 |
| `4` | Livello 4 - Operai qualificati e addetti a mansioni specifiche | € 2,476.27 | 2028-01-01 |
| `5` | Livello 5 - Operai comuni con autonomia operativa | € 2,334.19 | 2028-01-01 |
| `6` | Livello 6 - Operai comuni | € 2,195.59 | 2028-01-01 |
| `7` | Livello 7 - Operai generici con mansioni semplici | € 2,053.35 | 2028-01-01 |
| `8` | Livello 8 - Operai ausiliari e addetti a cernita | € 1,876.49 | 2028-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 0 increments

## Apprenticeship

**professionalizzante** (type: `percentage`)  
Destination levels: `1S`, `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`  
percentage: 0.95

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "attivita-minerarie-assorisorse/additional_months_unconfirmed · base_salary · impact unknown · resolved"
    ADDITIONAL MONTHS: 13. The CCNL text of 20 December 2000 (CNEL 4575) pays one gratifica natalizia to the operai ('La gratifica natalizia è corrisposta nella misura di 1 mensilità', art. 11) and a 13a mensilità to the impiegati (art. 8); the renewals of 2017, 2022 and 2025 add no national fourteenth (the 2017 one mentions 'aziende che erogano la XIV' only as a company practice).

    **Applies when:** `base_salary` applies.

    **Remediation:** Resolved: 13 months, art. 11 (operai) and art. 8 (impiegati) of the 2000 text, no national fourteenth in the renewals; read on 2026-11-06.

!!! note "attivita-minerarie-assorisorse/ocr_salary_values · base_salary · impact unknown · resolved"
    SIMPLIFICATION: Source PDF is scanned (image-based, CCITT compression). Salary values extracted via OCR (Ghostscript + Tesseract). Amounts verified by cross-checking parametrale ratios and incremental consistency.

    **Applies when:** `base_salary` applies.

    **Remediation:** Resolved: the 36 minimi were checked on the page image of Art. 17 (review 2026-10-17-ai-minimi); level 8 at 1-1-2022 was corrected to 1.557,23.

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
    SIMPLIFICATION: Work rules (overtime rates, leave, sickness) not modeled — source document is a renewal protocol covering salary increases and HSE provisions, not the full CCNL text.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.filctemcgil.it/images/download/CONTRATTI/miniere/220713_ATTIVITA%20MINERARIE_RINNOVO%20CCNL%202022-2025.pdf | associazione | 2022-07-13 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/miniere/220713_ATTIVITA%20MINERARIE_RINNOVO%20CCNL%202022-2025.pdf) |
| Ipotesi di rinnovo CCNL Attività Minerarie 2025-2028, 11 luglio 2025 (ASSORISORSE, FILCTEM, FEMCA, UILTEC), scansione firmata, copia FILCTEM-CGIL | associazione | 2025-07-11 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/miniere/250711_ATTIVITA%20MINERARIE_RINNOVO%20CCNL%202025-2028.pdf) |

??? note "Coverage notes"
    SALARY MODEL: conglobated. Art. 17 shows Minimi di Retribuzione as a single total amount per level with no separate contingenza column. base_salary = total monthly minimum; the only fixed allowance is the indennità di funzione of level 1S.
    
    SALARY PERIODS: renewal of 13 July 2022, 2022-04-01 (before the increases), 2023-01-01, 2023-12-01, 2025-01-01; renewal of 11 July 2025, 2025-12-01, 2026-03-01, 2027-01-01, 2028-01-01.
    
    SIGNATORIES: ASSORISORSE (Risorse Naturali ed Energie Sostenibili) + FILCTEM-CGIL + FEMCA-CISL + UILTEC-UIL. Renewal signed Roma, 11 luglio 2025, for 1 April 2025 to 31 March 2028; renews the CCNL of 13 July 2022.
    
    HOURLY DIVISOR: 173 assumed (40h/week x 52/12 = 173.33 standard industria convention). Not explicitly confirmed from scanned PDF — verify against Art. orario.
    
    COVERAGE: ~3,000 workers, ~70 enterprises (miniere, cave, saline, metallurgia estrattiva non-ferrosa). INPS code B282 active.
    
    Underground daytime overtime is 30% (art. 24 c. 9 f), not modelled apart: the worker underground states the hours as overtime and the 3 points are paid outside. Rotating shifts on a 7 day cycle take the role turni_7_su_7 (Employment.roles).
    
    TERMINATION NOTICE (coordinated text of 2004, unchanged to the renewal of 11 July 2025): operai six working days; intermedi 4B and 6B (levels 4 and 6, role intermedio) 1-2 months and half a month to 1 and a half; quadri and impiegati 1-4 months by level group and service up to 5, 10, over 10 years; resignation at half (half days rounded down); intermedi and impiegati from the next 16th or 1st.
    
    Fraction of a month of the extra-month ratei: art. 11 c. 4 of the operai gives 'tanti 12simi della gratifica natalizia quanto sono i mesi di servizio prestato' without saying when a fraction of a month counts, and the accordo interconfederale of 27 October 1946 (art. 17) is silent too; the apprentices have a clause (n. 10, more than 15 days) the engine does not tell apart. For the operai and an undeclared category the engine default (at least 15 days) applies with a missing source, so a run with a partial month is not payable. A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).
    
    DAILY QUOTA (CNEL 605, operai art. 9 c. 5 and art. 10 c. 2, impiegati art. 6 c. 2, intermedi art. 8): a day is the monthly pay over 25, counted on the Mondays to Saturdays as the twenty-sixth is, never more than one monthly pay. The engine used to refuse a partly employed month, the sick days and an unpaid absence under this quota; they are now derived from the text: a hire or termination mid-month is paid in daily quotas, the operai deducting the absent days once the days present reach half the month; an unpaid absence of whole days is deducted at a 25th a day ('detrazione ... delle quote giornaliere corrispondenti alle assenze'), a fix of the earlier refusal; the sick days take the same quota.
    
    RATIFICATION: the signed text of 11 July 2025 is an ipotesi whose reservation was to be lifted by 31 July 2025 (art. 53). No document of the parties lifting it was found on 23 December 2026. The tables are in force here on this evidence: Fondenergia applies the new employer rate of the CCNL Attività Minerarie (scheda in force from 24 September 2026), and the pay tables published for the sector are those of the ipotesi.
    
    HEALTH FUND: from 11 July 2025 the employer pays the whole contribution of the BASE option for the worker alone; a higher option or the family is on the worker (p. 5). The yearly amount is not in the signed text, and the Piano sanitario 2026 of FASIE prints none for this sector (p. 12): the employer cost is not modelled and the worker owes nothing for the BASE option.
    

## Raw data

The contract file this page is generated from: [`agreement/attivita-minerarie-assorisorse.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/attivita-minerarie-assorisorse.json).

## Usage example

```python
--8<-- "docs/examples/agreement/attivita-minerarie-assorisorse/example.py"
```
