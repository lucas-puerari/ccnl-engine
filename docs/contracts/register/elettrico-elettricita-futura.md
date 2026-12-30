# Registro tecnico: CCNL per i lavoratori delle imprese produttrici, distributrici di energia elettrica (Elettricita Futura)

| | |
|---|---|
| **Codice CNEL** | `K051` |
| **Settore** | industria |
| **Famiglia** | `energia-utilities` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-02-11 |
| **Lavoratori** | 60.735 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 12 su 246 |

[← Scheda del contratto](../elettrico-elettricita-futura.md)

??? note "Firmatari"
    - Elettricita Futura
    - Utilitalia
    - Enel SpA
    - GSE
    - Sogin SpA
    - Terna SpA
    - FILCTEM-CGIL
    - FLAEI-CISL
    - UILTEC-UIL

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
| **Provenienza delle regole** | 123 verified / 1 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-02-11 |
| **Ultimo controllo** | 2026-12-29 |
| **Ultimo aumento noto** | 2027-10-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-29 | claude-opus-5-6 (ai) | corrected |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 40 - Tredicesima e Quattordicesima mensilità (p. 96): "Nel caso di inizio o di cessazione del rapporto di lavoro durante l’anno o nel caso di assenza non retribuita, il lavoratore, non in prova, ha diritto a tanti dodicesimi dell’ammontare di tali mensilità quanti sono i mesi interi di servizio prestato, computando come mese intero la frazione di mese superiore a 15 giorni.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The minimi contrattuali integrati of the 14 levels on the four tranches of the ipotesi di accordo of 11 February 2025 (1/4/2025, 1/4/2026, 1/4/2027, 1/10/2027), against the table printed in the signed text deposited at CNEL.

    - The signed ipotesi of 11 February 2025 (CNEL K051, deposito 216334, 44-page scan without text layer, read on the page image of PDF p. 37) prints the table 'Minimi contrattuali integrati' with the parameter, the increment and the minimo of the 14 levels QS-C1 on 1/4/2025, 1/4/2026, 1/4/2027 and 1/10/2027 ('Aumento medio a regime €290 su parametro medio 179,76 valore punto 29,80'). The table level labels are the file codes.
    - 41 of the 56 file values match; 15 (all on 1/4/2027 or 1/10/2027) differ by one cent and are corrected to the printed table.
    - Art. 38 c. 1 (PDF p. 34) defines the monthly pay as the minimo contrattuale integrato (minimi tabellari conglobated with the ex indennità di contingenza from 1 April 2013) and c. 3 adds the EDR of EUR 10,33 separately: the file's base_salary (minimo) with the EDR as a fixed allowance matches.
    - The appendix table on PDF p. 42 (5 categories, 'Aumento medio a regime € 220 su parametro medio 134,19') belongs to the separate area contrattuale in the appendix and is not used.
    - The ruleset now names the CNEL deposit of the text signed by the contracting parties (Elettricità Futura, Utilitalia, Energia Libera, Enel, GSE, Terna, Sogin, Filctem-CGIL, Flaei-CISL, Uiltec-UIL): source_type contracting_party.
    - Corrected to the printed table: Q 2027-04-01: 3858.47 -> 3858.48; Q 2027-10-01: 3947.60 -> 3947.61; ASS 2027-04-01: 3405.74 -> 3405.73; ASS 2027-10-01: 3484.42 -> 3484.41; AS 2027-04-01: 3187.64 -> 3187.65; AS 2027-10-01: 3261.27 -> 3261.28; A1 2027-04-01: 2913.65 -> 2913.66; A1 2027-10-01: 2980.96 -> 2980.97; BSS 2027-04-01: 2774.62 -> 2774.63; BS 2027-04-01: 2656.36 -> 2656.35; BS 2027-10-01: 2717.73 -> 2717.72; B1 2027-04-01: 2417.48 -> 2417.49; B2S 2027-04-01: 2257.70 -> 2257.71; CS 2027-04-01: 1862.65 -> 1862.64; CS 2027-10-01: 1905.68 -> 1905.67.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Apprentice seniority: artt. 15, 39 of the CCNL of 18 July 2022 (pp. 31, 94) and art. 38 of the ipotesi of 11 February 2025 (p. 34, OCR).

    - Apprentices accrue the level increments at their percentage: art. 15 c. 5 (p. 31 of the CCNL of 18 July 2022) pays 'una retribuzione in misura percentuale e proporzionata all'anzianità di servizio'; art. 38 c. 1 (p. 34 of the ipotesi of 11 February 2025) makes the retribuzione mensile of the minimo contrattuale integrato 'e dai corrispettivi eventualmente spettanti a titolo di aumenti periodici di anzianità'; art. 39 (p. 94 of 2022) owes an increment each biennio of service.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer.

    - Added work_rules.insured_absence.maternity.
    - Added work_rules.insured_absence.injury.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image.

    - The injury rule had no top-up of the INAIL indemnity; added: {"integration_rate": "1", "carenza_rate": "1"}

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto and sick pay against a second research of a separate model session; quotes checked on the source.

    - Comporto of one illness 360 days (12 months of 30 days) and 540 within 36 months, hospital stays left out.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:night], travel.
    - Left out: bands[1:holiday]: quote quote_not_in_file; bands[2:rest_day]: quote quote_not_in_file; bands[3:night_holiday_compensatory_rest]: quote quote_not_in_file; bands[4:sunday]: quote quote_not_in_file; bands[5:sunday]: quote quote_not_in_file; bands[6:night_shift]: quote quote_not_in_file; bands[7:day_shift]: quote quote_not_in_file; bands[8:day_shift]: more day_shift bands the engine cannot tell apart; bands[9:day_shift]: quote quote_not_in_file.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (Art. 15, Inquadramento e trattamento retributivo, PDF p. 50): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant EDR = false: EDR corrisposto in aggiunta alla retribuzione mensile contrattuale e non compreso nel minimo contrattuale integrato percentualmente ridotto: dovuto intero.
    - Clause: 5. L’apprendista viene inquadrato nella categoria corrispondente alla qualifica-
    zione da conseguire al termine dell’apprendistato con una retribuzione in mi-
    sura percentuale e proporzionata all’anzianità di servizio.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: quote skipped; bands[1:holiday]: quote skipped; bands[2:rest_day]: quote skipped; bands[3:night_holiday_compensatory_rest]: quote skipped; bands[4:sunday]: quote skipped; bands[5:sunday]: quote skipped; bands[6:night_shift]: quote skipped; bands[7:day_shift]: quote skipped; bands[8:day_shift]: quote skipped; bands[9:day_shift]: quote skipped.
    - The hourly divisor is 168.60 (art. 38 c. 2), not the unsourced 173.33; the holidays on a Sunday follow art. 27 c. 36.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Rules cited from consulting sites moved to signed texts or official tables of the signatories; quotes located by sha256 and page by a pi job.

    - Corrected: festivo overtime 60% (was 50%); leave 20 days up to 3 years then +1 a year up to 24 on a five-day week (was 26 for everyone).
    - 34 provenance blocks moved to signed sources.
    - Left as they were (2): /work_rules/time_supplements/overtime_bands[2]/provenance, /work_rules/leave_rules/provenance

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Leave on a six-day week, art. 31 and dichiarazione a verbale n. 3 (CNEL 221685, pp. 76-77).

    - Six-day week: 24 days up to 3 years, up to 26; the leave_six_day_week limitation is removed.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The termination notice of art. 26, from a proposal by gpt-6-sol on the 2025-2027 integral text and the signed CCNL of 11 February 2025.

    - The bands, the 8-day term of the pension-eligible worker, the halving and the start match the text layer of PDF pp. 83-84.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** How long the maternity top-up lasts: Art. 20, comma 2, PDF p. 47 (page image).

    - The file counted 150 days of leave, which the clause does not say: "Durante il periodo di congedo obbligatorio di maternità": the compulsory leave, with no length of its own.
    - The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The working week and the hourly divisor, PDF pages 85 and 87 (testo integrale of 2025), on the page images.

    - The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 38 hours.

??? note "Controllo 2026-12-29: claude-opus-5-6"
    **Ambito:** Supplementary pension and increments of the workers hired from 2020: arts. 15, 39 and 46 and the protocol on pay (PDF pp. 39-42, 98-100, 109-111), the agreement of 28 September 2026, the note informative of Fopen and Pegaso.

    - The file held no pension fund: a member of Fopen or Pegaso had neither the employer share nor the withholding.
    - A member hired from 2020 was paid the two-yearly increments, which art. 39 c. 5 replaces with yearly amounts to the fund unless the worker opts for the increments.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `QS` | Senior Quadro | € 4,399.12 | 2027-10-01 |
| `Q` | Quadro | € 3,947.61 | 2027-10-01 |
| `ASS` | Senior Senior Specialist Area | € 3,484.41 | 2027-10-01 |
| `AS` | Senior Specialist Area | € 3,261.28 | 2027-10-01 |
| `A1S` | Area 1 Senior | € 3,124.14 | 2027-10-01 |
| `A1` | Area 1 | € 2,980.97 | 2027-10-01 |
| `BSS` | Area B Senior Senior | € 2,838.72 | 2027-10-01 |
| `BS` | Area B Senior | € 2,717.72 | 2027-10-01 |
| `B1S` | Area B1 Senior | € 2,589.64 | 2027-10-01 |
| `B1` | Area B1 | € 2,473.33 | 2027-10-01 |
| `B2S` | Area B2 Senior | € 2,309.87 | 2027-10-01 |
| `B2` | Area B2 | € 2,149.26 | 2027-10-01 |
| `CS` | Area C Senior | € 1,905.67 | 2027-10-01 |
| `C1` | Area C1 | € 1,724.71 | 2027-10-01 |

## Semplificazioni note

### Di questo contratto

Ogni voce è un limite noto del modello. Un limite aperto che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento di ogni risultato a cui si applica (`open_limitation`); il risultato elenca quelli che lo riguardano in `assurance.limitations`.

Nessuna semplificazione registrata.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.contratticcnl.it/elettrico/tabelle-retributive/ | tabella_retributiva | 2025-02-11 | [↗](https://www.contratticcnl.it/elettrico/tabelle-retributive/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=92 | tabella_retributiva | 2025-02-11 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=92) |

??? note "Note di copertura"
    Salary model is split. base_salary = paga base (time-series, 4 tranches from the 2025-02-11 renewal); fixed_allowances = EDR (Elemento Distinto della Retribuzione) frozen at EUR 10.33/month since 1988, same for all levels.
    
    hourly_divisor 173.33 as stated by the contract (40h/week statutory base: 40 x 52 / 12). Actual weekly hours are 38 (non-shift) or 40 (shift); the divisor is contractually fixed on the 40h base.
    
    Seniority cadence 24 months (biennale), maximum 5 scatti (10 years of service per contract text). Amounts vary by level (kitech.it, April 2026).
    
    APPRENTICESHIP (Art. 15 CCNL 2025-02-11, apprendistato professionalizzante). Three tracks by qualification group. Gruppo C (dest CS, 36m): yr1=86%, yr2=90%, yr3=96%, then 100%. Gruppo B excl. BSS (dest B1, 36m): same progression. BSS + Gruppo A (dest BSS and A1, 24m): yr1=86%, yr2=96%, then 100%. Source: Art. 15 para.5 table (CCNL full text PDF filctemcgil.it, 2025-02-11). Note: only the four qualification levels explicitly cited in Art.15 (CS, B1, BSS, A1) are modelled; S-suffix variants (B1S, A1S, etc.) are senior-grade levels not addressed in the apprenticeship article.
    
    APR 2027 VALUES: confirmed via parametric derivation. The CCNL elettrici system applies a fixed valore-punto increase each tranche (same absolute amount per parametro per tranche). Apr 2026 and Apr 2027 increments are equal across all 14 levels (ratio=1.000 verified); A1S reference level gets +65.50 EUR matching the search-confirmed '+65 EUR average TEM' for Apr 2027 (fiscoetasse.com, pmi.it). October 2027 values verified against contratticcnl.it (all 14 levels match).
    
    Workers covered: approximately 63,000 in 687 companies (Enel SpA, Terna SpA, GSE, Sogin, Energia Libera and affiliated). Agreement signed 2025-02-11; valid until 2027-12-31.
    
    INPS rates from 2026-industria.json (industria sector, 50 employees tier). IRPEF 2026 brackets applied (L. 199/2025).
    
    COMPORTO (Art. 21 cc. 1-2, CCNL 11 febbraio 2025 (CNEL K051), PDF p. 49, https://pub-44429b7b330a431e94aea589bd6b8bed.r2.dev/K051/221685.pdf, sha256 6e317dea1b74d55618e655abc6477c5e006fbf960c2cacb8dc37ad61218ce8e3): 'il lavoratore, non in prova, ha diritto alla conservazione del posto per un periodo di 12 mesi. Si considera prosecuzione del periodo di malattia quella che intervenga non oltre 30 giorni dalla cessazione della malattia precedente'; 'raggiunga il limite di 18 mesi di assenza [...] entro l'arco massimo di 36 mesi consecutivi. Nel computo dei predetti limiti non si tiene conto dei periodi di degenza ospedaliera'. Modelled as max_duration_days 360 and sickness_rules.comporto_windows (540 days within 36 months, hospital stays left out); months of 30 days as the article states. The 32 months of the named serious illnesses and the apprentice and fixed-term limits are not modelled.
    
    TERMINATION NOTICE (art. 26 of the CCNL 2025-2027): 1, 3, 4 months up to 2, 10, over 10 years; resignation at half; 8 calendar days (4 on resignation) for a worker meeting the old-age pension requirements (role old_age_pension_eligible); from the next 16th or 1st.
    
    contratticcnl.it shows data alignment errors for BSS, BS, B1 in the April 2026 and April 2027 columns; kitech.it April 2026 values used as authoritative for all 14 levels.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/elettrico-elettricita-futura.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/elettrico-elettricita-futura.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/elettrico-elettricita-futura.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/elettrico-elettricita-futura.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/elettrico-elettricita-futura/example.py"
```
