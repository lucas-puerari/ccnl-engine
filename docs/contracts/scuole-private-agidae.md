# CCNL Istituzioni Formative Private (Scuole Private Religiose) — AGIDAE

| | |
|---|---|
| **CNEL code** | `T241` |
| **Sector** | istruzione privata |
| **Family** | `istruzione-formazione` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-07-03 |
| **Workers (est.)** | ~50k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - AGIDAE
    - FLC-CGIL
    - CISL-Scuola
    - UIL-Scuola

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
| **Rule provenance** | 22 verified / 28 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-03 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | corrected | Art. 33 - Tredicesima mensilità (p. 21): "Nel caso di inizio o cessazione del rapporto di lavoro nel corso dell'anno, vanno corrisposti tanti dodicesimi dell'ultima mensilità percepita pari ai mesi di servizio prestati. 3. Le frazioni di mese vengono prese in considerazione solo se superiori a 15 giorni ed in tal caso equiparate ad un mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days). |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 12 values read identically by both readings and equal to the file. |
| 2026-11-09 | claude-opus-5-5 (ai) | Frozen and non-absorbable monthly seniority pay against Arts. 29, 32-33 on scanned PDF pages 20-21. | confirmed | — |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the source. | corrected | Added the comporto window of art. 62 A n. 2 (12 months within 3 years). |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], none.shift_work.<br>Left out: bands[1:holiday]: quote skipped; bands[2:sunday]: quote skipped; bands[3:holiday_compensatory_rest]: work/role/rate not applicable (turnista). |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[0:holiday], bands[1:sunday], bands[2:holiday_compensatory_rest].<br>Left out: travel: kind quotas applied by hand; none.rest_day: skipped. |
| 2026-11-28 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Travel allowance of art. 36 and the salario di anzianità of arts. 29, 32-33, 43, 90: clauses read on the OCR of the signed PDF located by sha256. | corrected | Applied: work_rules.travel_allowance (EUR 50 a day, missions of several days only).<br>Resolved: the salario_di_anzianita limitation; the balance at 31/12/2005 is a worker fact (IndividualElement), re-sourced to the signed PDF. |
| 2026-12-11 | claude-opus-5-5 (ai) | Apprenticeship source availability and destination-area classification, checked directly on page images of both agreements; superseded by the CNEL testo definitivo annex review below. | confirmed | The 56-page signed 2024 PDF refers to Annex 4 in Art. 25 but omits its economic text; the CNEL 84-page testo definitivo incorporates the 2018 agreement as Annex 4, verified and encoded in the subsequent review.<br>Only L1 is exclusively Area Prima ATA; L2-L5 have posts in other areas, requiring the post Area for eligibility. |
| 2026-12-11 | claude-opus-5-5 (ai) | Annex 4 of the CNEL 2024 testo definitivo: 2018 agreement, scope, durations and tabular pay read directly from PDF pages 73-75 after checking its SHA-256. | corrected | The 2018 agreement is included as Annex 4 of the 2024 CNEL archive copy: L1 has 24 months and L2-L4 36 months, at 90% in the first year and 100% from month 13.<br>Only Area Prima ATA posts qualify; L2-L4 require the named track to prevent teaching posts being paid as apprentices. L5-L6 have no track. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of arts. 86 and 87 of the CCNL 2024-2027. | corrected | Art. 87 (pp. 46-47): the notice was not encoded; sickness alone interrupts it, and the total closure of the school brings it to 4 months. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 52, PDF p. 33 and 34 (page images). | corrected | Overtime on a Sunday with the rest on another day was 35%, and 40% at night: c. 3 makes the Sunday festivo, 50% and 60%.<br>35%, 40%, 50% and 60% match the text; the source was a circular.<br>The clause is on the staff that does not teach: a notice for the docenti. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `L6` | Livello 6 — Personale direttivo (presidi, coordinatori didattici, direttori amministrativi) | € 2,205.27 | 2027-12-01 |
| `L5` | Livello 5 — Personale docente scuola secondaria, psicologi, psicoterapeuti, responsabili CED e amministrativi senior | € 1,987.80 | 2027-12-01 |
| `L4` | Livello 4 — Personale docente scuola infanzia/primaria, educatrici, assistenti sociali e sanitari, fisioterapisti, logopedisti | € 1,896.82 | 2027-12-01 |
| `L3` | Livello 3 — Personale amministrativo e tecnico specializzato (segretari, addetti amministrativi, capo-cuochi, capi-sala con diploma) | € 1,838.95 | 2027-12-01 |
| `L2` | Livello 2 — Personale tecnico-ausiliario (tecnici caldaie, autisti, centralinisti, cuochi, guardarobieri, camerieri specializzati) | € 1,784.67 | 2027-12-01 |
| `L1` | Livello 1 — Personale ausiliario non specializzato (addetti pulizie, bidelli, portieri, personale di fatica, accompagnatori) | € 1,731.18 | 2027-12-01 |

## Seniority increments

**Cadence:** every 1 months  
**Maximum:** 0 increments

| Level | Increment (monthly) |
|---|---:|
| `L1` | € 0.00 |
| `L2` | € 0.00 |
| `L3` | € 0.00 |
| `L4` | € 0.00 |
| `L5` | € 0.00 |
| `L6` | € 0.00 |

## Apprenticeship

**area_prima_ata_l1** (type: `percentage`)  
Destination levels: `L1`  
percentage: 1.00

**area_prima_ata_36** (type: `percentage`)  
Destination levels: `L2`, `L3`, `L4`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "scuole-private-agidae/salario_di_anzianita · seniority · impact yes · resolved"
    SENIORITY (Arts. 29, 32, 33, 43, 90): the salario di anzianità is what the worker accrued on 31/12/2005, neither revalued nor absorbed (Art. 32); no scatti accrue after it, so maximum_count is 0 and amount_by_level 0.00 at every level (cadence_months 1 only because the schema needs one). The CCNL states no amount: the balance is the worker's own. Supply it as IndividualElement(code='frozen_seniority', monthly=<preserved monthly balance>, absorbable=False, as_of=None, extra_months=True, tfr_relevant=True); a worker hired after 31/12/2005 has none. Art. 29 lists it in the monthly pay, Art. 33 pays the thirteenth on the December pay, Art. 90 counts the non-occasional pay in the TFR. On a change of level Art. 43 sets it in proportion to what was accrued at the old and the new level: the caller restates the balance. The POC (Progressione Orizzontale di Carriera) is a merit-conditioned element, not seniority.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-11-28): Art. 32 sets no CCNL amount, only the balance the worker accrued on 31/12/2005; that balance, and its restatement on a change of level (Art. 43), is a worker fact stated by Employment.individual_elements (IndividualElement, not absorbable, in the extra months and the TFR).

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
| https://www.terrazzini.it/wp-content/uploads/14bis-2024.pdf | associazione | 2024-07-03 | [↗](https://www.terrazzini.it/wp-content/uploads/14bis-2024.pdf) |
| https://www.terrazzini.it/wp-content/uploads/19bis-2026.pdf | associazione | 2024-07-03 | [↗](https://www.terrazzini.it/wp-content/uploads/19bis-2026.pdf) |
| https://ilccnl.it/ccnl/scuole-private-religiose/scuole-private-religiose---agidae-dal-010794 | associazione | 2024-07-03 | [↗](https://ilccnl.it/ccnl/scuole-private-religiose/scuole-private-religiose---agidae-dal-010794) |

??? note "Coverage notes"
    SALARY MODEL: conglobated (retribuzione tabellare comprensiva dell'indennità di contingenza maturata al 30/11/1991, per Art. 29 CCNL 2024). All base_salary values are the conglobated tabular minimums. Contingenza and EDR are fully absorbed. Source: Terrazzini & Partners circular 14bis/2024 (tranches 01/09/2024 and 01/09/2025) and circular 19bis/2026 (tranches 01/09/2026 through 01/12/2027).
    
    TRANCHE DATES: six tranches — 01/09/2024, 01/09/2025, 01/09/2026, 01/01/2027, 01/09/2027, 01/12/2027. CCNL signed 03/07/2024; economic validity 01/01/2024–31/12/2025 (first biennium), second biennium 01/01/2026–31/12/2027 signed 19/05/2026. No arrears for the 01/01/2024–31/08/2024 gap. First modelled period starts at the first salary tranche 01/09/2024.
    
    HOURLY DIVISOR: 164, derived from Art. 49 CCNL (38h/week for non-teaching staff at all levels). Formula: 38h/week × 52/12 = 164.67, truncated to 164 per Italian payroll convention. Source: ilccnl.it (aggregator); confirmed by Art. 49 working-hours article in the CCNL normative text (PDF page 29–30).
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Confirmed by Art. 23.6 CCNL ('Al lavoratore assunto con contratto a tempo determinato spettano le ferie e la 13.ma mensilità, il T.F.R. e ogni altro trattamento in atto').
    
    INPS: reuses 2026-terziario.json (TERZIARIO sector). Private religious schools are private-sector employers; employer INPS classification follows the general terziario sector consistent with other private educational and social institutions (cf. UNEBA T141 which uses the same sector).
    
    HOURLY RATE — TEACHING STAFF: hourly_divisor=164 (38h/week) applies to ATA/non-teaching staff. L4 docenti (scuola infanzia/primaria) have 24h/week; L5 docenti (scuola secondaria) have 18–22h/week; L6 (presidi) differ. The engine derives no hourly base for this CCNL (no verified hourly base provenance): overtime and absences take the caller's hourly rate, so the single divisor reaches no amount; it must be split by profile before the hourly base is verified. Base monthly salary and all annual financial figures (gross, net, INPS, TFR, IRPEF) are unaffected. (review of 2026-10-30)
    
    APPRENTICESHIP (Layer 2): the 2018 agreement incorporated as Annex 4 in the CNEL 2024 testo definitivo (PDF pp. 73-75) restricts professional apprenticeships to Area Prima ATA. L1 is exclusively Area Prima ATA and has a default 24-month percentage track; L2-L4 include other posts and have a 36-month track only when Apprentice.track='area_prima_ata_36' confirms the post is Area Prima ATA. Without that named track L2-L4 are out of scope, as are L5-L6 (not listed among the Annex 4 destinations). Months 0-11 pay 90% and months 12 onward pay 100% of the destination level's tabellare (Annex 4 §8(1)-(2), p. 74; §13(1), p. 75). The maximum durations are contractual; the caller must supply elapsed apprenticeship months and the eligible post. Source: CNEL agreement 196245 https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/196245 (base64-decoded model.fileContent; sha256 ed5ddf286be20cec3dda922a7b1cbb5d4191027e846ce4459a452e65644e344c).
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 62 A n. 2, CCNL 3 luglio 2024, PDF p. 36 (scanned), https://www.flcgil.it/files/pdf/20240703/ccnl-agidae-2024-2027-del-3-luglio-2024.pdf, sha256 2841728821ff41c4a41bc5c2253d02ae49844ca59407829858a787b89fc0babc): 'mantenimento del posto di lavoro per assenze, anche non continuative, fino ad un massimo di 12 mesi (365 gg.) nel periodo di 3 anni o meno, dovute anche ad eventi morbosi diversi.' Modelled as sickness_rules.comporto_windows (365 days within 36 months); n. 1 keeps 6 months of one continuous absence, and the life-saving therapy days the article leaves out are not modelled.
    
    TERMINATION NOTICE: art. 87, 1 month for levels 1 to 3 and 2 months for levels 4 to 6, 4 months on a dismissal for the total closure of the school (DismissalGround closure); a documented sickness interrupts it. The one month of art. 87 c. 3 for apprentices is not distinguished: an apprentice on an open-ended contract takes the notice of the level.
    

## Raw data

The contract file this page is generated from: [`agreement/scuole-private-agidae.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/scuole-private-agidae.json).

## Usage example

```python
--8<-- "docs/examples/agreement/scuole-private-agidae/example.py"
```
