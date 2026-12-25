# CCNL Istituti e Imprese di Vigilanza Privata e Servizi Fiduciari — ASSIV/ANIVP/UNIV (Servizi fiduciari)

| | |
|---|---|
| **CNEL code** | `HV17` |
| **Sector** | vigilanza privata — servizi fiduciari (SF) |
| **Family** | `vigilanza` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2023-05-30 |
| **Workers (est.)** | ~40k |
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

1 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 66 verified / 0 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2023-05-30 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2026-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | CNEL archive of HV17 and HV51; CCNL 8 April 2013 Parte servizi fiduciari Art. 25 (PDF p. 117, page image); ipotesi 30 May 2023 (OCR, 43 pages); UILTUCS tables of 16 February 2024 (no seniority figures). | corrected | The file holds the HV17 pay tables (A-E 2023-2026 match the accordo of 16 February 2024), not those of FEDERDAT (HV51): renamed vigilanza-privata-assiv-sf, signatories of HV17.<br>Seniority: six triennial increments A 21, B 19, C 17, D 15, E none; the file had 29/26/22/19/17.50 and a maximum of 10 with no HV17 source.<br>The apprenticeship note quoted the FEDERDAT text: recorded as an open limitation. |
| 2026-11-08 | claude-opus-5-5 (ai) | Paga conglobata of levels A-E against the signed tables of 16 February 2024, page 2, read on the page image. | corrected | Every level was shifted one column: the amount of 1/01/24 was dated 1/06/23, and so on; the December 2026 tranche was missing. Nine periods rebuilt on the printed dates 01/06/23 ... 01/12/26 (an independent reading and a separate investigation agreed). |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto over the calendar year and paid days, against the research of a separate model session; quotes checked on the source. | corrected | Comporto of 240 days over the calendar year; pay ends after 180 days. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:sunday].<br>Left out: bands[1:night_holiday]: quote quote_not_in_file; bands[2:night_holiday]: more night_holiday bands the engine cannot tell apart; bands[3:holiday]: quote quote_not_in_file; bands[4:rest_day]: quote skipped; none.shift_work: skipped; none.night: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: travel.<br>Left out: bands[0:sunday]: quote skipped; bands[1:night_holiday]: quote skipped; bands[2:night_holiday]: quote skipped; bands[3:holiday]: quote skipped; bands[4:rest_day]: quote skipped; none.shift_work: skipped; none.night: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256. | corrected | Sourced: parameters.accrual_rule. |
| 2026-11-28 | claude-opus-5-5 (ai) | Sezione Servizi Fiduciari of the CCNL 2013-2015 (ANIVP copy, PDF pp. 106-114, OCR at 300 dpi checked on the page images) and the agreement of 16 February 2024 (PDF pp. 2-3); the shared texts of 30 May 2023 (40 pages, OCR) change no clause read here. | corrected | Overtime re-sourced from art. 11: weekday 25% up to the 48th weekly hour and 30% after, night 35%, Sunday and holiday 50%, at night 60%; the old bands (30/35/40) cited a table PDF of no such clause.<br>Sunday work by day and at night with the full timeline of the agreement of 16 February 2024 (40/50% until 2023, then 25/30, 20/25, 15/20); the Sunday night rate needs the new work night_sunday.<br>Holiday work 40% by day and 50% at night, hours paid apart by L. 260/1949 to which art. 17 refers.<br>Night and shift work: no premium for ordinary weekday night or shift hours (artt. 10, 11, 15, 33).<br>Holidays on the weekly rest day: art. 18, the eleven holidays of art. 17, daily quota over 22 or 26 (art. 10).<br>Monthly payments: 13 (art. 26) and 14 from 1 January 2024 (new art. 26). |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority. | corrected | The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount). |
| 2026-12-05 | claude-opus-5-5 (ai) | A reading the signed texts leave open, settled by the maintainer decision of 2026-12-05: apprenticeship_rule_unsourced. | corrected | Art. 33 of the servizi fiduciari section applies the general part of the CCNL to this staff; the apprenticeship of the general part pays 100% of the destination level, as for the vigilanza (maintainer decision of 2026-12-05). |
| 2026-12-10 | claude-opus-5-5 (ai) | Leave, absences, sickness, apprenticeship and the premiums of the servizi fiduciari section against the CCNL of 8 April 2013 (ADAPT searchable copy, quotes checked with pdftotext; ASSIV scan, OCR of pages 104-120), the renewal of 30 May 2023 and the agreement of 16 February 2024. | corrected | Leave: art. 19, 22 days on five days and 26 on six; the file had 25 days from a FEDERDAT document.<br>Absences: art. 10, daily quota over 22 or 26 by the week; by_22 added for a five-day week.<br>Sickness: art. 30 applies art. 125, which keeps art. 124: 100% of the net pay from day 1 for 180 days; the file had 75% from a FEDERDAT document.<br>Art. 11: the sixth-day 10% added as SF_SESTO_GIORNO; Titolo III: supplementary hours of part-time at 38% added as OT_SUPPLEMENTARE_PT.<br>Art. 14: the rest-day 10%/15% of the daily quota is not modelled (per day, on a base the bands cannot express): coverage note.<br>Apprenticeship: the HV17 annex of arts. 35-51 was not found; the note now says the 100% rests on the maintainer decision alone.<br>The official UNIV text that includes the agreement of 28 February 2014 (OCR of PDF pp. 80, 101-110) has the same wording of arts. 124-125, SF arts. 10, 11, 19 and the 38% of Titolo III. |
| 2026-12-10 | claude-opus-5-5 (ai) | Rest-day work and the accrual of ferie of the servizi fiduciari section against the CCNL of 8 April 2013 (ADAPT searchable copy checked with pdftotext, ASSIV scan by OCR) and the agreements of 30 May 2023 and 16 February 2024. | corrected | Rest-day work, art. 14 (PDF p. 113): 10% of the daily quota of the normale retribuzione, 15% when the rest is recovered after seven consecutive days of work; now two bands paid per day on the daily quota of art. 10 (26, or 22 on a five-day week), chosen by the service of the event.<br>Ferie: the section had no accrual and no termination basis, so no ferie accrued; art. 33 (p. 120) applies the general part, whose art. 87 (p. 61) accrues a twelfth a month with fractions over 15 days as a month; the indemnity takes the daily quota of art. 10.<br>The agreements of 30/5/2023 and 16/2/2024 change neither art. 14 nor art. 87; the 2024 agreement changes only the Sunday rows of art. 11 and introduces the 14th. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 29 of the section Servizi Fiduciari of the CCNL of 8 April 2013 (PDF p. 119, page image of the signed scan and searchable copy). | corrected | The earlier note quoted art. 139, the table of the guards; the fiduciary services have a notice of their own, by level alone. |
| 2026-12-22 | claude-opus-5-6 (ai) | The notice article read a second time by an independent reader, and the clauses outside it that touch the notice (page images). | confirmed | The terms agree with the second reading.<br>The coverage did not name the ferie during a dismissal notice nor the dismissal past the comporto without notice. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, its pay and its day of payment, Art. 26 della Sezione Servizi Fiduciari, come sostituito dal 1° gennaio 2024, p. 2 (page image). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.<br>The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June.<br>Added the day of payment of the same clause, by 15 July: a year plan paid it in June. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the OCR text of p. 2 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the clause names the twelve months, 1 July to 30 June.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same.<br>MATCH: paid by 15 July. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A` | Livello A | € 2,032.24 | 2026-12-01 |
| `B` | Livello B | € 1,849.18 | 2026-12-01 |
| `C` | Livello C | € 1,556.29 | 2026-12-01 |
| `D` | Livello D | € 1,300.00 | 2026-12-01 |
| `E` | Livello E (entry, primi 9 mesi) | € 1,207.14 | 2026-12-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 21.00 |
| `B` | € 19.00 |
| `C` | € 17.00 |
| `D` | € 15.00 |
| `E` | € 0.00 |

## Apprenticeship

**professionalizzante** (type: `percentage`)  
Destination levels: `E`, `D`, `C`, `B`, `A`  
percentage: 1.00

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

### Without monetary impact

!!! note ""
    COMPORTO OF ONE ILLNESS: up to 300 days of the same illness in the calendar year when certified as such before the 240 days; the engine ends the comporto at 240 days. The days past 180 are unpaid either way.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Tabelle retributive GPG e SF, 2023-2026. SF: 14a mensilita introdotta dal 01/01/2024 (ipotesi accordo 16/02/2024). 8 tranches: 01/06/2023, 01/01/2024, 01/07/2024, 01/10/2024, 01/01/2025, 01/07/2025, 01/12/2025, 01/04/2026. | tabella_retributiva | 2024-02-16 | [↗](https://uiltucs.it/wp-content/uploads/2024/07/Tabelle-CCNL-16.2.2024_firmato-2023-2026.pdf) |

??? note "Coverage notes"
    CCNL HV17 (ASSIV/ANIVP/UNIV with FILCAMS/FISASCAT/UILTUCS), Servizi Fiduciari section. Conglobated, divisor 173. 5 levels (A-E). 14a mensilita from 01/01/2024; before that 13 months. 8 tranches, last at 01/04/2026 (SF schedule). Level F absent from tables (may be entry/apprenticeship only; verify base CCNL 2013).
    
    SENIORITY (Parte servizi fiduciari Art. 25, CCNL 2013, PDF p. 117): six triennial increments, A 21, B 19, C 17, D 15 EUR from February 2018, none for level E; unchanged by the ipotesi of 30 May 2023. The earlier amounts (29/26/22/19/17.50) and maximum of 10 came from no HV17 text.
    
    ADDITIONAL MONTHS: 13 for Jun 2023-Dec 2023 (pre-quattordicesima); 14 from 01/01/2024 onward (quattordicesima introduced by rinnovo July 2023 renewal, per fiscoetasse.com). Level E: entry-level for first 9 months of tenure per contract text — correct by design.
    
    COMPORTO AND PAID DAYS (Artt. 124-125, CCNL 2013 (unchanged by the renewal of 30 May 2023), PDF p. 83-84, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): 'ha diritto alla normale retribuzione netta mensile [...] per un periodo massimo di 180 giorni'; 'ha diritto alla conservazione del posto di lavoro per i seguenti periodi: - fino a 240 (duecentoquaranta) giorni di malattia riferibile a più episodi morbosi, nell'arco di un anno solare'. Modelled as sickness_rules.comporto_calendar_year with max_duration_days 240; a tier at 0 from the seventh month of 30 days ends the pay on day 180 of the relapse chain.
    
    TERMINATION NOTICE (section Servizi Fiduciari, art. 29 of the CCNL of 8 April 2013): 15 calendar days for levels C, D and E, 30 for B, 40 for A, at any service, the same for resignation; from the next 1st or 16th.
    
    TERMINATION NOTICE, special cases not read: 'le ferie non possono essere concesse durante il periodo di preavviso di licenziamento' (p. 61), which the caller keeps to; past the comporto the employer may dismiss 'senza obbligo di preavviso' (p. 84): the run pays the notice there too, since art. 2110 c. 2 c.c. lets the employer withdraw 'a norma dell'art. 2118', the article of the notice (worker-favourable reading). The two clauses are of the general part, which art. 33 applies to the fiduciary services 'in quanto applicabili'.
    
    APPRENTICESHIP: modelled as 100% of the destination level. The art. 86 quoted before is of the FEDERDAT CCNL (CNEL HV51), not of this one. The CCNL of 8 April 2013 (PDF p. 46, Capo 1 - Apprendistato) leaves arts. 35-51 to an annex 'Riordino della disciplina del rapporto di apprendistato' that no text read holds (CNEL archive, ASSIV, ANIVP, UNIV, UILTUCS copies, the agreements of 2023 and 2024): the 100% rests only on the maintainer decision of 2026-12-05 (art. 33 of the servizi fiduciari section applies the general part, as for the vigilanza). 100% is the ceiling D.Lgs. 81/2015 art. 42 c. 5 b allows, so no apprentice is paid less than a signed clause could set.
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own, and no apprentice amount is modelled. The engine pays no increment during the apprenticeship (provisional); the run is affected when the apprentice has matured increments the level pays. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    
    REST-DAY WORK (Sezione Servizi Fiduciari art. 14, PDF p. 113, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): 10% of the daily quota of the normale retribuzione (paga conglobata and scatti, art. 23) for the rest day worked, 15% instead when the rest is recovered after seven consecutive days of work; the daily quota is the monthly pay over 26, or 22 on a five-day week (art. 10). Bands SF_RIPOSO_SETTIMANALE (service 'recovered') and SF_RIPOSO_SETTIMANALE_OLTRE_7 (service 'recovered_after_seven_days'), paid per day: the HolidayWorkEvent of kind rest_day states the service; without it the event is not derived. A part-time worker's day is not derived either: the caller states the amount.
    

## Raw data

The contract file this page is generated from: [`agreement/vigilanza-privata-assiv-sf.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/vigilanza-privata-assiv-sf.json).

## Usage example

```python
--8<-- "docs/examples/agreement/vigilanza-privata-assiv-sf/example.py"
```
