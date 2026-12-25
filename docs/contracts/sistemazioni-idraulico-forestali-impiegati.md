# CCNL Sistemazioni Idraulico-Forestali e Idraulico-Agraria (Impiegati)

| | |
|---|---|
| **CNEL code** | `A181` |
| **Sector** | sistemazioni idraulico-forestali e idraulico-agrarie — impiegati |
| **Family** | `bonifica-forestazione` |
| **Tax sector** | `agricoltura` |
| **Last renewal** | 2025-12-04 |
| **Workers (est.)** | ~430 (impiegati subset) |
| **Ruleset version** | `2026.1` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - AGCI-Agrital
    - Confcooperative-Fedagripesca
    - Confcooperative-Lavoro-e-Servizi
    - Federforeste
    - Legacoop-Agroalimentare
    - FAI-CISL
    - FLAI-CGIL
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
| **Limits of this contract** | termination_notice |

4 documented simplification(s) and 1 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 33 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-12-04 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | corrected | Art. 14 - Mensilità aggiuntive (13ª e 14ª) (p. 43): "dette mensilità aggiuntive sono frazionabili in dodicesimi nell’ipotesi di inizio o di cessazione del rapporto nel corso dell’anno. [...] La frazione di mese superiore a 15 giorni viene considerata come un mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days). |
| 2026-11-01 | claude-opus-5-5 (ai) | Minimum pay of the impiegati forestali from 1 January 2026, 2027 and 2028 against the tables of the signed 2025 renewal (Allegati B, C, C1, scanned pages read as images). AI review only. | corrected | The 2026-2028 minimums now cite the TOTALE NAZIONALE CONGLOBATO of the signed tables (pp. 29-31) instead of a secondary site and the Art. 35 parameters.<br>The signed tables disagree on level 4 in 2026: p. 29 prints 1.618,07, p. 30 carries 1.617,94 as the pay of 1 January 2027 before the 39,54 increase that reaches 1.657,48. The 2026 table of p. 29 is used for 2026; the 2027 and 2028 totals are those printed. |
| 2026-11-05 | claude-opus-5-5 (ai) | The seniority increments of the apprentices, Art. 7 - Apprendistato, Inquadramento e retribuzione (PDF p. 33), found by a separate research session and checked again on the page. | corrected | The apprentice has the treatment of the permanent staff: seniority_increments.apprentice_level_amount. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the source. | corrected | Added the comporto window of art. 44 (12 months within the last 24); the pay bands summed over 12 months stay outside the model. |
| 2026-11-15 | claude-opus-5-5 (ai) | Rules of the 2021 text against the OCR of the renewal signed on 4 December 2025, from the research of a separate model session. | corrected | IND_FUNZIONE is 103.00 until 31 July 2026 and 120.00 from 1 August 2026 (art. 36 point 2, PDF p. 17), not from 1 January 2026.<br>The renewal does not reproduce arts. 7, 35 and 41: their 2021 text stays in force. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: travel.<br>Left out: bands[0:night]: quote skipped; bands[1:holiday]: quote skipped; bands[2:sunday]: quote skipped; none.shift_work: skipped. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:sunday], none.shift_work.<br>Left out: travel: kind expenses_only applied by hand. |
| 2026-12-04 | claude-opus-5-5 (ai) | Additional months (art. 14) and seniority increments (art. 41) of the impiegati, on the signed text read by OCR on the page images. | confirmed | The 14 monthly payments and the twelve biennial increments of the file match arts. 14 and 41; they had no source. |
| 2026-12-05 | claude-opus-5-5 (ai) | The INPS rates of the agricultural apprentices against the INPS circulars 140/2012, 116/2013, 108/2018, 1/2023 and 43/2026. | corrected | The apprentice rates are sourced: employer 10% (L. 296/2006 art. 1 c. 773; INPS circ. 108/2018 p. 11), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978), CISOA 1.50% (circ. 1/2023 p. 3), the general apprentice regime applying to the agricultural contribution too (circ. 116/2013 p. 2). The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 43/2026 p. 3) not used by this CCNL. |
| 2026-12-10 | claude-opus-5-5 (ai) | The INPS sector of the employers of the CCNL and the CISOA of its operai and apprentices, against the INPS classification manual of May 2021, circ. 1/2023, circ. 104/2023 and allegato 1 to circ. 43/2026. | corrected | Corrected: meta.inps_sectors agricoltura and edilizia with inps_sector_default; the manual assigns sistemazione e manutenzione agraria e forestale to the agricoltura CSC 50102 (PDF p. 47) and gives CSC 11303 to the costruzione di opere idrauliche (p. 159). CSC 20102 and 41303 not offered, recorded.<br>Corrected: the apprentice note states the agricultural CISOA once, conditional on the agricultural classification. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 44 A of the CCNL 2021-2024 (PDF pp. 75-76, printed 74-75), unchanged by the renewal of 4 December 2025: sick pay and comporto of the impiegati. | corrected | The bundle paid the whole pay for 180 days to every impiegato: the CCNL pays 3, 5 or 6 months in full and as many at half pay by seniority, over the sickness of the last 12 months.<br>The comporto of 12 months in 24 is confirmed. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 35, 36 and 37 of the CCNL 2021-2024 (PDF pp. 67-71; pp. 69 and 71 read on the page image): the category of each level and the premiums. | corrected | No level named its category, so a run that did not state it left out the night, Sunday and holiday premiums and assumed the INPS rates.<br>The three supplement bands were for the impiegati only: a quadro of level I6Q was refused on that work. Art. 37 does not set the quadri apart. |
| 2026-12-23 | claude-opus-5-6 (ai) | 4 October in the list of the holidays, coordinated text of the renewal of 4 December 2025, PDF p. 39. | confirmed | 4 October searched on 23 December 2026: the coordinated text of the renewal of 4 December 2025 (PDF p. 39, sha256 2d18f9e2...) has a closed list of holidays without it. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 7 (PDF pp. 31-32) and 36 (p. 69) of the text 2021-2024, read on the images of the pages, and the same articles of the text 2025-2028 (PDF pp. 32-33 and 70), read on its text layer. | corrected | The apprentice for quadro counted the quadro as a level above the 6th: the second period paid the whole minimum of the destination. The table has a row for level 2 and the file had no track for it. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 37, PDF p. 71, and arts. 10 and 11, p. 38; renewal of 2025, p. 17 (page images); art. 39, p. 72 (text layer). | corrected | Overtime on a holiday was 50%: 60%.<br>Overtime on a Sunday was that of a working day: 60%.<br>Overtime on a holiday at night had no rate and was refused: 65%.<br>The hour held the indennità di funzione of the quadri, which art. 39 c. 3 does not list.<br>30% and 50% match. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `I6Q` | Impiegato 6° livello — Quadro (Art. 36 CCNL) | € 2,096.06 | 2028-01-01 |
| `I6` | Impiegato 6° livello | € 2,096.06 | 2028-01-01 |
| `I5` | Impiegato 5° livello | € 1,827.20 | 2028-01-01 |
| `I4` | Impiegato 4° livello | € 1,680.07 | 2028-01-01 |
| `I3` | Impiegato 3° livello | € 1,579.55 | 2028-01-01 |
| `I2` | Impiegato 2° livello | € 1,488.46 | 2028-01-01 |
| `I1` | Impiegato 1° livello | € 1,376.66 | 2028-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 12 increments

| Level | Increment (monthly) |
|---|---:|
| `I1` | € 22.21 |
| `I2` | € 23.76 |
| `I3` | € 24.79 |
| `I4` | € 26.86 |
| `I5` | € 29.44 |
| `I6` | € 33.05 |
| `I6Q` | € 33.05 |

## Apprenticeship

**apprendistato_I2_20mesi** (type: `under_classification`)  
Destination levels: `I2`

**apprendistato_I3_22mesi** (type: `under_classification`)  
Destination levels: `I3`

**apprendistato_I4_32mesi** (type: `under_classification`)  
Destination levels: `I4`

**apprendistato_I5I6_36mesi** (type: `under_classification`)  
Destination levels: `I5`, `I6`

**apprendistato_I6Q_36mesi** (type: `under_classification`)  
Destination levels: `I6Q`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "sistemazioni-idraulico-forestali-impiegati/ind_funzione_transition_date · base_salary · impact unknown · resolved"
    IND_FUNZIONE quadri (art. 36 point 2, renewal of 4 December 2025, PDF p. 17): 103.00 EUR/month, 120.00 from 1 August 2026.

    **Applies when:** `base_salary` applies; level in I6Q.

    **Remediation:** Resolved: art. 36 of the 2025 renewal dates the 120.00 from 1 August 2026, read on 2026-11-15.

!!! note "sistemazioni-idraulico-forestali-impiegati/structural_rules_from_2021_text · base_salary · impact unknown · resolved"
    Structural rules (Art. 7, 35, 41) from the 2021-2024 CCNL text: the renewal of 4 December 2025 (OCR read, PDF pp. 17-18) reproduces art. 39 (divisors 26 and 169, minimum increases) and does not amend arts. 7, 35 and 41.

    **Applies when:** `base_salary` applies.

    **Remediation:** Resolved: renewal of 4 December 2025 read on 2026-11-15; arts. 7, 35 and 41 unchanged.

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
    Serie retributiva starts 01/01/2026 (first tranche with primary-source data). Retroactive 2025 tabella not available in machine-readable form; pre-2026 amounts omitted.

!!! note ""
    Apprendistato: livelli I1 e I2 esclusi da destination_levels (engine requires at least 2 levels below minimum; I2 at order=2 cannot go 2 below). Only I3, I4, I5, I6, I6Q supported.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Tabella retributiva impiegati CCNL A181 rinnovo 04/12/2025. Tranches 01/01/2026, 01/01/2027, 01/01/2028. Conglobato. Parametri Art. 35 CCNL 2021: L1=100, L2=108, L3=115, L4=122, L5=133, L6=152. Pre-2026 amounts not modelled: table not available in machine-readable form. | tabella_retributiva | 2025-12-04 | [↗](https://www.lavoro-economia.it/?c=9) |
| CCNL previgente 2021: Art. 35 parametri impiegati, Art. 41 scatti anzianita, Art. 7 apprendistato sotto-inquadramento, Art. 36 IND_FUNZIONE quadri, Art. 52 modello conglobato div=169. Structural rules carried forward to 2025 rinnovo (2025 PDF image-only; full text unavailable). | altro | 2021-01-01 | not available |

??? note "Coverage notes"
    CCNL A181 — Sistemazioni Idraulico-Forestali (Impiegati). Split from operai contract: salary bands overlap, requiring separate files for correct engine ordering and under-classification apprenticeship. 7 livelli impiegati (I1-I6, I6Q). Conglobated model. Divisore 169, 14 mensilita.
    
    Seniority: Art. 41 CCNL 2021 — 12 scatti biennali. Amounts per level confirmed from 2021 previgente text; carried forward to 2025 rinnovo (structural rules unchanged per summary).
    
    OVERTIME/LEAVE/ABSENCE (L3): Art. 37 CCNL 2023 — straordinario 30%, notturno 50%, festivo 50%. Ferie 22 giorni (orario su 5 giorni, Art. 12). Malattia: integrazione datoriale al 100% per max 6 mesi (Art. 44). Assenza: divisore 26. Rates from 2023 CCNL PDF; 2025 rinnovo structural rules assumed unchanged (text image-only).
    
    APPRENTICE SENIORITY (Art. 7 - Apprendistato, Inquadramento e retribuzione, p. 33 of https://www.flai.it/wp-content/uploads/2023/05/CCNL-Idraulico-Forestale-2023.pdf, sha256 fb09d06825c27a3abb8081bec9e1645f17e51920559a6406323225d26b549461): 'Agli apprendisti impiegati spetta lo stesso trattamento previsto per gli impiegati a tempo indeterminato.' Reading: the apprentice matures the increments of the level, at its amounts (seniority_increments.apprentice_level_amount). Art. 41 gives the clerks a fixed increment per biennium; the renewal of 4 December 2025 does not amend arts. 7 or 41.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 44, CCNL 2021-2024, PDF p. 75, https://www.flai.it/wp-content/uploads/2023/05/CCNL-Idraulico-Forestale-2023.pdf, sha256 fb09d06825c27a3abb8081bec9e1645f17e51920559a6406323225d26b549461; not changed by the 2025 renewal): 'Nei casi di infortunio o di malattia l'impiegato ha diritto alla conservazione del posto per un periodo massimo di 12 mesi, anche per più eventi, nell'arco degli ultimi 24 mesi.' Modelled as sickness_rules.comporto_windows (365 days within 24 months).
    
    APPRENTICE INPS RATES: for an employer classified in the agricoltura (see the INPS CLASSIFICATION note), the CISOA of the 'imprese agricole' of INPS circ. 1/2023 (https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2023/01/Circolare_14038/Allegati/14955_Circolare-numero-1-del-04-01-2023.pdf, sha256 722fdf7ee788960fcd542555958f1ce347e3e06b202f36260af8b89f46d54201) p. 3: the CISOA covers 'i lavoratori agricoli operai, impiegati, quadri e apprendisti professionalizzanti dipendenti da imprese agricole con contratto di lavoro a tempo indeterminato' (circ. 77/2017) and, from 1 January 2022, the first- and third-level apprentices; the employer pays a contribution 'pari all’1,50% dell’imponibile contributivo' on their pay too (pp. 3 and 5). The operai OTI rate of the agricoltura holds it: 'CIS operai agricoli 1,5000' within the 'Totale a carico azienda 33,9530' of allegato 1 to INPS circ. 43/2026 (https://www.fiscoetasse.com/files/21591/circolare-n43-del-07-04-2026-allegato1.pdf, sha256 39a526358cec2ec2bd75e468c07a5cd72dc2bade525aeb80ee4e605ba4f16194, p. 1). An apprentice of such an employer owes the agricultural apprentice rates, employer 13.11%: 10% of L. 296/2006 art. 1 c. 773 (INPS circ. 108/2018 p. 11; 1.5% and 3% in the first two years up to nine employees), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978) and CISOA 1.50%; worker 5.84%. The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (circ. 116/2013 p. 2; maintainer decision of 2026-12-05). An employer classified in the edilizia owes the apprentice rates of that sector, without CISOA. The cooperatives of L. 240/1984 follow another regime (circ. 1/2023 p. 3) not used by this CCNL.
    
    INPS CLASSIFICATION: INPS classifies an employer by the activity it carries out, not by the CCNL it applies: the ATECO table 'lascia impregiudicato il potere dell’Istituto di inquadrare i datori di lavoro in uno dei settori normativamente previsti in funzione dell’attività svolta' (INPS Manuale di classificazione dei datori di lavoro, May 2021 (https://www.inps.it/content/dam/inps-site/pdf/allegati/3212KEY-manuale_di_classificazione_dei_datori_di_lavoro_maggio_2021.pdf, sha256 ad8704fbb47ccf22b7f3728a2537351294a12b2aa031a7bb2cce88121d884678), PDF p. 3). The manual assigns 'Le imprese singole o associate che svolgono lavori di sistemazione e manutenzione agraria e forestale e di verde pubblico e privato' to the 'settore Agricoltura, CSC 50102, trattandosi di attività connesse all’agricoltura (Messaggio n. 5850 del 12.1.1990)' (PDF p. 47); it lists the CSC 50102 and 20102 for '02.10.00 Silvicoltura e altre attività forestali' and '02.40.00 Servizi di supporto per la silvicoltura' (pp. 49-50) and the CSC 11303 (industria, edilizia) and 41303 (artigianato) for '42.91.00 Costruzione di opere idrauliche' (p. 159). meta.inps_sectors lists agricoltura and edilizia; EmployerProfile.inps_sector chooses, and without it the run reads the agricoltura, the core activity of the CCNL, with a notice that does not block it. The employer's actual classification governs; not offered: the CSC 20102 (settore 2, enti pubblici: a region or public body employing the workers directly), whose rates no sector file holds, and the CSC 41303, since the artigianato file holds the generic artisan table, not the building one.
    
    CATEGORIES: art. 35 (PDF pp. 67-69) 'Gli impiegati forestali si classificano in sei livelli' and each declaratoria opens with 'Appartengono a questo livello gli impiegati': levels I1 to I6 hold impiegati only. Art. 36 puts the quadri 'nell’ambito del predetto livello degli impiegati', the 6th: they are level I6Q, with the function allowance. Art. 37 (PDF p. 71) prints one column of premiums for all of them.
    
    APPRENTICESHIP (art. 7, PDF pp. 31-32; art. 36, p. 69): the levels below are counted on the six levels of art. 35. The quadro is of the 6th level, with an allowance, and is not a level of the count. An apprentice for level 2 is paid at level 1 for the 20 months of the table.
    

## Raw data

The contract file this page is generated from: [`agreement/sistemazioni-idraulico-forestali-impiegati.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/sistemazioni-idraulico-forestali-impiegati.json).

## Usage example

```python
--8<-- "docs/examples/agreement/sistemazioni-idraulico-forestali-impiegati/example.py"
```
