# Registro tecnico: CCNL Acconciatura ed Estetica — Confartigianato/CNA

| | |
|---|---|
| **Codice CNEL** | `H515` |
| **Settore** | acconciatura ed estetica |
| **Famiglia** | `servizi-persona` |
| **Settore fiscale** | `artigianato` |
| **Ultimo rinnovo** | 2024-05-20 |
| **Lavoratori** | 129.883 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 🤖 AI |
| **Clausole con risposta** | 88 su 88 |

[← Scheda del contratto](../acconciatura-estetica-confartigianato.md)

??? note "Firmatari"
    - Confartigianato Benessere-Acconciatori
    - CNA Unione Benessere e Sanità
    - Casartigiani
    - CLAAI
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTUCS-UIL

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

Semplificazioni documentate: 0. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 50 verified / 2 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 🤖 AI | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-05-20 |
| **Ultimo controllo** | 2026-12-26 |
| **Ultimo aumento noto** | 2026-10-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | gpt-6-sol (ai) | flagged |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | gpt-6-sol (ai) | flagged |
| 2026-12-26 | gpt-6-sol (ai) | corrected |

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 20 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** FSBA ordinary contribution, art. 3 of the 2024 regulation, read on the text layer (analysis by a separate model session).

    - Added parameters.solidarity_fund FSBA: 0.45%+0.15% up to 15 employees, 0.75%+0.25% above, on the INPS base, fixed terms included.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** INPS circ. 140/2012 par. 3.3 on the apprentice contribution, against the research of a separate model session.

    - The cuneo reductions (0.91) do not apply to apprentices: the artigianato apprentice rates of the bundle are confirmed.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, patron; divisor 26

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:rest_day], bands[3:sunday], none.shift_work.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.
    - Left out: bands[0:night]: quote skipped; bands[1:holiday]: quote skipped; bands[2:rest_day]: quote skipped; bands[3:sunday]: quote skipped; none.shift_work: skipped.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (prospetto apprendistato professionalizzante, PDF p. 1): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant RESPONSABILE_TECNICO = false: La tabella percentualizza la retribuzione tabellare, non l’indennità separata di responsabile tecnico; quest’ultima richiede designazione e qualifica.
    - Clause: mesi          %        retribuzione tabellare            tot.mese          %      retrib. tabellare            mensile

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[2:rest_day]: the bundle already has a rest_day band; bands[3:sunday]: the bundle already has a sunday band; travel: kind none applied by hand; none.shift_work: skipped.
    - Night band U_NIGHT_0: hours_paid_apart set to false. Art. 14 (PDF p. 22) fixes 40 weekly hours and the hourly pay as the monthly pay divided by 173, so an ordinary night hour is already in the monthly pay; art. 16 (PDF p. 23) adds 35%, not a second hourly pay.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The INPS rates of the artigianato employees against the INPS tables of 2007 and 2013 and circ. 70/2023.

    - The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json).

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 38 notice, verbale integrativo of 21 May 2024, PDF p. 3.

    - Read on the OCR of the page: 20 working days for levels 1-3, 15 for level 4, from any day of the month, for a dismissal or a resignation.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 16, PDF p. 23 (page image).

    - Overtime on a Sunday with the rest on another day took the 25%: the Sunday is festivo, 50%.
    - Night overtime on a holiday had no rate and was refused: 50%.
    - 25% and 50% match the text; they were cited to a secondary table.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 13: the category each level admits, on the page images of the agreement of 20 May 2024 (pp. 10-13, 15 and 16) and of the CCNL of 2011 (pp. 18-19).

    - Level 1 was reserved to the impiegati and levels 2 and 3 to the operai: a hairdresser of level 1 stated as operaio and a receptionist of level 2 stated as impiegato were refused, and an unstated category was taken for the one of the level.
    - The allowance of the Responsabile Tecnico was also at level 2 and ran from 1 February 2023: art. 13 has it at level 1 alone, from the signing of 20 May 2024.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** The clauses that change a pay: arts. 9, 9 bis, 14, 17, 19, 25 point 7, 28, 31, 33, 37 and 61 bis, on the CCNL of 3 October 2011 and the renewals of 8 September 2014, 10 October 2022 and 20 May 2024, with the accordo interconfederale of 17 December 2021. The renewal of 2014 had not been read whole before.

    - The renewal of 8 September 2014 rewrites arts. 17, 19, 25 and 31 and was in no list of the texts in force: the supplementary hours of a part time have 20%, and the kind was refused.
    - Missing and not signalled: the 10% of the cashier (art. 37), the two funds and the E.A.R. of a firm outside them (30 and 25 a month on 13 months), the net cap of the apprentice at the pay of the qualified worker.
    - The tracks did not say how long the training lasts (2024, p. 4: 5 years, 4 and a half with a diploma, 18 months, 3 years for the impiegati): a clerk kept on at level 2 stayed at 85% of the minimo.
    - Missing and refused or blocked: the injury at 100% of the net, the 16 and the 32 hours of permits, the accrual and the settlement of the ferie, the 10% of the flexible weeks, the two months at 30% of the violence leave.
    - A day of absence was a 26th of the month from a web table: art. 14 pays the hour at 1/173, so a day of the week on five days is 8 hours.

??? note "Controllo 2026-12-25: gpt-6-sol"
    **Ambito:** The same clauses, read on the pages alone in four groups (funds, hours, absences, apprentices), with questions that did not give our amounts.

    - Confirmed, on 1,495.25 a month: the hour at 1/173, eight unpaid hours 69.14, ten hours of overtime 108.04, four supplementary hours 41.49, the 10% of eight flexible hours 6.91, the 16 and the 32 hours of permits (25.36 on six days), the ferie of 20, 22, 24 and 26 days.
    - Confirmed: the cashier 155.27 on the minimo alone; the waiting days whole from the first day only past eight days of sickness; the injury at 100% of the net; the two added months of the violence leave 441.60 each, with no 13th and no ferie; the lengths of the training, 5 years, 4 and a half, 18 months and 3 years; the net cap of the apprentice, 1,419.63.
    - OPEN, art. 9 bis (2022, p. 3): the clause of SAN.ARTI. does not say that its 25.00 enter the other institutes, nor that they follow the hours of a part-timer or the percentage of an apprentice. The reader finds better grounded a sum apart, whole. The file gives it the effects of the element of art. 9 point 4, which has the same name, and the proportion of the pay (D.Lgs. 81/2015 art. 7 c. 2): 12.50 at half time.
    - OPEN: a day of absence. Art. 14 gives the hour alone; the reader finds eight hours at 1/173 better grounded than 1/26, as the file does. Half a month of the violence leave would be 220.80 for the reader; the file counts its days at the daily quota.
    - OPEN: eight hours worked on a weekday holiday, 1.35 beside the monthly pay for the reader; the part of a starter in the 32 hours of compensatory rest, whose twelfths the text does not state.
    - Read again after the report: its 12.65 for the bilateral fund is an error of the text layer. The page image of the agreement of 17 December 2021 has 11.65, as the file.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** The clauses left after the ones that change a pay: arts. 12, 18, 19 lett. b, 20, 25 points 13 and 14, 30, 31, 32, 39, 42, 44, 54 and 67, on the same four texts.

    - Missing, with a notice of a clause not modelled: the maternity and the parental leave at the INPS indemnity alone, the marriage leave with the seven days INPS owes to the operai, the recall to arms.
    - Missing and refused: the overtime put in the bank of hours, the hours of a part time moved or added under an elastic clause (10% and 15%), the notice at the end of an apprenticeship.
    - Missing and not signalled: the twelve months more of comporto of a serious illness, the comporto of a vertical part time, the cap of the fine at three hours, the 150 hours of study, the 1% a side of Fon.Te.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** Every article of the four signed texts, against the file and its census: the clauses with no rule, the records with no verified source, the notes.

    - Art. 40 of 2014 has the firm top up the share of the thirteenth INPS pays in the compulsory leave: 20% of those months, where the file paid them whole.
    - Missing: the training lengthened by suspensions of sixty days in all, the leaves out of the seniority (rehabilitation, training, personal reasons), and the days of tuberculosis out of the comporto.
    - Seniority, classification, thirteenth, sickness, Sunday holidays and hourly parental leave, overtime and the premiums rested on a summary, an unsigned copy or an earlier renewal: each now cites the signed page. No amount changes.
    - The notes quoted web pages of third parties for the pay and the percentages: rewritten on the signed texts.
    - One illness was held to 365 days, below the 639 and 730 of a serious illness: a worker with cancer was reported past the comporto from the second year.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** Art. 19 lett. b) and c) of the renewal of 8 September 2014 (pp. 4-5): the premium of the hours an elastic clause adds, after the blind reading.

    - The hours added take the 20% of the supplementary work, with either notice, and no more the 10% and 15% that lett. b) prints for the hours moved: ten hours at level 3 with three increments are 103.72 and not 95.07 or 99.40.

??? note "Controllo 2026-12-25: gpt-6-sol"
    **Ambito:** Every clause that moves money, in seven blind packets (pay, months, days, leave, notice and apprentices, two of open choices), read on the text and the image crops of the pages alone, without our values nor our readings; the pages with names, addresses or signatures were left out or cut. The INPS rates of the apprentices were read by the same model on 24 December 2026 for another artisan CCNL, on circ. 108/2018 and 140/2012. The answers were compared with the file by claude-opus-5-6.

    - MATCH: the minimi of the four levels from February 2023 to October 2026 and the part of the renewal of 2024 in them (163.00 at level 3 in January 2026); the increments of 9.30, 8.26, 7.75 and 7.23; the 100 euro of the technical manager at level 1; the cashier at 10% of the minimo; the two elements of 30 and 25 euro as two obligations; the percentages and the lengths of the four apprentice tracks; the notice of 20 and 15 working days; the fine of three hours; the 150 hours of study; Fon.Te. at 14.72; FSBA at 0.15% and 0.45%, 0.25% and 0.75%; the INPS rates of the apprentices.
    - MATCH: the twelfths of the thirteenth past 15 days (1,246.04 for a hire on 16 March, 1,121.44 on the 17th); a holiday on a Sunday at 57.51; the marriage leave; the sickness and its comporto; the injury at 100% of the net from the first day; the 16 hours of permits, the 32 and 25.36 of rest; the bank at ten hours for eight; the 10% of the flexible weeks; the 20% of the supplementary hours, the 10% and 15%, 3% and 4% of the hours moved in a part time; the 441.60 a month of the violence leave.
    - MATCH on the readings, 1,495.25 a month: a day of absence is eight hours at 1/173, 69.14, better grounded than 1/26, 57.51 (two packets, medium); the firm owes 1,010.17 of a thirteenth of 1,515.25 after five months of maternity, the whole twelfths worked and 20% of the others (high); the five days of the father leave 75.75 less than the month (medium in one packet, open in two, which had no INPS day); twenty days of ferie left are 1,382.89 (high); the element of SAN.ARTI. at 25 euro, 12.50 at half time.
    - CORRECTED after the reading: ten hours ADDED to a part time by an elastic clause were paid with the 10% or 15% of lett. b), 95.07 or 99.40, a premium the clause prints for the hours moved. One packet gives 103.72, the 20% of the supplementary work (medium), another 86.43, no premium (medium). The text does not settle it, and the file now pays 103.72, the reading for the worker.
    - THE READER LEANS THE OTHER WAY, for the worker. (1) 4 October 2026, a Sunday: 57.51 due by L. 260/1949 art. 5 (medium, two packets); the file pays nothing, since art. 28 point 4 names 'quelle di cui al punto 3', a closed list. (2) The four rests of who is hired in the year: all four in one packet (medium), open in another; the file counts twelfths, two for a hire on 1 July, 138.29 less. (3) The element of SAN.ARTI. in the TFR: art. 9 bis does not take it out (low); the file does, as art. 9 point 4 for the element of the same name: 24.07 a year.
    - THE READER LEANS THE OTHER WAY, against the worker; the file keeps the reading for the worker. (1) Three days of cures of a disability: 0.00, the waiting days of the sickness (medium); the file 207.43. (2) Four hours of overtime at night alone, or on a holiday alone: 46.67 at 35% in one packet (low), 51.86 at 50% in another (medium); the file 51.86. (3) Eight ordinary hours on a holiday: 24.20, the premium alone (medium); the file 93.34, the hours again, which L. 260/1949 art. 5 owes to who has a fixed pay. (4) The ferie of who is hired on 14 January: the months run from the day of hire (medium) or are calendar months served whole (low); the file counts January, 1.67 days. (5) The hours of a bank whose agreement is silent on the premium: eight hours and 17.29 (medium); the file ten hours.
    - THE READER LEANS THE OTHER WAY, with no side: the comporto of a vertical part time by the calendar year (high); the file counts the 365 days that end on the day, its reading of 'anno solare' in every CCNL. A day of a part time of three days a week: eight hours at the hour of the full time, 69.14 (medium); the engine divides the reduced pay, less taken off.
    - OPEN for the reader and declared in the file: the months of the violence leave run on from the first day, with no accrual (low); the special illnesses and the tuberculosis out of the common comporto (medium); the seniority in an unpaid personal leave; the day the sum of the hours of one date stops at; the indemnity of a notice not worked, 1,495.25 or 1,380.23 on 260 days a year, 1,472.59 in the file for the notice of 31 March 2026, on the working days of the period. Not asked to the reader: the INPS minimum on the months of the violence leave, 142.64 withheld of 441.60.
    - The payslip of March 2026 at level 3 was computed by another payroll program from its own table: base salary, gross and TFR are the same to the cent, the other differences are in the validation packet.
    - The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 23 to 22, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes). With them go 2 of the 9 ids of rechecks, whose list the entry no longer covers: 2026-11-14-ai-artigianato-apprentice-inps, 2026-12-25-ai-acconciatura-whole-text.

??? note "Controllo 2026-12-26: gpt-6-sol"
    **Ambito:** What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: accbl (4 packets, 21 questions; blind); accbl2 (7 packets, 70 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. Added at 11:46: a blind reading of the points that were left out (packet leftovers-9, one question each).

    - parameters.health_funds, EBNA: the reader gave 12.65 a month, the file has 11.65: read again on the image, 11.65 is printed. No money moves.
    - The second model contradicts these notes; read again on the page, the file is right: note 1: the reader had single pages, not the whole texts; whether each was read whole is no fact of the pages; note 5: the note says the old tables are not in the file; the reader took it as not on the pages.
    - Names of earlier entries that the file no longer has, listed here under the current one: parameters.renewals (was renewals).
    - INPS RATES, read blind: the tables of 2007 (circ. 136/2007, p. 14) and of 2014 (circ. 194/2014, Tabella 4.1) give the same figures: worker 9.19, employer 26.93 for an operaio and 24.71 for an impiegato; Fondo di garanzia 0.20 (circ. 70/2023). The second model finds no table of the sector after 2014: the continuity to 2026 is our decision, not on a page. The words of the note were corrected, no value changed.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1` | Level 1 — technical director / senior supervisor | € 1,722.76 | 2026-10-01 |
| `2` | Level 2 — specialist worker / technical supervisor | € 1,573.78 | 2026-10-01 |
| `3` | Level 3 — qualified worker (hairdresser/beautician) | € 1,492.00 | 2026-10-01 |
| `4` | Level 4 — auxiliary worker / entry-level apprentice | € 1,406.73 | 2026-10-01 |

## Semplificazioni note

### Di questo contratto

Ogni voce è un limite noto del modello. Un limite aperto che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento di ogni risultato a cui si applica (`open_limitation`); il risultato elenca quelli che lo riguardano in `assurance.limitations`.

Nessuna semplificazione registrata.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| Ipotesi di accordo per il rinnovo del CCNL Area Acconciatura ed Estetica, 20 maggio 2024 (scansione firmata) | associazione | 2024-05-20 | [↗](https://confartigianatomarcatrevigiana.it/wp-content/uploads/2024/05/CCNL-AREA-BENESSERE-22.5.2024-NR.9-H515.pdf) |
| Accordo di rinnovo del CCNL Acconciatura ed Estetica, 10 ottobre 2022, con le tabelle del 14 ottobre (scansione firmata) | associazione | 2022-10-10 | [↗](https://confartigianatomarcatrevigiana.it/wp-content/uploads/2022/10/CCNL-ACCONCIATURA-CON-TABELLE-10.10.2022.pdf) |
| Accordo di rinnovo del CCNL Acconciatura ed Estetica, 8 settembre 2014 (scansione firmata, copia CNA) | associazione | 2014-09-08 | [↗](https://www.cna.it/wp-content/uploads/2021/01/Accordo-di-rinnovo-CCNL-Acconciatura-ed-Estetica-8-settembre-2014.pdf) |
| CCNL per i dipendenti dalle imprese di acconciatura, estetica, tricologia non curativa, tatuaggio, piercing e centri benessere, 3 ottobre 2011, stesura del 7 maggio 2012 (copia UILTuCS) | associazione | 2011-10-03 | [↗](https://uiltucsemiliaromagna.it/wp-content/uploads/2019/11/CCNL-Acconciatura-ed-estetica-2010.pdf) |
| Accordo interconfederale artigianato sulla bilateralità, 17 dicembre 2021 (scansione firmata, copia CNA) | associazione | 2021-12-17 | [↗](https://www.cna.it/wp-content/uploads/2022/02/Accordo-interconfederale-Bilateralita-17-dicembre-2021.pdf) |

??? note "Note di copertura"
    SCOPE: the hairdressers, beauty centres, tricologia, tattoo and piercing firms, wellness centres and pet groomers whose associations are Confartigianato, CNA, Casartigiani and CLAAI (art. 1; art. 13 of 2024, pp. 10-16).
    
    TEXTS: the CCNL of 3 October 2011 (stesura of 7 May 2012), the renewals of 8 September 2014 (arts. 2, 12, 17, 19, 22, 25, 31 and 40), 10 October 2022 (arts. 2, 9, 9 bis, 11, 13, 22, 25, 32, 44, 46, 59 and 61) and 20 May 2024 (arts. 2, 13, 22, 25, 38 and 61 bis), each read whole on the signed copy, with the accordo interconfederale of 17 December 2021 on the bilateral fund and the verbale of 21 May 2024 on the notice. Each renewal names the one before.
    
    SALARY: one conglobated tabellare, without contingenza nor EDR. The renewal of 20 May 2024 raises level 3 by 183.00: 70.00 in May 2024, 50.00 in January 2025, 43.00 in January 2026, 20.00 in October 2026 (tables, pp. 17 and 20-21). Before it, the last tranche of the renewal of 2022, from February 2023: 1,511.46, 1,380.74, 1,309.00 and 1,234.19. The contract ends on 31 December 2026 and goes on until the next renewal (art. 2). The lump sum of 80 euro of 2024 (p. 17) was paid in June and July 2024: a run of those months does not hold it.
    
    HOURLY DIVISOR: 173 (art. 14 of 2011, p. 22), for 40 hours a week.
    
    ADDITIONAL MONTHS: thirteen. The firm may pay the twelfths of the thirteenth by the month with the consent of the worker (art. 40 of 2014, p. 15): the run pays it once, for the same sum in the year.
    
    APPRENTICES (art. 25 of 2024, pp. 3-9): the percentages of the four tables from 1 October 2024, for the contracts in force too (p. 6); level 3 is the destination of several tracks, so state Apprentice.track. The training ends at the months of the group, moved by the suspensions of ten days or more that reach sixty together (Apprentice.suspension_days; empty for none, asked only when the months are over). State Apprentice.training_ends_on for the months served with another firm and for the three years at most of a small or medium firm that is not artisan. The tables before October 2024 (renewal of 2022, p. 9) had the first year at 65% and the first half-year of the second group at 63%: they are not in the file.
    
    PAID LEAVES WITHOUT AN EVENT: three working days for the serious illness of a relative (art. 48), three for a bereavement or a calamity (art. 49), the day of a gift of blood (art. 51), the days of exam (art. 55), twenty hours a year of professional training (art. 58), the hours of the union officers (art. 8: two for each employee, eight a year at least, none in a firm with one qualified employee): all 'retribuiti', so the month stays whole and the caller states nothing. The run does not check their number.
    
    RESPONSABILE TECNICO: at least 100 EUR a month for 13 months to a worker of level 1 with that role (role 'responsabile_tecnico'), from 20 May 2024; a higher amount agreed is an individual element.
    
    INPS: reuses 2026-artigianato.json (ARTIGIANATO sector).
    
    APPRENTICE INPS RATES (artigianato): 10% of L. 296/2006 art. 1 c. 773 plus the 1.61% NASpI and integrativo, 11.61% for the employer (3.11% and 4.61% in the first two years of a firm up to 9 employees) and 5.84% for the worker. The 0.91 reduction of the artisan employers does not apply to apprentices: 'sul contributo per gli apprendisti non trovano applicazione le riduzioni del cuneo contributivo di cui alle leggi n. 388/2000 e n. 266/2005' (INPS circ. 140/2012 par. 3.3, https://servizi2.inps.it/servizi/Bussola/VisualizzaDoc.aspx?sVirtualURL=/Circolari/Circolare%20numero%20140%20del%2014-12-2012.htm, sha256 67d04317e66825fdb2cf6aa0b3106e644d76461e3e6ec17cd456b307948701a7). The wage-integration contribution of the sector is the FSBA, paid outside INPS (F24, code EBNA), not part of the INPS employer rate.
    
    INPS RATES: the employer and worker rates of the artigianato come from the INPS tables of 2007 (circ. 136/2007, allegato 2) and 2014 (circ. 194/2014, allegato 1, Tabella 4.1), with the Fondo di garanzia TFR at the 0.20% of circ. 70/2023. No INPS table of the sector later than 2014 was found: that the same rates hold in 2026 is a maintainer decision of 2026-12-05 (contribution/2026/artigianato.json). The contributions of every run rest on them.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/acconciatura-estetica-confartigianato.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/acconciatura-estetica-confartigianato.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): [annual_conguaglio](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/acconciatura-estetica-confartigianato_annual_conguaglio.json), [employer_cost](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/acconciatura-estetica-confartigianato_employer_cost.json), [extra_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/acconciatura-estetica-confartigianato_extra_month.json), [ordinary_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/acconciatura-estetica-confartigianato_ordinary_month.json), [partial_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/acconciatura-estetica-confartigianato_partial_month.json), [termination](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/acconciatura-estetica-confartigianato_termination.json), [variable](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/acconciatura-estetica-confartigianato_variable.json).
- Casi di riferimento: [3_2026_generated](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/reference_case/acconciatura-estetica-confartigianato_3_2026_generated.json).
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/acconciatura-estetica-confartigianato.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/acconciatura-estetica-confartigianato.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/acconciatura-estetica-confartigianato/example.py"
```
