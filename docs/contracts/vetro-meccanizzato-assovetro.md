# CCNL Vetro (Industrie) — Settori Meccanizzati (Prime Lavorazioni)

| | |
|---|---|
| **CNEL code** | `B132` |
| **Sector** | vetro industria — settori meccanizzati |
| **Family** | `chimica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2026-04-09 |
| **Workers (est.)** | ~28k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Assovetro
    - Filctem-CGIL
    - Femca-CISL
    - Uiltec-UIL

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

1 documented simplification(s) and 1 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🧑 Manual | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 411 verified / 1 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟡 Needs review | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-04-09 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-07-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-17 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-12 | claude-opus-5-5 (ai) | File-level confidence against the provenance of its payable rules; no value re-read. | flagged | confidence was 'verified' while no payable rule is verified, 35 are assumed and the accrual rule is missing; the review of 2026-09-17 recorded neither the documents it read nor the values it checked. Confidence set to needs_review until the values are read in the signed text. |
| 2026-11-13 | claude-opus-5-5 (ai) | Signed tables of the renewal of 9 April 2026 (FILCTEM, PDF p. 3, scanned, read on the image) and art. TEM of the renewal (p. 16). | corrected | Added the minimums of October 2026, January 2027, June 2027 and July 2028; the January 2026 column matches the file; the Ipo of positions 2 and 3, never modelled, is now a limitation. |
| 2026-11-13 | claude-opus-5-5 (ai) | Tabella 'A' of the signed tables of 9 April 2026 (FILCTEM, p. 3) and art. 35 of the coordinated text (CNEL 135749, PDF p. 109), scanned pages read on the images. | corrected | Added the levels of positions 2 and 3 (Min. + Ipo); sourced the seniority increments from art. 35, which the renewals do not amend; limitations organizational_positions and seniority_assumed_constant removed. |
| 2026-11-16 | claude-opus-5-5 (ai) | The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256. | corrected | Sourced: parameters.accrual_rule. |
| 2026-12-04 | claude-opus-5-5 (ai) | Minimi of Tabella A (settori meccanizzati), Fonchim rates and the tredicesima: quotes located in the signed texts (CNEL 135749, 192160; rinnovo 9 April 2026; Fonchim scheda 25/03/2026) by sha256 and page. | confirmed | 28 values equal to the signed texts; the 2023-2025 Tabella A read on the page image of the CCNL 21 May 2024 (CNEL 192160, p. 197).<br>Fonchim 1.75% from 2023: 1.50% plus the 0.25% insurance contribution of January 2022 (pp. 20-21). |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[2:holiday], bands[3:rest_day], bands[7:night_holiday_shift_compensatory_rest].<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:sunday]: more sunday bands the engine cannot tell apart; bands[6:sunday]: more sunday bands the engine cannot tell apart; bands[8:day_shift]: more day_shift bands the engine cannot tell apart; bands[9:day_shift]: more day_shift bands the engine cannot tell apart; bands[10:night_shift]: more night_shift bands the engine cannot tell apart; bands[11:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind share applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta diaria against the signed text. | corrected | The file had no travel allowance. |
| 2026-12-05 | claude-opus-5-5 (ai) | Night and night-shift supplements of arts. 19-20 against the signed text. | corrected | The file had no night or shift band. |
| 2026-12-05 | claude-opus-5-5 (ai) | Overtime of art. 19 against the page image of the signed text (CNEL 135749, p. 91). | corrected | The file had no overtime band. |
| 2026-12-05 | claude-opus-5-5 (ai) | Tabelle B, B-bis, C and D as sub-sector levels (maintainer decision of 2026-12-05): minimums of every level and tranche against the signed tables 2023-2025 (text layer, pp. 5-6) and 2026-2028 (page images, pp. 3-4), EDR and superminimo footnotes, increments of art. 35 (CNEL 135749 pp. 110-111, page images) and the categories of the declaratorie (pp. 63-80, 161). | corrected | The file modelled Tabella A only; the tables B, C and D are added as levels of the sub-sectors trasformazione, trasformazione_vetro_piano, soffio and lampade_display, with Tabella A the main table of a run that states none.<br>Tabella B-bis has the amounts of Tabella B with the tranches of 1 April 2024 and 1 July 2025; the 2026 tables print one Tabella B, so the two sub-sectors share the amounts from 1 January 2026.<br>The tranches of 1 January 2027, 1 June 2027 and 1 July 2028 are read on the page images of the 2026 tables; each step is the level 1 step times the parameter of the level.<br>Art. 35 prints no increment for the levels 5A, 6A, 8A of Tabella B and 8A, 9A of Tabella C: recorded as the limitation subsector_a_levels_seniority.<br>Chapter XVII gives the lampade e display sector its own overtime percentages, not modelled: recorded as the limitation lampade_display_overtime. |
| 2026-12-06 | claude-opus-5-5 (ai) | Chapter XVII, art. 19 of the lampade e display (overtime, night, holiday and shift percentages, base, hours paid apart) and art. 15 and 23 (night and festivi), on the page images of CNEL 135749 pp. 159-160, 184-192 and of the text of 21 May 2024 (CNEL 192160) pp. 182-188. Art. 35 and the renewals of 2023 and 2026 searched for the increments of the A levels of Tabelle B and C. | corrected | The LD levels took the general art. 19 bands (18%, 22%, 30%, 50%, 55%, 65%, night 32%, night shift 43,34%); chapter XVII replaces them: modelled as the time supplements of the sub-sector lampade_display and the limitation lampade_display_overtime closed.<br>The 20% band names its base, minimo tabellare and contingenza; the other percentages are on points 1 and 2 of art. 25 'ove non diversamente previsto'.<br>No daytime holiday overtime rate is printed: 60% by the absorption clause; the night holiday overtime 65%.<br>Art. 15 defines the festivo by 'art. 21', the Festività of the former CCNL Lampade (art. 23 heading 'ex art. 21 CCNL Lampade'): the days of art. 23.<br>The 2024 text prints the same percentages (CNEL 192160 p. 188).<br>The weekly thresholds of OT_49 and OT_OLTRE_49 were 8 and 9, read by the engine as hours already worked in the week: a run stating weekly_hours_before paid every overtime hour at 30%. Corrected to 48 and 49 (the 49th hour and the following ones of art. 19).<br>Art. 35 searched again for the levels 5A, 6A, 8A (Tabella B) and 8A, 9A (Tabella C): no row in CNEL 135749 p. 110 nor CNEL 192160 p. 106, no clause in the renewals of 10 February 2023 (CNEL 165070) and 9 April 2026. Closed by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the next row up, the top row as cap; limitation subsector_a_levels_seniority removed. |
| 2026-12-06 | claude-opus-5-5 (ai) | The daily quota of an absence (art. 23, 28 and 40 of CNEL 135749, pp. 96, 100, 113, page images) and the fixed amount per night shift of art. 20 in the general sectors and in the lampade e display (CNEL 135749 pp. 93 and 191, CNEL 192160 pp. 88 and 189, renewal of 10 February 2023 p. 12, renewal of 9 April 2026). Art. 11 of chapter XVII (groups, pp. 161-162). | corrected | No absence rule: a daily quota of 1/26 by maintainer decision of 2026-12-06; the lampade e display quadri, impiegati and qualifiche speciali take the 1/25 of art. 28 (maintainer decision of 2026-12-06: the text is explicit, so the worker-favourable criterion does not apply), as absence_rules_by_category of the sub-sector.<br>The fixed amount per night shift of art. 20 was not modelled: added as a band on top of the night-shift percentage, 5,50 / 6,50 / 7,50 in the general sectors and 3,50 / 4,50 / 5,50 in the lampade e display.<br>The 25-day quota is derived on the Mondays to Saturdays, capped at the monthly pay, for a partial month and the sick days too; level LD_D, whose workers are impiegati or qualifiche speciali (both 1/25, the qualifiche speciali following the impiegati, pp. 161-162), is impiegato in the bundle. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 52 sickness, coordinated CCNL Vetro (CNEL 135749), PDF pp. 121-123 (OCR). | confirmed | Comporto 9/12/16 months over 36 by service; full pay, 70% and 50% bands; operai on net pay with paid waiting days, impiegati and intermedi on gross global pay. |
| 2026-12-17 | claude-opus-5-5 (ai) | Art. 73 and art. 11 of the coordinated text deposited at CNEL (192160) by sha256, OCR of pp. 40-41 and 148-151, for work_rules.notice. | corrected | Art. 73 bands of the first-working tables encoded as derived; the 2026 renewal not checked for art. 73; the other sectors' tables left missing. |
| 2026-12-22 | claude-opus-5-6 (ai) | Fonchim enrolment fee: the fund's manual for the employers 2026 (pp. 6-8), the scheda 'I costi' in force from 1 December 2026 (p. 1) and the circular 3/2026 (p. 1), against Capitolo III of the CCNL (pp. 20-21, page images). | corrected | The enrolment fee of Fonchim, 12 EUR of the employer and 4 of the worker, was not modelled; the fund charges it with the first contribution, the month after the joining. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 52 B) and C) of the coordinated text (CNEL 135749), page images 121-123: the seniority of the three treatments. | corrected | Corrected: 'fino a 3 anni compiuti', 'oltre 3 anni e fino a 6 anni compiuti' and 'oltre 6 anni': 37 and 73 to 36 and 72 months.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 11 of the coordinated text of the 2023 renewal (PDF pp. 40, 44-57), the table of the categories and their declaratorie, read on the page image. | corrected | Art. 11, table: E is 'I-O', E2, D and D2 'I-QS-O'; the file reserved the four positions to operai, so an impiegato was refused.<br>Checked and kept: F, E3 and D3 ('O'), C2, B and B2 ('I'), A and A2 ('Q'); the levels of the tables B, C and D. |
| 2026-12-23 | claude-opus-5-6 (ai) | The Sunday of a worker who rests on another day: arts. 19 (PDF p. 86), 20 (PDF p. 88) and 22 (PDF p. 90). | corrected | The overtime on the Sunday of who rests on another day was paid as festive overtime, 65%. Art. 19 counts as festive the Sunday 'senza riposo compensativo' only: out of the shifts the rate of a weekday, 18%, 22% and 30%, at night 50%; in the shifts 38%, at night 58%, the higher premium absorbing the lower.<br>The ordinary hours of that Sunday had no rate and stopped the run: 10%, and 38% in shifts. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `LD_A` | Tabella D (lampade e display), livello A | € 2,613.65 | 2028-07-01 |
| `LD_B` | Tabella D (lampade e display), livello B | € 2,347.03 | 2028-07-01 |
| `LD_C` | Tabella D (lampade e display), livello C | € 2,120.01 | 2028-07-01 |
| `LD_D` | Tabella D (lampade e display), livello D | € 1,899.12 | 2028-07-01 |
| `LD_E` | Tabella D (lampade e display), livello E | € 1,828.98 | 2028-07-01 |
| `LD_F` | Tabella D (lampade e display), livello F | € 1,697.52 | 2028-07-01 |
| `LD_G` | Tabella D (lampade e display), livello G | € 1,543.99 | 2028-07-01 |
| `LD_H` | Tabella D (lampade e display), livello H | € 1,452.32 | 2028-07-01 |
| `LD_I` | Tabella D (lampade e display), livello I | € 1,410.14 | 2028-07-01 |
| `LD_L` | Tabella D (lampade e display), livello L | € 1,230.28 | 2028-07-01 |
| `SO_9A` | Tabella C (soffio, mano e semiautomatiche), livello 9A | € 2,636.40 | 2028-07-01 |
| `SO_9` | Tabella C (soffio, mano e semiautomatiche), livello 9 | € 2,560.08 | 2028-07-01 |
| `SO_8A` | Tabella C (soffio, mano e semiautomatiche), livello 8A | € 2,306.05 | 2028-07-01 |
| `SO_8` | Tabella C (soffio, mano e semiautomatiche), livello 8 | € 2,282.43 | 2028-07-01 |
| `SO_7` | Tabella C (soffio, mano e semiautomatiche), livello 7 | € 2,001.65 | 2028-07-01 |
| `SO_6` | Tabella C (soffio, mano e semiautomatiche), livello 6 | € 1,886.99 | 2028-07-01 |
| `SO_5` | Tabella C (soffio, mano e semiautomatiche), livello 5 | € 1,720.39 | 2028-07-01 |
| `SO_4` | Tabella C (soffio, mano e semiautomatiche), livello 4 | € 1,582.26 | 2028-07-01 |
| `SO_3` | Tabella C (soffio, mano e semiautomatiche), livello 3 | € 1,477.63 | 2028-07-01 |
| `SO_2` | Tabella C (soffio, mano e semiautomatiche), livello 2 | € 1,376.34 | 2028-07-01 |
| `SO_1` | Tabella C (soffio, mano e semiautomatiche), livello 1 | € 1,274.31 | 2028-07-01 |
| `TR_8A` | Tabella B (trasformazione), livello 8A | € 2,636.40 | 2028-07-01 |
| `TR_8` | Tabella B (trasformazione), livello 8 | € 2,560.08 | 2028-07-01 |
| `TR_7` | Tabella B (trasformazione), livello 7 | € 2,282.43 | 2028-07-01 |
| `TR_6A` | Tabella B (trasformazione), livello 6A | € 2,051.41 | 2028-07-01 |
| `TR_6` | Tabella B (trasformazione), livello 6 | € 2,001.65 | 2028-07-01 |
| `TR_5A` | Tabella B (trasformazione), livello 5A | € 1,937.01 | 2028-07-01 |
| `TR_5` | Tabella B (trasformazione), livello 5 | € 1,872.45 | 2028-07-01 |
| `TR_4` | Tabella B (trasformazione), livello 4 | € 1,707.06 | 2028-07-01 |
| `TR_3` | Tabella B (trasformazione), livello 3 | € 1,592.70 | 2028-07-01 |
| `TR_2` | Tabella B (trasformazione), livello 2 | € 1,428.38 | 2028-07-01 |
| `TR_1` | Tabella B (trasformazione), livello 1 | € 1,274.31 | 2028-07-01 |
| `A2` | Livello A, posizione organizzativa 2 | € 3,168.65 | 2028-07-01 |
| `A` | Livello A — base | € 3,092.19 | 2028-07-01 |
| `B2` | Livello B, posizione organizzativa 2 | € 2,882.39 | 2028-07-01 |
| `B` | Livello B — base | € 2,810.56 | 2028-07-01 |
| `C2` | Livello C, posizione organizzativa 2 | € 2,574.94 | 2028-07-01 |
| `C` | Livello C — base | € 2,523.93 | 2028-07-01 |
| `D3` | Livello D, posizione organizzativa 3 | € 2,458.76 | 2028-07-01 |
| `D2` | Livello D, posizione organizzativa 2 | € 2,394.21 | 2028-07-01 |
| `D` | Livello D — base | € 2,225.92 | 2028-07-01 |
| `E3` | Livello E, posizione organizzativa 3 | € 2,154.87 | 2028-07-01 |
| `E2` | Livello E, posizione organizzativa 2 | € 2,109.83 | 2028-07-01 |
| `E` | Livello E — base | € 1,943.33 | 2028-07-01 |
| `F` | Livello F — base | € 1,792.09 | 2028-07-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 17.56 |
| `B` | € 16.53 |
| `C` | € 14.98 |
| `D` | € 12.91 |
| `E` | € 10.33 |
| `F` | € 8.26 |
| `E2` | € 12.39 |
| `E3` | € 12.39 |
| `D2` | € 13.94 |
| `D3` | € 13.94 |
| `C2` | € 14.98 |
| `B2` | € 16.53 |
| `A2` | € 17.56 |
| `TR_1` | € 8.26 |
| `TR_2` | € 10.33 |
| `TR_3` | € 12.39 |
| `TR_4` | € 12.91 |
| `TR_5` | € 13.94 |
| `TR_5A` | € 14.98 |
| `TR_6` | € 14.98 |
| `TR_6A` | € 16.53 |
| `TR_7` | € 16.53 |
| `TR_8` | € 17.56 |
| `TR_8A` | € 17.56 |
| `SO_1` | € 8.26 |
| `SO_2` | € 9.30 |
| `SO_3` | € 10.33 |
| `SO_4` | € 12.39 |
| `SO_5` | € 12.65 |
| `SO_6` | € 13.94 |
| `SO_7` | € 14.72 |
| `SO_8` | € 16.53 |
| `SO_8A` | € 17.56 |
| `SO_9` | € 17.56 |
| `SO_9A` | € 17.56 |
| `LD_A` | € 17.56 |
| `LD_B` | € 17.56 |
| `LD_C` | € 16.53 |
| `LD_D` | € 14.46 |
| `LD_E` | € 13.94 |
| `LD_F` | € 12.39 |
| `LD_G` | € 12.39 |
| `LD_H` | € 10.85 |
| `LD_I` | € 10.33 |
| `LD_L` | € 8.26 |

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
    APPRENTICESHIP: not modelled. Under-classification type confirmed (first half: 2 levels below; second half: 1 level below). Total duration not verified from post-2026 source.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Tabelle retributive CCNL Settori meccanizzati Vetro Industrie — KITech | tabella_retributiva | — | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=215) |
| Industrie del Vetro, Lampade e Display — Tabelle retributive 2023-2025 | tabella_retributiva | — | [↗](https://esterinocafasso.it/rubrica-mensile/industrie-del-vetro-lampade-e-display-nuovo-ccnl-diffuse-le-tabelle-dei-minimi-retributivi/) |
| CCNL Vetro Meccanizzato Industria — ilCCNL.it tabelle retributive | tabella_retributiva | — | [↗](https://ilccnl.it/ccnl/vetro---industria/vetro-meccanizzato---industria/tabelleretributive) |
| Accordo di rinnovo CCNL Vetro Industrie 2026-2028 — Assovetro | altro | — | [↗](https://confindustriatoscanacentroecosta.it/ccnl-vetro-industria-ipotesi-di-accordo-e-nuovi-minimi-tabellari/) |
| CCNL vetro e lampade, rinnovo 9 aprile 2026 (Assovetro, Filctem, Femca, Uiltec), tabelle retributive firmate | associazione | 2026-04-09 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/vetro_lampade/260409_VETRO_RINNOVO_ACCORDO_2026-2028_TABELLE.pdf) |
| CCNL vetro, lampade e display, testo coordinato sottoscritto (deposito CNEL, accordo 135749) | cnel | — | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/135749) |
| CCNL vetro e lampade, rinnovo 10 febbraio 2023 (Assovetro, Filctem, Femca, Uiltec), tabelle retributive 2023-2025 firmate | associazione | — | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/vetro_lampade/230224_VETRO_RINNOVO%20ACCORDO%20CCNL%20tabelle%20retributive%202023-2025.pdf) |

??? note "Coverage notes"
    SALARY MODEL: split — base_salary = minimo tabellare (paga base); fixed_allowance TER = Terzo Elemento della Retribuzione (EDR, 10.33 EUR, frozen). Sources: esterinocafasso.it for 2023-03-01 / 2024-01-01 / 2025-04-01 periods; kitech.it + ilccnl.it for 2026-01-01.
    
    HOURLY_DIVISOR: 173 — confirmed by ilccnl.it tabelle retributive (divisore orario column, 2026-01-01). Back-check D1: (2080.92+10.33)/173 = 12.09 EUR/h.
    
    FONCHIM: employer contribution 1.5%, raised by 0.5% to 2.0% from 1 January 2027 by the renewal of 9 April 2026 (source: Confindustria Toscana Centro e Costa summary of the ipotesi di accordo). No employee minimum is bundled.
    
    POSITIONS (Tabella 'A', signed tables of 9 April 2026, p. 3): levels E2, E3, D2, D3, C2, B2 and A2 are the organisational positions above the first, paid the Min. of the category plus the Ipo of the position, from January 2026; their increments follow art. 35 (D2-D3 13,94, E2-E3 12,39). A change of position keeps the increments accrued (art. 35 c. 4-5): not modelled, state the seniority amounts as individual elements.
    
    CATEGORIES (art. 11, PDF p. 40): the positions E and E2, D and D2 hold more than one qualifica (E impiegati and operai; E2, D and D2 the qualifica speciale too), so Employment.category states the worker's; F, E3 and D3 are operai only. A qualifica speciale states Employment.roles 'qualifica_speciale'. Without the category the general INPS rate applies, the INPS share of a sickness is left out and an issue asks for it.
    
    SUB-SECTORS (maintainer decision of 2026-12-05): Tabella 'A' (settori meccanizzati, levels F to A and the positions E2, E3, D2, D3, C2, B2, A2) is the main table and names no sub-sector: a run without EmployerProfile.subsector is priced on it. Tabelle 'B', 'C' and 'D' are levels of their sub-sector, selected by EmployerProfile.subsector: 'trasformazione' (Tabella B, seconde lavorazioni del vetro, levels TR_1 to TR_8A), 'trasformazione_vetro_piano' (Tabella B-bis of 2023-2025, the same levels and amounts with the tranches of 1 April 2024 and 1 July 2025; the 2026 tables print one Tabella B for every seconda lavorazione, so the two sub-sectors share the amounts from 1 January 2026), 'soffio' (Tabella C, settori a soffio, a mano e con macchine semi-automatiche, levels SO_1 to SO_9A) and 'lampade_display' (Tabella D, levels LD_L to LD_A). Sources: signed tables 2023-2025 pp. 5-6 and 2026-2028 pp. 3-4 (FILCTEM), art. 35 of the CNEL text 135749 pp. 110-111 for the increments. Tabelle B and C carry the EDR of 10,33 (TER) on every level and a superminimo on the level 1 minimum (5,16; Tabella C 5,28 from 1 January 2026); Tabella D has neither note. A level whose declaratoria admits more than one group has no category: the caller declares Employment.category.
    
    SUB-SECTOR A LEVELS, INCREMENTS: art. 35 (CNEL 135749, p. 110; the same table in CNEL 192160, p. 106) prints the biennial increment of the levels 1 to 8 of the trasformazione and 1 to 9 of the soffio sectors only; the levels 5A, 6A, 8A of Tabella B and 8A, 9A of Tabella C have no row, and the renewals of 10 February 2023 (CNEL 165070) and 9 April 2026 add none. By maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): an A level ranks above the level of its number (parameters 152 > 147, 161 > 157, 207 > 201 in Tabella B; 181 > 179, 207 > 201 in Tabella C), so it takes the increment of the next row up, the top row where none is higher: TR_5A 14,98 (row 6), TR_6A 16,53 (row 7), TR_8A 17,56 (row 8), SO_8A 17,56 (row 9), SO_9A 17,56 (row 9). The reading of the row of the same number would pay 1,04 (5A), 1,55 (6A) and 1,03 (SO_8A) less per increment.
    
    LAMPADE E DISPLAY, OWN RULES: chapter XVII of the CCNL (CNEL 135749, p. 159; the same in the text of 21 May 2024, CNEL 192160, pp. 182-188) makes the articles 15-24 of its chapter VIII 'integralmente sostitutive' of the general ones (p. 184). Its art. 19 (pp. 189-190) is modelled as the time supplements of the sub-sector lampade_display (work_rules.subsector_rules), which replace the general bands for its levels: overtime 20% from the 41st to the 48th weekly hour on minimo and contingenza, 26% beyond, 50% night, 60% on a festivo by day (the higher absorbs the lower), 65% night on a festivo; ordinary hours 60% on a festivo or the compensatory rest day (paid besides the monthly pay), 15% Sunday with compensatory rest, 38% night, 41,5% night shift, 5% day shift, 45% Sunday night shift; the other bands on the hourly quota of points 1 and 2 of art. 25. The festivi are those of art. 23 of the chapter (Sundays or compensatory rest days and the holidays): art. 15 cites 'art. 21', the Festività of the former CCNL Lampade. Art. 20 pays a fixed amount per night shift (U_NIGHT_SHIFT_FIXED). Not modelled, as for the other sectors: the averaged hours of art. 15 (10% on minimo and contingenza) and the discontinui of art. 18, whose hours the caller states as overtime only when the text makes them so.
    
    DAILY QUOTA OF AN ABSENCE AND NIGHT SHIFTS: the CCNL sets no daily quota of an absence for the general sectors (art. 28: hourly pay over 173; 1/25 in art. 23 and art. 40 for a day paid on top of the month): by maintainer decision of 2026-12-06, following the decisions for Legno-lapidei artigianato (2026-12-05) and Materiali da costruzione Confapi (2026-12-06): a day of absence is the monthly pay over 26. Art. 28 of the lampade e display prices a day of the stipendio of groups 1) and 2) (quadri, impiegati, qualifiche speciali) at 1/25, by maintainer decision of 2026-12-06 (the text is explicit, so the worker-favourable criterion does not apply): a 25th per Monday to Saturday, capped at the monthly pay, for a partial month, a sick day and an unpaid absence. Level D (impiegati and qualifiche speciali only, art. 11 p. 161) is impiegato in the bundle; the qualifiche speciali follow the impiegati where their rules are silent (p. 162). Art. 20 pays a fixed amount for each night shift of at least 6 hours, on top of the percentage: 5,50 / 6,50 (1.9.2022) / 7,50 (1.1.2025) in the general sectors, 3,50 / 4,50 / 5,50 on the same dates in the lampade e display (CNEL 192160 pp. 88 and 189; renewal of 10 February 2023).
    

## Raw data

The contract file this page is generated from: [`agreement/vetro-meccanizzato-assovetro.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/vetro-meccanizzato-assovetro.json).

## Usage example

```python
--8<-- "docs/examples/agreement/vetro-meccanizzato-assovetro/example.py"
```
