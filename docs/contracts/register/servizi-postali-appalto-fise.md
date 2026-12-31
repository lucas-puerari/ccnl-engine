# Registro tecnico: CCNL Servizi Postali in Appalto (ASSOPOSTE)

| | |
|---|---|
| **Codice CNEL** | `K721` |
| **Settore** | Servizi postali in appalto e recapito |
| **Famiglia** | `servizi-postali` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2023-12-21 |
| **Lavoratori** | 3.759 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | da leggere |

[← Scheda del contratto](../servizi-postali-appalto-fise.md)

??? note "Firmatari"
    - ASSOPOSTE
    - SLC-CGIL
    - SLP-CISL
    - UIL-POSTE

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
| **Provenienza delle regole** | 38 verified / 25 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2023-12-21 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2025-12-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 37 - Tredicesima mensilità (p. 53): "Ai fini di cui sopra saranno calcolate come mese intero le frazioni di mese superiori ai 15 giorni; diversamente tali frazioni non saranno computate.". Match: more_than 15.

??? note "Controllo 2026-10-31: claude-opus-5-5"
    **Ambito:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Art. on malattia e infortunio (pp. 42-43): the comporto is twelve months of sickness summed over the 36 months before the last sick day; the operai are paid 100% up to day 180 counted over the same window and 50% after, the impiegati the whole pay for 6 months and 50% for 6 more within 18 months. The file kept 180 days of one illness: corrected to a cumulation over three years (180 days at 100%, 50% up to 365).

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** The seniority increments of the apprentices, Accordo apprendistato, Trattamento economico/normativo, punto 7 (PDF p. 133), found by a separate research session and checked again on the page.

    - No increment during the apprenticeship: seniority_increments.apprentice_amount 0.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 28 values found verbatim on the cited pages and marked verified; 7 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Allegato 1 art. 35 B, PDF p. 85, text layer.

    - Level 4s impiegati scatto 52.44 -> 52.79.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Art. 20 (PDF pp. 36-37) of the printed text of 24 June 2025, text layer.

    - Art. 20 c. 3: the holidays of points b) and c) on the weekly rest day owe a 26th of the monthly pay; 4 November is worked. Recorded as work_rules.sunday_holidays.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night], bands[2:night_shift], bands[3:holiday], bands[4:rest_day], bands[5:sunday].
    - Left out: travel: kind bands applied by hand.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 42 of the CCNL of 21 December 2023 (PDF pp. 57-58) with the classification of art. 5 (pp. 16-19).

    - The clause is complete for the operai and for the impiegati of levels 1 to 4; the impiegati of level 5 have no term and are left without a band.
    - The start from the middle or the end of the month is a comma of its own after both categories, not a part of the impiegati paragraph.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** The classification of art. 5 (PDF p. 17, page image) against the bands of art. 42 (pp. 57-58) of the CCNL of 21 December 2023.

    - The 4 Super lists two profiles, both autisti: the bands of the impiegati no longer name it.
    - The provenance now says what the run does with the start 'in qualunque giorno' at the end of the appalto.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The parties of the renewal of 21 December 2023, on the page image of the signed scan (PDF p. 2) and of the printed text (p. 7).

    - The renewal is signed by ASSOPOSTE with SLC-CGIL, SLP-CISL and UIL-POSTE. FISE-ARE, named by the file, is not a party. The id of the file is unchanged.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal that set the tables in force was signed before the window of L. 199/2025 art. 1 c. 7: no 5% tax and no notice.
    - Signed before 1 January 2024: the tranches of 2024 and 2025 are taxed as usual.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 17, PDF p. 33, and art. 32, p. 50 (page images); art. 17 c. 10, p. 34, artt. 19 and 20, p. 35 and 36 (text layer).

    - Overtime on a holiday or a rest day was 50%: 65%.
    - Overtime on a holiday at night was 70%, which is not in the text: 65%.
    - Overtime of the impiegati on a Sunday with the rest on another day was 30%: 50%.
    - 30% and 50% at night match.
    - The percentage of the impiegati was on the retribuzione base: on the retribuzione globale, with the scatti (art. 17 c. 10).

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 24 c. 3: each unpaid day of absence lowers the global pay by one twenty-sixth.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1` | Livello 1 (Par. 166) | € 1,875.95 | 2025-12-01 |
| `2` | Livello 2 (Par. 139) | € 1,650.74 | 2025-12-01 |
| `3S` | Livello 3 Super (Par. 127) | € 1,549.72 | 2025-12-01 |
| `3` | Livello 3 (Par. 122) | € 1,509.09 | 2025-12-01 |
| `4S` | Livello 4 Super (Par. 116) | € 1,457.90 | 2025-12-01 |
| `4` | Livello 4 (Par. 110) | € 1,409.19 | 2025-12-01 |
| `5` | Livello 5 (Par. 100) | € 1,325.69 | 2025-12-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: dest 5° apprenticeship not modelled — Allegato 10 places dest 5° apprentices at level 5 for the full 24-month duration (zero salary reduction; no structural levels_below > 0 is applicable).

!!! note ""
    SIMPLIFICATION: dest 3S° and dest 4S° apprenticeship not modelled — Allegato 10 names only ordinal destinations 1°-5°; S-level destinations are unaddressed in the accord text.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://slp-cisl.it/wp-content/uploads/2025/09/CCNL-SERVIZI-POSTALI-versione-stampa-250624.pdf | altro | 2023-12-21 | [↗](https://slp-cisl.it/wp-content/uploads/2025/09/CCNL-SERVIZI-POSTALI-versione-stampa-250624.pdf) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=K721 | tabella_retributiva | 2023-12-21 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=K721) |

??? note "Note di copertura"
    CCNL Servizi Postali in Appalto signed 21/12/2023. Salary model: split — base_salary = paga tabellare + contingenza; fixed_allowances = indennità integrativa Art. 34 (frozen Dec 2013) + EDR 10.33. Verified: L1 Dec2025 (1875.95+75.62+10.33)/173=1961.90/173=11.34 EUR/h ✓.
    
    7 levels (1=highest, 5=lowest): 1(Par.166), 2(Par.139), 3S(Par.127), 3(Par.122), 4S(Par.116), 4(Par.110), 5(Par.100). 3 tranches: 01/01/2024, 01/01/2025, 01/12/2025. Allegato 1 (p.84), primary source.
    
    Hourly divisor 173 (Art. 33 explicit, p.50). Additional months: 14 — tredicesima (Art. 37) + quattordicesima (Art. 38).
    
    Seniority Art. 35: dual model. Operai (Art. 35A): single premio after 24mo company service (max=1), amounts frozen at 31/12/1994 tabellare (L2=56.66, L3S=51.71, L3=49.70, L4S=47.24, L4=44.94, L5=40.72). Impiegati (Art. 35B): biennale (cadence=24mo), first scatto after 48mo, max=10 (5.55% biennale capped at 60%), amounts frozen at 2001 reference (L1=71.79, L2=62.62, L3=56.86, L4S=52.44 (kitech proxy), L5=49.40). L1 operai: no seniority. L3S, L4 impiegati: no seniority. Level categories are open, so callers must set Employment.category to operaio or impiegato; with seniority_months and no category the calculation is rejected.
    
    Apprenticeship (Allegato 10, 15/01/2013 accord, p.132-133): under_classification. Dest 1°: first 18mo at 3° (lb=3), next 18mo at 2° (lb=1). Dest 2°: first 18mo at 4° (lb=4), next 18mo at 3° (lb=2). Dest 3°: first 18mo at 5° (lb=3), next 18mo at 4° (lb=2). Dest 4°: whole period at 5° (lb=1). Non-uniform lb due to S levels interspersed.
    
    INDENNITÀ INTEGRATIVA (art. 34 c. 3, PDF p. 50-51): the 'elemento di garanzia retributiva' of the permanent workers of employers 'prive di contrattazione di secondo livello e che non percepiscono altri trattamenti economici individuali o collettivi', checked on the last four years: paid when EmployerProfile.second_level_premium is false (the employer states whether it has second-level bargaining or other treatments) and never on a fixed-term contract (permanent_only); it enters ferie, festività, 13th, 14th, notice and TFR (c. 4).
    
    LEVEL 4S SCATTO: 52.79 EUR (Allegato 1 art. 35 B, PDF p. 85; the cell sits under a PDF note icon and reads 52,79 in the text layer). The 52.44 of a payroll site was wrong.
    
    APPRENTICE SENIORITY (Accordo apprendistato, Trattamento economico/normativo, punto 7, p. 133): no increment during the apprenticeship: 'La retribuzione degli apprendisti è composta da: retribuzione tabellare, indennità di contingenza ed EDR ex Accordo Interconfederale 31 luglio 1992.' seniority_increments.apprentice_amount 0. The apprentice pay lists no seniority element; the past service counts on confirmation for the last comma of art. 35 (the clerks' increments after 4 years).
    
    TERMINATION NOTICE, special cases: the notice of an operaio at the end of the contract (cessazione dell'appalto) may start on any day (art. 42 c. 1, p. 57) and the run starts it from the next 1st or 16th: the six working days and their pay are the same, only the dates move; art. 42 sets no term for the impiegati of level 5, whose termination reports notice_band_missing, nor for an impiegato of level 4 Super, which holds autisti only (art. 5, p. 17).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/servizi-postali-appalto-fise.json): requisiti, regole, limiti e casi di prova.
- Esame del testo: assente: testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/servizi-postali-appalto-fise.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/servizi-postali-appalto-fise.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/servizi-postali-appalto-fise/example.py"
```
