# Registro tecnico: CCNL Telecomunicazioni — Assotelecomunicazioni (Asstel)

| | |
|---|---|
| **Codice CNEL** | `K411` |
| **Settore** | telecomunicazioni |
| **Famiglia** | `ict-telecomunicazioni` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-11-11 |
| **Lavoratori** | 132.714 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 184 su 188 |

[← Scheda del contratto](../telecomunicazioni-asstel.md)

??? note "Firmatari"
    - Assotelecomunicazioni-Asstel
    - SLC-CGIL
    - Fistel-CISL
    - Uilcom-UIL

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
| **Provenienza delle regole** | 4 verified / 179 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-11-11 |
| **Ultimo controllo** | 2027-01-02 |
| **Ultimo aumento noto** | 2028-12-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-07 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |
| 2027-01-02 | claude-sonnet-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 42 - 13ª mensilità (p. 83): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell'anno, il lavoratore non in prova ha diritto a tanti dodicesimi dell'ammontare della tredicesima mensilità quanti sono i mesi di anzianità di servizio presso l’azienda. La frazione di mese superiore a quindici giorni va considerata a questi effetti come mese intero.". Match: more_than 15.

??? note "Controllo 2026-10-31: claude-opus-5-5"
    **Ambito:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Art. 36 (pp. 73-75) of the CCNL 12.11.2020: 180 days at the whole pay and 185 at 50%, summed over the three years before each new episode. The file kept 180 days of one illness: corrected to a cumulation over three years. A 2025 carenza reduction by event was seen only in a non-primary transcription and is not stored.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Apprentice seniority: artt. 20 and 41 of the CCNL of 12 November 2020 (pp. 32, 82).

    - Art. 20: apprenticeship is 'un contratto a tempo indeterminato', the apprentice classified two then one level below; art. 41 c. 1: 'Il lavoratore ha diritto, per ogni biennio di servizio maturato [...] al riconoscimento di un importo in cifra fissa [...] per ciascun livello retributivo [...] a partire dalla data di assunzione': the increments of the level the apprentice is paid at.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 11 values found verbatim on the cited pages and marked verified; 27 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-07: gpt-6-sol"
    **Ambito:** Monthly values of tabella b, Allegato 1, read from the page by an independent session of another model without being told the expected value.

    - 27 values equal to the printed minimum plus the Elemento retributivo di settore of the same row (the reader returned the minimum column; the file stores the conglobated amount).

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer.

    - Added work_rules.insured_absence.maternity.
    - Added work_rules.insured_absence.injury.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Rows of the seniority table of art. 41 of the testo coordinato 2025, from the targeted research of a separate model session; text layer.

    - C2 is in the 5° row (25.56) and D1 in the 7° (30.73); A1 passes to A2 after 18 months, before any biennio.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night_shift], bands[1:night], bands[2:holiday], bands[3:rest_day], bands[4:holiday_compensatory_rest], bands[5:sunday], bands[6:night_holiday_shift], bands[7:night_holiday], bands[8:night_holiday_shift_compensatory_rest], bands[9:night_holiday_compensatory_rest].
    - Left out: bands[10:night]: quote skipped; travel: kind delegated applied by hand.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Fondo TLC: D.I. 4 agosto 2023 art. 7 and 10, D.I. 1 settembre 2026 art. 1, INPS circ. 107/2023, read in the cited files by sha256.

    - Applied: the Fondo TLC by INPS sector and date.
    - The INPS sector is the employer's: industria or terziario.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Art. 43 Trasferte (PDF p. 84) read in the cited file by sha256; the renewal of 11 November 2025 checked for changes.

    - Applied: travel delegated to the company level.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 50 of the coordinated text of 29 October 2026 (PDF p. 116), with art. 20 c. 8 (p. 32), the 5S scale (pp. 46-47), the quadri (p. 53) and the table of confluence (p. 203).

    - Art. 50 now prints two tables, by levels until 30 June 2026 and by areas from 1 July 2026; the table of confluence of the same text settles the mapping the earlier reading could not.
    - Only the old level 5 changes (1 1/2, 2, 2 1/2 months before, 2, 3, 4 after); every other column keeps its terms.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The holidays paid on a Sunday: Art. 28 - Giorni festivi, PDF p. 78-79.

    - Art. 28 of the coordinated text lists San Francesco (4 ottobre) under letter B) and the Santo Patrono under C); point 4 pays 'una delle suddette festività' on a Sunday a 26th.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime of the levels 6 and 7, now C3, C4 and D1: art. 26, nota a verbale, PDF p. 74 (page image), and art. 30, p. 81 to 83.

    - Levels C3, C4 and D1 were paid every overtime hour with its premium: the note to art. 26 gives them no pay past the normal hours.
    - Not corrected here: the overtime rates of art. 30 c. 11 (p. 82) differ from the bands of the other levels: holiday 55% and not 50%, night on a holiday 75% (65% in shifts) and not 70%, daytime 30% after the first two hours, night 40% and 45% in shifts.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime table of art. 30 c. 11 with its definitions (cc. 1 to 10) and the time bank, PDF p. 81 to 83; art. 26 cc. 3, 6 and 12, p. 73 to 75; art. 29 c. 2, p. 80 (page images). Same table in the 2020 text, p. 62.

    - The bands had 25% for every daytime hour, 50% on holidays, 70% at night on holidays and one rate at night: the table has 30% after two hours, 55%, 75% (65% on shifts), and 40% and 45% at night on shifts.
    - The festive overtime with a compensatory rest had no band and took the weekday or the night rate: 35%, and 55% at night (50% on shifts).
    - The festive overtime with rest of a worker on shifts is a reading of the table (derived): arts. 29 c. 2 and 30 c. 8 point to the weekday rates.
    - Added: half of the premium on the hours put in the time bank (p. 83) and the 15% past 45 hours of a multi-week schedule (art. 26 c. 3, p. 73). The supplementary hours of c. 2 take the same table.
    - Not encoded: the account of the banked hours, and the part-time supplementary hours of art. 18 c. 8.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** How long the maternity top-up lasts: Art. 38, comma 2, PDF p. 99 (page image).

    - The file counted 150 days of leave, which the clause does not say: "Nei periodi di interdizione obbligatoria dal lavoro previsti dalla legge": every compulsory period of the law, so the days of early interdiction too.
    - The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 36 c. 10 and 37, PDF pp. 96 and 98, on the page images: the pay of a work injury.

    - Art. 37 c. 3 pays a work injury the whole pay for 180 days and half for 185, less what INAIL pays: the file held the waiting days alone, never topped up the INAIL indemnity, and gave the waiting days to the fixed-term workers and in the probation too, whom the clause leaves out.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 40 c. 3: monthly pay divided by 26 for the day.

??? note "Controllo 2027-01-02: claude-sonnet-5-6"
    **Ambito:** Hour, overtime, night, holiday and rest day premiums of the general part and of the CRM/BPO special part, overtime bank share, hourly divisor and seniority amounts, read on the text from the start before opening the data, then line by line on the final file.

    - First pass: wrong rates of the holiday hours with compensatory rest, no 20% for the night with rest, no 15% for the hours moved, no individual elements in the base, a seniority step of the first level that art. 41 does not have. All corrected before the second pass.
    - Second pass, 73 lines: 66 match. Not in the checked list: CRM/BPO flexible hours (15% on the hours left after the second four months is not computed) and CRM/BPO supplementary hours (18% past 25% of the week is not computed), both declared; five explanatory texts, corrected after the reading with no value changed and not read again.
    - Declared readings, not confirmed by the words of the text: the EDR in the base of the premiums (art. 30 does not list it) and the Sunday of a shift worker whose rest falls on another day (art. 28 c. 5 against art. 29 c. 2).
    - The coordinated text is unsigned; the engine was not run.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `CRM-D1` | CRM/BPO D1, Quadri | € 2,746.13 | 2028-12-01 |
| `CRM-C4` | CRM/BPO C4, 7° livello | € 2,746.13 | 2028-12-01 |
| `CRM-C3` | CRM/BPO C3, 6° livello | € 2,498.13 | 2028-12-01 |
| `CRM-C2` | CRM/BPO C2, 5° livello S | € 2,211.50 | 2028-12-01 |
| `CRM-C1` | CRM/BPO C1, 5° livello | € 2,136.73 | 2028-12-01 |
| `CRM-B3` | CRM/BPO B3, 4° livello | € 1,975.39 | 2028-12-01 |
| `CRM-B2` | CRM/BPO B2, 3° livello | € 1,822.25 | 2028-12-01 |
| `CRM-B1` | CRM/BPO B1, 2° livello | € 1,665.49 | 2028-12-01 |
| `CRM-A1` | CRM/BPO A1, 1° livello | € 1,488.65 | 2028-12-01 |
| `D1` | D1 — Quadri, maximum managerial and professional responsibility | € 2,759.87 | 2028-12-01 |
| `C4` | C4 — Grade 7, managerial functions of high organisational complexity | € 2,759.87 | 2028-12-01 |
| `C3` | C3 — Grade 6, high and consolidated professional and managerial expertise | € 2,510.34 | 2028-12-01 |
| `C2` | C2 — Grade 5S, specialist profiles with a high degree of specialisation | € 2,221.96 | 2028-12-01 |
| `C1` | C1 — Grade 5, advanced professional and managerial capabilities with high-level knowledge | € 2,146.73 | 2028-12-01 |
| `B2` | B2 — Grade 4, qualified specialist knowledge | € 1,984.40 | 2028-12-01 |
| `B1` | B1 — Grade 3, theoretical and practical knowledge of medium complexity | € 1,830.33 | 2028-12-01 |
| `A2` | A2 — Grade 2, basic professional knowledge | € 1,672.59 | 2028-12-01 |
| `A1` | A1 — Grade 1, predominantly manual tasks requiring no professional knowledge | € 1,494.68 | 2028-12-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "telecomunicazioni-asstel/seniority_adjacent_level_amounts · seniority · effetto sugli importi: unknown · chiuso con una fonte"
    SENIORITY biennale (24 months), max 7 scatti, Art. 41 of the testo coordinato of the accordo of 11 November 2025 (PDF p. 104, https://www.fistelcisl.it/wp-content/uploads/2026/10/CCNL-TLC-TESTO-coordinato-stesura-finale-291026-3.pdf, sha256 526cb1337fc738cb3997c8812223f50c0ab7343170876e48c233c448135b431f): '7° (C4 e D1) 30,73; 6°(C3) 28,10; 5°(C1 e C2) 25,56; 4°(B2) 24,38; 3°(B1) 23,24; 2°(A2) 21,54'. C2 and D1 take the rows the table names. The 1° livello (A1, CRM-A1) has no row, nor in the texts of 2000, 2020 and 2021: no amount is set for it. Its workers of before July 2026 pass to the 2° livello 'dopo 18 mesi di effettivo servizio' (capitolo D punto 1.a, PDF p. 54), before the first biennio.

    **Ambito registrato:** si applica `seniority`; livello: A1, C2, D1.

    **Nota di chiusura:** Resolved: art. 41 and capitolo D of the testo coordinato 2025 read on 2026-11-14.

### Senza effetto sugli importi

!!! note ""
    APPRENTICESHIP professionalizzante, under_classification (art. 20 c. 12 of the coordinated text, p. 33): 36 months, the first 18 two levels below the destination, the next 18 one level below, then the destination. Third level (B1): one level below for the whole time. Graduates whose degree is of the profile reach the destination after 30 months: the tracks professionalizzante_laureati and, for the third level, professionalizzante_laureati_terzo_livello, stated by the caller. A1, A2 and D1 (Quadri) are not destinations.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.asstel.it/lavoro-e-relazioni-industriali/ccnl-tlc/ | altro | 2025-11-11 | [↗](https://www.asstel.it/lavoro-e-relazioni-industriali/ccnl-tlc/) |
| https://www.asstel.it/wp-content/uploads/2023/05/CCNL-TLC-Slc-Cgil-Fistel-Cisl-Uilcom-Uil-12-novembre-2020-nuovo.pdf | altro | 2020-11-12 | [↗](https://www.asstel.it/wp-content/uploads/2023/05/CCNL-TLC-Slc-Cgil-Fistel-Cisl-Uilcom-Uil-12-novembre-2020-nuovo.pdf) |

??? note "Note di copertura"
    SALARY MODEL: base_salary is the TEM printed in Allegato 1, tabella b (minimo, ex contingenza and EDR); the Elemento retributivo di settore of the same row is the allowance ERS_SETTORE on every monthly payment. The two together are the Retribuzione contrattuale: C1 in January 2026 1,948.73 + 40.00 = 1,988.73, over 173 = 11.4956 an hour. The premiums of art. 30 leave the ERS out: 1,948.73 / 173 = 11.2644.
    
    FIXED ALLOWANCES: besides the ERS of every level, C4 (7th level) has an 'elemento retributivo' of 59.39 a month and D1 (Quadri) an 'indennità di funzione' of 98.13 that includes it (p. 154). Both levels have parametro 228 and the same minimum.
    
    SALARY TRANCHES: four tranches from rinnovo 11/11/2025 — 01/01/2026, 01/12/2026, 01/07/2027, 01/12/2028. Pre-rinnovo salary tables (CCNL 12/11/2020) not modelled; engine scope starts from first 2026 tranche.
    
    NEW CLASSIFICATION SYSTEM: rinnovo 11/11/2025 Art. 23 introduces Professional Areas A-D (effective 01/07/2026). Old→new mapping: 1°→A1, 2°→A2, 3°→B1, 4°→B2, 5°→C1, 5°S→C2, 6°→C3, 7°→C4, Q→D1. TEM values are identical regardless of which code system is in use; engine uses new codes throughout.
    
    HOURLY DIVISOR: 173 (Art. 40, CCNL 12/11/2020: 'dividendo per 173'; 40h/week standard).
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Source: Art. 42, CCNL 12/11/2020. Quattordicesima not provided by this CCNL.
    
    INPS SECTOR AND FONDO TLC: the employers of the filiera are in the CIGO and CIGS (industria) or were in the FIS and CIGS (terziario): INPS circ. 107/2023 (sha256 20865780…, p. 2) names both, so the CCNL does not settle it and EmployerProfile.inps_sector chooses (meta.inps_sectors). The Fondo di solidarietà bilaterale per la Filiera delle Telecomunicazioni (D.I. 4 agosto 2023) charges every employer 0.45% (0.75% from February 2027) and an employer outside the CIGO also 0.80% in place of the FIS and CIGS: parameters.solidarity_funds, by sector and date, on the permanent workers and apprentices, not the dirigenti.
    
    TERMINATION NOTICE: on a change of the CRM/BPO contractor the employer gives 15 days and the worker 3 (Parte speciale CRM/BPO, art. 3 c. 9, p. 136): role cambio_appalto at the levels CRM-A1 to CRM-D1. Not read by the run: the absence of notice of the worker recalled to arms who ends the employment (art. 35 c. 3, p. 94), the caller states no indemnity.
    
    CRM/BPO: the special part (pp. 129-152, tables pp. 155-156) is the sub-sector crm_bpo (EmployerProfile.subsector) with the levels CRM-A1 to CRM-D1. Its increases start on 1 April 2026: C1 is 1,898.73 + 40.00 then, 1,933.73 + 40.00 in December 2026. DECLARED READING for January to March 2026, without a printed table: the April minimum less its increase, 1,898.73 - 50.00 = 1,848.73, that is the minimum of 1 October 2022. A general level is refused for the sub-sector. Not paid by the run: the 18% in place of the 15% on the supplementary hours past a quarter of the week (p. 132), 0.34 an hour at C1, and the flexible hours still left after the second four-month period, with 15% (p. 131), 12.85 an hour at C1.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/telecomunicazioni-asstel.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/telecomunicazioni-asstel.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/telecomunicazioni-asstel.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/telecomunicazioni-asstel.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/telecomunicazioni-asstel/example.py"
```
