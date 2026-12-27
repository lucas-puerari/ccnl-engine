# CCNL Istituzioni e Servizi Socio-Assistenziali (ANASTE)

| | |
|---|---|
| **CNEL code** | `T131` |
| **Sector** | servizi socio-assistenziali |
| **Family** | `socio-sanitario` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2026-10-09 |
| **Workers (est.)** | ~120k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - ANASTE
    - CIU-Unionquadri
    - SNALV Confsal
    - Confsal
    - CSE
    - CSE Sanità
    - CSE Fulscam
    - CONFELP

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
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🟢 Verified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 85 verified / 3 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-10-09 |
| **Last review** | 2026-12-27 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 74 - Tredicesima mensilità (p. 57): "4. Le frazioni di mese pari o superiori ai 15 giorni saranno considerate come mese intero.". Match: at_least 15. The quattordicesima differs: Art. 75: no separate 14th; an equivalent amount is already included in the minimo conglobato of art. 68, so no fraction rule applies to it. |
| 2026-11-07 | claude-opus-5-5 (ai) | Art. 69 of the CCNL ANASTE 2026-2028 signed 9 October 2026: the tabellare from 1 October 2026, 1 January 2027 and 1 January 2028 (p. 64, page image). | corrected | Three tranches of the 2026-2028 renewal; the 'tabellare vigente' column equals the August 2025 values of the file. |
| 2026-11-08 | claude-opus-5-5 (ai) | The monthly values of the levels against the primary tables (text layer). | confirmed | 52 values found verbatim on the cited pages and marked verified; 6 left as they were (derived or not on a text page). |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 70(2), p. 55: automatic absorption of the nurse allowance against individual excess. | confirmed | The EUR 155 allowance for twelve months applies only to qualified nurses and is absorbed up to concurrence by individual pay exceeding the minimum. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 70 c. 2 (p. 55), the declaratorie of levels 6 and 7 (p. 31), artt. 68, 74, 75 and 99 of the CCNL ANASTE 2023-2025. | confirmed | Art. 70 c. 2: 155 EUR a month for 12 months to the staff 'con qualifica e mansioni di infermiere', absorbable by an individual pay above the CCNL; no starting date of its own.<br>The infermiere is named in the declaratorie of levels 6 and 7; art. 99 does not exclude the allowance from the TFR. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 45(23), PDF p. 43: holiday top-up during compulsory maternity. | confirmed | Verified the quoted clause against the cached PDF; encoded only the compulsory maternity holiday target. |
| 2026-11-08 | gpt-6-sol (ai) | The maternity holiday clause against the encoding, by a separate model session. | corrected | Confirmed the 100% target net of the INPS share on the holidays of the compulsory leave.<br>Recorded as limitation maternity_holiday_scope: the Sunday holidays, the patron saint and 4 October, the 20% of the 13th in the compulsory absence; the publication date of the consolidated text corrected to 3 November 2025. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 45(23), cached consolidated PDF p. 43; local holiday listing in the same agreement. | corrected | Compulsory maternity holiday integration reaches 100% daily pay; the patron saint is a contractual holiday. The 20% thirteenth-month share is still unmodelled. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night_shift], bands[1:night], bands[2:holiday], bands[3:holiday_compensatory_rest], bands[4:sunday], bands[5:night_holiday], travel. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (Art. 27, comma 14, PDF p. 25): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant INDENNITA_FUNZIONE = false: La percentuale riguarda solo il minimo conglobato; indennità quadri esterna e non spettante ai livelli apprendibili.<br>apprenticeship_pct_relevant INDENNITA_PROFESSIONALE_INFERMIERI = false: Il profilo infermiere è espressamente escluso dall’apprendistato (art. 27 c. 4): indennità non dovuta.<br>Clause: 14. Il trattamento economico dell’apprendista è determinato in percentuale rispetto al minimo contrattuale mensile
conglobato previsto dall’art. 68 del presente CCNL, con riferimento al livello di inquadramento della qualifica da
conseguire, secondo le seguenti progressioni: |
| 2026-11-16 | claude-opus-5-5 (ai) | Art. 45 c. 23 and art. 55 cc. 1 and 5, read in the 2025 text by sha256 and checked against the text signed on 9 October 2026 (sha256 e02bac8a5fd3587d63518dda5547adf4ac1e01ea835c3cc23703506c47bfb381, PDF pp. 51, 55). | corrected | Applied: the 13th of the compulsory maternity leave at 20% (decision of the maintainer of 2026-11-16: a share only where the CCNL states it).<br>The Sunday holiday is paid by art. 55 c. 5 and 4 October is not a holiday of the CCNL: the existing model holds. |
| 2026-11-28 | claude-opus-5-5 (ai) | The holiday clauses of sickness, injury and maternity against L. 260/1949 as amended by L. 151/2025: open or closed list of festività. | corrected | 4 October covered from 2026 by 1 holiday clauses that name the festività without a closed list. |
| 2026-12-11 | claude-opus-5-5 (ai) | Notice article and adjacent PDF pages compared against the agreement level codes and dated sources. | confirmed | The 2026 signed text supersedes the older source. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: art. 77 of the CCNL 2026-2028, PDF p. 67, and art. 77 of the CCNL 2023-2025, PDF p. 58 (page images). | corrected | Night overtime on a holiday was 60%, cited to a text that does not have it: 50%, the larger of the two premiums that art. 77 c. 6 does not add up.<br>Overtime on a Sunday with the weekly rest on another day took the 25% of a weekday: art. 77 c. 5 c) names the Sunday, 50%, by day and at night.<br>25%, 40% and 50% match the text. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>The later agreement of 16 September 2026 is also in the window: its tranches are measured on the minimo before the first of the two. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 65 cc. 3-4, 66 and 67, PDF pp. 62, on the page images: the pay of a work injury. | corrected | Art. 65 c. 3 brings the pay of a work injury to 100% and art. 66 has the employer advance the INAIL indemnity: neither was in the file, and a work injury was paid the measures of the law alone. The CCNL of 2023-2025 has the same words. |
| 2026-12-24 | claude-opus-5-6 (ai) | The working week and the hourly divisor, PDF pages 44 and 63, on the page images. | corrected | The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 38 hours. |
| 2026-12-27 | claude-opus-5-6 (ai) | Pay on the page images and the text layer: arts. 22, 27, 29, 68 to 75 and 88 of the text of 9 October 2026 (PDF pp. 24-25, 35-40, 63-66, 72), arts. 22, 68 to 75 of the coordinated text of 2023-2025 (PDF pp. 18-20, 54-57) and the two scanned pages of the Verbale integrativo of 16 December 2025 (sha256 c5985389bb8c2643f4122ddc8749273713e93d7bac946d06ce6794452981b4ba). | corrected | The minimo of level 1 before August 2025 was set equal to the one after: it is 1,224.94, as the Verbale integrativo of 16 December 2025 prints; the increment of level 1 was therefore measured as zero, 70.49 a month.<br>The professional allowance of the nurses was missing at level 8, whose jobs name the infermiere who coordinates a complex unit: 155.00 a month.<br>The same allowance was in the hour of the supplements: art. 68 does not list it, 0.95 an hour at level 6.<br>The quadri had the 32-month apprenticeship of levels 6 to 10: art. 22 lists none for them.<br>The increments count the service after the age of 18 only.<br>The renewal of 16 September 2026 was not among the renewals. The signatories were those of another contract. |
| 2026-12-27 | claude-opus-5-6 (ai) | Hours and holidays: arts. 38 to 44, 55, 56, 77 and 78 of the text of 9 October 2026 (PDF pp. 44-48, 55-56, 66-67), with the same articles of the coordinated text of 2023-2025. | corrected | A holiday worked without a further rest paid the 15% alone: art. 55 c. 4 pays the hours again, 76.20 for eight hours at level 4.<br>The premiums were dated 1 January 2026; the CCNL 2023-2025 has the same.<br>The supplementary hours (15%), the elastic increase (8%), the night of a Sunday (25%), the bank of hours, the 26 hours of ROL and the twelfths of the ferie were missing.<br>Easter Monday was missing among the holidays: it falls on a weekly rest day of who rests on Monday, and a rest is owed. |
| 2026-12-27 | claude-opus-5-6 (ai) | Sickness: arts. 62, 63, 66 and 67 of the text of 9 October 2026 (PDF pp. 60-62), against arts. 62 to 64 of the coordinated text of 2023-2025. | corrected | The file paid every sick day whole: the first 20 of the calendar year are at 90%, 60.08 for ten of them at level 4 before October.<br>The waiting days are paid up to 21 a calendar year; past them nothing.<br>The comporto was of 180 days in 36 months: it is of 270 since 2026, the hospital stays and the serious illnesses left out. |
| 2026-12-27 | claude-opus-5-6 (ai) | Arts. 11 to 13, 79, 91, 103 and 104 of the text of 9 October 2026 (PDF pp. 13-15, 67-68, 73-74, 82-83) and art. 104 of the coordinated text of 2023-2025 (PDF p. 73). | corrected | The health fund was missing: 10.00 of the employer and 2.00 of the worker a month, or 16.00 of pay on thirteen payments without the enrolment.<br>The dues of art. 13 have no national rate: the union states it. The pension fund of art. 103 is to be named by 15 November 2026 and has no contribution. |
| 2026-12-27 | claude-opus-5-6 (ai) | Leaves and end of the employment: arts. 22, 45 to 54 bis, 57, 59, 98 and 99 of the text of 9 October 2026 (PDF pp. 25, 49-55, 57-58, 79-81). | corrected | The maternity leave had no top-up to the whole pay for five months: 270.76 for a month of 31 days at level 4.<br>The article of the parents is art. 46 of the text of 2026.<br>Overtime, work on holidays and the indemnity of the ferie were not marked out of the TFR.<br>The leave for gender violence, the hours of study and the notice at the end of an apprenticeship were missing. |
| 2026-12-27 | claude-opus-5-6 (ai) | What the reading by another model led to change, on arts. 2, 41, 44, 45, 54 bis, 62, 70, 73, 78 and 94 of the text of 9 October 2026. Entry written at 11:19. | corrected | A supplementary hour on a weekday night had 15% and not the premium of art. 78: 0.95 an hour less at level 4.<br>The first note dated the minimi of 2027 and 2028 on 1 October: the table and the text say 1 January. |
| 2026-12-27 | gpt-6-sol (ai) | What another model compared with the texts on 27 December 2026, with our values in view as statements to be tried: the CCNL of 9 October 2026 and the coordinated text 2023-2025. The list is of the names of the statements, fixed before each reading. Entry written at 11:22. | corrected | No amount of the pay tables was contradicted by the words of the texts; some digits of the machine reading of the page were damaged and it could not compare them: our values were read on the page images.<br>CORRECTED on its reading: the supplementary hours of a weekday night, paid 15% and not the premium of art. 78 (0.95 an hour at level 4); the note that dated the minimi of 2027 and 2028 on 1 October in place of 1 January; the notes on the sickness INPS denies, the nurses, the hours in debt, the recall in the probation, the lost licence and the training days of the quadri. The corrected statements were read once more.<br>CHOICE, declared in the notes with their size: the new text from 1 January 2026; the first three days of an illness INPS denies (162.22); the hospital cut made up (18.02 a day); the 13th part of the INPS maternity indemnity (104.14 a month); the last thirty days of the gender-violence leave on the employer (1,802.42), for which the clause names no payer; the military recall (1,692.27 a month); the study hours and the health element whole in a part time; the fifteen days of the ROL; the premium of banked overtime by art. 77 against the words, which point to art. 78; the seniority from the age of 18; two quotas on 1 November 2026; the day of receipt in the notice.<br>HELD INCOMPLETE and left so: a study leave is withheld from who resigns within two years; the kept job in a lost licence ends after nine months; the job classification rests on duties and titles the caller answers for.<br>NOT ON THE PAGES it had: the supplementary agreement on level 1 before August 2025, the laws recalled, the rates of INPS and INAIL, the decision on 4 October, hashes and addresses of the sources. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadro: functions of particular importance given on a continuous basis (art. 29) | € 2,252.88 | 2028-01-01 |
| `10` | Livello 10: direttore di struttura | € 2,085.75 | 2028-01-01 |
| `9` | Livello 9: responsabile di area; psicologo with five years in the role and a coordination | € 2,002.57 | 2028-01-01 |
| `8` | Livello 8: professions of level 6 that coordinate a complex unit; psicologo | € 1,871.54 | 2028-01-01 |
| `7` | Livello 7: professions of level 6 that coordinate a simple unit; impiegato amministrativo coordinating an office | € 1,853.92 | 2028-01-01 |
| `6` | Livello 6: assistente sociale, infermiere, educatore professionale, terapista, logopedista, psicomotricista, impiegato di concetto | € 1,794.11 | 2028-01-01 |
| `5` | Livello 5: operatore socio-sanitario with a coordination, assistente infermiere | € 1,731.38 | 2028-01-01 |
| `4` | Livello 4: operatore socio-sanitario, assistente domiciliare with a coordination, impiegato d'ordine, operaio specializzato, cuoco, autista D/C/CQC | € 1,652.10 | 2028-01-01 |
| `3S` | Livello 3 Super: assistente domiciliare e dei servizi tutelari, operatore tecnico dell'assistenza, operatore socio-assistenziale | € 1,612.90 | 2028-01-01 |
| `3` | Livello 3: ausiliario socio-sanitario, operaio qualificato, centralinista, autista generico, bagnino, aiuto cuoco | € 1,573.68 | 2028-01-01 |
| `2` | Livello 2: addetto alla sorveglianza, alla lavanderia, al guardaroba, alla cucina, fattorino, telefonista, operaio generico, portiere | € 1,470.22 | 2028-01-01 |
| `1` | Livello 1: addetto alle pulizie | € 1,370.06 | 2028-01-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 10 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 35.12 |
| `10` | € 33.57 |
| `9` | € 30.99 |
| `8` | € 30.47 |
| `7` | € 29.95 |
| `6` | € 28.92 |
| `5` | € 28.41 |
| `4` | € 27.89 |
| `3S` | € 27.63 |
| `3` | € 27.37 |
| `2` | € 26.86 |
| `1` | € 25.31 |

## Apprenticeship

**professionalizzante_12** (type: `percentage`)  
Destination levels: `5`, `4`, `3S`, `3`, `2`, `1`  
percentage: 1.00

**professionalizzante_32** (type: `percentage`)  
Destination levels: `10`, `9`, `8`, `7`, `6`  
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
| CCNL ANASTE 2026-2028, testo sottoscritto il 9 ottobre 2026 | associazione | 2026-10-09 | [↗](https://www.anaste.com/download/?wpdmdl=11171) |
| CCNL ANASTE 2023-2025, testo coordinato del 3 novembre 2025 (SNALV Confsal) | associazione | 2025-11-03 | [↗](https://snalv.it/docs/anaste25/pdf6.pdf) |
| Verbale integrativo del CCNL ANASTE 2023-2025, 16 dicembre 2025 | associazione | 2025-12-16 | not available |

??? note "Coverage notes"
    TEXTS AND DATES: the CCNL 2026-2028 was signed on 9 October 2026 and runs from 1 January 2026 (art. 2 c. 1, PDF p. 6); its new minimi start on 1 October 2026, 1 January 2027 and 1 January 2028 (art. 70, p. 64). The CCNL 2023-2025, renewed on 23 July 2025, holds the minimi to 30 September 2026. DECLARED READING: every other clause of the new text runs from 1 January 2026, its own date, so a payslip of January to September 2026 already issued under the old text may differ: the old text paid whole the first three days of the first four illnesses of the year and 80% from the 4th to the 20th day, the new one 90% of the first twenty days of the year (6.01 a day at level 4, in both directions).
    
    UNA TANTUM 2025 (art. 71 of the CCNL 2023-2025, consolidated text of 3 November 2025, pp. 55-56): EUR 300, 200 or 100 by hire year to the workers in service on 23 July 2025, reduced for part-time, paid in three instalments with the pay of September, October and November 2025, outside every institute and the TFR. Paid in 2025: no tax year the engine computes. Art. 71 is suppressed in the text 2026-2028: no una tantum for 2026.
    
    CONGLOBATED (art. 69, PDF p. 64): the minimo holds the base wage, the contingenza and the EDR. No separate column.
    
    DIVISORS: the hour over 164 and the day over 26 (art. 68 c. 3, PDF p. 63). The hour and the day count the minimo, the increments and the individual elements that are not absorbable; the indennità professionale of the nurses is out of them, paid for twelve months and named by none of the lists.
    
    ADDITIONAL MONTHS (art. 74, PDF p. 66): the thirteenth only, with December. Art. 75 states that the fourteenth is already in the monthly minimo.
    
    SENIORITY (art. 73, PDF p. 65): an increment every three years, ten at most, from the month after the triennium. The text of 2023 counts it from the age of 18: the words are "per i periodi successivi": the caller states SeniorityFact.birth_date for who was hired younger, else the hire date counts.
    
    LEVEL Q (art. 70, PDF p. 64): indennità di funzione 77.47 a month for thirteen months. No clause makes a quadro an apprentice: the engine refuses it.
    
    LEVEL 1 BEFORE 1 AUGUST 2025: the table of the signed text has no old row; the supplementary agreement gives 1,295.43 with an increase of 70.49, so 1,224.94 is derived. It moves only the increase the 5% tax of the renewals is on.
    
    APPRENTICESHIP (art. 22 cc. 12-15, PDF pp. 24-25): levels 1 to 5 twelve months at 90% for months 1 to 6 and 95% after; levels 6 to 10 thirty-two months at 90% for months 1 to 28 and 95% after; the full pay of the qualification from the end. The first clause of c. 12 says 'fino a 32 mesi' for levels 1 to 5 too, against the 12 months of c. 15: c. 15 sets the duration. DECLARED READING: the increments matured in the apprenticeship are paid whole, not at 90%: 2.79 a month at level 4.
    
    NURSES (art. 70, PDF p. 64): 155.00 a month for twelve months to who has both the qualification and the duties of a nurse, stated as the role 'infermiere', levels 6, 7 and 8: the caller states the role. It is offset against the paid individual elements above the minimo.
    
    HOLIDAYS (art. 55, PDF pp. 55-56): the list is closed and 4 October is not in it. DECLARED READING: 4 October 2026, a Sunday, pays no quota (61.62 at level 4 from October); 1 November and any listed holiday on a Sunday pay one. A holiday on the weekly rest day of another weekday gives a day of rest (cc. 6-7), banked here: who does not give it owes a daily quota, 61.62, that the caller states. The caller states the local patron day.
    
    HOURS (arts. 41, 44, 55, 77 and 78, PDF pp. 46-67): work on a holiday with the compensatory rest has the premium alone, without it the hours too. DECLARED READING: overtime put in the bank pays the premium of art. 77 at once, 2.38 an hour at level 4, not that of art. 78. Supplementary hours have 15% by day; at night, on Sundays and on holidays art. 44 gives them the premiums of art. 78 alone: the caller states them on Sundays and holidays as HolidayWorkEvent, while a supplementary hour on a weekday night is stated as OvertimeKind.SUPPLEMENTARY_NIGHT and takes 25% alone, not 15%: 0.95 more an hour at level 4. DECLARED READING: hours beyond the agreed ones are not in the planned rota, so art. 78 c. 3 b applies rather than the 20% of c. 3 a. The hours only moved by an elastic clause have no premium; those added have 8%.
    
    PERMITS AND FERIE (arts. 40, 41 and 56, PDF pp. 45-46 and 56): 26 working days on a week of six and 26 hours of ROL. The hours in debt at the end of the period are withheld (art. 41, p. 46): the caller states them as an AbsenceEvent. DECLARED READING: fifteen days of a month are a whole month for the ROL as for the ferie (20.64 at level 4); the ROL not taken is paid with June of the year after also without a request to bank it, at most 254.00 at level 4.
    
    SICKNESS (arts. 60-64, PDF pp. 59-62): the caller states a stay in hospital (hospital_stays), the days out of the comporto (excluded_comporto_days), a serious illness, the earlier episodes of the year and of the 36 months, and the convalescence after a stay. DECLARED READINGS: the first three days stay due when INPS denies the illness, which art. 62 c. 8 excludes only "per cause imputabili al lavoratore": for such a cause, or an absence not notified or not certified, the caller states an AbsenceEvent (162.22 for three days at level 4); the cut of the indemnity in hospital is made up (18.02 a day); the probation is not excluded.
    
    PARENTS (art. 46, PDF pp. 49-51): the maternity is topped up to the whole pay for five months, the 13th of the leave paid 'limitatamente all'aliquota corrispondente al 20%', the holidays of the leave to the day over 26. DECLARED READING: the thirteenth part of the INPS indemnity is not set against the top-up, 104.14 a month at level 4, for the employer pays only the 20% of the 13th beside it. 4 October is topped up here as a holiday by law: c. 23 names the festività without the list of art. 55 (L. 151/2025, decision of 2026-11-17). No top-up of the parental leave.
    
    LEAVES THE CALLER STATES: the month's pay runs on through marriage (15 days, art. 48), bereavement (3, art. 49), elections (3, art. 50), family illness (3, art. 51), blood, assemblies (15 hours), union officers (24 or 50 hours), prenatal visits and ECM (40 hours): no event. The marriage leave is of who is not in the probation; the training days a quadro chooses are taken off the ferie (art. 31, PDF p. 41): a LeaveTakenEvent. The days without pay (a sick child, eight days of the union officers, the leaves of arts. 51 and 54, the seven of the contractor of art. 81 c. 2 c) are AbsenceEvent with no_pay_due, and suspends_accrual where the clause stops the seniority. DECLARED READING: the 190 hours of study stay whole in a part time (904.88 a year at level 4 on nineteen hours).
    
    GENDER VIOLENCE (art. 54 bis, PDF p. 55): 120 days in three years at 100% of the fixed pay. The clause does not say who pays. DECLARED READING: INPS pays the 90 of art. 24 D.Lgs. 80/2015 and the employer the thirty after them, 1,802.42 at level 4.
    
    MILITARY RECALL (art. 45, PDF p. 49): the clause keeps the job by the law in force. A recall in the probation suspends it and does not count for the seniority. DECLARED READING: the indemnity of L. 653/1940, advanced by the employer, 1,692.27 a month at level 4.
    
    HEALTH FUND (art. 104, PDF p. 83): 10.00 of the employer and 2.00 of the worker a month for twelve months, quadri excluded; who is not enrolled has 16.00 for thirteen months, in the retribuzione di fatto. The engine pays the element when the caller does not name the fund 'sanita_anaste' in EmployerProfile.contractual_funds. DECLARED READING: the amounts are whole in a part time (8.00 a month of the element on nineteen hours).
    
    UNION DUES (art. 13, PDF p. 14): the text leaves the amount to the union: the caller states Employment.union_dues_amount.
    
    PENSION FUND (art. 103, PDF p. 82): the parties name the fund by 15 November 2026 and set no contribution: the caller names the fund and the shares the worker chose.
    
    TFR (art. 99, PDF pp. 80-81): out of the base the indemnity in place of ferie, the overtime and the work on holidays. DECLARED READING: the premiums of the ordinary hours at night and on Sundays are in it when regular (0.85 of TFR for eight Sunday hours at level 4). C. 5 gives the legal interest from the end of the employment on a late payment: it needs the day of payment and is not computed.
    
    NOTICE (art. 98, PDF pp. 79-80): calendar days, the same for both sides, the indemnity with the ratei of the 13th. DECLARED READINGS: the day of receipt is the first of the notice (56.41 at level 4); who resigns from a fixed term owes it to the term, at most 2,199.96 at level 4.
    
    OF THE LOCAL AGREEMENTS, no national amount: standby (art. 80, PDF p. 68), home care (art. 37 bis, p. 44), residential stays (art. 83), own vehicle (art. 95), second-level elements. The caller states them. Travel (art. 82, p. 69) and a transfer (art. 84) are refunds of documented costs; the quadro moved without the notice of 60 or 80 days (art. 33, p. 41) has those of art. 82.
    
    PERSONAL PAY: the excess kept at a promotion is not absorbable (art. 36, PDF p. 43); hours or a period of higher duties are paid at the higher level (arts. 34 and 35, p. 42) and the pay of origin is kept in a temporary unfitness (art. 37, p. 43): the caller states the level or the element.
    
    LOST LICENCE (art. 94, PDF p. 78): a driver whose licence is taken away keeps the job without pay, an AbsenceEvent of the caller; when he is moved to other duties, the pay is that of those duties.
    
    Evidence of the pay: no payslip, payroll program or official table outside the signed texts confirms the minimi of this CCNL. A second model read the table on the signed text on its own (review 2026-12-27-gpt-anaste-whole-reading). PagheOpen, an independent payroll program without a table of this CCNL, computed INPS, tax, net and TFR on a pay entered by us, so those four totals are compared and the base salary, the gross and the employer cost are not.
    

## Raw data

The contract file this page is generated from: [`agreement/istituzioni-servizi-socio-assistenziali-anaste.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/istituzioni-servizi-socio-assistenziali-anaste.json).

## Usage example

```python
--8<-- "docs/examples/agreement/istituzioni-servizi-socio-assistenziali-anaste/example.py"
```
