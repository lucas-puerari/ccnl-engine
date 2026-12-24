# CCNL per il personale dipendente non dirigente delle imprese di assicurazione (ANIA)

| | |
|---|---|
| **CNEL code** | `J121` |
| **Sector** | assicurazioni |
| **Family** | `assicurazioni` |
| **Tax sector** | `credito` |
| **Last renewal** | 2026-05-13 |
| **Workers (est.)** | ~45k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - ANIA
    - FIRST-CISL
    - FISAC-CGIL
    - FNA
    - SNFIA
    - UILCA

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
| **Rule provenance** | 64 verified / 9 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-05-13 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: art. 113 (p. 81) and Allegato 18 cap. 3 artt. 5, 8 and 9 (pp. 250, 253, OCR) of the CCNL of 22 February 2017. | corrected | The apprentice is classified up to two levels below, then one; the period 'è computato integralmente nella maturazione dell'anzianità e degli automatismi' (art. 8), the general CCNL applies to what the accordo does not settle (art. 9) and art. 113 counts the seniority of the scatto from the hire month: the increments of the level the apprentice is paid at. |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 24 values read identically by both readings and equal to the file. |
| 2026-11-08 | gpt-6-sol (ai) | Allegati 2/A and 2/B (tranches 1.1.2026, 1.1.2027, 1.1.2028) of the signed annex, scanned pp. 3, 5, 7, 9, transcribed cell by cell by a separate model session; art. 113 of the CCNL 2017 (CNEL 224217, p. 81). Class 1 of 2/B checked against the base salaries of the file and on the page image (L5 2027). | corrected | Added Level.class_tables for both cohorts.<br>Corrected the 2027 base salary of L5 to the printed 2391.48 (was 2391.49). |
| 2026-11-15 | claude-opus-5-5 (ai) | Sickness of artt. 44 and 46 against the research of a separate model session; quotes checked on the OCR of the source. | corrected | Replaced 360 days of one episode with the chain of art. 46 reset after four months, by seniority, with the serious-illness and hospital rules of art. 44. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: none.shift_work.<br>Left out: bands[0:holiday]: work/role/rate not applicable (personale della Disciplina Speciale, Parte prima); bands[1:sunday]: work/role/rate not applicable (personale della Disciplina Speciale, Parte prima); bands[2:rest_day]: work/role/rate not applicable (personale della Disciplina Speciale, Parte prima); bands[3:night_early]: quote quote_not_in_file; travel: kind delegated applied by hand. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:holiday], bands[1:sunday], bands[2:rest_day], none.night_work.<br>Left out: travel: kind delegated applied by hand; none.shift_work: skipped. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: accrual_fraction_silent. | corrected | A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule). |
| 2026-12-05 | claude-opus-5-5 (ai) | The indennità economica of the funzionari against the signed tables of 13.5.2026. | corrected | The indennità of the funzionari was an outside-input limitation; 33 allowances now carry it. |
| 2026-12-06 | claude-opus-5-5 (ai) | The INPS rates of credito and assicurazioni item by item against the statutes, the INPS table of 2012 and the INPS circulars 140/2012 and 70/2023 and msg. 59/2001. | confirmed | INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.30% of D.I. 78459/2014, dirigenti excluded (parameters.solidarity_fund). |
| 2026-12-06 | claude-opus-5-5 (ai) | The sickness limits of artt. 44 and 46 of the ipotesi di intesa of 13 May 2026 (scanned pages viewed) and art. 6 of the apprenticeship rules of the testo coordinato of 2017. | corrected | The chain summed every day past the 40 months, the excluded hospital days lost the full pay, the life-saving therapy months and the stays over 7 days of the serious illnesses were not applied and the apprentices kept the comporto of art. 44.<br>SICKNESS LIMITS (art. 44 and art. 46 of the ipotesi di intesa of 13 May 2026, PDF pp. 7-8 (scanned), https://www.fisac-cgil.it/wp-content/uploads/CCNL-ANIA_compressed.pdf, sha256 b93a0549d28901da9a9c4d5d50b5a76e659cdead9e8d89313fa240b194f202ae; art. 6 of the apprenticeship rules, testo coordinato of 15 December 2017, PDF pp. 312-313, https://www.firstcisl.it/wp-content/uploads/2017/12/2017-12-15-ANIA-ccnl-testo-coordinato.pdf, sha256 8ece938521408684e42e603a94c334b9e9d2c62e0517cc7eef18e5fc6e9cf5be): the chain counts the absences of the '40 mesi precedenti ciascun giorno di assenza', 1200 days by the nota a verbale 'ciascun mese equivale a 30 giorni' (band window_days); the full pay follows the comporto ('Per l'intera durata dei periodi suindicati sarà corrisposto un importo pari all'intera retribuzione'), so the hospital days the comporto leaves out are paid in full too (chain_limits.pay_over_comporto). From 13 May 2026 (art. 173, PDF p. 17: 'decorre dal 13 maggio 2026'), for the serious illnesses of comma 2 (SicknessEpisode.serious_illness): 'In caso di svolgimento di terapie c.d. salvavita i predetti periodi già aumentati, si incrementano ulteriormente di due mesi', 60 days more of comporto and full pay for an episode of serious_illness_kind 'certified_related_life_saving_therapy', which implies the serious illness; and 'sono escluse dal computo dei periodi di cui ai commi 1 e 2 le assenze dovute a ricoveri di durata superiore a 7 giorni continuativi (compreso il day hospital) e sino ad un massimo di 150 giorni complessivi'. The caller lists the day hospital days among the hospital_stays. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the 150 days add to the 120 of the stays over 15 days of every illness, since comma 5 excludes from the periods of commi 1 and 2 and does not replace comma 4, which excludes from those of comma 1; each day is left out once, at most 270 days of stays over 15 days. Apprentices (art. 6): 'l'impresa conserva il posto per un periodo complessivo di assenza a tali titoli pari a sei mesi per i rapporti di apprendistato di tre anni, a quattro mesi per quelli di due anni e a due mesi per quelli di un anno' (180, 120, 60 days by Apprentice.programme_months); maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): a programme longer than two years takes 6 months, longer than one year 4, an unstated length 6. The ANIA recommendation to apply art. 44 to the seriously ill apprentices is not binding: their comporto stays that of art. 6. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 68-69 and 132 notice, CCNL ANIA 2017 (CNEL 224217), PDF pp. 49 and 87; 2022 renewal OCR checked for changes. | confirmed | 6 or 9 months (7 or 10 for Funzionari) by 25 years of service for every dismissal but just cause; one month for a resignation; the 2022 renewal leaves them unchanged. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: arts. 103 to 107, PDF p. 78 (page image); art. 109, p. 79, art. 122, p. 84, and the 14 months (text layer); renewal of 2026 (OCR). | corrected | The hour was a fourteenth of the yearly pay: art. 104 c. 2 takes a twelfth.<br>Level 7 (Funzionari) was paid every hour of overtime: the rules stop at the 6th level.<br>On the rest day the hour was paid too: art. 106 gives 30% and the rest on another day.<br>Overtime on a Sunday was that of a working day: 30%.<br>Overtime on a holiday at night had no rate and was refused: 45%.<br>25%, 45% and 30% match.<br>Not modelled: the banca ore of the first 50 hours of the year (art. 109), a notice. |
| 2026-12-24 | claude-opus-5-6 (ai) | Who sits on the 6th level, art. 92, read on the page images of the text of 2017 (PDF pp. 104-106). | corrected | The level was reserved to the category quadro: a clerk of the Area professionale B, posizione organizzativa 3, was refused or paid as a quadro. It now admits both.<br>The 74.09 asked for the role 'quadro_6' beside the category: a quadro stated by the category alone was not paid it. The role 'quadro_6' is replaced by the category.<br>OPEN: the nota a verbale of art. 109 (PDF p. 128) extends the overtime rules to the impiegati of the Area professionale B, posizione organizzativa 3. The text does not say here whether the quadri of the 6th level have them: the bundle pays both, as before. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 104, 105 and 106, p. 78: the hour of the ordinary work on a holiday, a Sunday and a rest day. | corrected | The ordinary hours of a holiday, a Sunday and a rest day were on a month over 160: arts. 105 and 106 name the hour of art. 104, a twelfth of the yearly pay over 160. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `L7` | 7° livello — Funzionario | € 3,112.27 | 2028-01-01 |
| `L6` | 6° livello — Quadro; Area professionale B, posizione organizzativa 3 | € 2,629.37 | 2028-01-01 |
| `L5` | 5° livello — Impiegato | € 2,463.96 | 2028-01-01 |
| `L4` | 4° livello — Impiegato | € 2,324.66 | 2028-01-01 |
| `L3` | 3° livello — Impiegato | € 2,130.75 | 2028-01-01 |
| `L2` | 2° livello — Impiegato | € 1,946.58 | 2028-01-01 |
| `L1` | 1° livello — Impiegato | € 1,846.38 | 2028-01-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 11 increments

| Level | Increment (monthly) |
|---|---:|
| `L7` | € 102.08 |
| `L6` | € 81.77 |
| `L5` | € 76.63 |
| `L4` | € 72.30 |
| `L3` | € 66.27 |
| `L2` | € 60.54 |
| `L1` | € 57.42 |

## Apprenticeship

**area_c_l3** (type: `under_classification`)  
Destination levels: `L3`  
under-level: `1`

**area_b_l4** (type: `under_classification`)  
Destination levels: `L4`  
under-level: `1`

**area_b_l5** (type: `under_classification`)  
Destination levels: `L5`  
under-level: `1`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "assicurazioni-ania/inps_credit_rate_unverified · inps_employer · impact unknown · resolved"
    INPS employer_rate 26.76% flat from kitech.it (Credito e Assicurazioni 2026); reuses 2026-credito.json. Verify against the annual INPS circular.

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved as a duplicate of assicurazioni-ania/inps_sector_rates_unsourced (review of 2026-10-30), itself closed on 2026-12-06 by maintainer decision: both say the credito employer rate is not confirmed by a 2026 INPS source. contribution/2026/credito.json now takes 26.76 from the INPS 2012 table and keeps the Fondo di solidarietà out of the totals, in parameters.solidarity_fund.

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
| https://www.first-cisl.it/ | tabella_retributiva | 2026-05-13 | [↗](https://www.first-cisl.it/) |
| https://www.contratticcnl.it/ | altro | — | [↗](https://www.contratticcnl.it/) |

??? note "Coverage notes"
    First tranche decorrenza 01/01/2026 is retroactive; CCNL signed 13/05/2026. Arretrati January–July 2026 paid in July 2026 (Allegato 7). Period start is 2026-01-01 in the engine.
    
    Additional months = 14 (tredicesima + quattordicesima). Monthly amounts are 1/14 of annual retribuzione. Source: Allegato 2/B header, FirstCISL PDF rinnovo 13/05/2026.
    
    Seniority: cl 1 = anni 1-4 (48 months, quadriennale); cl 2 onward = 3 years each (36 months, triennale). Source: Art. 113 CCNL + Allegato 2/B class table.
    
    L7 maximum seniority class is CL08 (anni 23-25); L1-L6 reach CL12 (oltre 34 anni). maximum_count_by_level overrides L7 to 7 advances.
    
    Hourly divisor 160 (37h/week). Source: ilccnl.it, confirmed from Art. orario di lavoro CCNL ANIA.
    
    Seniority increment amounts vary across tranches (e.g. L4: 67.51 → 70.17 → 72.30). Represented exactly via TimeSeries in amount_by_level.
    
    Indennità profilo J) 4° livello (Allegato 2/E) — modelled as fixed_allowance IND_PROFILO_J on L4 with role 'profilo_j'. Amounts: €57.26/mese dal 01/01/2026, €59.51 dal 01/01/2027, €61.32 dal 01/01/2028. Set Employment.roles=profilo_j to include it (review of 2026-10-30).
    
    Indennità economica 6° livello quadro (Allegato 2/F): fixed_allowance IND_QUADRO_6 on L6, 74.09 a month from 1 January 2026, for a worker stated as quadro (Employment.category, or the role quadro). The impiegati of the Area professionale B, posizione organizzativa 3, are on the same pay level and have none: state the category.
    
    SOLIDARITY FUND: Fondo di solidarietà del settore assicurativo (accord ANIA of 20 May 2013, D.I. 78459 of 17 January 2014): ordinary contribution 0.30% of the INPS taxable pay of permanent workers, 0.20% employer and 0.10% worker, dirigenti excluded (INPS circ. 56/2015 p. 11); collected by INPS in the overall rate.
    
    CLASS TABLES (art. 113; Allegati 2/A and 2/B of the renewal 2026, signed annex pp. 3, 5, 7, 9): the salary of the personale amministrativo is the cell of its level and seniority class, in Allegato 2/A for the staff in service on 18 December 1999 and 2/B for the later hires (Level.class_tables, by the hire date and the months of service); the increments of parameters.seniority_increments are then not paid. Classes of 2/A: two years each up to cl 6, three after, cl 13 'oltre'; of 2/B: four years, then three, cl 12 'oltre'. The art. 113 rule that counts the service from the first of the month of hire (hired by the 15th) or of the next month is read off SeniorityFact.months.
    
    SICKNESS (Artt. 44 and 46, ipotesi di intesa 13 maggio 2026, PDF pp. 7-8 (scanned), https://www.fisac-cgil.it/wp-content/uploads/CCNL-ANIA_compressed.pdf, sha256 b93a0549d28901da9a9c4d5d50b5a76e659cdead9e8d89313fa240b194f202ae): comporto of 12 months up to 10 years of seniority and 18 above, 'Per l'intera durata dei periodi suindicati sarà corrisposto un importo pari all'intera retribuzione'; the absences 'si sommano a meno che, tra una assenza ed un'altra, non intercorra un intervallo di almeno quattro mesi', over the 40 months before each day. Modelled as sickness_rules.cumulation: a chain reset after 120 days of work with the comporto over the chain, 360/540 days in full, 450/720 for a serious illness, hospital stays over 15 days left out up to 120.
    
    Indennità economica funzionari (Allegati 2/C and 2/D, tables signed with the accordo of 13.5.2026, from 1.1.2026, 1.1.2027 and 1.1.2028): IND_FUNZ_* allowances on L7 by role (funzionario_senior, funzionario_business, funzionario_ex_f2 for the assegno ad personam), by class of years as funzionario (Employment.level_started_on) and by Allegato (role assunto_ante_18_12_1999 for 2/C).
    
    Salary tables: FirstCISL Gruppo Unipol, Allegato 2/B — Tabella omnicomprensiva post-1999, decorrenza 01/01/2026, 01/01/2027, 01/01/2028.
    
    Apprenticeship: Art. 5, Allegato 18 (Accordo apprendistato professionalizzante), CCNL testo 2017/2018, confirmed applicable post-rinnovo 2026.
    
    Class cadence: Art. 113 CCNL + column 'Anni serv.' Allegato 2/B.
    
    INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.30% of D.I. 78459/2014, dirigenti excluded (parameters.solidarity_fund).
    
    SICKNESS LIMITS (art. 44 and art. 46 of the ipotesi di intesa of 13 May 2026, PDF pp. 7-8 (scanned), https://www.fisac-cgil.it/wp-content/uploads/CCNL-ANIA_compressed.pdf, sha256 b93a0549d28901da9a9c4d5d50b5a76e659cdead9e8d89313fa240b194f202ae; art. 6 of the apprenticeship rules, testo coordinato of 15 December 2017, PDF pp. 312-313, https://www.firstcisl.it/wp-content/uploads/2017/12/2017-12-15-ANIA-ccnl-testo-coordinato.pdf, sha256 8ece938521408684e42e603a94c334b9e9d2c62e0517cc7eef18e5fc6e9cf5be): the chain counts the absences of the '40 mesi precedenti ciascun giorno di assenza', 1200 days by the nota a verbale 'ciascun mese equivale a 30 giorni' (band window_days); the full pay follows the comporto ('Per l'intera durata dei periodi suindicati sarà corrisposto un importo pari all'intera retribuzione'), so the hospital days the comporto leaves out are paid in full too (chain_limits.pay_over_comporto). From 13 May 2026 (art. 173, PDF p. 17: 'decorre dal 13 maggio 2026'), for the serious illnesses of comma 2 (SicknessEpisode.serious_illness): 'In caso di svolgimento di terapie c.d. salvavita i predetti periodi già aumentati, si incrementano ulteriormente di due mesi', 60 days more of comporto and full pay for an episode of serious_illness_kind 'certified_related_life_saving_therapy', which implies the serious illness; and 'sono escluse dal computo dei periodi di cui ai commi 1 e 2 le assenze dovute a ricoveri di durata superiore a 7 giorni continuativi (compreso il day hospital) e sino ad un massimo di 150 giorni complessivi'. The caller lists the day hospital days among the hospital_stays. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the 150 days add to the 120 of the stays over 15 days of every illness, since comma 5 excludes from the periods of commi 1 and 2 and does not replace comma 4, which excludes from those of comma 1; each day is left out once, at most 270 days of stays over 15 days. Apprentices (art. 6): 'l'impresa conserva il posto per un periodo complessivo di assenza a tali titoli pari a sei mesi per i rapporti di apprendistato di tre anni, a quattro mesi per quelli di due anni e a due mesi per quelli di un anno' (180, 120, 60 days by Apprentice.programme_months); maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): a programme longer than two years takes 6 months, longer than one year 4, an unstated length 6. The ANIA recommendation to apply art. 44 to the seriously ill apprentices is not binding: their comporto stays that of art. 6.
    
    Fraction of a month of the extra-month ratei: Arts. 112, 148 and 167 of the testo coordinato of 22 February 2017 give the two additional months 'in proporzione al periodo di servizio prestato' to a worker hired or leaving in the year, without saying when a fraction of a month counts; the renewals of 2022 and 2026 do not amend them (Allegato 13, a 15-day rule, concerns the pension fund only). The engine default (at least 15 days) applies with a missing source, so a run with a partial month is not payable. A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).
    

## Raw data

The contract file this page is generated from: [`agreement/assicurazioni-ania.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/assicurazioni-ania.json).

## Usage example

```python
--8<-- "docs/examples/agreement/assicurazioni-ania/example.py"
```
