# Registro tecnico: CCNL per i lavoratori addetti all'industria orafa, argentiera e della gioielleria (Federorafi)

| | |
|---|---|
| **Codice CNEL** | `C021` |
| **Settore** | industria |
| **Famiglia** | `metalmeccanica` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2026-02-10 |
| **Lavoratori** | 14.074 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 13 su 100 |

[← Scheda del contratto](../orafi-argentieri-industria-federorafi.md)

??? note "Firmatari"
    - Federorafi
    - Fim-Cisl
    - Fiom-Cgil
    - Uilm-Uil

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
| **Provenienza delle regole** | 46 verified / 32 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-02-10 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2028-06-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Disciplina speciale Parte prima, Art. 12 - Gratifica natalizia (operai); also Parte terza Art. 8 - Tredicesima mensilità, p. 93 (p. 85): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell’anno, il lavoratore ha diritto a tanti dodicesimi della gratifica natalizia quanti sono i mesi di anzianità di servizio presso l’azienda. La frazione di mese superiore ai 15 giorni viene considerata a questi effetti come mese intero.". Match: more_than 15.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** Minimum pay from 1 October 2026 against the table of the signed 2026 renewal (scanned page 4 read as an image, checked against the FIOM-CGIL table of the same amounts). AI review only.

    - Added the minimums of 01/10/2026, 01/06/2027 and 01/06/2028 for levels 2 to 7 (7Q as 7); each equals the minimum of June 2025 plus the increment of the table 'Incrementi mensili' on the same page (2ª: 1574,39 + 42,85 = 1617,24).
    - Limitation renewal_2026_tables resolved.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 9 values found verbatim on the cited pages and marked verified; 21 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (disciplina apprendistato, art. 6, PDF p. 119): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant IND_FUNZIONE = false: La retribuzione dell’apprendista è il minimo contrattuale del livello progressivo; qualifiche conseguibili solo dalla 3a alla 6a categoria: livello 7 e quadri 7Q non apprendibili.
    - apprenticeship_pct_relevant IND_FUNZIONE_QUADRI = false: La retribuzione dell’apprendista è il minimo contrattuale del livello progressivo; qualifiche conseguibili solo dalla 3a alla 6a categoria: livello 7 e quadri 7Q non apprendibili.
    - Clause: Il livello di inquadramento iniziale del lavoratore sarà inferiore di due livelli rispetto a quello di
destinazione. La retribuzione sarà corrispondente a quella minima contrattuale prevista per il livello
iniziale di inquadramento. Trascorso un terzo del periodo di apprendistato la retribuzione e
l’inquadramento saranno corrispondenti a quella minima contrattuale prevista per il livello superiore

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night_shift], bands[2:night], bands[3:night_shift], bands[4:holiday], bands[5:sunday], bands[6:rest_day], travel.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text.

    - Art. 6, Parte prima (pp. 80-81) and Parte terza (p. 91): 'prime due ore 25%, ore successive 30%', with overtime 'contenuto in due ore giornaliere e otto settimanali'. OT_DIURNO_EXTRA had a weekly threshold of 8, which the engine read as 8 hours worked in the week (30% from the first overtime hour). The two hours are daily: the band now has hour_threshold_per_day 2 and no weekly threshold.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The night, holiday and Saturday overtime bands against art. 6 of the signed text.

    - Art. 6, Parte prima (PDF pp. 80-81) and Parte terza (p. 91), and the single article of the renewal of 23 December 2021 from 1 January 2022 (p. 14, read by OCR): overtime 25% for the first two hours and 30% after, work between 22 and 6 20% in rotating shifts and 30% outside them, holiday 45% (Parte terza 50%), holiday overtime 55%. No rate for night overtime and no clause on cumulation.
    - OT_NOTTURNO 0.50 had no source in the text (it matches the metalmeccanico table, not this one). Replaced by the overtime premium plus the 22-6 premium, by the turnista column: 55% and 60% past the second daily hour outside shifts, 45% and 50% in rotating shifts. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading); the reading of the higher premium alone (30%, or 20%) is the alternative, and the combined holiday-overtime row (55% < 25% + 45%) is the counterpoint, recorded in the provenance.
    - OT_FESTIVO 0.55 confirmed and sourced; it now also applies to Sunday overtime (art. 5: the Sundays are festivi), which the engine otherwise paid with the weekday bands.
    - Art. 6 (p. 81; Parte terza p. 91; renewal 2021 pp. 14-15): in a Monday-to-Friday week the Saturday overtime is paid 40% 'per tutte le ore lavorate nella giornata del sabato'. The bundle had no Saturday band, so the engine paid it with the weekday bands (25%): added OT_SABATO 0.40 (saturday kind).
    - Night-holiday overtime has no band (the text prints none); such an event still needs an explicit multiplier.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Whether the coverage notes say that night-holiday overtime is left to the caller.

    - Art. 6 (PDF pp. 80-81) prints overtime 25%/30%, 22-6 work 30% (20% in rotating shifts), holiday 45% and holiday overtime 55%, and no row for night holiday overtime. The bundle rightly holds no night_holiday band, but only the review of the overtime rates said so: added an info note on the overtime capability that the text is silent and the caller states the multiplier.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of Parte prima art. 7 (renewal of 10 February 2026) and Parte terza art. 11 (CCNL of 18 May 2017).

    - The notice was not encoded; the renewal of 2026 sets the operai notice in working days and the sickness and injury suspend a dismissal notice only.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** The daily hour threshold of the overtime bands: which hours of the day it counts.

    - Overtime is the work 'eseguito dopo l'orario giornaliero' and row a) pays 25% for the 'prime due ore' and 30% for the 'ore successive' (2017 text, p. 81; art. 5 ter of the 2026 renewal, p. 19, read on the page): the hours of a day. The engine now places them from the events of the day; the notes that called the tier unpaid are corrected.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Cometa: art. 44 of the renewal of 23 December 2021 (p. 8, page image) and of the 2017 text (PDF pp. 69-70), with the fund's nota informativa Parte I and its vademecum for the employers, October 2026 (pp. 10-12).

    - The fund was not modelled: employer 2% (2.2% under 35), worker 1.2%, and the one-off fee of 5.16 EUR each of art. 44.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The passages from the second to the third category by the months at it (art. 4 C, points II and III, PDF pp. 37-38), and the two renewals for a change of them.

    - A worker past the months of a passage was paid at the level before with no word on it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The tables of December 2024 and June 2025 come from the CCNL of 23 December 2021, signed before the window: no 5% tax before October 2026.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - The three special parts give the divisor 173 for the hour. In parts II and III charging the hours of the missed day is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `7Q` | Level 7Q — top-level quadri | € 2,624.22 | 2028-06-01 |
| `7` | Level 7 — quadri with significant managerial functions | € 2,624.22 | 2028-06-01 |
| `6` | Level 6 — employees with managerial functions or specialist technicians | € 2,413.48 | 2028-06-01 |
| `5S` | Level 5 Superior — workers with qualified executive autonomy | € 2,245.12 | 2028-06-01 |
| `5` | Level 5 — highly specialised workers and white-collar employees | € 2,103.47 | 2028-06-01 |
| `4` | Level 4 — specialist workers and qualified employees | € 1,968.91 | 2028-06-01 |
| `3` | Level 3 — skilled workers and employees | € 1,892.24 | 2028-06-01 |
| `2` | Level 2 — general workers and clerical employees | € 1,717.48 | 2028-06-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.uilmnazionale.it/wp-content/uploads/2022/01/20211223-CCNL-Orafi-ipotesi-di-rinnovo-apprendistato-firmato.pdf | altro | 2021-12-23 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2022/01/20211223-CCNL-Orafi-ipotesi-di-rinnovo-apprendistato-firmato.pdf) |
| https://www.fim-cisl.it/wp-content/uploads/2021/03/CCNL-orafi-argentieri-18-5-2017.pdf | altro | 2017-05-18 | [↗](https://www.fim-cisl.it/wp-content/uploads/2021/03/CCNL-orafi-argentieri-18-5-2017.pdf) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=51 | tabella_retributiva | — | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=51) |

??? note "Note di copertura"
    SALARY MODEL: conglobated (table minimum inclusive of contingenza and EDR). Source: CCNL 2021 PDF (UILM, signed 23/12/2021), pay tables pp. 4-5. Three tranches from primary source (Jun 2022, Jun 2023, Dec 2024); fourth tranche (Jun 2025) from kitech.it (secondary).
    
    LEVEL 1a REMOVED from 1 June 2022. Art. 4 of the 2021 renewal: workers at level 1a are reclassified to level 2a. The minimum active level post-June 2022 is level 2 (formerly 2a, €1363.86/month). Source: CCNL 2021 PDF Art. 4.
    
    HOURLY DIVISOR 173: confirmed by three independent primary sources — (1) CCNL 2021 PDF Annex 9 apprenticeship ('divisore 173'); (2) CCNL 2017 PDF Art. parental leave ('un centosettantreesimo 1/173'); (3) back-calculation on level 7a tables: 2083.89 / 173 = 12.05 EUR/h.
    
    ADDITIONAL MONTHS: 13 (tredicesima). Source: CCNL 2021 PDF, Annex 9 Art. 7 which refers to the CCNL provisions on the tredicesima.
    
    SENIORITY INCREMENTS: primary source — CCNL 2017 PDF (draft agreement 18/05/2017), General Provisions Section Three 'Aumenti Periodici di Anzianità', 'Valori mensili in vigore dal 1° gennaio 2002'. Confirmed: biennial cadence (24 months), maximum 5 bienniums per category. The 2021 renewal did not modify the increment amounts (not mentioned in the renewal economic clauses). Level Superior (5S) increment = 32.43 EUR confirmed from primary source — value 13.43 on secondary aggregators is incorrect. 7Q increment = 40.96 assumed equal to 7a (no explicit distinction in primary source).
    
    APPRENTICESHIP: three-period percentage (85%/90%/95%), standard duration 36 months. Primary source: CCNL 2021 PDF Annex 9 'Apprendistato professionalizzante'. Art. 4 Annex 9: 85% (months 1-12), 90% (months 13-24), 95% (months 25-36). Divisor 173 confirmed in the same Annex. The 36 months are stated as maximum duration; shorter individual contracts would pro-rate the bands — modelled as a fixed standard track (full 36 months).
    
    RENEWAL 2026 (ipotesi signed 10/02/2026, art. 47, p. 4): the minimums from 01/10/2026, 01/06/2027 and 01/06/2028; the 2021 tables govern until 30/09/2026. The agreement (p. 3) raises a year's minimums further when the IPCA adjustment exceeds its increments: the printed minimums are modelled. The welfare credit of art. 5 (200 EUR a year, 220 from 2028) is a benefit in kind outside the pay. The 2002 seniority increments and the function allowances of levels 7 and 7Q are not changed by the renewal.
    
    JUNE 2025 TRANCHE: values confirmed by two independent secondary sources — kitech.it (category 51) and ilccnl.it (tabelle retributive page, 2025-06-01 data). Both show identical amounts: 2=1574.39, 3=1734.59, 4=1804.87, 5=1928.22, 5S=2058.07, 6=2212.40, 7=2405.58, 7Q=2405.58. 10.54% increase consistent with IPCA+TEM mechanism in Art. 3 CCNL 2021. Cross-confirmed by FIOM-CGIL announcement (fiom-cgil.it, Jun 2025) citing the same mechanism.
    
    FUNCTION ALLOWANCE levels 7 and 7Q: Level 7=59.39 EUR/month, 7Q=114.00 EUR/month. Confirmed stable since 2017 by studiocerbone.com (tabella retributiva page, data from June 2017 onwards) and kitech.it. The 2021 renewal did not modify these allowances (not mentioned in the economic clauses). CCNL 2021 PDF Art. 4 and Annex 9 confirm the 7Q structure but do not re-state the allowance amounts (unchanged since prior contract).
    
    MINIMUM 7Q equals 7a for all tranches. The CCNL does not publish a separate tabular minimum for the 7Q (Quadri) level: quadri receive the same tabular minimum as 7a workers plus the INDENNITA_FUNZIONE_QUADRI allowance (114.00 EUR/month). This two-part structure (base=7a + separate allowance) is the standard model for quadri levels in Italian industrial CCNLs and is consistent with Art. 44 CCNL 2021 provisions on quadri.
    
    INPS: industry sector rates from contribution/2026/industria.json (existing file reused). Employee 9.19% up to 15 employees, 9.49% above; employer (operai): up to 15 employees 30.68%, 16-50 employees 31.28%, >50 employees 31.58% (impiegati and quadri 28.46%, 29.06%, 29.36%) (review of 2026-10-30)
    
    COMETA: supplementary pension fund (Art. 44 CCNL 2021 PDF). Employer 2.00% (from Dec 2024), employee 1.20%. Not modelled: parameters.employer_funds holds no COMETA fund for this CCNL, so a PensionFundEnrolment in it is rejected; the engine models CCNL pension funds on enrolment (COMETA in metalmeccanico-federmeccanica) (review of 2026-10-30)
    
     Art. 46 (p. 73) and Allegato 9 art. 9 (p. 120) still date the seniority from the qualification, an older wording; either way no increment accrues during the apprenticeship.
    
    NIGHT HOLIDAY OVERTIME. Art. 6 (Parte prima PDF pp. 80-81, Parte terza p. 91, renewal of 23 December 2021 p. 14) prints rates for overtime, work between 22 and 6, holiday work and holiday overtime, and none for overtime worked at night on a holiday; it says nothing on how the holiday-overtime and the night premiums combine. The text is silent, so the bundle holds no night_holiday overtime band and does not derive one: the caller states the amount the employer applies with OvertimeEvent.multiplier, and an event of that kind without it is rejected (MissingRuleError).
    
    TERMINATION NOTICE: Parte prima art. 7 (2026), operai 15, 20, 30 working days; Parte terza art. 11, impiegati and quadri by category and service; Parte seconda (role parte_seconda at 5 and 5S) takes the Parte terza table. Sickness and injury suspend a dismissal notice only. Levels 2 to 5S hold operai and impiegati: Employment.category selects the ladder, and Employment.roles is asked at 5 and 5S. Service under Parte prima counts 50% in Parte seconda and terza: state the seniority start that weighting gives. The working-day indemnity is a 26th (22nd on a five-day week) of the month per day, the CCNL pays the hours missing; the ferie are not moved out of the notice.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/orafi-argentieri-industria-federorafi.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/orafi-argentieri-industria-federorafi.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/orafi-argentieri-industria-federorafi.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/orafi-argentieri-industria-federorafi.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/orafi-argentieri-industria-federorafi/example.py"
```
