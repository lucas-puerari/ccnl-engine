# Registro tecnico: CCNL Formazione Professionale (CNOS-FAP/CIOFS-FP/FORMA/CNF)

| | |
|---|---|
| **Codice CNEL** | `T261` |
| **Settore** | formazione professionale |
| **Famiglia** | `istruzione-formazione` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2024-03-01 |
| **Lavoratori** | 18.203 |
| **Versione delle regole** | `2026.1` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 14 su 124 |

[← Scheda del contratto](../formazione-professionale.md)

??? note "Firmatari"
    - CNOS-FAP
    - CIOFS-FP
    - FORMA
    - CNF
    - FLC-CGIL
    - FLC-CISL (CISL Scuola)
    - UIL Scuola RUA
    - SNALS-CONFSAL
    - ANIEF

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
| **Provenienza delle regole** | 8 verified / 32 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-03-01 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2025-09-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-08 | gpt-6-sol (ai) | flagged |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-sonnet-5-6 (ai) | confirmed |

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Allegato 13 of the CCNL 2024-2027 signed 1 March 2024 (CNEL 236584), pp. 177-181. Final encoding (dual_apprenticeship JSON) checked against the PDFs by a separate model session (.private flv2).

    - The first-level and third-level percentages by year on the tabellare match.
    - Third level (p. 181): 'la percentuale retributiva di ingresso non può essere inferiore a quella percepita al termine dell'apprendistato professionalizzante'; not expressible, recorded as dual_apprenticeship_entry_floor.
    - Ambiguous in the text, kept as read: the base of the 10% training share ('di quella che gli sarebbe dovuta').

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Art. 41 c. 1 (PDF p. 50), holidays falling on a Sunday.

    - The clause lists no holiday: by the maintainer's decision of 2026-11-29 the religious and civil holidays are the national holidays and the patron, without Easter Sunday, with 4 November and without 4 October; a working day each, 1/26 of the monthly pay (art. 28 c. 5). The worker's choice of a rest day or the Banca delle ore is not modelled.

??? note "Controllo 2026-12-02: claude-opus-5-5"
    **Ambito:** Allegato 13, lett. b (PDF p. 181) of the CCNL Formazione professionale 2024-2027, located in the cited file by sha256.

    - Applied: the third-level entry rate is at least the rate at the end of a preceding professionalising apprenticeship.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], none.shift_work.
    - Left out: travel: kind delegated applied by hand.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: accrual_fraction_silent.

    - A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Arts. 57, 60 and 61 (PDF pp. 40 and 42): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause makes the indemnity of every continuous element, the 13th among them. The amount does not change.
    - The indemnity was out of the TFR base while the text counts the notice there: it is now in it.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - The 13th is not named: it enters if it is an element paid 'con carattere continuativo' (art. 60 c. 2). Not confirmed by the text, nor denied.
    - Open: art. 57 c. 3 makes the notice paid in lieu 'utile a tutti gli effetti contrattuali', art. 60 c. 3 takes away the rights that would mature in it. The file records both readings for the TFR.
    - The text sets no debt of the worker and no withholding.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 38, PDF p. 48 and 49 (page images); law 260/1949 art. 2 (Normattiva).

    - Overtime on a holiday at night had no rate and was refused: 50%.
    - Overtime on a Sunday with the rest on another day stays that of a working day: open question.
    - 15% and 30% match.

??? note "Controllo 2026-12-31: claude-sonnet-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid absence, read on the page text of the signed agreement with the rule of the file beside it.

    - PDF page 42: Art. 28 c.5. No unpaid-day clause found; Art. 29 covers strikes by hours (/156).

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `IX` | Livello IX — dirigente o quadro con massima responsabilita gestionale | € 3,222.79 | 2025-09-01 |
| `VIII` | Livello VIII — quadro superiore, direttore di centro o responsabile senior | € 2,627.71 | 2025-09-01 |
| `VII` | Livello VII — coordinatore didattico o responsabile di progetto complesso | € 2,440.58 | 2025-09-01 |
| `VI` | Livello VI — formatore senior o responsabile di area | € 2,331.43 | 2025-09-01 |
| `V` | Livello V — formatore o tecnico con autonomia operativa | € 2,057.63 | 2025-09-01 |
| `IV` | Livello IV — impiegato di concetto o tecnico qualificato | € 1,975.16 | 2025-09-01 |
| `III` | Livello III — operatore specializzato, mansioni tecnico-pratiche | € 1,834.59 | 2025-09-01 |
| `II` | Livello II — operatore qualificato, mansioni esecutive | € 1,730.71 | 2025-09-01 |
| `I` | Livello I — personale ausiliario e addetto a mansioni generiche | € 1,635.99 | 2025-09-01 |

## Semplificazioni note

### Di questo contratto

Ogni voce è un limite noto del modello. Un limite aperto che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento di ogni risultato a cui si applica (`open_limitation`); il risultato elenca quelli che lo riguardano in `assurance.limitations`.

Nessuna semplificazione registrata.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.cislscuola.it/download/ccnl-formazione-professionale-2024-2027/ | altro | 2024-03-01 | [↗](https://www.cislscuola.it/download/ccnl-formazione-professionale-2024-2027/) |

??? note "Note di copertura"
    RENEWAL: CCNL signed 2024-03-01 (CNEL-registered). Original text drafted 18/12/2023. Validity 01/01/2024-31/12/2027. Biennio economico 01/01/2024-31/12/2025.
    
    CONGLOBATED MINIMUMS (Art. 25): Art. 25-A lists 'stipendio tabellare' as the sole fundamental salary component. No contingenza or EDR column. Art. 29 defines hourly rate as 'retribuzione mensile/156' — the tabellare IS the total conglobated amount. fixed_allowances=[] for all levels.
    
    SALARY TABLE 1 (Art. 20): three tranches from primary CCNL PDF (cislscuola.it, signatory union). Tranche 0: 31/12/2023 carry-over from 01/01/2024. Tranche 1: +01/06/2024. Tranche 2 (secondo biennio): +01/09/2025. Second biennium negotiations collapsed 27/05/2026 — no further increase. valid_until=null on 2025-09-01 period is correct.
    
    HOURLY DIVISOR (Art. 29 para 6): 'retribuzione mensile/156'. Art. 29 para 4 states part-time pay is 'tanti trentaseiesimi' (36ths) of full pay, confirming 36h/week. 36x52/12=156. hourly_divisor=156 verified from contract text.
    
    ADDITIONAL MONTHS (Art. 27): tredicesima only, paid by 20 December each year. additional_months=13.
    
    SENIORITY — P.E.O.I. (Art. 21, Table 2): Progressione Economica Orizzontale Individuale. 5 quadrennial increments (cadence_months=48, maximum_count=5). Monthly amounts by level from Table 2: I=30, II=30, III=30, IV=40, V=55, VI=60, VII=60, VIII=60, IX=60. All from primary PDF.
    
    APPRENTICESHIP (Art. 7): Art. 7 para 3 delegates profile and salary definitions entirely to EBiNFoP within 30 days of signing. No specific salary model (percentage or under-classification) is defined in the CCNL text. apprenticeship=[] is correct — no under-classification or percentage model is established by the contract. SIMPLIFICATION: if EBiNFoP has since issued a framework, it is not captured here.
    
    INDENNITA (Art. 25 F-G): regional-bargaining indennita minima (700/1400 EUR) and sanita integrativa (7 EUR/month 'dalla data di attivazione dell accordo nazionale specifico'). These are not level-attached fixed allowances; excluded from fixed_allowances. No evidence the national sanita agreement has been activated.
    
    OVERTIME (Art. 39): three rates — diurno +15%, notturno or festivo +30%, notturno+festivo +50%. The combined notturno+festivo band (50%) is not in overtime_bands, although the engine supports it (OvertimeKind.NIGHT_HOLIDAY): such an event needs the caller's multiplier. Art. 41 para 3 (15% supplement for ordinary work at night or on holidays) is not modelled as a supplement band (supplement_bands): such an event needs the caller's amount (review of 2026-10-30)
    
    LEAVE (Art. 43, p. 30): 32 giorni lavorativi of ferie plus 4 giornate di ferie in place of the festività soppresse, 36 days counted on a 6-day week (on a 5-day week each day of ferie is 1.2 working days); twelfths, a month over 15 calendar days counting whole. The text sets no payment of the days not taken.
    
    DAILY DIVISOR (Art. 29 c. 5, p. 23): 'La quota giornaliera si determina convenzionalmente, dividendo la retribuzione mensile per 26'; the hourly quota is the monthly pay over 156 (c. 6, Art. 37: 36 hours a week, 156 a month).
    
    FIRST- AND THIRD-LEVEL APPRENTICES (Allegato 13): modelled in dual_apprenticeship (first level 50/55/60/70%, third level 70/80/90/100% of the tabellare by year; training at the employer 10% of the work pay, school hours unpaid).
    
    THIRD-LEVEL ENTRY (Allegato 13, lett. b, PDF p. 181): after a professionalising apprenticeship 'la percentuale retributiva di ingresso non può essere inferiore a quella percepita al termine dell'apprendistato professionalizzante': the caller states that rate as Apprentice.prior_rate and the track pays the higher one (entry_floor); None states that no professionalising apprenticeship preceded.
    
    Fraction of a month of the extra-month ratei: Art. 27 of the CCNL 2024-2027 pays the tredicesima on 16 December without a rule for a year served in part or for a fraction of a month (art. 43 c. 3, more than 15 days, concerns the ferie only). The text read is the revision of 18 December 2023; the signed text of 1 March 2024 was not found. The engine default (at least 15 days) applies with a missing source, so a run with a partial month is not payable. A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/formazione-professionale.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/formazione-professionale.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/formazione-professionale.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/formazione-professionale.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/formazione-professionale/example.py"
```
