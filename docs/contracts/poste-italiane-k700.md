# CCNL Poste Italiane S.p.A. (personale non dirigente)

| | |
|---|---|
| **CNEL code** | `K700` |
| **Sector** | Servizi postali |
| **Family** | `servizi-postali` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-07-23 |
| **Workers (est.)** | ~117k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - POSTE ITALIANE S.p.A.
    - SLP-CISL
    - SLC-CGIL
    - UIL Poste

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
| **Rule provenance** | 21 verified / 50 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-23 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 67 - Tredicesima mensilità (p. 141): "quanti sono i mesi di servizio prestati presso la Società, computando come mese intero la frazione di mese pari o superiore a 15 giorni.". Match: at_least 15. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice clause (Art. 83 - Preavviso, p. 151). | corrected | Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice. |
| 2026-11-07 | gpt-6-sol (ai) | Annual minimi tabellari of Allegato 9 read from the page image by an independent session of another model without being told the expected value; divisor from art. 65 read by a separate session. | confirmed | 35 monthly minimums equal one twelfth of the printed annual amount (art. 65 I: monthly base pay is one twelfth of the minimum; 13th and 14th are separate payments, arts. 67-68). |
| 2026-11-08 | claude-opus-5-5 (ai) | Annex 10 first-semester 2024 vacancy arrears, page 178, against the cached PDF. | confirmed | Annex 10: A1 397.79, A2 361.14, B 319.11, C 300.00, D 289.69, E 265.57, F 244.92; one twelfth per first-semester month or fraction exceeding 15 days, permanent staff in service at signing, paid September 2024. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 41 II special comporto eligibility, rolling 48-month count and full fixed pay, PDF pp. 111–113. | confirmed | A documented listed grave pathology, certified L. 68/99 disability or certified related life-saving therapy changes the limit and full-pay days to 730; ordinary days still count in the 48-month window. |
| 2026-11-09 | claude-opus-5-5 (ai) | RIA and promotion-only absorption, Arts. 63, 67, 68 and 78, pp. 140-142 and 148. | confirmed | — |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[2:night], bands[3:sunday], bands[6:night], bands[7:sunday], bands[10:night], bands[11:sunday], bands[14:night], bands[15:sunday], bands[18:night], bands[19:sunday], bands[22:night], bands[23:sunday], bands[26:night], bands[27:sunday], none.shift_work.<br>Left out: bands[0:holiday]: more holiday bands the engine cannot tell apart; bands[1:holiday]: more holiday bands the engine cannot tell apart; bands[4:holiday]: more holiday bands the engine cannot tell apart; bands[5:holiday]: more holiday bands the engine cannot tell apart; bands[8:holiday]: more holiday bands the engine cannot tell apart; bands[9:holiday]: more holiday bands the engine cannot tell apart; bands[12:holiday]: more holiday bands the engine cannot tell apart; bands[13:holiday]: more holiday bands the engine cannot tell apart; bands[16:holiday]: more holiday bands the engine cannot tell apart; bands[17:holiday]: more holiday bands the engine cannot tell apart; bands[20:holiday]: more holiday bands the engine cannot tell apart; bands[21:holiday]: more holiday bands the engine cannot tell apart; bands[24:holiday]: more holiday bands the engine cannot tell apart; bands[25:holiday]: more holiday bands the engine cannot tell apart; travel: kind bands applied by hand. |
| 2026-11-28 | claude-opus-5-5 (ai) | The readings (months, part-time, taxation) of the una tantum of the CCNL 2024-2027. | corrected | Allegato 10 (PDF pp. 177-178): the anticipo is accrued per month of service over 15 days from July 2024 to August 2025, the vacanza at 1/12 per such month of the first half of 2024; both paid in September 2024, the year they belong to.<br>Art. 23 sets no part-time rule for them: the law's re-proportioning applies (d.lgs. 81/2015 art. 7 c. 2). |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:holiday]: more holiday bands the engine cannot tell apart; bands[1:holiday]: more holiday bands the engine cannot tell apart; bands[4:holiday]: more holiday bands the engine cannot tell apart; bands[5:holiday]: more holiday bands the engine cannot tell apart; bands[8:holiday]: more holiday bands the engine cannot tell apart; bands[9:holiday]: more holiday bands the engine cannot tell apart; bands[12:holiday]: more holiday bands the engine cannot tell apart; bands[13:holiday]: more holiday bands the engine cannot tell apart; bands[16:holiday]: more holiday bands the engine cannot tell apart; bands[17:holiday]: more holiday bands the engine cannot tell apart; bands[20:holiday]: more holiday bands the engine cannot tell apart; bands[21:holiday]: more holiday bands the engine cannot tell apart; bands[24:holiday]: more holiday bands the engine cannot tell apart; bands[25:holiday]: more holiday bands the engine cannot tell apart; travel: kind bands applied by hand; none.shift_work: skipped. |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta allowance against the signed text. | corrected | The file had no travel allowance. |
| 2026-12-05 | claude-opus-5-5 (ai) | Whether the hours of the supplements are paid on top of the monthly pay, against the signed text. | corrected | 14 bands had no hours_paid_apart. |
| 2026-12-06 | claude-opus-5-5 (ai) | The INPS position of the Poste staff: Fondo di quiescenza ex IPOST, its base, credit and assistance, the CUAF and the Fondo di solidarietà of the Gruppo Poste; closes fondo_quiescenza_poste_rates. | corrected | The file read the industria rates: IVS 23.81/9.19 of the FPLD, CUAF 0.68, CIGO and CIGS. The staff is in the Fondo di quiescenza ex IPOST at 23.80/8.85 (circ. 35/2011 p. 3, circ. 72/2012 p. 5), on the State base with the 18% uplift of the fixed pay (p. 2, p. 4), plus credit 0.35% and assistance 0.40% of the worker (p. 3).<br>Poste Italiane S.p.A. is outside the CUAF (msg. 3193/2020 p. 2); the group fund of D.I. 78642/2014 replaces CIGO and CIGS at 0.50%, permanent staff only (circ. 95/2015 p. 10).<br>No INPS table for 2026 restates the rates: statutory derivation, maintainer decision of 2026-12-06 (general criterion); the TFR deduction of L. 297/1982 art. 3 c. 16 is not owed on an exclusive fund whose rate L. 662/1996 c. 240 sets.<br>The 18% uplift leaves out the contingenza, read as the IIS that L. 724/1994 art. 15 c. 1 excludes (maintainer decision of 2026-12-06), until a real payslip or UniEmens sample settles whether Poste declares it as IIS. |
| 2026-12-06 | claude-opus-5-5 (ai) | EDR, RIA and the differentiated positions of arts. 63, 65, 67, 68, 74 and 78 as individual elements; closes edr_pre_privatization and legacy_individual_seniority. | corrected | No amount or cohort of the EDR and the RIA in the signed text: worker-specific balances, stated as non-absorbable individual elements in the 13th, 14th and TFR (maintainer decision of 2026-12-06, general criterion on rare or historical cases).<br>Art. 74 (p. 145): maggiorazioni on minimo and contingenza only; the overtime hour also on the differentiated positions. Individual elements in the hour only, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading). |
| 2026-12-11 | claude-opus-5-5 (ai) | Maternity (art. 43 c. IX, p. 119) and workplace injury (art. 50 c. V, pp. 127-128). | confirmed | Both clauses read with pdftotext on the signed edition; the variable pay the maternity clause includes is left out of the integration base. |
| 2026-12-11 | claude-opus-5-5 (ai) | Variable pay in maternity integration, Art. 43 c. IX, p. 119. | confirmed | Unit productivity is included in normally earned variable pay; activity-dependent and group or individual target pay is excluded. Reviewed in the same process, not independently. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 83 (PDF p. 151) and art. 78 (pp. 147-148): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva). | corrected | The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause does not name the extra months: the ratei rest on the civil code. The amount does not change.<br>tfr_base was unset, as if the text were silent: the CCNL lists the TFR pay without the indemnity. It stays out of the base. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text. | flagged | Not confirmed by the text, nor denied: the clause does not say whether the ratei of the extra months enter. The run counts them by art. 2121 c.c., which the model was not given. Art. 63 A (PDF p. 140) lists the 13th and the 14th in the fixed pay, the monthly base of art. 65 (p. 141) leaves them out.<br>Confirmed: the TFR list of art. 78 does not name the indemnity. |
| 2026-12-23 | claude-opus-5-6 (ai) | How long the maternity top-up lasts: Art. 43 c. IX, PDF p. 119 (page image). | corrected | The file counted 150 days of leave, which the clause does not say: "Durante il periodo di congedo di maternità": the leave of the law, with no length of its own.<br>The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 74, PDF p. 145 and 146, art. 31, p. 86, and art. 21 c. VII, p. 54; hour of parental leave: art. 43, p. 119, and art. 65, p. 141 (page images). | corrected | The overtime hour left out the rateo of the 13th and 14th, which art. 74 c. I d) lists.<br>The hour of the quadri held the indennità di funzione, which art. 74 does not list for the overtime, the festivo or the notturno.<br>The premium on an individual element that art. 74 c. I c) lists was not paid.<br>The four rates, 15%, 30%, 30% and 50%, match. |
| 2026-12-24 | claude-opus-5-6 (ai) | The working week and the hourly divisor, PDF pages 80 and 141, on the page images. | corrected | The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 36 hours. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A1` | Livello A — posizione retributiva A1 | € 2,169.37 | 2027-12-01 |
| `A2` | Livello A — posizione retributiva A2 | € 1,926.89 | 2027-12-01 |
| `B` | Livello B | € 1,652.98 | 2027-12-01 |
| `C` | Livello C | € 1,522.56 | 2027-12-01 |
| `D` | Livello D | € 1,452.20 | 2027-12-01 |
| `E` | Livello E | € 1,287.61 | 2027-12-01 |
| `F` | Livello F | € 1,154.49 | 2027-12-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 0 increments

## Apprenticeship

**professionalizzante** (type: `under_classification`)  
Destination levels: `B`, `C`, `D`, `E`  
under-level: `1`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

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
| https://www.uilposte.it/wp-content/uploads/2025/01/CCNL-Posteitaliane-Uilposte2024.pdf | altro | 2024-07-23 | [↗](https://www.uilposte.it/wp-content/uploads/2025/01/CCNL-Posteitaliane-Uilposte2024.pdf) |

??? note "Coverage notes"
    Salary model: split. base_salary = minimo tabellare (Allegato 9, changes each tranche); fixed_allowances = contingenza (per-level, frozen) + indennità di funzione for A1/A2 (months_per_year=12).
    
    Hourly divisor 156 from Art. 65 III: retribuzione base oraria = mensile / 156. Cross-check: 36h/week × 52/12 = 156 h/month (Art. 26 normal workweek = 36h).
    
    Additional months: 14. Art. 67 tredicesima: base = posizione retributiva + contingenza + EDR — funzione excluded. Art. 68 quattordicesima: same explicit enumeration. Both articles confirm funzione not in mensilità aggiuntive.
    
    Seniority: no traditional scatti di anzianità for new hires. Retribuzione individuale di anzianità (D.P.R. 335/1990) is a legacy element for pre-privatization workers only (Art. 25 CCNL). Model: cadence_months=24, maximum_count=0.
    
    A1/A2 levels: paga base and contingenza are identical for staff and produzione; funzione differs (Art. 21 CCNL). Modeled as two-tier allowances: base rate (staff, unconditional) + produzione delta via role="produzione". Pass Employee(roles=frozenset(["produzione"])) to add the differential.
    
    Apprenticeship: Art. 24 CCNL — under_classification, inquadrato al livello immediatamente inferiore per l'intera durata (max 36 mesi). Destinations B, C, D, E. Level A excluded (Quadri e coordinamento/controllo). Level F excluded (lowest, no level below).
    
    Headcount: ~116,801 workers (CNEL/INPS archive, K700).
    
    INDENNITA DI FUNZIONE — PRODUZIONE DIFFERENTIAL: Staff rate (A1: 333.33/mo, A2: 187.50/mo) is unconditional. Produzione workers receive an additional delta (A1: +58.34, A2: +45.83) via IND_FUNZIONE_A*_PROD_DELTA with role="produzione". Total produzione: A1=391.67, A2=233.33 (Art. 21 CCNL K700). Callers: pass Employee(roles=frozenset(['produzione'])) for the higher rate.
    
    ANTICIPO 2024 (Allegato 10, p. 178): the 'anticipo sui futuri miglioramenti economici' (A1 928.18 to F 571.47) for July 2024 to August 2025 is the una tantum ANTICIPO_2024, paid with the September 2024 pay to the permanent workers in service on 23 July 2024; the paga base keeps the pre-renewal amount for that window. The 'competenze contrattuali arretrate' for the first half of 2024 are separately paid as six twelfths at most under VACANZA_2024.
    
    VACANZA CONTRATTUALE 2024 (Allegato 10, p. 178): the first-semester arrears are paid in September 2024 to eligible permanent employees at one twelfth of the table amount for each qualifying month, at most six twelfths.
    
    Art. 41 II: 730 days of retention and full fixed pay over 48 months when a qualifying condition is documented (listed serious illness with current certification, L. 68/99 certified disability, or certified related life-saving therapy). Ordinary and special episodes both count toward the same window. Without eligibility, ordinary 609/502 applies. The Art. 22 XIII fixed-term contract-length limits remain outside this band.
    
    EDR (elemento distintivo della retribuzione): art. 65 I puts it in the monthly base pay 'ove spettante', art. 63 keeps it 'in godimento' and not absorbed on a promotion, arts. 67-68 put it in the 13th and 14th and art. 78 in the TFR; no clause sets an amount or the cohort, which is that of the workers in service before the privatisation. The worker who holds it states it as IndividualElement(code='edr', monthly=<amount in godimento>, absorbable=False, as_of=None, extra_months=True, tfr_relevant=True); a worker without one has none. Maintainer decision of 2026-12-06 (general criterion: a rare or historical case is stated through the closest existing input).
    
    INPS: the industria rates (Poste Italiane S.p.A., universal postal service) with the Fondo di quiescenza ex IPOST in place of the FPLD and the Fondo di solidarietà of the Gruppo Poste in place of the CIGO and CIGS. IVS 23.80 employer and 8.85 worker on the pay with the 18% uplift of the fixed pay without the contingenza (read as the IIS L. 724/1994 excludes, maintainer decision of 2026-12-06, open until a real payslip or UniEmens flow settles it), credit 0.35% and assistance 0.40% on 80% of the net fixed pay of the worker, no CUAF for the capogruppo, no TFR deduction of L. 297/1982 (parameters.special_pension_fund, INPS circ. 35/2011, msg. 3193/2020); fund 0.333 employer and 0.167 worker, permanent workers and apprentices only (parameters.solidarity_fund, INPS circ. 95/2015). Maintainer decision of 2026-12-06 (general criterion: statutory derivation of INPS rates without an item-by-item official source).
    
    RIA (retribuzione individuale di anzianità, art. 63): the balance in godimento of the workers in service before the privatisation, frozen, no new seniority accruing (no scatti for the others). The worker states it as IndividualElement(code='legacy_ria', monthly=<balance>, absorbable=False, as_of=None, extra_months=True, tfr_relevant=True): arts. 67-68 put it in the 13th and 14th, art. 78 in the TFR, and art. 63 does not absorb it on a promotion. The differentiated economic positions of the ex categorie (CCNL 26/11/1994) are stated the same way, absorbable=False: art. 63 absorbs them only on a promotion to a higher level or pay position, which the caller states by restating the balance with the new level, not on the increases of the minimo. Maintainer decision of 2026-12-06 (general criterion: a rare or historical case is stated through the closest existing input; non-absorbable is the worker-favourable reading of the promotion-only absorption).
    

## Raw data

The contract file this page is generated from: [`agreement/poste-italiane-k700.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/poste-italiane-k700.json).

## Usage example

```python
--8<-- "docs/examples/agreement/poste-italiane-k700/example.py"
```
