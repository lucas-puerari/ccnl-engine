# CCNL Autorimesse, Noleggio Automezzi e Parcheggi (ANIASA)

| | |
|---|---|
| **CNEL code** | `IC35` |
| **Sector** | Autorimesse e noleggio automezzi |
| **Family** | `servizi-automobilistici` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2025-12-09 |
| **Workers (est.)** | ~41k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - ANIASA
    - FILT-CGIL
    - FIT-CISL
    - UILTRASPORTI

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

4 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 70 verified / 37 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-12-09 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-11-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-05 | claude-opus-5-5 (ai) | The hourly divisors of the 42- and 44-hour weeks, Art. 40 (PDF p. 86) and the weeks of Art. 19 (PDF p. 43) of the 2022 stesura, text layer. | corrected | Art. 40: 191 for the custodians and night watchmen (44 hours, art. 19 a), 182 for the drivers (42 hours, art. 19 b), 173 for the 40-hour week: work_rules.time_supplements.week_divisors 42/182 and 44/191, hourly_divisor_weekly_hours 40. |
| 2026-11-07 | claude-opus-5-5 (ai) | Allegato 1 of the verbale of 9 December 2025 (p. 20, page image): the dates of the new minimi. | corrected | The third tranche runs 'dal mese di mar-27', not May 2027: the file missed March and April 2027 for every level; the amounts match. |
| 2026-11-08 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 88 values read identically by both readings and equal to the file. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | long_week_divisors: Art. 19 assigns 42 hours to car drivers and 44 to custodians/night watchmen (mixed duties: 40); art. 40 sets hourly divisors 182, 191, and 173 respectively. autorimesse-ic35.json already has 40/173 and week_divisors 42/182 and 44/191. load_contract calls with_week_divisor using r |
| 2026-11-08 | claude-opus-5-5 (ai) | Parental indemnity supplement, Art. 68, PDF p. 113. | confirmed | Added work_rules.insured_absence.parental: 0.8 up to 30 eligible days. |
| 2026-11-08 | gpt-6-sol (ai) | The parental leave clause against the CCNL top-up encoding, by a separate model session. | corrected | Confirmed the rate and the cap of the clause.<br>Corrected: the counter of the days already topped up holds only the earlier leave events (documented and tested); the hourly leave, the pay base and adoption and foster care are recorded as limitation parental_top_up_scope. |
| 2026-11-09 | claude-opus-5-5 (ai) | Parental hourly supplement, Art. 68 and Art. 79, PDF pp. 113–114, 124–125. | confirmed | Art. 79(b): gli importi orari del trattamento economico si determinano dividendo la retribuzione giornaliera per la durata dell’orario giornaliero come determinato dalla lettera a);<br>Art. 68 grants 80% for the first 30 days and equates adoption and foster care; the current hourly event models half-days only. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto and sick pay against a second research of a separate model session; quotes checked on the source. | corrected | Added the comporto window of art. 60 (12 months within 36); the sick pay of the operai stays as it was, its two clauses being contradictory. |
| 2026-11-15 | claude-opus-5-5 (ai) | Ticket restaurant of art. 45 against the research of a separate model session; quotes checked on the text layer. | corrected | Added the daily meal benefit of 8.00 from 2023 and 10.00 from April 2027. |
| 2026-11-15 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text. | confirmed | work_rules.sunday_holidays: 01-01, 01-06, easter_monday, 04-25, 05-01, 06-02, 06-29, 08-15, 10-04, 11-01, 11-04, 12-08, 12-25, 12-26, patron; divisor 26 |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[0:night], bands[2:holiday], bands[3:rest_day], bands[4:sunday].<br>Left out: bands[1:night_early]: quote skipped; bands[5:day_shift]: quote skipped; bands[6:night_shift]: quote skipped; travel: kind quotas applied by hand. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (Art. 32, Trattamento economico/normativo, PDF p. 66): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant CONTINGENZA = true: Inclusa nella retribuzione base e quindi nella globale ridotta.<br>apprenticeship_pct_relevant EAR = true: Incluso nella retribuzione base e quindi nella globale ridotta.<br>apprenticeship_pct_relevant EDR = true: Incluso nella retribuzione base e quindi nella globale ridotta.<br>Clause: Agli apprendisti spettano gli istituti previsti dal vigente CCNL, in quanto applicabili, e, per quanto
concerne la retribuzione, la stessa è determinata come segue:
• nel primo anno: 85% della retribuzione globale;
• nel secondo anno: 90% della retribuzione globale. |
| 2026-11-16 | claude-opus-5-5 (ai) | The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256. | corrected | Sourced: parameters.accrual_rule. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[1:night_early], bands[5:day_shift], bands[6:night_shift].<br>Left out: bands[0:night]: the bundle already has a night band; bands[2:holiday]: the bundle already has a holiday band; bands[3:rest_day]: the bundle already has a rest_day band; bands[4:sunday]: the bundle already has a sunday band; travel: kind quotas applied by hand. |
| 2026-11-28 | claude-opus-5-5 (ai) | Trasferta of art. 22 and the parental top-up of art. 68 and 79: quotes located in the cited file by sha256 with pdftotext, values read against the quotes. | corrected | Corrected: the research proposal put the abroad amounts 8.50 and 11.00 on the Italian bands of 12-18 and 18-24 hours; the text has 6.50 and 8.50 in Italy, 8.50 and 11.00 abroad.<br>Applied: work_rules.travel_allowance for the personale viaggiante (meal and overnight quotas in Italy and abroad, no trasferta up to 6 hours, bands of hours away with board and lodging in kind); the altro personale is refunded its costs; no TFR rule.<br>Applied: the parental top-up re-sourced to art. 68 of the 2025-2027 text; adoption and foster care counted from the entry into the family; the administrative hours of art. 79 are shares of the daily hours, deducted at the daily pay by 26 over the daily hours (work_rules.parental_hourly.daily_quota_hours); limitation parental_top_up_scope resolved. |
| 2026-12-11 | ai (ai) | CCNL 2025-2027, PDF p. 25, Indennità di funzione, checked with pdftotext against the full signed text. | corrected | Q1 receives EUR 67 and Q2 EUR 51 gross monthly from qualification; included in TFR and the 13th and 14th only, not the hourly overtime base or other contractual institutes; ordinary INPS/IRPEF applies. |
| 2026-12-13 | claude-opus-5-5 (ai) | The notice, proposed by a separate model from the signed text in force in 2026 and checked on its pages. | corrected | Notice article read on PDF p. 99: every band of the table and the resignation rule checked against the proposal; 8 bands encoded. |
| 2026-12-23 | claude-opus-5-6 (ai) | The overtime bands and the hourly base: art. 21 (PDF p. 47, page image) and art. 40 (PDF p. 87) of the text of 2025-2027. | corrected | The hourly base left out contingenza, E.D.R. and E.A.R.: the retribuzione individuale of art. 40 holds them.<br>The four bands cited a secondary site: art. 21 confirms 25%, 50%, 65% and 75%. |
| 2026-12-23 | claude-opus-5-6 (ai) | The indennità di funzione (p. 25), 'utile ai soli fini del computo' of the TFR, the 13th and the 14th. Whether each is owed in a month wholly without pay. | corrected | IND_FUNZIONE: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 51.00 or 67.00 by level. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, its pay and its day of payment, Art. 44 - Quattordicesima mensilità, p. 91 (text layer). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.<br>The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June.<br>Added the day of payment of the same clause, by 15 July: a year plan paid it in June. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the text layer of p. 91 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the clause names the twelve months, 1 July to 30 June.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same.<br>MATCH: paid by 15 July. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q1` | Livello Q1 (Quadro di primo livello) | € 2,319.11 | 2027-11-01 |
| `Q2` | Livello Q2 (Quadro di secondo livello) | € 2,319.11 | 2027-11-01 |
| `A1` | Livello A1 | € 2,319.11 | 2027-11-01 |
| `A2` | Livello A2 | € 2,183.36 | 2027-11-01 |
| `B1` | Livello B1 | € 1,991.05 | 2027-11-01 |
| `B2` | Livello B2 | € 1,900.55 | 2027-11-01 |
| `B3` | Livello B3 | € 1,821.35 | 2027-11-01 |
| `C1` | Livello C1 | € 1,753.48 | 2027-11-01 |
| `C2` | Livello C2 | € 1,561.16 | 2027-11-01 |
| `C3` | Livello C3 | € 1,448.04 | 2027-11-01 |
| `C4` | Livello C4 | € 1,131.27 | 2027-11-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 9 increments

| Level | Increment (monthly) |
|---|---:|
| `Q1` | € 33.10 |
| `Q2` | € 33.10 |
| `A1` | € 33.10 |
| `A2` | € 32.19 |
| `B1` | € 30.36 |
| `B2` | € 29.57 |
| `B3` | € 29.39 |
| `C1` | € 29.23 |
| `C2` | € 27.17 |
| `C3` | € 26.61 |
| `C4` | € 25.35 |

## Apprenticeship

**professionalizzante** (type: `percentage`)  
Destination levels: `Q1`, `Q2`, `A1`, `A2`, `B1`, `B2`, `B3`, `C1`, `C2`, `C3`, `C4`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "autorimesse-ic35/meal_voucher · welfare · impact yes · resolved"
    TICKET RESTAURANT (Art. 45, PDF pp. 93-94, https://www.filtcgil.it/images/Contratti/Contratto_Aniasa_a_stampa_2025-2027.pdf, sha256 af0c6b2555f502ab52fcedb82b5d138093ef49499cac97ac19ec241e696f686d): 8.00 a day from 1 January 2023, 10.00 from 1 April 2027, 'per ogni giornata di effettivo lavoro', a day of at least 5 hours, paid hourly leave up to four hours counting as work. The caller states the qualifying days (meal_benefit_days); the engine posts them at parameters.meal_benefit_daily. The Sezione appalti (art. 85) leaves the buono pasto to company agreements and is outside this rate.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: art. 45 read on 2026-11-15; the qualifying days are a caller fact (meal_benefit_days).

!!! note "autorimesse-ic35/apprenticeship_percentages_2019 · base_salary · impact unknown · resolved"
    APPRENTICESHIP (Art. 32, p. 65 of the text of 15 December 2022): at most 24 months; pay 'nel primo anno: 85% della retribuzione globale; nel secondo anno: 90%'. The renewal of 9 December 2025 does not amend art. 32; after 24 months the full pay of the level.

    **Applies when:** `base_salary` applies; contract type in apprentice.

    **Remediation:** Resolved: 85% and 90% over 24 months, art. 32 of the 2022 text, read on 2026-11-06.

!!! note "autorimesse-ic35/parental_top_up_scope · parental_leave · impact yes · resolved"
    PARENTAL TOP-UP (Art. 68 and 79, CCNL 2025-2027, PDF pp. 115 and 126, https://www.filtcgil.it/images/Contratti/Contratto_Aniasa_a_stampa_2025-2027.pdf, sha256 af0c6b2555f502ab52fcedb82b5d138093ef49499cac97ac19ec241e696f686d): 'Il congedo parentale dà diritto ad un’indennità del 30% fino a al compimento del 12° anno di età cosi come previsto dalla legge, elevato al 80% per i primi 30 giorni a carico aziendale, anche frazionato.' The 80% raises the INPS indemnity of 30%, so it is taken on the same base, the daily base of art. 23 D.Lgs. 151/2001. 'L’adozione e l’affido sono equiparati agli effetti del presente articolo alla maternità e paternità': the event states entered_family_on and the leave, its six years at 80% and its cohort are counted from it (art. 36 c. 2 D.Lgs. 151/2001, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2001-03-26;151~art36!vig=2026-11-28, sha256 2fb52855f90e71c30c30558182b4cc32ea94ac276f3725c98199317c7854f939: 'Il congedo parentale può essere fruito dai genitori adottivi e affidatari, qualunque sia l'età del minore, entro ((quattordici)) anni dall'ingresso del minore in famiglia, e comunque non oltre il raggiungimento della maggiore età.'; INPS circ. 95 of 26 May 2025, https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2025/05/Circolare_14931/Allegati/16094_Circolare-numero-95-del-26-05-2025.pdf, sha256 e322ce3c4a98ae904376f2db124f22f3dddd4e720ff813f3e4eed1832afbd7e2, p. 2: 'Per accedere all’indennità maggiorata, i periodi di congedo parentale devono essere fruiti entro il sesto anno di vita del figlio (o entro 6 anni dall’ingresso in famiglia del minore in caso di adozione o di affidamento e, comunque, non oltre il compimento della maggiore età).'; p. 5: 'Se, invece, il minore è nato o adottato, affidato/collocato dal 1° gennaio 2025, il diritto all’80% dell’indennità di congedo parentale spetta per massimo tre mesi a prescindere dalla fruizione del congedo di maternità o di paternità'). Art. 79 lets the administrative staff take the leave 'per multipli di un’ora, e comunque non inferiore a 2 (due) ore' and the others half the daily hours; 'gli importi orari del trattamento economico si determinano dividendo la retribuzione giornaliera per la durata dell’orario giornaliero': hours of leave are a share of the average daily hours, paid, topped up and deducted as that share of a day (the daily pay by 26 of art. 21, not the hourly divisor 173). The engine does not check the two-hour minimum or which staff takes which unit. The days topped up by earlier events are a caller fact (topped_up_days_before), like the INPS counters of the leave.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: art. 68 and 79 read on 2026-11-28; the pay base is the INPS one the 80% raises, adoption and foster care are counted from entered_family_on, the administrative hours are shares of the daily hours, and the earlier topped-up days are a caller fact.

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

### Without monetary impact

!!! note ""
    SIMPLIFICATION: Sezione Appalti (Art. 81-89) excluded. The appalto sub-section defines a separate A1-SA to C4-SA level ladder with different tranche dates and amounts, for companies doing washing/shuttling/car prep on behalf of rental firms. Not modeled: out of scope for the main contract coverage.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.filtcgil.it/images/Contratti/Mobilita/ic35-verbale-accordo-09122025.pdf | altro | 2025-12-09 | [↗](https://www.filtcgil.it/images/Contratti/Mobilita/ic35-verbale-accordo-09122025.pdf) |
| https://www.comuneportofinomare.it/wp-content/uploads/CCNL-Autorimesse.pdf | altro | 2019-10-23 | [↗](https://www.comuneportofinomare.it/wp-content/uploads/CCNL-Autorimesse.pdf) |

??? note "Coverage notes"
    Salary model: split. base_salary = retribuzione tabellare (Allegato 1 of 2025-12-09 verbale); fixed_allowances = CONTINGENZA (per-level, frozen) + EDR (10.33 all levels, frozen since Protocollo Intesa 1992) + EAR (per-level, frozen; Art. 41 vigente CCNL; labeled 'E.A.S. CCNL 23/10/2019' in Allegato 1) + IND_FUNZIONE for Q1 (67) and Q2 (51). The function allowance is paid monthly from qualification, including the 13th and 14th and TFR, but excluded from other contractual institutes; it remains subject to INPS and IRPEF. The hourly base is minimo_e_anzianita and therefore does not include it.
    
    Hourly divisor 173 confirmed from 2019 CCNL primary source. Cross-check: 40h/week x 52 / 12 = 173.33, consistent with 173.
    
    Additional months: 14. The 2025-12-09 verbale page 5 explicitly states 'tredicesima, la quattordicesima mensilita' for fixed-term workers, confirming both for all workers.
    
    Q1, Q2, A1 share parametro 205 and identical paga base and contingenza per Allegato 1. Allegato 1 gives no salary basis for ordering among the three; order Q1 > Q2 > A1 is conventional.
    
    Seniority: biennial (cadence_months=24), max 9 tranches from 2019 CCNL primary source. No seniority modifications found in the 2025 renewal text reviewed; amounts treated as unchanged (absence of evidence, not positive confirmation).
    
    Apprenticeship: percentage type, 85/90/95 percent by year of contract. Source: 2019 CCNL primary source. The 2025 renewal does not address apprenticeship provisions (absence of evidence, not positive confirmation).
    
    Source status: the 2025-12-09 document is a signed 'ipotesi di accordo' (conditional agreement). OO.SS. were to dissolve the reserve by 31/01/2026. As of 2026-09-05 the January 2026 tranches are in effect per public reporting; formal scioglimento not independently verified. Source is a signatory union PDF and sufficient as primary source.
    
    Headcount: 41,438 workers (contratticcnl.it, CNEL/INPS archive, IC35, 2025).
    
    APPRENTICE SENIORITY (Art. 32, p. 65 of the CCNL Autonoleggio-Autorimesse 2022-2024, https://www.filtcgil.it/images/Contratti/Mobilit%C3%A0/CCNL-AUTONOLEGGIO-ANIASA_2022-2024.pdf, sha256 fafa013d5843ab750bb1f6e0ccad3b3c60e560ada3a07e576793f68e4d40196e): 'L'intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell'anzianità di servizio, nonché ai fini degli aumenti periodici di anzianità.' Reading: the apprentice matures the art. 42 increments, paid at the amounts of the level (seniority_increments.apprentice_level_amount).
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 60, CCNL 2025-2027, PDF p. 108, https://www.filtcgil.it/images/Contratti/Contratto_Aniasa_a_stampa_2025-2027.pdf, sha256 af0c6b2555f502ab52fcedb82b5d138093ef49499cac97ac19ec241e696f686d): 'Il diritto alla conservazione del posto in caso di malattia viene a cessare qualora il lavoratore con più periodi di malattia raggiunga in complesso dodici mesi di assenza nell'arco di 36 mesi consecutivi.' Modelled as sickness_rules.comporto_windows (365 days within 36 months). The sick pay is unchanged: for the operai art. 60 has both 100% to the 180th day of the calendar year and 100% for 6 months then 50% for 6, without saying which prevails.
    
    TRASFERTA (Art. 22, CCNL 2025-2027, PDF p. 49, https://www.filtcgil.it/images/Contratti/Contratto_Aniasa_a_stampa_2025-2027.pdf, sha256 af0c6b2555f502ab52fcedb82b5d138093ef49499cac97ac19ec241e696f686d): 'Gli importi di cui al precedente comma sono assorbiti dagli eventuali trattamenti aziendali più favorevoli in atto.' The engine pays the CCNL amounts; a more favourable company treatment is a daily_amount the event states. 'Nei casi in cui il personale venga comandato a prestare servizio fuori sede ai sensi del presente articolo, il ticket restaurant di cui all’articolo 45 non è dovuto.' The caller leaves those days out of meal_benefit_days. 'L’importo dell’indennità di trasferta di cui sopra viene aggiornato in base all’indice di inflazione programmata previsto, per l’anno di riferimento, indicato dal documento di programmazione economica finanziaria (d.p.e.f).' The text of 2025 restates the amounts of 1 January 2020 and no updated amount is published; the engine pays those. Art. 30 (PDF p. 60): 'Il lavoratore a tempo parziale ha diritto all’indennità di trasferta nella stessa misura dei lavoratori a tempo pieno.'
    

## Raw data

The contract file this page is generated from: [`agreement/autorimesse-ic35.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/autorimesse-ic35.json).

## Usage example

```python
--8<-- "docs/examples/agreement/autorimesse-ic35/example.py"
```
