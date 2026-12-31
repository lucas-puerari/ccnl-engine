# Registro tecnico: CCNL Istituzioni Formative Private (Scuole Private Religiose) — AGIDAE

| | |
|---|---|
| **Codice CNEL** | `T241` |
| **Settore** | istruzione privata |
| **Famiglia** | `istruzione-formazione` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2026-05-19 |
| **Lavoratori** | 35.484 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 14 su 98 |

[← Scheda del contratto](../scuole-private-agidae.md)

??? note "Firmatari"
    - AGIDAE
    - FLC-CGIL
    - CISL-Scuola
    - UIL-Scuola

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
| **Provenienza delle regole** | 23 verified / 27 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-05-19 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-12-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-11 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-sonnet-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 33 - Tredicesima mensilità (p. 21): "Nel caso di inizio o cessazione del rapporto di lavoro nel corso dell'anno, vanno corrisposti tanti dodicesimi dell'ultima mensilità percepita pari ai mesi di servizio prestati. 3. Le frazioni di mese vengono prese in considerazione solo se superiori a 15 giorni ed in tal caso equiparate ad un mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 12 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** Frozen and non-absorbable monthly seniority pay against Arts. 29, 32-33 on scanned PDF pages 20-21.

    Nessuna osservazione.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of art. 62 A n. 2 (12 months within 3 years).

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], none.shift_work.
    - Left out: bands[1:holiday]: quote skipped; bands[2:sunday]: quote skipped; bands[3:holiday_compensatory_rest]: work/role/rate not applicable (turnista).

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:holiday], bands[1:sunday], bands[2:holiday_compensatory_rest].
    - Left out: travel: kind quotas applied by hand; none.rest_day: skipped.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Travel allowance of art. 36 and the salario di anzianità of arts. 29, 32-33, 43, 90: clauses read on the OCR of the signed PDF located by sha256.

    - Applied: work_rules.travel_allowance (EUR 50 a day, missions of several days only).
    - Resolved: the salario_di_anzianita limitation; the balance at 31/12/2005 is a worker fact (IndividualElement), re-sourced to the signed PDF.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Apprenticeship source availability and destination-area classification, checked directly on page images of both agreements; superseded by the CNEL testo definitivo annex review below.

    - The 56-page signed 2024 PDF refers to Annex 4 in Art. 25 but omits its economic text; the CNEL 84-page testo definitivo incorporates the 2018 agreement as Annex 4, verified and encoded in the subsequent review.
    - Only L1 is exclusively Area Prima ATA; L2-L5 have posts in other areas, requiring the post Area for eligibility.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Annex 4 of the CNEL 2024 testo definitivo: 2018 agreement, scope, durations and tabular pay read directly from PDF pages 73-75 after checking its SHA-256.

    - The 2018 agreement is included as Annex 4 of the 2024 CNEL archive copy: L1 has 24 months and L2-L4 36 months, at 90% in the first year and 100% from month 13.
    - Only Area Prima ATA posts qualify; L2-L4 require the named track to prevent teaching posts being paid as apprentices. L5-L6 have no track.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of arts. 86 and 87 of the CCNL 2024-2027.

    - Art. 87 (pp. 46-47): the notice was not encoded; sickness alone interrupts it, and the total closure of the school brings it to 4 months.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 52, PDF p. 33 and 34 (page images).

    - Overtime on a Sunday with the rest on another day was 35%, and 40% at night: c. 3 makes the Sunday festivo, 50% and 60%.
    - 35%, 40%, 50% and 60% match the text; the source was a circular.
    - The clause is on the staff that does not teach: a notice for the docenti.

??? note "Controllo 2026-12-31: claude-sonnet-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid absence, read on the page text of the signed agreement with the rule of the file beside it.

    - PDF page 24: Art. 38. No explicit absence clause found.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `L6` | Livello 6 — Personale direttivo (presidi, coordinatori didattici, direttori amministrativi) | € 2,205.27 | 2027-12-01 |
| `L5` | Livello 5 — Personale docente scuola secondaria, psicologi, psicoterapeuti, responsabili CED e amministrativi senior | € 1,987.80 | 2027-12-01 |
| `L4` | Livello 4 — Personale docente scuola infanzia/primaria, educatrici, assistenti sociali e sanitari, fisioterapisti, logopedisti | € 1,896.82 | 2027-12-01 |
| `L3` | Livello 3 — Personale amministrativo e tecnico specializzato (segretari, addetti amministrativi, capo-cuochi, capi-sala con diploma) | € 1,838.95 | 2027-12-01 |
| `L2` | Livello 2 — Personale tecnico-ausiliario (tecnici caldaie, autisti, centralinisti, cuochi, guardarobieri, camerieri specializzati) | € 1,784.67 | 2027-12-01 |
| `L1` | Livello 1 — Personale ausiliario non specializzato (addetti pulizie, bidelli, portieri, personale di fatica, accompagnatori) | € 1,731.18 | 2027-12-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "scuole-private-agidae/salario_di_anzianita · seniority · effetto sugli importi: yes · chiuso con una fonte"
    SENIORITY (Arts. 29, 32, 33, 43, 90): the salario di anzianità is what the worker accrued on 31/12/2005, neither revalued nor absorbed (Art. 32); no scatti accrue after it, so maximum_count is 0 and amount_by_level 0.00 at every level (cadence_months 1 only because the schema needs one). The CCNL states no amount: the balance is the worker's own. Supply it as IndividualElement(code='frozen_seniority', monthly=<preserved monthly balance>, absorbable=False, as_of=None, extra_months=True, tfr_relevant=True); a worker hired after 31/12/2005 has none. Art. 29 lists it in the monthly pay, Art. 33 pays the thirteenth on the December pay, Art. 90 counts the non-occasional pay in the TFR. On a change of level Art. 43 sets it in proportion to what was accrued at the old and the new level: the caller restates the balance. The POC (Progressione Orizzontale di Carriera) is a merit-conditioned element, not seniority.

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved (2026-11-28): Art. 32 sets no CCNL amount, only the balance the worker accrued on 31/12/2005; that balance, and its restatement on a change of level (Art. 43), is a worker fact stated by Employment.individual_elements (IndividualElement, not absorbable, in the extra months and the TFR).

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.terrazzini.it/wp-content/uploads/14bis-2024.pdf | associazione | 2024-07-03 | [↗](https://www.terrazzini.it/wp-content/uploads/14bis-2024.pdf) |
| https://www.terrazzini.it/wp-content/uploads/19bis-2026.pdf | associazione | 2024-07-03 | [↗](https://www.terrazzini.it/wp-content/uploads/19bis-2026.pdf) |
| https://ilccnl.it/ccnl/scuole-private-religiose/scuole-private-religiose---agidae-dal-010794 | associazione | 2024-07-03 | [↗](https://ilccnl.it/ccnl/scuole-private-religiose/scuole-private-religiose---agidae-dal-010794) |

??? note "Note di copertura"
    SALARY MODEL: conglobated (retribuzione tabellare comprensiva dell'indennità di contingenza maturata al 30/11/1991, per Art. 29 CCNL 2024). All base_salary values are the conglobated tabular minimums. Contingenza and EDR are fully absorbed. Source: Terrazzini & Partners circular 14bis/2024 (tranches 01/09/2024 and 01/09/2025) and circular 19bis/2026 (tranches 01/09/2026 through 01/12/2027).
    
    TRANCHE DATES: six tranches — 01/09/2024, 01/09/2025, 01/09/2026, 01/01/2027, 01/09/2027, 01/12/2027. CCNL signed 03/07/2024; economic validity 01/01/2024–31/12/2025 (first biennium), second biennium 01/01/2026–31/12/2027 signed 19/05/2026. No arrears for the 01/01/2024–31/08/2024 gap. First modelled period starts at the first salary tranche 01/09/2024.
    
    HOURLY DIVISOR: 164, derived from Art. 49 CCNL (38h/week for non-teaching staff at all levels). Formula: 38h/week × 52/12 = 164.67, truncated to 164 per Italian payroll convention. Source: ilccnl.it (aggregator); confirmed by Art. 49 working-hours article in the CCNL normative text (PDF page 29–30).
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Confirmed by Art. 23.6 CCNL ('Al lavoratore assunto con contratto a tempo determinato spettano le ferie e la 13.ma mensilità, il T.F.R. e ogni altro trattamento in atto').
    
    INPS: reuses 2026-terziario.json (TERZIARIO sector). Private religious schools are private-sector employers; employer INPS classification follows the general terziario sector consistent with other private educational and social institutions (cf. UNEBA T141 which uses the same sector).
    
    HOURLY RATE — TEACHING STAFF: hourly_divisor=164 (38h/week) applies to ATA/non-teaching staff. L4 docenti (scuola infanzia/primaria) have 24h/week; L5 docenti (scuola secondaria) have 18–22h/week; L6 (presidi) differ. The engine derives no hourly base for this CCNL (no verified hourly base provenance): overtime and absences take the caller's hourly rate, so the single divisor reaches no amount; it must be split by profile before the hourly base is verified. Base monthly salary and all annual financial figures (gross, net, INPS, TFR, IRPEF) are unaffected. (review of 2026-10-30)
    
    APPRENTICESHIP (Layer 2): the 2018 agreement incorporated as Annex 4 in the CNEL 2024 testo definitivo (PDF pp. 73-75) restricts professional apprenticeships to Area Prima ATA. L1 is exclusively Area Prima ATA and has a default 24-month percentage track; L2-L4 include other posts and have a 36-month track only when Apprentice.track='area_prima_ata_36' confirms the post is Area Prima ATA. Without that named track L2-L4 are out of scope, as are L5-L6 (not listed among the Annex 4 destinations). Months 0-11 pay 90% and months 12 onward pay 100% of the destination level's tabellare (Annex 4 §8(1)-(2), p. 74; §13(1), p. 75). The maximum durations are contractual; the caller must supply elapsed apprenticeship months and the eligible post. Source: CNEL agreement 196245 https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/196245 (base64-decoded model.fileContent; sha256 ed5ddf286be20cec3dda922a7b1cbb5d4191027e846ce4459a452e65644e344c).
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 62 A n. 2, CCNL 3 luglio 2024, PDF p. 36 (scanned), https://www.flcgil.it/files/pdf/20240703/ccnl-agidae-2024-2027-del-3-luglio-2024.pdf, sha256 2841728821ff41c4a41bc5c2253d02ae49844ca59407829858a787b89fc0babc): 'mantenimento del posto di lavoro per assenze, anche non continuative, fino ad un massimo di 12 mesi (365 gg.) nel periodo di 3 anni o meno, dovute anche ad eventi morbosi diversi.' Modelled as sickness_rules.comporto_windows (365 days within 36 months); n. 1 keeps 6 months of one continuous absence, and the life-saving therapy days the article leaves out are not modelled.
    
    TERMINATION NOTICE: art. 87, 1 month for levels 1 to 3 and 2 months for levels 4 to 6, 4 months on a dismissal for the total closure of the school (DismissalGround closure); a documented sickness interrupts it. The one month of art. 87 c. 3 for apprentices is not distinguished: an apprentice on an open-ended contract takes the notice of the level.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/scuole-private-agidae.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/scuole-private-agidae.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/scuole-private-agidae.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/scuole-private-agidae.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/scuole-private-agidae/example.py"
```
