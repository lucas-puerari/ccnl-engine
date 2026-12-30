# Registro tecnico: CCNL Scuole Materne — FISM

| | |
|---|---|
| **Codice CNEL** | `T271` |
| **Settore** | istruzione privata cattolica per l'infanzia |
| **Famiglia** | `istruzione-formazione` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2026-07-07 |
| **Lavoratori** | 39.233 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 🤖 AI |
| **Clausole con risposta** | 112 su 112 |

[← Scheda del contratto](../scuole-materne-fism.md)

??? note "Firmatari"
    - FISM
    - CISL Scuola
    - FLC-CGIL
    - UIL Scuola RUA
    - SNALS-CONFSAL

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
| **Provenienza delle regole** | 106 verified / 1 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 🤖 AI | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-07-07 |
| **Ultimo controllo** | 2026-12-26 |
| **Ultimo aumento noto** | 2027-09-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-07 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-13 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-26 | claude-opus-5-6 (ai) | corrected |
| 2026-12-26 | claude-opus-5-6 (ai) | corrected |
| 2026-12-26 | claude-opus-5-6 (ai) | corrected |
| 2026-12-26 | claude-opus-5-6 (ai) | corrected |
| 2026-12-26 | claude-opus-5-6 (ai) | corrected |
| 2026-12-26 | gpt-6-sol (ai) | flagged |
| 2026-12-26 | claude-opus-5-6 (ai) | corrected |
| 2026-12-26 | gpt-6-sol (ai) | corrected |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 49 Tredicesima mensilità (p. 37): "Le frazioni di mese vengono prese in considerazione solo se superiori a 15 giorni ed in tal caso equiparate ad un mese intero.". Match: more_than 15.

??? note "Controllo 2026-11-07: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 40 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Art. 40, 44, 46 of the CCNL FISM of 28 May 2025 (PDF pp. 32-36, page images) and the economic agreement 2026-2027 (p. 2) for amendments.

    - Art. 46: from 1 September 2025, 15 EUR (levels I-IV) or 20 EUR (V-VIII) a month for 13 payments to the staff with two years of uninterrupted service with the Ente on that day, added to the salario di anzianità of earlier renewals.
    - The agreement of 7 July 2026 does not amend art. 46.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Art. 46 (PDF pp. 35-36) against the encoding of the salario di anzianità, by a separate model session.

    - Confirmed the amounts, the date, the 13 payments and the two years of service.
    - Corrected: 'a tutto il personale' does not say whether the apprentice percentage applies: the declaration is removed and the ruleset joins the engine limitation of undeclared apprenticeship components.
    - Flagged: the level held on 1 September 2025 and the continuity with the same Ente are approximations, in the limitation.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** Frozen balances and fixed pay against Arts. 40, 44, 46 and 49 on scanned PDF pages 32-37.

    - Added on 26 December 2026: this entry had no list of what it checked; the list is taken from its scope and from the change it was recorded with (the note on the seniority and the allowances of art. 46).

??? note "Controllo 2026-11-13: claude-opus-5-5"
    **Ambito:** Artt. 26-27 of the signed FISM CCNL 2024-2027 (PDF pp. 22-23, scanned pages read on the images).

    - Replaced the 100% identity track with the art. 27.8 percentages: 90/95/100 by semester for levels I-III, 90 the first year then 100 for levels IV-VIII.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (Art. 27.8 – Trattamento economico, PDF p. 23): the elements the percentage applies to, read in the cited file by sha256 (OCR of the scanned page).

    - apprenticeship_pct_relevant SALARIO_ANZIANITA_2025 = false: Il salario matura dopo due anni, quando la retribuzione globale dell’apprendista è già al 100% (o l’apprendistato di 24 mesi è terminato): dovuto intero se spettante.
    - Clause: 27.8 - Trattamento economico
L'apprendista ha diritto, per l'intera durata dell'apprendistato, compresi i periodi di formazione a)
esterna all'azienda, allo stesso trattamento normativo previsto dal presente contratto per i D_
lavoratori della qualifica per la quale egli compie il tirocinio ed allo stesso trattamento retributivo $
così parametrato: S
Durata 24 mesi: QQ
- primo semestre: 90% della

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday_compensatory_rest], bands[2:sunday], none.shift_work.
    - Left out: travel: kind bands applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Art. 46 (PDF pp. 35-36, OCR and page images) against the encoding of the salario di anzianità: the level held and the uninterrupted service with the same Ente on 1 September 2025.

    - Corrected: the amount follows the level held on 1 September 2025 ('in base al livello di inquadramento alla data del 1° settembre 2025'), not the level of the run; every level carries the 15 EUR and the 20 EUR allowance, each paid to the role that states the group of the level held on that day.
    - Corrected: the two years of 'servizio ininterrotto presso lo stesso Ente' are stated by the same role, not read from the start of the employment period; the hire by 1 September 2023 stays a condition.
    - Resolved the limitation salario_di_anzianita: the preserved balances of earlier renewals are worker facts (IndividualElement).

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Art. 50 (PDF p. 37) and Art. 93 (PDF p. 56), OCR and page images, for the mission allowance.

    - Added: EUR 10 a day for a mission over 8 and up to 24 hours, EUR 20 a day over 24 hours, read on the hours of the whole mission; no distinction between Italy and abroad.
    - Art. 50 states no TFR rule; Art. 93 excludes the refunds and includes the pay of a non-occasional title: the event states tfr_base.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis.

    - The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 88 notice, CCNL FISM 2024-2027, PDF p. 54 (OCR).

    - One, two or three months by level group for both causes; four months on a total closure of the school or of one of its orders.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 51, 56 and 61 (PDF pp. 38, 39 and 42), on the page images: the hourly quota of each week and the overtime.

    - The weeks shorter than the one of the general divisor took that divisor with no warning: the hours of overtime, night and holiday work of those workers were underpaid.
    - The overtime was at 35%, 40%, 50% and 60% from an unverified source. Art. 61 d) sets 25% on a weekday, 40% at night, 75% on a holiday and 100% on a holiday at night: weekdays were overpaid, holidays underpaid.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 2, 34, 42, 44 and 56 (PDF pp. 2, 28-29, 33-34 and 39): the start of the contract, what rests on it, and the levels whose staff has a week shorter than 37 hours.

    - The contract runs from 1 January 2024 (art. 2), normative part included: the file starts there, no longer on 1 September 2023, and the night and holiday work no longer in 2000. The rules of the contract before are not read.
    - The first column of the pay table is of the contract before, in force from 1 September 2023: art. 42 prints it as the base until 31 May 2025 (p. 33), and it is kept from 1 January 2024 with its own date in the provenance.
    - Added: the levels of each week, for the notice of a week not stated.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The economic accord of 7 July 2026 is the second biennium of the same CCNL: its tranches are measured on the same minimo.

??? note "Controllo 2026-12-26: claude-opus-5-6"
    **Ambito:** Arts. 12, 20, 23, 25, 51, 60, 61 and 64-78 of the signed text of 28 May 2025, read on the page images: ferie, permits, absences, holidays, sickness, injury, maternity, recall, supplementary work.

    - Added: the ferie by leave year, the four former festivities, the bank of overtime, the injury top-up to the 180th day, the 90% of the maternity, the recall, the 15% of the supplementary hours, the 150 hours of study.
    - Corrected: 4 October joins the holidays paid on a Sunday; the 180 days of the sickness limit the pay of the calendar year, and the comporto is of 365 days in three calendar years.
    - The accord of 7 July 2026 amends none of these articles.

??? note "Controllo 2026-12-26: claude-opus-5-6"
    **Ambito:** Arts. 11, 45, 45 bis and 54 with annex 5 of the signed text and arts. 5 and 6 of the accord of 7 July 2026, read on the page images.

    - Added: 7.00 euro a month for the health cover from 1 September 2025 and 84.50 a year from 30 June 2026, the 1% of Espero, the welfare of 100 euro, the union dues.

??? note "Controllo 2026-12-26: claude-opus-5-6"
    **Ambito:** Arts. 27.5, 27.9, 82, 88, 90 and 93 and annex 4 of the signed text, read on the page images.

    - Added: the notice of who resigns from a fixed term, the two monthly pays of a death, the notice of an intermittent worker, the three days of an apprentice in the probation, the start of the notice after sickness and ferie, the fine up to four hours of the paga base.

??? note "Controllo 2026-12-26: claude-opus-5-6"
    **Ambito:** Art. 46 of the signed texts 2021-2023 (CNEL) and 2024-2027 and art. 48, read on the page images.

    - Corrected: 27.00 and 15.00 of the earlier renewals were left to the caller; they are paid by the day of the hire, as is the sum of 2025, which needed a role.
    - Added: the coordination allowance by level and number of sections.

??? note "Controllo 2026-12-26: claude-opus-5-6"
    **Ambito:** The quotes of the survey that the plain text did not hold, each on the image of its page; art. 34 (levels, pp. 27-30), arts. 69 b), 76 and 77 (unpaid leaves, pp. 46 and 49), the 180 days in a row of art. 69 b) 1, the signing days of the two agreements.

    - 31 quotes had signs of the OCR in them: they now have the words of the page. No value changed with them.
    - The unpaid year of art. 77 was not in the file: 'Tale periodo non è computabile ad alcun effetto', so a month of it has no pay, no 13th, no ferie and no TFR; at level VI 1,659.55 of pay, 138.30 of 13th and 114.63 of TFR less. The leave after the comporto (art. 69 b) and that of the public offices (art. 76) are the same.
    - The run names the 180 days in a row past which the employer may end the employment; no amount changes.
    - The names of the levels III, IV, VII and VIII said other jobs than the declaratorie; no amount depends on them.
    - The agreement of 7 July 2026 calls itself 'il presente rinnovo': its increments, from September 2026, are of a renewal too. The 5% was already on them, from the table before the renewal of 28 May 2025.

??? note "Controllo 2026-12-26: gpt-6-sol"
    **Ambito:** Fifteen questions on the clauses that move money, on the text of 70 pages alone (the OCR of the two agreements and of the pages of the three older texts), without our values nor our readings. The pages with the signatories were left out. The answers were compared with the file by claude-opus-5-6, each difference on the image of the page.

    - It finds the same minimi at the three dates, weeks, divisors, notices, premiums, 13th, ferie, coordination allowances, apprentice percentages, travel, welfare and 62.00 of seniority for a teacher hired in 2016.
    - 15.00 to who was hired from 2 September 2021 to 31 August 2023: it finds the table of the text of 2021-2023 (p. 31) with no condition and the clause with two years of service, and gives the clause precedence. The file takes the table, for the worker.
    - 27.00 to who was hired in 2017 and 2018: it prefers it, and says the text of 2016-2018 can be read without. For who was hired on 31 December 2018 itself the table has no row ('Prima del 31/12/2018', 'dal 01/01/2019'): the file pays 15.00 and not 27.00.
    - Death: it reads two months at every level; it did not have art. 2122 c.c., for which the levels VII and VIII keep three.
    - An illness over two calendar years: it prefers 180 days in each year, as the file, and says that 'secondo le indicazioni INPS' leaves it open.
    - A fixed term of exactly three months: it reads 'superiore a tre mesi' and leaves it out of the health fund; the file has it in, as it is not 'inferiore a tre mesi' either.
    - 4 October: the pages do not name it. The file has it as a holiday by the law of 2025.

??? note "Controllo 2026-12-26: claude-opus-5-6"
    **Ambito:** The points on which the blind reading differs, on the images of the pages (arts. 68 to 71, p. 45 to 47; 88 to 90, pp. 54 and 55; 93, p. 56; art. 46 of 2021-2023, p. 32; art. 6 of the accord of 7 July 2026, p. 6). The articles no row cites, on the OCR and four of them on the page.

    - No amount changed.
    - Arts. 62, 68, 71 and 89 were in no row: a rest day, the leave of the polling stations left to the law, the right to a part time and the lower duties of who is unfit; none sets a sum.
    - The unpaid leave after the comporto accrues no TFR in the file; the text gives 'la sola conservazione del posto' and art. 93 does not name it. Declared in the coverage notes: 114.63 a month at level VI.
    - A term first agreed for less than three months and made longer is out of the health fund and the run has it in: 7.74 a month of employer cost, now in the coverage notes.

??? note "Controllo 2026-12-26: gpt-6-sol"
    **Ambito:** Reading by a separate model on the text of the pages (OCR; names and signatures left out), in three packets. The first, of fifteen questions, and the second, of nine, had neither the values nor the readings of the file. The third had four more questions, answered first, and then the notes of the file one by one against the pages: that last part is not blind. The answers were compared with the file by claude-opus-5-6.

    - No wrong amount of pay found. The same as the file: the minimi of the eight levels at the five dates, the weeks and the divisors, the percentages of the overtime, of the nights and holidays and of the part time, the 13th, the ferie and the four days of permit, the strike, the fine, the notice, the coordination allowances, the apprentices, the comporto, the injury, the maternity, the travel, Espero, the welfare, the study permits (75 hours at half time), the pay in the TFR when it is not occasional, the union dues on thirteen payments.
    - Corrected: the health fund counts the length of a fixed term first agreed, without its extension; the file counted the whole, 7.74 a month of cost of the school that was not due.
    - OPEN, seniority: the reader puts the two years of service of each clause before the tables of 2021-2023. For who was hired from 2 September 2021 to 31 August 2023 it is 15.00 a month less than the file; for who was hired in 2017 and 2018 the 27.00 can be denied, though it prefers to pay them; the hire of 31 December 2018 is in no row of the table (15.00 in the file, 27.00 by the older clause).
    - OPEN: a fixed term of exactly three months in the health fund (the reader leaves it out, the file has it in); the 10% of solidarity inside the 7.042 ('inclusi i relativi oneri sociali') or on top of it, as in the file, 0.70 a month of cost of the school; an illness over two calendar years, left by the text to the indications of INPS; the TFR in the unpaid leave after the comporto; the month of an apprentice's allowance at 90%.
    - OPEN, death: the text gives two monthly pays at every level; the file has three at VII and VIII by art. 2122 c.c., which the reader did not have. 4 October is on no page: the file has it by the law of 2025. The computation of the net pay in sickness is on no page either: it is a decision of the project, said in the note.
    - Notes put right after this reading: the end of the first economic biennium, the day of the 13th, the two years of service, the days INPS recognises, the schools of level VII, the terms of the leave after the comporto, the 10% of the health fund.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `VIII` | Livello VIII — Coordinatore o direttore di reti di scuole a livello territoriale | € 1,955.38 | 2027-09-01 |
| `VII` | Livello VII — Coordinatore di scuola dell'infanzia con almeno 5 sezioni o di nido con almeno 3 nuclei, responsabile amministrativo | € 1,912.11 | 2027-09-01 |
| `VI` | Livello VI — Docente di scuola dell'infanzia | € 1,739.55 | 2027-09-01 |
| `V` | Livello V — Educatore di asilo nido e di sezione primavera, personale con specializzazione | € 1,719.76 | 2027-09-01 |
| `IV` | Livello IV — Personale di concetto, operatore specializzato, assistenti al pre e post scuola | € 1,630.03 | 2027-09-01 |
| `III` | Livello III — Operatore qualificato: cura dei bambini, cuochi, assistenti di asilo nido | € 1,579.50 | 2027-09-01 |
| `II` | Livello II — Personale esecutivo | € 1,577.20 | 2027-09-01 |
| `I` | Livello I — Ausiliari | € 1,517.75 | 2027-09-01 |

## Semplificazioni note

### Di questo contratto

Ogni voce è un limite noto del modello. Un limite aperto che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento di ogni risultato a cui si applica (`open_limitation`); il risultato elenca quelli che lo riguardano in `assurance.limitations`.

Nessuna semplificazione registrata.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://fism.net/wp-content/uploads/2026/06/28-05-25-ccnl-24-27-definitivo-con-firme.pdf | altro | 2025-05-28 | [↗](https://fism.net/wp-content/uploads/2026/06/28-05-25-ccnl-24-27-definitivo-con-firme.pdf) |
| https://fism.net/wp-content/uploads/2026/07/CCNL-FISM-ACCORDO-ECONOMICO-2026-2027.pdf | altro | 2026-07-07 | [↗](https://fism.net/wp-content/uploads/2026/07/CCNL-FISM-ACCORDO-ECONOMICO-2026-2027.pdf) |
| CCNL FISM 2024-2027, testo definitivo sottoscritto il 28 maggio 2025 | associazione | 2025-05-28 | [↗](https://fism.net/wp-content/uploads/2026/06/28-05-25-ccnl-24-27-definitivo-con-firme.pdf) |

??? note "Note di copertura"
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
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/scuole-materne-fism.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/scuole-materne-fism.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): [annual_conguaglio](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/scuole-materne-fism_annual_conguaglio.json), [employer_cost](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/scuole-materne-fism_employer_cost.json), [extra_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/scuole-materne-fism_extra_month.json), [ordinary_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/scuole-materne-fism_ordinary_month.json), [ordinary_month_auxiliary](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/scuole-materne-fism_ordinary_month_auxiliary.json), [ordinary_month_coordinator](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/scuole-materne-fism_ordinary_month_coordinator.json), [partial_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/scuole-materne-fism_partial_month.json), [termination](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/scuole-materne-fism_termination.json), [variable](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/scuole-materne-fism_variable.json).
- Casi di riferimento: [VI_2026_generated](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/reference_case/scuole-materne-fism_VI_2026_generated.json).
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/scuole-materne-fism.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/scuole-materne-fism.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/scuole-materne-fism/example.py"
```
