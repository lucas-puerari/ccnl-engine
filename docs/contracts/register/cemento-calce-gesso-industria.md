# Registro tecnico: CCNL Cemento, Calce e Gesso — Industria (Federbeton)

| | |
|---|---|
| **Codice CNEL** | `F032` |
| **Settore** | industria del cemento calce e gesso |
| **Famiglia** | `materiali-estrattive` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-05-08 |
| **Lavoratori** | 9.963 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 13 su 170 |

[← Scheda del contratto](../cemento-calce-gesso-industria.md)

??? note "Firmatari"
    - Federbeton
    - FILLEA-CGIL
    - FILCA-CISL
    - FENEAL-UIL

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
| **Provenienza delle regole** | 68 verified / 31 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-05-08 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-10-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 49 - Tredicesima mensilita' o gratifica natalizia (p. 141): "Agli effetti di cui sopra la frazione di mese non superiore a 15 giorni non va considerata, mentre va considerata come mese intero la frazione di mese superiore ai 15 giorni.". Match: more_than 15.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The notice clause (Art. 76, Preavviso di licenziamento e di dimissioni, p. 184-185).

    - Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 69 values found verbatim on the cited pages and marked verified; 4 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source text.

    - Added the comporto window of the CCNL.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, easter_monday, patron; divisor 26

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Whether and how apprentices accrue seniority increments.

    - Art. 25 (CCNL 8 May 2025, PDF p. 62): the apprentice is paid the minimum (minimo tabellare, ex contingenza, EDR) of the level of each period, without increments; for a worker kept on, the apprenticeship counts in the seniority for every institute.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, supplements, overtime by category, shifts and trasferta.

    - Art. 71 (PDF pp. 173-174): the table from 2023, operai / intermedi / impiegati; the overtime bands held the impiegati column for everyone and now split operai (60%, 60%, 70%) and impiegati (75%, 75%, 100%); 30% to the night guardiania.
    - Art. 70 (PDF p. 116): shifts, night 42%, day 5.5% to 7% by date; art. 75 (PDF pp. 181-182): trasferta 22% / 10% of 8/175 of the monthly pay.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Annual leave, art. 46.

    - The bundle gave 20 days at every seniority; art. 46 adds 2 days beyond 15 years.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Sickness pay and comporto, art. 55.

    - The bundle paid 100% for the whole 420-day comporto of one episode; art. 55 pays 8 months in full and 4 at half, summing the episodes within 30 months.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Arts. 29 B and 44 of the CCNL 2025 (PDF pp. 105 and 135), the indennità di funzione.

    - The bundle paid the 41.32 indennità di funzione to every AD3 worker; arts. 29 B and 44 pay it to the quadri only, a subset of the third level of the area direttiva. Now role 'quadro'.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 44 of the CCNL of 8 May 2025 (PDF pp. 133-135), the minimi of every level at the four dates and their start dates.

    - Every cell of the minimi table matches, AE1 with the superminimo collettivo of 7.75 (p. 135); each tranche is the minimo before it plus the increase of p. 133.
    - The increases table dates the second and third tranches 01/12/2026 and 01/12/2027, the minimi table 01/10/2026 and 01/10/2027. Maintainer decision of 2026-12-19 (general criterion: worker-favourable reading): October, as the bundle had; the press of the renewal gives 1 October too.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Arts. 76 and 50 (PDF pp. 185 and 141-142): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause does not name the 13th: the rateo rests on the civil code. The amount does not change.
    - tfr_base was unset, as if the text were silent: the CCNL lists the TFR pay without the indemnity. It stays out of the base.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Not confirmed by the text, nor denied: the clause does not say whether the ratei of the extra months enter. The run counts them by art. 2121 c.c., which the model was not given.
    - Confirmed: one sentence of art. 76 measures the debt of either party, and the TFR list of art. 50 is closed ('esclusivamente') and leaves the indemnity out.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - Art. 72, operai only: 1/175 of the monthly items times 174 over the contract hours of the month, for each hour not worked.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The hourly pay of the common part, used to withhold an unpaid day of who is not an operaio, read on the page text.

    - Art. 42, common to all workers: the hour is the monthly pay divided by 175. The text states no separate rule for a missed day of the other workers: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `AD3` | Area Direttiva 3 — Quadro con responsabilita direttive superiori (Art. 2095 c.c.) | € 2,710.23 | 2027-10-01 |
| `AD2` | Area Direttiva 2 — Lavoratori con funzioni direttive di secondo livello | € 2,426.28 | 2027-10-01 |
| `AD1` | Area Direttiva 1 — Lavoratori con funzioni direttive di primo livello | € 2,219.77 | 2027-10-01 |
| `AC3` | Area Concettuale 3 — Lavoratori con responsabilita di coordinamento complesso | € 2,103.67 | 2027-10-01 |
| `AC2` | Area Concettuale 2 — Lavoratori con elevata autonomia e responsabilita funzionale | € 2,026.26 | 2027-10-01 |
| `AC1` | Area Concettuale 1 — Lavoratori con funzioni di natura concettuale e autonomia decisionale | € 1,922.99 | 2027-10-01 |
| `AS3` | Area Specialistica 3 — Lavoratori altamente specializzati o con funzioni di riferimento | € 1,806.82 | 2027-10-01 |
| `AS2` | Area Specialistica 2 — Lavoratori specializzati con autonomia operativa | € 1,729.41 | 2027-10-01 |
| `AS1` | Area Specialistica 1 — Lavoratori specializzati con competenze tecniche | € 1,664.89 | 2027-10-01 |
| `AQ2` | Area Qualificata 2 — Lavoratori con qualifica professionale specializzata | € 1,561.62 | 2027-10-01 |
| `AQ1` | Area Qualificata 1 — Lavoratori con qualifica professionale di base | € 1,497.04 | 2027-10-01 |
| `AE1` | Area Esecutiva 1 — Lavoratori addetti a mansioni esecutive semplici | € 1,299.90 | 2027-10-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.fenealuil.it/wp-content/uploads/2026/02/CEMENTO_STAMPA-CCNL_2025-NO-UGL.pdf | altro | 2025-05-08 | [↗](https://www.fenealuil.it/wp-content/uploads/2026/02/CEMENTO_STAMPA-CCNL_2025-NO-UGL.pdf) |

??? note "Note di copertura"
    CCNL signed 08/05/2025, valid 01/01/2025-31/12/2027 (Federbeton+FILLEA-CGIL+FILCA-CISL+FENEAL-UIL). Source: official PDF 248 pages.
    
    SPLIT model: paga base (Art. 44) + contingenza frozen Nov 1991 (Art. 45) + EDR 10.33 EUR all levels. Three separate components; only paga base changes at each tranche.
    
    PRE-RENEWAL RECOVERY: a +120 EUR recovery (at param 140 reference) was granted in Dec 2024, prior to the May 2025 renewal. The 31/12/2024 column already includes this recovery. Engine models from this base forward.
    
    TRANCHE AMOUNTS (Art. 44): increases proportional to param indices. Reference param=140 (AS3): +60 EUR (01/10/2025), +60 EUR (01/10/2026), +55 EUR (01/10/2027). All-level amounts confirmed from the PDF.
    
    AREA DIRETTIVA 3 (AD3, Quadro): indennita di funzione +41.32 EUR/month (Art. 15). Modelled as INDENNITA_FUNZIONE fixed allowance, months_per_year=13.
    
    AREA ESECUTIVA 1 (AE1): superminimum collettivo di gruppo +7.75 EUR/month treated as paga base for contractual purposes (Art. 44). Added to paga base values in this file.
    
    SENIORITY (Art. 48): 5 biennali (24-month) scatti. Per-level EUR amounts confirmed from Art. 48 of the PDF.
    
    ADDITIONAL MONTHS: 13 (tredicesima only).
    
    HOURLY DIVISOR: 175.
    
    APPRENTICE SENIORITY (art. 25, CCNL 8 May 2025, PDF p. 62): in each period the apprentice is paid the 'retribuzione corrispondente a quella minima contrattuale (minimo tabellare, ex indennità di contingenza e EDR)' of the level, without increments (apprentice_amount 0); 'il periodo di apprendistato, per il lavoratore confermato a tempo indeterminato, verrà computato nell’anzianità di servizio [...] ai fini di tutti gli istituti' (apprenticeship_credit_share 1).
    
    COMPORTO OF SEVERAL ILLNESSES (art. 55, PDF p. 148-149, https://www.fenealuil.it/wp-content/uploads/2026/02/CEMENTO_STAMPA-CCNL_2025-NO-UGL.pdf, sha256 0577ad1f914031470abf63b59ffc33b0eff779311bbe10fe670a28b3b0823f97): 'il lavoratore non in prova ha diritto alla conservazione del posto per un periodo complessivo di 14 mesi di calendario, raggiunti anche con più periodi di assenza, nell'ambito dei 30 mesi di calendario immediatamente precedenti.' Modelled as sickness_rules.comporto_windows: 426 days within the 30 months before the day; 14 months as 426 days (x 365/12).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/cemento-calce-gesso-industria.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/cemento-calce-gesso-industria.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/cemento-calce-gesso-industria.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/cemento-calce-gesso-industria.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/cemento-calce-gesso-industria/example.py"
```
