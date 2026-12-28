# CCNL Metalmeccanici Piccola Industria (CONFIMI IMPRESA MECCANICA)

| | |
|---|---|
| **CNEL code** | `C01A` |
| **Sector** | metalmeccanico |
| **Family** | `metalmeccanica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-10-28 |
| **Workers** | 34,141 |
| **Ruleset version** | `2025.1` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 9 of 275 |

[← Contracts index](index.md)

??? note "Signatories"
    - CONFIMI IMPRESA MECCANICA
    - FIM-CISL
    - UILM-UIL

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ✅ |
| **Limits of this contract** | — |

2 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 49 verified / 22 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-10-28 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-06-01 |

## Review history

| Date | Reviewer | Outcome |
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

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 38 - Tredicesima mensilità (p. 119): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell'anno il lavoratore, ha diritto a tanti dodicesimi dell'ammontare della tredicesima mensilità quanti sono i mesi di anzianità di servizio presso l'azienda. La frazione di mese superiore ai 15 giorni va considerata a questi effetti come mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 6 values found verbatim on the cited pages and marked verified; 30 left as they were (derived or not on a text page).

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 24 values read identically by both readings and equal to the file.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Replaced the flat 60%/75% rates with the treatment chain of art. 48: 100% then 80% by seniority, comporto breve over three years, 61-day restart, short-absence cuts and the hospital top-up.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night_early], bands[1:night].
    - Left out: bands[2:night_shift]: quote quote_not_in_file; travel: kind quotas applied by hand; none.shift_work: skipped.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Travel allowance of art. 7 and the shift column of art. 27: night shift and night holiday bands.

    - Art. 7 (CCNL 2021, PDF pp. 62-63): 45,16 / 12,37 / 20,43 from 1 June 2021; agreement of 14 June 2024 (p. 3): 46,47 / 13,28 / 24,15; agreement of 28 October 2025 (scanned, p. 2): 52,00 / 13,89 / 25,26 from 1 June 2026.
    - The allowance is out of every institute (p. 62): tfr_base none. The ipotesi of 6 August 2026 announces IPCA-NEI updates of the allowance, not yet amounts.
    - Art. 27 (CCNL 2021, PDF p. 135): the column a turni pays the ordinary night 25% before and after 22 (night_shift); notturno e festivo 60% / 55% a turni, with riposo compensativo 35% / 30% a turni.
    - Art. 27 overtime, column a turni: night 40% for the first two hours and 45% after, holiday night beyond 8 hours 65% (PDF pp. 135-136); the existing night and holiday-night overtime bands now apply to the workers not on shifts.

??? note "Review 2026-11-29: claude-opus-5-5"
    **Scope:** The column 'Minimo 01/11/2025' of the art. 36 table of the ipotesi di rinnovo economico of 28 October 2025 (PDF p. 1, scan, OCR checked against the image).

    - The minimi of 1 November 2025 (2ª 1775.80 ... 9ª 3063.66) cover January to May 2026; added as base_salary periods until 1 June 2026, the quadri at the minimo of their categoria.

??? note "Review 2026-11-29: claude-opus-5-5"
    **Scope:** Art. 48 of the CCNL 2021 (PDF pp. 172-175) and of the ipotesi 6 agosto 2026 (pp. 16-19).

    - Art. 48: the comporto prolungato (274/411/548 days) for one continuous illness with at most one return of 61 days, two illnesses of 91 days or more, or a running illness of 91 days or more; modelled as cumulation.prolonged.

??? note "Review 2026-12-16: claude-opus-5-5"
    **Scope:** The notice of art. 68 of the CCNL of 7 June 2021, unchanged by the renewals to 2026.

    - Art. 68 (pp. 214-215): the notice was not encoded; every day without work suspends it, now the sickness, injury, ferie and unpaid absences the engine knows.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** The daily hour threshold of the overtime bands: which hours of the day it counts.

    - Row g) (p. 135) pays the turnisti 40% for the 'prime 2 ore' of night overtime and 45% for the 'ore successive'; overtime is the work past the weekly or the agreed daily schedule and is kept within two hours a day: the two hours are read per day and the engine now places them from the events of the day. Daytime overtime is a flat 20%, with no daily tier.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The passages from the second to the third category by the months at it (art. 10 B, points II and III, PDF p. 112), and the agreement of 6 August 2026 for a change of them.

    - A worker past the months of a passage was paid at the level before with no word on it.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The Sunday of a worker who rests on another day: Art. 27, rows d), f) and m), PDF pp. 135-136, and art. 29, PDF p. 138 (page images).

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days, and the table has rows of its own for the festive overtime with a compensatory rest: 35% by day, 55% at night, 50% at night in shifts.
    - The ordinary hours of that Sunday had no rate and stopped the run: row d) pays them 10%.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 47, Infortuni sul lavoro e malattie professionali; art. 48, Trattamento economico, PDF pp. 170-171, 173-175, on the page images: the pay of a work injury.

    - Art. 47 brings the pay of a work injury to the whole net pay and has the firm advance the INAIL indemnity: neither was in the file, and a work injury was paid the measures of the law alone.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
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

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `2` | € 21.59 |
| `3` | € 25.05 |
| `4` | € 26.75 |
| `5` | € 29.64 |
| `6` | € 32.43 |
| `7` | € 36.41 |
| `8` | € 40.95 |
| `8Q` | € 40.95 |
| `9` | € 45.96 |
| `9Q` | € 45.96 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "metalmeccanico-confimi-pmi/overtime_shift_column · overtime · impact unknown · resolved"
    WORK RULES (Art. 27, CCNL 2021 PDF pp. 135-136): overtime 20% by day, night 50% (shift workers 40% for the first two hours and 45% after), holiday 55%, holiday night beyond 8 hours 75% (shift workers 65%); OvertimeEvent.in_periodic_shift chooses the column. Ordinary night 25% until 22 and 35% after (shift workers 25%), holiday 55% and 10% with a compensatory rest day, night holiday 60% / 55% on shifts, 35% / 30% with a compensatory rest day. The overtime with a compensatory rest day (letters f and m: 35%, 55% / 50% on shifts) has no work kind of its own: the caller states it as OvertimeEvent.multiplier.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: the shift column as overtime bands with shift_workers and the night shift supplements (review of 2026-11-28); the compensatory-rest overtime by OvertimeEvent.multiplier.

### Without monetary impact

!!! note ""
    APPRENTICESHIP OMITTED: Art. 10 CCNL (2022-01-01 update) provides an under_classification model where the destination cat.3 requires initial classification at 90% of cat.2 salary (a hybrid percentage+under_classification mechanism not directly supported). Apprenticeship omitted from this model; affected employers should refer to the CCNL text.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=445 | tabella_retributiva | 2025-10-28 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=445) |
| https://www.consulentidellavoro.ts.it/index.php/circolari-e-news/172-tabelle-stipendi-ccnl-metalmeccanica-confimi-pmi-aggiornamento-2026-2027-2028 | tabella_retributiva | 2025-10-28 | [↗](https://www.consulentidellavoro.ts.it/index.php/circolari-e-news/172-tabelle-stipendi-ccnl-metalmeccanica-confimi-pmi-aggiornamento-2026-2027-2028) |
| https://www.fim-cisl.it/2025/10/29/metalmeccanica-piccola-industria-firmato-il-rinnovo-del-ccnl-confimi/ | altro | 2025-10-28 | [↗](https://www.fim-cisl.it/2025/10/29/metalmeccanica-piccola-industria-firmato-il-rinnovo-del-ccnl-confimi/) |
| https://www.direzionelavoro.it/sites/default/files/files_pubblici/Accordo%20C01A%20CONFIMI.pdf | altro | — | [↗](https://www.direzionelavoro.it/sites/default/files/files_pubblici/Accordo%20C01A%20CONFIMI.pdf) |

??? note "Coverage notes"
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
    

## Raw data

The contract file this page is generated from: [`agreement/metalmeccanico-confimi-pmi.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/metalmeccanico-confimi-pmi.json).

## Usage example

```python
--8<-- "docs/examples/agreement/metalmeccanico-confimi-pmi/example.py"
```
