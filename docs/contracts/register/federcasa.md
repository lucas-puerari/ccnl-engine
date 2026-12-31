# Registro tecnico: CCNL Dipendenti Aziende Enti Pubblici Economici Federcasa

| | |
|---|---|
| **Codice CNEL** | `T611` |
| **Settore** | Case popolari |
| **Famiglia** | `servizi-immobiliari` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2024-11-06 |
| **Lavoratori** | 661 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 3 su 64 |

[← Scheda del contratto](../federcasa.md)

??? note "Firmatari"
    - Federcasa
    - FP CGIL
    - FPS CISL
    - UIL FPL
    - Fesica Confsal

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
| **Provenienza delle regole** | 7 verified / 35 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-11-06 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2024-12-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 76 - Tredicesima e quattordicesima mensilità (p. 68): "In tali casi il lavoratore non in prova ha diritto a tanti dodicesimi dell'ammontare delle predette mensilità quanti sono i mesi interi di servizio prestato. Le frazioni di mese superiore a quindici giorni vanno computate come un mese intero.". Match: more_than 15.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - pre_2018_seniority_cohort: Art. 73(4) preserves increments matured before 01/01/2018 at their full amounts; later increments use the 10%-reduced column. federcasa.json has 24-month cadence, maximum 14, and the reduced amounts (A1 €25.20). The existing SeniorityFact.earned (count, monthly, as_of) is paid un

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, none.shift_work.
    - Left out: travel: kind delegated applied by hand; none.night_work: skipped; none.ordinary_holiday_and_sunday_work: skipped.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Night, holiday and shift work and the travel allowance: whether the national CCNL pays them.

    - Art. 44 (PDF pp. 41-42, scanned): night and holiday work are priced only as overtime (c. 5); the shifts and their allowances are left to the company (c. 12).
    - Art. 77 c. 1 (PDF p. 68): travel costs refunded or compensated as the company agreement sets.
    - INPS classification: the CCNL states none and the research of 13 November 2026 found no public source; terziario_rates_proxy declared an unsourced residual.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Readings the texts leave open, settled by the maintainer decisions of 2026-12-05: terziario_rates_proxy, ivc_renewal_gap.

    - The IVC is paid from July 2025 at 50%, the practice of the companies the signatory UIL FPL attests (circular 542/25 of 10/07/2025); no 30% window before it (maintainer decision of 2026-12-05).
    - The terziario rates are the default for the ex-IACP economic entities (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The termination notice of art. 68, from a proposal by gpt-6-sol on the signed CCNL of 6 November 2024.

    - The three terms, the halving and the 1st or 16th start match the page image of p. 56; the area codes follow art. 69.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 44, PDF p. 41, and art. 71, p. 63 and 64 (page images).

    - The overtime hour left out the quote of the 13th and 14th (art. 71 c. 5).
    - No rule said if the individual elements enter the hour, and a worker with one was refused: art. 71 leaves them out.
    - 15%, 30% and 50% match the text.
    - Not modelled: half the percentage for work from remote during a reperibilità (c. 6).

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 71 c. 6: one twenty-second of the global monthly pay on five days a week, one twenty-sixth on six.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q1` | Quadro 1 (parametro 220) | € 3,483.40 | 2024-12-01 |
| `Q2` | Quadro 2 (parametro 190) | € 3,001.82 | 2024-12-01 |
| `As` | Area A Super (parametro 176) | € 2,773.72 | 2024-12-01 |
| `A1` | Area A 1 (parametro 162) | € 2,542.96 | 2024-12-01 |
| `A2` | Area A 2 (parametro 150) | € 2,358.35 | 2024-12-01 |
| `A3` | Area A 3 (parametro 138) | € 2,169.12 | 2024-12-01 |
| `Bs` | Area B Super (parametro 137) | € 2,143.87 | 2024-12-01 |
| `B1` | Area B 1 (parametro 135) | € 2,084.39 | 2024-12-01 |
| `B2` | Area B 2 (parametro 128) | € 1,979.16 | 2024-12-01 |
| `B3` | Area B 3 (parametro 121) | € 1,874.51 | 2024-12-01 |
| `C1` | Area C 1 (parametro 118) | € 1,829.95 | 2024-12-01 |
| `C2` | Area C 2 (parametro 114) | € 1,762.49 | 2024-12-01 |
| `C3` | Area C 3 (parametro 110) | € 1,706.87 | 2024-12-01 |
| `Ds` | Area D Super (parametro 108) | € 1,699.39 | 2024-12-01 |
| `D1` | Area D 1 (parametro 103) | € 1,601.65 | 2024-12-01 |
| `D2` | Area D 2 (parametro 100) | € 1,548.03 | 2024-12-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://cislfp.it/wp-content/uploads/2024/11/CCNL-Federcasa-2022-2024.pdf | altro | 2024-11-06 | [↗](https://cislfp.it/wp-content/uploads/2024/11/CCNL-Federcasa-2022-2024.pdf) |
| https://cislfp.it/wp-content/uploads/2024/11/Tabelle-economiche-CCNL-Federcasa-2022-2024.pdf | altro | 2024-11-06 | [↗](https://cislfp.it/wp-content/uploads/2024/11/Tabelle-economiche-CCNL-Federcasa-2022-2024.pdf) |
| https://ilccnl.it/ccnl/federcasa/federcasa/tabelleretributive | altro | 2024-11-06 | [↗](https://ilccnl.it/ccnl/federcasa/federcasa/tabelleretributive) |

??? note "Note di copertura"
    Salary model: conglobated. Art. 71 (p.63): retribuzione base = minimi tabellari. Art. 72 (p.64): single importo column, no contingenza or EDR columns. Confirmed by ilccnl.it (A1, A2, A3, As, B1 at 01/12/2024).
    
    16 levels (highest to lowest): Q1, Q2, As, A1, A2, A3, Bs, B1, B2, B3, C1, C2, C3, Ds, D1, D2.
    
    Single salary period from 01/12/2024 (Art. 72). Increases for 2022, 2023, and pre-Dec 2024 paid as una tantum (IVC and arretrati), not as tabellare changes.
    
    Dec 2024 increase formula: NUOVO = round(OLD x 1.075, 2). Confirmed: A1 2365.54 x 1.075 = 2542.96, A2 2193.81 x 1.075 = 2358.35, A3 2017.79 x 1.075 = 2169.12, As 2580.20 x 1.075 = 2773.72, B1 1938.97 x 1.075 = 2084.39 (all matching ilccnl.it to the cent).
    
    Hourly divisor 156 from Art. 71.5: 'un importo pari ad 1/156 della retribuzione individuale mensile'. Also derived from 36h/week x 52/12 = 156.
    
    Art. 71.5 defines 'retribuzione oraria' as 1/156 of monthly including tredicesima and quattordicesima quotas. The engine derives no hourly rate for this CCNL (no verified hourly_base_provenance): overtime and hourly events take the caller's rate, which should include those quotas (review of 2026-10-30)
    
    Additional months: 14. Art. 76 (p.68): tredicesima in December + quattordicesima in June.
    
    Seniority: biennale cadence (Art. 73.1: 'al compimento di ogni biennio'), maximum 14 (Art. 73.2: 'un massimo di 14 aumenti periodici'). Art. 73.4: scatti maturated from 01/01/2018 reduced by 10%.
    
    Apprenticeship: Art. 19 defers terms to accordo interconfederale 18/05/2016 and a CCNL-specific agreement within 6 months of signing. No public text of that agreement found.
    
    Headcount: not verified. No CNEL/ADAPT figure located for T611 Federcasa.
    
    TERMINATION NOTICE (art. 68 of the CCNL of 6 November 2024): areas C and D 2 months, B 3, A and Q 4, at any service; resignation at half; from the next 1st or 16th.
    
    tax_sector=terziario: Federcasa entities (ex-IACP/ATER/ATC) left the public-sector comparto (Art. 1.2 CCNL Federcasa). Actual INPS classification not publicly documented; terziario is the best available proxy (commercial/housing entities without industria-style CIG). Same approach as other para-public entities in the engine. The terziario rates are the default for the ex-IACP economic entities (maintainer decision of 2026-12-05).
    
    IVC (art. 4 B cc. 5-8, p. 10): the 50% of c. 7 is modelled from 2025-07-01, six months of vacanza after the expiry of 31/12/2024, as the allowance IVC of each level: stipendio x 2.0% (ISTAT forecast of 12/06/2025, the last available in July 2025) x 50%. One amount until the renewal: the clause has no yearly update, and c. 8 absorbs it from the renewal's effective date. 'Stipendi' is the tabellare only, so no seniority or individual element enters the base. The 30% of c. 6 runs from three months after the expiry or after the platform if later: the platform date is not documented, and UIL FPL (circular 542/25 of 10/07/2025) says the companies pay the IVC from July 2025, so the 30% window before July is not modelled. The IVC is paid from July 2025 at 50%, the practice of the companies the signatory UIL FPL attests (circular 542/25 of 10/07/2025); no 30% window before it (maintainer decision of 2026-12-05).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/federcasa.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/federcasa.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/federcasa.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/federcasa.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/federcasa/example.py"
```
