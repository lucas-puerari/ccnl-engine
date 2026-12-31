# Registro tecnico: CCNL Marittimi — Industria Armatoriale (CONFITARMA)

| | |
|---|---|
| **Codice CNEL** | `I391` |
| **Settore** | navigazione marittima — personale di terra |
| **Famiglia** | `trasporti-logistica` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2024-07-11 |
| **Lavoratori** | 26.670 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 3 su 81 |

[← Scheda del contratto](../marittimi-industria-armatoriale.md)

??? note "Firmatari"
    - CONFITARMA
    - FILT-CGIL
    - FIT-CISL
    - UILTRASPORTI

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

Semplificazioni documentate: 2. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 42 verified / 11 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-07-11 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-07-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-10 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 17 - Tredicesima e Quattordicesima mensilità (p. 15): "il lavoratore non in prova, avrà diritto a tanti dodicesimi dell'ammontare delle mensilità accessorie e per quanti sono stati i mesi interi di servizio prestato, calcolando come mese intero la frazione di mese uguale o superiore a 15 giorni e trascurando invece quella inferiore a 15 giorni.". Match: at_least 15.

??? note "Controllo 2026-10-31: claude-opus-5-5"
    **Ambito:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Art. 26 (pp. 20-21) of the shore-staff section: the comporto is 10 months of one illness and 330 days of several within the last three years, with the whole pay; the carenza of the 4th-6th event of the year is paid 50%, from the 7th 30%. The file kept a comporto of 180 days of one illness with no event reduction: corrected (max_duration_days 304, a window of 36 months and 330 days, carenza_by_event). The 18 months of a serious illness are not modelled.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Apprentice seniority: Allegato 4 lett. a) (pp. 39, 41) and the aumenti periodici of the sezione personale di terra of 11 July 2024 (OCR).

    - 'Il periodo di apprendistato si computa ai fini dell'anzianità aziendale e di servizio' (p. 39); 'la percentuale si applica esclusivamente sul minimo contrattuale' (p. 41); the workers get an increment of a fixed amount per level each biennio: the level increments in full.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 49 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Allegato 1 nn. 2-5 (PDF p. 32), art. 17 and art. 33 of the Sezione personale di terra of 11 July 2024.

    - The superminimi by years in the level are in Allegato 1 nn. 2-5, not art. 18 as the note said: 7 EUR (IV, 8 years; III, 4 years with a diploma or 8 years), 11 EUR (II, 10 years, no further promotion).
    - Art. 17 puts the superminimo in the tredicesima and quattordicesima, art. 33 in the TFR base.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Allegato 1 nn. 2-5 (PDF p. 32) against the encoding of the superminimi by years in the level, by a separate model session.

    - Confirmed the amounts, levels and thresholds of nn. 2, 3 and 5.
    - Corrected: n. 4 is for the 'altri impiegati', not every impiegato; n. 3 does not end at eight years (role 'non_diplomato' for n. 4).
    - Flagged: without career_months the service months stand for the years in the level (limitation level_years_from_service).

??? note "Controllo 2026-11-10: claude-opus-5-5"
    **Ambito:** Allegato 1 nn. 2-5 level-tenure gate and missing level entry fact.

    - PDF p. 32, Allegato 1 nn. 2-5: "dopo otto anni di permanenza nel livello", "dopo quattro anni di permanenza nel 3° livello", "dopo otto anni di permanenza nello stesso", "anzianità di livello pari o superiore a 10 anni". Completed months since Employment.level_started_on measure time in the level.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (Appendice, Apprendistato professionalizzante, punto 2, PDF p. 41): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant EAR = false: La percentuale si applica esclusivamente al minimo: EAR separato, ove spettante, dovuto intero.
    - apprenticeship_pct_relevant INDENNITA_FUNZIONE = false: Indennità quadri esclusa dal minimo e non spettante a un apprendista non quadro.
    - apprenticeship_pct_relevant SUPERMINIMO_LIVELLO = false: Superminimo distinto dal minimo; non ridotto, maturabile solo dopo dieci anni nel livello II (non durante apprendistato).
    - apprenticeship_pct_relevant SUPERMINIMO_LIVELLO_DIPLOMA = false: Superminimo distinto dal minimo; maturabile dopo quattro anni nel livello III (non durante apprendistato).
    - Clause: Le retribuzioni degli apprendisti sono pari alle percentuali di seguito specificate in
corrispondenza agli archi temporali di applicazione delle stesse. Ai fini della determinazione
della retribuzione, la percentuale si applica esclusivamente sul minimo contrattuale del
lavoratore non apprendista avente inquadramento corrispondente a quello al cui conseguimento
è finalizzato il contratto:

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:sunday], bands[1:holiday_compensatory_rest], none.shift_work.
    - Left out: travel: kind bands applied by hand; none.night_work: skipped; none.rest_day: skipped.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Arts. 10, 12, 13, 24 and 33 of the Sezione 15 Personale di Terra of 11 July 2024 (PDF pp. 11-13, 19, 27), text layer.

    - Art. 10 c. 7: holiday overtime 50% and night holiday overtime 60%, not 65% and 75% (unsourced); Saturday daytime overtime 35% was missing.
    - Art. 12: holidays on a Sunday, or Saturday on a five-day week, owe a 26th of minimo, superminimo, scatti and indennità di funzione; recorded as work_rules.sunday_holidays.
    - Art. 24 c. 4: 15.00 a day for a trasferta over 4 hours, out of the TFR base (art. 33); recorded as work_rules.travel_allowance.
    - Art. 10: no premium for ordinary night hours; night_work none_in_ccnl.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 32 notice and page 7 classification in the cached agreement cited in the bundle

    - Three inclusive service brackets apply to both causes; VIIQ is a 7th-level quadro. Article 32 starts at midmonth or month end and only states that notice counts toward TFR seniority.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 32 cc. 1-9 and art. 33 cc. 1-2 of section 15, personale di terra (PDF pp. 26-27, page images): the notice in the service for the TFR and the pay useful for the TFR.

    - Art. 32 c. 7 is the sentence other CCNL are read with as the indemnity in the TFR base: the flag was unset and is now true.
    - Art. 33 c. 2 gives an exclusive list of the pay useful for the TFR without the indemnity; the list is the same as the pay of the indemnity in art. 32 c. 5. The reading is worker-favourable and open to the opposite one.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 14 c. 6 (PDF p. 14) and art. 32 c. 5 (p. 27) of section 15, personale di terra: which institutes count the EAR.

    - The EAR was in the pay of the notice and unused leave indemnities and in the daily quota of an absence or a sickness: art. 14 c. 6 makes it 'omnicomprensivo di ogni sua incidenza economica su tutti gli istituti diretti, indiretti e differiti' and keeps it out of every institute that has the pay as its base, 'con l'eccezione del solo TFR', and art. 32 c. 5 does not list it. It is now out of all of them, as the EDR 2024 of Autoferrotranvieri, whose clause is the same.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 14 c. 6 on the EAR (PDF p. 14) of section 15, personale di terra. Whether each is owed in a month wholly without pay.

    - EAR: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 46.01 to 84.20 by level.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 10 cc. 6 to 15 (PDF p. 11 and 12, page image) and the 7th level of art. 4 (p. 8) of section 15, personale di terra.

    - The quadri were paid the overtime of c. 7: c. 13 absorbs it in the yearly pay, and c. 14 gives the compensatory rest only for a Sunday or a holiday.
    - The Sunday and holiday bands named the levels 1 to 6, which the file calls I to VI: no level matched and every such event was refused. They now pay the 50% of the hourly quota of c. 11.
    - Overtime on a Sunday took the weekday 30%: c. 6 counts Sunday work as festive, 50%, and 60% at night.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause used to withhold an unpaid day, read on the page text.

    - Art. 10 paragraph 8, shore staff: hourly pay is the monthly pay over 173, written for overtime. The divisor 26 appears only for holidays and leave not taken. The text sets no separate amount for a missed day: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `VIIQ` | Livello VII Q — Quadri: VII minimo + INDENNITA_FUNZIONE EUR 225.00 (Art. 18 quinquies) | € 2,800.07 | 2026-07-01 |
| `VII` | Livello VII — Lavoratori con responsabilita direttive di alto livello | € 2,800.07 | 2026-07-01 |
| `VI` | Livello VI — Lavoratori con elevata autonomia e responsabilita gestionale | € 2,429.76 | 2026-07-01 |
| `V` | Livello V — Lavoratori altamente specializzati con coordinamento | € 2,108.93 | 2026-07-01 |
| `IV` | Livello IV — Lavoratori con qualifiche tecniche e responsabilita operative | € 1,989.32 | 2026-07-01 |
| `III` | Livello III — Lavoratori specializzati con autonomia operativa | € 1,755.00 | 2026-07-01 |
| `II` | Livello II — Lavoratori qualificati con mansioni esecutive | € 1,591.25 | 2026-07-01 |
| `I` | Livello I — Lavoratori addetti a mansioni di semplice esecuzione | € 1,509.42 | 2026-07-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

!!! note "marittimi-industria-armatoriale/una_tantum_2024_2025 · una_tantum · effetto sugli importi: no · open"
    UNA TANTUM: backpay EUR 200 paid in July 2024 and EUR 180 in January 2025, uniform for all levels. Not encoded as a una tantum of the agreement: the runs of those months are outside the years the bundle computes (contribution tables from 2026), so the limitation applies to them only.

    **Quando:** si applica `una_tantum`; dal 2024-07-01; prima del 2025-02-01.

    **Come si risolve:** Encode the una tantum (EUR 200 in July 2024, EUR 180 in January 2025) when the bundle computes those years.

### Senza effetto sugli importi

!!! note ""
    PRE-2024 HISTORY: prior CCNL signed 16/12/2020. Values before 01/07/2024 not modelled. From the 2020 contract PDF (usclac.it): terra salary tables were in Allegato 2 (tabelle retributive per il personale di terra, 2021-2023 tranches). Sezione 15 (uffici e terminals) specifically references Allegato 9 "in formato elettronico" — a separate electronic file not embedded in the scanned PDF. Neither Allegato 2 (scanned, image-only) nor Allegato 9 (separate file) is machine-readable. Engine history starts at 01/07/2024.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.filtcgil.it/images/Contratti/Mare/15_-_SEZIONE_PERSONALE_DI_TERRA.pdf | altro | 2024-07-11 | [↗](https://www.filtcgil.it/images/Contratti/Mare/15_-_SEZIONE_PERSONALE_DI_TERRA.pdf) |

??? note "Note di copertura"
    CCNL 2024-2026 (CONFITARMA/FILT-CGIL/FIT-CISL/UILTRASPORTI), signed 11/07/2024, valid 01/07/2024-31/12/2026. Personale di terra (shore-based staff), Sezione 15 — Allegati 1 and 1bis.
    
    SPLIT model: minimo contrattuale (base_salary) + EAR Elemento Aggiuntivo della Retribuzione (per-level, omnicomprensivo) modelled as fixed_allowance. 3 tranches: 01/07/2024 (40%), 01/07/2025 (30%), 01/07/2026 (30%).
    
    VIIQ (Quadri): VII minimo + INDENNITA_FUNZIONE EUR 225.00/month fixed (since June 2007, not indexed). Included in TFR, 13th and 14th month, festivity. NOT included in overtime base.
    
    HOURLY DIVISOR: 173 (Art. 10 para 8). Daily divisor: 26. Verified on 3 levels: L1=1509.42/173=8.72, LIV=1989.32/173=11.50, LVII=2800.07/173=16.18.
    
    ADDITIONAL MONTHS: 14 — tredicesima (Christmas) and quattordicesima (Easter/summer). Art. 17: base = minimo + superminimo + scatti + contributo mensa + indennita funzione.
    
    SENIORITY: 24-month cadence (biennale), max 5 for workers hired from 1989 onwards. Per-level EUR from Allegato 1: I=23.74, II=24.41, III=25.76, IV=29.35, V=30.47, VI=34.39, VII=36.07.
    
    APPRENTICESHIP: professionalizzante, eligible levels III-VI only. Months 1-12: 70% of minimo; months 13-36: 80% of minimo. Minimum 6 months, maximum 36 months.
    
    SENIORITY MAX: CCNL provides 10 max increments for workers hired before 31/12/1988; modelled as max=5 (post-1988 hires, the prevailing case for the active workforce — no one hired before 1988 is still accumulating scatti). Structural engine limitation for the pre-1988 grandfathered cohort.
    
    EAR FOR VIIQ: Allegato 1bis lists EAR only for VII (not VIIQ separately). VIIQ workers receive the same EAR as VII; the distinguishing element is INDENNITA_FUNZIONE (additional allowance for quadri). Structural design: VIIQ base = VII base, VIIQ fixed_allowances includes INDENNITA_FUNZIONE.
    
    Allegato 1 nn. 2-5 (p. 32; not art. 18): the superminimi by years in the level are fixed allowances gated on Employment.level_started_on: 7 EUR in level IV after 8 years; 7 EUR in level III after 4 years with the role 'diplomato', or after 8 years with the role 'non_diplomato'; 11 EUR in level II after 10 years with the role 'senza_passaggio'.
    
    SUNDAY AND SATURDAY HOLIDAYS, art. 12 (PDF p. 13): 16 August (letter c) is paid like the other holidays (sunday_holidays.ccnl_days) and the semifestive days (Good Friday, 2 November, 24 and 31 December) owe half a daily quota on a Sunday, or a Saturday on the Monday-to-Friday week (cc. 4-5, sunday_holidays.half_days).
    
    TERMINATION NOTICE, the pay of the indemnity: art. 32 c. 5 (p. 27) lists it (minimo, superminimo, aumenti periodici, contributo mensa, provvigioni and premi of a continuous kind, indennità di funzione) and does not name the 13th and 14th; the run measures the indemnity on art. 2121 c.c., with the ratei of the extra months.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/marittimi-industria-armatoriale.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/marittimi-industria-armatoriale.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/marittimi-industria-armatoriale.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/marittimi-industria-armatoriale.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/marittimi-industria-armatoriale/example.py"
```
