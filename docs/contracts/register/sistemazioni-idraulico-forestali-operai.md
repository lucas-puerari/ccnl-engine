# Registro tecnico: CCNL Sistemazioni Idraulico-Forestali e Idraulico-Agraria (Operai OTI)

| | |
|---|---|
| **Codice CNEL** | `A181` |
| **Settore** | sistemazioni idraulico-forestali e idraulico-agrarie — operai a tempo indeterminato |
| **Famiglia** | `bonifica-forestazione` |
| **Settore fiscale** | `agricoltura` |
| **Ultimo rinnovo** | 2025-12-04 |
| **Lavoratori** | circa 860 |
| **Versione delle regole** | `2026.1` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | da leggere |

[← Scheda del contratto](../sistemazioni-idraulico-forestali-operai.md)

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
| **Limiti di questo contratto** | — |

Semplificazioni documentate: 2. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 31 verified / 1 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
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
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 14 - Mensilità aggiuntive (13ª e 14ª) (p. 43): "dette mensilità aggiuntive sono frazionabili in dodicesimi nell’ipotesi di inizio o di cessazione del rapporto nel corso dell’anno. [...] La frazione di mese superiore a 15 giorni viene considerata come un mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** Minimum pay of the operai forestali con rapporto di lavoro a tempo indeterminato from 1 January 2026, 2027 and 2028 against the tables of the signed 2025 renewal (Allegati B, C, C1, scanned pages read as images). AI review only.

    - The 2026-2028 minimums now cite the TOTALE NAZIONALE CONGLOBATO of the signed tables (pp. 29-31) instead of a secondary site and the Art. 35 parameters.
    - Level 3 in 2027 and 2028 was 1 cent below the table (1.507,53 and 1.528,09) and level 4 in 2026 1 cent above (1.537,90).

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - regional_seniority_cirl: For operai, the cited national agreement does not prescribe seniority increments: Art. 41 awards biennial increments to impiegati only; Art. 52 lists operai pay as national minimum plus regional supplementary salary, unchanged in the 2025 renewal. The agreement JSON has maximum_c

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source text.

    - Added the comporto window of the CCNL.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Rules of the 2021 text against the OCR of the renewal signed on 4 December 2025, from the research of a separate model session.

    - Arts. 49 (levels 1-5, parameters 100-123) and 52 (divisors 26 and 169) are reproduced in the renewal (PDF pp. 20-22); art. 7 is not amended.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.
    - Left out: bands[0:night]: quote skipped; bands[1:night_shift]: quote skipped; bands[2:holiday]: quote skipped; bands[3:sunday]: quote skipped; bands[4:night_holiday]: quote skipped; bands[5:night_holiday_shift]: quote skipped.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Whether and how apprentices accrue seniority increments.

    - Art. 7 - Inquadramento e retribuzione (PDF p. 33): A tutti gli apprendisti operai, in quanto lavoratori a tempo indeterminato, si applicano le norme del CCNL relative a tale categoria, pertanto agli stessi gli istituti contrattuali saranno corrisposti alle normali scadenze.
    - The apprentice_seniority limitation is replaced by the rule the text gives.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The INPS rates of the agricultural apprentices against the INPS circulars 140/2012, 116/2013, 108/2018, 1/2023 and 43/2026.

    - The apprentice rates are sourced: employer 10% (L. 296/2006 art. 1 c. 773; INPS circ. 108/2018 p. 11), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978), CISOA 1.50% (circ. 1/2023 p. 3), the general apprentice regime applying to the agricultural contribution too (circ. 116/2013 p. 2). The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 43/2026 p. 3) not used by this CCNL.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Night, holiday, Sunday, rest-day and shift supplements against the signed text.

    - The file had no supplement band.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** Arts. 7, 14, 41, 50 and 52 of the signed text and the renewal of 4 December 2025: apprenticeship tracks, extra months, seniority, the hourly base and the overtime bands; closes apprenticeship_duration_mapping.

    - Art. 7 is common to operai and impiegati and its table is by level: O3, O4 and O5 confirmed; O2 added at O1 for its 20 months (maintainer decision of 2026-12-06, general criterion).
    - Art. 14 (p. 43): 13th and 14th, 14 payments. Art. 52 (p. 88): the operai have no scatti, art. 41 gives them to the impiegati.
    - Art. 50 (pp. 86-87): the maggiorazioni on the minimo conglobato plus the salario integrativo regionale, divisor 169: the hourly base was the minimo alone and unverified; the overtime bands cited a payroll site instead of the text.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The INPS sector of the employers of the CCNL and the CISOA of its operai and apprentices, against the INPS classification manual of May 2021, circ. 1/2023, circ. 104/2023 and allegato 1 to circ. 43/2026.

    - Corrected: meta.inps_sectors agricoltura and edilizia with inps_sector_default; the manual assigns sistemazione e manutenzione agraria e forestale to the agricoltura CSC 50102 (PDF p. 47) and gives CSC 11303 to the costruzione di opere idrauliche (p. 159). CSC 20102 and 41303 not offered, recorded.
    - Corrected: the apprentice note states the agricultural CISOA once, conditional on the agricultural classification.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Notice article and adjacent PDF pages compared against the agreement level codes and dated sources.

    - The agreement already relies on the 2021-2024 terms; the 2023 PDF reproduces this article.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** 4 October in the list of the holidays, coordinated text of the renewal of 4 December 2025, PDF p. 39.

    - 4 October searched on 23 December 2026: the coordinated text of the renewal of 4 December 2025 (PDF p. 39, sha256 2d18f9e2...) has a closed list of holidays without it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: arts. 10 and 11 (PDF p. 39) and 50 (PDF pp. 86-87) of the CCNL 2025-2028, page images.

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 50%, at night 66%.
    - The overtime at night on a festive day had no rate: row 9 of art. 50 pays 66%.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 52: monthly pay divided by 26 for the day and by 169 for the hour.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `O5` | Operaio OTI 5° livello | € 1,695.97 | 2028-01-01 |
| `O4` | Operaio OTI 4° livello | € 1,596.98 | 2028-01-01 |
| `O3` | Operaio OTI 3° livello | € 1,528.09 | 2028-01-01 |
| `O2` | Operaio OTI 2° livello | € 1,491.16 | 2028-01-01 |
| `O1` | Operaio OTI 1° livello | € 1,376.66 | 2028-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "sistemazioni-idraulico-forestali-operai/structural_rules_from_2021_text · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    Structural rules: arts. 49 and 52 as reproduced by the renewal of 4 December 2025 (OCR read, PDF pp. 20-22: levels 1-5, divisors 26 and 169); art. 7 from the 2021-2024 text, which the renewal does not amend.

    **Ambito registrato:** si applica `base_salary`.

    **Nota di chiusura:** Resolved: renewal of 4 December 2025 read on 2026-11-15.

### Senza effetto sugli importi

!!! note ""
    Serie retributiva starts 01/01/2026 (first tranche with primary-source data). Retroactive 2025 tabella not available in machine-readable form; pre-2026 amounts omitted.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| Tabella retributiva operai OTI CCNL A181 rinnovo 04/12/2025. Tranches 01/01/2026, 01/01/2027, 01/01/2028. Conglobato. Parametri Art. 49 CCNL 2021: L1=100, L2=108, L3=111, L4=116, L5=123. | tabella_retributiva | 2025-12-04 | [↗](https://redigo.info/) |
| CCNL previgente 2021: Art. 49 parametri operai, Art. 7 apprendistato sotto-inquadramento, Art. 52 modello conglobato div=169. Structural rules carried forward to 2025 rinnovo (2025 PDF image-only; full text unavailable). | altro | 2021-01-01 | [↗](https://www.flai.it/wp-content/uploads/2023/05/CCNL-Idraulico-Forestale-2023.pdf) |
| CCNL per gli addetti ai lavori di sistemazione idraulico-forestale e idraulico-agraria, 2025-2028 | associazione | — | [↗](https://www.flai.it/wp-content/uploads/2018/11/CCNL-Idraulico-Forestale-2025-2028.pdf) |
| CIMIF, regolamento nel modulo prestazioni 2024 | associazione | — | [↗](https://www.fondocimif.it/wp-content/uploads/2024/07/MOD_01R-Modulo-Richiesta-prestazioni-spese-sanitarie-Cimif-2024-1.pdf) |

??? note "Note di copertura"
    CCNL A181 — Sistemazioni Idraulico-Forestali (Operai OTI). Split from impiegati contract: salary bands overlap, requiring separate files for correct engine ordering and under-classification apprenticeship. 5 livelli operai (O1-O5). Conglobato. Divisore 169, 14 mensilita.
    
    OVERTIME/LEAVE/ABSENCE (L3): Art. 50 CCNL 2023 — straordinario diurno 24%, notturno straordinario 38%, festivo straordinario 50%. Ferie 22 giorni (orario su 5 giorni, Art. 12). Malattia: trattamento INPS; nessuna integrazione datoriale a livello CCNL nazionale (Art. 60). Assenza: divisore 26. Rates from 2023 CCNL PDF; 2025 rinnovo structural rules assumed unchanged (text image-only).
    
    APPRENTICE SENIORITY (art. 7, PDF p. 33): the apprentice operai follow the rules of the operai, and the CCNL pays seniority increments to the impiegati only (art. 41); the operai OTI are paid the minimo conglobato and the regional salario integrativo (art. 52 c. 5, renewal of 4 December 2025): no increment (apprentice_amount 0).
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 62 - Conservazione del posto, PDF p. 75, https://www.flai.it/wp-content/uploads/2023/05/CCNL-Idraulico-Forestale-2023.pdf, sha256 fb09d06825c27a3abb8081bec9e1645f17e51920559a6406323225d26b549461): 'L'operaio a tempo indeterminato, nel caso di malattia o di infortunio, ha diritto alla conservazione del posto per un periodo di 180 giorni, anche per più eventi, nell'arco degli ultimi 12 mesi.' Modelled as sickness_rules.comporto_windows: 180 days within the 12 months before the day; the fixed-term workers' 12 months in 24 are not modelled.
    
    APPRENTICESHIP (art. 7, PDF pp. 31-33): one article for operai and impiegati (it sets the sickness of 'OPERAI' and of 'IMPIEGATI' apart and then speaks of 'tutti gli apprendisti operai'), whose table is by final level: 2 = 20 months (10 + 10), 3 = 22 (10 + 6 + 6), 4 = 32 (12 + 12 + 8), 5 = 36 (12 + 12 + 12); the operai are classified in the levels 1 to 5 of art. 49 (pp. 82-84), so O2 to O5 read their own row; level 1 has none. First period two levels below the final level, second one below, third at the final level (p. 32-33). O2 has no level two below: its first period is at O1, the lowest level, as the second: 20 months at O1 (maintainer decision of 2026-12-06, general criterion: the only reading that does not go below the floor of the classification). The renewal of 4 December 2025 does not amend art. 7. The tracks hold the maximum durations; a shorter plan or the seasonal cycles of p. 35 (one level below for half the period) are stated by the caller through Apprentice.levels_below.
    
    APPRENTICE INPS RATES: for an employer classified in the agricoltura (see the INPS CLASSIFICATION note), the CISOA of the 'imprese agricole' of INPS circ. 1/2023 (https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2023/01/Circolare_14038/Allegati/14955_Circolare-numero-1-del-04-01-2023.pdf, sha256 722fdf7ee788960fcd542555958f1ce347e3e06b202f36260af8b89f46d54201) p. 3: the CISOA covers 'i lavoratori agricoli operai, impiegati, quadri e apprendisti professionalizzanti dipendenti da imprese agricole con contratto di lavoro a tempo indeterminato' (circ. 77/2017) and, from 1 January 2022, the first- and third-level apprentices; the employer pays a contribution 'pari all’1,50% dell’imponibile contributivo' on their pay too (pp. 3 and 5). The operai OTI rate of the agricoltura holds it: 'CIS operai agricoli 1,5000' within the 'Totale a carico azienda 33,9530' of allegato 1 to INPS circ. 43/2026 (https://www.fiscoetasse.com/files/21591/circolare-n43-del-07-04-2026-allegato1.pdf, sha256 39a526358cec2ec2bd75e468c07a5cd72dc2bade525aeb80ee4e605ba4f16194, p. 1). An apprentice of such an employer owes the agricultural apprentice rates, employer 13.11%: 10% of L. 296/2006 art. 1 c. 773 (INPS circ. 108/2018 p. 11; 1.5% and 3% in the first two years up to nine employees), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978) and CISOA 1.50%; worker 5.84%. The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (circ. 116/2013 p. 2; maintainer decision of 2026-12-05). An employer classified in the edilizia owes the apprentice rates of that sector, without CISOA. The cooperatives of L. 240/1984 follow another regime (circ. 1/2023 p. 3) not used by this CCNL.
    
    INPS CLASSIFICATION: INPS classifies an employer by the activity it carries out, not by the CCNL it applies: the ATECO table 'lascia impregiudicato il potere dell’Istituto di inquadrare i datori di lavoro in uno dei settori normativamente previsti in funzione dell’attività svolta' (INPS Manuale di classificazione dei datori di lavoro, May 2021 (https://www.inps.it/content/dam/inps-site/pdf/allegati/3212KEY-manuale_di_classificazione_dei_datori_di_lavoro_maggio_2021.pdf, sha256 ad8704fbb47ccf22b7f3728a2537351294a12b2aa031a7bb2cce88121d884678), PDF p. 3). The manual assigns 'Le imprese singole o associate che svolgono lavori di sistemazione e manutenzione agraria e forestale e di verde pubblico e privato' to the 'settore Agricoltura, CSC 50102, trattandosi di attività connesse all’agricoltura (Messaggio n. 5850 del 12.1.1990)' (PDF p. 47); it lists the CSC 50102 and 20102 for '02.10.00 Silvicoltura e altre attività forestali' and '02.40.00 Servizi di supporto per la silvicoltura' (pp. 49-50) and the CSC 11303 (industria, edilizia) and 41303 (artigianato) for '42.91.00 Costruzione di opere idrauliche' (p. 159). meta.inps_sectors lists agricoltura and edilizia; EmployerProfile.inps_sector chooses, and without it the run reads the agricoltura, the core activity of the CCNL, with a notice that does not block it. The employer's actual classification governs; not offered: the CSC 20102 (settore 2, enti pubblici: a region or public body employing the workers directly), whose rates no sector file holds, and the CSC 41303, since the artigianato file holds the generic artisan table, not the building one.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/sistemazioni-idraulico-forestali-operai.json): requisiti, regole, limiti e casi di prova.
- Esame del testo: assente: testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/sistemazioni-idraulico-forestali-operai.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/sistemazioni-idraulico-forestali-operai.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/sistemazioni-idraulico-forestali-operai/example.py"
```
