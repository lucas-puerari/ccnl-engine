# CCNL per i dipendenti dalle aziende di lavorazione della foglia di tabacco secco allo stato sciolto

| | |
|---|---|
| **CNEL code** | `E042` |
| **Sector** | lavorazione foglia di tabacco |
| **Family** | `alimentare` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-07-02 |
| **Workers (est.)** | ~2k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - APTI
    - FLAI-CGIL
    - FAI-CISL
    - UILA-UIL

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
| **Extraction method** | 🧑 Manual | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 48 verified / 25 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟡 Needs review | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-07-02 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | flagged | The review recorded no list of the documents it read.<br>Confidence set to needs_review: values to re-check. |
| 2026-10-17 | claude-opus-5-5 (ai) | The minimi of the nine categories against Allegato A of the accordo di rinnovo of 2 July 2025. | confirmed | Allegato A (p. 13 of the signed scan, read by OCR and on the page image): the 36 minimi of the nine categories from January 2025 to January 2028 match the file (3°B from 1/1/2027 is printed '1420,1').<br>The ruleset names this source, published by UILA-UIL, a signatory: source_type contracting_party instead of estimated.<br>The contingenza and EDR of each category (18 rules) are not in the accordo and stay assumed. |
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | corrected | Articolo 33 - 13a e 14a MENSILITÀ (p. 43): "il lavoratore non in prova ha diritto a tanti dodicesimi dell’ammontare della 13a e della 14a mensilità per quanti sono i mesi interi di servizio prestati. Le frazioni di mese superiori a 15 giorni saranno calcolate come mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days). |
| 2026-11-07 | claude-opus-5-5 (ai) | Art. 34 operai of the 2 July 2025 renewal, read on the page image, against the research of a separate model session. | corrected | The file had no sickness rule; the operai rule is added (100% from day 1 to day 180, comporto 180 days).<br>The renewal strikes 'netta' from the main clause: the separate research quoted it as net, the image shows it struck; the gross basis is used. |
| 2026-11-07 | claude-opus-5-5 (ai) | Art. 34 impiegati of the CCNL 2021-2024 (p. 45), kept by the 2025 renewal. | corrected | Added work_rules.sickness_rules_by_category for impiegati and quadri. |
| 2026-11-07 | claude-opus-5-5 (ai) | Art. 6 (apprentices) and art. 34 (impiegati a tempo indeterminato) of the CCNL 2021-2024, kept by the 2025 renewal. | corrected | Added work_rules.apprentice_sickness_rules (50% for 180 days a year).<br>The impiegati and quadri rule covers only permanent contracts (permanent_only). |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 6 (apprentices) and Art. 34 (comporto extensions) of the 2 July 2025 renewal, read on the page images of p. 4 and p. 8-9. | corrected | The renewal raises the apprentice sickness treatment of Art. 6 from 50% to 100% of the normal pay; the file kept 50% and said the renewal left it unchanged.<br>The serious-illness and L. 68/99 comporto extensions are unpaid: the sickness_rules limitation is narrowed to the life-saving therapy days. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 6 table of durations and the level 5 sentence, CCNL 2021-2024 p. 23, kept by the 2025 renewal. | corrected | Destination level 5 had no apprenticeship track; added the 24-month track (level 6 for 6 months, then level 5). |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:rest_day], bands[3:sunday], bands[4:night_shift], none.shift_work.<br>Left out: travel: kind share applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | Readings the texts leave open, settled by the maintainer decisions of 2026-12-05: edr_unsourced. | corrected | The EDR is that of the Protocollo interconfederale of 31 July 1992 (lire 20,000, 10,33 euro), as the tables in use show it (maintainer decision of 2026-12-05). |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of art. 39 and the categories of level 3B (art. 12) against the signed CCNL 2021-2024, and the renewal of 2 July 2025 for changes to art. 39. | corrected | Art. 39 (PDF p. 47): operai one week from any day; impiegati 2, 3, 4 months, the same on resignation, from the middle or the end of the month.<br>Corrected: level 3B named only impiegato; art. 12 profile B lists operai too, so the level names no category. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 34, impiegati, of the CCNL 2021-2024 (PDF p. 45): the seniority of the third band. | corrected | Corrected: 'da 5 a 10 anni' and 'di oltre 10 anni': 121 to 120 months; the band from 5 years was already at 60.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: Articolo 16 - Riposo settimanale e giorni festivi; Articolo 15, PDF p. 31, 34-35. | corrected | Art. 16 lists the 'Festa del S. Patrono del luogo' and pays 'una delle sopraddette giornate festive' on a Sunday a 26th. |
| 2026-12-23 | claude-opus-5-6 (ai) | 4 October in the list of the holidays, text 2025-2028 of the renewal of 2 July 2025, PDF p. 35. | confirmed | 4 October searched on 23 December 2026: the text 2025-2028 of the renewal of 2 July 2025 (PDF p. 35, sha256 b52fa670...) has a closed list of holidays without it. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 6 (PDF pp. 23-24) and 12 (pp. 27-30) of the text 2025-2028, read on the images of the pages. | corrected | The apprentices counted A and B of categories 4 and 3 as two levels. The scale has seven categories and the table of art. 6 has one row for level 4 and one for level 3. |
| 2026-12-23 | claude-opus-5-6 (ai) | The overtime bands and the hourly base: arts. 16 and 17 (PDF pp. 35-37) and 24 and 25 (PDF p. 39) of the text 2025-2028, page images of pp. 36 and 39; arts. 16 and 23 (pp. 27 and 29) of the text 2017-2020. | corrected | The hourly base left out the contingenza: art. 24 lists it with the minimo and the seniority.<br>The four rates are confirmed: 30%, 45%, 50% and 55%. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1S` | Categoria Super — funzioni direttive di particolare rilievo | € 2,271.18 | 2028-01-01 |
| `1` | 1a Categoria — funzioni direttive amministrative o tecniche | € 2,106.68 | 2028-01-01 |
| `2` | 2a Categoria — funzioni di concetto con coordinamento | € 1,847.04 | 2028-01-01 |
| `3A` | 3a Categoria A — compiti esecutivi tecnici o amministrativi con iniziativa | € 1,625.55 | 2028-01-01 |
| `3B` | 3a Categoria B — compiti esecutivi tecnici o amministrativi | € 1,462.16 | 2028-01-01 |
| `4A` | 4a Categoria A — qualificazione per il processo di lavorazione del tabacco | € 1,334.90 | 2028-01-01 |
| `4B` | 4a Categoria B — conoscenze tecnico-pratiche di controllo o produzione | € 1,279.29 | 2028-01-01 |
| `5` | 5a Categoria — mansioni operative standard | € 1,242.28 | 2028-01-01 |
| `6` | 6a Categoria — mansioni semplici di prima assunzione | € 1,115.90 | 2028-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1S` | € 17.00 |
| `1` | € 17.00 |
| `2` | € 15.00 |
| `3A` | € 14.00 |
| `3B` | € 13.00 |
| `4A` | € 12.00 |
| `4B` | € 12.00 |
| `5` | € 11.00 |
| `6` | € 10.00 |

## Apprenticeship

**apprendistato professionalizzante (livello 4B)** (type: `under_classification`)  
Destination levels: `4B`

**apprendistato professionalizzante (livello 4A)** (type: `under_classification`)  
Destination levels: `4A`

**apprendistato professionalizzante (livello 3B)** (type: `under_classification`)  
Destination levels: `3B`

**apprendistato professionalizzante (livello 3A)** (type: `under_classification`)  
Destination levels: `3A`

**apprendistato professionalizzante (livello 2)** (type: `under_classification`)  
Destination levels: `2`

**apprendistato professionalizzante (livello 1)** (type: `under_classification`)  
Destination levels: `1`

**apprendistato professionalizzante (livello 5)** (type: `under_classification`)  
Destination levels: `5`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "apprentice_seniority_simplified · seniority · impact unknown · resolved"
    Apprentices accrue only the CCNL apprentice-specific seniority increment, paid in full: the apprenticeship percentage no longer reduces it a second time. A CCNL that declares no apprentice amount pays none and carries its own open limitation <ccnl_id>/apprentice_seniority, recorded when the level pays matured increments.

    **Applies when:** `seniority` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the remaining CCNLs are tracked by their own apprentice_seniority limitation.

!!! note "sickness_cumulation_equity · sickness · impact unknown · resolved"
    The CCNL sets the comporto (180 days, arts. 61-62 of the operai agricoli e florovivaisti) without saying whether separate episodes are summed or over which window, and the law gives no default: art. 2110 c. 2 c.c. leaves the period to the law, the usages or equity, and Cass. 23596/2018 has the judge set both limits of the comporto per sommatoria by equity. The engine counts the comporto over one episode and its relapses; a judge may sum separate episodes. The run is affected when an earlier episode outside the relapse chain is recorded. The comporto counted over one episode and its relapses is the rule where the CCNL does not sum separate episodes (maintainer decision of 2026-12-05).

    **Applies when:** `sickness` applies; the run takes the engine code path.

    **Remediation:** None from the sources: the window is set by a judge case by case; a provincial contract or usage that sets it can be added as the sickness rule of the CCNL.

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
| CCNL Tabacco Lavorazione foglia 2025-2028 — Accordo 02/07/2025 | altro | — | [↗](https://www.uila.eu/web/wp-content/uploads/2022/04/Accordo-rinnovo-ccnl-nazionale-tabacco-sciolto-2025-2028-02-07-25.pdf) |
| CCNL Tabacco (Lavorazione) — lavoro-economia.it | tabella_retributiva | — | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=25) |

??? note "Coverage notes"
    SALARY MODEL: split. base_salary = minimo tabellare (4 tranches: +60 at 4A on 01/01/2025, +50 on 01/01/2026, +50 on 01/01/2027, +40 on 01/01/2028). 50/50 parametric formula verified against published Allegato A table.
    
    CONTINGENZA: per-level amounts frozen at 01/11/1991 (Allegato B, CCNL 2021). EDR 10.33 EUR uniform for all levels (Accordo Interconfederale 31/07/1992).
    
    APPRENTICESHIP (Art. 6): under_classification for destinations 2, 3A, 3B, 4A, 4B (36 months, 10/12/14), level 1 (36 months, 10/10/16) and level 5 (24 months: level 6 for the first 6 months, level 5 from the second period). Level 1S is not an apprenticeship destination. The levels below are counted on the seven categories of art. 12: A and B of categories 4 and 3 are one level each, paid at A where the category is the lower one; the other readings and their amounts are in the provenance of the tracks.
    
    APPRENTICE SENIORITY (Art. 6, p. 23 of the CCNL 2021-2024): a third of the apprenticeship counts for the aumenti periodici of the confirmed apprentice; no increment during it (seniority_increments.apprentice_amount 0.00).
    
    SICKNESS (Art. 34, renewal 2 July 2025 p. 8-9, CCNL 2021-2024 p. 44-45): modelled the operai rule (100% of the retribuzione normale from day 1 to day 180, comporto 180 days), the permanent impiegati and quadri rule (12 months, full and half stipendio 4+4, 5+5 or 6+6 months by seniority, interruptions summed unless one year apart) and the apprentices' 100% of the normal pay for at most 6 months a year (art. 6 as amended by the renewal). The serious-illness extension of the fixed operai to 12 months and the +90 days for certified disability (L. 68/99) keep the job 'senza corresponsione della retribuzione': they change no amount of the payslip. The certified life-saving therapy days are left out of the comporto ('non sono considerati ed inclusi ... ai fini del computo dei periodi di comporto', CCNL 2021-2024 p. 45): the operai are paid 'fino al termine massimo del 180° giorno di malattia', a count of sick days the clause does not touch, so for them it keeps the job without pay. For the impiegati those days leave the comporto only: the full and half stipendio months count every sick day, therapy included, as the clause speaks of the comporto alone (maintainer's decision of 2026-11-29). The sentence 'per le malattie che superano i sei giorni ... 100% della retribuzione normale netta anche per i giorni di carenza' was left unchanged by the renewal, while the main clause dropped 'netta': the gross basis of the main clause is used.
    
    TERMINATION NOTICE: art. 39, operai one week and impiegati 2, 3, 4 months by service, the same on resignation. Level 3B holds impiegati and operai: the worker's category (Employment.category) selects the ladder.
    
    SENIORITY: cadence 24 months, maximum 5 scatti. Amounts from Article 32 of the 2025 renewal. Operai amounts roughly doubled vs 2021 CCNL (4A/B: 5.68->12.00, 5: 5.42->11.00, 6: 5.16->10.00).
    
    EDR 10.33 a month on every level (the elemento distinto della retribuzione of the Protocollo of 31 July 1992, lire 20,000): kept as the salary tables in use show it, but no signed text of the CCNL, of its renewals or of the parties' tables quantifies it, and art. 23 lists only minimo, contingenza and scatti. The EDR is that of the Protocollo interconfederale of 31 July 1992 (lire 20,000, 10,33 euro), as the tables in use show it (maintainer decision of 2026-12-05).
    

## Raw data

The contract file this page is generated from: [`agreement/tabacco-apti.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/tabacco-apti.json).

## Usage example

```python
--8<-- "docs/examples/agreement/tabacco-apti/example.py"
```
