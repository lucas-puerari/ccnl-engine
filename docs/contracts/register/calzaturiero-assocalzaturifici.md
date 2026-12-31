# Registro tecnico: CCNL per i lavoratori addetti all'industria delle calzature

| | |
|---|---|
| **Codice CNEL** | `D121` |
| **Settore** | industria |
| **Famiglia** | `pelli-calzature` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2024-07-17 |
| **Lavoratori** | 42.620 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 21 su 137 |

[← Scheda del contratto](../calzaturiero-assocalzaturifici.md)

??? note "Firmatari"
    - Assocalzaturifici
    - FILCTEM-CGIL
    - FEMCA-CISL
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
| **Limiti di questo contratto** | termination_notice |

Semplificazioni documentate: 1. Funzioni mancanti: 1. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 53 verified / 3 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-07-17 |
| **Ultimo controllo** | 2026-12-23 |
| **Ultimo aumento noto** | 2026-08-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | gpt-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** CCNL Calzaturiero, text of 17 July 2024: art. 46 seniority (p. 97).

    - Four biennial increments and a fifth after four years, not five triennial; the amounts per level match.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 32 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 23 apprenticeship pay of the text of 17 July 2024 (p. 52).

    - The percentage applies to the minimo contrattuale only: the quadri function allowance is not reduced.
    - The lower rates of the Objective 1 areas were not recorded: now a limitation.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of the CCNL; the pay bands across episodes stay under the engine limitation sickness_cumulation_window.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:sunday], bands[3:rest_day], bands[4:night_holiday], bands[5:night_holiday_compensatory_rest].
    - Left out: bands[6:night_shift]: more night_shift bands the engine cannot tell apart; bands[7:night_shift]: more night_shift bands the engine cannot tell apart.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[2:sunday]: the bundle already has a sunday band; bands[3:rest_day]: the bundle already has a rest_day band; bands[4:night_holiday]: the bundle already has a night_holiday band; bands[5:night_holiday_compensatory_rest]: the bundle already has a night_holiday_compensatory_rest band; bands[6:night_shift]: more night_shift bands the engine cannot tell apart; bands[7:night_shift]: more night_shift bands the engine cannot tell apart.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** CCNL Calzaturiero, text of 17 July 2024 (text layer, by sha256): arts. 22 C, 23, 29, 30, 34, 43, 44, 47, 83, 93, 103 and Protocollo n. 4.

    - Apprentice periods 11/11/14 (levels 6-8) and 12/12/12 (levels 2-5), not 10/10/16 and 11/11/14; added the 70/80/90% tracks of the Objective 1 areas.
    - Replaced the unsourced overtime rates (15%, 30%, 30%) with art. 34: 24% to 40 hours, 27% past them, night 45%, holiday 50%, night holiday 60%, 6x6 hours 37-40 plain; part-time supplementary 24%.
    - Night 35%, shift 1.05%, night shift 30% and 38% in the 6x6 schedule (role turni_6x6), ordinary hours in the monthly pay; divisors 173 and 156 for the 40 and 36-hour weeks.
    - The tredicesima accrues by the hours worked; art. 47 sets refunds only, no travel allowance.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Art. 58 B (renewal of 17 July 2024, PDF pp. 16-17, OCR) and arts. 86 and 108 (text of 2013, PDF pp. 143 and 158): comporto of one illness and the pay past the sixth month.

    - The sickness_rules provenance said 'comporto 13 mesi (390 giorni); usato 270 giorni come stima conservativa' from a commercial page; the clause sets 394 days ('pari a 394 giorni di calendario') for one illness and within 909 days for several, hospital stays out of both. Provenance repointed to the renewal of 2024 with the quote.
    - max_duration_days 270 cut the integration at day 270; now 909, so the hospital-excluded window of 394 days decides the comporto of one illness too.
    - The pay was 100% to the end of the comporto; arts. 86 (operai) and 108 (impiegati, quadri) pay 50% past the sixth month: added the tier of 50% from month 7.
    - Not modelled, recorded in the note: the operai rates of the first 16 days of a short illness, the 60 more days of a certified disability, the aspettativa.
    - The coverage note of the comporto named operai pay bands the file does not hold: reworded.

??? note "Controllo 2026-12-10: gpt-6"
    **Ambito:** Art. 86 of CNEL 1299 p. 143 and art. 58 B of CNEL 194333 pp. 16-17: worker sickness pay and certified disability.

    - Operai: 50% for days 1-3, 90% for days 4-16, 100% from day one if the episode exceeds 16 days; otherwise 100% from day 17.
    - The renewal states 60 extra days but explicitly calls the extended 394-day limit 455 days, not 454; use 455.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Previmoda: Protocollo n. 2 (PDF pp. 150-152) and art. 43 of the CCNL 2024 text, with the enrolment fee of the fund's nota informativa in force from 1 July 2026 (p. 8).

    - The fund was not modelled: employer 2.00% plus 0.24% of insurance, worker 1.50%, and the one-off fee of 5 EUR each.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 44 and 78 of the CCNL of 17 July 2024 (PDF pp. 96 and 122, page image of p. 96), on the deduction of an unpaid absence; Arts. 55, 85, 97 and 107 (PDF pp. 100, 125, 133 and 140, page images), on the daily quota of a sick or injured day.

    - The file held 1/26 without a source and no clause of the CCNL states it: an unpaid absence was refused.
    - Art. 44 divides the monthly pay by the working hours of the month, weekday holidays included.
    - The sickness and injury clauses state no daily quota: the sick day keeps 1/26, declared, so the amounts of sickness and injury stay as they were.
    - Art. 55 tops the INAIL indemnity up to the whole net pay from the first day: the file has no injury rule yet.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 55, Infortunio sul lavoro e malattie professionali (PDF pp. 100-101), on the page images: the pay of a work injury.

    - The top-up of the INAIL indemnity to the whole net pay was not in the file: a work injury was paid the measures of the law alone.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: arts. 34 (PDF pp. 87-88), 41 and 42 (PDF p. 94), page images.

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 50% by day, 60% at night.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 29 A (PDF p. 83): the hours of the full-time day, for an absence of less than a day.

    - The hours of the month were not countable without the day: 7.8 hours by the clause. An absence of hours was refused.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `8` | 8th level - Managers and workers with high-responsibility functions | € 2,509.13 | 2026-08-01 |
| `7` | 7th level - Workers with managerial functions | € 2,355.70 | 2026-08-01 |
| `6` | 6th level - Workers with high specialisation | € 2,163.79 | 2026-08-01 |
| `5` | 5th level - Workers with coordination duties | € 2,054.43 | 2026-08-01 |
| `4` | 4th level - Workers with intermediate duties | € 1,980.50 | 2026-08-01 |
| `3S` | 3rd level Super - Specialist workers with higher-grade duties | € 1,933.07 | 2026-08-01 |
| `3` | 3rd level - Specialist workers | € 1,891.45 | 2026-08-01 |
| `2S` | 2nd level Super - Qualified workers with higher-grade duties | € 1,832.71 | 2026-08-01 |
| `2` | 2nd level - Qualified workers | € 1,796.40 | 2026-08-01 |
| `1` | 1st level - Entry-level workers | € 1,557.00 | 2026-08-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "calzaturiero-assocalzaturifici/seniority_secondary_source · seniority · effetto sugli importi: unknown · chiuso con una fonte"
    SENIORITY (Art. 46, p. 97 of the text of 17 July 2024): five increments, 'i primi quattro con cadenza biennale ed il quinto dopo un quadriennio', of 6.89 (1st) to 12.24 (8th) EUR a month.

    **Ambito registrato:** si applica `seniority`.

    **Nota di chiusura:** Resolved: cadence and amounts read in art. 46 of the 2024 text on 2026-11-06.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.consulenza.it/Contenuti/News/news/9409/calzaturieri-industria-e-minimi-retributivi | tabella_retributiva | 2024-07-17 | [↗](https://www.consulenza.it/Contenuti/News/news/9409/calzaturieri-industria-e-minimi-retributivi) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=173 | tabella_retributiva | 2024-07-17 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=173) |
| https://www.businessonline.it/articoli/scatti-anzianita-contratto-calzaturiero-tabella-ogni-quanto-ci-sono-e-stipendio-di-quanto-aumenta.html | tabella_retributiva | 2024-07-17 | [↗](https://www.businessonline.it/articoli/scatti-anzianita-contratto-calzaturiero-tabella-ogni-quanto-ci-sono-e-stipendio-di-quanto-aumenta.html) |

??? note "Note di copertura"
    SALARY MODEL: conglobated (minimi retributivi include paga base, contingenza, and EDR). Modeled as base_salary with fixed_allowances: [] for all levels, level 8 included (the IND_FUN of the quadri is not modelled). Confirmed by stable coefficient ratios across all tranche dates (review of 2026-10-30).
    
    LEVEL 1 SPECIAL TRANCHE: separate wage correction from 1 January 2025 (EUR 1,502.46, up from EUR 1,315.70 at Aug 2024), independent of standard tranche dates Aug 2024/Aug 2025/Aug 2026. Confirmed by fiscoetasse.com (rinnovo 2024) and web search: Jan 2025=1502.46, Aug 2025=1530.00, Aug 2026=1557.00. Modeled as a four-period series for level 1 only.
    
    Workers covered: approximately 75,000 (Assocalzaturifici member companies). Agreement signed 2024-07-17; valid 2024-01-01 to 2026-12-31.
    
    INPS rates from 2026-industria.json (same sector as metalmeccanico). IRPEF 2026 brackets applied (L. 199/2025).
    
    APPRENTICESHIP (professionalizzante, art. 23, pp. 51-52 of the text of 17 July 2024): 80/90/100% of the minimo in three periods of a 36-month programme, 11/11/14 months for levels 8-7 and 6, 12/12/12 for levels 5 to 2s; level 1 is not a destination. The earlier splits (10/10/16 and 11/11/14) came from secondary sources and are corrected.
    
    APPRENTICE SENIORITY (Art. 23 Apprendistato, p. 52 of the CCNL industria delle calzature 17 July 2024, https://www.falc.biz/wp-content/uploads/2025/03/CCNL-contratto-collettivo-nazionale-di-lavoro-calzaturiero-2024.pdf, sha256 fd48de9dd4aa81fd5ca97c3dd94099d085ac61666831e6da37fe2fbab19558cf): 'L’anzianità durante il rapporto di apprendistato è utile per la maturazione e per la corresponsione degli aumenti periodici di anzianità. Gli aumenti saranno commisurati alle stesse percentuali del minimo contrattuale': the level increments, reduced by the apprenticeship percentage (seniority_increments.apprentice_level_amount and apprentice_pct_scaled).
    
    APPRENTICESHIP PERCENTAGE (art. 23, p. 52 of the text of 17 July 2024): '80% [90%, 100%] del minimo contrattuale del livello assegnato', the increments 'commisurati alle stesse percentuali del minimo contrattuale': the percentage reduces the minimo only, so the quadri function allowance is not reduced (apprenticeship_pct_relevant false).
    
    OBJECTIVE 1 AREAS (art. 23, p. 52): 'Nelle aree di cui all'obiettivo 1 del regolamento 93/2081/CEE ... 70% ... 80% ... 90% del minimo contrattuale del livello assegnato'; Protocollo n. 4 (p. 156) names Basilicata, Calabria, Campania, Puglia, Sardegna and Sicilia. The caller states Apprentice.objective_one_area: True pays the 70/80/90% tracks, False the 80/90/100% ones, unstated is a missing fact.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 58 B - Malattia, conservazione del posto e chiarimento a verbale, PDF p. 16, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/194333, sha256 b9fd63ceec2324fdcf4b96702f89ab5ce1b31df489027e81b81caca4c4132866): 'L'obbligo di conservazione del posto per l'azienda cesserà comunque ove nell'arco di 30 mesi si raggiungano i limiti predetti anche con più malattie con esclusione, per entrambi i limiti, dei periodi di ricovero ospedaliero. [...] il periodo di conservazione del posto si considera nell'ambito di un periodo mobile da determinare con riferimento ai 909 giorni di calendario immediatamente precedenti. Il periodo di conservazione del posto di 13 mesi è pari a 394 giorni di calendario' Modelled as sickness_rules.comporto_windows: 394 days within 909 days before the day, hospital stays left out. One illness keeps the job for the same 394 days, hospital stays left out, which the window holds. The pay is 100% to day 180 and 50% from the seventh month to the end of the comporto (arts. 86 and 108), counted per illness: the CCNL says nothing on summing episodes for the pay.
    
    TREDICESIMA RATEI (arts. 83, 93 and 103, pp. 125, 131 and 138): 'La tredicesima mensilità matura in misura proporzionale alle ore di effettiva prestazione', with the week 'nei primi 5 giorni' (art. 29, p. 83). Modelled as weekdays_share: a month worked in part accrues its accruing days from Monday to Friday over those of the month, each weekday the same hours. A company schedule of unequal days or weeks (art. 29 lets the company distribute the hours otherwise) is not read.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/calzaturiero-assocalzaturifici.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/calzaturiero-assocalzaturifici.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/calzaturiero-assocalzaturifici.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/calzaturiero-assocalzaturifici.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/calzaturiero-assocalzaturifici/example.py"
```
