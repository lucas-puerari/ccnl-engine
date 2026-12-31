# Registro tecnico: CCNL Dipendenti delle Farmacie Private

| | |
|---|---|
| **Codice CNEL** | `H121` |
| **Settore** | Farmacie private |
| **Famiglia** | `farmacie` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2021-09-07 |
| **Lavoratori** | 75.221 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 14 su 91 |

[← Scheda del contratto](../farmacie-private-h121.md)

??? note "Firmatari"
    - FEDERFARMA
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTUCS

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
| **Provenienza delle regole** | 19 verified / 38 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2021-09-07 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2021-11-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | gpt-6-sol (ai) | flagged |
| 2026-12-31 | claude-sonnet-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Titolo XVIII - Anzianità di servizio, Art. 51 (p. 23): "Le frazioni di anno sono computate a tutti gli effetti contrattuali per dodicesimi, computando come mese intero le frazioni di mese superiori a 15 giorni.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-10-31: claude-opus-5-5"
    **Ambito:** The basis of the indemnity for the leave not taken at the end of the employment, read in the CCNL of 7 September 2021 (Artt. 24, 26, 28, 29, 55, 57).

    - Art. 57 (p. 24): the daily quota of the retribuzione di fatto is the monthly pay divided by 26 and the hourly quota by 173: work_rules.leave_rules.termination; the accrual of the leave is not modelled, so the basis is not used yet.

??? note "Controllo 2026-10-31: claude-opus-5-5"
    **Ambito:** The measure and accrual of the ferie, the ex festività and the permits read in the CCNL of 7 September 2021 (Artt. 24, 26, 29, 51).

    - Art. 26 (p. 17): 26 working days of ferie for every worker; the 28 days after 36 months of the earlier pay-table source are not in the text: entitlement_tiers corrected to one tier of 26.
    - Art. 29 (p. 17): twelfths of the ferie per month of effective service: work_rules.leave_rules.ferie_accrual.
    - Art. 24 (p. 16): 32 hours of ex festività and 40 further hours of permits a year: work_rules.leave_rules.permits.
    - Art. 24 (p. 16): the 40 hours of a hire from 1 November 2021 by a pharmacy of up to 40 employees at 0%, 50% after three years, 100% after six: permits[rol].ramp with headcount_max 40.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The notice clause (Art. 73, p. 27).

    - Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Art. 3 Area Q and Tabella C (p. 59) of the CCNL of 7 September 2021.

    - Q2 and Q3 get 130 EUR after 12 years in level 1 and Area Q, 100 EUR before.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - isq_twelve_year_tier: The existing Q2 and Q3 fixed allowances are EUR 100 below 144 completed months and EUR 130 from 144 months, effective 2021-11-01. Both use career_service; the engine selects supplied SeniorityFact.career_months and applies mutually exclusive <144 / >=144 gates. With qualifying mo

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Apprentice seniority increments against art. 53 of the CCNL, from the targeted research of a separate model session; text layer.

    - Art. 53 grants the increments to the lavoratore qualificato: none during the apprenticeship.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, easter_monday, 04-25, 05-01, 06-02, 08-15, 11-01, 12-08, 12-25, 12-26, patron, 11-04

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[4:night_holiday], bands[5:sunday], bands[6:rest_day], bands[7:holiday].
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[2:night]: more night bands the engine cannot tell apart; bands[3:night]: more night bands the engine cannot tell apart; none.shift_work: skipped.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: the four night bands of art. 19 by service (doors open or closed, the first 8 hours or beyond).
    - Left out: bands[4:night_holiday]: the bundle already has a night_holiday band; bands[5:sunday]: the bundle already has a sunday band; bands[6:rest_day]: the bundle already has a rest_day band; bands[7:holiday]: the bundle already has a holiday band; none.shift_work: skipped.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority.

    - The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Fon.Te. of art. 81 (PDF p. 29) and Allegato II lettera N (p. 39) of the CCNL of 7 September 2021, with the enrolment fee of the fund's operating instructions of 28 November 2025 (p. 11).

    - The fund of art. 81 was not modelled: 1.05% and 0.55% of the TFR base after six months of service, and the one-off fee of 8 EUR of the employer and 2 of the worker.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Arts. 69, 73 and 79 (PDF pp. 27-29): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause names both ratei. The amount does not change.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 54, 55, 62, 63, 69, 73, 75 and 79 (PDF pp. 24-29), read whole: on which pay the worker who resigns without notice owes the notice.

    - The debt of the worker counted the ratei of the 13th and the 14th as the indemnity of the employer does. Art. 75 names the 'retribuzione di fatto' alone: level 1, three months, 5909.91 and no longer 6892.31.
    - Art. 75 refers to art. 73, the terms, and to no clause on the ratei. The text does not exclude them in words: both readings are in the provenance.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Confirmed: art. 69 names the ratei of the 13th and the 14th for the employer, and art. 79 keeps the indemnity out of the TFR.
    - Art. 75 does not name the ratei for the debt of the worker and does not exclude them in words: open, with the two readings the file records.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The month served in part of the ferie and of the permits: Art. 51, PDF p. 23 (page images).

    - Art. 51 counts as a whole month a fraction of more than 15 days 'a tutti gli effetti contrattuali': the file left it open or asked for a month served whole.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 18, PDF p. 13 (page image), with artt. 23 and 25, p. 14 to 16 (text layer).

    - Night overtime on a holiday was 75%, which the article does not have: 40%, the larger of the two premiums that are not added up.
    - 20%, 40% and 30% match the text.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Whether the individual elements of the worker enter the hourly base: artt. 18, 54 and 55, PDF pp. 12, 13 and 25 (page images); art. 19, p. 13 and 14 (text layer).

    - Art. 18 pays the hour at the retribuzione di fatto and the premium on the normale retribuzione: in_hourly_base hour_only. A worker with a superminimo was refused on overtime and night service.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The months the quattordicesima accrues over, Art. 63, p. 26-27 (text layer).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** Blind reading of the clause by a separate model on the text layer of p. 26-27 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.
    - Not settled by the page: whether the 15 days of March count, so 3/12 or 4/12; the file leaves them out, on the general rule of the fractions (p. 23), which it was not shown.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** The 13th, the 14th and the paid permits in the periods without pay: arts. 24, 51, 62 and 63 (text of 7 September 2021, PDF pp. 16-17, 23 and 25-26).

    - April 2026 without pay, level 4: 13th and 14th from 1,017.02 to 932.27; a leave to the 15th costs the same, because fifteen days are not more than fifteen.
    - The same month gives no permit in place of 2.67 hours; a month of optional parental leave too.

??? note "Controllo 2026-12-25: gpt-6-sol"
    **Ambito:** Arts. 24, 51, 62 and 63 (text of 7 September 2021, PDF pp. 16-17, 23 and 25-26), on the text of the pages, without this file nor its answers. The agreement is the one of the farmacie private: one reading for both files.

    - Confirmed: eleven twelfths of the 13th and of the 14th for a month without pay, if the absence is one of the causes of the agreement.
    - OPEN: the permits. For a month of unpaid leave or of optional parental leave the reader prefers eleven months, and notes that the note names the causes and writes no sum; twelve would stand if the note only classed the absence. For a part of a month it finds no figure on the page; the file takes art. 51, more than fifteen days.
    - OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay.
    - OPEN: the reader sees a second measure for the 13th and the 14th, less supported where a rule on the month is written: a share of the days, 1,150 of 1,200 for a leave from the 1st to the 15th of April and 1,196.67 for a day. The file counts by month, as the clauses of these texts on the fractions of the month say.

??? note "Controllo 2026-12-31: claude-sonnet-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid absence, read on the page text of the signed agreement with the rule of the file beside it.

    - PDF page 24: Art. 33 p.18 withholds the actual daily pay for unjustified absence; Art. 57 sets /26 (exception art. 44 c.2 is sickness).

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q1` | Area Q1 - Direttore responsabile di farmacia | € 1,668.97 | 2021-11-01 |
| `Q2` | Area Q2 - Farmacista collaboratore specializzato | € 1,499.19 | 2021-11-01 |
| `Q3` | Area Q3 - Farmacista collaboratore con 24+ mesi in qualifica | € 1,429.19 | 2021-11-01 |
| `1` | 1o livello - Farmacista collaboratore | € 1,429.19 | 2021-11-01 |
| `2` | 2o livello - Lavoratori di concetto con funzioni di coordinamento | € 1,215.92 | 2021-11-01 |
| `3` | 3o livello - Lavoratori di concetto con conoscenze tecniche | € 1,130.17 | 2021-11-01 |
| `4` | 4o livello - Lavoratori con compiti operativi e conoscenze tecnico-pratiche | € 1,017.02 | 2021-11-01 |
| `5` | 5o livello - Lavoratori qualificati con normali conoscenze | € 898.97 | 2021-11-01 |
| `6` | 6o livello - Lavoratori di pulizia e operazioni semplici | € 807.81 | 2021-11-01 |

## Semplificazioni note

### Di questo contratto

Ogni voce è un limite noto del modello. Un limite aperto che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento di ogni risultato a cui si applica (`open_limitation`); il risultato elenca quelli che lo riguardano in `assurance.limitations`.

Nessuna semplificazione registrata.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.mnlf.it/documenti/ContrattoCollettivoNazionalediLavorodeidipendentidafarmaciaprivata2021.pdf | altro | 2021-09-07 | [↗](https://www.mnlf.it/documenti/ContrattoCollettivoNazionalediLavorodeidipendentidafarmaciaprivata2021.pdf) |

??? note "Note di copertura"
    Salary model: split. base_salary = retribuzione base nazionale conglobata (Tabella A, Art. 58). fixed_allowances = contingenza (per-level, frozen since 1977 per settore commercio) + EDR 10.33 (all levels, accordo 31/07/1992) + ISQ (Q levels, Tabella C).
    
    Divisore convenzionale 173 confirmed from Art. 57 of primary CCNL text.
    
    Additional months: 14. Art. 62 (13a mensilita) and Art. 63 (14a mensilita) confirmed from primary source.
    
    Seniority: 15 scatti biennali (Art. 53). Amounts from Tabella D (1.2.1996 column) of primary CCNL PDF.
    
    Contract expired 31/08/2024 (Art. 102). No successor signed as of 2026-09-09 (INPS-CNEL spreadsheet updated 25/07/2026 shows Periodo finale=null for H121). Tables valid open-ended under ultrattività.
    
    SIMPLIFICATION resolved: The CCNL rinnovo 07/09/2021 (Tabella A confirmed from UILTUCS primary PDF) established ONE salary tranche from 01/11/2021 — not three separate tranches. Increases vs. Dec 2012 base: Q1=+89.97, Q2=+150.00 (incl. 70 Area Q2), Q3=+80.00, L1=+80.00, L2=+70.98, L3=+67.39, L4=+62.65, L5=+57.72, L6=+53.90. These are fully modelled in this file. The '3 tranches / +113 EUR' figure cited in some secondary sources refers to the separate CCNL farmacie speciali/municipalizzate (Assofarm H122), not this contract.
    
    Apprenticeship from Accordo 14 giugno 2012 (Allegato II). Farmacista collaboratore (dest 1o) stays at level 1o for all 36 months. Commesso/Magazziniere/Contabile (dest 4o): months 0-12 at level 6o, months 13-36 at level 5o.
    
    Headcount: 77,146 workers in 16,324 companies (INPS-CNEL archive, H121).
    
    TABLE: Tabella A, the urban and non-subsidised rural pharmacies; the Farmacie rurali sussidiate (Tabella B) are the sibling farmacie-rurali-sussidiate-h121.
    
    SIMPLIFICATION: Tabella D groups Q2, Q3, and 1o into a single scatto amount of 25.30 EUR. Q1 uses 25.82 EUR.
    
    APPRENTICE SENIORITY: art. 53 of the CCNL 7 September 2021 (PDF p. 23, https://uiltucs.it/wp-content/uploads/2023/07/CCNL-per-i-Dipendenti-da-Farmacia-Privata-7-settembre-2021.pdf, sha256 dfc1fc57234cb43fb5ab7a4a7e22d89c464b7784b344cedd288de560f170cea4) grants the 15 biennial increments to the 'lavoratore qualificato' ('Per l'anzianità maturata presso la stessa farmacia il lavoratore qualificato ha diritto a 15 scatti biennali'), so no increment is paid during the apprenticeship (apprentice_amount 0). The service still runs from the hire (art. 51): the bienni of the apprenticeship count once the worker is qualified. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/farmacie-private-h121.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/farmacie-private-h121.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/farmacie-private-h121.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/farmacie-private-h121.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/farmacie-private-h121/example.py"
```
