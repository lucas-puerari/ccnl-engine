# Registro tecnico: CCNL Panificazione e Settori Affini — Industria (Assipan/Fiesa)

| | |
|---|---|
| **Codice CNEL** | `E023` |
| **Settore** | alimentare |
| **Famiglia** | `alimentare` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-02-26 |
| **Lavoratori** | 43.149 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 16 su 72 |

[← Scheda del contratto](../panificazione-assipan.md)

??? note "Firmatari"
    - Assipan — Associazione Sindacale Panificatori Industriali
    - Fiesa-Assopanificatori — Federazione Italiana Esercenti Specializzati Alimentazione
    - Federpanificatori
    - FLAI-CGIL — Federazione Lavoratori Agro-industrie
    - FAI-CISL — Federazione Agroalimentare e Industriale
    - UILA-UIL — Unione Italiana Lavoratori Agroalimentari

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
| **Provenienza delle regole** | 39 verified / 16 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-02-26 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-09-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Titolo XIX - Art. 52 - Tredicesima e quattordicesima mensilità (p. 66): "Il diritto alle mensilità aggiuntive matura per dodicesimi, intendendosi per mese intero la frazione di mese superiore a 15 giorni.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Apprentice seniority: artt. 28 and 51 of the testo unico of 26 February 2025 (pp. 43, 46, 65).

    - Art. 28 lett. a counts 'Il periodo di apprendistato [...] ai fini dell'anzianità aziendale e di servizio'; the apprentice percentage applies to 'paga base, ex indennità di contingenza, E.D.R.' and second-level elements only; art. 51 owes the industrial operai and impiegati an increment each biennio of service: the level increments in full.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 41 values found verbatim on the cited pages and marked verified; 1 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (Art. 28, Trattamento economico, PDF p. 46): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant PREMIO_PROD = false: Il premio di produzione nazionale è voce fissa separata, non è uno degli elementi elencati nella base percentuale; dovuto per intero se spettante.
    - Clause: Ai fini della determinazione della retribuzione, la percentuale si applica
sugli elementi retributivi di seguito specificati, propri del lavoratore non apprendista avente inquadramento
corrispondente a quello al cui conseguimento è finalizzato il contratto: paga base, ex indennità di contingenza,
E.D.R., eventuali elementi derivanti dalla contrattazione di secondo livello:

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], none.shift_work.
    - Left out: bands[2:sunday]: more sunday bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text.

    - OT_DIURNO_EXTRA (30% past 48 hours) had threshold 8 where the engine reads total weekly hours, and OT_DIURNO paid 20% for the 41st to 48th hour. Art. 33 (p. 53) pays all overtime at 30% and the Protocollo of 13 January 2024 (allegato 2, pp. 74-75) brought the 41st-48th hour tier to 30% from 1 February 2024: OT_DIURNO is now 30% and OT_DIURNO_EXTRA, identical to it, is removed.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 54 notice against the full 2025 agreement and its level classifications

    - Art. 54 sets calendar days, with distinct clerical and other personnel durations; no service threshold or special start is stated.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** The start of the seven national production premiums, art. 50 bis (PDF pp. 64-65).

    - The seven amounts were a gap from 1 January 2023 to 31 January 2024; the table dates them from 1 August 1995 in lire and 28 February 2002 in euro: 35.20, 32.54, 30.09, 28.04, 23.55, 20.79 and 17.60 a month apply from the first day of the file.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** The notice of art. 54 (PDF p. 66) against the job examples of art. 23 (PDF pp. 38-39).

    - The 30 days were kept to levels I and II: an impiegato of IIIA to VI had no notice band. The clause goes by category at every level: 30 calendar days for the impiegati, 15 for the others.
    - The levels IIIB, IV and V were operaio only and the engine refused an impiegato there: art. 23 lists clerical and manual jobs at each, so their category is left to the caller. IIIA (capo squadra) and VI (manovalanza) stay operaio, I and II impiegato.
    - No clause sets the day the notice starts from: day_after stays, as a general rule on terms.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The tranche of February 2024 was agreed on 31 January 2024 as 'tranche di aumento sul futuro rinnovo' and taken into the renewal of 18 July 2024: both dates are inside the window.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 44 and 45 (PDF p. 57, page image), on the pay of a work injury.

    - Art. 45 sends the economic treatment of a work injury to the law: no top-up of the CCNL.
    - The advance of the INAIL indemnity depends on an agreement with INAIL, a fact the request does not hold.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: arts. 33 to 36, PDF p. 53, 54 and 55 (page images).

    - Overtime at night was 50%: with the 30% of the overtime it reaches the cap of 55%.
    - Overtime on a holiday was 55%: 30% and 20% make 50%.
    - Overtime on a Sunday was 30%, and on the rest day 55%: 75% for bread, 55% for the other products.
    - Overtime on a holiday at night had no rate and was refused: 55%.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause used to withhold an unpaid day, read on the page text.

    - The common part (p. 34) calls 173 the hourly divisor of the agreement, and art. 31 bis (p. 51) uses it too; art. 50 (p. 63) states it for artisan bakeries, art. 50 bis prints none. The text sets no separate amount for a missed day: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `I` | Level I — managers, senior professionals, plant directors | € 2,458.99 | 2026-09-01 |
| `II` | Level II — supervisors, senior specialists, department coordinators | € 2,305.51 | 2026-09-01 |
| `IIIA` | Level IIIA — highly skilled workers, senior technicians, team leaders | € 2,162.35 | 2026-09-01 |
| `IIIB` | Level IIIB — specialist workers, master bakers, experienced technicians | € 2,046.31 | 2026-09-01 |
| `IV` | Level IV — skilled workers, qualified bakers and production workers | € 1,806.45 | 2026-09-01 |
| `V` | Level V — semi-skilled workers, basic production tasks under supervision | € 1,664.67 | 2026-09-01 |
| `VI` | Level VI — entry-level workers, no qualification required, unskilled tasks | € 1,481.15 | 2026-09-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| Testo Unico CCNL Panificazione e Settori Affini Industria, signed 26 Feb 2025. Economic provisions effective from Feb 1, 2024 (AFAC advance). Art. 50 bis (retribuzione), Art. 51 (scatti di anzianita), Art. 52 (mensilita aggiuntive), Art. 28 (apprendistato). | altro | 2025-02-26 | [↗](https://www.assipan.it/contratto-collettivo-nazionale-lavoro/) |

??? note "Note di copertura"
    SALARY MODEL: conglobated. Art. 50 bis states the minimo tabellare is the conglobated figure (paga base + contingenza frozen 1 Nov 1991 + EDR) and that the quota oraria is obtained by dividing it by 173. The premio di produzione nazionale is articled separately in Art. 50 ter as a distinct element outside the conglobated minimum, therefore modelled as fixed_allowance per level.
    
    SIGNATORIES: Assipan/Fiesa-Assopanificatori/Federpanificatori (employer) — FLAI-CGIL/FAI-CISL/UILA-UIL (worker). CNEL code E023. NOTE: Aidepi is NOT a signatory to E023; Aidepi firms use CCNL Alimentari Industria (E012).
    
    HOURLY DIVISOR: 173, verbatim from Art. 50 bis: 'I minimi di cui sopra sono riferiti ad una prestazione di lavoro di 173 ore mensili. La quota oraria si ricava dividendo le retribuzioni per 173.'
    
    ADDITIONAL MONTHS: 14 — tredicesima (Art. 52, para 1) + quattordicesima (Art. 52, para 2, paid June 30). Both confirmed from Testo Unico 2025.
    
    SENIORITY: biennale (24 months), maximum 5 scatti. Amounts frozen since Aug 1, 1997 (Art. 51). Per-level EUR: I=34.28, II=31.67, IIIA=29.25, IIIB=27.24, IV=22.91, V=20.27, VI=17.14.
    
    PREMIO DI PRODUZIONE NAZIONALE: fixed cifra per level, frozen since Aug 1, 1995 (Art. 50 ter). All seven levels receive it. Modelled as fixed_allowance with code PREMIO_PROD.
    
    PREMIO DI PRODUZIONE FREQUENCY: modelled as monthly (14x). Evidence: (1) the prize is listed as component c) of 'trattamento economico' in Art. 50 bis alongside paga base — all components in that list are monthly recurring pay; (2) the prize amounts are in 'cifra mensile' (no 'annuale' qualifier); (3) the TFR computation clause includes it in the monthly average calculation, consistent with monthly payment; (4) the quattordicesima (Art. 53) uses the 'ultima mensilità percepita' which would include the prize if monthly. No evidence of single-annual-sum treatment found in the primary 2025 Testo Unico.
    
    APPRENTICESHIP: Art. 28 percentage model. Two tracks: Track A (levels I/II/IIIA/IIIB/IV) periods 0-12m=70%, 12-24m=80%, 24m+=90%; Track B (level V) periods 0-12m=70%, 12m+=80%. Level VI is excluded from apprendistato per Art. 28. Maximum contractual durations: I-IIIB=36m, IV=30m, V=24m — not enforced by engine but documented here. The 95% bracket (Art. 28, months 49+) is unreachable given max durations; omitted from both tracks.
    
    PRE-AFAC TRANCHE: now modelled. Confirmed from Testo Unico 2025 (assipan.it PDF, 26/02/2025), column 'Retribuzione al 31/01/2024': I=2102.30, II=1977.36, IIIA=1860.95, IIIB=1766.31, IV=1569.25, V=1452.44, VI=1302.81. These amounts are added as the 2023-01-01 period (valid until 31/01/2024) for all seven levels.
    
    HOURLY RATE: Art. 50 bis defines the official quota oraria as minimo_tabellare/173 (base only). work_rules.time_supplements.hourly_base_method is minimo_tabellare, so a derived hourly base leaves PREMIO_PROD out; while the hourly base provenance is not verified the engine derives none and overtime and absences take the caller's hourly rate. Monthly and annual figures are unaffected. (review of 2026-10-30)
    
    TERMINATION NOTICE: art. 54 goes by category. The levels IIIB, IV and V hold clerical and manual jobs (art. 23), so they fix no category: state Employment.category; without it the notice is not computed.
    
    WORK INJURY (arts. 44-45, PDF p. 57): 'le parti fanno riferimento alle norme di legge e alle disposizioni applicative dell’Istituto interessato': the CCNL adds nothing to the 60% of the law for the waiting days and to the INAIL indemnity. The company advances the indemnity only 'previa convenzione con l’Istituto' and when it is free of contributions and its refund is guaranteed: without a stated agreement INAIL pays the worker, declared; an advance would change who pays, not what the worker gets.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/panificazione-assipan.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/panificazione-assipan.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/panificazione-assipan.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/panificazione-assipan.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/panificazione-assipan/example.py"
```
