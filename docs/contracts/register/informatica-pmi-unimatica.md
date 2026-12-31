# Registro tecnico: CCNL Comunicazione, Informatica e Servizi Innovativi PMI — Settore Informatico

| | |
|---|---|
| **Codice CNEL** | `G029` |
| **Settore** | informatica-servizi-innovativi |
| **Famiglia** | `ict-telecomunicazioni` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-04-08 |
| **Lavoratori** | 21.147 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 🤖 AI |
| **Clausole con risposta** | 96 su 96 |

[← Scheda del contratto](../informatica-pmi-unimatica.md)

??? note "Firmatari"
    - Unigec Confapi
    - Unimatica Confapi
    - SLC-CGIL
    - Fistel-CISL
    - Uilcom-UIL

## Copertura

Dal registro delle capacità del motore. Le funzioni che dipendono da un evento e quelle fuori dai dati di ingresso sono uguali per tutti i contratti: vedi la [matrice](../capability-matrix.md).

| | Calcolo di base di un contratto |
|---|---|
| ✅ | Ogni funzione di base si calcola dalle regole e dai dati della richiesta |
| ⏳ | Completo fino alla data scritta in **Limiti**: da lì serve un importo che le parti o gli enti non hanno ancora pubblicato |
| ⚠️ | I dati del contratto lasciano una funzione a metà già oggi: vedi **Limiti** |

| | |
|---|---|
| **Calcolo di base** | ✅ |
| **Limiti di questo contratto** | — |

Semplificazioni documentate: 1. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 87 verified / 1 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 🤖 AI | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-04-08 |
| **Ultimo controllo** | 2026-12-26 |
| **Ultimo aumento noto** | 2027-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | gpt-6-sol (ai) | corrected |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | gpt-6-sol (ai) | confirmed |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | gpt-6-sol (ai) | confirmed |
| 2026-12-26 | claude-opus-5-6 (ai) | corrected |
| 2026-12-26 | gpt-6-sol (ai) | corrected |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 80 - Tredicesima mensilità (impiegati) (p. 123): "Nel caso di inizio o di cessazione del rapporto durante il corso dell'anno, l'impiegato non in prova avrà diritto a tanti dodicesimi dell'ammontare della 13ª mensilità per quanti sono i mesi di servizio prestato. La frazione di mese non superiore ai 15 giorni non sarà considerata, mentre sarà considerata come mese intero la frazione di mese superiore a 15 giorni.". Match: more_than 15.

??? note "Controllo 2026-10-31: claude-opus-5-5"
    **Ambito:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Art. 70 (pp. 113-114): comporto 12 months within 36 months (1095 days), 180 days of 100% of the net pay and 6 months of 50%, counted over the 36 months before each day of absence, from day 1. The file kept 180 days of one illness: corrected to a cumulation over three years.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 30 of the renewal of 9 July 2018 (CNEL 90438, scanned pp. 35, 39, 40) and the renewals of 2021 (CNEL 133946) and 2025 (CNEL 216350).

    - Added the 30 and 24 month tracks; the apprentice accrues no seniority increment (art. 30 p. 40); limitations apprenticeship_duration_by_agreement and apprentice_seniority removed.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Arts. 36, 47 and 105: the renewal of 9 March 2021 (CNEL 133946, pp. 11-12) and the agreement of 9 July 2018 (CNEL 90438, pp. 73, 85), read from the OCR of the scanned PDFs by sha256; the renewal of 8 April 2025 (CNEL 216350) leaves them unchanged.

    - Replaced the unsourced overtime rates with the 2022 table; applied night, shift, holiday and travel.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The holidays paid on a Sunday: Art. 67 - Riposo settimanale e giorni festivi, PDF p. 110-111.

    - Art. 67 letter b) lists the 'giorno del Patrono della località dove ha sede lo stabilimento' and pays a 26th for 'una o più festività di cui alle lettere a) e b)' on a Sunday, unless the day is moved.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Minimi, travel allowance, ferie, overtime of the night-shift staff, premiums of the discontinuous workers, flex benefits, maternity, work injury and notice, read on the signed deposits of 2018, 2021 and 2025 and on the printed edition of 2021.

    - Art. 47: the file had the struck rates of the redline, 50/35/20%; the text in force has 30/20/10%. Level 5, March 2026: 28.59 a day, the fifth of the 39 hours over 169, instead of 39.72.
    - Art. 69: 175 hours and 30 minutes a year, 22.5 days of a week of five, with their accrual and their pay at the end; the file had 26 days without a source and no accrual.
    - Quadro: the 51.65 of the graphic sector were in the pay: 2,794.24 instead of 2,845.89 in 2026. The other levels match the table signed on 14 April 2025.
    - Art. 36: 61% for the overtime at night and on holidays of the staff of a night shift, 15% for the Sunday and the night of guards, drivers, custodians and porters: the file paid 55% to all.
    - Art. 10 bis: the flex benefits, 300 a year until 2027, were missing.
    - Arts. 53, 71, 74 and 82: the whole pay in the maternity leave and in the work injury and the notice were missing.
    - Day of absence: 1/26 had no clause behind it, only the quota of a holiday on a Sunday. It is now 7.8 hours over 169, the only day the CCNL defines: 97.18 instead of 80.98 at level 5 with two increments.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** Blind recheck of the same clauses by a separate model, on the text of the pages without signatures and, for the trasferta, on a crop of the scanned article; it had neither the values nor the readings of the file.

    - Trasferta: a first reading from the OCR alone, where the struck figures stand beside the new ones, took 50/35/20% as in force; on the image and the printed article it reads 30% and 150 km, 50 and 50 struck, then 20 and 10%, for the days of work. No divisor of the day in either edition: the day of the ferie, a fifth of the 39 hours, is a declared reading.
    - The eleven minimi at the three dates, the premiums of 55, 61 and 15%, the levels 7 and 9 of the discontinuous workers, the flex benefits, the 51.65 of the graphic sector alone, the whole pay in the maternity and in the injury and the notice terms are the same.
    - Notice: it reads the levels 8 and 10 as absent from the groups and level 8 as one of operai in the classification, 'Fino al 3° livello' as open between level 3 alone and level 3 and those below it, and the quadri as not named in the general terms: the file declares its reading of each.
    - Ferie: it reads 175 hours and 30 minutes in the signed text and 173 hours and 15 minutes in the print and does not choose; the file follows the signed text, the only figure that is four and a half weeks of the 39 hours.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Sickness of the signed agreement of 9 July 2018 (PDF pp. 21, 40, 75, 76), on the page images, the struck words left out: counts, pay, fixed-term workers and apprentices.

    - The counts held every sick day: hospital stays, therapies and up to 90 days of the absences over a month are now left out, and the short absences count twice from the fifth.
    - A fixed-term worker had the comporto of a permanent one: it is a quarter of the contract.
    - An apprentice had 12 months of comporto: art. 30 gives 15.
    - The rules cited the printed edition of 2021: they now cite the signed text, which has the same words.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Funds and cash allowance of the printed edition of 2021 (arts. 7, 59 and 83), the 90 days of the disabled workers of the renewal of 2025 and the contribution base in the note of Fondapi.

    - ENFEA Salute, 10.00 a month, and the bilateral contributions, 72 or 60 a year, were missing, and with them the 25.00 a month of the firm that does not pay them.
    - Fondapi: 1.2% each, on the pay of the TFR by the fund's own note; the CCNL prints no base.
    - The cash allowance of 7% and the 90 days more of comporto of a disabled worker were missing.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Hours of the part time, flexible hours, hour bank, shifts, overtime apart from the normal hours, standby and permits, in the signed texts of 2018 (pp. 25-26, 61, 71-72, 84-85) and 2021 (pp. 11-12) and in the printed edition of 2021 (arts. 29, 40, 41, 42, 98, 115).

    - The premiums of the elastic clauses (10%, 22%, 10% more on a short notice), of the supplementary hours past 30% of the year, of the flexible hours (10%) and of the hours banked (half) were missing.
    - The shift premiums were counted on the whole monthly pay: art. 40 names the minimo and the contingenza.
    - The overtime apart from the normal hours (31% for two hours at least, 61% for three), the standby (7% and 10% an hour) and the work on a call were missing.
    - The cash allowance is out of the normal pay (art. 115), so out of the thirteenth and of the hourly pay.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** General part of the printed edition of 2021: union dues, study permits, fines, pay in the TFR, training certified by a maker of hardware or software (arts. 21, 50, 51, 56, 61, 82), and the apprentices of the signed text of 2018 (pp. 38-41).

    - The union dues of 1%, the cap of three hours of a fine, the 150 hours of the right to study and the calendar week of the students were missing.
    - The further two months of notice after a certified training paid by the firm were missing.

??? note "Controllo 2026-12-25: gpt-6-sol"
    **Ambito:** Blind recheck by a separate model of the hours, standby, permits, apprentices, sickness, funds, cash allowance, dues, fines, study permits, certified training and absences without pay, on the text of the pages without signatures or names; it had neither the values nor the readings of the file.

    - The rates and the periods it was asked for agree with the file. Found: the premium of the Sunday worked with a compensatory rest is in the TFR (art. 115), now included; the base of the shift premiums was the minimo and the contingenza, words the edition prints for the graphic sector alone, now the hour of the month; the premiums of the shifts not occasional count in the thirteenth by their average of the year (art. 114), which the engine does not compute.
    - Texts it calls open, where the file declares its reading: the base of the shift premiums (23.92 for a night on the hour of the month, 23.35 on the minimo and the contingenza) and of the overtime premium, which the table of art. 41 does not name (15.45 for four hours, or 15.08); the 10% of a short notice added to the premium or in its place (32% or 10% on the hours added); the supplementary hours within the full time, for which it reads no premium at all where the file pays 22%; the minimum of two and three hours with the premium on the minimum (32.64) or on the hours worked (28.78); the standby on the hour of the month (13.95 for 16 hours) or on the minimo and the contingenza (13.62); the permits paid or lost at the end of the employment; the union dues without the EDR (20.55 for 20.65); the cash allowance in the TFR, which the edition does not settle.
    - Absences without pay of a whole month: no sentence of the agreement settles them and the reader gives no single figure. For 23 working days of 23 it lists 2,105.47 off, as in the file, a deduction by the hour past the month and a 26th a day that leaves 242.94; for 22 of 23 it calls 2,008.29 off and 97.18 left, as in the file, 'more coherent' than nothing left by a plain cap, beside 2,013.93 and 91.54 on the days of the month.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** The duties of a higher level done for a time (art. 37) and the sickness of a vertical part time (art. 27) and of the notice (p. 77).

    - The stretch of a month at the higher level paid the difference between the two levels to who has increments too (51.11 for nine weekdays of 22 from level 6 to 5 with three increments, March 2026); the clause owes the difference from the pay the worker has (34.62).
    - The sick days of a vertical part-timer were counted by the calendar against 180 and 365; the text counts the days agreed against 129 whole, 129 at a half and 325 of comporto, in proportion to the hours.
    - The 86 days at a half that the table gives a vertical part-timer are four months: the CCNL of 2006 has the same table beside an article that pays four; the renewal of 2018 made them six in the article and left the table.
    - An illness of the notice was paid as any other: up to the net pay, half past the 180 days; the text owes the normal pay less the INPS indemnity.
    - Seventeen clauses rested on the printed edition of 2021 alone; each is now cited from the signed text that holds it (2018, 2013, 2010) or from the CCNL of 2006 as printed by the union, with the edition as proof that it is still in the text. The Enfea Salute contribution and the 15% of the Sunday of the discontinuous workers stay on the printed edition: the first comes from an agreement of 25 October 2018 not found, while the signed renewal of Unionchimica of 2019 recites one of the same day with the same terms; the second is 14.54% in the text signed in 2018.

??? note "Controllo 2026-12-25: gpt-6-sol"
    **Ambito:** Blind recheck by a separate model of the higher duties, the sickness of a vertical part time and of the notice, on the text of the pages without signatures or names, and a list of every clause on money in the articles of the printed edition not read before; it had neither the values nor the readings of the file.

    - Same amounts: 34.62, 50.78 and nothing for the nine days of higher duties; 77.4 days whole and 195 of comporto for three days of five, 77 and 195 for three of six; 1,651.98 for the notice of an impiegato, whatever the days sick before.
    - It leaves open what the file declares as a reading: the half pay of a vertical part time for 86 days or for six months, the overtime, the thirteenth and the TFR on the difference of the higher duties, the INPS indemnity set against the gross pay in the notice.
    - No clause on money without a row or an exclusion in the articles it listed.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** The pay before the renewal of 2025, the biennial increments (art. 45), the sick days that count for the thirteenth (arts. 64 and 72) and the staff that came from another CCNL in 2001 (annex 14).

    - The sick days past the comporto matured the thirteenth; the two articles count them 'nei limiti della conservazione del posto'. They now stop, with the comporto of a permanent worker, of a fixed term, of an apprentice and of a vertical part time; the 90 days more of a certified disability mature nothing.
    - The increases of the renewal of 8 April 2025 were not measured, so a worker with up to 33,000 euro in 2025 had the ordinary IRPEF on them and an open issue: the table before the renewal is now in the file and they take the 5% of L. 199/2025.
    - The minimo of level 4 before the renewal is 1,518.10 in three texts and 1,518.13 in two; the file follows the table of 14 April 2025, which corrects the one of 8 April.
    - The overtime of a firm outside the bilateral funds was refused, as the file did not say whether its 25.00 euro are in the hour: they are.
    - The biennial increments rested on a private site; they are now cited from the CCNL of 2006, with the same amounts.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** The ferie and the permits of the sick days past the comporto (arts. 68, 77 and 40, renewal of 2025 p. 7), the shift premiums in the thirteenth and in the normal pay (arts. 114 and 115) and the readings the blind rechecks of the whole file left open.

    - The ferie of an operaio matured whole past the comporto; art. 68 counts the sickness 'nei limiti della conservazione del posto'. What is above the four weeks of the law now stops, 19.5 hours in twelve months.
    - In the 90 days a certified disability adds, the permits and the ferie above the four weeks matured for every category; the renewal of 2025 stops the seniority of every institute. They now stop.
    - The premiums of the shifts not occasional were in no thirteenth, sickness, injury, maternity, notice or holiday on a Sunday. The caller now states their average; without it the run of a worker known to be on shifts says what is missing.
    - Three readings are now written with their amounts: an impiegato who leaves in the probation has the twelfths of the thirteenth, the 90 days of the long absences are out of the quarter of a fixed term too, and the shift premiums count in every institute paid on the normal pay, not in the thirteenth and the ferie alone.

??? note "Controllo 2026-12-25: gpt-6-sol"
    **Ambito:** Blind reading in three packets of 35 questions, on the pay, the absences and the hours, by a separate model that had neither the values nor the readings of the file. The values are checked on the printed edition of 9 March 2021 and on the signed renewals of 2018, 2021 and 2025. The pages of 2006, 2010 and 2013 that the file also cites were not given to the reader: they have signatures and names.

    - No pay error found. The eleven minimi at the three dates of the renewal, the contingenza and the EDR, the biennial increments, the three periods of the apprentices, the premiums, the standby, the permits, the travel percentages, the fines, the study hours, the 72 and 60 euro of the bilateral bodies (69 and 57 up to 20 hours a week), Enfea Salute and the terms of notice are the same. After it was compared with the file, four readings were written there with their amounts: the thirteenth of an impiegato who leaves in probation, the quarter of a fixed term with the 90 days that do not count, the impiegato without INPS on a fixed term and the institutes that hold the shift premiums, where the file takes the reading more favourable to the worker: it quotes the definition of the normal pay and the article on the shifts, and says of neither that the list of institutes is closed.
    - The clauses of 25 December are in its reports too: art. 68 credits to the ferie of an operaio the sickness 'nei limiti della conservazione del posto' and art. 77 has no such list for the impiegati; the 90 days of a certified disability mature no institute, the ferie included; art. 114 puts the shift premiums in the thirteenth by their average of the year. That sickness, injury, maternity, notice and a holiday on a Sunday hold that average too is our reading of art. 115 on the page images: it was not asked about it. The four weeks of the law, which it was not asked about, are our addition: it uses no law.
    - OPEN, pay: level 1 before 2025, 2,052.95 in the print and 2,057.95 in the signed table of 2025, followed here; the ferie, 173 hours and 15 minutes in the print and 175 hours and 30 minutes in the signed text of 2018, followed here; the apprentice on the whole pay of the level (1,752.42 for level 7) or on its minimo alone (1,222.46); the thirteenth of an impiegato who leaves in probation; two holidays on one day, one 26th (79.43) or two; an unpaid day by the hours (95.32 at level 5) or by the 26th (79.43); the cash allowance in the TFR, 127.86 a year at level 5.
    - OPEN, absences: the days past the 180th of an apprentice; the 90 days on the quarter of a fixed term; the worker without INPS on a fixed term; how a fraction of a day of a vertical part time is rounded; the notice while the worker is ill; the indemnity in lieu of notice and the overtime of every month in the TFR; the group of the quadri and of the levels 8 and 10 in the notice.
    - OPEN, hours: the base of the premiums and of the standby, the hour of the month or that of the minimo and the contingenza; the 10% of a short notice added to the premium or in its place; the supplementary hours within the full time; the minimum of a call; the day of the travel allowance, which no text divides; the permits left at the end; the base of FONDAPI and of the union dues; the study hours of a part-timer.

??? note "Controllo 2026-12-26: claude-opus-5-6"
    **Ambito:** The INPS sector of the firms that apply the CCNL, against the classification manual of 2021 and art. 49 L. 88/1989 (26 December 2026, 09:54).

    - Corrected: the file read the industria for every firm. The manual gives the production of software CSC 10635 (PDF p. 218) and the IT consultancy CSC 70708 (p. 219): meta.inps_sectors industria and terziario, with inps_sector_default. For a consultancy firm of ten employees, level 5 in 2026 (2,065.18 a month), the worker paid 5.51 a month less than due and the firm 21.75 less, and no notice said so.
    - The funds of the CCNL (ENFEA Salute, the bilateral funds of the Confapi system, Fondapi, the flex benefits) are fixed amounts or rates that do not follow the sector. The CIGO or the FIS is in the rates of each sector.

??? note "Controllo 2026-12-26: gpt-6-sol"
    **Ambito:** What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: unimatica blind (hours, open, pay, travel) (4 packets, 33 questions; blind); unimatica full (absence, hours, pay) (3 packets, 35 questions; blind); INPS sector of the software firms (1 packet, 8 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the note on the INPS sector alone, as a statement, with our words in view: the other notes were not given to it. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries.

    - Notes not given to the second model, not listed: every one but note 9.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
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

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    APPRENTICESHIP — QUADRO (Q) NOT MODELLED AS DESTINATION: Art. 52 and Art. 64 contain no affirmative listing of Q as an apprendistato professionalizzante destination. A reading: Q is omitted from destination_levels of the general track.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| CCNL UNIGEC/UNIMATICA Confapi, ipotesi di rinnovo 8 aprile 2025 e verbale correttivo 14 aprile 2025 (CNEL 216350) | associazione | 2025-04-14 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/216350) |
| https://www.cdltorino.it/ccnl-informatica-piccola-industria-rettifica-tabelle-retributive/ | tabella_retributiva | 2025-04-14 | [↗](https://www.cdltorino.it/ccnl-informatica-piccola-industria-rettifica-tabelle-retributive/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=302 | tabella_retributiva | 2025-04-14 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=302) |
| https://slc.cgil.it/ccnl/20210309-CCNL_CONFAPI_UNIGEC_UNIMATICA.pdf | altro | 2021-03-09 | [↗](https://slc.cgil.it/ccnl/20210309-CCNL_CONFAPI_UNIGEC_UNIMATICA.pdf) |
| CCNL informatica PMI (Unimatica-Confapi), accordo di rinnovo 9 luglio 2018 (deposito CNEL, accordo 90438, scansione firmata) | cnel | 2018-07-09 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/90438) |

??? note "Note di copertura"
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
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/informatica-pmi-unimatica.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/informatica-pmi-unimatica.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): [annual_conguaglio](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/informatica-pmi-unimatica_annual_conguaglio.json), [employer_cost](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/informatica-pmi-unimatica_employer_cost.json), [extra_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/informatica-pmi-unimatica_extra_month.json), [ordinary_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/informatica-pmi-unimatica_ordinary_month.json), [partial_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/informatica-pmi-unimatica_partial_month.json), [termination](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/informatica-pmi-unimatica_termination.json), [variable](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/informatica-pmi-unimatica_variable.json).
- Casi di riferimento: [3_2026_generated](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/reference_case/informatica-pmi-unimatica_3_2026_generated.json).
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/informatica-pmi-unimatica.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/informatica-pmi-unimatica.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/informatica-pmi-unimatica/example.py"
```
