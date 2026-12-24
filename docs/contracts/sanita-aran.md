# CCNL Comparto Sanità 2022-2024 — ARAN

| | |
|---|---|
| **CNEL code** | `S205` |
| **Sector** | Pubblica Amministrazione |
| **Family** | `pubblico-impiego` |
| **Tax sector** | `pubblica-amministrazione` |
| **Last renewal** | 2025-10-27 |
| **Workers (est.)** | ~580k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🔍 Reviewed |

[← Contracts index](index.md)

??? note "Signatories"
    - ARAN
    - CISL FP
    - FIALS
    - NURSIND
    - NURSING UP
    - CISL
    - CONFSAL
    - CGS
    - CSE

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | absence, base_salary, disability_permits, gender_violence_leave, maternity_leave, parental_leave, paternity_leave, sickness |

8 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 78 verified / 26 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🔍 Reviewed | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-10-27 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2024-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-12 | claude-opus-5-5 (ai) | Salary tables, additional months, hourly and daily divisors, overtime, leave, sickness and seniority, against the CCNL of 2 November 2022 and the definitive CCNL of 27 October 2025. | corrected | Salary amounts confirmed (annual table over 12; elevata qualificazione 2023: 35,000 / 13).<br>The first period started on 2022-11-02, the signing date; the new classification applies from 1 January 2023 (art. 99 c. 3).<br>Overtime is art. 47 c. 8 of the CCNL 2.11.2022, in force from 2022, not from 2024.<br>Citations moved from the ipotesi of January 2025 (other article numbers) to the definitive text of 27 October 2025.<br>Sickness: comporto of 18 months with 9 months at 100%, 3 at 90% and 6 at 50% (art. 40), not 270 days at 100%.<br>Leave: 26 days for the first three years of a first public employment (art. 35 c. 4).<br>Signatories: FP CGIL and UIL FPL did not sign; CONFSAL, CGS, CSE and CISL signed.<br>The 2025-2027 renewal is an ipotesi of 29 July 2026, not in force. |
| 2026-10-17 | claude-opus-5-5 (ai) | Periodic review due 2026-12-31: the tabellare of 2024 against Tabella 2a of the CCNL of 27 October 2025, and the status of the 2025-2027 renewal. | confirmed | Tabella 2a (p. 107): the five annual amounts from 1 January 2024 over 12 give the monthly amounts of the file (21.545,34 / 12 = 1.795,445, 1.795,45 half up). Match.<br>The 2025-2027 renewal is still the ipotesi of 29 July 2026 on 2026-10-17; renewal_2025_2027_not_modelled stays open with the status recorded. The next review is moved to 2027-01-31.<br>No independent example (an ARAN worked example or a real payslip of the comparto) was found in this review. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice clause (Art. 53, commi 1–4 e 9, p. 80–81). | corrected | Notice bands by level, category and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:holiday_compensatory_rest], bands[3:day_shift], bands[4:night_shift], travel.<br>Left out: none.sunday: skipped; none.rest_day: skipped. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 53 cc. 4 and 9 (PDF pp. 80-81): the pay of the indemnity in lieu of notice, against arts. 2118 and 2121 c.c. and art. 2 c. 2 D.Lgs. 165/2001 (Normattiva). | corrected | The provenance did not say why the run pays the rateo of the 13th, which c. 9 does not name. The amount stays and the reason is written; the reading is worker-favourable and open to the opposite one, that 'retribuzione fissa' is the monthly pay alone. |
| 2026-12-24 | claude-opus-5-6 (ai) | Fixed monthly pay the file left out: CCNL 2.11.2022 arts. 24, 26-27, 31-33, 38, 92-93, 99, 106, 108-109, 111 and Tabelle H-K; CCNL 27.10.2025 arts. 2 c. 6, 22-23, 59-61; the RGS table of the advance of 2025; L. 207/2024 art. 1 c. 128 on Normattiva. | corrected | The professionisti had no base assignment allowance (1,000 a year), assistenti, operatori and supporto no qualification allowance (71.53 and 9.55 a month), no profile its specific allowance (Tabella J), the elevata qualificazione no position allowance (10,000 a year) and nobody the statutory advance (1% from July 2025).<br>The shift allowance of 2.07 started on 27 October 2025 instead of 1 January 2023.<br>The role infermiere of OPERATORI and ASSISTENTI held the puericultrice too, whose specific allowance is another. |
| 2026-12-24 | claude-opus-5-6 (ai) | Clauses of the census read against the two signed texts: CCNL 27.10.2025 arts. 12, 25, 27, 31, 35, 40-45, 51, 53, 57, 59-60, 67-68; CCNL 2.11.2022 arts. 19, 26, 47-48, 50-55, 62, 75, 84, 91-92 and Tabella E. | corrected | A day of parental leave by the hour was 6 hours for every worker: on a five-day week it is 7 hours and 12 minutes (art. 45 c. 4).<br>A work injury had the statutory pay alone (the 60% of the waiting days, nothing after them) in place of the whole pay (art. 42 c. 1).<br>The file held no notice for a resignation, no standby pay, no supplementary hours, no ferie accrual, and refused the overtime and the strike of a worker with a differenziale.<br>The overtime was paid to the elevata qualificazione too, whose position allowance absorbs it (art. 26 c. 9). It was paid to the holders of an incarico di elevata complessità as well, over the 5,000 a year that absorb it (CCNL 27.10.2025 art. 23 c. 6). |
| 2026-12-24 | claude-opus-5-6 (ai) | The clause on an absence of hours, read on the signed text: whether it prices each hour or the day. | confirmed | No change of the amounts: the clause on the hours not worked is recorded apart from the 26th of the day. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `ELEVATA_QUALIFICAZIONE` | Elevata qualificazione (ex area DS dirigenza) | € 2,886.21 | 2024-01-01 |
| `PROFESSIONISTI` | Professionisti della salute e funzionari (ex area D/DS) | € 2,076.58 | 2024-01-01 |
| `ASSISTENTI` | Assistenti (ex area C/C1) | € 1,913.48 | 2024-01-01 |
| `OPERATORI` | Operatori (ex area B/B1) | € 1,795.45 | 2024-01-01 |
| `SUPPORTO` | Personale di supporto (ex area A/A1) | € 1,701.59 | 2024-01-01 |

## Seniority increments

**Cadence:** every 1 months  
**Maximum:** 0 increments

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! warning "sanita-aran/renewal_2025_2027_not_modelled · base_salary · impact unknown · awaiting_publication"
    2025-2027 RENEWAL NOT YET MODELLED. An ipotesi di CCNL 2025-2027 was signed by ARAN on 29 July 2026 with retroactive effect from 1 January 2025. Increases (monthly, 13 mensilità) from Jan 2024 base: support +41.40 (Jan 2025)/+82.80 (Jan 2026)/+106.70 (Jan 2027); operatori +43.70/+87.40/+112.60; assistenti +46.60/+93.20/+120.00; funzionari +50.50/+101.10/+130.20; elevata qualificazione +70.20/+140.50/+181.00. Not yet modelled — ipotesi pending comitato di settore, Governo, and Corte dei conti certification. STATUS CHECKED 2026-11-16: still an ipotesi; signed text of 29 July 2026 read in the lentepubblica.it copy (https://lentepubblica.it/wp-content/uploads/2026/07/2026.07.29-Ipotesi-CCNL-Comparto-2025-2027-Testo-firmato.pdf, sha256 a01df62c0521845307d76b324296c8cd97fd723daf8a7f2ffc589d498ec9af25, p. 1: 'Al termine della riunione le parti sottoscrivono l’allegata Ipotesi'). The definitive CCNL follows the controls of art. 47 D.Lgs. 165/2001.

    **Applies when:** `base_salary` applies; from 2025-01-01.

    **Remediation:** Model the 2025-2027 increases once the ipotesi is certified and signed.

!!! warning "sanita-aran/maternity_paid_by_ente · maternity_leave · impact yes · open"
    MATERNITY LEAVE. The ente pays the whole pay with every contribution (CCNL 27.10.2025 art. 44 c. 2, PDF p. 64). The run pays the INPS indemnity of the private sector, free of contributions: a nurse on leave for the whole of March 2026 has 2,070.18 in place of 2,298.21.

    **Applies when:** `maternity_leave` applies.

    **Remediation:** Pay the leave as ordinary pay of the ente, with every contribution, in place of the INPS indemnity of the private sector.

!!! warning "sanita-aran/paternity_paid_by_ente · paternity_leave · impact yes · open"
    PATERNITY LEAVE. The ente pays the whole pay with every contribution (CCNL 27.10.2025 art. 44 c. 2, PDF p. 64). The run pays the INPS indemnity, free of contributions: five days of a nurse have 417.38 in place of 441.95.

    **Applies when:** `paternity_leave` applies.

    **Remediation:** Pay the leave as ordinary pay of the ente, with every contribution, in place of the INPS indemnity of the private sector.

!!! warning "sanita-aran/parental_paid_by_ente · parental_leave · impact yes · open"
    PARENTAL LEAVE. The first thirty days have the whole pay (CCNL 27.10.2025 art. 44 c. 3, PDF p. 64), paid by the ente with every contribution. The run pays the INPS indemnity, free of contributions: the first week of a nurse has 333.90 in place of 441.95. The later days are paid as an INPS indemnity too.

    **Applies when:** `parental_leave` applies.

    **Remediation:** Pay the leave as ordinary pay of the ente, with every contribution, in place of the INPS indemnity of the private sector.

!!! warning "sanita-aran/violence_leave_paid_by_ente · gender_violence_leave · impact yes · open"
    LEAVE OF THE VICTIMS OF VIOLENCE. The pay is that of the maternity leave (CCNL 2.11.2022 art. 53 c. 3, PDF p. 77), paid by the ente with every contribution. The run pays the INPS indemnity, free of contributions: five days of a nurse have 417.38 in place of 441.95.

    **Applies when:** `gender_violence_leave` applies.

    **Remediation:** Pay the leave as ordinary pay of the ente, with every contribution, in place of the INPS indemnity of the private sector.

!!! warning "sanita-aran/disability_permits_paid_by_ente · disability_permits · impact yes · open"
    PERMITS OF L. 104/1992. The three days a month are paid by the ente (CCNL 27.10.2025 art. 39 c. 1, PDF p. 57), with every contribution. The run pays them as an INPS indemnity: the gross is right, but no contribution is withheld, and three days of a nurse have 18.59 of net too much.

    **Applies when:** `disability_permits` applies.

    **Remediation:** Pay the leave as ordinary pay of the ente, with every contribution, in place of the INPS indemnity of the private sector.

!!! warning "sanita-aran/child_sickness_deducted · absence · impact yes · open"
    SICKNESS OF A CHILD. Thirty days a year up to the third year of the child have the whole pay (CCNL 27.10.2025 art. 44 c. 4, PDF p. 64). An AbsenceEvent of reason child_sickness is deducted as an unpaid absence: a week of a nurse loses 399.34 that is due. Without the reason the run cannot tell it from an unpaid absence.

    **Applies when:** `absence` applies; the run takes the engine code path.

    **Remediation:** Allow an absence reason the employer pays in full, and list child_sickness with it.

!!! warning "sanita-aran/life_saving_therapy_counted · sickness · impact yes · open"
    LIFE-SAVING THERAPY. The days of the therapies, of the hospital stays and of their side effects are out of the comporto and have the whole pay (CCNL 27.10.2025 art. 41 cc. 1 and 3, PDF pp. 61-62). The run counts them as sickness: past the ninth month a nurse has 229.82 a month less, past the twelfth 1,149.10 less. In the first nine months, when every day is paid in full, the pay is right.

    **Applies when:** `sickness` applies; the run takes the engine code path.

    **Remediation:** Pay in full the days stated as treatment days, and leave them out of the count.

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
| CCNL Comparto Sanità 2022-2024 signed definitively on 27 October 2025 (FP CGIL and UIL FPL did not sign). Tabella 2a (p. 107), art. 59 (divisors), art. 60 (tredicesima), art. 35 (ferie), art. 40 (malattia). | altro | 2025-10-27 | [↗](https://www.aranagenzia.it/wp-content/uploads/2025/10/2025_10_27_COMP-SANITA_2022-2024.pdf) |
| CCNL 2019-2021. Tabella D (p. 167), art. 99 (classification from 1.1.2023), art. 100 (elevata qualificazione), art. 47 (straordinario). | altro | 2022-11-02 | [↗](https://www.aranagenzia.it/wp-content/uploads/2022/11/2022_11_02_COMP-SANITA_2019-2021.pdf) |

??? note "Coverage notes"
    Layer 2 implemented. Part-time: engine scales by part_time_pct. Fixed-term: PA is excluded from NASpI addizionale (lavoratori delle pubbliche amministrazioni in statutory exclusion list per INPS guidance); fixed_term_additional_rate=0.000 in tax file. Apprenticeship: no ARAN CCNL defines percentage or under-classification tracks; narrow high-qualification form under D.Lgs. 81/2015 Art. 47 exists for research profiles but is not operationalized in any examined CCNL.
    
    Seniority via DEP (Differenziali Economici di Professionalità) per Art. 60 Fondo incarichi: selective procedure, not automatic — maximum_count=0.
    
    PROFILE ALLOWANCES. The caller states the profile with the roles; the engine does not verify the qualification. State exactly one profile role. SUPPORTO: coadiutore_amministrativo, operatore_tecnico, operatore_tecnico_addetto_assistenza, ausiliario_specializzato. OPERATORI: infermiere (generico or psichiatrico), puericultrice, oss, massaggiatore (with the massofisioterapista). ASSISTENTI: infermiere, puericultrice, oss_senior, massaggiatore_senior, assistente_infermiere (from 2024), operatore_tecnico_coordinatore. PROFESSIONISTI and ELEVATA_QUALIFICAZIONE: infermiere, ostetrica, fisioterapista, tecnico_radiologia, assistente_sanitario, and professionista_tutela_malato for the other profiles of note (1) of Tabella 4. A role covers the senior profile too. Specificità infermieristica (Art. 65, Tabella 3 p. 108), tutela del malato (Art. 66, Tabella 4 p. 108) and professionale specifica (Art. 108 CCNL 2.11.2022, Tabella J p. 171) are of 12 payments, out of the tredicesima (Art. 60 c. 2). ASSIGNMENTS: incarico_base, incarico_medio, incarico_elevato in ASSISTENTI and OPERATORI; in PROFESSIONISTI the base one is paid to who holds neither incarico_medio nor incarico_elevato; in ELEVATA_QUALIFICAZIONE the fixed part of the position is paid unless senza_incarico_di_posizione. The variable part is local: an individual element.
    
    CNEL code S205 confirmed via multiple secondary sources: lavoro-economia.it lists 'CCNL Comparto Sanità [Cnel: S205]', kitech.it and ilccnl.it concur. Not stated in the official ipotesi PDF text; CNEL archive not separately verified.
    
    PENSION FUND. Perseo Sirio (1% + 1% of the retribuzione utile ai fini del TFR). Enrolment is a fact: the silenzio-assenso of the hires from 2 January 2019 (accordo ARAN 16/09/2021) is not inferred, nor the three months a fixed term needs to enrol. The TFR conferred stays a notional INPS accrual.
    
    SALARY TABLES: 1.1.2023-31.12.2023 CCNL 2.11.2022 Tabella D (new classification from 1.1.2023; elevata qualificazione art. 100: 35,000 a year with the tredicesima); from 1.1.2024 CCNL 27.10.2025 Tabella 2a. Monthly = annual / 12, the tredicesima paid apart. The old categories of November and December 2022 and the anticipation increments are not modelled. Overtime hourly base: the retribuzione base (tabellare and differenziali) with the rateo of tredicesima over 156 (art. 47 c. 7).
    

## Raw data

The contract file this page is generated from: [`agreement/sanita-aran.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/sanita-aran.json).

## Usage example

```python
--8<-- "docs/examples/agreement/sanita-aran/example.py"
```
