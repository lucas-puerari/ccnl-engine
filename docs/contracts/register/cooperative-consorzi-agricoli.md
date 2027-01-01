# Registro tecnico: CCNL Cooperative e Consorzi Agricoli

| | |
|---|---|
| **Codice CNEL** | `A016` |
| **Settore** | cooperative e consorzi agricoli — impiegati e operai agricoli |
| **Famiglia** | `agricoltura` |
| **Settore fiscale** | `agricoltura` |
| **Ultimo rinnovo** | 2024-07-19 |
| **Lavoratori** | circa 60.000 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 33 su 141 |

[← Scheda del contratto](../cooperative-consorzi-agricoli.md)

??? note "Firmatari"
    - AGCI-Agrital
    - Confcooperative-Fedagripesca
    - Legacoop-Agroalimentare
    - FLAI-CGIL
    - FAI-CISL
    - UILA-UIL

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
| **Provenienza delle regole** | 52 verified / 5 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-07-19 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-02-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-14 | claude-opus-5-5 (ai) | corrected |
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-14: claude-opus-5-5"
    **Ambito:** Second review of the agricoltura group: minimi conglobati of the eight levels in the four tranches, monthly payments, fixed-term operai and scatti, against the signed verbale of 19 July 2024.

    - The 32 minimi match the signed All. n. 1 (p. 19, a scanned page read from the image; each tranche equals the one before plus the printed aumento): verified.
    - 14 monthly payments: the verbale names the 13ma and 14ma for the operai a tempo indeterminato (p. 14) but restates no clause for the impiegati: derived, no longer assumed.
    - Fixed-term operai are owed a terzo elemento of 30.44% instead of the monthly payments (p. 14): not modelled and not declared; now a limitation.
    - Scatti are not in the verbale: derived. The file applies the impiegati maximum of 12 to the operai, whose maximum is 5; the note said so but did not block: now a limitation from the 6th biennale.

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 34 - 13ma e 14ma mensilita' (p. 52): "La frazione di mese superiore a 15 giorni viene considerata come mese intero.". Match: more_than 15.

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** The seniority increments of the apprentices, Art. 24 - Apprendistato (PDF p. 40), found by a separate research session and checked again on the page.

    - The apprentice has the treatment of the permanent staff: seniority_increments.apprentice_level_amount.

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** Artt. 49 and 61 (PDF pp. 67, 81) of the stesura of 3 August 2022, text layer.

    - Operai: at most 5 increments, not the 12 of the impiegati; impiegati of levels 3, 4, 6, 7: 26.86, 24.79, 23.76, 22.21, not the operai amounts the file paid them.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - operai_seniority_over_five: Art. 61 caps permanent operai at five biennial increments, not six at 144 months. The agreement already specifies cadence_months=24, maximum_count_by_category.operaio=5 and the 2006-07-01 category-specific amounts for levels 3–7. compensation/element/services.py passes worker_cat

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Art. 60 of the verbale of 19 July 2024 (scanned pp. 14-15, read on the page images).

    - Added parameters.fixed_term_pay for the OTD: hourly pay with the 30.44% terzo elemento and twelve monthly payments.
    - Added the 8.63% TFR of art. 66 (stesura 2019-2023, p. 85) and took the terzo elemento out of the TFR base.
    - Chiarimento a verbale p. 86: the overtime hours worked with 'costanza e continuità' accrue the TFR at the 8.63% of art. 66 (no other rate; an independent reading found no reference to the 10% of the CCNL operai agricoli): parameters.fixed_term_pay.overtime_tfr_rate 0.0863.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 24 apprenticeship of the text signed 3 August 2022 (PDF p. 40), against the research of a separate model session.

    - The file paid apprentices 100% of the destination level; art. 24 pays by under-classification. Tracks added; the impiegati skip of the 5th level and the seasonal track remain a limitation.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source text.

    - Added the comporto window of the CCNL.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Travel allowance: the clause located in the cited file by sha256.

    - Applied: travel delegated to second-level bargaining.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:night_holiday], bands[3:night], bands[4:holiday], bands[5:night_holiday], bands[8:day_shift].
    - Left out: bands[6:night_shift]: more night_shift bands the engine cannot tell apart; bands[7:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind delegated applied by hand.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** Art. 24 apprenticeship (impiegati progression, seasonal cycles) and the OTD salario integrativo and overtime TFR of artt. 58, 60 and 66, read on the signed texts of 3 August 2022 and 19 July 2024 by sha256 and physical page.

    - The impiegati apprentices skip the 5th level (skipped_levels); the seasonal-cycle tracks of operai (3rd-5th) and impiegati (1st-4th) pay one level below for the first half, then the destination.
    - The terzo elemento and the overtime TFR of an OTD include the salario integrativo the employer states as a second-level element.
    - Settled by the maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the impiegato apprentice to the 6th starts at the 7th; the seasonal operai apprentices keep the permanent treatment; the overtime hour is paid on the minimo and the salario integrativo, its maggiorazione on the minimo.
    - Corrected: the overtime bands of art. 58 (operai 25% and 50%) and of art. 46 (impiegati 30% and 60%, on the elements of art. 48) by worker category.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Sickness integration of the operai (artt. 12 c), 62 and 63), read on the signed text of 19 July 2024 by sha256 and physical page.

    - Corrected: the operai had no employer integration (0/0 from a secondary site); art. 63 sets 80% of the national plus integrative tabular daily wage of 1 February for the OTI and of the salario medio convenzionale for the OTD, paid by the cassa extra legem or, for a cooperative that is not a member, by the employer (art. 12 c), PDF p. 43: 'dal 31.12.2015 le cooperative che non aderiscono a una cassa extra-legem saranno tenute a corrispondere direttamente agli operai a tempo determinato le integrazioni di malattia e infortunio di cui agli articoli 62 e 63 del presente CCNL.').
    - The OTI wage of 1 February is derived from the level minimum and the stated second-level elements, divided by 26 (art. 60, PDF p. 110).
    - OTD quote (PDF p. 117): 'Per gli operai a tempo determinato, resta confermato che l’integrazione salariale da parte delle Casse extra legem medesime dovrà assicurare un trattamento minimo, tra indennità di legge (nazionale e regionale) ed integrazione, pari all’80% del salario medio convenzionale previsto dai decreti ministeriali.' The provincial salario medio convenzionale is not sourceable as bundle data for 2026: the caller states it as the contractual daily wage of the episode.
    - Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): carenza days at 80%, no recognition condition, INPS share alone subtracted.
    - Not changed here: the impiegati keep the general rule of the bundle (no integration, 180 days in 12 months, unverified secondary source), which art. 50 (PDF pp. 98-99) contradicts: full pay for 3, 5 or 6 months and half pay for as many by seniority (under 5, 5 to 10, over 10 years), summed over 12 months, the job kept 12 months in 18.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Sickness pay and comporto of the impiegati and quadri (art. 50 a)), read on the signed text of 19 July 2024 by sha256 and physical page.

    - Corrected: the impiegati and quadri took the general rule of the bundle (no integration, 180 days in 12 months, unverified secondary source). Art. 50 a) (PDF p. 99): 'a) inferiore a 5 anni 3 3 / b) da 5 a 10 anni 5 5 / c) oltre i 10 anni 6 6' months of 'Corresponsione dello stipendio mensile' and 'di mezzo stipendio mensile', summed over 12 months.
    - Comporto (PDF p. 98): 'Nei casi di infortunio non sul lavoro o di malattia l’impiegato ha diritto alla conservazione del posto per un periodo massimo di 12 mesi, anche per più eventi, nell’arco degli ultimi 18 mesi.'
    - Quadri: art. 50 is in the 'PARTE IMPIEGATI E QUADRI' (PDF p. 90); the same rule is set for them. No dirigenti in the scope of the CCNL (art. 1).
    - Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the top band starts at 120 completed months.
    - Residual: the engine INPS coverage table has no entry for the impiegati and quadri of agriculture, so the INPS share stays unknown (provisional notice); the worker receives the CCNL salary either way on full-pay days.
    - Not changed: the 25% florovivaisti indemnity of art. 62 needs a sub-sector the bundle cannot select without making it a missing fact on every run.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 39 of the 2024-2027 consolidated agreement and level qualification tables

    - The full 2024-2027 consolidated agreement retains Art. 39: separate notice lengths for each cause and three level groups, beginning when communication is received.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** 4 October in the list of the holidays, print of July 2026, PDF p. 67.

    - 4 October searched on 23 December 2026: the print of July 2026 (PDF p. 67, sha256 2a3ccfd2...) has a closed list of holidays without it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: art. 28 (PDF p. 67), art. 46 (PDF p. 94) and art. 58 (PDF p. 107), page images.

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 50% for an operaio, 60% for an impiegato, at night 65%.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - Impiegati: for the contract institutes the day is the month divided by 26. The same divisor is given for the operai, not entered here.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1` | Livello 1° | € 2,303.40 | 2027-02-01 |
| `2` | Livello 2° | € 2,070.77 | 2027-02-01 |
| `3` | Livello 3° | € 1,906.06 | 2027-02-01 |
| `4` | Livello 4° | € 1,772.31 | 2027-02-01 |
| `5` | Livello 5° | € 1,685.38 | 2027-02-01 |
| `6` | Livello 6° | € 1,636.55 | 2027-02-01 |
| `7` | Livello 7° | € 1,518.40 | 2027-02-01 |
| `np` | Area non professionalizzati | € 1,280.82 | 2027-02-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| Verbale di accordo 19/07/2024 All. n.1: tabelle retributive conglobate per 8 livelli (1-7+np), 4 tranches 2024-2027. Seniority: Art. 61 (operai) e Art. 49 (impiegati). Indennità funzione quadri Art. 45 rivisitata dal 01/08/2024. | tabella_retributiva | 2024-07-19 | [↗](https://www.flai.it/wp-content/uploads/2018/11/CCNL-Cooperative-e-consorzi-agricoli-2024-2027.pdf) |

??? note "Note di copertura"
    CCNL A016 — Cooperative e Consorzi Agricoli. Conglobated model. 8 livelli: np-7-6-5-4-3-2-1. Divisore 169, 14 mesi. 4 tranches: apr-2024, mag-2025, mag-2026, feb-2027.
    
    Quadri: i livelli 1Q e 2Q del precedente impianto corrispondono a livello 1° e 2° con aggiunta dell'indennità di funzione quadri (Art. 45): 1Q +EUR 180→230/mese, 2Q +EUR 125→160/mese dal 01/08/2024. Modellata come fixed_allowance a 14 mensilità su ciascun livello.
    
    APPRENTICE SENIORITY (Art. 24 - Apprendistato, p. 40 of https://www.uila.eu/web/wp-content/uploads/2022/04/03_08_2022-STESURA-CCNL-COOPERATIVE-AGRICOLE-2019-2023.pdf, sha256 586ec86c279b9cf2484217d15e0e663985d32c3ed31a4e649e1574a1f594004b): 'A tutti gli apprendisti operai, in quanto lavoratori a tempo indeterminato si applicano le norme del CCNL relative a tale categoria pertanto agli stessi gli istituti contrattuali saranno corrisposti alle normali scadenze e non attraverso il terzo elemento. Analogamente agli apprendisti impiegati sarà garantito lo stesso trattamento previsto per gli altri impiegati a tempo indeterminato.' Reading: the apprentice matures the increments of the level, at its amounts (seniority_increments.apprentice_level_amount). The renewal of 19 July 2024 does not amend art. 24.
    
    APPRENTICE INPS RATES (contribution/2026/agricoltura.json): employer 10% plus NASpI 1.61% (INPS circ. 108/2018 par. 3.2, applied to the agricultural contribution by circ. 116/2013 par. 1) plus CISOA 1.50% (circ. 1/2023; 'CIS operai agricoli 1,5000' of circ. 43/2026 allegato 1) = 13.11% (4.61% and 6.11% in the first two years up to nine employees); worker 5.84%.
    
    COMPORTO OF SEVERAL ILLNESSES (Conservazione del posto, operai agricoli a tempo indeterminato, PDF p. 113, https://www.flai.it/wp-content/uploads/2018/11/CCNL-per-i-lavoratori-dipendenti-di-cooperative-e-consorzi-agricoli-2024-2027.pdf, sha256 2a3ccfd23d9545f5614e7af245eb51f60e89c323b1797b81b336d2d2d79e153e): 'L'operaio agricolo a tempo indeterminato, nel caso di malattia o di infortunio non sul lavoro, ha diritto alla conservazione del posto per un periodo di 180 giorni, anche per più eventi, nell'arco degli ultimi 12 mesi.' Modelled as sickness_rules.comporto_windows: 180 days within the 12 months before the day; the 12 months of a grave oncological illness in 18 are not modelled.
    
    APPRENTICESHIP (art. 24, CCNL of 19 July 2024, PDF pp. 61-62 and 64-65, https://www.flai.it/wp-content/uploads/2018/11/CCNL-per-i-lavoratori-dipendenti-di-cooperative-e-consorzi-agricoli-2024-2027.pdf, sha256 2a3ccfd23d9545f5614e7af245eb51f60e89c323b1797b81b336d2d2d79e153e; the same text in the stesura of 3 August 2022, pp. 40 and 42): professionalising destinations 1st-6th by under-classification (two levels below for 12 months, one below for 12, then the destination; the 6th after the first 12 months). The impiegati do not count the 5th level, 'riferito soltanto a qualifiche operaie' ('7°-6°-4°, 6°-4°-3°'; skipped_levels): the category is the stated worker category, a missing fact only for the destinations where it changes the level. Seasonal cycles ('più rapporti a tempo determinato', the fixed-term apprenticeship of D.Lgs. 81/2015 art. 44 c. 5): a fixed-term apprentice (Apprentice.fixed_term) is paid by the seasonal tracks, operai to the 3rd-5th and impiegati to the 1st-4th, 'a un livello inferiore a quello di arrivo per metà del periodo di apprendistato, successivamente [...] al livello di arrivo'. The half is read on Apprentice.programme_months and the months of apprenticeship service: the 'limite massimo di durata' of the apprenticeship runs on the service, the 48 months on the calendar 'dalla data di prima assunzione'. An impiegato to the 4th starts at the 6th, the 5th having only operai profiles (art. 19, PDF p. 54). An impiegato to the 6th starts at the 7th, not at the np area of the operai agricoli (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): two levels below the 6th falls outside the impiegati ladder). A fixed-term operaio apprentice of the seasonal cycles is paid as the permanent operai (monthly pay, extra months, leave, TFR over 13.5): art. 24 gives every apprentice operaio that treatment and 'Gli operai apprendisti a tempo determinato possono essere retribuiti con le stesse modalità previste per gli operai a tempo indeterminato' (PDF p. 65), the reading more favourable to the worker (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading)).
    
    OTD (art. 60, PDF pp. 110-111, and art. 66 with its dichiarazioni a verbale, PDF pp. 119-120, of the CCNL of 19 July 2024, https://www.flai.it/wp-content/uploads/2018/11/CCNL-per-i-lavoratori-dipendenti-di-cooperative-e-consorzi-agricoli-2024-2027.pdf, sha256 2a3ccfd23d9545f5614e7af245eb51f60e89c323b1797b81b336d2d2d79e153e; verbale of 19 July 2024, pp. 14-15): a fixed-term operaio is paid the hours worked (PeriodFacts.ordinary_hours_worked, minimo over 169) with the terzo elemento of 30.44% on them and on the overtime hours, outside the TFR base; TFR 8.63% 'sull'insieme del minimo contrattuale nazionale conglobato e del salario integrativo', also on the salario of the overtime hours worked with 'costanza e continuità' (OvertimeEvent.non_occasional); no extra month and no leave pay accrue (parameters.fixed_term_pay). The salario integrativo is 'fissato in sede di contratto di II livello' (territoriale, di settore merceologico, aziendale o consortile, art. 3, PDF p. 14), which the bundle does not hold: the employer states it as EmployerProfile.second_level_elements (territorial or company, TFR-relevant), paid by the hour with the minimo; 'Sul salario integrativo si applica il terzo elemento' (TERZO_ELEMENTO include_territorial and include_company), and it joins the salario of the overtime TFR (fixed_term_pay.overtime_tfr_second_level). The ferie the OTD takes are hours not worked, unpaid: the terzo elemento is their 'mera anticipazione economica'. The overtime hour of the operai is paid on the minimo and the salario integrativo, its maggiorazione on the minimo (art. 60 'lavoro straordinario [...] su entrambe le voci salariali'; art. 58 'Le maggiorazioni [...] opereranno sulla retribuzione (minimo contrattuale nazionale conglobato)'; time_supplements.hourly_base_method minimo_e_secondo_livello, premium_base minimo_tabellare): maintainer decision of 2026-12-06 (general criterion: worker-favourable reading). The night, holiday and shift supplements stay on the minimo.
    
    OVERTIME (art. 58, PDF p. 107, for the operai; art. 46, PDF p. 94, with art. 48, PDF pp. 95-96, for the impiegati; https://www.flai.it/wp-content/uploads/2018/11/CCNL-per-i-lavoratori-dipendenti-di-cooperative-e-consorzi-agricoli-2024-2027.pdf, sha256 2a3ccfd23d9545f5614e7af245eb51f60e89c323b1797b81b336d2d2d79e153e): operai 25% weekday, 50% holiday, impiegati 30% and 60%, by worker category (the bands of a category need Employment.category). The operai hour is paid on the minimo and the salario integrativo, the maggiorazione on the minimo; the impiegati hour and maggiorazione on the minimo, the minimo di stipendio integrativo and the seniority (OvertimeBand.hour_base and premium_base). The text lists no overtime at night: 50%, the rate of the lavoro notturno; overtime on a holiday night 65%, the rate of the lavoro festivo notturno (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading)). The earlier bands (20%, 15%, 40%) came from a secondary source and were corrected.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/cooperative-consorzi-agricoli.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/cooperative-consorzi-agricoli.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/cooperative-consorzi-agricoli.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/cooperative-consorzi-agricoli.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/cooperative-consorzi-agricoli/example.py"
```
