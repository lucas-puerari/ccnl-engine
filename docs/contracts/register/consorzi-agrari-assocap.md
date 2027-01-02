# Registro tecnico: CCNL Consorzi Agrari (ASSOCAP-FLAI-FAI-UILA)

| | |
|---|---|
| **Codice CNEL** | `A141` |
| **Settore** | Agricoltura |
| **Famiglia** | `agricoltura` |
| **Settore fiscale** | `agricoltura` |
| **Ultimo rinnovo** | 2023-12-12 |
| **Lavoratori** | circa 2.133 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 5 su 122 |

[← Scheda del contratto](../consorzi-agrari-assocap.md)

??? note "Firmatari"
    - ASSOCAP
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

Semplificazioni documentate: 2. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 48 verified / 18 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2023-12-12 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-10 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 41 - Tredicesima e quattordicesima mensilità (p. 40): "In caso di inizio o di cessazione del rapporto durante il corso dell'anno, salvo che la cessazione avvenga durante il periodo di prova, il dipendente avrà diritto a tanti dodicesimi dell'ammontare delle predette mensilità per quanti sono i mesi di durata del rapporto nel corso dell'anno stesso. Le frazioni di mese superiori a quindici giorni si calcoleranno mese intero, quelle eguali o inferiori non saranno conteggiate.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The notice clause (Art. 47 - Preavviso, comma 2, p. 42).

    - Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** CCNL Consorzi agrari 2024-2027: Allegato A stipendi base (p. 47), art. 35 indennità di cassa (p. 34). Art. 37 FILCOOP SANITARIO (p. 37).

    - The 6th level of 2025 is 1,040.26, not 1,040.28; the 2027 column added; the cashier allowance of 55.00 EUR added.
    - FILCOOP SANITARIO added: 186 EUR a year, two thirds employer, one third worker, permanent workers.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - tranche_2027_01_missing: Allegato A gives the 2027-01-01 base salary for levels 1–6 (including 3S/4S); every value and effective date is already in levels[].base_salary.periods. Q also has the 1st-level value, but the table has no distinct Q row; this verdict does not independently validate Q equivalence

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Data fixes proposed by one session from the signed text and confirmed by a second independent session.

    - Closed cashier_allowance_missing.

??? note "Controllo 2026-11-10: claude-opus-5-5"
    **Ambito:** Art. 43 grandfathered seniority award, PDF p. 40; Art. 33 pay components, PDF p. 33.

    - Three monthly wages once after 25 years for employees already in service on 22 December 1997, including apprenticeship; excluded from TFR. Qualifying short breaks and specified interprovincial transfers can delay accrual; early termination may trigger a separate payment.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Table and cumulation of art. 36 against the research of a separate model session; table read on the text layer of the source.

    - Replaced one per-episode rule with the nine seniority bands of art. 36, each summed over three times its comporto.
    - The integration rates were 0: art. 36 c. 7 tops up to 100% or 50% of the net pay.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, easter_monday, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, patron; divisor 26

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256.

    - Applied: work_rules.parental_hourly.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Travel allowance: the clause located in the cited file by sha256.

    - Applied: travel delegated to second-level bargaining.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[3:rest_day], bands[4:night_shift], bands[6:sunday].
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: work/role/rate not applicable (personale continuativamente e esclusivamente addetto al lavoro notturno); bands[2:holiday]: more holiday bands the engine cannot tell apart; bands[5:holiday]: more holiday bands the engine cannot tell apart; travel: kind delegated applied by hand; none.day_shift: skipped.

??? note "Controllo 2026-12-02: claude-opus-5-5"
    **Ambito:** Art. 43 cc. 1-4 of the CCNL Consorzi agrari 2024-2027 (PDF p. 40), against the 2017 text read by a separate model session.

    - Applied: two months from the 21st year begun and three from the 25th on an end not by just cause (c. 2).
    - The prior service of cc. 3-4 is stated as uninterrupted_service_started_on.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The INPS rates of the agricultural apprentices against the INPS circulars 140/2012, 116/2013, 108/2018, 1/2023 and 43/2026.

    - The apprentice rates are sourced: employer 10% (L. 296/2006 art. 1 c. 773; INPS circ. 108/2018 p. 11), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978), CISOA 1.50% (circ. 1/2023 p. 3), the general apprentice regime applying to the agricultural contribution too (circ. 116/2013 p. 2). The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 43/2026 p. 3) not used by this CCNL.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The INPS sector of the employers of the CCNL and the CISOA of its operai and apprentices, against the INPS classification manual of May 2021, circ. 1/2023, circ. 104/2023 and allegato 1 to circ. 43/2026.

    - No INPS rule classifies the consorzi agrari as a category (manual PDF p. 3: by the activity carried out); tax_sector agricoltura kept, the employer's actual classification governs, recorded in the INPS CLASSIFICATION note.
    - Corrected: the apprentice note states the agricultural CISOA once, conditional on the agricultural classification.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 47 c. 7 (PDF p. 42): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause takes the elements of art. 2121 c.c., which hold the ratei. The amount does not change.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Confirmed: the indemnity 'entra nel trattamento di fine rapporto' (art. 47 c. 7), and the same clause measures the debt of either party.
    - The clause makes the pay of 'elementi di cui all'art. 2121 del codice civile' and does not name the ratei: they rest on that article, which the model was not given.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** 4 October among the holidays: art. 24 cc. 1-2, PDF p. 25, and art. 1 of L. 151/2025 on Normattiva.

    - The clause sends to art. 2 of L. 260/1949, which L. 151/2025 art. 1 c. 2 amends to add 4 October from 1 January 2026: its Sunday was missing.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: arts. 23 and 24, PDF p. 24 and 25 (page images); arts. 33 and 35, p. 33 and 34 (text layer); law 260/1949 art. 2 (Normattiva).

    - Overtime by day was 20%: 25%.
    - Overtime at night was 40%, the rate of the ordinary night: 50%.
    - Levels Q, 1 and 2 were paid the overtime of the working days: art. 23 c. 8 gives them none.
    - The hour held the indennità di funzione, which art. 23 c. 13 leaves out.
    - Overtime on a holiday at night had no rate and was refused: 50%. Overtime on a Sunday with the rest on another day stays that of a working day: open question.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Whether the cash allowance belongs to a common job of the level.

    - Art. 35 (p. 34): the 'cassiere della sede centrale e delle sedi periferiche'. The job lists name a cassiere at levels 3 super and 3 (p. 18) and the cassiere/commesso di punto vendita at level 4 (p. 19). The block stays there.
    - At the levels Q, 1, 2, 4S, 5, 6 a run without the roles has a notice in place of a block. No amount changes.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 23 c. 13: the hourly pay is the pay of art. 33 letters a, b and c divided by 169; the function allowance is letter d and stays out. The text states no separate rule for a missed day: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q` | Quadro | € 2,276.24 | 2027-01-01 |
| `1` | Livello 1 | € 2,276.24 | 2027-01-01 |
| `2` | Livello 2 | € 2,060.22 | 2027-01-01 |
| `3S` | Livello 3 Super | € 1,759.64 | 2027-01-01 |
| `3` | Livello 3 | € 1,619.42 | 2027-01-01 |
| `4S` | Livello 4 Super | € 1,510.80 | 2027-01-01 |
| `4` | Livello 4 | € 1,415.00 | 2027-01-01 |
| `5` | Livello 5 | € 1,268.27 | 2027-01-01 |
| `6` | Livello 6 | € 1,101.48 | 2027-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "consorzi-agrari-assocap/filcoop_health_fund_missing · contractual_funds · effetto sugli importi: yes · chiuso con una fonte"
    HEALTH FUND (Art. 37, p. 37): FILCOOP SANITARIO, 186 EUR a year for each permanent worker, two thirds the employer and one third the worker, modelled as health_funds filcoop_sanitario; a worker who opted out in writing owes none.

    **Ambito registrato:** si applica `contractual_funds`.

    **Nota di chiusura:** Resolved: FILCOOP SANITARIO of art. 37, read on 2026-11-06.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: Jan 2024 tranche (first of four per 12/12/2023 accord) not modeled; no per-level table found in public sources. Engine returns no result for as_of before 2025-01-01.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.wolterskluwer.it/ | tabella_retributiva | 2023-12-12 | [↗](https://www.wolterskluwer.it/) |
| https://www.kitech.it/ | tabella_retributiva | 2023-12-12 | [↗](https://www.kitech.it/) |
| https://www.flai.it/ | altro | 2023-12-12 | [↗](https://www.flai.it/) |
| https://ilccnl.it/contratto/ccnl/consorzi-agrari | altro | 2023-12-12 | [↗](https://ilccnl.it/contratto/ccnl/consorzi-agrari) |

??? note "Note di copertura"
    Salary model: split (paga base + contingenza) confirmed from ilccnl.it tables showing separate paga base, contingenza, and terzo elemento (0.00) columns.
    
    Indennita di funzione modeled as INDENNITA_DI_FUNZIONE fixed_allowance for levels Q (335.50), 1 (192.50), 2 (115.50 EUR/month). Source: kitech.
    
    Seniority: 5 biennial scatti per Art. 34 CCNL (FLAI-CGIL PDF primary source). Scatto amounts from kitech Jan 2026 table; applied from 2025-01-01 — no Jan 2025 per-level table found in public sources.
    
    SIMPLIFICATION: Art. 16 and Annex E support professional apprenticeship regular pay for destinations 5 through 3S. The worker-favourable reconciliation of Art. 6 pays level 4 apprentices at level 5 in both halves. State recognized prior service and the actual training end where shortened. The monthly track does not calculate the deferred former provident-fund substitute and national production bonus.
    
    Headcount: ~2,133 workers (ASSOCAP, CNEL archive 2023).
    
    PREMIO DI ANZIANITA' (art. 43, CCNL 2024-2027 PDF p. 40; CCNL 2017 PDF p. 35): three months of pay outside the TFR at the 25th year of service with the same Consorzio, apprenticeship included, for the workers in service on 22 December 1997 (c. 1); two of them when the employment ends, not by a just cause (art. 2119 c.c.), after the 21st year has begun, all three after the 25th has begun (c. 2, early_exit_months). The service of earlier employments with the same Consorzio ended by it, or with a ceased provincial Consorzio, with a gap of at most two months (cc. 3-4), is stated as EmploymentPeriod.uninterrupted_service_started_on, which also places a rehired worker in the cohort of 22 December 1997.
    
    SICKNESS (Art. 36 cc. 4-6, CCNL 2024-2027, PDF pp. 35-36, https://www.faicisl.it/attachments/article/2385/CCNL%20CONSORZI%20AGRARI%202024%20-%202027.pdf, sha256 592a52c168c4c1724cc49e7d01c1b010723c5673c5ee88ae06cf60a9074b04ea): the table of c. 4 sets the comporto (6 to 15 months) and the months at full and half pay by years of service; 'I periodi massimi di trattamento [...] si riferiscono alle assenze per una o più malattie verificatesi in un periodo di tempo pari al triplo di quello fissato per la conservazione del posto'. Modelled as sickness_rules.cumulation with a window of three times the comporto for each band. The text does not say how the comporto itself sums distinct illnesses: the engine counts it over the same window, which reaches the comporto only after three comporti of sickness in it. Annex E sets a separate six-month apprentice treatment. The TBC and oncological rules are not modelled.
    
    APPRENTICE INPS RATES: for a consorzio classified in the agricoltura (see the INPS CLASSIFICATION note), the CISOA of the 'imprese agricole' of INPS circ. 1/2023 (https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2023/01/Circolare_14038/Allegati/14955_Circolare-numero-1-del-04-01-2023.pdf, sha256 722fdf7ee788960fcd542555958f1ce347e3e06b202f36260af8b89f46d54201) p. 3: the CISOA covers 'i lavoratori agricoli operai, impiegati, quadri e apprendisti professionalizzanti dipendenti da imprese agricole con contratto di lavoro a tempo indeterminato' (circ. 77/2017) and, from 1 January 2022, the first- and third-level apprentices; the employer pays a contribution 'pari all’1,50% dell’imponibile contributivo' on their pay too (pp. 3 and 5). The operai OTI rate of the agricoltura holds it: 'CIS operai agricoli 1,5000' within the 'Totale a carico azienda 33,9530' of allegato 1 to INPS circ. 43/2026 (https://www.fiscoetasse.com/files/21591/circolare-n43-del-07-04-2026-allegato1.pdf, sha256 39a526358cec2ec2bd75e468c07a5cd72dc2bade525aeb80ee4e605ba4f16194, p. 1). An apprentice of such a consorzio owes the agricultural apprentice rates, employer 13.11%: 10% of L. 296/2006 art. 1 c. 773 (INPS circ. 108/2018 p. 11; 1.5% and 3% in the first two years up to nine employees), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978) and CISOA 1.50%; worker 5.84%. The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (circ. 116/2013 p. 2; maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 1/2023 p. 3) not used by this CCNL.
    
    INPS CLASSIFICATION: INPS classifies an employer by the activity it carries out, not by the CCNL it applies: the ATECO table 'lascia impregiudicato il potere dell’Istituto di inquadrare i datori di lavoro in uno dei settori normativamente previsti in funzione dell’attività svolta' (INPS Manuale di classificazione dei datori di lavoro, May 2021 (https://www.inps.it/content/dam/inps-site/pdf/allegati/3212KEY-manuale_di_classificazione_dei_datori_di_lavoro_maggio_2021.pdf, sha256 ad8704fbb47ccf22b7f3728a2537351294a12b2aa031a7bb2cce88121d884678), PDF p. 3). The manual has no rule for the consorzi agrari as a category, and its rule for the cooperatives of L. 240/1984 (PDF p. 38) is a different regime. The bundle reads the agricoltura (operaio OTI 25.453% employer with the CISOA 1.50%, apprentice 13.11% with it); the employer's actual classification governs: a consorzio classified in another sector owes no CISOA and other rates, which no source found names, so the bundle lists no other sector.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/consorzi-agrari-assocap.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/consorzi-agrari-assocap.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/consorzi-agrari-assocap.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/consorzi-agrari-assocap.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/consorzi-agrari-assocap/example.py"
```
