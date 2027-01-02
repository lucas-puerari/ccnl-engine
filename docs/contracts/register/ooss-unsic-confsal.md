# Registro tecnico: CCNL Lavoratori Dipendenti Organizzazioni Sindacali (UNSIC/CONFSAL)

| | |
|---|---|
| **Codice CNEL** | `V925` |
| **Settore** | Organizzazioni sindacali nazionali e territoriali |
| **Famiglia** | `organizzazioni-associative` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2023-01-19 |
| **Lavoratori** | 5.272 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 5 su 91 |

[← Scheda del contratto](../ooss-unsic-confsal.md)

??? note "Firmatari"
    - UNSIC
    - CONFSAL
    - ASNALI
    - SNALV CONFSAL
    - FNA CONFSAL
    - CONFIAL
    - FISMIC CONFSAL
    - FAST CONFSAL
    - SNALA CONFSAL
    - FEDER.AGRI.
    - FENALCA INTERNATIONAL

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
| **Provenienza delle regole** | 25 verified / 12 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2023-01-19 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2028-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 52 - Mensilità aggiuntive (p. 93): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell'anno, il lavoratore dipendente ha diritto a tanti dodicesimi della 13ma e della 14ma per quanti sono i mesi di lavoro prestato. Per tali fini il periodo iniziale o finale superiore a 15 (quindici) giorni è computato come mese intero secondo il criterio della prevalenza.". Match: more_than 15.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The notice clause (Art. 43 — Risoluzione del rapporto di lavoro, p. 83–84).

    - Notice bands checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 58 c. V of the testo definitivo of 26 March 2026 (CNEL V925, PDF p. 34), read on the page image.

    - 2026 salaries confirmed on the signed text; 2027 and 2028 tranches added.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source text.

    - Added the comporto window of the CCNL.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256, read from the OCR of the page where the PDF is scanned.

    - Applied: work_rules.parental_hourly.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Whether and how apprentices accrue seniority increments.

    - Scatti di anzianità (PDF p. 34): Ai lavoratori dipendenti sono riconosciuti aumenti periodici di anzianità (“scatti di anzianità”) con periodicità triennale, nella misura dell’ 1% del minimo retributivo mensile previsto per il livello di inquadramento applicato.
    - The apprentice_seniority limitation is replaced by the rule the text gives.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night_shift], bands[2:holiday], bands[3:night_holiday], none.shift_work.
    - Left out: travel: kind bands applied by hand; none.sunday: skipped.
    - Art. 35 (PDF p. 75, OCR checked on the page): the trasferta allowance outside the comune is granted at the employer's discretion up to 45.00 a day: capability basis employer_discretion. Art. 18 (p. 54): overtime 15% from the 41st to the 48th hour, 20% past the 48th, 25% at night, 40% on a holiday night; no rate for daytime holiday overtime.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 43 (PDF pp. 83-84, page images): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause does not name the extra months: the ratei rest on the civil code. The amount does not change.
    - The indemnity was out of the TFR base while the text counts the notice there: it is now in it.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; the PDF has no text layer, and the clauses the findings rest on were then read on the page images (PDF pp. 84, 93 and 95).

    - Not confirmed by the text, nor denied: the clause does not say whether the ratei of the extra months enter. The run counts them by art. 2121 c.c., which the model was not given.
    - Open, with the two readings the file records: 'il periodo di preavviso sarà computato agli effetti del T.F.R.' names the period and not the indemnity.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Whether the CCNL pays a holiday on a Sunday: art. 45 of the text of 26 March 2026, PDF pp. 29-30 (page images), and art. 23 of the 2023 text, PDF pp. 57-58 (OCR).

    - Art. 45 lists 4 October and the patron saint among the paid holidays; no clause gives a further quota for a holiday on a Sunday. The three days of L. 260/1949 art. 5 stay, and the notes now say that the engine pays nothing for the others.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 58 IV: monthly pay divided by 26 for the day.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1` | Livello I - Direttore Generale | € 2,872.27 | 2028-01-01 |
| `2` | Livello II - Direttori Nazionali / Coordinatori | € 2,402.23 | 2028-01-01 |
| `3` | Livello III - Responsabili Regionali / Impiegati di concetto | € 2,159.74 | 2028-01-01 |
| `4` | Livello IV - Responsabili Zonali / Operatori servizi | € 1,919.76 | 2028-01-01 |
| `5` | Livello V - Impiegati d'ordine / Addetti | € 1,787.48 | 2028-01-01 |
| `6` | Livello VI - Usciere / Fattorino / Autista / Addetto pulizie | € 1,636.80 | 2028-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://unsic.it/wp-content/uploads/2023/02/CCNL-OOSS.pdf | altro | 2023-01-19 | [↗](https://unsic.it/wp-content/uploads/2023/02/CCNL-OOSS.pdf) |
| https://www.kitech.it/ | tabella_retributiva | 2026-03-26 | [↗](https://www.kitech.it/) |

??? note "Note di copertura"
    CCNL OO.SS. signed 19/01/2023 by UNSIC/CONFSAL. Valid 01/01/2023-31/12/2025; renewed 26/03/2026 for 01/01/2026-31/12/2028.
    
    Salary model: conglobated. Art. 49 states 'paga base nazionale conglobata'. No split components.
    
    6 levels (1=highest: Direttore Generale, 6=lowest: Usciere/Fattorino). Art. 49 table.
    
    Hourly divisor 170: Art. 49 explicit ('divisore convenzionale 170'). Verified: 2746.80/170=16.16, 2065.40/170=12.15, 1565.30/170=9.21.
    
    Additional months: 14. Art. 52: gratifica natalizia (13ma) + quattordicesima mensilita.
    
    Seniority (Art. 51): triennale (36mo), max 5 scatti, 1% of current tabellare. Amounts stored per tranche.
    
    Apprenticeship (Art. 15): under_classification, max 2 levels below destination. 3 tracks (dest 3,4,5). Duration 36mo each with 18/18 split confirmed from CCNL text.
    
    No dedicated INPS code per contratticcnl.it. Tax sector=terziario applied.
    
    Headcount: 6,968 workers, 830 employers (ADAPT 18 Rapporto CNEL).
    
    SALARY 2026-2028: art. 58 c. V of the testo definitivo of 26 March 2026 (CNEL V925, PDF p. 34) sets the monthly pay from 1 January 2026, 2027 and 2028; the 2026 values of the proxy are confirmed and 2027-2028 added.
    
    APPRENTICE OF LEVEL 5: art. 15 c. 5 lett. b allows 'fino a due livelli inferiori' (PDF p. 34): below level 5 there is only level 6, so the apprentice is one level below for the whole 36 months; checked on 2026-11-29.
    
    APPRENTICE SENIORITY (PDF p. 34; Appendice n. 1, pp. 41 and 46): the apprenticeship is a subordinate contract without a term and the increments are due to every employee, 1% of the minimum of the level applied for each three years; the CCNL sets no apprentice amount of its own, so the apprentice accrues those of the level applied.
    
    COMPORTO OF SEVERAL ILLNESSES (Conservazione del posto, PDF p. 82, https://unsic.it/wp-content/uploads/2023/02/CCNL-OOSS.pdf, sha256 25f8b7efbb81b8eb2dc36c8bbb0157a7125fbcaa0e30c9da0f19e453dcbe9db3): 'Al lavoratore non in prova è garantita la conservazione del posto di lavoro per un periodo massimo di 180 giorni continuativi e/o frazionati in un anno solare. Ai fini del calcolo per la determinazione del periodo di comporto, per anno solare, si intende un periodo di 365 giorni partendo a ritroso dell'ultimo evento morboso [...] Sono esclusi dal computo del periodo di comporto i day hospital, i giorni di ricovero ospedaliero' Modelled as sickness_rules.comporto_windows: 180 days within the 365 days before the day; hospital stays left out; day hospital days are stays the caller states.
    
    HOLIDAYS ON A SUNDAY (testo definitivo of 26 March 2026, art. 45, PDF pp. 29-30, sha256 1546200b784416c11ca28857e3205e38150c808eac9888203be72ff7064db5f3): the article lists among the 'giorni festivi e retribuiti' the '4 ottobre' and the 'Santo Patrono del luogo in cui si svolge la prestazione lavorativa', and neither it nor art. 23 of the 2023 text gives a further pay for a holiday on a Sunday. The engine pays the quota of L. 260/1949 art. 5 for 25 April, 1 May and 2 June only: on a Sunday it pays none for 4 October, for the patron saint or for the other days of the list.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/ooss-unsic-confsal.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/ooss-unsic-confsal.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/ooss-unsic-confsal.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/ooss-unsic-confsal.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/ooss-unsic-confsal/example.py"
```
