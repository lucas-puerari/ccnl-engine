# Registro tecnico: CCNL Metalmeccanici Piccola Industria (CONFIMI IMPRESA MECCANICA)

| | |
|---|---|
| **Codice CNEL** | `C01A` |
| **Settore** | metalmeccanico |
| **Famiglia** | `metalmeccanica` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2026-08-06 |
| **Lavoratori** | 34.141 |
| **Versione delle regole** | `2025.1` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 18 su 275 |

[← Scheda del contratto](../metalmeccanico-confimi-pmi.md)

??? note "Firmatari"
    - CONFIMI IMPRESA MECCANICA
    - FIM-CISL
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

Semplificazioni documentate: 2. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 49 verified / 22 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-08-06 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2028-06-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 38 - Tredicesima mensilità (p. 119): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell'anno il lavoratore, ha diritto a tanti dodicesimi dell'ammontare della tredicesima mensilità quanti sono i mesi di anzianità di servizio presso l'azienda. La frazione di mese superiore ai 15 giorni va considerata a questi effetti come mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 6 values found verbatim on the cited pages and marked verified; 30 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 24 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Replaced the flat 60%/75% rates with the treatment chain of art. 48: 100% then 80% by seniority, comporto breve over three years, 61-day restart, short-absence cuts and the hospital top-up.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night_early], bands[1:night].
    - Left out: bands[2:night_shift]: quote quote_not_in_file; travel: kind quotas applied by hand; none.shift_work: skipped.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Travel allowance of art. 7 and the shift column of art. 27: night shift and night holiday bands.

    - Art. 7 (CCNL 2021, PDF pp. 62-63): 45,16 / 12,37 / 20,43 from 1 June 2021; agreement of 14 June 2024 (p. 3): 46,47 / 13,28 / 24,15; agreement of 28 October 2025 (scanned, p. 2): 52,00 / 13,89 / 25,26 from 1 June 2026.
    - The allowance is out of every institute (p. 62): tfr_base none. The ipotesi of 6 August 2026 announces IPCA-NEI updates of the allowance, not yet amounts.
    - Art. 27 (CCNL 2021, PDF p. 135): the column a turni pays the ordinary night 25% before and after 22 (night_shift); notturno e festivo 60% / 55% a turni, with riposo compensativo 35% / 30% a turni.
    - Art. 27 overtime, column a turni: night 40% for the first two hours and 45% after, holiday night beyond 8 hours 65% (PDF pp. 135-136); the existing night and holiday-night overtime bands now apply to the workers not on shifts.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** The column 'Minimo 01/11/2025' of the art. 36 table of the ipotesi di rinnovo economico of 28 October 2025 (PDF p. 1, scan, OCR checked against the image).

    - The minimi of 1 November 2025 (2ª 1775.80 ... 9ª 3063.66) cover January to May 2026; added as base_salary periods until 1 June 2026, the quadri at the minimo of their categoria.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Art. 48 of the CCNL 2021 (PDF pp. 172-175) and of the ipotesi 6 agosto 2026 (pp. 16-19).

    - Art. 48: the comporto prolungato (274/411/548 days) for one continuous illness with at most one return of 61 days, two illnesses of 91 days or more, or a running illness of 91 days or more; modelled as cumulation.prolonged.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of art. 68 of the CCNL of 7 June 2021, unchanged by the renewals to 2026.

    - Art. 68 (pp. 214-215): the notice was not encoded; every day without work suspends it, now the sickness, injury, ferie and unpaid absences the engine knows.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** The daily hour threshold of the overtime bands: which hours of the day it counts.

    - Row g) (p. 135) pays the turnisti 40% for the 'prime 2 ore' of night overtime and 45% for the 'ore successive'; overtime is the work past the weekly or the agreed daily schedule and is kept within two hours a day: the two hours are read per day and the engine now places them from the events of the day. Daytime overtime is a flat 20%, with no daily tier.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The passages from the second to the third category by the months at it (art. 10 B, points II and III, PDF p. 112), and the agreement of 6 August 2026 for a change of them.

    - A worker past the months of a passage was paid at the level before with no word on it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: Art. 27, rows d), f) and m), PDF pp. 135-136, and art. 29, PDF p. 138 (page images).

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days, and the table has rows of its own for the festive overtime with a compensatory rest: 35% by day, 55% at night, 50% at night in shifts.
    - The ordinary hours of that Sunday had no rate and stopped the run: row d) pays them 10%.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 47, Infortuni sul lavoro e malattie professionali; art. 48, Trattamento economico, PDF pp. 170-171, 173-175, on the page images: the pay of a work injury.

    - Art. 47 brings the pay of a work injury to the whole net pay and has the firm advance the INAIL indemnity: neither was in the file, and a work injury was paid the measures of the law alone.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - Art. 34: for the contract institutes the hour is the month divided by 173. The text states no separate rule for a missed day: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `9Q` | Category 9Q — senior quadro (senior management), with funzione quadro allowance | € 3,272.42 | 2028-06-01 |
| `9` | Category 9 — expert specialist, senior impiegato direttivo; includes elemento retributivo | € 3,272.42 | 2028-06-01 |
| `8Q` | Category 8Q — quadro (middle management), with funzione quadro allowance | € 2,943.48 | 2028-06-01 |
| `8` | Category 8 — senior specialist or impiegato direttivo; includes elemento retributivo | € 2,943.48 | 2028-06-01 |
| `7` | Category 7 — expert specialist, university-level role or equivalent experience | € 2,706.26 | 2028-06-01 |
| `6` | Category 6 — senior specialist, team coordinator or technical reference | € 2,521.94 | 2028-06-01 |
| `5` | Category 5 — highly skilled worker, autonomous complex tasks | € 2,351.35 | 2028-06-01 |
| `4` | Category 4 — specialist worker, complex independent operations | € 2,195.29 | 2028-06-01 |
| `3` | Category 3 — skilled worker, qualified operations | € 2,103.44 | 2028-06-01 |
| `2` | Category 2 — semi-skilled worker, standard repetitive operations | € 1,896.80 | 2028-06-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "metalmeccanico-confimi-pmi/overtime_shift_column · overtime · effetto sugli importi: unknown · chiuso con una fonte"
    WORK RULES (Art. 27, CCNL 2021 PDF pp. 135-136): overtime 20% by day, night 50% (shift workers 40% for the first two hours and 45% after), holiday 55%, holiday night beyond 8 hours 75% (shift workers 65%); OvertimeEvent.in_periodic_shift chooses the column. Ordinary night 25% until 22 and 35% after (shift workers 25%), holiday 55% and 10% with a compensatory rest day, night holiday 60% / 55% on shifts, 35% / 30% with a compensatory rest day. The overtime with a compensatory rest day (letters f and m: 35%, 55% / 50% on shifts) has no work kind of its own: the caller states it as OvertimeEvent.multiplier.

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved: the shift column as overtime bands with shift_workers and the night shift supplements (review of 2026-11-28); the compensatory-rest overtime by OvertimeEvent.multiplier.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: Art. 9 models professional apprenticeship pay by category and training term, not the separate classification in the third period. For a shorter term (e.g. qualifying prior service or education, or simple assembly), state both programme_months and training_ends_on. After qualification, supply step-eligible service separately from apprenticeship months. The earlier category 1 and distinct quadro tracks are not modeled.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=445 | tabella_retributiva | 2025-10-28 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=445) |
| https://www.consulentidellavoro.ts.it/index.php/circolari-e-news/172-tabelle-stipendi-ccnl-metalmeccanica-confimi-pmi-aggiornamento-2026-2027-2028 | tabella_retributiva | 2025-10-28 | [↗](https://www.consulentidellavoro.ts.it/index.php/circolari-e-news/172-tabelle-stipendi-ccnl-metalmeccanica-confimi-pmi-aggiornamento-2026-2027-2028) |
| https://www.fim-cisl.it/2025/10/29/metalmeccanica-piccola-industria-firmato-il-rinnovo-del-ccnl-confimi/ | altro | 2025-10-28 | [↗](https://www.fim-cisl.it/2025/10/29/metalmeccanica-piccola-industria-firmato-il-rinnovo-del-ccnl-confimi/) |
| https://www.direzionelavoro.it/sites/default/files/files_pubblici/Accordo%20C01A%20CONFIMI.pdf | altro | — | [↗](https://www.direzionelavoro.it/sites/default/files/files_pubblici/Accordo%20C01A%20CONFIMI.pdf) |

??? note "Note di copertura"
    CONGLOBATED MODEL (levels 2-7): base_salary = total minimo tabellare per the CONFIMI table (paga base + contingenza + EDR all consolidated). fixed_allowances is empty for levels 2-7.
    
    ELEMENTO RETRIBUTIVO (levels 8, 9, 8Q, 9Q): per the official CNEL/CONFIMI text, categories 8 and 9 carry an 'elemento retributivo' of EUR 59.39/month fixed alongside the minimo. Modelled as a fixed_allowance with code ELEMENTO_RETRIBUTIVO.
    
    FUNZIONE QUADRO (levels 8Q, 9Q): quadri in cat.8 receive EUR 49.06/month and in cat.9 EUR 69.72/month as 'funzione quadro'. Modelled as fixed_allowance FUNZIONE_QUADRO. Amounts treated as perpetual; future tranche indexation not sourced.
    
    CATEGORY ELIMINATION: Art. of the CCNL eliminated Category 1 from 2022-01-01; workers formerly in cat.1 automatically moved to cat.2. This JSON models levels 2-9 (plus 8Q/9Q) as in force from 2026-06-01.
    
    SALARY TRANCHES: the October 2025 renewal schedules the first increase at 2026-06-01 (no tranche at signature). Three tranches modelled: 2026-06-01, 2027-06-01, 2028-06-01.
    
    HOURLY DIVISOR: 173 hours/month (40 h/week x 52/12). Confirmed by kitech.it and the official CCNL text for calculation of hourly pay.
    
    MONTHLY PAYMENTS: 13 (tredicesima only). Source: ilccnl.it and official CNEL PDF.
    
    SENIORITY: 5 biennali. Amounts from the official CNEL C01A text: cat.2=21.59, cat.3=25.05, cat.4=26.75, cat.5=29.64, cat.6=32.43, cat.7=36.41, cat.8=40.95, cat.9=45.96. Levels 8Q and 9Q use the same scatto as cat.8 and cat.9 respectively.
    
    INPS: uses 2026-industria.json. Standard industry rates.
    
    SICKNESS (Art. 48, CCNL 2021, PDF pp. 174-175, https://www.confimimeccanica.it/files/circolari_doc_sindacali/CCNL%202021%201.pdf, sha256 53af5610412d7b423c2083a6f09f866a471e73fb6272b7dd00e3f3d14ec2fc1d; comporto as renewed by the ipotesi 6 agosto 2026, PDF pp. 17-18, https://www.confimimeccanica.it/images/CCNL%202026/Ipotesi_di_rinnovo_CIM_FIM_060826-.pdf, sha256 535d20c7d4793628a536f87664e3f5805e6b7c0ad31ae23bfe3242a87d4c8ab6): 'comporto breve, di: a) 183 giorni di calendario per anzianità di servizio fino a 3 anni compiuti; b) 274 giorni [...] oltre i 3 anni e fino ai 6 anni compiuti; c) 365 giorni [...] oltre i 6 anni. [...] riferiti alle assenze complessivamente verificatesi nei tre anni precedenti ogni ultimo episodio morboso'; 'alla intera retribuzione globale per i primi 122 giorni di calendario e all'80% della retribuzione globale per i giorni residui' (153 from three to six years, 214 over six); 'Il suddetto trattamento economico ricomincia ex novo in caso di malattia [...] intervenuto dopo un periodo di 61 giorni di calendario dalla ripresa del servizio'; hospital stays over 10 days paid in full up to 61 days; the first three days of the fourth short absence (at most 5 days) of the calendar year at 66%, of the fifth and later at 50%. Modelled as sickness_rules.cumulation, the same model as Federmeccanica.
    
    COMPORTO PROLUNGATO (art. 48, CCNL 2021 PDF pp. 172-173, https://www.confimimeccanica.it/files/circolari_doc_sindacali/CCNL%202021%201.pdf, sha256 53af5610412d7b423c2083a6f09f866a471e73fb6272b7dd00e3f3d14ec2fc1d; thresholds restated by the ipotesi 6 agosto 2026, PDF pp. 17-18): 'Il lavoratore ha diritto ad un periodo di conservazione del posto, definito comporto prolungato, nei seguenti casi: - evento morboso continuativo con assenza ininterrotta o interrotta da un'unica ripresa del lavoro per un periodo non superiore a 61 giorni di calendario; - quando si siano verificate almeno due malattie comportanti, ciascuna, una assenza continuativa pari o superiore a 91 giorni di calendario; - quando alla scadenza del periodo di comporto breve sia in corso una malattia con prognosi pari o superiore a 91 giorni di calendario.' 274/411/548 days by seniority, over the absences of the three years before the last episode (sickness_rules.cumulation.prolonged). The prognosis of the running illness is read as the days of its episode; the reduced pay (80%) runs to the end of the comporto reached.
    
    TERMINATION NOTICE: art. 68 by level group and service, the indemnity in the monthly pays the article states; the days without work suspend the notice: the documented sickness, work injuries, ferie and the unpaid absences of the run (AbsenceEvent; those of earlier runs are not kept), not other leave. Art. 68 also owes the indemnity to a worker dismissed while suspended (CIG), which the engine does not distinguish.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/metalmeccanico-confimi-pmi.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/metalmeccanico-confimi-pmi.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/metalmeccanico-confimi-pmi.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/metalmeccanico-confimi-pmi.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/metalmeccanico-confimi-pmi/example.py"
```
