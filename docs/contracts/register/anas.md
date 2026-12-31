# Registro tecnico: CCNL Gruppo ANAS

| | |
|---|---|
| **Codice CNEL** | `T511` |
| **Settore** | anas spa - personale non dirigente |
| **Famiglia** | `trasporti-logistica` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-12-18 |
| **Lavoratori** | 6.753 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 4 su 110 |

[← Scheda del contratto](../anas.md)

??? note "Firmatari"
    - ANAS SpA
    - FILT-CGIL
    - FIT-CISL
    - UILTRASPORTI
    - UGL Viabilità e Logistica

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
| **Provenienza delle regole** | 41 verified / 25 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-12-18 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-07-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 106 - Tredicesima mensilita' (p. 149): "il dipendente ha diritto a tanti dodicesimi della tredicesima mensilità per quanti sono i mesi di servizio prestati, computando come mese intero la frazione di mese pari o superiore a 15 giorni.". Match: at_least 15.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The notice clause (Art. 80 - Preavviso, p. 99).

    - Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Apprentice seniority: artt. 25 and 110 of the CCNL ANAS 2025-2027 (pp. 36-38, 151, OCR).

    - Art. 25 c. 6 counts 'L'intero periodo di apprendistato' for seniority; c. 16 applies the 70/85/92% to the minimi, the contingenza 'ed alle altre voci retributive fissate per la posizione economica', and art. 110 fixes the increments per posizione economica: the level increments, scaled by the percentage.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 35 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (Art. 24, apprendistato professionalizzante, PDF p. 38): the elements the percentage applies to, read in the cited file by sha256 (OCR of the scanned page).

    - apprenticeship_pct_relevant IIS = true: La IIS è la contingenza, compresa espressamente fra le voci ridotte.
    - Clause: Le percentuali sopra indicate si applicano ai minimi tabellari, all'indennità di
     contingenza ed alle altre voci retributive fissate per la posizione economica
     organizzativa per la quale è finalizzato il periodo di apprendistato.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Art. 39 c. 1 lett. b (PDF p. 58), holidays falling on a Sunday.

    - The CCNL gives a rest day for a holiday on Sunday; by the maintainer's decision of 2026-11-29 the rest day adds to the statutory quota, it does not replace it: the civil holidays of L. 260/1949 art. 5 (25 April, 1 May, 2 June) on a Sunday stay paid a daily quota (CCNL absence divisor) and the rest day is not pay.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:night_holiday], bands[3:sunday], bands[4:day_shift], bands[5:night_shift].

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[2:night_holiday]: the bundle already has a night_holiday band; bands[3:sunday]: the bundle already has a sunday band; bands[4:day_shift]: the bundle already has a day_shift band; bands[5:night_shift]: the bundle already has a night_shift band; travel: kind share applied by hand.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The trasferta of art. 50 against the signed text, read by the maintainer decision of 2026-12-05.

    - The file had no travel allowance.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The una tantum 2025 of the renewal against the signed CCNL text.

    - The una tantum 2025 was an open limitation: it is now paid in March 2026.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The comporto of several episodes of art. 48 against the signed CCNL text.

    - The cumulation of episodes was the engine limitation sickness_cumulation_window: an anchored window of 48 months holds it.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 80 (PDF p. 99, page image) and art. 116 (p. 153): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause does not name the 13th: the rateo rests on the civil code. The amount does not change.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; the PDF has no text layer, and the clauses the findings rest on were then read on the page images (PDF pp. 99 and 143).

    - Not confirmed by the text, nor denied: the clause does not say whether the ratei of the extra months enter. The run counts them by art. 2121 c.c., which the model was not given. Art. 97 c. 2 A (PDF p. 143) does list the 13th in the fixed pay, next to the 'indennità operativa', which the file does not hold (census row operational_allowance_july_june).
    - Silent on the indemnity in the TFR base: out of it, as the file has it by default.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: artt. 38, 99, 101 and 105, PDF p. 69, 166, 167 and 169 (page images); art. 36, p. 68 (page image).

    - The overtime hour left out 1/12 of the 13th (art. 99 c. 2).
    - Levels A and A1 were paid every hour of overtime: they hold the indennità di funzione, and art. 38 c. 3 leaves them out.
    - 30%, 50%, 65% and 85% match the text.
    - The ordinary hours of a Sunday with the rest on another day were paid again with 65%: art. 36 c. 2 makes it a working day. Removed on 2026-12-02 and brought back by mistake on 2026-12-05.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Art. 102 c. 1, p. 147, and art. 99 c. 2, p. 146: the hour of the ordinary work on a holiday.

    - The ordinary hours of a holiday and their premium were on the hour of art. 99 c. 1: art. 102 c. 1 names that of c. 2, with 1/12 of the 13th.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 99: the hourly pay is the monthly pay divided by 156, and the daily pay is the hourly pay times the hours due that day.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `A` | Livello A | € 3,475.91 | 2027-07-01 |
| `A1` | Livello A1 | € 2,896.61 | 2027-07-01 |
| `B` | Livello B | € 2,462.15 | 2027-07-01 |
| `B1` | Livello B1 | € 2,244.84 | 2027-07-01 |
| `B2` | Livello B2 | € 2,027.55 | 2027-07-01 |
| `C` | Livello C | € 1,665.53 | 2027-07-01 |
| `C1` | Livello C1 | € 1,448.36 | 2027-07-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "anas/anas_protocol_rates_missing · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    ANAS Art. 108 refers to the 1997 protocol. The historic risk and cash amounts are now computed. Later increases are not known. Continuing duty and the risk-day count are employer facts.

    **Ambito registrato:** si applica `base_salary`.

    **Nota di chiusura:** Resolved by the protocol in CNEL 1291, printed p. 121, and the decision to retain its historical rates pending independent review.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.stradeanas.it/sites/default/files/Azienda/Lavora_con_noi/CCNL-2025-2027.pdf | altro | 2025-12-18 | [↗](https://www.stradeanas.it/sites/default/files/Azienda/Lavora_con_noi/CCNL-2025-2027.pdf) |
| ANAS coordinated CCNL 2006-2009, protocol of 14 February 1997 | cnel | — | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/1291) |

??? note "Note di copertura"
    Split model: minimo tabellare + IIS (Indennita Integrativa Speciale, frozen). 7 levels C1-C-B2-B1-B-A1-A. Divisor 156, 13 months. 4 tranches: 01/03/2026, 01/09/2026, 01/03/2027, 01/07/2027.
    
    IIS months_per_year=13: confirmed equal to additional_months (ANAS CCNL: 13 mensilità standard; INPS/secondary sources confirm 13-month pay cycle).
    
    Seniority maximum_count=10 — confirmed: ANAS CCNL provides 10 biennial seniority increments (secondary source cross-reference, consistent with comparable PA-adjacent contracts).
    
    Apprenticeship 70/85/92% confirmed from CCNL ANAS 2025-2027 Art. 28 text. Last period (months_until=null at 92%) reflects the contractual open-ended formulation; upon qualification the worker moves to full pay at the destination level.
    
    Overtime base (artt. 99 and 101): minimo, IIS, RIA, AEP and EDR over 156, with 1/12 of the 13th for the overtime hour alone (art. 99 c. 2).
    
    Malattia: 100% mesi 1-12, 50% mesi 13+ — CCNL ANAS 2025-2027 Art. malattia. Modellato con SicknessTier (comporto standard). Il tasso si applica giorno per giorno secondo il mese di malattia (mesi di 30 giorni), anche nei periodi di paga a cavallo di soglia (review of 2026-10-30).
    
    SUNDAY WITH THE REST ON ANOTHER DAY (art. 36 cc. 2-3, PDF p. 56): 'la domenica viene ad essere considerata giorno lavorativo, mentre viene ad essere considerato giorno di riposo settimanale, a tutti gli effetti, il giorno fissato per il riposo stesso': no premium; the 65% and 85% of art. 102 c. 1 are for holiday work. Removed on 2026-12-02 a Sunday band at 65% paid apart, which paid the hours twice.
    
    2025 AND EARLY 2026: the CCNL 2025-2027 (in force from 1 January 2025) raises the minimi first from 1 March 2026; until then the minimi of the tranche of 1 September 2024 of the CCNL 2022-2024 apply (art. 98, PDF p. 80 of the FIT-CISL copy, sha256 419f29e5...). The IIS (art. 97 B, PDF p. 79) and the scatti (art. 110, PDF p. 82) of the CCNL 2022-2024 have the same amounts as in the renewal: their series start on 1 September 2024. The 13 months (art. 106) and the hourly divisor 156 (art. 99, PDF p. 80: 'dividendo tale importo per 156') are the same in the CCNL 2022-2024.
    
    UNA TANTUM 2025 (renewal art. 4 A b, PDF p. 144-145): 500 a head for 2025, 250 as welfare and 250 riparametrati by level (A 387.10, A1 322.58, B 274.19, B1 250.00, B2 225.81, C 185.48, C1 161.29) paid with the March 2026 pay to the 'personale in servizio'; the text sets no proration for part-time or service in 2025. Modelled as parameters.una_tantum UT_2025, proportioned to the part time and to the months of 2025 (maintainer decision of 2026-12-05).
    
    COMPORTO OF SEVERAL EPISODES (Art. 48 cc. 2 and 12, PDF pp. 78-79 of https://www.fitcisl.org/wp-content/uploads/2026/11/CCNL-ANAS-2025-2027.pdf, sha256 b4f0c9158b3c4e88f05a485c378063546d89803c9b0c518dbe357dc996fd9804): '2. Il diritto alla conservazione del posto cessa quando il lavoratore, anche per effetto di una pluralità di episodi morbosi, raggiunga il limite di 24 mesi di assenza entro l’arco massimo di 48 mesi consecutivi. I termini si computano dal primo giorno del primo periodo di assenza per malattia. [...] 12. Ai fini del comma 2 del presente articolo, per il computo del comporto, il periodo di un mese si intende convenzionalmente pari a 30 giorni.' Modelled as an anchored comporto window: 720 days summed over the episodes of an arc of 48 months from the first day of the first episode, the next arc opening on the first episode after it ends (maintainer decision of 2026-12-05).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/anas.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/anas.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/anas.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/anas.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/anas/example.py"
```
