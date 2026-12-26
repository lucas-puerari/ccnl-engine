# CCNL Metalmeccanica e Installazione di Impianti — Artigianato

| | |
|---|---|
| **CNEL code** | `C030` |
| **Sector** | metalmeccanico |
| **Family** | `metalmeccanica` |
| **Tax sector** | `artigianato` |
| **Last renewal** | 2024-11-19 |
| **Workers (est.)** | ~350k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Confartigianato Imprese
    - CNA
    - Casartigiani
    - CLAAI
    - FIM-CISL
    - FIOM-CGIL
    - UILM-UIL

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
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 177 verified / 41 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-11-19 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2026-11-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-14 | claude-opus-5-5 (ai) | P1 audit: the tabellare of the Metalmeccanica ed Installazione di Impianti sector for the four tranches of the renewal of 19 November 2024 (verbale integrativo of 25 November 2024), and the term; comparison with the industrial CCNL. | corrected | The 32 tabellari of the four tranches (1 December 2024 to 1 November 2026, eight levels) match the signed table of p. 27: verified.<br>The tabellare 'fino al 30 novembre 2024' (with the AFAC of 21 December 2023) matches the period from 1 April 2024; its start date is not in this scan and stays derived.<br>Term: 1 January 2023 to 31 December 2026, then until the next renewal (Art. 2). review_due 2027-01-31.<br>The tredicesima is stated in the new unified article of the renewal (p. 16) and no quattordicesima appears: the number of monthly payments, 13, moves from assumed to derived (the period starts in 2022, before the renewal). |
| 2026-10-15 | claude-opus-5-5 (ai) | Registry check: CNEL code, name, signatories and term against the 21st CNEL report of CCNLs in force (30 June 2025) and the term clause of the text read in the P1 review. | confirmed | CNEL C030 matches (the Confartigianato and CNA categories, Casartigiani, CLAAI with FIM, FIOM, UILM).<br>Term: 'Il presente CCNL decorre dal 1° gennaio 2023 e avrà validità fino al 31 dicembre 2026' (Art. 2), the same in the report. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'scatti di anzianità, indennità e altri elementi fissi': the scatti and fixed allowances of the file against the text read in the P1 review. | corrected | The renewal of 19 November 2024 (Art. 27, p. 6) gives apprentices scatti of 10 euro from 1 January 2025, accrued from that date also by apprentices already in service, so none before: the apprentice_seniority limitation is resolved with seniority_increments.apprentice_amount 0.00 until 2024 and 10.00 from 2025.<br>The per-level scatti amounts (1Q 32,94 to 6 18,40), the 24-month cadence and the 5-scatti maximum are not restated in the renewal: they stay derived from the 2021 text. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'straordinario, notturno, festivo, turni e maggiorazioni cumulabili': the overtime bands and the night, holiday and shift premiums of the file against the text read in the P1 review. | flagged | The overtime rates could not be read from a party text: the EBNA copy of the 2021 CCNL returns an HTML page and the 2024 renewal does not restate them. A summary (direzionelavoro, p. 3) adds Saturday overtime at 25% for the first 3 hours and 50% after, not modelled, and other summaries give night overtime at 55% against the 45% of the file. Runs with overtime are blocked until the article is read. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'part-time, tempo determinato, apprendistato e periodo di prova': the apprenticeship tracks and the part-time supplementary hours of the file against the text read in the P1 review. | corrected | The operai track matches the ten semesters of Art. 27 (p. 6). The impiegati track paid yearly averages (77% for months 13-24, 87% for months 25-36): the text pays 75, 80, 85 and 90% by semester. Corrected.<br>The 24-month track of the centralinisti (70, 70, 75, 80%) is not modelled apart: noted. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'fondi sanitari, previdenza complementare, bilateralità e quote a carico di lavoratore e datore': the pension, health and bilateral contributions of the file against the text read in the P1 review. | flagged | No pension, health or bilateral contribution is modelled; EBNA, FSBA, San.Arti and the pension fund are declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'scatti di anzianità, indennità e altri elementi fissi', re-read on the full text published by a party, found on 15 October 2026. | confirmed | Scatti: the eight amounts, the 24-month cadence and the maximum of 5 match Art. 60 and 71 for the workers hired after 27 November 1997: verified. The pre-1998 mechanism is noted. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'straordinario, notturno, festivo, turni e maggiorazioni cumulabili', re-read on the full text published by a party, found on 15 October 2026. | corrected | Art. 22 (p. 84): straordinario 25% and straordinario festivo 45% match; straordinario notturno is 55%, not 45%: corrected; the rates apply to the retribuzione di fatto (hourly base gross_incl_allowances) and do not cumulate (night holiday 55%). The unconfirmed-rates limitation is resolved; the Saturday rule and the ordinary night and holiday work are declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'ferie, permessi, festività, assenze, malattia e comporto', re-read on the full text published by a party, found on 15 October 2026. | corrected | Sickness of the operai (Art. 61, pp. 137-138): top-up to 100% of the net pay from the fourth day (from the first past 7 days), for at most 150 days; the file paid 100% from the first day for 180 days: corrected. The impiegati rule of Art. 73 (p. 147) is declared by category.<br>Ferie 160 hours, 20 days (Art. 58, p. 133): verified. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'fondi sanitari, previdenza complementare, bilateralità e quote a carico di lavoratore e datore': the amounts of the declared contributions, read on the full text published by a party. | confirmed | Bilateralità 11,65 euro a month, FSBA 0,45% + 0,15%, San.Arti 10,42 euro a month and the E.a.r. of 30 and 25 euro read on pp. 30-32: the declared limitation now states every amount. |
| 2026-10-31 | claude-opus-5-5 (ai) | The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text. | corrected | Art. 61 (pp. 137-138): the job is kept 9 months for one illness and 10 months 'nell'arco dei 24 mesi precedenti' for several; the integration lasts at most 150 days. The file stored the 150 days as max_duration_days, the comporto: corrected to 274 days of one illness and 304 within 24 months (comporto_windows), the integration ending on day 150 by a tier of rate 0 from the sixth month. |
| 2026-11-05 | claude-opus-5-5 (ai) | Artt. 11-12 (PDF pp. 28-32) of the CCNL of 17 December 2021, EBNA text, text layer. | corrected | EBNA (EUR 11.65 a month, or EUR 30 on 13 months unpaid) and SAN.ARTI. (EUR 10.42 a month, or EUR 25 on 13 months unpaid) were not modelled. |
| 2026-11-07 | gpt-6-sol (ai) | Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value. | confirmed | 31 values read identically by both readings and equal to the file. |
| 2026-11-08 | claude-opus-5-5 (ai) | FSBA ordinary contribution, art. 3 of the 2024 regulation, read on the text layer (analysis by a separate model session). | corrected | Added parameters.solidarity_fund FSBA: 0.45%+0.15% up to 15 employees, 0.75%+0.25% above, on the INPS base, fixed terms included.<br>Closed health_and_bilateral_funds (FSBA was its only remediation). |
| 2026-11-08 | claude-opus-5-5 (ai) | Saturday overtime of the consolidated 2021 text (unchanged by the 2024 renewal), read on the text layer. | corrected | Added OT_SABATO (25%, first 3 hours) and OT_SABATO_OLTRE_3_ORE (50% beyond 3 hours a day) on the new OvertimeKind.SATURDAY; closed artisan_saturday_overtime. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 26 of the CCNL 17 December 2021 and the interconfederal agreement of 1 February 2018 it reproduces (pp. 89-93), not changed by the 2024 renewal. Final encoding (dual_apprenticeship JSON) checked against the PDFs by a separate model session (.private flv2). | flagged | The first-level percentages and the third-level halves on the tabellare match.<br>Point 9 (p. 95): when the school objectives are not met, the next year keeps the previous year's percentage; not expressible, recorded as dual_apprenticeship_prorogation.<br>Ambiguous in the text, kept as read: the base of the 10% training share ('di quella che gli sarebbe dovuta'). |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 73 of the CCNL 17 December 2021 (PDF p. 147), text layer. | corrected | Added work_rules.sickness_rules_by_category for impiegati and quadri. |
| 2026-11-14 | claude-opus-5-5 (ai) | Art. 27 c. 7 (durations by group and employee kind) of the 2021 signed text and c. 9 (pay table) of the 2024 renewal; Art. 17 classification of the Meccanica sector. | confirmed | Read the 2024 table on the page image: groups 1 and 2, impiegati amministrativi and centralinisti have their own scale. The 2021 text keys the tracks by worker kind: groups 1 (cat. 1, 2, 2bis, 3) and 2 (cat. 4, 5) for operai and technical employees, administrative employees of every level, centralinisti. The file split them by level (operai 5-2bis, impiegati 2-1), so an administrative apprentice of levels 3-5 was paid on the operai scale and an operaio of levels 1-2 on the employee one. Extended both tracks to their levels, added the centralinisti track and closed centralinisti_apprenticeship. |
| 2026-11-14 | claude-opus-5-5 (ai) | INPS circ. 140/2012 par. 3.3 on the apprentice contribution, against the research of a separate model session. | confirmed | The cuneo reductions (0.91) do not apply to apprentices: the artigianato apprentice rates of the bundle are confirmed. |
| 2026-11-29 | claude-opus-5-5 (ai) | The new article Festività of the renewal of 19 November 2024 (PDF pp. 13-14), OCR. | corrected | Operai: holidays b) and c) and 4 November on a Sunday paid 1/6 of the contractual week; impiegati: holidays b), c), d) and 4 November paid 1/26. Recorded as work_rules.sunday_holidays with by_category[operaio]. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:rest_day], bands[3:sunday], none.shift_work.<br>Left out: travel: kind quotas applied by hand. |
| 2026-12-04 | claude-opus-5-5 (ai) | Trasferta of art. 30 and the supplements of art. 22 of the CCNL Area Meccanica 2026 (EBNA), from a pi proposal with quotes checked on the text. | corrected | The file had no trasferta and no night, holiday or Sunday supplement. |
| 2026-12-05 | claude-opus-5-5 (ai) | Point 9 of the accordo interconfederale 1 febbraio 2018 on first-level apprentices who miss the school objectives, against the signed EBNA text. | corrected | The rule was an outside-input limitation: the caller now states the objectives not met and the track keeps the previous year's rate. |
| 2026-12-05 | claude-opus-5-5 (ai) | The INPS rates of the artigianato employees against the INPS tables of 2007 and 2013 and circ. 70/2023. | corrected | The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The note named the engine limitation dual_apprenticeship_contributions, resolved: it now states the INPS contributions the engine applies to first- and third-level apprentices (INPS circ. 108/2018 par. 3.4). |
| 2026-12-11 | coding-agent (ai) | Level 1Q and level 1 monthly allowances, checked against the EBNA 2021 and 2026 sector tables using pdftotext. | corrected | 2021 PDF p. 107 and 2026 PDF p. 149 both state EUR 70 monthly for 1Q and EUR 50 monthly only for level 1 with funzioni direttive; neither supplies an original start date or separate incidence rules. The 2022-01-01 start follows the earliest modelled table. The level-1 allowance is explicitly not scaled by apprenticeship percentage; apprentice entitlement remains a provisional reading. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 73 (PDF p. 147): the seniority of the two treatments of the impiegati. | corrected | Corrected: 'fino a 5 anni compiuti' and 'oltre i 5 anni compiuti': 61 to 60 months.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-22 | claude-opus-5-6 (ai) | The daily hour threshold of the overtime bands: which hours of the day it counts. | confirmed | Art. 22 (p. 84, Settore Metalmeccanica and Settore Orafi; p. 85, Odontotecnica): Saturday overtime 25% 'per le prime 3 ore', 50% for 'tutte le ore successive'. The count is that of the Saturday worked; the engine now places the hours from the events of the day. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 62 and 67 of the CCNL Area Meccanica (EBNA print of 2026, PDF pp. 192, 202), with the quadri (p. 120), the goldsmiths (arts. 75 and 80, pp. 212, 222) and the articles of the other sectors (pp. 223, 232, 242). | corrected | The earlier reading had only art. 66 of the renewal of 2024 (operai); the 2026 print has the impiegati table in art. 67.<br>Art. 62 gives the 2 bis the terms of the third and fourth category by a sentence of its own; an operaio of level 2 and an impiegato of 2 bis have none. |
| 2026-12-22 | claude-opus-5-6 (ai) | The last sentence of art. 67 (impiegati) and the end of art. 62 (operai) of the CCNL Area Meccanica, EBNA print of 2026 (PDF pp. 192, 202, page images), with art. 68 on the TFR (pp. 202-203). | corrected | Art. 67 counts the notice paid in lieu in the service for the TFR and art. 62 does not: the indemnity of the impiegati and quadri enters the TFR base, that of the operai stays out.<br>Art. 68 leaves the TFR to art. 2120 c.c. and excludes the overtime alone: nothing in it keeps the indemnity out. |
| 2026-12-23 | claude-opus-5-6 (ai) | The passage from the sixth level to the fifth (art. 17 A, PDF pp. 48-49) and the scatti after a passage (arts. 57 and 64, pp. 186, 195), page images of the EBNA print of 2026, with a search for later agreements. | corrected | A worker of the sixth level past 12 months (impiegato) or 24 (operaio) was still paid at the sixth. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime of the workers with funzioni direttive: art. 22, PDF p. 118 to 120 (page images of p. 119 and 120), and the note to the tables, p. 149 (page image). | corrected | The level 1Q and the level 1 with funzioni direttive took the overtime with its premium: art. 22 leaves them out and gives them the monthly allowance of EUR 70 and 50 in its place. P. 149 gives the 70 to every worker of level 1Q, so the text treats the whole level as left out.<br>Reading: art. 22 names the workers whose hours 'non è misurabile o predeterminabile'. Were the hours of a 1Q measured, four hours of March 2026 on a weekday would be 62.17 and not 0.00.<br>Open: the exclusion is from 'dette norme', which are also the premiums of the ordinary night and holiday hours. They are left as they were, the reading that favours the worker: eight ordinary hours on a holiday stay 144.22 at 1Q, with the hours and the 45%. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>The table of April 2024 holds the AFAC 'riconosciuti con accordo del 21 dicembre 2023', signed before the window: they are part of the minimo before the renewal. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 58, Trattamento in caso di malattia e infortunio (operai, Metalmeccanica ed installazione di impianti); arts. 71 and 86 (pp. 210, 230); art. 50 (p. 178), PDF pp. 189-190; 198-200, on the page images: the pay of a work injury. | corrected | Art. 58 pays the operai the whole net pay of a work injury to the recovery and art. 65 the impiegati the whole pay for two or three months: neither was in the file, and a work injury was paid the measures of the law alone. |
| 2026-12-25 | claude-opus-5-6 (ai) | The pay a firm outside the EBNA owes in place of the contribution: art. 11 (EBNA print of 2026, PDF pp. 37 and 42), the one for SAN.ARTI., art. 12 (pp. 42-43), and the base of the overtime, arts. 22 and 28 (pp. 118-119 and 147). | corrected | The 30.00 a month of the EBNA was paid as a sum apart: the overtime, the indemnities and the leave left did not hold it. It is now pay of the month. The 13th stays 30.00 and the TFR leaves it out.<br>Art. 12, the 25.00 for SAN.ARTI., was a sum apart too. It is now pay of the month, out of the TFR: the clause calls it E.a.r. 'così come previsto dal presente c.c.n.l.', the element art. 11 defines. A declared reading.<br>Arts. 22 and 28: the maggiorazioni are on the retribuzione di fatto, which holds the superminimi. The file did not say so and refused the overtime of a worker with an element of his own. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, on the text of the pages with open questions, without this file nor its answers. | flagged | Confirmed as the better grounded reading, arts. 11, 22 and 28: the 30.00 are in the pay of the overtime, 126.60 for ten hours, in the ferie and in the 13th once, and out of the TFR.<br>OPEN, art. 11 (p. 42): the amount of 2022 comes 'con le modalità previste dagli accordi interconfederali in essere' and does not repeat the words written for the 25.00 (p. 37). The reader keeps them, as the new text changes the sum and the date.<br>OPEN, art. 28 (p. 147): the list of the retribuzione di fatto does not name the element; on that list alone ten hours are 124.43.<br>OPEN, art. 12 (pp. 42-43): the 25.00 for SAN.ARTI. have not those words. The reader finds better grounded that they stay out of the retribuzione di fatto of the overtime, 124.43 for ten hours; the file takes the reading more favourable to the worker, 126.24, and says so. As one of the 'altri elementi retributivi' of art. 28 they would be in the retribuzione globale di fatto of the ferie.<br>Confirmed, arts. 22 and 28: a superminimo of 100 is in the hour and in the 25%, 26.33 for two hours. |
| 2026-12-26 | claude-opus-5-6 (ai) | The general clauses of the CCNL and those of the sector Metalmeccanica ed installazione di impianti, EBNA print of 2026: arts. 7 to 12, 18 to 24, 26 to 37, 42 to 55 bis, 57, 58, 63 to 65, 68 and the allegati on pp. 255, 264-265, 341 and 358-367 (PDF pp. 34-43, 107-126, 129-147, 155-181, 185-203, 255); the scan of the signed renewal of 2024 for art. 55 bis (p. 17). | corrected | The file did not enrol in SAN.ARTI. the fixed terms of at least twelve months, had no Fon.Te., no permits (32 and 16 hours), no premium of 10% for the part-timers and the flexible schedule, no on-call pay, no top-up in maternity, no cap of the fines, and kept the overtime in the TFR.<br>The impiegati have five more days of ferie past 18 years of service.<br>No clause prices a day of absence: it was read as 1/26 of the month, and is now the hours not worked over 173.<br>The union dues (arts. 8 and 8 bis, p. 35) were not withheld.<br>The top-up of the illness of the operai ends on the 150th day, and not after five months of 30 days stretched by the calendar.<br>The notice at the end of an apprenticeship ran before the end of the training: it starts the day after (art. 27 point 19, p. 145).<br>The patron saint on a Sunday was not paid to the operai: art. 18 bis (p. 109) does not name the points in the sentence on the Sundays. A declared reading. |
| 2026-12-26 | claude-opus-5-6 (ai) | The sectors Orafi, argentieri ed affini, Restauro di beni culturali and Odontotecnica: arts. 16, 17 (mobility and first levels), 18 bis, 22, 27 points 7 to 9 bis, 29 (tables), 30 bis, 70 to 71, 75, 77 to 78, 80 to 83, 85 to 86, 90 to 91, 93 to 94, 97, 99 of the EBNA print of 2026 (PDF pp. 46-48, 75, 91, 103, 109-110, 118-120, 139-142, 150-153, 162-165, 205-243); the tables on the scan of the signed renewal of 2024 (pp. 28-29); the notice of Restauro, arts. 71 and 86 on the signed consolidated text filed at the CNEL. | corrected | The file held the tables of the sector Metalmeccanica ed installazione di impianti alone: an employer of the other three sectors was paid them.<br>The top-up of an injury of the operai of Orafi, Restauro and Odontotecnica ends on the 150th day.<br>The print of EBNA has the first column of the table of the Orafi wrong: the signed scan gives the amounts.<br>Art. 22 has no overtime rates for Restauro: those of the Orafi, in the same section, are taken, a declared reading. |
| 2026-12-26 | claude-opus-5-6 (ai) | The coverage notes, the sources and the census, row by row, against the print of EBNA of 2026 (2026-12-26T20:17:10Z): the articles on pay, hours, absences and end of the employment read; the classification (pp. 47-104) searched for amounts, hours and allowances, not read word by word; the annexes that are images read by OCR, or searched by keyword on it (pp. 281-336). | corrected | Notes of the first survey named third-party sites and rules now encoded: rewritten.<br>The CCNL has no clause for its workers paid by the hours worked beyond the 1 hour and 20 minutes for the Epiphany (p. 109): not owed on a monthly pay. |
| 2026-12-26 | claude-opus-5-6 (ai) | Who keeps the older increments of the metalworking firms: arts. 57 and 64, PDF pp. 187 and 197 of the EBNA print of 2026. Written at 21:41. | corrected | The older table is of who had matured the first increment on 27 November 1997, so of who was hired by 27 November 1995, two years before: the file asked the amount of who was hired until 27 November 1997 too. The sectors Orafi and Odontotecnica already had the day two years earlier. |
| 2026-12-26 | claude-opus-5-6 (ai) | The points raised by the reading of another model: the hourly base (art. 28, p. 147), the eight hours of permits past forty flexible hours (art. 19, pp. 114-115), the trasferta of Odontotecnica (art. 30 bis). Written at 22:00. | corrected | The supplements were measured on every allowance; art. 28 names the tabellare, the superminimi and the scatti: ten hours of overtime of a cash handler of level 4 were 131.62 and are 124.43.<br>The eight hours of permits past forty flexible hours were given in every sector: they are of metalmeccanica alone, the other sectors have theirs past forty-eight.<br>The trasferta of Odontotecnica had the amounts of metalmeccanica before September 2018, where the text prints 17.56 and 16.53: the older periods are out. |
| 2026-12-26 | claude-opus-5-6 (ai) | The clauses a second reader found without a census row or covered in part, each read again on the print of EBNA: classification (pp. 48-104, whole), holidays (pp. 109-111), notice (pp. 192-243), firms outside FSBA (pp. 40-42, 360, 366; Regolamento FSBA, arts. 1 and 3). Written at 22:15. | corrected | Odontotecnica, level 5 (p. 95): a typist, switchboard operator or archivist with a certificate passes to 4 after six months, 66.98 euro more a month: nothing said it, the run now does.<br>Operai (p. 109): the patron saint on another holiday was paid only on a Sunday; 67.13 euro at level 4 in December 2026.<br>Impiegati and Restauro (pp. 202, 222, 223, 242): who receives the notice may end it and owes nothing; the run said it had no rule.<br>A firm of Title I of D.Lgs. 148/2015 or of the FIS that applies the CCNL (pp. 41, 360) could not state its INPS sector and was charged FSBA. |
| 2026-12-26 | claude-opus-5-6 (ai) | The notes of the file, on the points a second reader contradicted or found short. Written at 22:46. Notes 2, 3, 9, 17, 19, 20, 21, 22 written again at 22:57, after the reader read them a second time. | corrected | The hours of the union officers were said to be five for each employee: they are five a month for each officer (art. 9, p. 36).<br>The 16 hours of permits of Restauro were valued on the minimum of metalmeccanica: 168.65 a year and not 153.25.<br>The twelfths of the thirteenth of an impiegato who leaves in the probation were called a reading of the clause: its words leave that impiegato out, and paying them is a choice, now said so.<br>Three amounts of the readings in favour of the worker were on the bare minimum while the note says with three scatti: 8.73, 6.39 and 228.00, not 8.43, 6.14 and 219.75. |
| 2026-12-26 | claude-opus-5-6 (ai) | What the reading of the groups of rules by another model contradicted: the early end of the notice, the overtime of the quadri, the cap of the fines, six notes. Written at 23:10. | corrected | Who receives the notice may end it owing nothing in arts. 67, 80 and 99 of the impiegati and in art. 81 of Restauro: it was given to the operai too, whose articles do not say it.<br>The quadri had no band for the overtime of a Sunday or of a rest day, which art. 22 leaves unpaid as the rest.<br>The three hours of the cap of the fines (art. 34) left out the levels 1S and 1QS. |
| 2026-12-26 | claude-sonnet-5-6 (ai) | What another model compared with the texts on 26 December 2026, with our values in view as statements to be tried: every rule with a source of its own, then the groups of rules, the notes, the census rows with no amount, and what was corrected on its reports. Sources: the print of EBNA of 2026 with its annexes, the signed renewal of 19 November 2024, the CCNL of 2021, the regulation of FSBA, four INPS circulars. The list is of the names of the statements, fixed before each reading. Entry written at 23:17. | corrected | No amount of the pay tables, of the increments nor of the notice bands was contradicted.<br>CORRECTED on its reading: the allowances out of the overtime hour, the eight hours of permits past forty flexible hours by sector, the trasferta of Odontotecnica before 2018, the early end of the notice kept from the operai, the overtime of the quadri on a Sunday or a rest day, the cap of the fines at 1S and 1QS, thirteen notes and eight census rows. Of note 19 the last words, on Restauro, were written after its last reading.<br>It still CONTRADICTS the cap of four hours of the fine for an unjustified absence: art. 23 bis gives it to the operai, the file to the levels 6 to 2 of every category and not to an operaio of Odontotecnica at 1 or 1S. The fine is stated by the caller and the difference is of an hour of base pay at most.<br>CHOICE, declared in the notes with their size: the twelfths of the thirteenth and the sickness pay of an impiegato in the probation, each illness on its own, the injury past 150 days, the rates of the Orafi and the 16 hours of permits for Restauro, the bank of hours paid in December, a banked Saturday hour past the third at 1.3125, the allowances of the quadri of Restauro, the holiday worked of Odontotecnica, the union dues on twelve payslips, the indemnity in the TFR of the impiegati.<br>NOT ON THE PAGES it had: the levels of the notice table of Restauro, a picture in the print, matched by the order of the rows; the INPS circulars 194/2014 and 108/2018; the 10% solidarity contribution; the laws the notes recall; hashes and dates of the sources; the texts of 25 November 2024 and the search for later agreements.<br>The settings hourly_base_method, individual_elements and overtime_bank_share of the sectors were left as rules of the program, with no clause to open. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1QS` | Level Quadro Super, Restauro: restorer with the functions of manager of the firm | € 2,820.94 | 2026-11-01 |
| `1S` | Level 1S, Odontotecnica: coordination of the main services, offices or production sectors | € 2,184.74 | 2026-11-01 |
| `1Q` | Level 1Q — quadri: high-responsibility managerial functions | € 2,106.03 | 2026-11-01 |
| `1` | Level 1 — white-collar employees with managerial functions | € 2,106.03 | 2026-11-01 |
| `2` | Level 2 — conceptual tasks or high technical specialisation | € 1,959.57 | 2026-11-01 |
| `2bis` | Level 2 bis — specialised tasks, high operative autonomy | € 1,850.31 | 2026-11-01 |
| `3` | Level 3 — qualified tasks with operative autonomy | € 1,779.22 | 2026-11-01 |
| `4` | Level 4 — qualified operative tasks, partial operative autonomy | € 1,676.98 | 2026-11-01 |
| `5` | Level 5 — simple tasks with minimal operative autonomy | € 1,615.17 | 2026-11-01 |
| `6` | Level 6 — elementary operations without autonomy | € 1,540.21 | 2026-11-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1Q` | € 32.94 |
| `1` | € 32.94 |
| `2` | € 29.08 |
| `2bis` | € 26.13 |
| `3` | € 24.29 |
| `4` | € 21.72 |
| `5` | € 20.24 |
| `6` | € 18.40 |

## Apprenticeship

**operai** (type: `percentage`)  
Destination levels: `5`, `4`, `3`, `2bis`, `2`, `1`, `1S`  
percentage: 1.00

**impiegati** (type: `percentage`)  
Destination levels: `5`, `4`, `3`, `2`, `1`, `1S`  
percentage: 1.00

**impiegati_centralinisti** (type: `percentage`)  
Destination levels: `5`  
percentage: 1.00

**restauro_livello_2** (type: `percentage`)  
Destination levels: `2`  
percentage: 1.00

**restauro_livelli_3_5** (type: `percentage`)  
Destination levels: `5`, `4`, `3`  
percentage: 1.00

**restauro_amministrazione** (type: `percentage`)  
Destination levels: `5`, `4`  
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

!!! note "dual_apprenticeship_contributions · inps_employer · impact unknown · resolved"
    A first- or third-level apprentice (D.Lgs. 81/2015 artt. 43 and 45) is paid by the CCNL dual_apprenticeship tracks. The INPS contributions of a third-level apprentice are those of the professionalising one (L. 296/2006 art. 1 c. 773); a first-level one pays the employer 5% (D.Lgs. 150/2015 art. 32 c. 1 lett. b, made structural by L. 205/2017 art. 1 c. 110), the 1.5% and 3% of a firm with up to nine employees staying in the first two years, with no NASpI, no 0.30% (lett. c) and no dismissal contribution (lett. a): INPS circ. 108/2018 par. 3.4 (HTML sha256 6704846f...).

    **Applies when:** `inps_employer` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the first-level rates of INPS circ. 108/2018 par. 3.4 (first_level_employer_rate) and no dismissal contribution; the hours of the final settlement are dual_final_settlement_hours (review of 2026-11-16).

!!! note "dual_final_settlement_hours · base_salary · impact unknown · resolved"
    A final-settlement run of a first- or third-level apprentice pays its month at Apprentice.hours and the ratei of the extra months at Apprentice.ratei_hours, the hours of the period they accrued over; a run liquidating ratei without them raises a missing-fact error.

    **Applies when:** `base_salary` applies; the run takes the engine code path; contract type in apprentice; run kind in termination.

    **Remediation:** Resolved: the ratei of the final settlement are weighed by Apprentice.ratei_hours.

!!! note "pension_extra_deduction_first_employed · pension_fund_contribution · impact unknown · resolved"
    A worker first employed after D.Lgs. 252/2005 came into force may deduct, in the twenty years after the fifth year of membership, the contributions above the annual cap within the room the first five years left, up to half the annual cap (art. 8 c. 6). The withholding agent applies it (AdE circ. 70/E/2007: the employer excludes the deductible contributions from the income of the ritenute): the worker states the deduction of the year as PensionFundEnrolment.extra_deduction, and contributions above the cap left with none stated carry the missing fact extra_deduction.

    **Applies when:** `pension_fund_contribution` applies; the run takes the engine code path.

    **Remediation:** Resolved: the extra deduction is an input of the enrolment.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL Area Meccanica artigianato 19 novembre 2024, stampa EBNA 2026 | associazione | — | [↗](https://www.ebna.it/wp-content/uploads/2026/05/EBNA-CCNL-2026.pdf) |
| Accordo di rinnovo del CCNL Area Meccanica artigianato 19 novembre 2024 e verbale integrativo 25 novembre 2024 (scansione firmata) | associazione | 2024-11-25 | [↗](https://confartigianatomarcatrevigiana.it/wp-content/uploads/2024/11/CCNL-MEC-ART.19.11.2425.11.24-BW.pdf) |
| CCNL Area Meccanica artigianato, testo EBNA del CCNL 17 dicembre 2021 (EBAT Trentino) | associazione | 2021-12-17 | [↗](https://www.ebat.tn.it/wp-content/uploads/2024/02/EBNA-Contratto-CCNL-Area-Meccanica_web_LR_compressed-1.pdf) |

??? note "Coverage notes"
    SCOPE: the crafts firms of metalworking and installation, goldsmiths, silversmiths and the like, dental laboratories and restoration of cultural heritage, whose associations are Confartigianato, CNA, Casartigiani and CLAAI. EmployerProfile.subsector is one of metalmeccanica, orafi, odontotecnica and restauro, each with its tables, increments, supplements, notice and allowances. Unstated, the run takes metalmeccanica and says so, but for the notice, which it asks the sector for.
    
    TEXTS: the CCNL printed by EBNA in 2026 (385 PDF pages), which joins the text of 17 December 2021 and the renewal of 19 November 2024 with the verbale of 25 November 2024; the signed scan of that renewal; the consolidated text filed at the CNEL (221687), read for the points where the print is in doubt. No later agreement was found on 26 December 2026.
    
    CONGLOBATED MINIMUMS: the tabellare holds the old base pay, the contingenza and the EDR, one amount since 16 June 2011 (EBNA print of 2026, PDF p. 154). The allowance of EUR 70.00 of the quadri and that of EUR 50.00 of who has funzioni direttive at level 1 (role 'funzioni_direttive', p. 149), art. 22, p. 120, are apart. The text gives a month's amount, 'esclusivamente per la definizione dei nuovi minimi tabellari', and does not name the thirteenth nor the TFR: it is paid as an ordinary element of the pay, and is not reduced by the percentage of an apprentice.
    
    2022 TRANCHES: three tranches CCNL 17.12.2021 (01.01.2022, 01.05.2022, 01.12.2022). They are of the first three sectors: a firm of Restauro that applied other tables could reach its own by the steps of p. 152. The runs of 2026 and 2027 do not use them.
    
    ADVANCES OF 2023: the accord of 21 December 2023 gave advances (AFAC), 50 and 46 euro at the level of reference, from 1 December 2023 and 1 April 2024: they became tabellare on 1 December 2024 (p. 147), and are held here as steps of it. The table 'fino al 30 novembre 2024' of the renewal is the second one; the runs of 2026 and 2027 do not use it.
    
    RENEWAL OF 2024: four increases, on 1 December 2024, 1 July 2025, 1 March 2026 and 1 November 2026, for the four sectors. The tables are on the signed scan (PDF pp. 27-29) and in the print of EBNA of 2026 (pp. 149-153). The first column of the table of the Orafi in the print (p. 150) is wrong: the scan is followed.
    
    HOURLY DIVISOR: 173 hours a month (art. 28, p. 147). Art. 28 has no divisor for a day: an absence is taken off by its hours over 173 (level 4 in March 2026: 76.62 on the minimum a day of eight hours), more than a 26th (63.73). The 26th is the quota of the impiegati for a holiday on a Sunday, and in Odontotecnica for a holiday they work (art. 18 bis, p. 110). The hour of the supplements holds the tabellare, the scatti, the superminimo and the elements owed in the place of EBNA and SAN.ARTI.: the allowances of the quadri, of the funzioni direttive, of the cash and of the Tecnico del restauro Senior are not in the 'retribuzione di fatto' of art. 28 (p. 147).
    
    SENIORITY INCREMENTS: every two years, at most five, in fixed amounts (metalmeccanica arts. 57 and 64, p. 187; orafi p. 207; restauro p. 208; odontotecnica pp. 227 and 237). Who had the first one on 27 November 1997 (orafi 7 October 1998, odontotecnica 4 December 1998) keeps the maximum of an older table, 119.82 a month at level 4 in place of 108.60, and apart from it what was frozen before: the run asks for the amount (SeniorityFact.earned) and pays the later table without it. The months of an apprenticeship ended before 2025 mature none ('decorrerà dal momento del passaggio in qualifica', arts. 57 and 64, pp. 185 and 195). Art. 27 point 19 (p. 145) counts the apprenticeship 'ai fini degli istituti previsti' by the CCNL, but the clause on the increments is the special one and point 19 bis starts them on 1 January 2025. So who was kept on and is given as Permanent has them left out in SeniorityFact: at level 4, for four years of training, 43.44 a month more on the other reading.
    
    APPRENTICES, OPERAI AND TECHNICAL IMPIEGATI (art. 27 points 7 and 9, pp. 139-141; metalmeccanica, orafi, odontotecnica): five years, by half years 70, 70, 75, 78, 80, 85, 88, 92, 100 and 100% of the tabellare of the level of destination; track 'operai'. Never more than the net pay of the qualified worker: at level 4 in March 2026 the last year is 1,598.03 and not 1,656.98. The sixth level is no destination, nor is the 1Q.
    
    INPS: reuses 2026-artigianato.json (ARTIGIANATO sector), one table for the operai and one for the impiegati and quadri. The firm has no CIGO nor CIGS: the wage integration of the crafts is the FSBA (Regolamento of 2024, art. 3), 0.45% of the employer and 0.15% of the worker up to 15 employees, 0.75% and 0.25% above, outside the INPS rate. A firm INPS puts in the industria or in the terziario states it (EmployerProfile.inps_sector) and pays no FSBA. The accord of 7 February 2018 (point 2, p. 360) kept the 0.60%, paid to the territorial body, on those of up to five employees: the run does not charge it, 10.33 a month at level 4 with three scatti: since 2022 the FIS of INPS covers the firms of that size that have no CIGO (circ. 76/2022), and the texts do not say whether the 0.60% goes on beside it.
    
    ADDITIONAL MONTHS: 13 (tredicesima). A quattordicesima is not provided for by the CCNL Artigianato Metalmeccanico. The renewal gives the twelfths of who leaves to 'l'impiegato non in prova' (signed scan p. 16). DECLARED CHOICE: the run pays them also to an impiegato who leaves in the probation, whom those words leave out, as in the other agreements with the same clause: 138.08 for each month at level 4 in March 2026. A firm that follows the words takes them off. The gratifica of the operai has no such condition (p. 155).
    
    APPRENTICES, OTHER TRACKS (art. 27 points 7, 9 and 9 bis, pp. 139-142): administrative impiegati three years at 70, 70, 75, 80, 85 and 90% ('impiegati'); switchboard two years at 70, 70, 75 and 80% ('impiegati_centralinisti', level 5). Restauro: level 2 five years at 80, 80, 85, 85, 90, 90, 95, 95, 100 and 100%, levels 3 to 5 as the operai, administration and services three years as the impiegati. The caller states the track from the duties. A title or a former apprenticeship makes the training six or twelve months shorter (pp. 137-140) and the suspensions of more than 15 days, 60 in all, longer: the caller states the end (Apprentice.training_ends_on) and the suspensions.
    
    APPRENTICE SENIORITY: apprentices accrue no scatti before 1 January 2025; from that date they accrue scatti of 10 euro each, not scaled by the apprentice percentage, on the cadence of the other workers, and those in service on that date accrue from it ('la maturazione dell'anzianità di servizio ai fini del riconoscimento degli scatti decorre da pari data', Art. 27 as renewed on 19 November 2024, signed scan p. 6). At the end of the apprenticeship the matured scatti are revalued to the amount of the final level.
    
    APPRENTICE INPS RATES (artigianato): 10% of L. 296/2006 art. 1 c. 773 plus the 1.61% NASpI and integrativo, 11.61% for the employer (3.11% and 4.61% in the first two years of a firm up to 9 employees) and 5.84% for the worker. The 0.91 reduction of the artisan employers does not apply to apprentices: 'sul contributo per gli apprendisti non trovano applicazione le riduzioni del cuneo contributivo di cui alle leggi n. 388/2000 e n. 266/2005' (INPS circ. 140/2012 par. 3.3, https://servizi2.inps.it/servizi/Bussola/VisualizzaDoc.aspx?sVirtualURL=/Circolari/Circolare%20numero%20140%20del%2014-12-2012.htm, sha256 67d04317e66825fdb2cf6aa0b3106e644d76461e3e6ec17cd456b307948701a7). The wage-integration contribution of the sector is the FSBA, paid outside INPS (F24, code EBNA), not part of the INPS employer rate.
    
    TERM: the renewal of 19 November 2024 runs from 1 January 2023 to 31 December 2026 (Art. 2, signed scan) and keeps applying until the next renewal takes effect; the tabellare of 1 November 2026 stays in force after 2026 until a renewal is read.
    
    FIRST- AND THIRD-LEVEL APPRENTICES (Art. 26, accordo interconfederale 1 febbraio 2018): modelled in dual_apprenticeship (first level 45/55/60/70% by year at the conventional level, third level 70% then 80% of the tabellare by half, or 80%; training at the employer 10% of the work pay, school hours unpaid). The INPS contributions of these apprentices are those of D.Lgs. 81/2015 artt. 43 and 45: a third-level apprentice pays those of the professionalising one, a first-level one the employer rate of INPS circ. 108/2018 par. 3.4 (5%, or the 1.5% and 3% of a firm with up to nine employees in the first two years), without NASpI, the 0.30% and the dismissal contribution.
    
    SICKNESS: operai (art. 58, pp. 189-190; art. 71 for orafi and restauro) the whole net pay from the fourth day, from the first in an illness of more than seven days, for 150 days; job kept nine months, ten in 24 months for several illnesses. Impiegati (arts. 65 and 78, pp. 199 and 219) the whole pay for two months and half for four, past five years three and five; job kept six or eight months, ten in 24. Odontotecnica: the operai (art. 86, pp. 229-230) as above, but up to the gross pay ('fino al 100% della retribuzione di fatto', without 'netta'), with the job kept nine months in 24; the impiegati (art. 97, p. 239) as the other impiegati. READING of its gross pay: at level 4 a week ill costs 75.99 of top-up in place of 68.31 up to the net. READINGS in favour of the worker: each illness of an impiegato starts again with the whole pay, where counting the illnesses of two years together would give half pay from the third month (up to five years of service, 828.49 a month at level 4); an impiegato ill or injured in the probation is paid too, though the job is kept to 'l'impiegato non in prova' and the pay is listed under the same seniorities: on the other reading nothing is owed by the firm (63.73 a day at level 4); in metalmeccanica the top-up of an injury goes on past the 150 days, to the recovery (art. 58, p. 190), and stops there in the other sectors.
    
    SCHOOL OBJECTIVES NOT MET (accordo interconfederale of 1 February 2018 point 9, in art. 26, p. 133): 'nel caso di mancato raggiungimento degli obiettivi formativi scolastici, all'apprendista non spetta, per il successivo anno di apprendistato, l'avanzamento delle percentuali retributive, ma riceverà anche per il successivo anno di apprendistato la percentuale retributiva percepita durante l'anno precedente'. The caller states Apprentice.advancement_held and the engine pays the year at the rate of the year before (dual_apprenticeship.primo_livello.school_objectives_hold).
    
    TERMINATION NOTICE: the ladder follows the sector (EmployerProfile.subsector) and, in metalmeccanica, orafi and odontotecnica, the category: arts. 62 and 67 (pp. 192 and 202), 75 and 80 (pp. 212 and 222), 91 and 99 (pp. 232 and 242); Restauro has one table for all (art. 81, p. 223). Without the sector the run asks for it. The clauses of the impiegati count the period of the notice in the service for the TFR 'anche se sostituito dalla corrispondente indennità' (arts. 67, 80 and 99, pp. 202, 222 and 243): read as the indemnity in the base of the TFR, for them alone. They also let who receives the notice end it at once and owe nothing; art. 81 of Restauro says it for all, arts. 62, 75 and 91 of the operai do not, and the run says it has no rule for a firm that ends the notice of an operaio who resigned. At the end of an apprenticeship the notice starts from the day after the training (art. 27 point 19, p. 145, and art. 42 c. 4 D.Lgs. 81/2015). In metalmeccanica and orafi the notices given to operai before 1 March 2025 had other terms, not held.
    
    PAID LEAVES WITHOUT AN EVENT: three days for a bereavement (art. 43, p. 174), the days of exam and the hours of the students (arts. 44 and 45, pp. 174-175), ten hours of assembly (art. 10, p. 36), the hours of the union officers (art. 9: five a month for each officer, in a firm of eight employees at least; art. 9 bis, the dental laboratories: three a year for each employee of the firm, sixteen at least), forty hours of the safety representative (allegato 2, p. 265), 25 and 16 hours of training (arts. 5 and 48), one of the three days at home after four months away (pp. 159-160), the half hour of the shifts (art. 18, p. 107): all paid, so the month stays whole and the caller states nothing. The run does not check their number. The unpaid ones are absences the caller states. The marriage leave is of who is past the probation (art. 52, p. 179): for who is not, the caller states an unpaid absence.
    
    READINGS IN FAVOUR OF THE WORKER, level 4 with three scatti in March 2026 unless another month is named. (1) Restauro has no rates in art. 22: those of the Orafi (8.73 more for eight ordinary hours at night than the 15%). (2) The 8% of the Orafi for the Sunday with a rest elsewhere also to the operai (6.39 for eight hours). (3) The hours worked on a rest day are paid on top of the month also to the operai (79.64 for eight hours). (4) Odontotecnica: 'superiore a 7 (sette) giorni 9 (nove) giorni' (p. 230) as seven: the first days of an illness of eight or nine days (228.00). (5) The patron saint on a Sunday is paid a sixth of the week to the operai too (p. 109: the sentence on the Sundays names no point), 67.13 in November 2026. (6) Odontotecnica: the custody of precious metals, 'pari a quello previsto dall'art.145' (p. 232), an article the CCNL does not have, as the 6% of the cash handling. (7) Restauro is not named by the clause of the 16 hours of permits (p. 114): they are given to it too, 168.65 a year on its minimum. (8) The 10% of the flexible hours is paid in both the regimes of art. 19 (p. 114), 119.45 for the 120 hours a year of metalmeccanica. (9) An operaio of Restauro has the notice of art. 81 and not the 25 days of art. 75: longer but for the sixth level past ten years, and for who resigns too.
    
    OTHER READINGS. The quadri and who has funzioni direttive have no pay for the overtime (art. 22, p. 120). The Quadro Super of Restauro has the 50.00 of p. 152 alone and its Quadro the 70.00 of p. 120: 20.00 or 70.00 a month more on other readings. The ordinary Sunday of an operaio of metalmeccanica with his rest on another day has no supplement (art. 22, p. 118). A third of the trasferta for the days in hospital is stated as a day with one meal (p. 158), for fifteen days at most, which the run does not count. The bank of hours left at the end of the year is paid in December, inside the twelve months of art. 21 (p. 117); a banked hour of a Saturday past the third is credited 1.3125 hours as the first three and not 1.575, 2.61 less each with three scatti, to be stated apart. The union dues are withheld on twelve payslips, not on the 13th: art. 8 (p. 35) does not say how many. A suspension the firm wants leaves the month of the impiegati of Orafi and Restauro whole, 'salvo diverso accordo tra le parti in sede sindacale' (art. 83, p. 224): the caller states no absence, or the one agreed. Odontotecnica, a holiday worked by an impiegato: p. 110 gives 'una quota giornaliera [...] pari a 1/26' whatever the hours, p. 112 and art. 95 (p. 237) 'Mensilità x ore lavorate / 173' for the 'festività lavorate'. The hours are paid, with the 45% of art. 22: at level 4 with three scatti eight hours are 110.20 in place of 63.21, but one hour is 13.78 in place of 63.21; below about 4.6 hours the 26th is more and the caller has to state the difference.
    
    BY SECTOR: the trasferta is that of art. 30 for metalmeccanica and of art. 30 bis for odontotecnica, 36.75 a day both; orafi and restauro have none in the text. The on-call pay (art. 31) is of metalmeccanica alone. The regional agreements (art. 7, pp. 34-35) may owe an element of their own: no table is held, the caller states the amount (IndividualElement).
    
    INPS RATES: the employer and worker rates of the artigianato come from the INPS tables of 2007 (circ. 136/2007, allegato 2) and 2014 (circ. 194/2014, allegato 1, Tabella 4.1), with the Fondo di garanzia TFR at the 0.20% of circ. 70/2023. No INPS table of the sector later than 2014 was found: that the same rates hold in 2026 is a maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). The contributions of every run rest on them.
    

## Raw data

The contract file this page is generated from: [`agreement/metalmeccanico-artigianato.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/metalmeccanico-artigianato.json).

## Usage example

```python
--8<-- "docs/examples/agreement/metalmeccanico-artigianato/example.py"
```
