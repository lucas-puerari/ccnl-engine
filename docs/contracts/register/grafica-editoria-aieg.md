# Registro tecnico: CCNL Grafici editoriali e affini industria (Assografici, AIE, ANES)

| | |
|---|---|
| **Codice CNEL** | `G011` |
| **Settore** | grafica-editoria |
| **Famiglia** | `carta-grafica` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2023-12-19 |
| **Lavoratori** | 65.528 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 22 su 167 |

[← Scheda del contratto](../grafica-editoria-aieg.md)

??? note "Firmatari"
    - Assografici
    - AIE
    - ANES
    - SLC-CGIL
    - Fistel-CISL
    - Uilcom-UIL
    - UGL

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
| **Limiti di questo contratto** | termination_notice |

Semplificazioni documentate: 0. Funzioni mancanti: 1. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 11 verified / 114 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2023-12-19 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-07-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Parte Terza (Impiegati), Art. 8 - Tredicesima mensilità (p. 98): "Nel caso di inizio o cessazione del rapporto durante il corso dell’anno, l’impiegato non in prova avrà diritto a tanti dodicesimi dell’ammontare della 13a mensilità per quanti sono i mesi di servizio prestato. La frazione di mese non superiore a 15 giorni non sarà considerata, mentre sarà considerata come mese intero la frazione di mese superiore a 15 giorni.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The base_salary (minimo + contingenza + EDR) of the twelve Grafici levels against the renewal of 19 December 2023 and the CCNL 19 January 2021 it amends.

    - No signatory text prints the 2024-2026 Grafici totals. The signed ipotesi of 19/12/2023 (PDF p. 17) sets the B3 increments (Marzo 24 € 90, Ottobre 24 € 30, Maggio 25 € 30, Ottobre 25 € 50, Luglio 26 € 52) to be riparametrati and keeps contingenza and EDR unchanged; p. 19 (also printed by SLC-FISTel-UILCOM national secretariats on 11/01/2024) gives the per-level increments; the CCNL 2021 printed text gives the minimi at 01/10/2022 (p. 172), contingenza (p. 176) and EDR 10,33 (p. 173). The file's base_salary is the total minimo + contingenza + EDR, so each value is derived as that sum.
    - The file's second tranche starts 2024-09-01, but the ipotesi and the increment table date it October 2024: the 12 periods of 2024-09-01 are left unbacked and should be moved to 2024-10-01.
    - Levels Q, B1S, B1, B2, B3, C1, C2, D1: the 32 periods of 2024-03-01, 2025-05-01, 2025-10-01 and 2026-07-01 are derived; the file values were 0-3 cents higher (aggregator rounding) and 25 are corrected.
    - Levels E, D2, A, AS: the file exceeds the derived sum by a constant 14.74-14.77 (E), 16.77-16.79 (D2), 30.81-30.83 (A), 36.47-36.49 (AS) at every tranche. These 16 periods are left unbacked pending a printed table; the derived values are in each reason.
    - The file's meta lists the signatories as AIEG and Acigraf; the texts are signed by Assografici, AIE and ANES with SLC-CGIL, FISTel-CISL and UILCOM-UIL (CNEL G011).
    - Corrected to the printed table: D1 2024-03-01: 1582.37 -> 1582.36; D1 2025-05-01: 1626.84 -> 1626.82; D1 2025-10-01: 1663.90 -> 1663.88; D1 2026-07-01: 1702.44 -> 1702.42; C2 2024-03-01: 1694.91 -> 1694.90; C2 2025-05-01: 1743.97 -> 1743.96; C2 2025-10-01: 1784.85 -> 1784.84; C2 2026-07-01: 1827.37 -> 1827.35; C1 2024-03-01: 1852.88 -> 1852.87; C1 2025-05-01: 1908.29 -> 1908.27; C1 2025-10-01: 1954.47 -> 1954.44; C1 2026-07-01: 2002.49 -> 2002.46; B3 2024-03-01: 1964.85 -> 1964.84; B3 2025-05-01: 2024.85 -> 2024.84; B3 2025-10-01: 2074.85 -> 2074.84; B3 2026-07-01: 2126.85 -> 2126.84; B2 2025-05-01: 2142.24 -> 2142.23; B2 2025-10-01: 2196.06 -> 2196.05; B2 2026-07-01: 2252.04 -> 2252.02; B1 2025-10-01: 2311.16 -> 2311.15; B1 2026-07-01: 2371.11 -> 2371.10; B1S 2025-10-01: 2363.93 -> 2363.92; B1S 2026-07-01: 2425.41 -> 2425.40; Q 2025-05-01: 2732.71 -> 2732.70; Q 2026-07-01: 2882.11 -> 2882.10.

??? note "Controllo 2026-10-31: claude-opus-5-5"
    **Ambito:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Arts. 10 A) and 11 of the CCNL 19.1.2021 (pp. 108-109 of the 2024 edition; the 2024 renewal pages do not touch sickness): comporto 12 months, 180 days of 100% of the net pay and 6 months of 50%, counted over the 36 months before each day of absence, from day 1. The file kept a carenza of 60% and 75% for 180 days of one illness, from a pay-table page: corrected to a cumulation over three years at 100% then 50%.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Data fixes proposed by one session from the signed text and confirmed by a second independent session.

    - Closed grafica_levels_unreconciled.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, easter_monday, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, patron; divisor 26

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[1:holiday], bands[5:day_shift], bands[6:night_shift], travel.
    - Left out: bands[0:night]: quote quote_not_in_file; bands[2:sunday]: quote quote_not_in_file; bands[3:sunday]: quote quote_not_in_file; bands[4:rest_day]: quote quote_not_in_file; bands[7:night_early]: quote skipped.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Identity of the CCNL, overtime and leave against the signed 2024-2026 text and the CNEL deposit G011/196244; minima checked by a pi job (60 of 60 conglobated totals equal).

    - No CCNL signed by AIEG or Acigraf is on the CNEL archive; the values are those of the Assografici, AIE, ANES CCNL (G011): name and signatories corrected, the ccnl_id kept.
    - Night holiday overtime 60% (was 80%).
    - Leave 27 days on six days, 22.5 on five (was 20).

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The hourly divisor of operai and impiegati against Parte seconda art. 3 (p. 84) and Parte terza art. 3 (p. 96) of the signed 2021 text.

    - The bundle divided every worker's pay by 173. Only the operai do (Parte seconda art. 3: 'dividendo gli importi mensili stessi per 173'); the impiegati divide by 170 (Parte terza art. 3), 156 on the night-shift schedule. The impiegati now take 170; the night-shift 156 is not modelled.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The editori levels: minimi, contingenza, EDR, TEM increments 2024-2026 and seniority increments.

    - The bundle modelled only the grafici levels. The same file prints the editori minimi (p. 146), their contingenza (p. 150), the EDR (p. 147), the TEM increments 2024-2026 (p. 19) and the scatti (Parte seconda and terza art. 9): the nine editori levels Q and 1-8 are added on a ladder of their own, as ED-prefixed codes.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The night-shift hourly divisor of the impiegati, Parte terza art. 3.

    - The impiegati on the night shift took 170. Parte terza art. 3 (p. 96) sets 156 for the hours of the night shift, whose week is 36 hours (Parte prima art. 27, p. 57).

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: Parte seconda art. 2, PDF p. 101 and 102, and Parte terza art. 2, p. 114 and 115 (page images of p. 102 and 114).

    - Overtime on a Sunday with the rest on another day took the weekday 35%: the Sunday is festivo, 60%.
    - 35% and 60% match the text.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - part II art. 3: divisor 173 for operai; part III art. 3: 170 for impiegati, 156 on the night shift. The text states no separate rule for a missed day: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `EDQ` | Quadro (editori) | € 2,790.87 | 2026-07-01 |
| `ED1` | Level 1 (editori) | € 2,780.28 | 2026-07-01 |
| `ED2` | Level 2 (editori) | € 2,426.32 | 2026-07-01 |
| `ED3` | Level 3 (editori) | € 2,307.00 | 2026-07-01 |
| `ED4` | Level 4 (editori) | € 2,186.76 | 2026-07-01 |
| `ED5` | Level 5 (editori) | € 2,063.70 | 2026-07-01 |
| `ED6` | Level 6 (editori) | € 1,804.85 | 2026-07-01 |
| `ED7` | Level 7 (editori) | € 1,602.87 | 2026-07-01 |
| `ED8` | Level 8 (editori) | € 1,424.42 | 2026-07-01 |
| `Q` | Q — quadro, highest technical or managerial responsibility | € 2,882.10 | 2026-07-01 |
| `AS` | AS — special grade, senior technical-editorial manager | € 2,834.75 | 2026-07-01 |
| `A` | A — 6th category worker, production manager | € 2,473.60 | 2026-07-01 |
| `B1S` | B1S — upper 5th category worker, technical department head | € 2,425.40 | 2026-07-01 |
| `B1` | B1 — 5th category worker, highly qualified technician | € 2,371.10 | 2026-07-01 |
| `B2` | B2 — upper 4th category worker, complex equipment operator | € 2,252.02 | 2026-07-01 |
| `B3` | B3 — 4th category worker, expert graphic technician | € 2,126.84 | 2026-07-01 |
| `C1` | C1 — 3rd category worker, specialist graphic technician | € 2,002.46 | 2026-07-01 |
| `C2` | C2 — 3rd category worker, general graphic technician | € 1,827.35 | 2026-07-01 |
| `D1` | D1 — upper 2nd category worker, qualified operator | € 1,702.42 | 2026-07-01 |
| `D2` | D2 — 2nd category worker, machine operator | € 1,578.32 | 2026-07-01 |
| `E` | E — 1st category worker, simple and routine tasks | € 1,446.08 | 2026-07-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| Ipotesi di accordo CCNL grafici editori 2024-2026 (CNEL G011, accordo 196244) | cnel | 2024-01-01 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/196244) |
| CCNL grafici editoriali 2024-2026, testo (Fistel CISL Veneto) | associazione | 2024-01-01 | [↗](https://www.fistelveneto.cisl.it/cms/files/file/411150-grafici20242026.pdf) |

??? note "Note di copertura"
    SALARY MODEL: the CCNL Grafica e Editoria Industria (G011) uses a split model with separate paga base (TEM), contingenza (frozen since 1992 per Prot. 31/07/1992), and EDR (10.33 EUR, all levels). The base_salary values in this file are the TOTAL (paga base + contingenza + EDR) per level and tranche, sourced from the official lexplain.it table (all 5 tranches) and kitech.it (July 2026 breakdown). Modeling the total as base_salary produces the same gross_monthly as the split representation. fixed_allowances is empty for all levels (no additional fixed components).
    
    CONGLOBATED CHECK: inter-level increase ratios are stable across all 5 tranches (e.g., Q/E = 1.937, C1/E = 1.357 at all dates), confirming a single parametric coefficient system. Contingenza is frozen per level (E=512.87, Q=539.99); EDR=10.33 uniform. Total values from lexplain cross-check with kitech July 2026 breakdown to within ±0.03 EUR (rounding difference).
    
    HOURLY DIVISOR: 173. G011 CCNL states orario normale 40 ore medie settimanali (confirmed conflavoro.it CCNL text and ilccnl.it). Formula 40×52/12=173.33→173. Daily divisore convenzionale 26 confirmed by lavoro-economia.it. The exact contractual divisore clause was not retrieved directly from primary text, but the 40h/week is unambiguous; divisor 173 is the correct derived value.
    
    TRANCHE DATES: 01.03.2024, 01.09.2024, 01.05.2025, 01.10.2025, 01.07.2026. Values from rinnovo 20.12.2024 (retroactive application). Fonte: lexplain.it (5 tranches, all 12 Grafici levels) and kitech.it (componenti breakdown July 2026).
    
    SENIORITY: 5 biennial increments of the amount of the level (Art. 9, CCNL of 19 January 2021: 'L'importo degli aumenti - rapportato a mese - è il seguente: Grafici Gruppo A= € 16,01; B/1S= € 14,46 [...] E= € 10,33'), which the renewal of 19 December 2023 does not amend (its TEM changes the minimums only): the same amounts hold from March 2024, before and after July 2026.
    
    SECTOR SCOPE: models the GRAFICI (graphics workers) sector only (12 levels: E, D2, D1, C2, C1, B3, B2, B1, B1S, A, AS, Q). The EDITORI (publishers) sector (9 levels: 8°-0°/Q) with slightly different pay tables is NOT modelled. Coverage marked as layer_1=implemented for Grafici only.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Confirmed by secondary source (lavoro-economia.it / contratticcnl.it). A quattordicesima is not provided for by CCNL G011 Grafici.
    
    INPS: reuses 2026-industria.json (Confindustria). AIEG/Acigraf are members of Confindustria; CIGO applicable for the graphic arts industry sector (D.Lgs. 148/2015).
    
    APPRENTICESHIP (Art. 26e, Type 2, CCNL 19/01/2021, p.42; confirmed in force in the 20.12.2024 renewal): 'triennale' track (groups C,B,A,Q → levels C2,C1,B3,B2,B1,B1S,A,AS,Q): 36 months / 6 semesters, 70/75/80/85/90/95% then 100%. 'biennale' track (group D → levels D2,D1): 24 months / 6 four-month periods (4 months each), 70/75/80/85/90/95% then 100%. Level E not listed as an apprenticeship destination. EDITORI sector not modelled in this JSON. Source: fistelcisl.it PDF CCNL grafici-editoriali.pdf (p. 41-42).
    
    APPRENTICE SENIORITY (X e) Apprendistato, p. 14 of the CCNL 2021-2022): the seniority for the aumenti periodici runs from the conversion of the apprenticeship; no increment during it (seniority_increments.apprentice_amount 0.00).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/grafica-editoria-aieg.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/grafica-editoria-aieg.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/grafica-editoria-aieg.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/grafica-editoria-aieg.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/grafica-editoria-aieg/example.py"
```
