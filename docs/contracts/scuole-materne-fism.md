# CCNL Scuole Materne — FISM

| | |
|---|---|
| **CNEL code** | `T271` |
| **Sector** | istruzione privata cattolica per l'infanzia |
| **Family** | `istruzione-formazione` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2025-05-28 |
| **Workers (est.)** | ~30k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - FISM
    - CISL Scuola
    - FLC-CGIL
    - UIL Scuola RUA
    - SNALS-CONFSAL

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
| **Rule provenance** | 106 verified / 1 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-05-28 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2027-09-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 49 Tredicesima mensilità (p. 37): "Le frazioni di mese vengono prese in considerazione solo se superiori a 15 giorni ed in tal caso equiparate ad un mese intero.". Match: more_than 15. |
| 2026-11-07 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 40 values read identically by both readings and equal to the file. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 40, 44, 46 of the CCNL FISM of 28 May 2025 (PDF pp. 32-36, page images) and the economic agreement 2026-2027 (p. 2) for amendments. | confirmed | Art. 46: from 1 September 2025, 15 EUR (levels I-IV) or 20 EUR (V-VIII) a month for 13 payments to the staff with two years of uninterrupted service with the Ente on that day, added to the salario di anzianità of earlier renewals.<br>The agreement of 7 July 2026 does not amend art. 46. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 46 (PDF pp. 35-36) against the encoding of the salario di anzianità, by a separate model session. | corrected | Confirmed the amounts, the date, the 13 payments and the two years of service.<br>Corrected: 'a tutto il personale' does not say whether the apprentice percentage applies: the declaration is removed and the ruleset joins the engine limitation of undeclared apprenticeship components.<br>Flagged: the level held on 1 September 2025 and the continuity with the same Ente are approximations, in the limitation. |
| 2026-11-09 | claude-opus-5-5 (ai) | Frozen balances and fixed pay against Arts. 40, 44, 46 and 49 on scanned PDF pages 32-37. | confirmed | Added on 26 December 2026: this entry had no list of what it checked; the list is taken from its scope and from the change it was recorded with (the note on the seniority and the allowances of art. 46). |
| 2026-11-13 | claude-opus-5-5 (ai) | Artt. 26-27 of the signed FISM CCNL 2024-2027 (PDF pp. 22-23, scanned pages read on the images). | corrected | Replaced the 100% identity track with the art. 27.8 percentages: 90/95/100 by semester for levels I-III, 90 the first year then 100 for levels IV-VIII. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (Art. 27.8 – Trattamento economico, PDF p. 23): the elements the percentage applies to, read in the cited file by sha256 (OCR of the scanned page). | corrected | apprenticeship_pct_relevant SALARIO_ANZIANITA_2025 = false: Il salario matura dopo due anni, quando la retribuzione globale dell’apprendista è già al 100% (o l’apprendistato di 24 mesi è terminato): dovuto intero se spettante.<br>Clause: 27.8 - Trattamento economico
L'apprendista ha diritto, per l'intera durata dell'apprendistato, compresi i periodi di formazione a)
esterna all'azienda, allo stesso trattamento normativo previsto dal presente contratto per i D_
lavoratori della qualifica per la quale egli compie il tirocinio ed allo stesso trattamento retributivo $
così parametrato: S
Durata 24 mesi: QQ
- primo semestre: 90% della  |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday_compensatory_rest], bands[2:sunday], none.shift_work.<br>Left out: travel: kind bands applied by hand. |
| 2026-11-28 | claude-opus-5-5 (ai) | Art. 46 (PDF pp. 35-36, OCR and page images) against the encoding of the salario di anzianità: the level held and the uninterrupted service with the same Ente on 1 September 2025. | corrected | Corrected: the amount follows the level held on 1 September 2025 ('in base al livello di inquadramento alla data del 1° settembre 2025'), not the level of the run; every level carries the 15 EUR and the 20 EUR allowance, each paid to the role that states the group of the level held on that day.<br>Corrected: the two years of 'servizio ininterrotto presso lo stesso Ente' are stated by the same role, not read from the start of the employment period; the hire by 1 September 2023 stays a condition.<br>Resolved the limitation salario_di_anzianita: the preserved balances of earlier renewals are worker facts (IndividualElement). |
| 2026-11-28 | claude-opus-5-5 (ai) | Art. 50 (PDF p. 37) and Art. 93 (PDF p. 56), OCR and page images, for the mission allowance. | corrected | Added: EUR 10 a day for a mission over 8 and up to 24 hours, EUR 20 a day over 24 hours, read on the hours of the whole mission; no distinction between Italy and abroad.<br>Art. 50 states no TFR rule; Art. 93 excludes the refunds and includes the pay of a non-occasional title: the event states tfr_base. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis. | corrected | The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05). |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 88 notice, CCNL FISM 2024-2027, PDF p. 54 (OCR). | confirmed | One, two or three months by level group for both causes; four months on a total closure of the school or of one of its orders. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 51, 56 and 61 (PDF pp. 38, 39 and 42), on the page images: the hourly quota of each week and the overtime. | corrected | The weeks shorter than the one of the general divisor took that divisor with no warning: the hours of overtime, night and holiday work of those workers were underpaid.<br>The overtime was at 35%, 40%, 50% and 60% from an unverified source. Art. 61 d) sets 25% on a weekday, 40% at night, 75% on a holiday and 100% on a holiday at night: weekdays were overpaid, holidays underpaid. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 2, 34, 42, 44 and 56 (PDF pp. 2, 28-29, 33-34 and 39): the start of the contract, what rests on it, and the levels whose staff has a week shorter than 37 hours. | corrected | The contract runs from 1 January 2024 (art. 2), normative part included: the file starts there, no longer on 1 September 2023, and the night and holiday work no longer in 2000. The rules of the contract before are not read.<br>The first column of the pay table is of the contract before, in force from 1 September 2023: art. 42 prints it as the base until 31 May 2025 (p. 33), and it is kept from 1 January 2024 with its own date in the provenance.<br>Added: the levels of each week, for the notice of a week not stated. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>The economic accord of 7 July 2026 is the second biennium of the same CCNL: its tranches are measured on the same minimo. |
| 2026-12-26 | claude-opus-5-6 (ai) | Arts. 12, 20, 23, 25, 51, 60, 61 and 64-78 of the signed text of 28 May 2025, read on the page images: ferie, permits, absences, holidays, sickness, injury, maternity, recall, supplementary work. | corrected | Added: the ferie by leave year, the four former festivities, the bank of overtime, the injury top-up to the 180th day, the 90% of the maternity, the recall, the 15% of the supplementary hours, the 150 hours of study.<br>Corrected: 4 October joins the holidays paid on a Sunday; the 180 days of the sickness limit the pay of the calendar year, and the comporto is of 365 days in three calendar years.<br>The accord of 7 July 2026 amends none of these articles. |
| 2026-12-26 | claude-opus-5-6 (ai) | Arts. 11, 45, 45 bis and 54 with annex 5 of the signed text and arts. 5 and 6 of the accord of 7 July 2026, read on the page images. | corrected | Added: 7.00 euro a month for the health cover from 1 September 2025 and 84.50 a year from 30 June 2026, the 1% of Espero, the welfare of 100 euro, the union dues. |
| 2026-12-26 | claude-opus-5-6 (ai) | Arts. 27.5, 27.9, 82, 88, 90 and 93 and annex 4 of the signed text, read on the page images. | corrected | Added: the notice of who resigns from a fixed term, the two monthly pays of a death, the notice of an intermittent worker, the three days of an apprentice in the probation, the start of the notice after sickness and ferie, the fine up to four hours of the paga base. |
| 2026-12-26 | claude-opus-5-6 (ai) | Art. 46 of the signed texts 2021-2023 (CNEL) and 2024-2027 and art. 48, read on the page images. | corrected | Corrected: 27.00 and 15.00 of the earlier renewals were left to the caller; they are paid by the day of the hire, as is the sum of 2025, which needed a role.<br>Added: the coordination allowance by level and number of sections. |
| 2026-12-26 | claude-opus-5-6 (ai) | The quotes of the survey that the plain text did not hold, each on the image of its page; art. 34 (levels, pp. 27-30), arts. 69 b), 76 and 77 (unpaid leaves, pp. 46 and 49), the 180 days in a row of art. 69 b) 1, the signing days of the two agreements. | corrected | 31 quotes had signs of the OCR in them: they now have the words of the page. No value changed with them.<br>The unpaid year of art. 77 was not in the file: 'Tale periodo non è computabile ad alcun effetto', so a month of it has no pay, no 13th, no ferie and no TFR; at level VI 1,659.55 of pay, 138.30 of 13th and 114.63 of TFR less. The leave after the comporto (art. 69 b) and that of the public offices (art. 76) are the same.<br>The run names the 180 days in a row past which the employer may end the employment; no amount changes.<br>The names of the levels III, IV, VII and VIII said other jobs than the declaratorie; no amount depends on them.<br>The agreement of 7 July 2026 calls itself 'il presente rinnovo': its increments, from September 2026, are of a renewal too. The 5% was already on them, from the table before the renewal of 28 May 2025. |
| 2026-12-26 | gpt-6-sol (ai) | Fifteen questions on the clauses that move money, on the text of 70 pages alone (the OCR of the two agreements and of the pages of the three older texts), without our values nor our readings. The pages with the signatories were left out. The answers were compared with the file by claude-opus-5-6, each difference on the image of the page. | flagged | It finds the same minimi at the three dates, weeks, divisors, notices, premiums, 13th, ferie, coordination allowances, apprentice percentages, travel, welfare and 62.00 of seniority for a teacher hired in 2016.<br>15.00 to who was hired from 2 September 2021 to 31 August 2023: it finds the table of the text of 2021-2023 (p. 31) with no condition and the clause with two years of service, and gives the clause precedence. The file takes the table, for the worker.<br>27.00 to who was hired in 2017 and 2018: it prefers it, and says the text of 2016-2018 can be read without. For who was hired on 31 December 2018 itself the table has no row ('Prima del 31/12/2018', 'dal 01/01/2019'): the file pays 15.00 and not 27.00.<br>Death: it reads two months at every level; it did not have art. 2122 c.c., for which the levels VII and VIII keep three.<br>An illness over two calendar years: it prefers 180 days in each year, as the file, and says that 'secondo le indicazioni INPS' leaves it open.<br>A fixed term of exactly three months: it reads 'superiore a tre mesi' and leaves it out of the health fund; the file has it in, as it is not 'inferiore a tre mesi' either.<br>4 October: the pages do not name it. The file has it as a holiday by the law of 2025. |
| 2026-12-26 | claude-opus-5-6 (ai) | The points on which the blind reading differs, on the images of the pages (arts. 68 to 71, p. 45 to 47; 88 to 90, pp. 54 and 55; 93, p. 56; art. 46 of 2021-2023, p. 32; art. 6 of the accord of 7 July 2026, p. 6). The articles no row cites, on the OCR and four of them on the page. | corrected | No amount changed.<br>Arts. 62, 68, 71 and 89 were in no row: a rest day, the leave of the polling stations left to the law, the right to a part time and the lower duties of who is unfit; none sets a sum.<br>The unpaid leave after the comporto accrues no TFR in the file; the text gives 'la sola conservazione del posto' and art. 93 does not name it. Declared in the coverage notes: 114.63 a month at level VI.<br>A term first agreed for less than three months and made longer is out of the health fund and the run has it in: 7.74 a month of employer cost, now in the coverage notes. |
| 2026-12-26 | gpt-6-sol (ai) | Reading by a separate model on the text of the pages (OCR; names and signatures left out), in three packets. The first, of fifteen questions, and the second, of nine, had neither the values nor the readings of the file. The third had four more questions, answered first, and then the notes of the file one by one against the pages: that last part is not blind. The answers were compared with the file by claude-opus-5-6. | corrected | No wrong amount of pay found. The same as the file: the minimi of the eight levels at the five dates, the weeks and the divisors, the percentages of the overtime, of the nights and holidays and of the part time, the 13th, the ferie and the four days of permit, the strike, the fine, the notice, the coordination allowances, the apprentices, the comporto, the injury, the maternity, the travel, Espero, the welfare, the study permits (75 hours at half time), the pay in the TFR when it is not occasional, the union dues on thirteen payments.<br>Corrected: the health fund counts the length of a fixed term first agreed, without its extension; the file counted the whole, 7.74 a month of cost of the school that was not due.<br>OPEN, seniority: the reader puts the two years of service of each clause before the tables of 2021-2023. For who was hired from 2 September 2021 to 31 August 2023 it is 15.00 a month less than the file; for who was hired in 2017 and 2018 the 27.00 can be denied, though it prefers to pay them; the hire of 31 December 2018 is in no row of the table (15.00 in the file, 27.00 by the older clause).<br>OPEN: a fixed term of exactly three months in the health fund (the reader leaves it out, the file has it in); the 10% of solidarity inside the 7.042 ('inclusi i relativi oneri sociali') or on top of it, as in the file, 0.70 a month of cost of the school; an illness over two calendar years, left by the text to the indications of INPS; the TFR in the unpaid leave after the comporto; the month of an apprentice's allowance at 90%.<br>OPEN, death: the text gives two monthly pays at every level; the file has three at VII and VIII by art. 2122 c.c., which the reader did not have. 4 October is on no page: the file has it by the law of 2025. The computation of the net pay in sickness is on no page either: it is a decision of the project, said in the note.<br>Notes put right after this reading: the end of the first economic biennium, the day of the 13th, the two years of service, the days INPS recognises, the schools of level VII, the terms of the leave after the comporto, the 10% of the health fund. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `VIII` | Livello VIII — Coordinatore o direttore di reti di scuole a livello territoriale | € 1,955.38 | 2027-09-01 |
| `VII` | Livello VII — Coordinatore di scuola dell'infanzia con almeno 5 sezioni o di nido con almeno 3 nuclei, responsabile amministrativo | € 1,912.11 | 2027-09-01 |
| `VI` | Livello VI — Docente di scuola dell'infanzia | € 1,739.55 | 2027-09-01 |
| `V` | Livello V — Educatore di asilo nido e di sezione primavera, personale con specializzazione | € 1,719.76 | 2027-09-01 |
| `IV` | Livello IV — Personale di concetto, operatore specializzato, assistenti al pre e post scuola | € 1,630.03 | 2027-09-01 |
| `III` | Livello III — Operatore qualificato: cura dei bambini, cuochi, assistenti di asilo nido | € 1,579.50 | 2027-09-01 |
| `II` | Livello II — Personale esecutivo | € 1,577.20 | 2027-09-01 |
| `I` | Livello I — Ausiliari | € 1,517.75 | 2027-09-01 |

## Seniority increments

**Cadence:** every 1 months  
**Maximum:** 0 increments

| Level | Increment (monthly) |
|---|---:|
| `I` | € 0.00 |
| `II` | € 0.00 |
| `III` | € 0.00 |
| `IV` | € 0.00 |
| `V` | € 0.00 |
| `VI` | € 0.00 |
| `VII` | € 0.00 |
| `VIII` | € 0.00 |

## Apprenticeship

**livelli_1_3** (type: `percentage`)  
Destination levels: `I`, `II`, `III`  
percentage: 1.00

**livelli_4_8** (type: `percentage`)  
Destination levels: `IV`, `V`, `VI`, `VII`, `VIII`  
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
| https://fism.net/wp-content/uploads/2026/06/28-05-25-ccnl-24-27-definitivo-con-firme.pdf | altro | 2025-05-28 | [↗](https://fism.net/wp-content/uploads/2026/06/28-05-25-ccnl-24-27-definitivo-con-firme.pdf) |
| https://fism.net/wp-content/uploads/2026/07/CCNL-FISM-ACCORDO-ECONOMICO-2026-2027.pdf | altro | 2026-07-07 | [↗](https://fism.net/wp-content/uploads/2026/07/CCNL-FISM-ACCORDO-ECONOMICO-2026-2027.pdf) |
| CCNL FISM 2024-2027, testo definitivo sottoscritto il 28 maggio 2025 | associazione | 2025-05-28 | [↗](https://fism.net/wp-content/uploads/2026/06/28-05-25-ccnl-24-27-definitivo-con-firme.pdf) |

??? note "Coverage notes"
    CCNL FISM signed 28/05/2025. Validity 01/01/2024-31/12/2027 for the normative part, to 31/12/2025 for the first economic biennium (art. 2, PDF p. 2). The file starts there; the contracts of 2006, 2016 and 2021 (CNEL archive) are read for the sums they left to the staff in service. Accord for the second biennium 2026-2027 signed 07/07/2026, after the pre-accord of 21/05/2026.
    
    CONGLOBATED (Art. 43): indennita di contingenza maturata al 30/11/1991 inglobata nella retribuzione tabellare (Art. 42 lett. B). No separate contingenza column.
    
    SALARY TABLE (Art. 42 lett. B): 5 tranches — 01/09/2023, 01/06/2025, 01/09/2025 from main CCNL PDF; 01/09/2026, 01/09/2027 from 2026-2027 economic accord.
    
    HOURLY DIVISOR (Art. 51, PDF p. 38): 160 for the week of 37 hours, 152 for 35, 139 for 32, by Employment.full_time_weekly_hours; not stated, the run takes 37 hours, with a notice on levels V and VI. Art. 56 sets 32 hours for the teachers of the scuola dell'infanzia and 35 for the educators and the teachers of other subjects: state the week for them. Their pay is the whole one of the level, so 32 or 35 hours are a full time, not a part time. Another week has no divisor and its hour is refused.
    
    ADDITIONAL MONTHS (Art. 49): tredicesima only, paid by 20 December, or on the next day when that is a holiday; by twelfths for who is hired or leaves in the year, and on the weighted hours of the year when they change.
    
    SENIORITY (Arts. 40, 44-46). The salario di anzianità is paid by the day of the hire, thirteen months: 27.00 euro to who was hired before 31 December 2018, 15.00 to who was hired by 31 August 2023 (CCNL 2021-2023, art. 46, table) and, from 1 September 2025, 15.00 at levels I-IV or 20.00 at levels V-VIII to who was hired by 1 September 2023: 62.00 a month for a teacher hired before 31 December 2018. READING: each clause asks two years of service without breaks on its own day; the tables of 2021-2023 give the sums by the day of the hire alone, and are followed for the worker. The service is of the same Ente without breaks: for a broken one state the last hire as EmploymentPeriod.started_on. The amount is of the level held on 1 September 2025: who has changed group since (I-IV, V-VIII) states the role of that day, 'salario_anzianita_2025_i_iv' or 'salario_anzianita_2025_v_viii'. The scatti were frozen at 31 December 2015 and the amount of each worker is on the payslip alone ('scatti di anzianità consolidati'): a worker in service since then states it as SeniorityFact.earned, and the run asks for it.
    
    APPRENTICESHIP (art. 27.8, signed text of 28 May 2025, scanned p. 23 read on the image): 'Durata 24 mesi: primo semestre: 90% della retribuzione globale in atto; secondo semestre: 95% [...]; dal terzo semestre: 100% [...]; Durata 36 mesi: Primo anno: 90% [...]; dal secondo anno: 100%'. Art. 27.4: 24 months for levels I-III, 36 beyond level III (18 and 30 with a relevant diploma or degree, the same percentages up to the shorter end): tracks livelli_1_3 and livelli_4_8. The percentage reads the pay of the destination level with the allowances it applies to (retribuzione globale in atto).
    
    APPRENTICE SENIORITY: the aumenti periodici are abolished for every worker since the CCNL 2016-2018 (Art. 44, p. 34 of the CCNL 2024-2027), so an apprentice matures none (seniority_increments.apprentice_amount 0.00).
    
    COORDINATION (Art. 48): a role of Employment.roles, 'coordinatore_nido' at level V (20.00), 'coordinatore_N_sezioni' at level VI (25.00 for each of 1 to 4 sections) and at level VII (12.00 for each of 1 to 10 sections and nuclei: a school of at least five sections, or fewer with nuclei of nido, or a nido of at least three nuclei; the run does not check it), 'coordinatore' at level VIII (30.00). Roles not stated: the run names the allowance and pays none. An apprentice has it at the percentage of the pay: art. 27.8 gives '90% della retribuzione globale in atto' and art. 40 (p. 32) counts the 'eventuali indennità aggiuntive e/o accessorie' among the elements of the monthly pay; art. 48 has it 'in aggiunta alla normale retribuzione mensile'. Paid whole it would be 2.00 to 12.00 a month more in the months at 90%.
    
    THE HOURS THE SCHOOL KEEPS: the 100 hours a year more of a teacher (art. 57) at level VI are rested as 22 or 26 days in proportion to the hours done, and up to 40 hours of training out of the shift (art. 58) as permits agreed with the worker. The monthly pay does not change: the run posts nothing for them, and an hour never rested is overtime the caller states.
    
    REALIGNMENT (annex 7, PDF pp. 91-92): a school that leaves another CCNL and signs the annex may pay, for six school years from 2025/2026 or four from 2026/2027, the table it had and 15% or 20% a year of the difference to this one. The old table is of another contract: this file does not hold the path and pays the whole table, so a school on it is out of the scope of the file.
    
    HEALTH FUND (art. 45 bis; from 30 June 2026 art. 6 of the accord of 7 July 2026, p. 6): 7.00 and then 7.042 a month, all of the employer, and the INPS solidarity of 10%, taken on top of it. READING: the clause has the sum 'inclusi i relativi oneri sociali' and also 'assoggettato al solo contributo di solidarietà pari al 10%'; the whole sum goes to the fund and the 10% is added, 0.70 a month more for the school than if it were inside; nothing changes for the worker. A fixed term enters by the length first agreed: 'nel caso in cui la durata originaria sia inferiore a tre mesi, anche se seguita da proroga di qualsiasi durata, rimane escluso'. For a term made longer the caller states the last day first agreed (FixedTerm.first_term_ends_on): without it the run takes the term as never extended, and for one of two months made longer it posts 7.74 a month of employer cost that is not due.
    
    UNPAID LEAVE AFTER THE COMPORTO (art. 69 b, p. 46), asked by the worker within ten days of the end of the comporto, for six months or twelve in a strongly disabling illness: 'aspettativa non retribuita con diritto alla sola conservazione del posto di lavoro': our reading, no 13th, ferie nor TFR. Art. 93 counts the pay of who is ill in the TFR and does not name this leave: read so, the TFR would be 114.63 a month more at level VI.
    
    SICKNESS (Art. 69): 100% of the net monthly pay ('retribuzione mensile netta') from the first day for 180 days of the calendar year, apprentices included, for the days INPS recognises. The text does not say how the net pay is computed. The engine grosses up the INPS indemnity by the worker's INPS rate (the 'lordizzazione' of payroll practice, Ordine dei Consulenti del Lavoro di Salerno) and tops it up to the gross daily quota; IRPEF is left out, as it falls on both (maintainer decision of 2026-12-05). The continuous illness of more than 180 days that runs over two calendar years keeps the top-up in the second: the text counts such an illness 'secondo le indicazioni INPS'. The run says when the 180 days in a row which keep the job are over.
    

## Raw data

The contract file this page is generated from: [`agreement/scuole-materne-fism.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/scuole-materne-fism.json).

## Usage example

```python
--8<-- "docs/examples/agreement/scuole-materne-fism/example.py"
```
