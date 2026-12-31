# Registro tecnico: CCNL per i lavoratori addetti alle industrie delle pelli e dei succedanei della pelle (Assopellettieri)

| | |
|---|---|
| **Codice CNEL** | `D111` |
| **Settore** | industria |
| **Famiglia** | `pelli-calzature` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2023-12-22 |
| **Lavoratori** | 29.482 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 28 su 181 |

[← Scheda del contratto](../pelli-cuoio-industria-assopellettieri.md)

??? note "Firmatari"
    - Assopellettieri
    - Confindustria Moda
    - Filctem-Cgil
    - Femca-Cisl
    - Uiltec-Uil

## Copertura

Dal registro delle capacità del motore. Le funzioni che dipendono da un evento e quelle fuori dai dati di ingresso sono uguali per tutti i contratti: vedi la [matrice](../capability-matrix.md).

| | Calcolo di base di un contratto |
|---|---|
| ✅ | Ogni funzione di base si calcola dalle regole e dai dati della richiesta |
| ⏳ | Completo fino alla data scritta in **Limiti**: da lì serve un importo che le parti o gli enti non hanno ancora pubblicato |
| ⚠️ | I dati del contratto lasciano una funzione a metà già oggi: vedi **Limiti** |

| | |
|---|---|
| **Calcolo di base** | ⚠️ |
| **Limiti di questo contratto** | base_salary |

Semplificazioni documentate: 2. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 50 verified / 3 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2023-12-22 |
| **Ultimo controllo** | 2026-12-23 |
| **Ultimo aumento noto** | 2025-12-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-13 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 28 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 72 (PDF p. 106) and art. 101 (PDF p. 137) of the testo definitivo of 22/12/2023, read on the page images.

    - Destination 2 takes the final level from the first period from 1 January 2024.
    - Level 1 has no minimo from 1/12/2024 in the signed table: the 1,345.76 and 1,379.86 of the file are unsourced and stay under the narrowed limitation.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Arts. 79 (PDF p. 121), 87 (p. 126) and 95 (p. 132) of the testo sottoscritto of 22 December 2023, OCR.

    - Art. 79: operai, a fraction of at least two working weeks counts whole (12 days Monday to Saturday); art. 95: impiegati and quadri, at least two weeks. Recorded as accrual_rule_by_category[operaio] and accrual_rule.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Every rule cited from the CNEL PDF 2023/20098, which is a CCNL of UNIPEL, UNILAVORO PMI, FILP and Confsal Fisals, moved to the signed Assopellettieri text CNEL 2023/20201; values read against the scanned pages.

    - Minimi, scatti, 13 monthly pays and apprenticeship periods equal to the signed text.
    - Overtime 27/40/50/70% (was 25/50/60/70%) on the retribuzione normale di fatto over 173; ordinary night 30%, festivo 45%, night festivo 55% added (art. 38, p. 71, read on the page image).
    - Level 1 abolished from 1 January 2024 (art. 48, art. 102): the minimi of December 2024 and 2025 came from the 2023 ipotesi and are removed.
    - Unpaid absences deducted by the hours of the month (art. 46, coefficiente mobile), not 1/26.
    - Declared: fifth week of leave for impiegati and quadri only; ombrelli minimi not held.
    - Ombrelli minimi (art. 101 p. 137) added as the sub-sector 'ombrelli'.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[2:sunday], bands[3:rest_day], bands[5:night_holiday_compensatory_rest], none.shift_work.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[4:night_holiday]: the bundle already has a night_holiday band; travel: kind delegated applied by hand.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The trasferta basis from a pi proposal with its quote checked on the signed text.

    - The file had no travel allowance and no basis for its absence.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The leave of the operai (art. 78) and of the impiegati and quadri (art. 94) against the signed text.

    - Every worker took the fifth week after 96 months; only the impiegati and quadri do.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The level 1 minimo the signed table leaves blank from 1/12/2024, settled by the maintainer decision of 2026-12-05.

    - The level 1 takes the increases of the other levels.

??? note "Controllo 2026-12-13: claude-opus-5-5"
    **Ambito:** The termination notice of artt. 81, 89 and 98, from a proposal by gpt-6-sol on the OCR of the signed definitive text.

    - The quotes of the proposal match the OCR of the signed text (sha256 recorded); the operai tables apply to both causes, the impiegati and intermedi tables to the dismissal only.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Previmoda and Sanimoda, arts. 105 and 106.

    - Neither fund was in the bundle. Art. 105: employer 2.30% from July 2025 plus 0.20% insurance on the ERN (read on the page image: 0,20%, not the 1,20% of the OCR), worker 1.50%. Art. 106: Sanimoda 15 euro from January 2024 plus 2 euro LTC from October 2023, employer only.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The clauses cited from 20098.pdf, a CCNL signed by UNILAVORO PMI, UNIPEL, FILP and CONFSAL, checked against the Assopellettieri definitive text of 22 December 2023.

    - The overtime divisor 173 and the premiums for Sunday, rest-day and night rest-day work (45%, 45%, 55%) are the same in arts. 38, 43 and 44 of the Assopellettieri text; only the citation changes.
    - The Assopellettieri text has no daily travel allowance (art. 50 refunds expenses) and no general shift premium (only Parte Sellerie art. 104, 1.05%): both capability bases become none_in_ccnl.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The Elemento di Garanzia Retributiva of art. 10 of the Assopellettieri definitive text.

    - Art. 10 sets an EGR of 230 euro, raised to 310 from 2024, paid in February for the year before, in twelfths and in proportion to the hours, to workers of firms without second-level bargaining who receive no other individual or collective treatment; the bundle had none.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Arts. 81, 89 and 98 of the official text of 22 December 2023 (PDF pp. 123-124, 128, 133-134, page images) and the ipotesi of 1 March 2021 (pp. 19-20), the notice.

    - Impiegati of levels 5, 4S and 4 beyond ten years had 3 months 15 days of notice; art. 98 says 2 months and a half.
    - Intermedi and impiegati had no resignation notice; the 2021 ipotesi halves the dismissal terms, kept by the worker-favourable reading although the 2023 text omits the sentence.
    - The operai bands of art. 81 match the text: 4, 5, 6 weeks for levels 4 and 4S, 2, 3, 4 for levels 2 and 3.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 31 of the definitive text of 22/12/2023 (PDF p. 55): the notice of a fixed-term worker who resigns before the term.

    - The engine refused the notice on a fixed-term contract; art. 31 applies the notice of arts. 81, 89 and 98 to an early resignation, one working week for the operai.
    - Art. 31 still reads 'confermato il preavviso di una settimana lavorativa come previsto dall'art. 81' while the 2023 art. 81 has tiered weeks: the one week, shorter for the worker who owes it, is taken.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 50 of the definitive text of 22 December 2023 (PDF pp. 83-84), checked against the 2017 renewal (p. 47): the trasferta.

    - The bundle had no trasferta: the hours of travel beyond the working hours now pay 100% of the hourly minimo.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Parte Sellerie art. 104 and Parte generale art. 76 of the definitive text of 22/12/2023 (PDF pp. 117-118, 151-152): the premium of squad work.

    - The 1.05% of the retribuzione di fatto on the hours of squad work of the saddlery was not modelled; now two supplement bands of the subsector sellerie.
    - Art. 76 extends the 1.05% to the discontinuous workers of every sector on rotating shifts over the 24 hours: two bands of the role discontinuo.
    - The 2021 text (art. 104, p. 87) has the same 1.05%.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Previmoda enrolment fee: the fund's nota informativa in force from 1 July 2026 (p. 8) against art. 105 of the CCNL (PDF pp. 154-155, page images).

    - The enrolment fee of Previmoda, 5 EUR of the employer and 5 of the worker, was not modelled; art. 105 is silent on it.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 106 point 1 (PDF p. 155, page image): the fixed terms Sanimoda covers.

    - A fixed term of exactly 12 months owes nothing: the contribution of art. 106 starts 'dal 13mo mese'. The start from the 13th month of a longer term stays unmodelled.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The note 'Mensilizzazione del salario', letters C, E and F, and art. 56 (PDF pp. 116 and 92-93, page images), on the daily quota of a sick or injured day.

    - Letter F names sickness and injury: the quota of the hours of the month is confirmed for them and stated in the sickness rule. No amount changes.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The minimo of level 1 from 1 December 2024, read on the image of the renewal signed on 26 May 2023 (PDF p. 12), and the blank cells of the definitive text (p. 137).

    - The review of 2026-12-05 wrote the two increases of level 1 in the note and not in the data, which stayed at 1,311.66: 1,345.76 from 1 December 2024 and 1,379.86 from 1 December 2025.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Search for the signed text of the renewal of 9 November 2026: the sites of Assopellettieri, Filctem, Femca and Uiltec, and the CNEL archive for D111.

    - No signed text found: the renewal is declared as awaited, no amount is written.
    - The minimi are those of December 2025 and are too low from December 2026.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: the rate table of art. 38 (PDF p. 71) and arts. 43 and 44 (PDF p. 76), page images.

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 50% by day, 70% at night.
    - The ordinary hours of that Sunday were paid a second time on top of the monthly pay: art. 43 gives 'oltre alla paga normale, la maggiorazione' and another day of rest, and the monthly pay is the 'paga normale' of a week worked.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 36 A (PDF p. 66): the hours of the full-time day, for an absence of less than a day.

    - The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `6` | Level 6 — top-level quadri and sector executives | € 2,412.21 | 2025-12-01 |
| `5` | Level 5 — white-collar employees with managerial functions and specialist technicians | € 2,185.24 | 2025-12-01 |
| `4S` | Level 4 Super — technicians and white-collar employees with advanced duties | € 2,047.33 | 2025-12-01 |
| `4` | Level 4 — highly specialised workers | € 2,000.26 | 2025-12-01 |
| `3` | Level 3 — specialist workers | € 1,911.70 | 2025-12-01 |
| `2` | Level 2 — skilled workers | € 1,814.00 | 2025-12-01 |
| `1` | Level 1 — general workers (classification removed from 31/12/2023; table pay retained as apprenticeship reference Art. 55) | € 1,379.86 | 2025-12-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

!!! warning "pelli-cuoio-industria-assopellettieri/renewal_2026_2029 · base_salary · effetto sugli importi: yes · awaiting_publication"
    RENEWAL 2026-2029: Assopellettieri, Filctem, Femca and Uiltec signed an ipotesi on 9 November 2026, 1 April 2026 to 31 March 2029, which raises the minimi in three steps, the first in December 2026 (joint press release of the three unions, 10 November 2026, https://uiltec.it/wp-content/uploads/2026/11/com-st-ccnl-pelli-10_11_2026.pdf, sha256 7d18beb3629277dec5fcab02ef99d51174de403231ac42793522535808c83338). The signed text was not published when this ruleset was checked (23 December 2026): the CNEL archive for D111 stops at the CCNL of 26 May 2023, and the pages of the parties hold no copy. The minimi here are those of December 2025, so a pay from December 2026 is too low. Other clauses (leave, permits, time bank, welfare, funds) change too and are not modelled.

    **Quando:** si applica `base_salary`; dal 2026-12-01.

    **Come si risolve:** Read the signed ipotesi of 9 November 2026 when the parties or the CNEL publish it: minimi of pelletteria and ombrelli from December 2026, then every other clause it changes, with page and hash.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "pelli-cuoio-industria-assopellettieri/ombrelli_minimi · base_salary · effetto sugli importi: yes · chiuso con una nostra scelta"
    OMBRELLI (Art. 101, PDF p. 137): the ombrelli and ombrelloni sector has its own minimi, base_salary_by_subsector 'ombrelli' (EmployerProfile.subsector); the table has no level 4S, which keeps the pelletteria minimo.

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved: ombrelli table as a sub-sector (review of 2026-12-04).

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| CCNL pelli e succedanei, ombrelli e ombrelloni (Assopellettieri, Filctem, Femca, Uiltec), testo definitivo 22/12/2023 | cnel | 2023-12-22 | [↗](https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2023//20201.pdf) |

??? note "Note di copertura"
    SALARY MODEL: conglobato (table pay inclusive of base pay, former contingenza, E.d.r.). Art. 32 CCNL (CNEL PDF): 'Sono conglobati in un unica voce denominata Retribuzione tabellare i seguenti istituti: paga base, ex indennita di contingenza, E.d.r.' PELLETTERIA table with 7 levels and 4 tranches (Apr 2023, Dec 2023, Dec 2024, Dec 2025) from primary source CNEL PDF Art. 32.
    
    HOURLY DIVISOR 173: Art. 35 CCNL (CNEL PDF): 'La retribuzione e oraria e si ottiene dividendo la retribuzione mensile per 173'.
    
    ADDITIONAL MONTHS 13: tredicesima (thirteenth month). Source: ANCL summary CCNL D111.
    
    SENIORITY INCREMENTS: Art. 54 CCNL (CNEL PDF). 'quattro aumenti biennali periodici di anzianita' — 24-month cadence, maximum 4. Per-level amounts from Art. 54 CNEL PDF table.
    
    APPRENTICESHIP: Art. 55 CCNL (CNEL PDF). Under-classification model, maximum duration 36 months. Six distinct tracks (one per destination level) with specific pay progression for each level, as per Art. 55 table. Special note for level 2: 'Gli apprendisti con destinazione finale al secondo saranno inquadrati al livello di destinazione finale con decorrenza dall'inizio del secondo periodo di apprendistato' (from month 11 onwards at level 2).
    
    INPS: industry sector rates from 2026-industria.json (existing file reused). Employee 9.19% up to 15 employees, 9.49% above; employer (operai): <=15 employees 30.68%, 16-50 employees 31.28%, >50 employees 31.58% (impiegati and quadri 28.46%, 29.06%, 29.36%). (review of 2026-10-30)
    
    LEVEL 6Q: not present in the CCNL table of the CNEL PDF (August 2023). Excluded from the model.
    
    APPRENTICE SENIORITY (Art. 72 E, PDF p. 106, CNEL archive https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2023//20201.pdf, sha256 f81f9d1fb9118271af0d597ec48802c931af6f063e8ae16c89f90fe1cc4ca954, scanned page): 'L'intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell'anzianità aziendale, anche ai fini degli aumenti periodici di anzianità: tali aumenti saranno corrisposti nelle misure previste dal livello di appartenenza': seniority_increments.apprentice_level_amount.
    
    TERMINATION NOTICE (artt. 81, 89, 98 of the CCNL of 26 May 2023, definitive text 22 December 2023): operai of levels 4 and 4S 4, 5, 6 weeks, of levels 2 and 3 2, 3, 4 weeks, up to 5, 10, over 10 years of service, from any day, for dismissal and resignation; intermedi (role 'intermedio') of levels 5, 4S, 4 one month and a half, 2, 2 and a half; impiegati of level 6 (and quadri) 2, 3, 4 months, of levels 5, 4S, 4 one month and a half, 2, 3 and a half, of levels 3 and 2 1, 1 and a half, 2, from the middle or the end of the month, dismissal only: their resignation is not stated.
    
    LEVEL 1 (testo definitivo 22/12/2023, CNEL 20201, https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2023//20201.pdf, sha256 f81f9d1fb9118271af0d597ec48802c931af6f063e8ae16c89f90fe1cc4ca954): level 1 is no longer a classification level for permanent workers (art. 102), but art. 72 (PDF p. 106) keeps 'due livelli sotto quello di destinazione finale' in the first period, so an apprentice destined to the 3rd starts at level 1; apprentices destined to the 2nd 'dal 01 gennaio 2024 saranno inquadrati al livello di destinazione finale sin dal primo periodo' (modelled). The pelletteria table (art. 101, PDF p. 137) gives level 1 only up to 1,311.66 from 1/12/2023 and leaves the columns from 1/12/2024 and 1/12/2025 blank: the 1,345.76 and 1,379.86 of the renewal signed on 26 May 2023 are not in this text, and pay the first period of an apprentice destined to the 3rd. The level 1 follows the increases of the other levels (+34.10 a tranche): 1,345.76 from 1/12/2024 and 1,379.86 from 1/12/2025 (maintainer decision of 2026-12-05). Source of both amounts: the renewal signed on 26 May 2023 (CNEL 20042, PDF p. 12).
    
    LEAVE BY CATEGORY (Art. 78 c. 1, PDF p. 120; Art. 94 c. 1, PDF p. 130): the operai have four weeks a year; the impiegati and quadri four weeks up to eight years of service and five weeks beyond. Modelled: the operai keep 20 days (leave_rules), the impiegati and quadri take 25 after 96 months (leave_rules_by_category).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/pelli-cuoio-industria-assopellettieri.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/pelli-cuoio-industria-assopellettieri.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/pelli-cuoio-industria-assopellettieri.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/pelli-cuoio-industria-assopellettieri.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/pelli-cuoio-industria-assopellettieri/example.py"
```
