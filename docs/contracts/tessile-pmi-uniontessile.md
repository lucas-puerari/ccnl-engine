# CCNL Tessile-Abbigliamento-Moda PMI (Uniontessile-Confapi)

| | |
|---|---|
| **CNEL code** | `D018` |
| **Sector** | tessile abbigliamento moda PMI |
| **Family** | `tessile-moda` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-02-18 |
| **Workers (est.)** | ~48k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Uniontessile-Confapi
    - Filctem-CGIL
    - Femca-CISL
    - Uiltec-UIL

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
| **Extraction method** | 🧑 Manual | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 62 verified / 0 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟡 Needs review | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-02-18 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-17 | maintainer (human) | Whole file. The values checked were not recorded. | flagged | The review recorded no list of the documents it read.<br>Confidence set to needs_review: values to re-check. |
| 2026-10-17 | claude-opus-5-5 (ai) | The minimi of the ten levels of the settore tessili e abbigliamento against the signed renewal of 18 February 2025. | confirmed | Settore tessili e abbigliamento (PDF p. 21 of the signed scan, checked on the page image): the 38 minimi of the file, from the minimi of 1/02/2022 to 1/01/2027, match and move from assumed to verified. Level 1 is a flat 1.558,00 from 2025 with no increment printed. The errata of 21/2/2025 (pp. 24-25) does not touch this table.<br>The ruleset names this source, published by FILCTEM-CGIL, a signatory: source_type contracting_party instead of estimated. |
| 2026-11-07 | claude-opus-5-5 (ai) | Art. 46 calzature table of the renewal 2024-2027 (p. 21, page image). | corrected | The calzature employers pay their own minimi (level 8 2,431.61 from 2025, not the tessile 2,421.56). |
| 2026-11-07 | claude-opus-5-5 (ai) | The giocattoli table of art. 46 (p. 22) and the occhiali and pelli e cuoio replacement tables of the verbale of 21 February 2025 (pp. 24-25), page images. | confirmed | Giocattoli (p. 22), occhiali (p. 24) and pelli e cuoio (p. 25): the 88 minimi, from the minimi of 1/02/2022 to 1/01/2027, read on the page images and added as the base_salary_by_subsector of levels 1-7 and the new sub-sector level 4s.<br>The verbale moves the last occhiali tranche to 1/01/2027 (p. 22 printed 1/02/2027) and corrects the pelli e cuoio level 6; pelli e cuoio level 1 is printed 1.557,00 in 2025 and 1.558,00 from 2026, kept as printed. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 12 bis and 12 ter of the renewal of 24 January 2020 (CNEL deposito 118136, PDF p. 12), the renewal of 18 February 2025 (deposito 216349) for amendments. | corrected | Art. 12 bis: 240 EUR a year from 2017, with the June pay from 2021, to the worker in service on 1 January without company bargaining or individual treatment; twelfths of the year before, part-time proportional, all-inclusive including the TFR.<br>The text is silent on a termination before June: limitation egr_termination_before_june.<br>Art. 12 ter (110 EUR, firms without art. 12 C) left as limitation art_12_ter_element.<br>The renewal of 18 February 2025 does not amend art. 12, 12 bis or 12 ter.<br>An independent reading confirmed amount, months, part-time, exclusion and the termination limitation, and found that the text tests the company bargaining in the present ('aziende prive'), not in the year before: the element is closed by bargaining in force in the year of payment. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 12 ter, CNEL deposito 118136, PDF page 12 | confirmed | Art. 12 ter pays EUR 110 with June pay from 2020, for the payment year's service in twelfths, to workers in service in June; part-time is proportional. A smaller company payment requires an unmodelled top-up. |
| 2026-11-16 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-11-29 | claude-opus-5-5 (ai) | The tredicesima articles of operai, intermedi, impiegati and quadri (PDF pp. 117, 122-123, 127) of the testo coordinato of 7 October 2013, OCR; renewals 2020 and 2025 checked. | corrected | Operai art. 13, intermedi art. 4, impiegati art. 5: a fraction of at least two weeks counts whole; recorded as accrual_rule. |
| 2026-12-05 | claude-opus-5-5 (ai) | Overtime, night, holiday, Sunday, rest-day and shift supplements against the signed text. | corrected | The file had no supplement or overtime band. |
| 2026-12-05 | claude-opus-5-5 (ai) | The hourly base of the supplements against arts. 40, 43 and 48 of the signed text (CNEL 101877). | corrected | The file had no hourly base method: the supplements are on the retribuzione di fatto over 173. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 50 seniority of every sub-sector, art. 40 overtime, art. 11 quadri, art. 13 tredicesima, Fondapi, arts. 12 bis and 12 ter, the parental leave by the hour and the penne table of the verbale of 21 February 2025, read on the cited PDFs by sha256. | corrected | The overtime bands were coded TEX_OT_*: the engine reads only OT_* codes, so no overtime event was priced. Renamed OT_TEX_*.<br>The weekly overtime tier read 5 hours and a 10% delta: the threshold counts the hours of the week, 45, and the tier pays 45% in place of 35%.<br>Seniority re-sourced on art. 50 (tessile at four decimals) with its own tables for calzature, pelli e cuoio, occhiali, penne and giocattoli, level 4S included; matured amounts kept on promotion.<br>Added the penne, spazzole e pennarelli table of the verbale of 21 February 2025.<br>Quadri allowance, tredicesima and Fondapi rates re-sourced on the signed texts; EGR settled at a termination before June; parental leave by the hour regulated by the 2020 accordo.<br>Absences deducted at the monthly pay over the working hours of the month (art. 48); trasferta: no daily allowance (art. 52). |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 58 of the 2025 renewal, PDF p. 7. | confirmed | Read with pdftotext: one more day of compulsory paternity leave paid by the employer from 1 March 2025. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 64 and art. 14 Parte Operai (2013 coordinated text, CNEL 101877) and art. 63 of the 2025 renewal, OCR. | confirmed | Operai pay 50/100/50 by day; comporto 13 months over 30 by sector, 15 for documented serious illness; hospital stays out of the count in footwear, pens, eyewear and toys. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 16 (operai), 8 (intermedi), 12 (impiegati and quadri), 30 (fixed term) and the sickness article of the renewal of 18 February 2025 (PDF pp. 5, 9, 15-17, 19-20, page images), with arts. 16-17 (p. 119) and 50 (pp. 75-83) of the CCNL of 7 October 2013 on the page images and art. 57 (p. 85) by OCR. | corrected | The earlier note found no clause in the documents of the bundle: the renewal of 2025 is a scan without a text layer and prints the three articles again.<br>The renewal adds one month to a resignation after a certified training paid by the company, for the operai of levels 3 to 5 only and for all the intermedi, impiegati and quadri.<br>Levels 2 to 3 bis were closed to the impiegati and levels 4 and 5 to the operai: art. 50 of the text of 2013 (p. 75, page image) puts 'impiegati, operai' at 2 and 3 and 'impiegati, intermedi, operai' at 4 and 5. The level no longer fixes the category there; the caller states it. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 12 impiegati and art. 8 intermedi (PDF pp. 17 and 20, page images): the row of exactly five years of service. | corrected | The impiegati and quadri with exactly five years took the row 'fino a 5 anni' on either cause, while 'da 5 a 10 anni' names the day too. A dismissal on that day now takes the longer notice; a resignation keeps the shorter. The intermedi and the fixed terms, which only resign, do not change. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 63 of the parte generale and art. 14 operai (PDF pp. 89 and 118, page images), on the daily quota of a sick or injured day. | corrected | The sick day followed the hours of the month, which no clause gives it: it goes to 1/26, declared.<br>Art. 63 and art. 14 operai are silent on the quota of a sick, injured, maternity or paternity day, so the reading is ours. The other one is the working hours of the month: at level 4 in 2026 the maternity leave of 10-31 March leaves 1,790.06 instead of 1,783.17, the injury of 4-13 March 1,451.24 instead of 1,500.86, and ten days of paternity at level 1 withhold 708.18 instead of 599.23. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 38 A, settore tessile-abbigliamento-moda (PDF p. 36): the hours of the full-time day, for an absence of less than a day. | corrected | The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `8` | Livello 8 — quadro | € 2,548.78 | 2027-01-01 |
| `7` | Livello 7 | € 2,403.51 | 2027-01-01 |
| `6` | Livello 6 | € 2,257.77 | 2027-01-01 |
| `5` | Livello 5 | € 2,116.84 | 2027-01-01 |
| `4s` | Livello 4s (pelli e cuoio, occhiali, giocattoli only) | € 2,074.87 | 2027-01-01 |
| `4` | Livello 4 | € 2,002.56 | 2027-01-01 |
| `3bis` | Livello 3 bis | € 1,955.72 | 2027-01-01 |
| `3` | Livello 3 | € 1,908.92 | 2027-01-01 |
| `2bis` | Livello 2 bis | € 1,850.15 | 2027-01-01 |
| `2` | Livello 2 | € 1,796.58 | 2027-01-01 |
| `1` | Livello 1 — base | € 1,558.00 | 2025-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 4 increments

| Level | Increment (monthly) |
|---|---:|
| `8` | € 12.91 |
| `7` | € 11.88 |
| `6` | € 10.33 |
| `5` | € 9.81 |
| `4` | € 8.26 |
| `3` | € 7.75 |
| `2` | € 7.23 |
| `1` | € 6.71 |
| `2bis` | € 7.75 |
| `3bis` | € 8.26 |

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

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

!!! note "parental_hourly_ccnl_rule · parental_leave · impact unknown · resolved"
    A parental leave by the hour follows the national CCNL rule on the hours of a day of leave (art. 32 c. 1-bis D.Lgs. 151/2001, work_rules.parental_hourly), or without one the general criterion of art. 32 c. 1-ter: half the average daily hours a day, two such days a day of leave, no cumulation with the nursing rests on the same day (INPS circ. 152/2015 par. 2.1-2.2). Every bundled CCNL records its rule (the last, Tessile PMI Uniontessile, the accordo of 24 January 2020, PDF p. 13); the run records this limitation only for a CCNL without one. A company or territorial agreement is the fact local_hourly_agreement of the event.

    **Applies when:** `parental_leave` applies; the run takes the engine code path.

    **Remediation:** Source the collective rules on the leave by the hour of the CCNL (hours of a day of leave, cumulation) and apply them, then resolve this limitation.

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
    VV.PP. (Venditori Viaggiatori e Piazzisti) levels excluded; only Jan-2026 data available from primary sources, historical tranches not found.

!!! note ""
    APPRENTICESHIP: not modelled (set to []). Primary source for post-2024 apprenticeship rules not identified.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Tabelle retributive CCNL Abbigliamento Moda Tessili PMI Uniontessile Confapi — KITech | tabella_retributiva | — | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=501) |
| CCNL Tessili PMI (Uniontessile - Confapi) — lavoro-economia.it | tabella_retributiva | — | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=500) |
| CCNL Uniontessile Confapi: rinnovo 2025 — farecontrattazione.adapt.it | rivista | — | [↗](https://farecontrattazione.adapt.it/ccnl-uniontessile-confapi-relazioni-industriali-e-sostegno-ai-dipendenti-al-centro-del-rinnovo-2025/) |
| CCNL tessile PMI Confapi: tabelle retributive 2025-2027 — FISCOeTASSE | tabella_retributiva | — | [↗](https://www.fiscoetasse.com/approfondimenti/16754-ccnl-tessile-abbigliamento-moda-pmi-tabelle-retributive-2025-2027.html) |

??? note "Coverage notes"
    SUB-SECTORS (Art. 46 of the renewal 2024-2027 signed 18 February 2025, pp. 21-22; verbale of 21 February 2025, pp. 24-25): the calzature, giocattoli, occhiali, pelli e cuoio and penne, spazzole e pennarelli tables are base_salary_by_subsector calzature, giocattoli, occhiali, pelli_cuoio and penne (EmployerProfile.subsector), the occhiali, penne and pelli e cuoio ones from the replacement tables of the verbale; level 4s exists only in the last four. Each sub-sector has its own seniority of art. 50 (seniority_increments_by_subsector, CCNL 2013 PDF pp. 64-68): calzature four biennial increments and a fifth after four years, pelli e cuoio four, occhiali, penne and giocattoli five. A level a sub-sector table does not print (2bis, 3bis and 8; 7 also for occhiali and pelli e cuoio) does not exist in it: the employer classifies the worker at a printed level, and a request with such a level is paid the tessile table and seniority.
    
    SALARY MODEL: conglobated (single minimo mensile, no separate contingenza or EDR). Source: lavoro-economia.it explicitly divides monthly by 173 to derive hourly rate, no separate component columns.
    
    LEVEL 1: jumps to 1558.00 EUR/month at Jan 2025 (9.006 EUR/h, exceeds 9 EUR/h floor per CCNL art. 33bis). Frozen in Jan 2026 and Jan 2027 — excluded from standard tranche mechanism.
    
    LEVEL 8: the quadri (level 8, CCNL 2013 parte impiegati e quadri art. 11, PDF p. 130) take the indennità di funzione of EUR 51.6456, paid at 51.65 (51.64 in the calzature text, 51.65 by maintainer decision of 2026-12-07, general criterion: worker-favourable reading). Its absorption of the company amounts already paid acted when it was introduced; a company amount the worker still receives is an individual element.
    
    FONDAPI: the contributions are computed on the contractual minimum of the level; the Fondapi base also counts the EDR, not in the bundle pay.
    
    FONDAPI BASE: Fondapi reads its rate on the 'elemento retributivo nazionale' (minimo tabellare + EDR, scheda 'I destinatari e i contributi' 2026, p. 2). The CCNL conglobated minimum, contingenza and EDR confederale into the ERN from 1 January 1996 (CNEL archive, agreement 610: 'il conglobamento sotto la voce "elemento retributivo nazionale" [...] minimo contrattuale, indennità di contingenza, EDR confederale (L.20.000), che pertanto non saranno più presenti in busta paga'), and the renewal of 2025 (art. 46, scanned p. 20) defines the ERN by its tables, which are the base salaries of this file (level 4: 1.962,56 from January 2026, p. 21): the fund base is the base salary, with no EDR to add.
    
    LEVEL 4s (pelli e cuoio, occhiali, giocattoli, penne): its seniority is printed by art. 50 of the CCNL 2013 (PDF pp. 66-68): pelli e cuoio EUR 8.65 ('4° livello S (dal 1/9/93)'), occhiali, penne and giocattoli the amount of level 4 ('4° e 4° livello S', '4° S e 4° livello'). Its category is left to Employment.category.
    
    Art. 12 bis: the elemento di garanzia retributiva (EUR 240) is owed to the worker in service on 1 January, in twelfths of the year before, and paid with the June pay; a worker who leaves between January and June is paid it with the final settlement (settled_on_termination): maintainer decision of 2026-12-07 (general criterion: worker-favourable reading), the text setting no condition of service in June for it, unlike art. 12 ter.
    
    Art. 12 ter: the EUR 110 June element from 2020 is paid to the workers in service in June, in twelfths of the payment year and proportional to part-time hours, in a firm without a company agreement implementing art. 12 C (EmployerProfile.second_level_premium false; the employer states true only for an agreement implementing art. 12 C). A company agreement of art. 12 C paying less than EUR 110 owes 'l'integrazione sino a concorrenza dei 110 euro lorde': a rare case of at most EUR 110 a year, the employer states the difference as a BonusEvent of June.
    
    TERMINATION NOTICE, special cases not read: the ferie and the marriage leave a notice may not overlap (pp. 16, 17, 20); the dismissal for age limits during a sickness (p. 9), which the sickness does not suspend. Levels 4, 4s, 5 and 6 also hold intermedi: Employment.roles, with intermedio or empty, selects the table; level 6 holds them in calzature and penne only and the role is asked in every sector.
    

## Raw data

The contract file this page is generated from: [`agreement/tessile-pmi-uniontessile.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/tessile-pmi-uniontessile.json).

## Usage example

```python
--8<-- "docs/examples/agreement/tessile-pmi-uniontessile/example.py"
```
