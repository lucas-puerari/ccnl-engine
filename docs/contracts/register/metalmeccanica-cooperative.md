# Registro tecnico: CCNL Metalmeccanica - Cooperative

| | |
|---|---|
| **Codice CNEL** | `C016` |
| **Settore** | metalmeccanico cooperativo |
| **Famiglia** | `metalmeccanica` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-06-17 |
| **Lavoratori** | 13.145 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 25 su 227 |

[← Scheda del contratto](../metalmeccanica-cooperative.md)

??? note "Firmatari"
    - Legacoop Produzione e Servizi
    - Confcooperative Lavoro e Servizi
    - AGI Produzione e Lavoro
    - FIM-CISL
    - FIOM-CGIL
    - UILM-UIL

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
| **Provenienza delle regole** | 67 verified / 6 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-06-17 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2028-06-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-13 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Titolo IV - Retribuzione ed altri istituti economici, Art. 7 - Tredicesima mensilità (p. 123): "il lavoratore ha diritto a tanti dodicesimi dell'ammontare della 13° mensilità quanti sono i mesi di anzianità di servizio presso l'azienda. La frazione di mese superiore a 15 giorni va considerata a questi effetti come mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 36 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-13: claude-opus-5-5"
    **Ambito:** Allegato 10 artt. 1, 2 and 8 of the C016 coordinated text of 16 January 2025 (CNEL 211353, PDF pp. 189 and 192, scanned pages read on the images) and art. 5 of the 2025 renewal (CNEL 242518).

    - The 85/90/95% table is C016's own (not only Federmeccanica's): limitation apprenticeship_from_federmeccanica removed; added the 30 and 24 month tracks of the same table.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (allegato 10, art. 8, PDF p. 177): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant IND_FUN = false: La percentualizzazione riguarda solo il minimo contrattuale; indennità di funzione B3 separata (qualifica B3 non apprendibile se non prevista).
    - Clause: La retribuzione sarà quella minima contrattuale del livello di inquadramento corrispondente alla qualifica
professionale da conseguire ragguagliata, in coerenza con il percorso formativo che si conclude al termine
dell’apprendistato, alle percentuali e relativi periodi di applicazione come riportato nella tabella in calce,
fatte salve diverse intese fra le Parti contraenti.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night_early], bands[1:night], bands[4:holiday], bands[5:holiday_compensatory_rest], bands[6:sunday], bands[7:rest_day], bands[8:night_holiday], bands[9:night_holiday_compensatory_rest].
    - Left out: bands[2:night_shift]: more night_shift bands the engine cannot tell apart; bands[3:night_shift]: more night_shift bands the engine cannot tell apart; bands[10:night_holiday_shift]: more night_holiday_shift bands the engine cannot tell apart; bands[11:night_holiday_shift]: more night_holiday_shift bands the engine cannot tell apart; bands[12:night_holiday_shift_compensatory_rest]: more night_holiday_shift_compensatory_rest bands the engine cannot tell apart; bands[13:night_holiday_shift_compensatory_rest]: more night_holiday_shift_compensatory_rest bands the engine cannot tell apart; travel: kind quotas applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The INPS sector of a metalworking cooperative di produzione e lavoro: L. 88/1989 art. 49 and D.Lgs. 148/2015 art. 10, by sha256.

    - The industria rates apply to a manufacturing cooperative: the limitation is resolved.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Notice article and adjacent PDF pages compared against the agreement level codes and dated sources.

    - The cited 2025 coordinated text is relied on for the 2025 renewal.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The forfait trasferta quotas of art. 7 lett. B from June 2025 and June 2026.

    - The quotas stopped at June 2024 (49.68 / 12.89 / 23.90). The CCNL of 22 July 2025 (p. 41) sets 50.67 / 13.15 / 24.38 from 1 June 2025; the verbale of 23 June 2026 (p. 2) sets 51.68 / 13.40 / 24.86 from 1 June 2026. The verbale restates the 2025 meal and overnight as 13.14 and 24.37: the signed CCNL values are kept.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The ferie of art. 10 of the CCNL of 22 July 2025 (p. 103).

    - Every worker had 20 days from a secondary page. Art. 10 adds 1 day after 5 years of service, 2 after 16 and 5 after 22: 21, 22 and 25 days on a five-day week.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The overtime rates of art. 7 of the CCNL of 22 July 2025 (p. 100).

    - The bundle had night overtime at 30%, holiday overtime at 30% and night holiday overtime at 50%, from a secondary page, and no 30% after the first two hours. The table of art. 7 sets 25% for the first 2 hours and 30% after; night overtime 50% (shift workers 40% for the first 2 hours, 45% after); holiday overtime 55%; night holiday overtime 75% (shift workers 65%). The variants with compensatory rest (35%, 55% / 50%) are not modelled.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The elemento perequativo of Sez. Quarta Tit. IV art. 13.

    - The bundle paid no elemento perequativo. Art. 13 pays 485 EUR in June until 2025 and, from 1 January 2026, 500 EUR with a floor of 200 up to a differential of 650 and 850 less the differential between 650 and 850.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The Previdenza Cooperativa contributions of Sez. Quarta Tit. IV art. 15.

    - The bundle had no pension fund. Art. 15 sets Previdenza Cooperativa at 2% of the minimum from the employer (2.2% for a member under 35 enrolled from June 2021, 2.3% for all from June 2025) and at least 1.2% from the worker.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The Dircoop Open health fund of art. 16 and Allegati 6 and 6-bis.

    - The bundle had no health fund. Art. 16 and Allegato 6 set Dircoop Open at 156 EUR a year from October 2017, 180 from 2025, 215.4 from 2026, 243 from 2027 and 270.6 from 2028, all from the employer.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 7 of the CCNL of 22 July 2025 (PDF p. 101), the banca ore.

    - The bundle had no rule for the overtime hours the worker banks: art. 7 pays 'la maggiorazione onnicomprensiva pari al 50% di quella prevista', the hours going to the Conto ore.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** The daily hour threshold of the overtime bands: which hours of the day it counts.

    - Art. 7 (p. 100): overtime is the work 'eseguito dopo l'orario giornaliero', so the 'prime due ore' (25%, turnisti at night 40%) and the 'ore successive' (30%, 45%) are those of a day; the engine now places them from the events of the day.
    - Saturday overtime (p. 100) had no band and took the weekday one: past two hours the clause pays 50%, not 30%. OT_SABATO and OT_SABATO_OLTRE_2_ORE added.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** 4 October in the list of the holidays, edition of February 2026, PDF p. 102.

    - 4 October searched on 23 December 2026: the edition of February 2026 (PDF p. 102, sha256 50e98d09...) has a closed list of holidays without it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The passages of level by the months at it (Section four, Title II art. 1 point 1.2, p. 51).

    - A worker past the months of a passage was paid at the level before with no word on it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: Art. 7, rows d), f) and m), PDF pp. 100, and art. 9, PDF p. 101 (page images).

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days, and the table has rows of its own for the festive overtime with a compensatory rest: 35% by day, 55% at night, 50% at night in shifts.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - Section IV title IV art. 3: for the contract institutes the hour is the month divided by 173. The text states no separate rule for a missed day: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `A1` | Livello A1 — quadro superiore, massima responsabilita gestionale | € 3,177.92 | 2028-06-01 |
| `B3` | Livello B3 — quadro intermedio, caposquadra o coordinatore di gruppo | € 2,883.46 | 2028-06-01 |
| `B2` | Livello B2 — specialista senior o responsabile di funzione | € 2,651.95 | 2028-06-01 |
| `B1` | Livello B1 — specialista o tecnico con responsabilita di progetto | € 2,471.90 | 2028-06-01 |
| `C3` | Livello C3 — tecnico o impiegato di concetto con autonomia operativa | € 2,306.18 | 2028-06-01 |
| `C2` | Livello C2 — operatore polivalente, mansioni di concetto | € 2,153.36 | 2028-06-01 |
| `C1` | Livello C1 — operatore specializzato, mansioni tecnico-pratiche | € 2,108.77 | 2028-06-01 |
| `D2` | Livello D2 — operatore qualificato, mansioni esecutive | € 2,064.18 | 2028-06-01 |
| `D1` | Livello D1 — operatore comune, mansioni semplici e ripetitive | € 1,861.42 | 2028-06-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "metalmeccanica-cooperative/cooperative_inps_rates_unverified · inps_employer · effetto sugli importi: unknown · chiuso con una fonte"
    INPS: employer rates of contribution/2026/industria.json. INPS classifies an employer by its activity, a manufacturing one in the industria sector (L. 88/1989 art. 49 c. 1 lett. a), whatever its legal form; the CIGO contributions apply to the cooperative di produzione e lavoro doing work like the operai of industry (D.Lgs. 148/2015 art. 10 c. 1 lett. b), the DPR 602/1970 cooperatives excepted. A cooperative of the DPR 602/1970 list, or a socio paid on conventional wages, is outside this file.

    **Ambito registrato:** si applica `inps_employer`.

    **Nota di chiusura:** Resolved on 2026-11-28: L. 88/1989 art. 49 (normattiva, sha256 085dc633f326ca01dd65909aef9dbfab34cbb63b14174ee747e2e083993746ea) and D.Lgs. 148/2015 art. 10 (sha256 d3e317cebf7dc4fa8a683b3b1182ca0dc9616d546e518e1991744be89a668f1b): the industria rates apply.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://geps.it/rinnovo-ccnl-metalmeccanica-cooperative-2025-2028-10377/ | tabella_retributiva | 2025-07-22 | [↗](https://geps.it/rinnovo-ccnl-metalmeccanica-cooperative-2025-2028-10377/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=48 | tabella_retributiva | — | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=48) |
| https://www.fiom-cgil.it/net/cooperative/trattativa-coop/11211-ccnl-cooperative-incrementi-salariali-e-nuovi-minimi-retributivi | tabella_retributiva | 2025-07-22 | [↗](https://www.fiom-cgil.it/net/cooperative/trattativa-coop/11211-ccnl-cooperative-incrementi-salariali-e-nuovi-minimi-retributivi) |
| CCNL addetti alle aziende cooperative metalmeccaniche e impiantiste, testo coordinato sottoscritto 16 gennaio 2025 (deposito CNEL, accordo 211353) | cnel | 2025-01-16 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/211353) |

??? note "Note di copertura"
    RENEWAL: CCNL signed 2025-07-22 by Legacoop Produzione e Servizi, Confcooperative Lavoro e Servizi, AGI Produzione e Lavoro with FIM-CISL, FIOM-CGIL and UILM-UIL. Validity 17/06/2025-30/06/2028. First tranche retroactive to 2025-06-01.
    
    CONGLOBATED MINIMUMS: base_salary values are the consolidated 'minimi contrattuali', incorporating all salary components (paga base, contingenza, EDR) into a single figure, consistent with the metalmeccanici industry practice adopted since 1993. No separate contingenza or EDR column appears in any source table.
    
    FIXED ALLOWANCES: A1 (+180 EUR indennita di funzione) and B3 (+120 EUR indennita di funzione) are paid in addition to base_salary, per kitech.it (CodiceCateg=48), which lists them as separate columns. C011 (Federmeccanica) omits these from its JSON; C016 models them explicitly for accuracy.
    
    SENIORITY: biennali scatti (cadence 24 months), maximum 5 per level. Amounts per level confirmed on kitech.it CodiceCateg=48.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). No quattordicesima in any source. Consistent with C011 federmeccanica structure.
    
    APPRENTICESHIP (C016 Allegato 10, CNEL 211353, scanned pp. 189 and 192 read on the images): art. 8 'La retribuzione sarà quella minima contrattuale del livello di inquadramento corrispondente alla qualifica professionale da conseguire ragguagliata [...] alle percentuali' of the table '36 12 85% 12 90% 12 95% / 30 10 85% 10 90% 10 95% / 24 8 85% 8 90% 8 95%'. Tracks professionalizzante_36 (default), professionalizzante_30 (art. 2: 36 months reduced by 6 for a diploma EQF 4, ITS or degree relevant to the qualification) and professionalizzante_24 (D2 serial production, or any shorter contract the parties set), stated by Apprentice.track. Destinations D2 to B3 (D1 and A1 excluded, art. 1). The 2025 renewal (CNEL 242518) changes art. 5 only with an information duty. Apprentices hired before 2022 keep the classification of their contract (art. 1): not modelled, the caller states their level.
    
    HOURLY DIVISOR: 173 h/month (40 h/week standard, same as C011). Confirmed on kitech.it.
    
     Read on the OCR of the scanned page; later renewals were not read for a change of the article.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/metalmeccanica-cooperative.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/metalmeccanica-cooperative.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/metalmeccanica-cooperative.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/metalmeccanica-cooperative.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/metalmeccanica-cooperative/example.py"
```
