# Registro tecnico: CCNL Sistemazioni Idraulico-Forestali e Idraulico-Agraria (Impiegati)

| | |
|---|---|
| **Codice CNEL** | `A181` |
| **Settore** | sistemazioni idraulico-forestali e idraulico-agrarie — impiegati |
| **Famiglia** | `bonifica-forestazione` |
| **Settore fiscale** | `agricoltura` |
| **Ultimo rinnovo** | 2025-12-04 |
| **Lavoratori** | circa 860 |
| **Versione delle regole** | `2026.1` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 1 su 1 |

[← Scheda del contratto](../sistemazioni-idraulico-forestali-impiegati.md)

??? note "Firmatari"
    - AGCI-Agrital
    - Confcooperative-Fedagripesca
    - Confcooperative-Lavoro-e-Servizi
    - Federforeste
    - Legacoop-Agroalimentare
    - FAI-CISL
    - FLAI-CGIL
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
| **Limiti di questo contratto** | termination_notice |

Semplificazioni documentate: 4. Funzioni mancanti: 1. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 34 verified / 1 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-12-04 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2028-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 14 - Mensilità aggiuntive (13ª e 14ª) (p. 43): "dette mensilità aggiuntive sono frazionabili in dodicesimi nell’ipotesi di inizio o di cessazione del rapporto nel corso dell’anno. [...] La frazione di mese superiore a 15 giorni viene considerata come un mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** Minimum pay of the impiegati forestali from 1 January 2026, 2027 and 2028 against the tables of the signed 2025 renewal (Allegati B, C, C1, scanned pages read as images). AI review only.

    - The 2026-2028 minimums now cite the TOTALE NAZIONALE CONGLOBATO of the signed tables (pp. 29-31) instead of a secondary site and the Art. 35 parameters.
    - The signed tables disagree on level 4 in 2026: p. 29 prints 1.618,07, p. 30 carries 1.617,94 as the pay of 1 January 2027 before the 39,54 increase that reaches 1.657,48. The 2026 table of p. 29 is used for 2026; the 2027 and 2028 totals are those printed.

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** The seniority increments of the apprentices, Art. 7 - Apprendistato, Inquadramento e retribuzione (PDF p. 33), found by a separate research session and checked again on the page.

    - The apprentice has the treatment of the permanent staff: seniority_increments.apprentice_level_amount.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of art. 44 (12 months within the last 24); the pay bands summed over 12 months stay outside the model.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Rules of the 2021 text against the OCR of the renewal signed on 4 December 2025, from the research of a separate model session.

    - IND_FUNZIONE is 103.00 until 31 July 2026 and 120.00 from 1 August 2026 (art. 36 point 2, PDF p. 17), not from 1 January 2026.
    - The renewal does not reproduce arts. 7, 35 and 41: their 2021 text stays in force.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.
    - Left out: bands[0:night]: quote skipped; bands[1:holiday]: quote skipped; bands[2:sunday]: quote skipped; none.shift_work: skipped.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:sunday], none.shift_work.
    - Left out: travel: kind expenses_only applied by hand.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Additional months (art. 14) and seniority increments (art. 41) of the impiegati, on the signed text read by OCR on the page images.

    - The 14 monthly payments and the twelve biennial increments of the file match arts. 14 and 41; they had no source.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The INPS rates of the agricultural apprentices against the INPS circulars 140/2012, 116/2013, 108/2018, 1/2023 and 43/2026.

    - The apprentice rates are sourced: employer 10% (L. 296/2006 art. 1 c. 773; INPS circ. 108/2018 p. 11), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978), CISOA 1.50% (circ. 1/2023 p. 3), the general apprentice regime applying to the agricultural contribution too (circ. 116/2013 p. 2). The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 43/2026 p. 3) not used by this CCNL.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The INPS sector of the employers of the CCNL and the CISOA of its operai and apprentices, against the INPS classification manual of May 2021, circ. 1/2023, circ. 104/2023 and allegato 1 to circ. 43/2026.

    - Corrected: meta.inps_sectors agricoltura and edilizia with inps_sector_default; the manual assigns sistemazione e manutenzione agraria e forestale to the agricoltura CSC 50102 (PDF p. 47) and gives CSC 11303 to the costruzione di opere idrauliche (p. 159). CSC 20102 and 41303 not offered, recorded.
    - Corrected: the apprentice note states the agricultural CISOA once, conditional on the agricultural classification.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 44 A of the CCNL 2021-2024 (PDF pp. 75-76, printed 74-75), unchanged by the renewal of 4 December 2025: sick pay and comporto of the impiegati.

    - The bundle paid the whole pay for 180 days to every impiegato: the CCNL pays 3, 5 or 6 months in full and as many at half pay by seniority, over the sickness of the last 12 months.
    - The comporto of 12 months in 24 is confirmed.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 35, 36 and 37 of the CCNL 2021-2024 (PDF pp. 67-71; pp. 69 and 71 read on the page image): the category of each level and the premiums.

    - No level named its category, so a run that did not state it left out the night, Sunday and holiday premiums and assumed the INPS rates.
    - The three supplement bands were for the impiegati only: a quadro of level I6Q was refused on that work. Art. 37 does not set the quadri apart.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** 4 October in the list of the holidays, coordinated text of the renewal of 4 December 2025, PDF p. 39.

    - 4 October searched on 23 December 2026: the coordinated text of the renewal of 4 December 2025 (PDF p. 39, sha256 2d18f9e2...) has a closed list of holidays without it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 7 (PDF pp. 31-32) and 36 (p. 69) of the text 2021-2024, read on the images of the pages, and the same articles of the text 2025-2028 (PDF pp. 32-33 and 70), read on its text layer.

    - The apprentice for quadro counted the quadro as a level above the 6th: the second period paid the whole minimum of the destination. The table has a row for level 2 and the file had no track for it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 37, PDF p. 71, and arts. 10 and 11, p. 38; renewal of 2025, p. 17 (page images); art. 39, p. 72 (text layer).

    - Overtime on a holiday was 50%: 60%.
    - Overtime on a Sunday was that of a working day: 60%.
    - Overtime on a holiday at night had no rate and was refused: 65%.
    - The hour held the indennità di funzione of the quadri, which art. 39 c. 3 does not list.
    - 30% and 50% match.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 39: monthly pay divided by 26 for the day and by 169 for the hour.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `I6Q` | Impiegato 6° livello — Quadro (Art. 36 CCNL) | € 2,096.06 | 2028-01-01 |
| `I6` | Impiegato 6° livello | € 2,096.06 | 2028-01-01 |
| `I5` | Impiegato 5° livello | € 1,827.20 | 2028-01-01 |
| `I4` | Impiegato 4° livello | € 1,680.07 | 2028-01-01 |
| `I3` | Impiegato 3° livello | € 1,579.55 | 2028-01-01 |
| `I2` | Impiegato 2° livello | € 1,488.46 | 2028-01-01 |
| `I1` | Impiegato 1° livello | € 1,376.66 | 2028-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "sistemazioni-idraulico-forestali-impiegati/ind_funzione_transition_date · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    IND_FUNZIONE quadri (art. 36 point 2, renewal of 4 December 2025, PDF p. 17): 103.00 EUR/month, 120.00 from 1 August 2026.

    **Ambito registrato:** si applica `base_salary`; livello: I6Q.

    **Nota di chiusura:** Resolved: art. 36 of the 2025 renewal dates the 120.00 from 1 August 2026, read on 2026-11-15.

!!! note "sistemazioni-idraulico-forestali-impiegati/structural_rules_from_2021_text · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    Structural rules (Art. 7, 35, 41) from the 2021-2024 CCNL text: the renewal of 4 December 2025 (OCR read, PDF pp. 17-18) reproduces art. 39 (divisors 26 and 169, minimum increases) and does not amend arts. 7, 35 and 41.

    **Ambito registrato:** si applica `base_salary`.

    **Nota di chiusura:** Resolved: renewal of 4 December 2025 read on 2026-11-15; arts. 7, 35 and 41 unchanged.

### Senza effetto sugli importi

!!! note ""
    Serie retributiva starts 01/01/2026 (first tranche with primary-source data). Retroactive 2025 tabella not available in machine-readable form; pre-2026 amounts omitted.

!!! note ""
    Apprendistato: livelli I1 e I2 esclusi da destination_levels (engine requires at least 2 levels below minimum; I2 at order=2 cannot go 2 below). Only I3, I4, I5, I6, I6Q supported.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| Tabella retributiva impiegati CCNL A181 rinnovo 04/12/2025. Tranches 01/01/2026, 01/01/2027, 01/01/2028. Conglobato. Parametri Art. 35 CCNL 2021: L1=100, L2=108, L3=115, L4=122, L5=133, L6=152. Pre-2026 amounts not modelled: table not available in machine-readable form. | tabella_retributiva | 2025-12-04 | [↗](https://www.lavoro-economia.it/?c=9) |
| CCNL previgente 2021: Art. 35 parametri impiegati, Art. 41 scatti anzianita, Art. 7 apprendistato sotto-inquadramento, Art. 36 IND_FUNZIONE quadri, Art. 52 modello conglobato div=169. Structural rules carried forward to 2025 rinnovo (2025 PDF image-only; full text unavailable). | altro | 2021-01-01 | [↗](https://www.flai.it/wp-content/uploads/2023/05/CCNL-Idraulico-Forestale-2023.pdf) |

??? note "Note di copertura"
    CCNL A181 — Sistemazioni Idraulico-Forestali (Impiegati). Split from operai contract: salary bands overlap, requiring separate files for correct engine ordering and under-classification apprenticeship. 7 livelli impiegati (I1-I6, I6Q). Conglobated model. Divisore 169, 14 mensilita.
    
    Seniority: Art. 41 CCNL 2021 — 12 scatti biennali. Amounts per level confirmed from 2021 previgente text; carried forward to 2025 rinnovo (structural rules unchanged per summary).
    
    OVERTIME/LEAVE/ABSENCE (L3): Art. 37 CCNL 2023 — straordinario 30%, notturno 50%, festivo 50%. Ferie 22 giorni (orario su 5 giorni, Art. 12). Malattia: integrazione datoriale al 100% per max 6 mesi (Art. 44). Assenza: divisore 26. Rates from 2023 CCNL PDF; 2025 rinnovo structural rules assumed unchanged (text image-only).
    
    APPRENTICE SENIORITY (Art. 7 - Apprendistato, Inquadramento e retribuzione, p. 33 of https://www.flai.it/wp-content/uploads/2023/05/CCNL-Idraulico-Forestale-2023.pdf, sha256 fb09d06825c27a3abb8081bec9e1645f17e51920559a6406323225d26b549461): 'Agli apprendisti impiegati spetta lo stesso trattamento previsto per gli impiegati a tempo indeterminato.' Reading: the apprentice matures the increments of the level, at its amounts (seniority_increments.apprentice_level_amount). Art. 41 gives the clerks a fixed increment per biennium; the renewal of 4 December 2025 does not amend arts. 7 or 41.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 44, CCNL 2021-2024, PDF p. 75, https://www.flai.it/wp-content/uploads/2023/05/CCNL-Idraulico-Forestale-2023.pdf, sha256 fb09d06825c27a3abb8081bec9e1645f17e51920559a6406323225d26b549461; not changed by the 2025 renewal): 'Nei casi di infortunio o di malattia l'impiegato ha diritto alla conservazione del posto per un periodo massimo di 12 mesi, anche per più eventi, nell'arco degli ultimi 24 mesi.' Modelled as sickness_rules.comporto_windows (365 days within 24 months).
    
    APPRENTICE INPS RATES: for an employer classified in the agricoltura (see the INPS CLASSIFICATION note), the CISOA of the 'imprese agricole' of INPS circ. 1/2023 (https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2023/01/Circolare_14038/Allegati/14955_Circolare-numero-1-del-04-01-2023.pdf, sha256 722fdf7ee788960fcd542555958f1ce347e3e06b202f36260af8b89f46d54201) p. 3: the CISOA covers 'i lavoratori agricoli operai, impiegati, quadri e apprendisti professionalizzanti dipendenti da imprese agricole con contratto di lavoro a tempo indeterminato' (circ. 77/2017) and, from 1 January 2022, the first- and third-level apprentices; the employer pays a contribution 'pari all’1,50% dell’imponibile contributivo' on their pay too (pp. 3 and 5). The operai OTI rate of the agricoltura holds it: 'CIS operai agricoli 1,5000' within the 'Totale a carico azienda 33,9530' of allegato 1 to INPS circ. 43/2026 (https://www.fiscoetasse.com/files/21591/circolare-n43-del-07-04-2026-allegato1.pdf, sha256 39a526358cec2ec2bd75e468c07a5cd72dc2bade525aeb80ee4e605ba4f16194, p. 1). An apprentice of such an employer owes the agricultural apprentice rates, employer 13.11%: 10% of L. 296/2006 art. 1 c. 773 (INPS circ. 108/2018 p. 11; 1.5% and 3% in the first two years up to nine employees), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978) and CISOA 1.50%; worker 5.84%. The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (circ. 116/2013 p. 2; maintainer decision of 2026-12-05). An employer classified in the edilizia owes the apprentice rates of that sector, without CISOA. The cooperatives of L. 240/1984 follow another regime (circ. 1/2023 p. 3) not used by this CCNL.
    
    INPS CLASSIFICATION: INPS classifies an employer by the activity it carries out, not by the CCNL it applies: the ATECO table 'lascia impregiudicato il potere dell’Istituto di inquadrare i datori di lavoro in uno dei settori normativamente previsti in funzione dell’attività svolta' (INPS Manuale di classificazione dei datori di lavoro, May 2021 (https://www.inps.it/content/dam/inps-site/pdf/allegati/3212KEY-manuale_di_classificazione_dei_datori_di_lavoro_maggio_2021.pdf, sha256 ad8704fbb47ccf22b7f3728a2537351294a12b2aa031a7bb2cce88121d884678), PDF p. 3). The manual assigns 'Le imprese singole o associate che svolgono lavori di sistemazione e manutenzione agraria e forestale e di verde pubblico e privato' to the 'settore Agricoltura, CSC 50102, trattandosi di attività connesse all’agricoltura (Messaggio n. 5850 del 12.1.1990)' (PDF p. 47); it lists the CSC 50102 and 20102 for '02.10.00 Silvicoltura e altre attività forestali' and '02.40.00 Servizi di supporto per la silvicoltura' (pp. 49-50) and the CSC 11303 (industria, edilizia) and 41303 (artigianato) for '42.91.00 Costruzione di opere idrauliche' (p. 159). meta.inps_sectors lists agricoltura and edilizia; EmployerProfile.inps_sector chooses, and without it the run reads the agricoltura, the core activity of the CCNL, with a notice that does not block it. The employer's actual classification governs; not offered: the CSC 20102 (settore 2, enti pubblici: a region or public body employing the workers directly), whose rates no sector file holds, and the CSC 41303, since the artigianato file holds the generic artisan table, not the building one.
    
    CATEGORIES: art. 35 (PDF pp. 67-69) 'Gli impiegati forestali si classificano in sei livelli' and each declaratoria opens with 'Appartengono a questo livello gli impiegati': levels I1 to I6 hold impiegati only. Art. 36 puts the quadri 'nell’ambito del predetto livello degli impiegati', the 6th: they are level I6Q, with the function allowance. Art. 37 (PDF p. 71) prints one column of premiums for all of them.
    
    APPRENTICESHIP (art. 7, PDF pp. 31-32; art. 36, p. 69): the levels below are counted on the six levels of art. 35. The quadro is of the 6th level, with an allowance, and is not a level of the count. An apprentice for level 2 is paid at level 1 for the 20 months of the table.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/sistemazioni-idraulico-forestali-impiegati.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/sistemazioni-idraulico-forestali-impiegati.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/sistemazioni-idraulico-forestali-impiegati.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/sistemazioni-idraulico-forestali-impiegati.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/sistemazioni-idraulico-forestali-impiegati/example.py"
```
