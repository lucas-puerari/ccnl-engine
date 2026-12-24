# CCNL Consorzi di Bonifica (SNEBI-FLAI-FAI-FILBI)

| | |
|---|---|
| **CNEL code** | `A131` |
| **Sector** | Agricoltura |
| **Family** | `bonifica-forestazione` |
| **Tax sector** | `enti-pubblici-economici` |
| **Last renewal** | 2025-05-21 |
| **Workers (est.)** | ~4k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - SNEBI
    - FLAI-CGIL
    - FAI-CISL
    - FILBI-UIL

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
| **Rule provenance** | 61 verified / 9 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-05-21 |
| **Last review** | 2026-12-16 |
| **Latest salary tranche** | 2026-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-31 | claude-opus-5-5 (ai) | The sick pay and the comporto of the CCNL (work_rules.sickness_rules), read on the signed text. | corrected | Art. 98 (pp. 92-93): the whole pay for the first ten months of absence and half of it for the next five, as an integration of the INPS indemnity. The file kept the INPS indemnity alone (0/0) from a secondary summary: corrected to 100% for days 1-300 and 50% to day 450, the comporto paid. The continuation of an illness within three months of the end of the last is not modelled (note). |
| 2026-11-01 | claude-opus-5-5 (ai) | The indennità di funzione of the quadri, Art. 78 (p. 83). | corrected | Art. 78 (p. 83): 140.00 for 14 months to the quadri; p. 11: the Area Quadri is the parametri 162, 164, 185, 187: levels[AQ*].fixed_allowances[IND_FUNZIONE_QUADRI]. Found by a delegated search, checked again on the PDF text. |
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 45 values found verbatim on the cited pages and marked verified; 4 left as they were (derived or not on a text page). |
| 2026-11-08 | claude-opus-5-5 (ai) | Allegato A (PDF pp. 157, 159) and Allegato Q (p. 230) of the text of 21 May 2025, text layer. | corrected | Added the table of the staff in service on 15 July 2000 as base_salary_by_cohort.<br>Corrected the post-2000 base salaries that differed by a cent from the printed table: D115 2026-01-01 1764.29->1764.28; D116 2026-01-01 1779.62->1779.63; C127 2026-01-01 1948.38->1948.39; A157 2026-01-01 2408.65->2408.64; AQ164 2026-01-01 2516.04->2516.03 |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 72 scatti table of the CCNL 2023-2026 (PDF p. 72), against the research of a separate model session. | corrected | The sub-level mapping was inverted: ex 4ª f.f. has the lower scatto (44.44, 47.73), ex 5ª f.f. the higher (47.92, 50.05). |
| 2026-11-15 | claude-opus-5-5 (ai) | Sick pay and comporto against the research of a separate model session; quotes checked on the source. | corrected | Replaced the per-episode tiers with the chain of art. 98 reset after three months, 10 months in full and 5 at half pay. |
| 2026-11-15 | claude-opus-5-5 (ai) | Amounts of the later seniority increments of art. 72, from the research of a separate model session. | confirmed | Art. 72 gives each of the ten increments the unit amount of its comma 4 or 5: the tiers already pay it. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-29 | claude-opus-5-5 (ai) | Hourly base, overtime, night and shift supplements: each quote checked against the text of the signed CCNL of 21/05/2025 (pdftotext of the file at the sha256 below). | confirmed | Art. 80 (p. 84): overtime 25% day, 50% holiday or night, 75% holiday night, on 'il valore orario della retribuzione mensile' = monthly pay over the monthly ordinary hours (38 x 52 / 12 = 164.67, the bundle divisor); art. 65: the retribuzione mensile is minimo and scatti.<br>Art. 82 (p. 86): ordinary night work 15% for at least 20 nights a month (role notturno_abituale), else 10%.<br>Art. 83 (p. 86): shifts within the normal hours 10% holiday or Sunday by day (role turnista), 15% weekday night, 20% holiday or Sunday night.<br>Not modelled: the seasonal avventizi supplements of art. 137 (the engine has no seasonal contract type) and the trasferte of Allegato B (limitation allegato_b_trasferte). |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: accrual_fraction_silent. | corrected | A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule). |
| 2026-12-05 | claude-opus-5-5 (ai) | Readings the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_inps_rates_unsourced. | corrected | The apprentice rates are sourced: employer 10% (L. 296/2006 art. 1 c. 773; INPS circ. 108/2018 p. 11), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978), CISOA 1.50% (circ. 1/2023 p. 3), the general apprentice regime applying to the agricultural contribution too (circ. 116/2013 p. 2). The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 43/2026 p. 3) not used by this CCNL. |
| 2026-12-10 | claude-opus-5-5 (ai) | The INPS sector of the employers of the CCNL and the CISOA of its operai and apprentices, against the INPS classification manual of May 2021, circ. 1/2023, circ. 104/2023 and allegato 1 to circ. 43/2026. | corrected | Deviation recorded, not modelled: circ. 104/2023 classifies the consorzi di bonifica CSC 20201 (enti pubblici economici) with FIS and CIGS 0.90% and no CISOA (pp. 3, 6-8); no sector file holds that set, so tax_sector agricoltura stays with the CISOA 1.50% in the operaio and apprentice rates. Gap above 15 employees: employer 3.98 points, worker 0.92, computed in the INPS CLASSIFICATION note.<br>Corrected: the apprentice note says what the engine charges and what the circular requires instead of the self-contradictory text. |
| 2026-12-10 | gpt-6-sol (ai) | FPLD INPS classification, contribution tiers and sickness coverage against INPS circular 104/2023, pp. 5-8 | corrected | Switched FPLD employees from agricultural to economic-public-entity contributions; CUAF charged unless exemption is demonstrable; CPDEL and CA 1D remain out of scope. |
| 2026-12-16 | claude-opus-5-5 (ai) | The notice of art. 115, its halving on resignation (art. 109) and the norma transitoria, against the coordinated CCNL 2023-2026. | confirmed | Art. 115 (PDF pp. 106-107): the three ladders by area and function; norma transitoria of two further months for 10 to 20 years of service on 31 July 1994.<br>Art. 109 (PDF p. 104): 'rispettando i termini di preavviso di cui al successivo art. 115, ridotti a metà'. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `AQ187` | AQ187 — quadro | € 2,868.89 | 2026-01-01 |
| `AQ185` | AQ185 — quadro | € 2,838.21 | 2026-01-01 |
| `A184` | A184 | € 2,822.87 | 2026-01-01 |
| `A170` | A170 | € 2,608.08 | 2026-01-01 |
| `AQ164` | AQ164 — quadro | € 2,516.03 | 2026-01-01 |
| `AQ162` | AQ162 — quadro | € 2,485.35 | 2026-01-01 |
| `A160` | A160 | € 2,454.67 | 2026-01-01 |
| `A159` | A159 | € 2,439.32 | 2026-01-01 |
| `A157` | A157 | € 2,408.64 | 2026-01-01 |
| `A135` | A135 | € 2,071.13 | 2026-01-01 |
| `A134` | A134 | € 2,055.79 | 2026-01-01 |
| `B132_ex51` | B132 — ex cat. 5ª f.f. 1° livello (scatto 50.05) | € 2,025.10 | 2026-01-01 |
| `B132` | B132 — ex cat. 4ª f.f. 1° livello (scatto 47.73) | € 2,025.10 | 2026-01-01 |
| `B128_ex52` | B128 — ex cat. 5ª f.f. 2° livello (scatto 47.92) | € 1,963.73 | 2026-01-01 |
| `B128` | B128 — ex cat. 4ª f.f. 2° livello (scatto 44.44) | € 1,963.73 | 2026-01-01 |
| `C127` | C127 | € 1,948.39 | 2026-01-01 |
| `C122` | C122 | € 1,871.68 | 2026-01-01 |
| `C118` | C118 | € 1,810.32 | 2026-01-01 |
| `D117` | D117 | € 1,794.97 | 2026-01-01 |
| `D116` | D116 | € 1,779.63 | 2026-01-01 |
| `D115` | D115 | € 1,764.28 | 2026-01-01 |
| `D112` | D112 | € 1,718.28 | 2026-01-01 |
| `D107` | D107 | € 1,641.56 | 2026-01-01 |
| `D104` | D104 | € 1,595.53 | 2026-01-01 |
| `D100` | D100 | € 1,534.16 | 2026-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 10 increments

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "consorzi-di-bonifica-snebi/higher_tier_scatto_amounts · seniority · impact unknown · resolved"
    Seniority: 10 increments, 6 biennial, 1 after twelve years and 3 quadriennial. Art. 72 (PDF p. 80, https://www.faicisl.it/attachments/article/2356/FAI%20CISL%20-%20CCNL%20BONIFICA%202023%20-%202026.pdf, sha256 8f09770620642bc2d3179029ddacf84f7f5530831c5d5d5d6f854f2fb955c83a): 'L'importo di ciascun aumento periodico è determinato in cifra fissa, di ammontare pari, per ciascuna fascia funzionale e per ciascun livello, a quello indicato al precedente 4° comma', so every tier pays the same unit amount.

    **Applies when:** `seniority` applies.

    **Remediation:** Resolved: art. 72 read on 2026-11-15, one unit amount for every increment.

!!! note "consorzi-di-bonifica-snebi/quadri_function_allowance · base_salary · impact unknown · resolved"
    AQ-category levels (AQ162, AQ164, AQ185, AQ187) are quadri. An indennita di funzione may apply per standard quadri CCNL practice, but the amount could not be confirmed from available public sources; not modeled.

    **Applies when:** `base_salary` applies; level in AQ162, AQ164, AQ185, AQ187.

    **Remediation:** Resolved: the AQ levels carry IND_FUNZIONE_QUADRI, 140.00 for 14 months (Art. 78, p. 83 of the FLAI-CGIL text).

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

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.redigo.info/2026/03/06/ccnl-consorzi-di-bonifica-le-tabelle-retributive-aggiornate/ | tabella_retributiva | 2025-05-21 | [↗](https://www.redigo.info/2026/03/06/ccnl-consorzi-di-bonifica-le-tabelle-retributive-aggiornate/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=286 | tabella_retributiva | 2025-05-21 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=286) |
| https://ilccnl.it/contratto/ccnl/consorzi-di-bonifica | altro | 2025-05-21 | [↗](https://ilccnl.it/contratto/ccnl/consorzi-di-bonifica) |

??? note "Coverage notes"
    Salary model: split (paga base + contingenza) per ilccnl.it, contingenza frozen at EUR 0.00, terzo elemento 0.00 (confirmed via ilccnl.it for D100, D104, D107). base_salary is the full minimo tabellare. Note: ilccnl.it tabelle show the pre-2000 cohort (e.g. D100 Jan2026=1513.09); post-2000 values (D100 Jan2026=1534.16) are sourced from redigo.info and kitech=286.
    
    Cohort: two salary tables — 'in servizio al 15-07-2000' (pre-2000) and 'in servizio dal 15-07-2000' (post-2000). This file models the post-2000 table. kitech.it CodiceCateg=286 title confirms post-2000 identity; redigo.info column 2 matches (D100 Jan2026=1534.16). Pre-2000 table is ~1.4% lower.
    
    Hourly divisor 164.67 h/month from ilccnl.it (single source). Consistent with 38h/week: 52x38/12=164.67. Daily divisor: 26.
    
    Additional months: 14 — tredicesima (dicembre) + quattordicesima (giugno). Source: ilccnl.it ('quattordici mensilitA').
    
    Tranches: 2025-07-01 (+3%) and 2026-01-01 (+2.2%). Both sourced from redigo.info primary table. No pre-July-2025 salary is modeled; engine returns no result for as_of before 2025-07-01.
    
    DUAL COHORT (Allegato A, PDF pp. 157 and 159; Allegato Q p. 230): the 'dipendenti in servizio al 15 luglio 2000' are paid a lower table than those 'assunti a decorrere dal 15/7/2000'; modelled as Level.base_salary_by_cohort, chosen by the hire date (EmploymentPeriod.started_on, else the start of the stated seniority). Tables from 1 July 2025.
    
    B128 and B132 each hold two ex-classification sub-levels with the same base salary and different scatti (art. 72, CCNL 2023-2026 PDF p. 72: '4^ f.f. 1° liv. Euro 47,73 2° liv. Euro 44,44 ... 5^ f.f. 1° liv. Euro 50,05 2° liv. Euro 47,92'): B128 (ex 4ª f.f. 2° liv.) 44.44, B128_ex52 (ex 5ª f.f. 2° liv.) 47.92, B132 (ex 4ª f.f. 1° liv.) 47.73, B132_ex51 (ex 5ª f.f. 1° liv.) 50.05; the caller picks the code of the worker's former class. Source https://www.flai.it/wp-content/uploads/2018/11/CCNL_Bonifica_2026.pdf sha256 558ceea951e7e87041ca50e1cb173ec12a5dcf8cee7a267d7fe79800d2c2e097.
    
    layer_2 out_of_scope: no apprenticeship data found in available public sources. Full CCNL PDF required.
    
    SICKNESS (Art. 98, CCNL 2023-2026, PDF pp. 93-94): 'l'intera retribuzione per i primi dieci mesi di assenza e la metà di essa per i successivi cinque mesi'; 'Qualora entro tre mesi dalla fine di un periodo di malattia se ne verifichi un'altra, l'assenza relativa a quest'ultima malattia viene considerata come prosieguo della prima a tutti gli effetti.' Modelled as sickness_rules.cumulation over the chain; the 12 further unpaid months on request and the 70 days of the apprenticeship form are not modelled. Source: https://www.faicisl.it/attachments/article/2356/FAI%20CISL%20-%20CCNL%20BONIFICA%202023%20-%202026.pdf, sha256 8f09770620642bc2d3179029ddacf84f7f5530831c5d5d5d6f854f2fb955c83a.
    
    HOLIDAY WORK OUTSIDE SHIFTS: art. 80 refers the work on the statutory holidays to L. 90/1954 and sets no premium of its own; the shift premiums of art. 83 (role turnista) and the overtime on holidays are modelled.
    
    TERMINATION NOTICE: art. 115 by area, function and service, halved on resignation; the norma transitoria by the hire cohort of 31 July 1974 to 30 July 1984. The cohort assumes a continuous service from the hire: a worker with credited or interrupted service has the transitional months only if the hire date falls in the cohort. The extension is for a dismissal under art. 107 l); one under art. 107 e) (dispensa nell'interesse del servizio) takes it too in the model, a reading in favour of the worker.
    
    APPRENTICE INPS RATES: the enti pubblici economici sector uses FPLD apprenticeship IVS (10% employer, 5.84% worker, reduced employer IVS in the first two years for employers up to nine), NASpI 1.31% plus 0.30%, FIS at every size and CIGS over fifteen employees. INPS circular 104/2023 p. 6 explicitly includes apprentices of every type in FIS; there is no agricultural CISOA.
    
    INPS CLASSIFICATION: INPS circular 104/2023 (https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2023/12/Circolare_14369/Allegati/14523_Circolare-numero-104-del-14-12-2023.pdf, sha256 2a106520a08b9b2b4f2a4c27d8777f460c09f2a6bc515c72269a0b466afa7cd7), pp. 6-8: CSC 20201, CA 0V/0J, UniEmens. The FPLD sector charges NASpI, TFR guarantee, maternity, sickness (operai only), FIS and CIGS above fifteen, without CISOA or CIGO. CUAF 0.68% is charged by default: the p. 5 exemption requires a family treatment at least equal to ANF, and no existing employer fact represents that condition. CPDEL pension enrolment and consortia with CA 1D (fully public capital and industrial activity, exempt from CIGS under p. 7) are outside the model.
    
    Fraction of a month of the extra-month ratei: Art. 76 of the CCNL of 21 May 2025 gives a worker hired or leaving in the year 'tanti dodicesimi [...] quanti sono i mesi di servizio prestati e da prestarsi', without saying when a fraction of a month counts (art. 120, a 15-day rule, concerns the TFR to May 1982 only; the avventizi are paid the months as a percentage, art. 133). The engine default (at least 15 days) applies with a missing source, so a run with a partial month is not payable. A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).
    

## Raw data

The contract file this page is generated from: [`agreement/consorzi-di-bonifica-snebi.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/consorzi-di-bonifica-snebi.json).

## Usage example

```python
--8<-- "docs/examples/agreement/consorzi-di-bonifica-snebi/example.py"
```
