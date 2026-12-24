# CCNL Materiali da Costruzione PMI — Lapidei (CONFAPI ANIEM)

| | |
|---|---|
| **CNEL code** | `F020` |
| **Sector** | Industria materiali da costruzione — Lapidei piccola industria |
| **Family** | `materiali-estrattive` |
| **Tax sector** | `industria` |
| **Last renewal** | 2026-11-25 |
| **Workers (est.)** | ~5000 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - CONFAPI ANIEM
    - FILLEA-CGIL
    - FENEAL-UIL
    - FILCA-CISL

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
| **Rule provenance** | 101 verified / 9 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-11-25 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-10-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | The minimi of the eight Lapidei levels against the testo definitivo of 9 September 2025. | confirmed | 40 minimi (eight levels, April 2019, September 2020, February 2021, January 2022 and January 2025) are printed in Art. 25 (PDF p. 96) and in the tables of Allegato V (PDF pp. 219-220): verified.<br>8 minimi of 1 January 2024 are not printed: the verbale of 25 January 2024 (Allegato V, PDF p. 219) prints the totals at 31 December 2023 and the increments; the minimo is the total plus the increment less the EDR (and the superminimo collettivo of level 8). Derived; every one matches the file.<br>The table of the verbale prints level 6 'a regime' at 1.935,75, the Art. 25 table at 1.935,76 (1.925,43 + 10,33): a one-cent misprint of the verbale; the file follows Art. 25.<br>The ruleset now names its source, the testo definitivo published by FENEAL-UIL, a signatory: source_type contracting_party instead of estimated. |
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 28 - Tredicesima mensilità (o gratifica natalizia) (p. 103): "Nel caso di inizio o cessazione del rapporto durante il corso dell'anno, l'impiegato avrà diritto a tanti dodicesimi dell'ammontare della tredicesima mensilità per quanti sono i mesi interi di servizio prestato presso l'azienda. La frazione di mese superiore ai 15 giorni va considerata a questi effetti come mese intero.". Match: more_than 15. |
| 2026-11-08 | claude-opus-5-5 (ai) | Parental indemnity supplement, Art. 52 - Genitorialità, PDF p. 151. | confirmed | Added work_rules.insured_absence.parental: 0.5 up to 90 eligible days. |
| 2026-11-08 | gpt-6-sol (ai) | The parental leave clause against the CCNL top-up encoding, by a separate model session. | corrected | Confirmed the rate and the cap of the clause.<br>Corrected: the counter of the days already topped up holds only the earlier leave events (documented and tested); the hourly leave, the pay base and the three months read as 90 days are recorded as limitation parental_top_up_scope. |
| 2026-11-09 | claude-opus-5-5 (ai) | INPS circular 76/2022 p. 7 CIGO activity rates and apprentices. | corrected | Stone-working operai owe 3.30% CIGO rather than the general industry share. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 52 hourly parental leave and supplement, PDF pp. 150–151. | confirmed | Art. 52 permits hourly parental leave on p. 150 and supplements the 30% indemnity to 50% from 1 July 2025 on p. 151; it does not print an hourly quota. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:holiday_compensatory_rest], bands[3:night_shift], bands[4:day_shift].<br>Left out: travel: kind share applied by hand. |
| 2026-12-04 | claude-opus-5-5 (ai) | Fondapi contractual contribution, Fondapi rates, EDR and collective superminimo by level, seniority increments: quotes located in the cited file by sha256 and page, values read against the quotes. | confirmed | 39 values checked against the CCNL text of 9 September 2025: all equal to the bundle.<br>The contractual Fondapi contribution runs from 1 January 2022 (art. 39 c. 1); the bundle periods start in 2026, inside the window. |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[2:holiday_compensatory_rest]: the bundle already has a holiday_compensatory_rest band; bands[3:night_shift]: the bundle already has a night_shift band; bands[4:day_shift]: the bundle already has a day_shift band; travel: kind share applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | Whether the hours of the supplements are paid on top of the monthly pay, against the signed text. | corrected | 4 bands had no hours_paid_apart. |
| 2026-12-06 | claude-opus-5-5 (ai) | Art. 39 (Fondapi contractual contribution) and art. 52 (parental top-up) of the testo definitivo of 9 September 2025, with art. 24 (hourly quota), the nota a verbale on the Sunday holidays and art. 51, and the Fondapi circolari of 31 January 2022 and 2026, for the limitations contractual_fund_partial and parental_top_up_scope. | corrected | Art. 39 sets a 'contributo mensile': no amount on the extra months, as modelled. No source rules a partial month or part time: closed by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading), the full monthly amount; limitation contractual_fund_partial removed.<br>Art. 52: the pay base ('retribuzione stessa', the INPS base of the 30%), the hourly leave (regulated, priced over 174), the absorption of company treatments and the caller's count of earlier topped-up days are settled by the text and recorded as a source note; the coverage note said the hourly leave took the half-day criterion, while parental_hourly.regulated already excludes it.<br>'Tre mesi' as 90 days of leave: kept, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading).<br>Open: no daily quota of an absence in the CCNL, so the handler posts nothing; parental_top_up_scope narrowed to it. |
| 2026-12-06 | claude-opus-5-5 (ai) | Art. 17 (flexibility), art. 19 (overtime, festivo and night, Lapidei table), art. 24 (hourly quota), art. 36 (trasferte, Disciplina Lapidei), art. 51 (sickness), art. 39 (Fondapi cohort) and art. 52 of the testo definitivo of 9 September 2025. | corrected | The file held no overtime band: added the art. 19 Lapidei rates (30%, 40% sixth day, 50% festivo, 50% night, 50% night festivo by absorption) and the art. 17 flexibility premium (10%, 15% from 1 July 2026).<br>No trasferta was modelled: added art. 36, 20% of the daily pay a day for a mission over 24 hours, out of the TFR; daily pay over 25 by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading).<br>No daily quota of an absence in the CCNL: monthly over 26 by maintainer decision of 2026-12-06, following the decision of 2026-12-05 for Legno-lapidei artigianato (the daily pay is the monthly pay over 26); the parental leave handler now posts, limitation parental_top_up_scope removed.<br>Art. 39 cohort 'in forza alla data dell'1.1.2022': every worker paid, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading).<br>No sickness rule was modelled: added art. 51 (100% net for 180 days, 50% to the 360th, 180 + 180 over 18 months, restart after 5 months, comporto 426 days over 30 months, serious illnesses +50%); the further half-pay days of a serious illness past day 360 are stated by the caller (rare case). |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of art. 69, Disciplina Lapidei, of the CCNL text signed on 9 September 2025. | corrected | Art. 69: the notice was not encoded; operai, intermedi and impiegati share the levels, so the bands name the category or the intermedio role. |
| 2026-12-23 | claude-opus-5-6 (ai) | The Sunday of a worker who rests on another day: art. 19 (PDF pp. 81-82) and art. 21 (PDF p. 86), page images. | corrected | The overtime on the Sunday of who rests on another day was paid as festive overtime, 50%. Art. 21 says that for that worker 'la domenica viene considerata giorno lavorativo': 30% as on a weekday; at night the amount does not change.<br>The ordinary hours of that Sunday and of the day of rest had no rate and stopped the run: 12% and 50%. |
| 2026-12-23 | claude-opus-5-6 (ai) | The renewal of 25 November 2026 (22 pages, read on the page images) and its economic part of 23 October 2026 (4 pages): minimi of the lapidei, holidays, scatti, funds, parental leave, duration. | corrected | The minimi stopped at January 2025: October 2026, March 2027 and October 2027 are added. Level 5 was paid 120.00 a month too little from October 2026.<br>No step between January 2025 and September 2026 is missing: the printed 1,631.22 of level 8 holds EDR and superminimo.<br>The text of 23 October heads the March column '1/03/2027' for the increase and '1/3/2026' for the minimo; the text of 25 November prints 1/3/2027 for both.<br>Level 8 in March 2027 is printed 1,785.63, one cent less than the sum: kept as printed.<br>4 October joins the holidays of art. 21.<br>The increases since January 2024 are measured for the 5% tax of L. 199/2025 art. 1 c. 7. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 16 and 24, Disciplina Lapidei, and the ferie of the text signed on 9 September 2025 (PDF pp. 75, 88 and 91, page images), on the quota of an absence. | corrected | A day of absence was 1/26 of the month, which no clause gives: it is 8/174, the hourly quota of art. 24 and the day of ferie of PDF p. 88.<br>Art. 51 is silent on the quota of a sick or injured day: it stays at 1/26, our reading. The other one is 8/174.<br>Art. 24 holds for the Disciplina Lapidei only: the Laterizi divide by the hours of the month, the operai of the Cemento by the same with 174/175 (PDF pp. 92 and 95), and this file does not hold them. |
| 2026-12-24 | claude-opus-5-6 (ai) | The pay an unpaid absence divides, apart from the base of the overtime premiums. | corrected | Art. 24 (PDF p. 91, page image) divides "gli elementi mensilizzati della retribuzione" by 174. The quota of an absence took the base of the overtime premiums (art. 19, PDF p. 82), which lists its elements and has no EDR. It now holds every monthly element.<br>Level 5 with five increments, one day in March 2026: 94.70 before, 95.18 now. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1` | Livello 1 — Lavoratori con funzioni direttive apicali e autonomia decisionale (quadri, dirigenti) | € 3,166.05 | 2027-10-01 |
| `2` | Livello 2 — Lavoratori con responsabilità di unità organizzativa (responsabili amministrazione/produzione) | € 2,921.07 | 2027-10-01 |
| `3` | Livello 3 — Lavoratori di concetto e coordinamento (responsabili uffici, capi reparto/impianto) | € 2,474.16 | 2027-10-01 |
| `4` | Livello 4 — Lavoratori con rilevante preparazione tecnico-pratica (capi linea, tecnici specializzati) | € 2,353.90 | 2027-10-01 |
| `5` | Livello 5 — Lavoratori specializzati (caposquadra, escavatoristi, scalpellini artistici) | € 2,254.85 | 2027-10-01 |
| `6` | Livello 6 — Lavoratori qualificati con capacità tecnico-pratiche (minatori, scalpellini, gruisti) | € 2,151.31 | 2027-10-01 |
| `7` | Livello 7 — Lavoratori con normali capacità (cavatori, operai di cantiere, addetti linee produzione) | € 2,021.65 | 2027-10-01 |
| `8` | Livello 8 — Lavoratori addetti a mansioni semplici (pulizie, manovalanza, prima assunzione) | € 1,789.61 | 2027-10-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `8` | € 6.76 |
| `7` | € 7.57 |
| `6` | € 8.31 |
| `5` | € 8.99 |
| `4` | € 9.60 |
| `3` | € 10.14 |
| `2` | € 11.83 |
| `1` | € 12.76 |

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
    SIMPLIFICATION: Apprenticeship not modelled. Art. 3 defines three periods (0-12 months 2 levels below, 12-24 months 1 level below, 24-36 months destination pay) with a special 18-month track for L6 and destination pay in period 3. The engine supports ApprenticeshipUnderClassification with levels_below periods, but L6's shorter duration and period-3 destination-pay override require per-destination customisation not yet extracted from source. Deferred pending dedicated source review.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.fenealuil.it/wp-content/uploads/2026/02/CCNL_MaterialiCostruzione_testo-completo.pdf | associazione | 2025-09-09 | [↗](https://www.fenealuil.it/wp-content/uploads/2026/02/CCNL_MaterialiCostruzione_testo-completo.pdf) |
| Ipotesi di accordo sulla parte economica del CCNL Materiali da costruzione PMI, 23 ottobre 2026 (CONFAPI ANIEM, FENEALUIL, FILCA, FILLEA) | associazione | 2026-10-23 | [↗](https://www.fenealuil.it/wp-content/uploads/2026/10/VERBALE-DI-ACCORDO-rinnovo-ccnl-Materiali-14.10.26.pdf) |
| Ipotesi di accordo per il rinnovo del CCNL Materiali da costruzione PMI (lapidei, laterizi, cemento), 25 novembre 2026 (CONFAPI ANIEM, FENEALUIL, FILCA, FILLEA), scansione firmata | associazione | 2026-11-25 | [↗](https://www.filleacgil.net/images/DAL-2024/MATERIALI_dipartimento/MATERIALI/ALL.1_DEF_ACCORDO_rinnovo_ccnl_Materiali_25nov2026.pdf) |

??? note "Coverage notes"
    SCOPE: Lapidei subsector only. Laterizi and Cemento subsectors have different level codes and salary structures; not modelled in this file.
    
    SALARY MODEL: split. Art. 25 Lapidei: contingenza congelata e conglobata nei minimi (Minimo = paga base + contingenza frozen). fixed_allowances: EDR 10.33 EUR (tutti i livelli) and supermin.coll 7.75 EUR (livello 8 only).
    
    SALARY HISTORY: Allegato V (accordo 25.1.2024) and art. 25 Lapidei: 1.4.2019, 1.9.2020, 1.2.2021, 1.1.2022, 1.1.2024, 1.1.2025. Renewal of 23 October and 25 November 2026: 1.10.2026, 1.3.2027, 1.10.2027. Its tables print the minimo with contingenza, EDR and (level 8) the superminimo collettivo: 1,631.22 on 30 September 2026 is the 1,613.14 of January 2025 plus 10.33 plus 7.75, no other increase.
    
    HOURLY DIVISOR: 174. Art. 24 Disciplina Lapidei: 'Le quote orarie degli elementi mensilizzati della retribuzione si ottengono dividendo gli elementi stessi per 174'.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Art. 73 Disciplina Lapidei: gratifica natalizia annuale pari a una mensilita'.
    
    SENIORITY: 5 scatti biennali (cadence 24 months). Art. 26 Lapidei: importi fissi calcolati al 5% dei minimi 1980 e trasformati in cifra fissa. Amounts: L1=12.76, L2=11.83, L3=10.14, L4=9.60, L5=8.99, L6=8.31, L7=7.57, L8=6.76.
    
    SIGNATORIES: CONFAPI ANIEM + FILLEA-CGIL + FENEAL-UIL + FILCA-CISL. Testo definitivo of 9 September 2025 (1.7.2022-30.6.2025); renewal of 25 November 2026, 1.7.2025-30.6.2028 (art. 89), which contains the economic part of 23 October 2026. Both texts are titled 'ipotesi di accordo'; no ratification is asked for in them.
    
    Art. 32 of the cached materials-construction PDF (pp. 112–114) awards cemento workers a non-recurring seniority payment: operai one listed monthly pay at 15 years, intermedi five-sixths at 15 and 23 years, and clerical staff/managers one month at 15 and 23 years. This agreement file covers lapidei only; these cemento terms must not be applied to its levels.
    
    TERMINATION NOTICE: art. 69, Disciplina Lapidei. Operai 7 calendar days; intermedi (Employment.roles intermedio, asked at levels 3 to 6) by level and service, from the middle or the end of the month, halved on resignation; impiegati and quadri by level and service, for either cause. The levels hold every category, so Employment.category is asked. Service before the intermedio qualification counts 50%: state the seniority start that weighting gives. The impiegato may ask to halve a resignation notice: the engine keeps the full term.
    
    OVERTIME AND TRASFERTA (https://www.fenealuil.it/wp-content/uploads/2026/02/CCNL_MaterialiCostruzione_testo-completo.pdf, sha256 8b7e20601ddae6799292bc6bee96054cdbf136682357837200e823bfac8b983f): art. 19 (PDF pp. 81-82) pays the lapidei 30% on the hours beyond 40 a week, 40% on the sixth day, 50% on a festivo (Sunday, compensatory rest day, holidays; not the Sunday of who rests on another day, a working day for art. 21, PDF p. 86), 50% at night (22-6) and, the higher absorbing the lower, 50% at night on a festivo, on the hourly quota of art. 24 (174); art. 17 (p. 80) pays the hours of a flexible schedule beyond the normal week 10%, 15% from 1 July 2026. Art. 36 and its Disciplina Lapidei (pp. 116-117) pay a mission of more than 24 hours 20% of the daily pay a day, out of the pay to every effect; the daily pay is the monthly over 25 by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading). The daily quota of an absence is the monthly pay over 26, by maintainer decision of 2026-12-06, following the decision of 2026-12-05 for Legno-lapidei artigianato (the daily pay is the monthly pay over 26).
    
    SICKNESS (art. 51, PDF pp. 145-147): modelled as sickness_rules, 100% of the net pay for 180 days and 50% for 180 more, within 180 + 180 days over 18 months for several illnesses, anew after 5 months of work; comporto 14 months over 30; serious illnesses +50% (comporto 639 days, full pay 270). The half-pay days a serious illness adds past the 360th day of the chain (the text raises the treatment periods by 50%: 270 at half pay) are a rare case the engine does not count: by the maintainer decision of 2026-12-06 (general criterion: rare cases stated by the caller), the caller states them as an individual element.
    
    The Fondapi contractual contribution of art. 39 c. 1 (PDF p. 123: 'a carico del datore di lavoro un contributo mensile di euro 5 (riparametrati su base 100) da versare al Fondo Fondapi per ogni lavoratore in forza alla data dell'1.1.2022') is a monthly amount: it is owed for each month, not for each monthly payment, so an extra-month run pays none. Neither art. 39, nor the Fondapi circolare for the materiali da costruzione (31 January 2022, pp. 1-4), nor the circolare operativa 2026 (PDF p. 33) states a rule for a partly employed month or a part-time worker. By maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): a partly employed month and a part-time worker owe the full monthly amount of the level, the reading that does not cut the contractual adhesion of the worker; the engine pays it on every run that pays the month (at level 1, 10,50 a month against a share by days or hours). Art. 39 names the workers 'in forza alla data dell'1.1.2022': by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading), the engine pays the contribution for every worker, hired before or after that date, as the Fondapi circolari apply it.
    
    PARENTAL TOP-UP, WHAT ART. 52 SETTLES (PDF pp. 150-151, https://www.fenealuil.it/wp-content/uploads/2026/02/CCNL_MaterialiCostruzione_testo-completo.pdf, sha256 8b7e20601ddae6799292bc6bee96054cdbf136682357837200e823bfac8b983f): the 50% is of 'la retribuzione stessa', the retribuzione of the 30% indemnity, so the top-up is taken on the INPS daily base of art. 23 D.Lgs. 151/2001 that the 30% is paid on; only the leave of art. 32 c. 1 a) and b) at the 30% rate qualifies ('esclusi i periodi in cui è prevista dalla legge un'indennità superiore al 30%'), from 1 July 2025. The leave by the hour is regulated by the CCNL ('può essere frazionata anche in unità orarie'): a day of leave is the average daily hours, without the half-day criterion of art. 32 c. 1-ter, and the hours are priced at the hourly quota, the monthly elements over 174 (art. 24, p. 91). 'Le aziende non sono tenute al cumulo delle eventuali previdenze aziendali con quelle previste dal presente articolo e pertanto è in loro facoltà di assorbire fino a concorrenza il trattamento aziendale' (p. 150) lets the employer absorb its own treatment into the CCNL one, which the engine pays in full: a company treatment is not an input. The days topped up by earlier leave events are a caller fact (ParentalLeaveEvent.topped_up_days_before), like the INPS counters of the leave (ParentalLeaveEvent.taken). 'Per un periodo non superiore a tre mesi nell'arco del periodo di assenza' is read, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading), as 90 days of leave, thirty a month as INPS counts the months of the parental leave: a leave taken in fractions keeps the whole cap, which three calendar months from the first topped-up day would cut.
    
    PARENTAL TOP-UP, DAILY QUOTA: art. 52 (PDF p. 151) tops up the 30% indemnity to 50%; the days of the leave are deducted and paid with the daily quota of the absences, the monthly pay over 26, by maintainer decision of 2026-12-06, following the decision of 2026-12-05 for Legno-lapidei artigianato (the daily pay is the monthly pay over 26).
    
    RENEWAL OF 2026, PARENTAL TOP-UP (art. 52, p. 12): 'A far data dal 01/01/2027 [...] l'indennità prevista dalla legge è integrata fino al 100% della retribuzione stessa per un periodo non superiore a sei mesi'. The file holds one top-up clause, the 50% for three months: a parental leave of 2027 is topped up too little until the engine takes a second clause by date.
    
    RENEWAL OF 2026, NOT MODELLED (sha256 fd12fd85...): welfare of 100.00 in April 2027 and April 2028 for who is in force that month, whole for part-timers, no sum of the payslip (p. 21); 100.00 of the employer to Fondapi for a first hiring or a first enrolment in 2027 (p. 22); from 1 January 2028 the new amounts of the scatti, for those matured from then, and Fondapi at 2.50% (pp. 6-7, 10); the hours of flexibility not compensated within 12 months of the end of the year, paid with the overtime premium less the one already paid (art. 17, p. 4); the meeting of May 2027 on the IPCA-NEI (p. 22). The minimo of October 2026 may be paid with the pay of November 'in caso di difficoltà operative', with every item it moves (p. 21): the engine pays it in October.
    

## Raw data

The contract file this page is generated from: [`agreement/materiali-costruzione-lapidei-confapi.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/materiali-costruzione-lapidei-confapi.json).

## Usage example

```python
--8<-- "docs/examples/agreement/materiali-costruzione-lapidei-confapi/example.py"
```
