# Registro tecnico: CCNL Industrie Cineaudiovisive (ANICA)

| | |
|---|---|
| **Codice CNEL** | `G111` |
| **Settore** | Cinema e audiovisivo |
| **Famiglia** | `spettacolo-media` |
| **Settore fiscale** | `spettacolo` |
| **Ultimo rinnovo** | 2025-07-23 |
| **Lavoratori** | 8.038 |
| **Versione delle regole** | `2025.1` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 19 su 76 |

[← Scheda del contratto](../cinema-audiovisivi-industria.md)

??? note "Firmatari"
    - ANICA
    - SLC-CGIL
    - FISTEL-CISL
    - UILCOM-UIL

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
| **Provenienza delle regole** | 87 verified / 3 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-07-23 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2028-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 26 Gratifica natalizia o 13° mensilità (p. 19): "Nel caso di inizio o cessazione del rapporto di lavoro durante il corso dell'anno, il lavoratore ha diritto a tanti dodicesimi della gratifica natalizia per quanti sono i mesi di servizio prestato presso l'azienda. Le frazioni di mese superiori a 15 giorni sono considerate come mese intero di servizio.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-10-31: claude-opus-5-5"
    **Ambito:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Art. 35 of the CCNL 9.7.2019 (pp. 24-26, OCR of the signed scan): comporto 12 months, whole pay for 3, 5 or 8 months and half for 3, 4 or 4 by seniority, the absences of the 24 months before each new episode summed. The file kept 270 days of one illness at 100% with an unpaid carenza: corrected to a cumulation over two years with three seniority bands.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Values a primary-text verification found different from the printed tables (text layer).

    - 36 values corrected to the amounts printed on the cited pages.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 19 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 70 (Asfor Cinema) and Allegato n. 1 (Salute Sempre) of the CCNL of 23 July 2025.

    - Read both clauses on the page images. The file modelled no fund and stated that no public data existed: added the Asfor Cinema contribution (0,2% of the minimo, twelve months) and the Salute Sempre health fund (10 EUR a month, permanent workers after probation), and closed bilateral_funds_not_modelled.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night_early], bands[8:night_shift], bands[9:night_early].
    - Left out: bands[2:holiday]: more holiday bands the engine cannot tell apart; bands[3:holiday]: more holiday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:sunday]: more sunday bands the engine cannot tell apart; bands[6:rest_day]: more rest_day bands the engine cannot tell apart; bands[7:rest_day]: more rest_day bands the engine cannot tell apart.
    - Sector agreements as EmployerProfile.subsector: distribuzione, produzione, doppiaggio, sviluppo_stampa, teatri_di_posa. Holiday, Sunday with moved rest and rest-day work 60% in the other sectors and 50% in the doppiaggio; the night from 21 in distribuzione, produzione and doppiaggio (from 22 in sviluppo e stampa); the 30% periodic night shift of the impiegati in the teatri di posa only. Hours paid apart: holiday and rest day; night, early night, night shift and Sunday with moved rest pay the premium only.
    - Art. 48 lett. d (PDF p. 34): trasferta 10% of the daily pay for a mission from 12 to 24 hours, times the days beyond.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** INPS regime of the film and audiovisual production employees: FPLS rates and wage-integration fund.

    - Cinema production employees are FPLS-insured and in the FIS, not the CIGO: tax_sector spettacolo. The fixed-term IDIS and additional NASpI of the FPLS remain a narrow limitation.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** FPLS fixed terms: IDIS 1%, 1.10% additional NASpI, the workers admitted, and the sickness and maternity ceiling of 120 euro a day.

    - Every fixed term owes the IDIS 1% and the 1.10% additional NASpI by maintainer decision of 2026-12-06 (circ. 56/2024 p. 8 code list): modelled, limitation fpls_fixed_term_rates closed.
    - The 120 euro daily ceiling of the fixed-term sickness and maternity contributions (circ. 6/2026 p. 11) is modelled as the net of the R808/R809 recovery by maintainer decision of 2026-12-06.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 2 of the Testo unificato of the CCNL of 23 July 2025, definitive signed text (PDF pp. 49-50, page images), with the classification for the levels of the fonici and capisquadra (pp. 6-8, page images).

    - Both terms of the operai are working days and the Saturday of a short week is one of them: a day is a sixth of the week on any week.
    - The earlier note left the clause out for want of a start and of the resignation terms: the page has both.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 2 of the Testo unificato (PDF p. 50, page image): the row of the impiegati and the fonici with exactly five years of service.

    - The day of the fifth year took the row 'fino a 5 anni' for either party, while 'da 5 a 10 anni' names it too. A dismissal on that day now takes the longer notice; a resignation keeps the shorter.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The holidays paid on a Sunday: Art. 28 of the signed text of 23 July 2025, PDF p. 23 (page image), and of the 2019 text, PDF p. 20.

    - Art. 28 letter B) lists the Santo Patrono as item 5) and San Francesco (4 Ottobre) as item 7), confirms 16 August (San Rocco) as a holiday and pays 'una delle suddette festività' on a Sunday a 26th: the three were missing.
    - The rule cited the expired text of 2019; it now cites the signed text of 2025. The treatment of 4 November was not read again.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime rates of the sector agreements of the signed text of 23 July 2025, PDF pp. 51-54, and art. 18, p. 13 (page images).

    - The file had 25%, 50%, 65% and 75% for every sector, from a secondary table. No sector agreement prints them: each has its own rates, three of them by the hour of the day.
    - U_NIGHT_0 now names the five sectors, with the same rate: a run that states no sector is told so, and is priced with the first one.
    - Declared readings: the 35% of the impiegati of the teatri di posa replaces the 30% alone; their overtime at night takes the rates of the straordinario feriale; the sixth day has one rate for all its hours.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 34, Infortuni sul lavoro e malattie professionali (PDF p. 26-27, page image), on the pay of a work injury.

    - The file had no injury rule: the run paid the waiting days at the 60% of the law and no top-up.
    - Art. 34 pays the whole gross pay less the INAIL indemnity to the recovery and names no advance.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - Common part art. 25: the hour is the month divided by 173. The operai article withholds one hundred and seventy-third for each hour not worked; for the others charging the hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `7S` | Livello 7 Super (QA — Quadro) | € 2,909.42 | 2028-01-01 |
| `7` | Livello 7 (QB — Quadro) | € 2,786.30 | 2028-01-01 |
| `6S` | Livello 6 Super | € 2,527.34 | 2028-01-01 |
| `6` | Livello 6 | € 2,446.56 | 2028-01-01 |
| `5S` | Livello 5 Super | € 2,226.23 | 2028-01-01 |
| `5` | Livello 5 | € 2,171.58 | 2028-01-01 |
| `4S` | Livello 4 Super | € 2,103.30 | 2028-01-01 |
| `4` | Livello 4 | € 1,980.32 | 2028-01-01 |
| `3` | Livello 3 | € 1,789.31 | 2028-01-01 |
| `2` | Livello 2 | € 1,595.18 | 2028-01-01 |
| `1` | Livello 1 | € 1,421.34 | 2028-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: Art. 21 pays destination level 2 at level 1 throughout training; state the actual training end, accounting for recognized prior training. For destinations 3 through 7S, name the pay stage from the hiring letter; the CCNL does not give a stage boundary. No separate end-of-training notice duration is stated in Art. 21.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.lavoro-economia.it/contratti-collettivi/ccnl.aspx?c=153 | altro | 2025-07-23 | [↗](https://www.lavoro-economia.it/contratti-collettivi/ccnl.aspx?c=153) |

??? note "Note di copertura"
    Salary model: conglobated (paga base unica, nessuna contingenza/EDR separata). Source: lavoro-economia.it c=153 (CNEL G111), tabella Jul 2026.
    
    Hourly divisor 173 (industria standard, confirmed from lavoro-economia.it). Daily divisor: 26.
    
    Additional months: 14 (tredicesima + quattordicesima). UILCOM informativa 24/07/2025.
    
    Seniority: 5 scatti biennali (cadence_months=24, maximum_count=5). Amounts from published table Jul 2026.
    
    Salary periods: 5 tranches — Jan 2025 (+45 at L4), Jan 2026 (+45 at L4), Jul 2026 (+90, published anchor), Jul 2027 (+90), Jan 2028 (+90). Source: quotidianopiu.it + lavoro-economia.it.
    
    Non-Jul-2026 salary values computed parametrically: each level scaled by the L4 ratio at each tranche. Published Jul 2026 values are the direct source; others are derived.
    
    FUNDS (CCNL of 23 July 2025, ANICA): Asfor Cinema (art. 70, p. 41), 0,2% of the minimo tabellare for every employee 'per ogni mese solare', paid by the employer (twelve months); Salute Sempre (Allegato n. 1, p. 56), 10 EUR a month (120 a year) paid by the employer for the workers 'a tempo indeterminato al superamento del periodo di prova' (apprentices included: their contract is permanent, D.Lgs. 81/2015 art. 41), with the 10% INPS solidarity contribution. The employer names the funds it pays (EmployerProfile.contractual_funds); a firm with its own health plan 'non inferiore' is exempt from Salute Sempre, and neither fund owes an element in its place.
    
    SICKNESS INPS REGIME: the employees insured with the Fondo pensioni lavoratori dello spettacolo, operai and impiegati alike, have their own INPS sickness indemnity (INPS circ. 132/2021): from the fourth day, 60% up to the 20th day and 80% from the 21st to the 180th (regime 'spettacolo'), with 40 daily contributions from 1 January of the year before (SicknessEpisode.daily_contributions).
    
    TERMINATION NOTICE, special cases not read: the notice of the operai may not overlap the ferie (art. 2, p. 49), which the engine moves for a whole CCNL and not for a category; the service as operaio counts in full after the passage to impiegato (art. 4, p. 50): it is in the recognised service the caller states (Employment.seniority); the party that receives the notice of an impiegato may end the employment at once and owe nothing for the days left (p. 50): the run is not told so and counts them as not worked. Levels 5 and 5S ask whether the worker is a fonico (Employment.roles, with fonico or empty).
    
    INPS: the employees of film and audiovisual production are insured with the Fondo pensioni lavoratori dello spettacolo (FPLS): IVS 33% (23.81 employer, 9.19 worker; INPS circ. 154/2014 pp. 3-4) up to the annual massimale, and for the workers enrolled before 1996 the daily massimale of 892 euro in 2026 with the 5% solidarity above it (circ. 6/2026 p. 10); sickness 2.22% (circ. 124/2017 p. 6). Film production is not in the CIGO of art. 10 D.Lgs. 148/2015, whose letter e) names only the 'noleggio e distribuzione dei film e di sviluppo e stampa di pellicola cinematografica': a producer with at least one employee is in the FIS (art. 29 c. 2-bis), which INPS lists for the FPLS workers (circ. 56/2024 p. 6: 0.50% up to five employees, 0.80% above). The spettacolo sector holds these rates (contribution/<year>/spettacolo.json).
    
    FPLS FIXED TERM (D.Lgs. 175/2023 art. 7; INPS circ. 56/2024 pp. 3-8): from 1 January 2024 the employer of a fixed-term FPLS worker owes the discontinuity contribution IDIS of 1% and the additional NASpI at 1.10% in place of 1.40% (0.5 points more at each renewal, the c. 29 exclusions unchanged), both on the whole INPS base without the massimale. Circ. 56/2024 p. 8 excludes only the qualification codes of racecourses, gaming, betting and sport; the FPLS qualifications of the film production, distribution, dubbing, development and sound-stage employees (group A 011-142, 155-158, 201, 203-205, 231, 232, INPS circ. 83/2016 all. 1) are none of them. By maintainer decision of 2026-12-06 every fixed term of this CCNL owes the regime, the generic operai of code 205 included, which the D.M. 25 July 2023 list does not name (parameters.fpls_discontinuity). Permanent workers keep their rates (circ. 56/2024 p. 7).
    
    FPLS FIXED-TERM SICKNESS AND MATERNITY CEILING (L. 106/2022 art. 10 c. 1; INPS circ. 6/2026 p. 11): the sickness (2.22%) and maternity (0.46%) contributions of a fixed-term FPLS worker fall on the daily pay up to 120 euro in 2026, the excess paid being recovered in the UniEmens flow (codes R808 and R809). By maintainer decision of 2026-12-06 the run charges the net: the two contributions on min(INPS base of the run, 120 x FPLS days), the days being 26 times the share of the calendar days of the month the employment covers, an extra month paid apart taking its month of payment (spettacolo inps.fpls.fixed_term_minor_ceiling).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/cinema-audiovisivi-industria.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/cinema-audiovisivi-industria.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/cinema-audiovisivi-industria.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/cinema-audiovisivi-industria.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/cinema-audiovisivi-industria/example.py"
```
