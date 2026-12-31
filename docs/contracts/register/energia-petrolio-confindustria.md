# Registro tecnico: CCNL Energia e Petrolio (Confindustria Energia)

| | |
|---|---|
| **Codice CNEL** | `B254` |
| **Settore** | energia |
| **Famiglia** | `energia-utilities` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-04-16 |
| **Lavoratori** | 36.172 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 4 su 69 |

[← Scheda del contratto](../energia-petrolio-confindustria.md)

??? note "Firmatari"
    - Confindustria Energia
    - Filctem-CGIL
    - Femca-CISL
    - Uiltec-UIL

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
| **Provenienza delle regole** | 157 verified / 34 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-04-16 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-07-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-29 | claude-opus-5-6 (ai) | corrected |
| 2026-12-29 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Values a primary-text verification found different from the printed tables (text layer).

    - 161 values corrected to the amounts printed on the cited pages.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer.

    - Added work_rules.insured_absence.maternity.
    - Added work_rules.insured_absence.injury.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[2:holiday_compensatory_rest], bands[5:rest_day], bands[13:saturday_sixth_day].
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[3:holiday]: more holiday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[6:day_shift]: more day_shift bands the engine cannot tell apart; bands[7:night_shift]: quote skipped; bands[8:sunday]: more sunday bands the engine cannot tell apart; bands[9:night_holiday_shift]: quote skipped; bands[10:day_shift]: more day_shift bands the engine cannot tell apart; bands[11:sunday]: more sunday bands the engine cannot tell apart; bands[12:holiday]: more holiday bands the engine cannot tell apart; travel: kind share applied by hand; none.shift_B: skipped.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Night work of the workers not on shifts and the shift premiums of types A and C.

    - Art. 27 (CCNL 2017, PDF p. 59): type A 22% day, 55% night, 35% / 70% on Sundays and holidays by day / night; type C 17.3% day, 32% on Sundays and holidays; type B left to the company. Art. 28 (PDF p. 62): night of the workers not on shifts 35% when systematic, 50% otherwise.
    - Not modelled: the Sunday and holiday day shift premiums (35% type A, 32% type C), with no work kind for a holiday day shift; the trasferta by indivisible quotas of the 2025 agreement.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Art. 30 (PDF p. 90), holidays falling on a Sunday.

    - The CCNL gives a rest day for a holiday on Sunday; by the maintainer's decision of 2026-11-29 the rest day adds to the statutory quota, it does not replace it: the civil holidays of L. 260/1949 art. 5 (25 April, 1 May, 2 June) on a Sunday stay paid a daily quota (CCNL absence divisor) and the rest day is not pay.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Minimi and EDR of every level from July 2025 against the signed text (CNEL 239758), art. 34, pp. 95 and 97, text layer and page images.

    - The file kept the January 2025 minimo and the March 2025 EDR after July 2025: each minimo was 7.63 to 13.80 too high and each EDR as much too low, the total unchanged.
    - Minimi and EDR now follow the columns of art. 34 (01.07.2025, 01.12.2025, 01.01.2026, 01.07.2026, 01.07.2027).

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Overtime coefficients of art. 28 c. 2 (CNEL 239758, p. 89, text layer).

    - Was {'OT_DIURNO': 0.1, 'OT_DIURNO_EXTRA': 0.25, 'OT_NOTTURNO': 0.5, 'OT_FESTIVO': 0.5}; now weekday 10% (37h40'-39h) and 25% (from 39h), night 65%, holiday 60%, Sunday 55%, night holiday 85%.
    - Sunday night overtime (75%) declared as a limitation.
    - Sunday night overtime 75% on the night_sunday work kind (the limitation of #2046 removed).

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text.

    - Art. 28 c. 2 (p. 89): 'Diurno feriale (dalla 37h 40’ alla 39h settimanali) 1,10 Diurno feriale (dalla 39h settimanali) 1,25'. OT_DIURNO_EXTRA had threshold 8 where the engine reads total weekly hours: now 39.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of art. 50 of the consolidated CCNL 2025-2027.

    - Art. 50 (pp. 108-109): the notice was not encoded; a dismissal adds the days missing to the 15th or the month's end.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 30, PDF pp. 90-91, on 4 October.

    - 4 October: art. 30 adds to its list the holidays 'eventualmente riconosciute a norma di legge', so from 2026 (L. 151/2025) a 4 October on a Sunday gives the rest day, as the other holidays do, and no pay.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime of the quadri: arts. 27 and 28 (PDF p. 88 and 89) and 55 (p. 114), page images.

    - Level 1 took the 10% and 25% of weekday overtime with the hour: art. 28 absorbs it in the yearly pay of the quadri. Nights, Saturdays, Sundays and holidays stay paid.
    - Arts. 28 and 55 differ on the quadri who work on shifts: they keep the weekday overtime, by the general criterion.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** How long the maternity top-up lasts: Art. 59 - Genitorialità, PDF p. 48 (page image).

    - The file counted 150 days of leave, which the clause does not say: "Per i mesi di assenza obbligatoria": the compulsory leave, with no number of months.
    - The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 45-47, PDF pp. 104-106, on the page images: the pay of a work injury.

    - Art. 47 pays a work injury the whole pay for 4, 6 or 8 months and half for 3, 4 or 4: the file held the waiting days alone, in the probation too, and never topped up the INAIL indemnity.

??? note "Controllo 2026-12-29: claude-opus-5-6"
    **Ambito:** Parte X, supplementary pension: agreement of 27 July 2026, PDF pp. 2-3, the same rates in the CCNL text 2025-2027, and the scheda of Fondenergia.

    - The file held no pension fund: a member of Fondenergia had neither the employer share nor the withholding.

??? note "Controllo 2026-12-29: claude-opus-5-6"
    **Ambito:** The E.D.R. IPCA in the pay useful for the TFR: art. 34 point 2 (p. 95) and art. 51 (p. 109).

    - The TFR counted the E.D.R. IPCA: art. 34 gives it no effect on other institutes, "ivi compreso il trattamento di fine rapporto", and the closed list of art. 51 leaves it out. At level 4-1 it is 51.00 a month.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 33: monthly pay divided by 21 for the day; art. 34 keeps the IPCA element whole unless the whole month is unpaid.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1-5` | Quadro Gruppo 1/5 — manager, fifth CREA tier (highest) | € 3,748.10 | 2027-07-01 |
| `1-4` | Quadro Gruppo 1/4 — manager, fourth CREA tier | € 3,748.10 | 2027-07-01 |
| `1-3` | Quadro Gruppo 1/3 — manager, third CREA tier | € 3,748.10 | 2027-07-01 |
| `1-2` | Quadro Gruppo 1/2 — manager, second CREA tier | € 3,748.10 | 2027-07-01 |
| `1-1` | Quadro Gruppo 1/1 — manager, first CREA tier | € 3,748.10 | 2027-07-01 |
| `2-4` | Gruppo 2/4 — specialist workers, fourth function allowance tier | € 3,394.47 | 2027-07-01 |
| `2-3` | Gruppo 2/3 — specialist workers, third function allowance tier | € 3,394.47 | 2027-07-01 |
| `2-2` | Gruppo 2/2 — specialist workers, second function allowance tier | € 3,394.47 | 2027-07-01 |
| `2-1` | Gruppo 2/1 — specialist workers, first function allowance tier | € 3,394.47 | 2027-07-01 |
| `3-4` | Gruppo 3/4 — senior workers, fourth function allowance tier | € 3,074.11 | 2027-07-01 |
| `3-3` | Gruppo 3/3 — senior workers, third function allowance tier | € 3,074.11 | 2027-07-01 |
| `3-2` | Gruppo 3/2 — senior workers, second function allowance tier | € 3,074.11 | 2027-07-01 |
| `3-1` | Gruppo 3/1 — senior workers, first function allowance tier | € 3,074.11 | 2027-07-01 |
| `4-4` | Gruppo 4/4 — skilled workers, fourth function allowance tier | € 2,716.61 | 2027-07-01 |
| `4-3` | Gruppo 4/3 — skilled workers, third function allowance tier | € 2,716.61 | 2027-07-01 |
| `4-2` | Gruppo 4/2 — skilled workers, second function allowance tier | € 2,716.61 | 2027-07-01 |
| `4-1` | Gruppo 4/1 — skilled workers, first function allowance tier | € 2,716.61 | 2027-07-01 |
| `5-4` | Gruppo 5/4 — standard workers, fourth function allowance tier | € 2,382.32 | 2027-07-01 |
| `5-3` | Gruppo 5/3 — standard workers, third function allowance tier | € 2,382.32 | 2027-07-01 |
| `5-2` | Gruppo 5/2 — standard workers, second function allowance tier | € 2,382.32 | 2027-07-01 |
| `5-1` | Gruppo 5/1 — standard workers, first function allowance tier | € 2,382.32 | 2027-07-01 |
| `5-0` | Gruppo 5/0 — standard workers, base position (no function allowance) | € 2,382.32 | 2027-07-01 |
| `6-0` | Gruppo 6/0 — entry-level workers, basic routine operations | € 2,072.49 | 2027-07-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    APPRENTICESHIP LEVEL 6: percentages not found in any consulted source (previdenza-professionisti.it lists only tracks for levels 2-3, 4, 5). Level 6-0 omitted from apprenticeship tracks.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.redigo.info/2025/08/06/tabelle-retributive-ccnl-energia-e-petrolio/ | tabella_retributiva | 2025-04-16 | [↗](https://www.redigo.info/2025/08/06/tabelle-retributive-ccnl-energia-e-petrolio/) |
| https://www.previdenza-professionisti.it/diritto-del-lavoro/ccnl-energia-e-petrolio---scheda.html | altro | 2025-04-16 | [↗](https://www.previdenza-professionisti.it/diritto-del-lavoro/ccnl-energia-e-petrolio---scheda.html) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=B254 | tabella_retributiva | 2026-07-01 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=B254) |

??? note "Note di copertura"
    SALARY MODEL: split. base_salary = paga_base (minimi tabellari) only. fixed_allowances per level include: (1) EDR_IPCA — Elemento Distinto della Retribuzione, group-specific TimeSeries from Jul 2025; (2) CREA — the livello di C.R.E.A. of art. 34, level-specific, every group with a C.R.E.A. step (renewal 2025 p. 36 table); (3) INDENNITA_FUNZIONE_QUADRI — art. 35, group 1 only (190, 200 from Jan 2027). Total paga tabellare = base_salary + CREA (+ the quadri allowance); verified against kitech at Jul 2026 (exact match 23/23 levels). The C.R.E.A. of groups 2-5 was recorded until 2026-11-29 as an 'indennità di funzione', which art. 35 gives only to the quadri.
    
    MODELLED TRANCHES: 2025-07-01 (first tranche, new CCNL 2025-2027), 2025-12-01 (second), 2026-01-01 (third), 2026-07-01 (fourth), 2027-07-01 (fifth and final). Jan-Jun 2025 retroactive tranche (ipotesi signed 2025-04-16) not modelled — belongs to the transition period of the previous CCNL.
    
    EDR IPCA: introduced 2025-03-01 (pre-modelled). First modelled period from 2025-07-01 at increased amounts: G1=60.71, G2=54.98, G3=49.79, G4=44.00, G5=38.59, G6=33.57. Second period from 2026-01-01: G1=70.37, G2=63.73, G3=57.71, G4=51.00, G5=44.73, G6=38.91. Open-ended (no further increase published). Source: redigo.info.
    
    FUNCTION ALLOWANCE GROUP 1 (indennità di funzione quadri): 190 EUR/month for all 14 mensilità, valid 2025-07-01 to 2026-12-31; increases to 200 EUR from 2027-01-01. Source: contratticcnl.it (CCNL 2025-2027). Constant for groups 2-5; absent for group 6.
    
    CREA (Compenso per Risultato ed Eccellenza Aziendale): only for group 1 (quadri). Amounts from kitech Jul 2026 back-calculation: 1-1=90.65, 1-2=181.31, 1-3=271.96, 1-4=362.61, 1-5=453.26. Constant throughout the contract (no source indicates time variation).
    
    CATEGORY: group 1 levels (1-1 through 1-5) are Quadri under L. 190/1985. Groups 2-6 are impiegati/operai; category omitted as the CCNL does not publish a clean impiegato/operaio split by level.
    
    SENIORITY INCREMENTS: abolished from 2016-01-01 by the 2016 CCNL renewal. Amounts accrued up to 2015 are crystallised as a personal supplement. Modelled as maximum_count=0, amount_by_level={}, cadence_months=24 (historical biennial cadence).
    
    HOURLY DIVISOR: 174.5 h/month (confirmed from previdenza-professionisti.it and lavoro-economia.it for CCNL B254). The CCNL states EDR is 'omnicomprensivo' with no impact on other contractual institutes. The engine derives no hourly rate for this CCNL (no verified work_rules.time_supplements.hourly_base_provenance: overtime takes the caller's rate); when derived, hourly_base_method=minimo_tabellare leaves the EDR out. All monthly and annual figures are unaffected (review of 2026-10-30)
    
    ADDITIONAL MONTHS: 14 (tredicesima December + quattordicesima June). Source: previdenza-professionisti.it.
    
    INPS: uses 2026-industria.json (standard industry sector). CNEL code: B254.
    
    APPRENTICESHIP: percentage type, 3 tracks (livelli_2_3, livello_4, livello_5). Source: previdenza-professionisti.it (2025-04-16 CCNL). Livelli 2-3 max 24 months (90% for first 12m, 95% thereafter). Livello 4 max 36 months (90% for first 12m, 95% thereafter). Livello 5 max 36 months (80% for first 12m, 90% thereafter). Reference retribution per CCNL Art.: 'il minimo del livello di inquadramento e del relativo CREA'.
    
    APPRENTICESHIP REFERENCE BASE: per CCNL, reference is 'minimo tabellare e relativo CREA'. CREA sets apprenticeship_pct_relevant=true in every group; INDENNITA_FUNZIONE_QUADRI and EDR set it false (paid at full value).
    
    C.R.E.A. GROUPS 2-5: amounts assumed constant throughout 2025-2027 CCNL. No published text or renewal announcement indicates a change to these amounts. Values from kitech Jul 2026. In the energia-petrolio sector, the C.R.E.A. is a fixed contractual element rarely changed mid-contract; constancy is consistent with historical pattern.
    
    CREA CONSTANCY: CREA amounts assumed constant throughout 2025-2027 (no source indicates time variation). Values from kitech Jul 2026. CREA is a fixed contractual element (Compenso per Risultato Aziendale Aggiuntivo) set at contract-level; constancy is standard for this type of element.
    
    TERMINATION NOTICE: art. 50 by table group and service, halved on resignation; a dismissal adds the days from the start of the notice to the 15th or the month's end, paid a thirtieth of the month each. The notice may not overlap the ferie (art. 50), which the engine does not move.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/energia-petrolio-confindustria.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/energia-petrolio-confindustria.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/energia-petrolio-confindustria.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/energia-petrolio-confindustria.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/energia-petrolio-confindustria/example.py"
```
