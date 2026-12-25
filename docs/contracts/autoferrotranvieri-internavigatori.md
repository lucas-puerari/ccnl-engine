# CCNL Autoferrotranvieri e Internavigatori (Mobilita/TPL)

| | |
|---|---|
| **CNEL code** | `I022` |
| **Sector** | trasporti |
| **Family** | `trasporti-logistica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-12-11 |
| **Workers (est.)** | ~120k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - AGENS
    - ASSTRA
    - ANAV
    - FILT-CGIL
    - FIT-CISL
    - Uiltrasporti
    - Faisa-Cisal
    - UGL-FNA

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

0 documented simplification(s) and 1 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 115 verified / 138 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-12-11 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2026-08-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | The EDR 2024 of the renewal of 2024 and the AGENS circular Inf. 002/25 (text layer). | corrected | 'viene istituito un nuovo Elemento Distinto della Retribuzione (EDR 2024) nella misura di 40 euro lordi mensili al parametro 175 che verrà erogato per 14 mensilità': a permanent element paid 14 times a year, not 14 payments; the file set it to zero from May 2026. |
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 33 values found verbatim on the cited pages and marked verified; 75 left as they were (derived or not on a text page). |
| 2026-11-14 | claude-opus-5-5 (ai) | Fondo Priamo scheda 'I destinatari e i contributi' (PDF p. 2-3), against the research of a separate model session. | corrected | Added Fondo Priamo: 2% + 2% for members and the 6.80 monthly contractual contribution for every permanent worker. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (Apprendistato — trattamento retributivo, PDF p. 9): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant EDR_2024 = true: L’apprendista è assunto al parametro di accesso; l’EDR 2024 è riparametrato sulla scala parametrale, quindi segue il parametro di accesso e non quello finale; non è parte della retribuzione normale.<br>Clause: L’assunzione dell’apprendista avviene al parametro di accesso del profilo professionale al quale è finalizzata l’attività
formativa.
Agli apprendisti spettano gli istituti previsti dal contratto, in quanto applicabili, nonché, tra l’altro, per quanto concerne
il trattamento economico, la retribuzione tabellare, l’ex indennità di contingenza, il TDR, l’indennità di mensa. |
| 2026-11-29 | claude-opus-5-5 (ai) | CCNL 23 luglio 1976, art. 16 (PDF p. 9), holidays falling on a Sunday. | corrected | The CCNL gives a rest day for a holiday on Sunday; by the maintainer's decision of 2026-11-29 the rest day adds to the statutory quota, it does not replace it: the civil holidays of L. 260/1949 art. 5 (25 April, 1 May, 2 June) on a Sunday stay paid a daily quota (CCNL absence divisor) and the rest day is not pay. Where the rest day cannot be given the CCNL pays a day instead: not modelled. |
| 2026-12-06 | claude-opus-5-5 (ai) | The INPS position of the TPL companies: sector, solidarity fund, sickness, public ownership and the c.a. 3G; closes public_operator_inps_scheme. | corrected | The file read the terziario rates: FIS and CIGS of the terziario, maternity 0.24 and a 2.44 sickness for the impiegati too. The TPL companies are industria (c.s.c. 1.15.01, 1.15.03), outside the CIG, in the Fondo TPL at 0.50% at every headcount: the industria rates with the fund in place of CIGO and CIGS.<br>Sickness follows the industria since 2005 (L. 311/2004 art. 1 c. 148; circ. 102/2005): operai 2.22, impiegati none; D.L. 112/2008 art. 20 c. 1-bis and c. 2 leave no exemption for the employer-paid treatment nor for the public companies.<br>The c.a. 3G rate of circ. 134/2019 is a contribuzione correlata rate: the ordinary rates apply, by maintainer decision of 2026-12-06 (general criterion: closest existing input for a rare case). |
| 2026-12-06 | claude-opus-5-5 (ai) | Hourly base and divisor, overtime, night, holiday, rest-day and shift supplements: art. 15 of 1976, art. 11 of 1980, art. 3 of 2000, art. 14 of 1997, against the national compilation; renewals after 2013 searched. | corrected | The overtime bands (10, 15, 20%) were unverified and on the minimo tabellare: the text cumulates 10% overtime, 20% festivo and 10/15% night on the retribuzione normale with the ratei; no night, holiday or shift band existed.<br>The hourly base had no verified record: the engine derived no hourly rate and every time supplement was left to the caller. |
| 2026-12-06 | claude-opus-5-5 (ai) | The trasferta of art. 20 (Federtrasporti/ASSTRA) and art. 20/B (ANAC/ANAV), with the AN 28 agosto 2001 amounts, against the national compilation; the AMTAB agreement of July 2017 (p. 59) still applies the 90% of the CCNL. | corrected | The file had no travel allowance: every trasferta was left to the caller. |
| 2026-12-10 | claude-opus-5-5 (ai) | Night, holiday, holiday-night and rest-day supplement bands, the night overtime bands and the hourly base, against the signed ipotesi 2015, accordo 2022 and intesa 2024 and the union compilations of 1989 and 2018. | corrected | The night rates were those of art. 11 of 1980 (10% in rotating shifts, 15% outside): the CCNL 17 giugno 1982 raised them from 1 January 1984 to 20% and 30% (Testo unico aggiornato p. 12; testo coordinato 2018 art. 81 c. 7, p. 100); the 2013 compilation cuts that point (p. 30). NOTTURNO 0.175 -> 0.35, NOTTURNO_TURNI 0.1166667 -> 0.2333333, FESTIVO_NOTTURNO 0.4083333 -> 0.5833333; new FESTIVO_NOTTURNO_TURNI 0.4666667 for rotating shift workers.<br>The night overtime bands carried the same error: OT_NOTTURNO_TURNI 0.20 -> 0.30, OT_NOTTURNO 0.25 -> 0.40, OT_FESTIVO_NOTTURNO_TURNI 0.40 -> 0.50, OT_FESTIVO_NOTTURNO 0.45 -> 0.60; status verified -> derived (unsigned compilation).<br>FESTIVO and RIPOSO (20%, rest day paid apart) confirmed against art. 81 c. 2, 6 and 9 of the testo coordinato 2018; still derived, no signed text restates the rate.<br>The hourly base included the EDR 2024 under the worker-favourable criterion; the signed intesa of 11 December 2024, p. 2, states it 'non rientra nella retribuzione normale' and already includes its incidence on every institute: EDR_2024 now in hourly_base_excluded. |
| 2026-12-10 | claude-opus-5-5 (ai) | Incidence of the EDR 2024 on every institute of the file; sources of the hourly base (art. 3 of 2000) and divisor (art. 15 of 1976); status of the overtime and supplement bands, against the CNEL I022 deposits 728 and 735, the signed intesa of 11 December 2024 and the accordo of 14 December 2004. | corrected | Intesa 11 December 2024, p. 2 (scanned image read): the EDR 2024 'non rientra nella retribuzione normale, è comprensivo dell'incidenza su tutti gli istituti diretti, indiretti e differiti di legge e di contratto e non è utile ai fini del trattamento di fine rapporto e della contribuzione del Fondo Priamo'. The file counted it in the daily quota of sickness and insured absences, the trasferta shares of the quota giornaliera della retribuzione normale and the quota of a holiday on Sunday: EDR_2024 now absence_relevant false on every level (paid whole through every insured absence, maternity and parental leave included: maintainer decision of 2026-12-06 (general criterion: worker-favourable reading), the text does not say whether the absent days lose their EDR share), bands_excluded on the ASSTRA road, rail and navigation trasferta, excluded on the Sunday holiday. It stays paid in the 13th and 14th months and out of the TFR and Priamo base (now sourced on the signed intesa, not only the AGENS circular).<br>The EDR description said it was paid March 2025 to April 2026 only: it is permanent (14 mensilità a year); description corrected on every level.<br>Residuals not fixed in data: the unused-leave and monetised-permit indemnities and the notice indemnity are measured on the whole monthly pay, so they still count the EDR (0.88 to 2.20 EUR a day on a 26th, par.100-250); an unpaid absence is deducted on the hourly base, which leaves the EDR out, so it is not deducted (same amounts a day).<br>The CNEL archive holds the typed ipotesi of 27 November 2000 (deposit 728, art. 3 c. 1) and the consolidated Testo unico 1976-1989 (deposit 735, art. 15 and art. 17 with the 1984 night raise); both agree with the 2013 compilation. The hourly base, the individual elements, the divisor 195 (new record) and the week divisors now cite them; no signed scan of art. 3 of 2000 or art. 15 of 1976 was found (CNEL, COTRAL, AMTS, FIT-CISL searched).<br>Status rule: #2178 set the night overtime and supplement bands to derived because their only source was an unsigned compilation, while OT_DIURNO and OT_FESTIVO stayed verified on the 2013 compilation. Authority is recorded by the document kind, the status says whether the value was checked against the cited location: the six overtime bands and NOTTURNO, NOTTURNO_TURNI, FESTIVO, FESTIVO_NOTTURNO and FESTIVO_NOTTURNO_TURNI are now verified on the CNEL deposit 735, art. 17. RIPOSO stays derived: paying the rest-day hours apart comes from the AN 25 luglio 1997 art. 14, read only in the 2013 compilation. |
| 2026-12-10 | claude-opus-5-5 (ai) | Trattamento integrativo of the intesa 11 December 2024 (p. 2 punto 3) and the incidence of the EDR 2024 on the leave and notice indemnities. | corrected | Intesa 11 December 2024, p. 2 punto 3 (scanned page read as image): 40 EUR a month conditional on the company agreement on the working time, 'erogato per 12 mesi', outside the retribuzione normale, its incidence on every institute included, out of the TFR; without the agreement 50% from 1 January 2026, convertible by the company parties into 2 paid days off. The file did not model it: added as TRATT_INTEGRATIVO (40) and TRATT_INTEGRATIVO_50 (20) on every level, chosen by the new employer option integrative_treatment (default no_agreement, the case the text pays without a stated agreement).<br>AGENS Inf. 003/25 All. 4, Tabella n. 1 (sha256 eb9da875...), cols. I and L: 40 'con accordo aziendale' and 20 'senza accordo aziendale' from gen-26 at every parametro: flat, not riparametrato.<br>'Erogato per 12 mesi' read as 12 monthly payments a year with no end date: maintainer decision of 2026-12-06 (general criterion: worker-favourable reading); a single run of 12 months is the other reading.<br>EDR 2024 and the trattamento integrativo now leave the monthly pay of the leave settlement and the notice indemnity (indemnity_relevant false), per 'comprensivo dell'incidenza su tutti gli istituti diretti, indiretti e differiti di legge e di contratto'. Caveat for the maintainer: the notice indemnity (art. 2121 c.c.) and the pay of untaken leave (D.Lgs. 66/2003 art. 10) are statutory bases; the literal clause is applied, 22.86 to 57.14 EUR a month of EDR plus 40 or 20 of integrativo out of those bases. The file states no notice band (work_rules.notice) and no leave termination basis (leave_rules.termination): neither indemnity is computed for this CCNL today, so the flag takes effect only once they are sourced. |
| 2026-12-22 | claude-opus-5-6 (ai) | Priamo enrolment fee: the fund's nota informativa of 29 October 2026, scheda 'I costi' (PDF p. 9). | corrected | The enrolment fee of Priamo, 5.16 EUR of the employer and 5.16 of the worker, was not modelled. |
| 2026-12-23 | claude-opus-5-6 (ai) | The incidence clauses of the intesa of 11 December 2024 (p. 2), from what the file stores. Whether each is owed in a month wholly without pay. | corrected | EDR_2024: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 22.86 to 57.14 by level. The document is a scan: its clause on unpaid leave was not looked for.<br>TRATT_INTEGRATIVO: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 40.00. The document is a scan: its clause on unpaid leave was not looked for.<br>TRATT_INTEGRATIVO_50: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 20.00. The document is a scan: its clause on unpaid leave was not looked for. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 31; All. 3, Accordo 19 September 2005, art. 2 (ASSTRA); All. 4, Accordo 15 November 2005, arts. 2 and 3 and Addendum, arts. 2 and 3 (ANAV), PDF pp. 50, 69, 78-79, 81-82, on the page images: the pay of a work injury. | corrected | The agreements of 2005 (All. 3 and 4) bring the pay of a work injury to the one of the sickness for the whole absence: it was not in the file, and a work injury was paid the measures of the law alone. |
| 2026-12-24 | claude-opus-5-6 (ai) | The top-up of the compulsory maternity leave: Art. 8 - Trattamento di maternità, typed text. | corrected | The file had no maternity rule: the run paid the INPS indemnity alone, with the notice that the treatment of the CCNL was not modelled. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `250` | Parameter 250 — senior officials / executive managers | € 2,657.09 | 2026-08-01 |
| `230` | Parameter 230 — officials / principal inspectors | € 2,470.97 | 2026-08-01 |
| `210` | Parameter 210 — operations coordinators | € 2,254.23 | 2026-08-01 |
| `205` | Parameter 205 — senior supervisors | € 2,213.96 | 2026-08-01 |
| `202` | Parameter 202 — operations supervisors | € 2,189.81 | 2026-08-01 |
| `193` | Parameter 193 — operations staff / station masters | € 2,113.32 | 2026-08-01 |
| `190` | Parameter 190 — principal coordinators | € 2,089.14 | 2026-08-01 |
| `188` | Parameter 188 — senior coordinators | € 2,071.18 | 2026-08-01 |
| `183` | Parameter 183 — coordinating agents | € 2,030.87 | 2026-08-01 |
| `180` | Parameter 180 — agents with coordination functions | € 2,005.84 | 2026-08-01 |
| `178` | Parameter 178 — senior clerks | € 1,989.72 | 2026-08-01 |
| `175` | Parameter 175 — office clerks / qualified agents | € 1,965.57 | 2026-08-01 |
| `170` | Parameter 170 — advanced driving agents | € 1,925.30 | 2026-08-01 |
| `165` | Parameter 165 — agents with managerial functions | € 1,882.02 | 2026-08-01 |
| `160` | Parameter 160 — principal operations agents | € 1,841.75 | 2026-08-01 |
| `158` | Parameter 158 — senior operations agents | € 1,825.64 | 2026-08-01 |
| `155` | Parameter 155 — qualified driving agents (III) | € 1,798.44 | 2026-08-01 |
| `154` | Parameter 154 — qualified driving agents (II) | € 1,790.40 | 2026-08-01 |
| `153` | Parameter 153 — qualified driving agents (I) | € 1,782.36 | 2026-08-01 |
| `151` | Parameter 151 — driving agents | € 1,766.25 | 2026-08-01 |
| `145` | Parameter 145 — driving agents (entry) | € 1,717.92 | 2026-08-01 |
| `143` | Parameter 143 — senior agents | € 1,701.81 | 2026-08-01 |
| `140` | Parameter 140 — specialist operations agents | € 1,677.65 | 2026-08-01 |
| `139` | Parameter 139 — specialist operators (II) | € 1,669.60 | 2026-08-01 |
| `138` | Parameter 138 — specialist operators (I) | € 1,661.54 | 2026-08-01 |
| `135` | Parameter 135 — operations agents | € 1,633.99 | 2026-08-01 |
| `130` | Parameter 130 — qualified line agents | € 1,593.73 | 2026-08-01 |
| `129` | Parameter 129 — line agents | € 1,585.66 | 2026-08-01 |
| `123` | Parameter 123 — line agents (first year) | € 1,537.35 | 2026-08-01 |
| `121` | Parameter 121 — qualified operators | € 1,518.61 | 2026-08-01 |
| `116` | Parameter 116 — qualified operators (entry) | € 1,478.35 | 2026-08-01 |
| `110` | Parameter 110 — entry-level operators | € 1,430.01 | 2026-08-01 |
| `100` | Parameter 100 — auxiliary staff and entry-level apprentices | € 1,346.11 | 2026-08-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `100` | € 15.33 |
| `110` | € 16.93 |
| `116` | € 17.78 |
| `121` | € 18.54 |
| `123` | € 19.10 |
| `129` | € 19.77 |
| `130` | € 19.92 |
| `135` | € 20.69 |
| `138` | € 21.06 |
| `139` | € 21.06 |
| `140` | € 21.46 |
| `143` | € 21.92 |
| `145` | € 22.22 |
| `151` | € 23.14 |
| `153` | € 23.45 |
| `154` | € 23.60 |
| `155` | € 23.75 |
| `158` | € 24.65 |
| `160` | € 24.65 |
| `165` | € 25.29 |
| `170` | € 26.05 |
| `175` | € 26.85 |
| `178` | € 27.28 |
| `180` | € 27.59 |
| `183` | € 27.83 |
| `188` | € 28.81 |
| `190` | € 29.12 |
| `193` | € 29.58 |
| `202` | € 30.96 |
| `205` | € 31.42 |
| `210` | € 32.18 |
| `230` | € 35.25 |
| `250` | € 38.31 |

## Apprenticeship

**professionalizzante** (type: `percentage`)  
Destination levels: `100`, `110`, `116`, `121`, `123`, `129`, `130`, `135`, `138`, `139`, `140`, `143`, `145`, `151`, `153`, `154`, `155`, `158`, `160`, `165`, `170`, `175`, `178`, `180`, `183`, `188`, `190`, `193`, `202`, `205`, `210`, `230`, `250`  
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

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.uiltrasporti.it/wp-content/uploads/2025/03/TABELLA-AUTOFERRO.pdf | tabella_retributiva | 2024-12-11 | [↗](https://www.uiltrasporti.it/wp-content/uploads/2025/03/TABELLA-AUTOFERRO.pdf) |
| https://www.lavoro-economia.it/contratti/autoferrotranvieri | altro | 2024-12-11 | [↗](https://www.lavoro-economia.it/contratti/autoferrotranvieri) |
| https://www.agens.it/wp-content/uploads/2025/03/Inf.-002_25.pdf | inps_circolare | 2024-12-11 | [↗](https://www.agens.it/wp-content/uploads/2025/03/Inf.-002_25.pdf) |
| https://www.thaler.it/assets/files/Transparenzdekret/Autolinien_-_Autoferrotranvieri.pdf | altro | 2024-12-11 | [↗](https://www.thaler.it/assets/files/Transparenzdekret/Autolinien_-_Autoferrotranvieri.pdf) |
| https://www.lexplain.it/contratto-autoferrotranvieri-parametri-livelli-e-mansioni-come-orientarsi/ | altro | 2024-12-11 | [↗](https://www.lexplain.it/contratto-autoferrotranvieri-parametri-livelli-e-mansioni-come-orientarsi/) |

??? note "Coverage notes"
    CNEL CODE: I022 confirmed from CNEL archivio contratti (www.cnel.it/Contratti-Collettivi) for the Autoferrotranvieri e Internavigatori sector.
    
    SIGNATORIES: employer side — AGENS (aziende ex gestione governativa), ASSTRA (aziende di trasporto pubblico locale), ANAV (autolinee e autoservizi). Union side — FILT-CGIL, FIT-CISL, Uiltrasporti, Faisa-Cisal, UGL-FNA. Confirmed from AGENS circular 20/03/2025.
    
    AGREEMENT DATE: 2024-12-11 (intesa preliminare, confirmed in AGENS circular 20/03/2025 as the date that became definitively effective upon scioglimento delle riserve on 20/03/2025). Contract validity: 01/01/2024 to 31/12/2026.
    
    SALARY MODEL: conglobated (TOTALE). base_salary per level = tabellare (Sep 2023) + contingenza (frozen since 1992) + TDR (Trattamento Distinto della Retribuzione, 51.65 EUR at par.175) + mensa (16.53 EUR/month, in retribuzione normale per Art. 43) + indennita di funzione (72.30 EUR for par.250, 51.65 EUR for par.230, 0 for all others). Sources: UilTrasporti official salary table PDF (March 2025); Thaler 2022 CCNL summary (contingenza and TDR tables).
    
    SALARY TRANCHES: 3 periods. Period 1 (2024-12-11 to 2025-03-01): Sep 2023 tabellare values. Period 2 (2025-03-01 to 2026-08-01): +60 EUR at par.175, pro-rated. Period 3 (2026-08-01 to null): +100 EUR at par.175 (cumulative +160 EUR at par.175). Confirmed from UilTrasporti table and AGENS circular 20/03/2025.
    
    HOURLY DIVISOR: 195 = 30 x 39 / 6. Art. 15 of the CCNL 23 luglio 1976 (CNEL deposit 735 of the Testo unico 1976-1989): the monthly amount over 30 for the day, the day over the weekly hours / 6 for the hour; the 39 hours are the signed week of the ipotesi 28 November 2015 (art. 27 c. 1, p. 31). Sources still missing: a signed scan of art. 15 of 1976 and of art. 3 of the accordo 27 November 2000 (the hourly base); the CNEL deposits 735 and 728 are typed texts, the 2013 compilation, the COTRAL copy of 2000 and the AMTS copy of the 2004 accordo agree with them.
    
    ADDITIONAL MONTHS: 14 (tredicesima in December + quattordicesima in June). Confirmed from CCNL Art. 40 (tredicesima) and Art. 41 (quattordicesima). Source: Thaler 2022 CCNL summary.
    
    SENIORITY: biennale (24 months), maximum 6 scatti. Per-level amounts (EUR/scatto) confirmed from Thaler 2022 CCNL summary table, all 33 parametri. Note: two pairs share the same scatto amount (par.158 = par.160 = 24.65; par.138 = par.139 = 21.06) — this is as published.
    
    EDR 2024: fixed_allowances per level, code 'EDR_2024', 40 EUR at par.175 riparametrato, from March 2025 with no end date. Intesa 11 dicembre 2024, p. 2 (signed, sha256 82c85994c2c31e26ba424d4d83ea43feb8d6bee975f6ec8eb3dfc5780c8713c4): 'Tale EDR viene erogato per 14 mensilità, non rientra nella retribuzione normale, è comprensivo dell'incidenza su tutti gli istituti diretti, indiretti e differiti di legge e di contratto e non è utile ai fini del trattamento di fine rapporto e della contribuzione del Fondo Priamo.' Modelled: paid in the 13th and 14th months (14 mensilità); out of the TFR and the Priamo base (tfr_relevant false); out of the hourly base of overtime and supplements (hourly_base_excluded), the travel quota (bands_excluded) and the quota of a holiday on Sunday (excluded); out of the daily quota of sickness, injury and other insured absences (absence_relevant false): neither deducted nor topped up, paid whole like Logistica's EDR 2021, also through maternity, parental leave and sickness past 180 days (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'comprensivo dell'incidenza su tutti gli istituti' could also mean the absent days lose their EDR share without top-up; paying it whole is the more favourable reading). Out of the monthly pay of the indemnity of the leave and permits left at the termination and of the notice indemnity (indemnity_relevant false; the file states neither a notice band nor a leave termination basis yet, so the engine computes neither indemnity for this CCNL today). Residual of the engine: an unpaid absence, deducted on the hourly base, does not deduct it (same amounts a day, to the worker's favour).
    
    TRATTAMENTO INTEGRATIVO: intesa 11 dicembre 2024, p. 2 punto 3 (signed, sha256 82c85994c2c31e26ba424d4d83ea43feb8d6bee975f6ec8eb3dfc5780c8713c4): 'Al raggiungimento dei predetti accordi è condizionata l'erogazione di una quota del trattamento economico complessivo nella misura di Euro 40 mensili lordi. Tale trattamento, erogato per 12 mesi, non fa parte della retribuzione normale, è comprensivo dell'incidenza su tutti gli istituti diretti, indiretti e differiti di legge e di contratto e non è utile ai fini del trattamento di fine rapporto. In caso di mancato raggiungimento dell'accordo, con decorrenza 1° gennaio 2026, sarà riconosciuto il 50% dell'importo indicato al capoverso precedente. Resta facoltà delle parti a livello aziendale di convertire tale importo in 2 giornate di permesso retribuito.' Modelled as two flat fixed allowances chosen by EmployerProfile.options['integrative_treatment']: TRATT_INTEGRATIVO 40 EUR (company_agreement) and TRATT_INTEGRATIVO_50 20 EUR from 1 January 2026 (no_agreement, the default, with a non-blocking notice); paid_leave pays neither. 12 payments a year (not in the 13th and 14th months), with no end date; out of the TFR and of every quota and indemnity like the EDR 2024. Residuals: the 2 paid days off of paid_leave are not accrued by the engine (the caller records them; a termination does not pay them), and the caller states company_agreement from the month the company agreement takes effect.
    
    APPRENTICESHIP: CCNL Art. 36-bis (apprendistato professionalizzante). No wage reduction: the apprentice earns 100% of the destination parametro from day one; the track therefore covers every parametro. Source: Art. 36-bis per AGENS circular 20/03/2025.
    
    LEVELS: 33 parametri from 100 to 250. The CCNL classification assigns one or more job profiles per parametro; this file models one level per parametro as the economic unit. Descriptions are representative summaries; multiple job profiles exist at each parametro.
    
    APPRENTICE SENIORITY (Art. 22 Contratto di apprendistato professionalizzante, cc. 9-10, p. 150 of the CCNL TPL testo integrato published by AMT Genova, https://www.amt.genova.it/amt/accordi_aziendali/CCNL_TPL_integrato.pdf, sha256 288cec0840b850299ce1f5b65ae9b57dd7b338aac2d1bca742f71c71f543ee36): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità di servizio, con esclusione dei primi 24 mesi ai soli fini della maturazione degli aumenti periodici di anzianità. 10. Agli apprendisti spettano il trattamento economico [...] secondo quanto previsto dai singoli CCNL.' Reading: the apprentice matures the aumenti periodici after the first 24 months and is paid them at the amounts of the level (seniority_increments.apprentice_level_amount); the exclusion of the first 24 months is in the months the caller states in Employment.seniority.
    
    INPS: the TPL companies are classified in the industria, c.s.c. 1.15.01 and 1.15.03 (INPS circ. 27/2016 p. 7: the companies 'sia pubbliche che private' of the autofiloferrotranviari and inland navigation services), and read the 2026 and 2027 industria rates with these changes. Outside the cassa integrazione guadagni, they pay the Fondo di solidarietà per il personale delle aziende di trasporto pubblico (art. 26 D.Lgs. 148/2015, circ. 27/2016 p. 3) in place of CIGO, CIGS and FIS (the assegno of the fund covers the ordinary and the extraordinary causes, circ. 38/2024 p. 6): 0.50%, two thirds employer and one third worker, at every headcount, every employee but the dirigenti (circ. 38/2024 p. 4; parameters.solidarity_fund). Sickness: since 1 January 2005 the INPS sickness treatment of the workers of R.D. 148/1931 follows the industria (L. 311/2004 art. 1 c. 148): the operai are covered and pay the 2.22% (at the industria level since L. 488/1999 art. 49 c. 4), the impiegati are not covered and pay no sickness contribution (INPS circ. 102/2005 pp. 2-3), so the run reads the INPS qualifica of the worker (Employment.category, operaio or impiegato: the CCNL levels name none); the employer-paid treatment of the CCNL does not exempt the operai, as D.L. 112/2008 art. 20 c. 1-bis charges the contribution from 1 May 2011 to the employers who pay the treatment themselves. Public ownership: no rate depends on it in 2026; the companies of the State, of public bodies and of local bodies privatised or of mixed capital pay maternity and the operai sickness from 2009 (D.L. 112/2008 art. 20 c. 2); no source read gives them a NASpI, CUAF or maternity rate of their own: they are the industria ones. IVS 33% (23.81 employer, 9.19 worker), the FPLD with the separate account of the autoferrotranvieri (INPS circ. 134/2019 p. 6). The 32.65% of the gestioni governative or regionali with c.a. 3G (same circular, p. 7) is the rate of the contribuzione correlata of their staff hired after 1995, not a rate of the pay, and no current source gives such employers a different rate: they read the ordinary rates (maintainer decision of 2026-12-06 (general criterion: closest existing input for a rare case)).
    
    TIME SUPPLEMENTS: art. 11 of the CCNL 12 marzo 1980 (art. 17 of the Testo unico, CNEL deposit 735): overtime 10%, lavoro festivo (holidays and the missed rest day) 20%, night (22 to 5) 20% in rotating shifts and 30% outside them since 1 January 1984 (10% and 15% before), cumulable, on the hourly quota of the retribuzione normale (art. 3 of 2000, CNEL deposit 728: every element of the level, the seniority and the fixed allowances but the EDR 2024) increased by the ratei of the 13th and 14th months; hourly quota the monthly pay over 30 x the weekly hours / 6 (art. 15 of 1976): 195 for 39 hours, the divisor of a company week in week_divisors. The guardiani di notte take no night maggiorazione (state no night hours for them). The 50% of the hours not worked on a rest day worked short of the normal day and the indemnity for a rest day lost for good are stated by the caller.
    
    WORKER CATEGORY: the INPS rates and sickness cover read the qualifica (operaio or impiegato), and the classification of the CCNL 27 novembre 2000 (art. 2, profiles and parametri, pp. 72-76; derivation tables E.1/1-E.1/4, pp. 83-85) names areas and profiles, not qualifiche. The old qualifiche of the derivation tables, with art. 4/A.2 (personale operaio) and 4/A.3 (impiegati tecnici ed amministrativi) of 1976 (p. 7), settle the category only where a parametro holds the profiles of one area: 155 is only the operatore qualificato di ufficio (parametro 2°) of the area amministrazione e servizi (old segretario, operatore CED): impiegato; 160 is only the operatore qualificato (parametro 2°) of the area manutenzione, impianti e officine (old 'operaio qualificato'): operaio. Every other parametro mixes areas (130: operatore di ufficio and operatore di manutenzione; 140: operatore di esercizio, capo treno, operatore qualificato di ufficio and di manutenzione; 175: operatore di esercizio and collaboratore di ufficio) or holds the esercizio staff, whose qualifica the CCNL and the INPS sources read do not state, or area 1, whose workers the company names quadri (CCNL 27 novembre 2000 art. 2 lett. A punto 8, p. 70): the request states Employment.category for them.
    
    TRASFERTA: art. 20 of the CCNL 23 luglio 1976 (ASSTRA companies, ex Federtrasporti) pays shares of the quota giornaliera of the retribuzione normale (monthly pay over 30): diaria parziale 15% and intera 50% past 7 and 12 hours away in the road services, 4 and 7 in rail (EmployerProfile.subsector 'ferrovie'), 5 and 8 in inland navigation ('navigazione'), plus the pernottazione 40% on a night away. Art. 20/B (ANAV companies, ex ANAC, subsector 'anav') pays 13.27, 26.55 or 39.82 past 7, 14 or 21 hours to the travelling staff, 39.82 a day past 21 hours of mission to the impiegati. An employer stating no sub-sector is priced with the ASSTRA road rule, the general one and the higher, with a notice that does not block the payment (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading)). The diaria ridotta of art. 21, the concorso pasti and the pernottamento indemnity of art. 20/B c. 2 are separate allowances the caller states.
    
    TIME SUPPLEMENTS: the overtime bands and the night, holiday and holiday-night bands are verified on the CNEL deposit 735 (Testo unico 1976-1989, art. 17 with the 1984 raise of the night rates), a typed consolidated text; the signed texts at hand (ipotesi 28 November 2015, accordo 10 May 2022, intesa 11 December 2024 and verbale 20 March 2025) confirm the base and the revaluation of 'lavoro straordinario, festivo e notturno' but do not restate the percentages. RIPOSO stays derived: its rate is the festivo of art. 11, but paying the rest-day hours apart comes from the Accordo nazionale 25 luglio 1997 art. 14, read only in the 2013 compilation. Missing: a signed scan of the CCNL 12 marzo 1980 art. 11, of the CCNL 17 giugno 1982 and of the AN 25 luglio 1997.
    

## Raw data

The contract file this page is generated from: [`agreement/autoferrotranvieri-internavigatori.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/autoferrotranvieri-internavigatori.json).

## Usage example

```python
--8<-- "docs/examples/agreement/autoferrotranvieri-internavigatori/example.py"
```
