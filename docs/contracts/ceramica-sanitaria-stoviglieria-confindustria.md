# CCNL Ceramica Industria (Confindustria) - Ceramica sanitaria e stoviglieria

| | |
|---|---|
| **CNEL code** | `B122` |
| **Sector** | ceramica |
| **Family** | `chimica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-07-22 |
| **Workers (est.)** | ~23k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Confindustria Ceramica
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

1 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 73 verified / 14 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-22 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-06-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 100 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page). |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the OCR of the source. | corrected | Added the comporto window of the CCNL. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | The holidays falling on a Sunday and the ex festività of 4 November. | corrected | PDF p. 102 (scanned, OCR): a holiday of letters b) and c) on a Sunday is paid a day of retribuzione di fatto; 4 November is paid 8/173 with the August pay.<br>The patron saint and the turnisti of the semicontinuous night shift (rest days in place of the pay) are not modelled. |
| 2026-11-28 | claude-opus-5-5 (ai) | Whether and how apprentices accrue seniority increments. | corrected | Accordo apprendistato 17 luglio 2012, art. 7 (PDF p. 7): the apprentice is paid 95% of the livello salariale (minimo di categoria and IPO) for the whole contract, with no increment; on confirmation the seniority runs from the start of the apprenticeship. |
| 2026-11-28 | claude-opus-5-5 (ai) | The elements the apprenticeship percentage applies to. | corrected | Accordo apprendistato 17 luglio 2012, art. 7 (PDF p. 7): 95% of the minimo di categoria and the indennità di posizione organizzativa: IPO apprenticeship_pct_relevant true on every level. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, supplements, shifts and overtime. | corrected | Maggiorazioni A) and B) (CCNL 2014, scanned, PDF p. 101, read on the page image): the overtime bands held 15/30/40% against 26% (30% beyond 48 hours for the operai, 44 for the impiegati), 55% / 70% at night and on a holiday by category: corrected.<br>Not modelled: the 5% of the hours from 38 to 40, the Sunday day shifts (20%), the multi-period schedules and Saturday (10%), the first 120 hours over 2024 a year (30%), and the 1.5% of minimo and IPO of two daily shifts.<br>Art. 42 (PDF p. 63) and art. 45 (p. 64): the trasferta by category as for the Ceramica industria (operai 25%, 20% after a month; impiegati 15% of minimo and IPO; over 24 hours) and the ratei by months of more than 15 days. |
| 2026-12-10 | claude-opus-5-5 (ai) | Art. 44 gratifica feriale, art. 42 c) travel hours, art. 21 annual hours premium. | corrected | Art. 44 (PDF p. 64, read on the page image): in July a gratifica feriale of 12% of minimo contrattuale and IPO, twelfths for a start or end within the year from 1 July to 30 June (fraction over 15 days whole), 100% of the twelfths of pregnancy, puerperium, sickness and injury: modelled as parameters.holiday_bonus; it was not modelled before. The renewals of 2016, 2020 and 2024 do not amend it. Art. 67 (PDF p. 83) lists the gratifica feriale in the TFR base.<br>Art. 42 point 1 c) (PDF p. 63): 50% of the hourly pay of minimo and IPO for the travel hours outside the schedule, operai only: travel_hours_share 0.5 on the CCNL hourly base, which also holds the scatti (approximation in the transformation); paid also on a one-day mission, the 24-hour condition following d) only. The ex-chimici cohort of the special part (p. 104) has its own art. 42, not modelled.<br>Art. 21 c. 30 as amended by the 2024 renewal (p. 4): 30% of the pay of the first 120 hours over 2024 a year (2530 for the discontinui), paid at year end or termination, out of the TFR base by art. 67: not computed, recorded as a coverage note with the caller's route (BonusEvent kind 'bonus').<br>Art. 45: additional_months 13 confirmed; the provenance now cites the CNEL text of this bundle and points to holiday_bonus for art. 44. |
| 2026-12-16 | claude-opus-5-5 (ai) | The termination notice of art. 49, from a proposal by gpt-6-sol on the OCR of the CNEL text of 2014 and the renewals of 2016, 2020 and 2024. | confirmed | The two tables and the clauses match the OCR of pp. 104-105 (sha256 of the PDF recorded); the 2020 abrogation (OCR of p. 5) removes the extra indemnity on retirement or comporto, not the notice terms. |
| 2026-12-19 | claude-opus-5-5 (ai) | Foncer, FASIE and ferie of Capitolo VII; renewal of 16 November 2016. | corrected | Neither fund was in the bundle and the ferie were 20 at every seniority from an unsigned web page. The renewal of 2016 (signed ipotesi febcf735, definitive extract 9245068f) sets Foncer at 1.7% then 1.8% from July 2019 plus 0.2% for Capitolo VII, FASIE 140 + 140 a year for the workers who join, and the ferie of Capitolo VII at 4 weeks up to 10 years, 5 beyond. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 37 of the CCNL of 28 July 2014 (PDF p. 60) and its letter b) as amended by the renewal of 22 July 2024 (p. 4): what the comporto count leaves out. | corrected | The comporto counted every sick day: the hospital stays up to 60 days and the life-saving therapy days of a serious illness up to the comporto of the band are now left out. |
| 2026-12-19 | claude-opus-5-5 (ai) | Capitolo VII art. 65 of the CCNL of 28 July 2014 (PDF p. 123): the EAR of the quadri; the renewals of 2020 and 2024 checked for changes. | corrected | The bundle had no EAR for the quadri: 172 EUR a month added on level A, every worker of which is a quadro (p. 112). |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 37 of the CCNL of 28 July 2014 (PDF pp. 60-61), the sick pay by seniority, its prolongation by the hospital stays and its restart; the renewals of 2016, 2020 and 2024 checked for changes. | corrected | The bundle paid 100% of the gross pay for 180 days and nothing after: art. 37 pays the net pay in full, then 66% and 50% up to the comporto by seniority (3/3/2, 4/3/3, 7/5 months).<br>The comporto and its exclusions move from comporto_windows to the cumulation, which also restarts the pay after two months of work and prolongs the 50% by the hospital stays.<br>The therapy days of letter b) keep the job, not the pay: new engine flag therapy_unpaid. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: cap. VII, art. 34, PDF p. 102. | corrected | Page image: art. 34 letter c) lists the 'S. Patrono della località dove ha sede lo stabilimento o l'azienda' and pays 'una festività di cui alle lettere b) e c)' on a Sunday a day of pay; the turnisti of the semicontinuous shifts are left out, not told apart.<br>The divisor (L. 90/1954 and the CCNL absences) was not read again. |
| 2026-12-24 | claude-opus-5-6 (ai) | The top-up of the compulsory maternity leave: Art. 39 - Trattamento in caso di maternità/paternità, PDF p. 62 (page image). | corrected | The file had no maternity rule: the run paid the INPS indemnity alone, with the notice that the treatment of the CCNL was not modelled. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A` | Level A — quadri and workers with maximum autonomy and managerial responsibility | € 2,400.50 | 2027-06-01 |
| `B1` | Level B1 — workers with high professional skill or specialisation and full IPO | € 2,222.70 | 2027-06-01 |
| `B2` | Level B2 — workers with high professional skill or specialisation, without IPO | € 2,222.70 | 2027-06-01 |
| `C1` | Level C1 — workers with basic technical or managerial responsibility and full IPO | € 1,979.65 | 2027-06-01 |
| `C2` | Level C2 — workers with basic technical or managerial responsibility and reduced IPO | € 1,979.65 | 2027-06-01 |
| `C3` | Level C3 — workers with basic technical or managerial responsibility, without IPO | € 1,979.65 | 2027-06-01 |
| `D1` | Level D1 — workers with medium-complexity operative functions and full IPO | € 1,777.44 | 2027-06-01 |
| `D2` | Level D2 — workers with medium-complexity operative functions and reduced IPO | € 1,777.44 | 2027-06-01 |
| `D3` | Level D3 — workers with medium-complexity operative functions, without IPO | € 1,777.44 | 2027-06-01 |
| `E1` | Level E1 — workers with executive duties and position IPO allowance (CCNL IPO art.) | € 1,656.05 | 2027-06-01 |
| `E2` | Level E2 — workers with executive duties, standardised operative tasks | € 1,656.05 | 2027-06-01 |
| `E3` | Level E3 — workers with executive duties (sanitary ware and tableware only) | € 1,656.05 | 2027-06-01 |
| `F` | Level F — entry-level workers performing basic operations | € 1,644.34 | 2027-06-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 19.63 |
| `B1` | € 17.56 |
| `B2` | € 17.56 |
| `C1` | € 12.91 |
| `C2` | € 12.91 |
| `C3` | € 12.91 |
| `D1` | € 12.14 |
| `D2` | € 12.14 |
| `D3` | € 12.14 |
| `E1` | € 8.78 |
| `E2` | € 8.78 |
| `F` | € 7.75 |
| `E3` | € 8.78 |

## Apprenticeship

**qualificazione_professionale** (type: `percentage`)  
Destination levels: `A`, `B1`, `B2`, `C1`, `C2`, `C3`, `D1`, `D2`, `D3`, `E1`, `E2`, `E3`, `F`  
percentage: 0.95

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "ceramica-sanitaria-stoviglieria-confindustria/apprentice_seniority_amount · seniority · impact unknown · resolved"
    APPRENTICE INCREMENT: apprentice_amount=null. No confirmation from any accessible primary source for B122 industria. The EUR 6 value is confirmed only for CCNL Ceramica Artigianato (V751), not B122. Italian CCNLs frequently exclude apprentices from seniority accrual during the training period (D.Lgs 81/2015 Art. 47), so null may be the correct answer rather than a gap. Verification requires full CCNL text (Arts. 80-82 of the July 2024 rinnovo), which is not publicly machine-readable.

    **Applies when:** `seniority` applies; contract type in apprentice.

    **Remediation:** Resolved as a duplicate of ceramica-industria-confindustria/apprentice_seniority, which stays open (review of 2026-10-30): both track the missing parameters.seniority_increments.apprentice_amount, which makes seniority_first_cadence pay apprentices no increment.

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
| https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027_TABELLE.pdf | tabella_retributiva | 2024-07-22 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027_TABELLE.pdf) |

??? note "Coverage notes"
    SALARY MODEL: conglobated tabular minimum + IPO (Organisational Position Allowance) as a separate fixed_allowance for the levels that receive it (all but F). Source: official FILCTEM-CGIL tables (PDF signed 22/07/2024, CERAMICA SANITARIA E STOVIGLIERIA).
    
    HOURLY_DIVISOR: 173 hours/month (40h weeks × 52/12 = 173.33 rounded). Verified on lavoro-economia.it for CCNL B122.
    
    SENIORITY: 5 biennial increments (cadence 24 months, maximum 5). Amounts from kitech.it (B122, primary levels). Amounts for B2, C2, C3, D2, D3, E2 confirmed equal to B1, C1, D1, E1 respectively: kitech.it (B122, 2026-07-01) shows B1=B2=17.56, C1=C2=C3=12.91, D1=D2=D3=12.14, E1=E2=8.78 EUR. All sub-levels within a grade share the same scatto amount per CCNL B122 category rule (same tabular minimum, standard practice for CCNL ceramica); not confirmed from a primary source.
    
    APPRENTICESHIP: 95% of destination level (base + IPO) for full contract duration. Confirmed by ISFOL official monitoring report (old.isfol.it, citing the ceramica apprendistato agreement of 17/07/2012): 'La retribuzione dell’apprendista per tutta la durata del contratto formativo di qualificazione è fissata nella misura del 95% del livello salariale (minimo di categoria più indennità di posizione)'. The 22/07/2024 renewal modifies Arts. 75 and 80-82 but independent sources confirm no change to apprenticeship structure. Maximum legal duration per D.Lgs 81/2015 Art. 44.
    
    SUB-SECTOR: CERAMICA SANITARIA E STOVIGLIERIA of CCNL B122 (table on p. 3 of the 2024 renewal tables): a lower minimum and a higher IPO than Piastrelle and Refrattari, which the sibling ceramica-industria-confindustria models, and a level E3 they do not have. The other rules are copied from that sibling.
    
    APPRENTICE SENIORITY (accordo apprendistato 17 luglio 2012, art. 7, PDF p. 7): 'Il trattamento retributivo dell’apprendista, per tutta la durata del contratto formativo di qualificazione, viene fissato nella misura del 95% del livello salariale (minimo di categoria più indennità di posizione organizzativa)': no increment during the apprenticeship (apprentice_amount 0); 'L’anzianità di servizio sarà computata, in caso di conferma del rapporto a tempo indeterminato, dalla data di instaurazione dell’apprendistato' (apprenticeship_credit_share 1).
    
    LEVEL E3: the seniority increment of E3 is the one of the other E levels (8.78), the increments being set by category letter; the level description and the apprenticeship track are those of E2.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 37 (CNEL 2014, scanned), PDF p. 60, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/68, sha256 6a62203105c06f3b9d53b1278bce2271beb9a1dcd9a6538b336b461b0a19c154): '1) 8 mesi per anzianità di servizio fino a 3 anni compiuti; 2) 10 mesi per anzianità di servizio oltre i 3 e fino a 6 anni compiuti; 3) 12 mesi per anzianità di servizio oltre i 6 anni compiuti. [...] In caso di più assenze i periodi di conservazione del posto suindicati si intendono riferiti ad un arco temporale pari a 36 mesi.' Modelled as sickness_rules.comporto_windows; 8, 10 and 12 months as 243, 304 and 365 days (x 365/12); the 'arco temporale' read as the 36 months before the day. Left out of the count (comporto_windows[].exclusions): 'a) [...] i periodi di ricovero ospedaliero fino ad un massimo di 60 giorni complessivi di calendario', hospital_max_days 60 over the window, the stays of a serious illness included; 'b) [...] per i lavoratori affetti da patologie oncologiche, Sclerosi Laterale Amiotrofica (SLA), Parkinson e Alzheimer i giorni di assenza per malattia, anche non continuativi, richiesti per terapie salvavita, certificati dalla struttura pubblica o convenzionata, fino ad un massimo di periodo pari al 100% del periodo di comporto spettante' (renewal of 22 July 2024, p. 4, https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027.pdf, sha256 b3ba1b4418666d8e2dfb9e98787a93006734fb1b887feba2159f0058cdb5593d), serious_max_days equal to the comporto of the band (243, 304, 365): the caller states the illness as SicknessEpisode.serious_illness and the therapy days as excluded_comporto_days. The 50% of the 2014 text, in force before 22 July 2024, is not modelled.
    
    APPRENTICESHIP PERCENTAGE (accordo apprendistato 17 luglio 2012, Confindustria Ceramica, art. 7, PDF p. 7): 'Il trattamento retributivo dell’apprendista [...] viene fissato nella misura del 95% del livello salariale (minimo di categoria più indennità di posizione organizzativa)': the percentage applies to the minimum and to the IPO (apprenticeship_pct_relevant).
    
    ANNUAL HOURS PREMIUM (art. 21 as amended by the renewal of 22 July 2024, p. 4, https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027.pdf, sha256 b3ba1b4418666d8e2dfb9e98787a93006734fb1b887feba2159f0058cdb5593d): at the end of each calendar year, or at the termination, 'un importo pari al 30% della retribuzione relativa alle sole prime 120 ore prestate oltre il limite globale annuo convenzionalmente stabilito in 2024 ore (2530 per i lavoratori discontinui di cui all'art. 22)', the 2024 hours counting ferie, holidays on working days, paid assemblies and union permits, bereavement, the rest days and annual reduction of art. 35, blood and marrow donation, the birth permits of art. 39 and the conto ore permits. Art. 21 c. 32: the 2024 hours and the 120 are reproportioned for a hire, a termination or a zero-hour CIG within the year; the special part of the ex-chimici workers (PDF p. 99) reads 2,429 for the discontinui, the renewal 2,530. Not computed: the engine keeps no annual count of the hours worked and credited. The caller pays it as a BonusEvent (kind 'bonus') of December or of the termination month: 30% x the hourly pay x min(120, hours over the limit); ordinary IRPEF and INPS, out of the TFR base, which art. 67 (PDF p. 83) limits to the elements it lists.
    
    TERMINATION NOTICE (art. 49 of the coordinated text of 2014, as amended in 2020): operai 15 days; qualifiche speciali (role qualifica_speciale) C-D 1, 1.5, 2 months, E 1, 1, 1.5; impiegati and quadri A-B 2, 3, 4 months, C-D 1.5, 2, 3, up to 5, 10, over 10 years; resignation at half (22.5 days rounded down to 22); from the next 16th or 1st; indemnity in the TFR base. Impiegati of E and F have no band in the text.
    

## Raw data

The contract file this page is generated from: [`agreement/ceramica-sanitaria-stoviglieria-confindustria.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/ceramica-sanitaria-stoviglieria-confindustria.json).

## Usage example

```python
--8<-- "docs/examples/agreement/ceramica-sanitaria-stoviglieria-confindustria/example.py"
```
