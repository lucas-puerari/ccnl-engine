# CCNL Comunicazione, Informatica e Servizi Innovativi PMI — Settore Informatico

| | |
|---|---|
| **CNEL code** | `G029` |
| **Sector** | informatica-servizi-innovativi |
| **Family** | `ict-telecomunicazioni` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-04-14 |
| **Workers (est.)** | ~20k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Unigec Confapi
    - Unimatica Confapi
    - SLC-CGIL
    - Fistel-CISL
    - Uilcom-UIL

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
| **Rule provenance** | 87 verified / 1 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-04-14 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2027-01-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | confirmed | Art. 80 - Tredicesima mensilità (impiegati) (p. 123): "Nel caso di inizio o di cessazione del rapporto durante il corso dell'anno, l'impiegato non in prova avrà diritto a tanti dodicesimi dell'ammontare della 13ª mensilità per quanti sono i mesi di servizio prestato. La frazione di mese non superiore ai 15 giorni non sarà considerata, mentre sarà considerata come mese intero la frazione di mese superiore a 15 giorni.". Match: more_than 15. |
| 2026-10-31 | claude-opus-5-5 (ai) | The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text. | corrected | Art. 70 (pp. 113-114): comporto 12 months within 36 months (1095 days), 180 days of 100% of the net pay and 6 months of 50%, counted over the 36 months before each day of absence, from day 1. The file kept 180 days of one illness: corrected to a cumulation over three years. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 30 of the renewal of 9 July 2018 (CNEL 90438, scanned pp. 35, 39, 40) and the renewals of 2021 (CNEL 133946) and 2025 (CNEL 216350). | corrected | Added the 30 and 24 month tracks; the apprentice accrues no seniority increment (art. 30 p. 40); limitations apprenticeship_duration_by_agreement and apprentice_seniority removed. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-16 | claude-opus-5-5 (ai) | Arts. 36, 47 and 105: the renewal of 9 March 2021 (CNEL 133946, pp. 11-12) and the agreement of 9 July 2018 (CNEL 90438, pp. 73, 85), read from the OCR of the scanned PDFs by sha256; the renewal of 8 April 2025 (CNEL 216350) leaves them unchanged. | corrected | Replaced the unsourced overtime rates with the 2022 table; applied night, shift, holiday and travel. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: Art. 67 - Riposo settimanale e giorni festivi, PDF p. 110-111. | corrected | Art. 67 letter b) lists the 'giorno del Patrono della località dove ha sede lo stabilimento' and pays a 26th for 'una o più festività di cui alle lettere a) e b)' on a Sunday, unless the day is moved. |
| 2026-12-24 | claude-opus-5-6 (ai) | Minimi, travel allowance, ferie, overtime of the night-shift staff, premiums of the discontinuous workers, flex benefits, maternity, work injury and notice, read on the signed deposits of 2018, 2021 and 2025 and on the printed edition of 2021. | corrected | Art. 47: the file had the struck rates of the redline, 50/35/20%; the text in force has 30/20/10%. Level 5, March 2026: 28.59 a day, the fifth of the 39 hours over 169, instead of 39.72.<br>Art. 69: 175 hours and 30 minutes a year, 22.5 days of a week of five, with their accrual and their pay at the end; the file had 26 days without a source and no accrual.<br>Quadro: the 51.65 of the graphic sector were in the pay: 2,794.24 instead of 2,845.89 in 2026. The other levels match the table signed on 14 April 2025.<br>Art. 36: 61% for the overtime at night and on holidays of the staff of a night shift, 15% for the Sunday and the night of guards, drivers, custodians and porters: the file paid 55% to all.<br>Art. 10 bis: the flex benefits, 300 a year until 2027, were missing.<br>Arts. 53, 71, 74 and 82: the whole pay in the maternity leave and in the work injury and the notice were missing.<br>Day of absence: 1/26 had no clause behind it, only the quota of a holiday on a Sunday. It is now 7.8 hours over 169, the only day the CCNL defines: 97.18 instead of 80.98 at level 5 with two increments. |
| 2026-12-24 | gpt-6-sol (ai) | Blind recheck of the same clauses by a separate model, on the text of the pages without signatures and, for the trasferta, on a crop of the scanned article; it had neither the values nor the readings of the file. | confirmed | Trasferta: a first reading from the OCR alone, where the struck figures stand beside the new ones, took 50/35/20% as in force; on the image and the printed article it reads 30% and 150 km, 50 and 50 struck, then 20 and 10%, for the days of work. No divisor of the day in either edition: the day of the ferie, a fifth of the 39 hours, is a declared reading.<br>The eleven minimi at the three dates, the premiums of 55, 61 and 15%, the levels 7 and 9 of the discontinuous workers, the flex benefits, the 51.65 of the graphic sector alone, the whole pay in the maternity and in the injury and the notice terms are the same.<br>Notice: it reads the levels 8 and 10 as absent from the groups and level 8 as one of operai in the classification, 'Fino al 3° livello' as open between level 3 alone and level 3 and those below it, and the quadri as not named in the general terms: the file declares its reading of each.<br>Ferie: it reads 175 hours and 30 minutes in the signed text and 173 hours and 15 minutes in the print and does not choose; the file follows the signed text, the only figure that is four and a half weeks of the 39 hours. |
| 2026-12-24 | claude-opus-5-6 (ai) | Sickness of the signed agreement of 9 July 2018 (PDF pp. 21, 40, 75, 76), on the page images, the struck words left out: counts, pay, fixed-term workers and apprentices. | corrected | The counts held every sick day: hospital stays, therapies and up to 90 days of the absences over a month are now left out, and the short absences count twice from the fifth.<br>A fixed-term worker had the comporto of a permanent one: it is a quarter of the contract.<br>An apprentice had 12 months of comporto: art. 30 gives 15.<br>The rules cited the printed edition of 2021: they now cite the signed text, which has the same words. |
| 2026-12-24 | claude-opus-5-6 (ai) | Funds and cash allowance of the printed edition of 2021 (arts. 7, 59 and 83), the 90 days of the disabled workers of the renewal of 2025 and the contribution base in the note of Fondapi. | corrected | ENFEA Salute, 10.00 a month, and the bilateral contributions, 72 or 60 a year, were missing, and with them the 25.00 a month of the firm that does not pay them.<br>Fondapi: 1.2% each, on the pay of the TFR by the fund's own note; the CCNL prints no base.<br>The cash allowance of 7% and the 90 days more of comporto of a disabled worker were missing. |
| 2026-12-24 | claude-opus-5-6 (ai) | Hours of the part time, flexible hours, hour bank, shifts, overtime apart from the normal hours, standby and permits, in the signed texts of 2018 (pp. 25-26, 61, 71-72, 84-85) and 2021 (pp. 11-12) and in the printed edition of 2021 (arts. 29, 40, 41, 42, 98, 115). | corrected | The premiums of the elastic clauses (10%, 22%, 10% more on a short notice), of the supplementary hours past 30% of the year, of the flexible hours (10%) and of the hours banked (half) were missing.<br>The shift premiums were counted on the whole monthly pay: art. 40 names the minimo and the contingenza.<br>The overtime apart from the normal hours (31% for two hours at least, 61% for three), the standby (7% and 10% an hour) and the work on a call were missing.<br>The cash allowance is out of the normal pay (art. 115), so out of the thirteenth and of the hourly pay. |
| 2026-12-24 | claude-opus-5-6 (ai) | General part of the printed edition of 2021: union dues, study permits, fines, pay in the TFR, training certified by a maker of hardware or software (arts. 21, 50, 51, 56, 61, 82), and the apprentices of the signed text of 2018 (pp. 38-41). | corrected | The union dues of 1%, the cap of three hours of a fine, the 150 hours of the right to study and the calendar week of the students were missing.<br>The further two months of notice after a certified training paid by the firm were missing. |
| 2026-12-25 | gpt-6-sol (ai) | Blind recheck by a separate model of the hours, standby, permits, apprentices, sickness, funds, cash allowance, dues, fines, study permits, certified training and absences without pay, on the text of the pages without signatures or names; it had neither the values nor the readings of the file. | corrected | The rates and the periods it was asked for agree with the file. Found: the premium of the Sunday worked with a compensatory rest is in the TFR (art. 115), now included; the base of the shift premiums was the minimo and the contingenza, words the edition prints for the graphic sector alone, now the hour of the month; the premiums of the shifts not occasional count in the thirteenth by their average of the year (art. 114), which the engine does not compute.<br>Texts it calls open, where the file declares its reading: the base of the shift premiums (23.92 for a night on the hour of the month, 23.35 on the minimo and the contingenza) and of the overtime premium, which the table of art. 41 does not name (15.45 for four hours, or 15.08); the 10% of a short notice added to the premium or in its place (32% or 10% on the hours added); the supplementary hours within the full time, for which it reads no premium at all where the file pays 22%; the minimum of two and three hours with the premium on the minimum (32.64) or on the hours worked (28.78); the standby on the hour of the month (13.95 for 16 hours) or on the minimo and the contingenza (13.62); the permits paid or lost at the end of the employment; the union dues without the EDR (20.55 for 20.65); the cash allowance in the TFR, which the edition does not settle.<br>Absences without pay of a whole month: no sentence of the agreement settles them and the reader gives no single figure. For 23 working days of 23 it lists 2,105.47 off, as in the file, a deduction by the hour past the month and a 26th a day that leaves 242.94; for 22 of 23 it calls 2,008.29 off and 97.18 left, as in the file, 'more coherent' than nothing left by a plain cap, beside 2,013.93 and 91.54 on the days of the month. |
| 2026-12-25 | claude-opus-5-6 (ai) | The duties of a higher level done for a time (art. 37) and the sickness of a vertical part time (art. 27) and of the notice (p. 77). | corrected | The stretch of a month at the higher level paid the difference between the two levels to who has increments too (51.11 for nine weekdays of 22 from level 6 to 5 with three increments, March 2026); the clause owes the difference from the pay the worker has (34.62).<br>The sick days of a vertical part-timer were counted by the calendar against 180 and 365; the text counts the days agreed against 129 whole, 129 at a half and 325 of comporto, in proportion to the hours.<br>The 86 days at a half that the table gives a vertical part-timer are four months: the CCNL of 2006 has the same table beside an article that pays four; the renewal of 2018 made them six in the article and left the table.<br>An illness of the notice was paid as any other: up to the net pay, half past the 180 days; the text owes the normal pay less the INPS indemnity.<br>Seventeen clauses rested on the printed edition of 2021 alone; each is now cited from the signed text that holds it (2018, 2013, 2010) or from the CCNL of 2006 as printed by the union, with the edition as proof that it is still in the text. The Enfea Salute contribution and the 15% of the Sunday of the discontinuous workers stay on the printed edition: the first comes from an agreement of 25 October 2018 not found, while the signed renewal of Unionchimica of 2019 recites one of the same day with the same terms; the second is 14.54% in the text signed in 2018. |
| 2026-12-25 | gpt-6-sol (ai) | Blind recheck by a separate model of the higher duties, the sickness of a vertical part time and of the notice, on the text of the pages without signatures or names, and a list of every clause on money in the articles of the printed edition not read before; it had neither the values nor the readings of the file. | confirmed | Same amounts: 34.62, 50.78 and nothing for the nine days of higher duties; 77.4 days whole and 195 of comporto for three days of five, 77 and 195 for three of six; 1,651.98 for the notice of an impiegato, whatever the days sick before.<br>It leaves open what the file declares as a reading: the half pay of a vertical part time for 86 days or for six months, the overtime, the thirteenth and the TFR on the difference of the higher duties, the INPS indemnity set against the gross pay in the notice.<br>No clause on money without a row or an exclusion in the articles it listed. |
| 2026-12-25 | claude-opus-5-6 (ai) | The pay before the renewal of 2025, the biennial increments (art. 45), the sick days that count for the thirteenth (arts. 64 and 72) and the staff that came from another CCNL in 2001 (annex 14). | corrected | The sick days past the comporto matured the thirteenth; the two articles count them 'nei limiti della conservazione del posto'. They now stop, with the comporto of a permanent worker, of a fixed term, of an apprentice and of a vertical part time; the 90 days more of a certified disability mature nothing.<br>The increases of the renewal of 8 April 2025 were not measured, so a worker with up to 33,000 euro in 2025 had the ordinary IRPEF on them and an open issue: the table before the renewal is now in the file and they take the 5% of L. 199/2025.<br>The minimo of level 4 before the renewal is 1,518.10 in three texts and 1,518.13 in two; the file follows the table of 14 April 2025, which corrects the one of 8 April.<br>The overtime of a firm outside the bilateral funds was refused, as the file did not say whether its 25.00 euro are in the hour: they are.<br>The biennial increments rested on a private site; they are now cited from the CCNL of 2006, with the same amounts. |
| 2026-12-25 | claude-opus-5-6 (ai) | The ferie and the permits of the sick days past the comporto (arts. 68, 77 and 40, renewal of 2025 p. 7), the shift premiums in the thirteenth and in the normal pay (arts. 114 and 115) and the readings the blind rechecks of the whole file left open. | corrected | The ferie of an operaio matured whole past the comporto; art. 68 counts the sickness 'nei limiti della conservazione del posto'. What is above the four weeks of the law now stops, 19.5 hours in twelve months.<br>In the 90 days a certified disability adds, the permits and the ferie above the four weeks matured for every category; the renewal of 2025 stops the seniority of every institute. They now stop.<br>The premiums of the shifts not occasional were in no thirteenth, sickness, injury, maternity, notice or holiday on a Sunday. The caller now states their average; without it the run of a worker known to be on shifts says what is missing.<br>Three readings are now written with their amounts: an impiegato who leaves in the probation has the twelfths of the thirteenth, the 90 days of the long absences are out of the quarter of a fixed term too, and the shift premiums count in every institute paid on the normal pay, not in the thirteenth and the ferie alone. |
| 2026-12-25 | gpt-6-sol (ai) | Blind reading in three packets of 35 questions, on the pay, the absences and the hours, by a separate model that had neither the values nor the readings of the file. The values are checked on the printed edition of 9 March 2021 and on the signed renewals of 2018, 2021 and 2025. The pages of 2006, 2010 and 2013 that the file also cites were not given to the reader: they have signatures and names. | confirmed | No pay error found. The eleven minimi at the three dates of the renewal, the contingenza and the EDR, the biennial increments, the three periods of the apprentices, the premiums, the standby, the permits, the travel percentages, the fines, the study hours, the 72 and 60 euro of the bilateral bodies (69 and 57 up to 20 hours a week), Enfea Salute and the terms of notice are the same. After it was compared with the file, four readings were written there with their amounts: the thirteenth of an impiegato who leaves in probation, the quarter of a fixed term with the 90 days that do not count, the impiegato without INPS on a fixed term and the institutes that hold the shift premiums, where the file takes the reading more favourable to the worker: it quotes the definition of the normal pay and the article on the shifts, and says of neither that the list of institutes is closed.<br>The clauses of 25 December are in its reports too: art. 68 credits to the ferie of an operaio the sickness 'nei limiti della conservazione del posto' and art. 77 has no such list for the impiegati; the 90 days of a certified disability mature no institute, the ferie included; art. 114 puts the shift premiums in the thirteenth by their average of the year. That sickness, injury, maternity, notice and a holiday on a Sunday hold that average too is our reading of art. 115 on the page images: it was not asked about it. The four weeks of the law, which it was not asked about, are our addition: it uses no law.<br>OPEN, pay: level 1 before 2025, 2,052.95 in the print and 2,057.95 in the signed table of 2025, followed here; the ferie, 173 hours and 15 minutes in the print and 175 hours and 30 minutes in the signed text of 2018, followed here; the apprentice on the whole pay of the level (1,752.42 for level 7) or on its minimo alone (1,222.46); the thirteenth of an impiegato who leaves in probation; two holidays on one day, one 26th (79.43) or two; an unpaid day by the hours (95.32 at level 5) or by the 26th (79.43); the cash allowance in the TFR, 127.86 a year at level 5.<br>OPEN, absences: the days past the 180th of an apprentice; the 90 days on the quarter of a fixed term; the worker without INPS on a fixed term; how a fraction of a day of a vertical part time is rounded; the notice while the worker is ill; the indemnity in lieu of notice and the overtime of every month in the TFR; the group of the quadri and of the levels 8 and 10 in the notice.<br>OPEN, hours: the base of the premiums and of the standby, the hour of the month or that of the minimo and the contingenza; the 10% of a short notice added to the premium or in its place; the supplementary hours within the full time; the minimum of a call; the day of the travel allowance, which no text divides; the permits left at the end; the base of FONDAPI and of the union dues; the study hours of a part-timer. |
| 2026-12-26 | claude-opus-5-6 (ai) | The INPS sector of the firms that apply the CCNL, against the classification manual of 2021 and art. 49 L. 88/1989 (26 December 2026, 09:54). | corrected | Corrected: the file read the industria for every firm. The manual gives the production of software CSC 10635 (PDF p. 218) and the IT consultancy CSC 70708 (p. 219): meta.inps_sectors industria and terziario, with inps_sector_default. For a consultancy firm of ten employees, level 5 in 2026 (2,065.18 a month), the worker paid 5.51 a month less than due and the firm 21.75 less, and no notice said so.<br>The funds of the CCNL (ENFEA Salute, the bilateral funds of the Confapi system, Fondapi, the flex benefits) are fixed amounts or rates that do not follow the sector. The CIGO or the FIS is in the rates of each sector. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: unimatica blind (hours, open, pay, travel) (4 packets, 33 questions; blind); unimatica full (absence, hours, pay) (3 packets, 35 questions; blind); INPS sector of the software firms (1 packet, 8 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the note on the INPS sector alone, as a statement, with our words in view: the other notes were not given to it. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. | corrected | Notes not given to the second model, not listed: every one but note 9. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadro — manager, exceptional leadership and innovative thinking (PAR 248) | € 2,838.27 | 2027-01-01 |
| `1` | Livello 1 — top professional, full strategic responsibility (PAR 247) | € 2,827.50 | 2027-01-01 |
| `2` | Livello 2 — expert professional, strategic solutions, wide autonomy (PAR 209) | € 2,468.03 | 2027-01-01 |
| `3` | Livello 3 — senior professional, leads in complex environments (PAR 195) | € 2,336.94 | 2027-01-01 |
| `4` | Livello 4 — senior specialist, responsible for team performance (PAR 182) | € 2,218.03 | 2027-01-01 |
| `5` | Livello 5 — reference level (PAR 169); experienced specialist with consultancy role | € 2,095.18 | 2027-01-01 |
| `6` | Livello 6 — senior technician, coordinates others in limited contexts (PAR 150) | € 1,967.68 | 2027-01-01 |
| `7` | Livello 7 — technical specialist, independent in structured contexts (PAR 133) | € 1,776.03 | 2027-01-01 |
| `8` | Livello 8 — qualified technical worker, applies skills to defined problems (PAR 125) | € 1,678.58 | 2027-01-01 |
| `9` | Livello 9 — basic technical tasks, limited autonomy (PAR 114) | € 1,575.27 | 2027-01-01 |
| `10` | Livello 10 — entry-level worker, simple tasks under close supervision (PAR 100) | € 1,444.33 | 2027-01-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 16.01 |
| `1` | € 16.01 |
| `2` | € 16.01 |
| `3` | € 14.46 |
| `4` | € 13.94 |
| `5` | € 13.43 |
| `6` | € 13.17 |
| `7` | € 12.91 |
| `8` | € 12.39 |
| `9` | € 11.88 |
| `10` | € 11.62 |

## Apprenticeship

**professionalizzante_36** (type: `under_classification`)  
Destination levels: `1`, `2`, `3`, `4`, `5`, `6`, `7`

**professionalizzante_30** (type: `under_classification`)  
Destination levels: `1`, `2`, `3`, `4`, `5`, `6`, `7`

**professionalizzante_24** (type: `under_classification`)  
Destination levels: `1`, `2`, `3`, `4`, `5`, `6`, `7`

**automatico_it** (type: `under_classification`)  
Destination levels: `8`, `9`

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

### Without monetary impact

!!! note ""
    APPRENTICESHIP — QUADRO (Q) NOT MODELLED AS DESTINATION: Art. 52 and Art. 64 contain no affirmative listing of Q as an apprendistato professionalizzante destination. A reading: Q is omitted from destination_levels of the general track.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL UNIGEC/UNIMATICA Confapi, ipotesi di rinnovo 8 aprile 2025 e verbale correttivo 14 aprile 2025 (CNEL 216350) | associazione | 2025-04-14 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/216350) |
| https://www.cdltorino.it/ccnl-informatica-piccola-industria-rettifica-tabelle-retributive/ | tabella_retributiva | 2025-04-14 | [↗](https://www.cdltorino.it/ccnl-informatica-piccola-industria-rettifica-tabelle-retributive/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=302 | tabella_retributiva | 2025-04-14 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=302) |
| https://slc.cgil.it/ccnl/20210309-CCNL_CONFAPI_UNIGEC_UNIMATICA.pdf | altro | 2021-03-09 | [↗](https://slc.cgil.it/ccnl/20210309-CCNL_CONFAPI_UNIGEC_UNIMATICA.pdf) |
| CCNL informatica PMI (Unimatica-Confapi), accordo di rinnovo 9 luglio 2018 (deposito CNEL, accordo 90438, scansione firmata) | cnel | 2018-07-09 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/90438) |

??? note "Coverage notes"
    SCOPE: models the SETTORE INFORMATICO E SERVIZI INNOVATIVI sub-sector of G029 only (levels Q, 1–10). The SETTORE GRAFICO-EDITORIALE and SETTORE CARTARIO-CARTOTECNICO sub-sectors of G029 are NOT modelled here. Applicable to ICT companies covered by Art. 1 of the CCNL.
    
    RENEWAL OF 2025 IN FORCE: the deposit has the ipotesi of 8 April 2025, subject to the assemblies by 10 May. The national secretariats of the three unions told Confapi on 20 May 2025, 'a seguito della consultazione svoltasi', 'il positivo scioglimento della riserva' (letter reproduced by ilccnl.it, https://ilccnl.it/ccnl/comunicazione---piccola-industria/comunicazione---piccola-industria-dal-010801, which prints 8 April 2024 for the date of the ipotesi; IPSOA reports the same of 8 April 2025). Secondary evidence: the letter itself is not on the sites of the three unions, searched again on 25 December 2026; SLC-CGIL lists the ipotesi and the verbale of 14 April 2025 among its contracts in force. Only the entry into force rests on it: every amount is printed in the signed texts deposited at the CNEL (216350), the minimi of 2025, 2026 and 2027, and with them the increases taxed at 5% by L. 199/2025, in the verbale of 14 April 2025 (p. 12); the 300 euro of welfare of 2025-2027 (p. 5) and the 90 days more of comporto for a certified disability (p. 7) in the ipotesi. Without the renewal the minimi of September 2023 would still hold.
    
    SALARY MODEL — CONGLOBATED: base_salary values are the total monthly pay at each date: minimo of the table signed on 14 April 2025 (CNEL 216350, p. 12), contingenza of annex 24 of the printed edition of 2021, frozen since 1994, and EDR of EUR 10.33. No level has a function allowance: the EUR 51.65 a month of art. 88 are only of the quadri of the graphic and publishing sector in force on 16 March 1993. fixed_allowances holds the cash allowance alone, owed for the role maneggio_denaro. The staff that came from another CCNL in 2001 keeps the difference above the contractual pay as 'superminimo ad personam' (agreement of 11 December 2001, printed edition of 2021, p. 217): the caller states it as Employment.individual_elements, not absorbable.
    
    CONGLOBATED CHECK: level 5 at 1 January 2026: 1529.38 + 525.47 + 10.33 = 2065.18; level 10: 903.38 + 512.87 + 10.33 = 1426.58; Q: 2242.26 + 541.65 + 10.33 = 2794.24.
    
    HOURLY DIVISOR = 169. Source: Art. 113 G029 CCNL 2021 PDF ('dal 1° gennaio 2019 si dividerà per 169'). Independent cross-check: contractual weekly hours = 39 h from 01/01/2019 (same Art. text); 39 × 52 / 12 = 169.00 exactly.
    
    PAR COEFFICIENTS from Art. 116 G029 CCNL 2021 PDF (Settori Grafico-Editoriale, Informatico-Servizi Innovativi): Q=248, 1=247, 2=209, 3=195, 4=182, 5=169, 7=133, 8=125, 9=114, 10=100. Level 6 was changed from 156 (2021 CCNL) to 150 in the April 14 2025 verbale integrativo corrected tables. Level 6 in January 2026 is 1407.71 + 523.01 + 10.33 = 1941.05.
    
    TRANCHE DATES: 01/01/2025 (first, effective retroactively from April 2025 per verbale); 01/01/2026 (second); 01/01/2027 (third). Reference level 5 increases: +60, +60, +30 EUR paga base.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Source: Art. 97 G029 CCNL 2021 PDF (tredicesima mensilità). No quattordicesima article exists in G029.
    
    SENIORITY: five biennial increments by level (CCNL of 12 April 2006, art. 36, pp. 81-82; printed edition of 2021, art. 45, pp. 93-95). The run reprices the matured increments at the level it is given, as the article wants for a promotion. Two cases need SeniorityFact.earned, the count and the amount on the payslip: an automatic passage of level, which leaves the matured increments at their amount, and the staff that came from another CCNL in 2001, whose old amounts stay, with up to six increments for who had three. Without it the run pays the amounts of the level and five increments at most.
    
    INPS CLASSIFICATION: INPS classifies an employer by the activity it carries out (art. 49 L. 88/1989), not by the CCNL. The Manuale di classificazione of 2021 gives the production of software (ATECO 2007 62.01.00, PDF p. 218) and the processing of data (63.11.11, 63.11.19, p. 219) CSC 10635, industria; the IT consultancy (62.02.00), the management of computer facilities (62.03.00), the other IT services (62.09) and the databases (63.11.20), all on p. 219, CSC 70708, terziario. The rates are those of EmployerProfile.inps_sector; an employer that states none has those of the industria, with a notice that does not stop the run. In the terziario, at level 5 in 2026 with ten employees, the worker pays 5.51 a month more and the firm 21.75 more. A LIMIT: the manual gives the artisan firms of the first group CSC 40635, which is not modelled: an artisan firm that applies this CCNL has other rates.
    
    APPRENTICESHIP GENERAL TRACK (Art. 52 CCNL, para. C Apprendistato professionalizzante): first period 2 levels below destination; second period 1 level below; third period classification stays 1 below but retribuzione is at destination level (levels_below=0 in engine, which models pay, not classification). Duration options: 36, 30 or 24 months by agreement. The 36-month (12+12+12) track is modelled as representative.
    
    APPRENTICESHIP DURATION (art. 30, renewal of 9 July 2018, scanned p. 35): 36, 30 or 24 months in three equal periods (two levels below, then one below, then the pay of the destination level), the duration agreed by the parties: tracks professionalizzante_36, _30 and _24, stated by Apprentice.track. The renewals of 2021 and 2025 do not change the durations.
    
    APPRENTICESHIP AUTOMATICO TRACK (Art. 52 CCNL, settore informatico-servizi innovativi Area Tecnica): destination level 8 → entry at level 9 (1 below), 18 months; destination level 9 → entry at level 10 (1 below), 18 months. After permanent hire, destination-level 8 apprentices spend 6 months at level 9 before final assignment (this post-apprenticeship transition is not modelled; it occurs outside the apprendistato period).
    
    EDR ROLL-UP: rolling EDR (EUR 10.33) into base_salary is safe for G029 because G029 uses under_classification apprenticeship, meaning the apprentice pay is determined by the classified level's base_salary directly. The EDR percentage-of-base exemption (Art. 3 L. 537/1993) does not apply to under_classification.
    

## Raw data

The contract file this page is generated from: [`agreement/informatica-pmi-unimatica.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/informatica-pmi-unimatica.json).

## Usage example

```python
--8<-- "docs/examples/agreement/informatica-pmi-unimatica/example.py"
```
