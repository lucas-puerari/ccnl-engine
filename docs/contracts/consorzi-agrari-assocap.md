# CCNL Consorzi Agrari (ASSOCAP-FLAI-FAI-UILA)

| | |
|---|---|
| **CNEL code** | `A141` |
| **Sector** | Agricoltura |
| **Family** | `agricoltura` |
| **Tax sector** | `agricoltura` |
| **Last renewal** | 2023-12-12 |
| **Workers (est.)** | ~2k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - ASSOCAP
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

2 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 48 verified / 18 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2023-12-12 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | corrected | Art. 41 - Tredicesima e quattordicesima mensilità (p. 40): "In caso di inizio o di cessazione del rapporto durante il corso dell'anno, salvo che la cessazione avvenga durante il periodo di prova, il dipendente avrà diritto a tanti dodicesimi dell'ammontare delle predette mensilità per quanti sono i mesi di durata del rapporto nel corso dell'anno stesso. Le frazioni di mese superiori a quindici giorni si calcoleranno mese intero, quelle eguali o inferiori non saranno conteggiate.". Added: more_than 15 (the file applied the engine default, at least 15 days). |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice clause (Art. 47 - Preavviso, comma 2, p. 42). | corrected | Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice. |
| 2026-11-06 | claude-opus-5-5 (ai) | CCNL Consorzi agrari 2024-2027: Allegato A stipendi base (p. 47), art. 35 indennità di cassa (p. 34). Art. 37 FILCOOP SANITARIO (p. 37). | corrected | The 6th level of 2025 is 1,040.26, not 1,040.28; the 2027 column added; the cashier allowance of 55.00 EUR added.<br>FILCOOP SANITARIO added: 186 EUR a year, two thirds employer, one third worker, permanent workers. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | tranche_2027_01_missing: Allegato A gives the 2027-01-01 base salary for levels 1–6 (including 3S/4S); every value and effective date is already in levels[].base_salary.periods. Q also has the 1st-level value, but the table has no distinct Q row; this verdict does not independently validate Q equivalence |
| 2026-11-08 | gpt-6-sol (ai) | Data fixes proposed by one session from the signed text and confirmed by a second independent session. | corrected | Closed cashier_allowance_missing. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 43 grandfathered seniority award, PDF p. 40; Art. 33 pay components, PDF p. 33. | corrected | Three monthly wages once after 25 years for employees already in service on 22 December 1997, including apprenticeship; excluded from TFR. Qualifying short breaks and specified interprovincial transfers can delay accrual; early termination may trigger a separate payment. |
| 2026-11-15 | claude-opus-5-5 (ai) | Table and cumulation of art. 36 against the research of a separate model session; table read on the text layer of the source. | corrected | Replaced one per-episode rule with the nine seniority bands of art. 36, each summed over three times its comporto.<br>The integration rates were 0: art. 36 c. 7 tops up to 100% or 50% of the net pay. |
| 2026-11-15 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text. | confirmed | work_rules.sunday_holidays: 01-01, 01-06, easter_monday, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, patron; divisor 26 |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-16 | claude-opus-5-5 (ai) | Travel allowance: the clause located in the cited file by sha256. | corrected | Applied: travel delegated to second-level bargaining. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-29 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[3:rest_day], bands[4:night_shift], bands[6:sunday].<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: work/role/rate not applicable (personale continuativamente e esclusivamente addetto al lavoro notturno); bands[2:holiday]: more holiday bands the engine cannot tell apart; bands[5:holiday]: more holiday bands the engine cannot tell apart; travel: kind delegated applied by hand; none.day_shift: skipped. |
| 2026-12-02 | claude-opus-5-5 (ai) | Art. 43 cc. 1-4 of the CCNL Consorzi agrari 2024-2027 (PDF p. 40), against the 2017 text read by a separate model session. | corrected | Applied: two months from the 21st year begun and three from the 25th on an end not by just cause (c. 2).<br>The prior service of cc. 3-4 is stated as uninterrupted_service_started_on. |
| 2026-12-05 | claude-opus-5-5 (ai) | The INPS rates of the agricultural apprentices against the INPS circulars 140/2012, 116/2013, 108/2018, 1/2023 and 43/2026. | corrected | The apprentice rates are sourced: employer 10% (L. 296/2006 art. 1 c. 773; INPS circ. 108/2018 p. 11), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978), CISOA 1.50% (circ. 1/2023 p. 3), the general apprentice regime applying to the agricultural contribution too (circ. 116/2013 p. 2). The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 43/2026 p. 3) not used by this CCNL. |
| 2026-12-10 | claude-opus-5-5 (ai) | The INPS sector of the employers of the CCNL and the CISOA of its operai and apprentices, against the INPS classification manual of May 2021, circ. 1/2023, circ. 104/2023 and allegato 1 to circ. 43/2026. | corrected | No INPS rule classifies the consorzi agrari as a category (manual PDF p. 3: by the activity carried out); tax_sector agricoltura kept, the employer's actual classification governs, recorded in the INPS CLASSIFICATION note.<br>Corrected: the apprentice note states the agricultural CISOA once, conditional on the agricultural classification. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 47 c. 7 (PDF p. 42): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva). | corrected | The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause takes the elements of art. 2121 c.c., which hold the ratei. The amount does not change. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text. | flagged | Confirmed: the indemnity 'entra nel trattamento di fine rapporto' (art. 47 c. 7), and the same clause measures the debt of either party.<br>The clause makes the pay of 'elementi di cui all'art. 2121 del codice civile' and does not name the ratei: they rest on that article, which the model was not given. |
| 2026-12-23 | claude-opus-5-6 (ai) | 4 October among the holidays: art. 24 cc. 1-2, PDF p. 25, and art. 1 of L. 151/2025 on Normattiva. | corrected | The clause sends to art. 2 of L. 260/1949, which L. 151/2025 art. 1 c. 2 amends to add 4 October from 1 January 2026: its Sunday was missing. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: arts. 23 and 24, PDF p. 24 and 25 (page images); arts. 33 and 35, p. 33 and 34 (text layer); law 260/1949 art. 2 (Normattiva). | corrected | Overtime by day was 20%: 25%.<br>Overtime at night was 40%, the rate of the ordinary night: 50%.<br>Levels Q, 1 and 2 were paid the overtime of the working days: art. 23 c. 8 gives them none.<br>The hour held the indennità di funzione, which art. 23 c. 13 leaves out.<br>Overtime on a holiday at night had no rate and was refused: 50%. Overtime on a Sunday with the rest on another day stays that of a working day: open question. |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the cash allowance belongs to a common job of the level. | corrected | Art. 35 (p. 34): the 'cassiere della sede centrale e delle sedi periferiche'. The job lists name a cassiere at levels 3 super and 3 (p. 18) and the cassiere/commesso di punto vendita at level 4 (p. 19). The block stays there.<br>At the levels Q, 1, 2, 4S, 5, 6 a run without the roles has a notice in place of a block. No amount changes. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadro | € 2,276.24 | 2027-01-01 |
| `1` | Livello 1 | € 2,276.24 | 2027-01-01 |
| `2` | Livello 2 | € 2,060.22 | 2027-01-01 |
| `3S` | Livello 3 Super | € 1,759.64 | 2027-01-01 |
| `3` | Livello 3 | € 1,619.42 | 2027-01-01 |
| `4S` | Livello 4 Super | € 1,510.80 | 2027-01-01 |
| `4` | Livello 4 | € 1,415.00 | 2027-01-01 |
| `5` | Livello 5 | € 1,268.27 | 2027-01-01 |
| `6` | Livello 6 | € 1,101.48 | 2027-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 53.20 |
| `1` | € 53.20 |
| `2` | € 50.61 |
| `3S` | € 47.00 |
| `3` | € 45.19 |
| `4S` | € 44.16 |
| `4` | € 43.12 |
| `5` | € 41.32 |
| `6` | € 39.51 |

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "consorzi-agrari-assocap/filcoop_health_fund_missing · contractual_funds · impact yes · resolved"
    HEALTH FUND (Art. 37, p. 37): FILCOOP SANITARIO, 186 EUR a year for each permanent worker, two thirds the employer and one third the worker, modelled as health_funds filcoop_sanitario; a worker who opted out in writing owes none.

    **Applies when:** `contractual_funds` applies.

    **Remediation:** Resolved: FILCOOP SANITARIO of art. 37, read on 2026-11-06.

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

!!! note "inps_minimum_base_exempt_category · inps_employer · impact unknown · resolved"
    D.L. 463/1983 art. 7 c. 5 keeps the operai agricoli out of the 9.50% minimum daily base, and the run applies no minimum to them. Tabella A of INPS circ. 6/2026 still lists 51.70 for the operai agricoli, 'non soggetto all'adeguamento' of art. 7 c. 1; no source found says whether it is a floor of their contribution base. A base below it may understate the contributions.

    **Applies when:** `inps_employer` applies; the run takes the engine code path.

    **Remediation:** Resolved: Tabella A gives the operai agricoli the 51.70, kept by art. 7 c. 5 from the 9.50% adjustment; circ. INPS 43/2026 recalls the legal minimums for the OTI and OTD and gives their part time 58.13 x 6/39 = 8.94. contribution/2026/agricoltura.json holds both as daily_by_category and hourly_categories. Tests: tests/mutation/ccnl_engine/contribution/minimum_base/test_rules.py.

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
    SIMPLIFICATION: Jan 2024 tranche (first of four per 12/12/2023 accord) not modeled; no per-level table found in public sources. Engine returns no result for as_of before 2025-01-01.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.wolterskluwer.it/ | tabella_retributiva | 2023-12-12 | [↗](https://www.wolterskluwer.it/) |
| https://www.kitech.it/ | tabella_retributiva | 2023-12-12 | [↗](https://www.kitech.it/) |
| https://www.flai.it/ | altro | 2023-12-12 | [↗](https://www.flai.it/) |
| https://ilccnl.it/contratto/ccnl/consorzi-agrari | altro | 2023-12-12 | [↗](https://ilccnl.it/contratto/ccnl/consorzi-agrari) |

??? note "Coverage notes"
    Salary model: split (paga base + contingenza) confirmed from ilccnl.it tables showing separate paga base, contingenza, and terzo elemento (0.00) columns.
    
    Indennita di funzione modeled as INDENNITA_DI_FUNZIONE fixed_allowance for levels Q (335.50), 1 (192.50), 2 (115.50 EUR/month). Source: kitech.
    
    Seniority: 5 biennial scatti per Art. 34 CCNL (FLAI-CGIL PDF primary source). Scatto amounts from kitech Jan 2026 table; applied from 2025-01-01 — no Jan 2025 per-level table found in public sources.
    
    Apprenticeship: Art. 16 delegates rules to Annex E, not publicly available. layer_2 = out_of_scope.
    
    Headcount: ~2,133 workers (ASSOCAP, CNEL archive 2023).
    
    PREMIO DI ANZIANITA' (art. 43, CCNL 2024-2027 PDF p. 40; CCNL 2017 PDF p. 35): three months of pay outside the TFR at the 25th year of service with the same Consorzio, apprenticeship included, for the workers in service on 22 December 1997 (c. 1); two of them when the employment ends, not by a just cause (art. 2119 c.c.), after the 21st year has begun, all three after the 25th has begun (c. 2, early_exit_months). The service of earlier employments with the same Consorzio ended by it, or with a ceased provincial Consorzio, with a gap of at most two months (cc. 3-4), is stated as EmploymentPeriod.uninterrupted_service_started_on, which also places a rehired worker in the cohort of 22 December 1997.
    
    SICKNESS (Art. 36 cc. 4-6, CCNL 2024-2027, PDF pp. 35-36, https://www.faicisl.it/attachments/article/2385/CCNL%20CONSORZI%20AGRARI%202024%20-%202027.pdf, sha256 592a52c168c4c1724cc49e7d01c1b010723c5673c5ee88ae06cf60a9074b04ea): the table of c. 4 sets the comporto (6 to 15 months) and the months at full and half pay by years of service; 'I periodi massimi di trattamento [...] si riferiscono alle assenze per una o più malattie verificatesi in un periodo di tempo pari al triplo di quello fissato per la conservazione del posto'. Modelled as sickness_rules.cumulation with a window of three times the comporto for each band. The text does not say how the comporto itself sums distinct illnesses: the engine counts it over the same window, which reaches the comporto only after three comporti of sickness in it. The apprentices' 6 months of the apprenticeship agreement and the TBC and oncological rules are not modelled.
    
    APPRENTICE INPS RATES: for a consorzio classified in the agricoltura (see the INPS CLASSIFICATION note), the CISOA of the 'imprese agricole' of INPS circ. 1/2023 (https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2023/01/Circolare_14038/Allegati/14955_Circolare-numero-1-del-04-01-2023.pdf, sha256 722fdf7ee788960fcd542555958f1ce347e3e06b202f36260af8b89f46d54201) p. 3: the CISOA covers 'i lavoratori agricoli operai, impiegati, quadri e apprendisti professionalizzanti dipendenti da imprese agricole con contratto di lavoro a tempo indeterminato' (circ. 77/2017) and, from 1 January 2022, the first- and third-level apprentices; the employer pays a contribution 'pari all’1,50% dell’imponibile contributivo' on their pay too (pp. 3 and 5). The operai OTI rate of the agricoltura holds it: 'CIS operai agricoli 1,5000' within the 'Totale a carico azienda 33,9530' of allegato 1 to INPS circ. 43/2026 (https://www.fiscoetasse.com/files/21591/circolare-n43-del-07-04-2026-allegato1.pdf, sha256 39a526358cec2ec2bd75e468c07a5cd72dc2bade525aeb80ee4e605ba4f16194, p. 1). An apprentice of such a consorzio owes the agricultural apprentice rates, employer 13.11%: 10% of L. 296/2006 art. 1 c. 773 (INPS circ. 108/2018 p. 11; 1.5% and 3% in the first two years up to nine employees), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978) and CISOA 1.50%; worker 5.84%. The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (circ. 116/2013 p. 2; maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 1/2023 p. 3) not used by this CCNL.
    
    INPS CLASSIFICATION: INPS classifies an employer by the activity it carries out, not by the CCNL it applies: the ATECO table 'lascia impregiudicato il potere dell’Istituto di inquadrare i datori di lavoro in uno dei settori normativamente previsti in funzione dell’attività svolta' (INPS Manuale di classificazione dei datori di lavoro, May 2021 (https://www.inps.it/content/dam/inps-site/pdf/allegati/3212KEY-manuale_di_classificazione_dei_datori_di_lavoro_maggio_2021.pdf, sha256 ad8704fbb47ccf22b7f3728a2537351294a12b2aa031a7bb2cce88121d884678), PDF p. 3). The manual has no rule for the consorzi agrari as a category, and its rule for the cooperatives of L. 240/1984 (PDF p. 38) is a different regime. The bundle reads the agricoltura (operaio OTI 25.453% employer with the CISOA 1.50%, apprentice 13.11% with it); the employer's actual classification governs: a consorzio classified in another sector owes no CISOA and other rates, which no source found names, so the bundle lists no other sector.
    

## Raw data

The contract file this page is generated from: [`agreement/consorzi-agrari-assocap.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/consorzi-agrari-assocap.json).

## Usage example

```python
--8<-- "docs/examples/agreement/consorzi-agrari-assocap/example.py"
```
