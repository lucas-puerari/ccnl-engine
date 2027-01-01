# Registro tecnico: CCNL Consorzi di Bonifica (SNEBI-FLAI-FAI-FILBI)

| | |
|---|---|
| **Codice CNEL** | `A131` |
| **Settore** | Agricoltura |
| **Famiglia** | `bonifica-forestazione` |
| **Settore fiscale** | `enti-pubblici-economici` |
| **Ultimo rinnovo** | 2025-05-21 |
| **Lavoratori** | circa 4.000 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 12 su 217 |

[← Scheda del contratto](../consorzi-di-bonifica-snebi.md)

??? note "Firmatari"
    - SNEBI
    - FLAI-CGIL
    - FAI-CISL
    - FILBI-UIL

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
| **Provenienza delle regole** | 65 verified / 9 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-05-21 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | gpt-6-sol (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-31: claude-opus-5-5"
    **Ambito:** The sick pay and the comporto of the CCNL (work_rules.sickness_rules), read on the signed text.

    - Art. 98 (pp. 92-93): the whole pay for the first ten months of absence and half of it for the next five, as an integration of the INPS indemnity. The file kept the INPS indemnity alone (0/0) from a secondary summary: corrected to 100% for days 1-300 and 50% to day 450, the comporto paid. The continuation of an illness within three months of the end of the last is not modelled (note).

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The indennità di funzione of the quadri, Art. 78 (p. 83).

    - Art. 78 (p. 83): 140.00 for 14 months to the quadri; p. 11: the Area Quadri is the parametri 162, 164, 185, 187: levels[AQ*].fixed_allowances[IND_FUNZIONE_QUADRI]. Found by a delegated search, checked again on the PDF text.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 45 values found verbatim on the cited pages and marked verified; 4 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Allegato A (PDF pp. 157, 159) and Allegato Q (p. 230) of the text of 21 May 2025, text layer.

    - Added the table of the staff in service on 15 July 2000 as base_salary_by_cohort.
    - Corrected the post-2000 base salaries that differed by a cent from the printed table: D115 2026-01-01 1764.29->1764.28; D116 2026-01-01 1779.62->1779.63; C127 2026-01-01 1948.38->1948.39; A157 2026-01-01 2408.65->2408.64; AQ164 2026-01-01 2516.04->2516.03

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 72 scatti table of the CCNL 2023-2026 (PDF p. 72), against the research of a separate model session.

    - The sub-level mapping was inverted: ex 4ª f.f. has the lower scatto (44.44, 47.73), ex 5ª f.f. the higher (47.92, 50.05).

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Sick pay and comporto against the research of a separate model session; quotes checked on the source.

    - Replaced the per-episode tiers with the chain of art. 98 reset after three months, 10 months in full and 5 at half pay.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Amounts of the later seniority increments of art. 72, from the research of a separate model session.

    - Art. 72 gives each of the ten increments the unit amount of its comma 4 or 5: the tiers already pay it.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Hourly base, overtime, night and shift supplements: each quote checked against the text of the signed CCNL of 21/05/2025 (pdftotext of the file at the sha256 below).

    - Art. 80 (p. 84): overtime 25% day, 50% holiday or night, 75% holiday night, on 'il valore orario della retribuzione mensile' = monthly pay over the monthly ordinary hours (38 x 52 / 12 = 164.67, the bundle divisor); art. 65: the retribuzione mensile is minimo and scatti.
    - Art. 82 (p. 86): ordinary night work 15% for at least 20 nights a month (role notturno_abituale), else 10%.
    - Art. 83 (p. 86): shifts within the normal hours 10% holiday or Sunday by day (role turnista), 15% weekday night, 20% holiday or Sunday night.
    - Not modelled: the seasonal avventizi supplements of art. 137 (the engine has no seasonal contract type) and the trasferte of Allegato B (limitation allegato_b_trasferte).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: accrual_fraction_silent.

    - A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Readings the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_inps_rates_unsourced.

    - The apprentice rates are sourced: employer 10% (L. 296/2006 art. 1 c. 773; INPS circ. 108/2018 p. 11), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978), CISOA 1.50% (circ. 1/2023 p. 3), the general apprentice regime applying to the agricultural contribution too (circ. 116/2013 p. 2). The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 43/2026 p. 3) not used by this CCNL.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The INPS sector of the employers of the CCNL and the CISOA of its operai and apprentices, against the INPS classification manual of May 2021, circ. 1/2023, circ. 104/2023 and allegato 1 to circ. 43/2026.

    - Deviation recorded, not modelled: circ. 104/2023 classifies the consorzi di bonifica CSC 20201 (enti pubblici economici) with FIS and CIGS 0.90% and no CISOA (pp. 3, 6-8); no sector file holds that set, so tax_sector agricoltura stays with the CISOA 1.50% in the operaio and apprentice rates. Gap above 15 employees: employer 3.98 points, worker 0.92, computed in the INPS CLASSIFICATION note.
    - Corrected: the apprentice note says what the engine charges and what the circular requires instead of the self-contradictory text.

??? note "Controllo 2026-12-10: gpt-6-sol"
    **Ambito:** FPLD INPS classification, contribution tiers and sickness coverage against INPS circular 104/2023, pp. 5-8

    - Switched FPLD employees from agricultural to economic-public-entity contributions; CUAF charged unless exemption is demonstrable; CPDEL and CA 1D remain out of scope.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of art. 115, its halving on resignation (art. 109) and the norma transitoria, against the coordinated CCNL 2023-2026.

    - Art. 115 (PDF pp. 106-107): the three ladders by area and function; norma transitoria of two further months for 10 to 20 years of service on 31 July 1994.
    - Art. 109 (PDF p. 104): 'rispettando i termini di preavviso di cui al successivo art. 115, ridotti a metà'.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause used to withhold an unpaid day, read on the page text.

    - Art. 80 defines the hourly value of the monthly pay as the pay over the ordinary hours due in the month; the average month of 38 weekly hours is the reading already used for overtime. The text sets no separate amount for a missed day: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `B132_clerk` | B132 clerical profile | € 2,025.10 | 2026-01-01 |
| `B128_clerk` | B128 clerical profile | € 1,963.73 | 2026-01-01 |
| `AQ187` | AQ187 — quadro | € 2,868.89 | 2026-01-01 |
| `AQ185` | AQ185 — quadro | € 2,838.21 | 2026-01-01 |
| `A184` | A184 | € 2,822.87 | 2026-01-01 |
| `A170` | A170 | € 2,608.08 | 2026-01-01 |
| `AQ164` | AQ164 — quadro | € 2,516.03 | 2026-01-01 |
| `AQ162` | AQ162 — quadro | € 2,485.35 | 2026-01-01 |
| `A160` | A160 | € 2,454.67 | 2026-01-01 |
| `A159` | A159 | € 2,439.32 | 2026-01-01 |
| `A157` | A157 | € 2,408.64 | 2026-01-01 |
| `A135` | A135 | € 2,071.13 | 2026-01-01 |
| `A134` | A134 | € 2,055.79 | 2026-01-01 |
| `B132_ex51` | B132 — ex cat. 5ª f.f. 1° livello (scatto 50.05) | € 2,025.10 | 2026-01-01 |
| `B132` | B132 — ex cat. 4ª f.f. 1° livello (scatto 47.73) | € 2,025.10 | 2026-01-01 |
| `B128_ex52` | B128 — ex cat. 5ª f.f. 2° livello (scatto 47.92) | € 1,963.73 | 2026-01-01 |
| `B128` | B128 — ex cat. 4ª f.f. 2° livello (scatto 44.44) | € 1,963.73 | 2026-01-01 |
| `C127` | C127 | € 1,948.39 | 2026-01-01 |
| `C122` | C122 | € 1,871.68 | 2026-01-01 |
| `C118` | C118 | € 1,810.32 | 2026-01-01 |
| `D117` | D117 | € 1,794.97 | 2026-01-01 |
| `D116` | D116 | € 1,779.63 | 2026-01-01 |
| `D115` | D115 | € 1,764.28 | 2026-01-01 |
| `D112` | D112 | € 1,718.28 | 2026-01-01 |
| `D107` | D107 | € 1,641.56 | 2026-01-01 |
| `D104` | D104 | € 1,595.53 | 2026-01-01 |
| `D100` | D100 | € 1,534.16 | 2026-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "consorzi-di-bonifica-snebi/higher_tier_scatto_amounts · seniority · effetto sugli importi: unknown · chiuso con una fonte"
    Seniority: 10 increments, 6 biennial, 1 after twelve years and 3 quadriennial. Art. 72 (PDF p. 80, https://www.faicisl.it/attachments/article/2356/FAI%20CISL%20-%20CCNL%20BONIFICA%202023%20-%202026.pdf, sha256 8f09770620642bc2d3179029ddacf84f7f5530831c5d5d5d6f854f2fb955c83a): 'L'importo di ciascun aumento periodico è determinato in cifra fissa, di ammontare pari, per ciascuna fascia funzionale e per ciascun livello, a quello indicato al precedente 4° comma', so every tier pays the same unit amount.

    **Ambito registrato:** si applica `seniority`.

    **Nota di chiusura:** Resolved: art. 72 read on 2026-11-15, one unit amount for every increment.

!!! note "consorzi-di-bonifica-snebi/quadri_function_allowance · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    The engine pays a 140.00 function allowance over 14 months at levels AQ162, AQ164, AQ185 and AQ187 (2026 agreement, p. 83).

    **Ambito registrato:** si applica `base_salary`; livello: AQ162, AQ164, AQ185, AQ187.

    **Nota di chiusura:** Resolved: the AQ levels carry IND_FUNZIONE_QUADRI, 140.00 for 14 months (Art. 78, p. 83 of the FLAI-CGIL text).

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.redigo.info/2026/03/06/ccnl-consorzi-di-bonifica-le-tabelle-retributive-aggiornate/ | tabella_retributiva | 2025-05-21 | [↗](https://www.redigo.info/2026/03/06/ccnl-consorzi-di-bonifica-le-tabelle-retributive-aggiornate/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=286 | tabella_retributiva | 2025-05-21 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=286) |
| https://ilccnl.it/contratto/ccnl/consorzi-di-bonifica | altro | 2025-05-21 | [↗](https://ilccnl.it/contratto/ccnl/consorzi-di-bonifica) |

??? note "Note di copertura"
    Salary model: split (paga base + contingenza) per ilccnl.it, contingenza frozen at EUR 0.00, terzo elemento 0.00 (confirmed via ilccnl.it for D100, D104, D107). base_salary is the full minimo tabellare. Note: ilccnl.it tabelle show the pre-2000 cohort (e.g. D100 Jan2026=1513.09); post-2000 values (D100 Jan2026=1534.16) are sourced from redigo.info and kitech=286.
    
    Cohort: two salary tables — 'in servizio al 15-07-2000' (pre-2000) and 'in servizio dal 15-07-2000' (post-2000). This file models the post-2000 table. kitech.it CodiceCateg=286 title confirms post-2000 identity; redigo.info column 2 matches (D100 Jan2026=1534.16). Pre-2000 table is ~1.4% lower.
    
    Hourly divisor 164.67 h/month from ilccnl.it (single source). Consistent with 38h/week: 52x38/12=164.67. Daily divisor: 26.
    
    Additional months: 14 — tredicesima (dicembre) + quattordicesima (giugno). Source: ilccnl.it ('quattordici mensilitA').
    
    Tranches: 2025-07-01 (+3%) and 2026-01-01 (+2.2%). Both sourced from redigo.info primary table. No pre-July-2025 salary is modeled; engine returns no result for as_of before 2025-07-01.
    
    DUAL COHORT (Allegato A, PDF pp. 157 and 159; Allegato Q p. 230): the 'dipendenti in servizio al 15 luglio 2000' are paid a lower table than those 'assunti a decorrere dal 15/7/2000'; modelled as Level.base_salary_by_cohort, chosen by the hire date (EmploymentPeriod.started_on, else the start of the stated seniority). Tables from 1 July 2025.
    
    B128 and B132 each hold two ex-classification sub-levels with the same base salary and different scatti (art. 72, CCNL 2023-2026 PDF p. 72: '4^ f.f. 1° liv. Euro 47,73 2° liv. Euro 44,44 ... 5^ f.f. 1° liv. Euro 50,05 2° liv. Euro 47,92'): B128 (ex 4ª f.f. 2° liv.) 44.44, B128_ex52 (ex 5ª f.f. 2° liv.) 47.92, B132 (ex 4ª f.f. 1° liv.) 47.73, B132_ex51 (ex 5ª f.f. 1° liv.) 50.05; the caller picks the code of the worker's former class. Source https://www.flai.it/wp-content/uploads/2018/11/CCNL_Bonifica_2026.pdf sha256 558ceea951e7e87041ca50e1cb173ec12a5dcf8cee7a267d7fe79800d2c2e097.
    
    Art. 40 pays the specialized Area D worker qualifying at D116 at the rate of the D107 profile for the 12-month training term. Arts. 2 and 41 support the separate Area A, B and C training profiles.
    
    SICKNESS (Art. 98, CCNL 2023-2026, PDF pp. 93-94): 'l'intera retribuzione per i primi dieci mesi di assenza e la metà di essa per i successivi cinque mesi'; 'Qualora entro tre mesi dalla fine di un periodo di malattia se ne verifichi un'altra, l'assenza relativa a quest'ultima malattia viene considerata come prosieguo della prima a tutti gli effetti.' Modelled as sickness_rules.cumulation over the chain; the 12 further unpaid months on request and the 70 days of the apprenticeship form are not modelled. Source: https://www.faicisl.it/attachments/article/2356/FAI%20CISL%20-%20CCNL%20BONIFICA%202023%20-%202026.pdf, sha256 8f09770620642bc2d3179029ddacf84f7f5530831c5d5d5d6f854f2fb955c83a.
    
    HOLIDAY WORK OUTSIDE SHIFTS: art. 80 refers the work on the statutory holidays to L. 90/1954 and sets no premium of its own; the shift premiums of art. 83 (role turnista) and the overtime on holidays are modelled.
    
    TERMINATION NOTICE: art. 115 by area, function and service, halved on resignation; the norma transitoria by the hire cohort of 31 July 1974 to 30 July 1984. The cohort assumes a continuous service from the hire: a worker with credited or interrupted service has the transitional months only if the hire date falls in the cohort. The extension is for a dismissal under art. 107 l); one under art. 107 e) (dispensa nell'interesse del servizio) takes it too in the model, a reading in favour of the worker.
    
    APPRENTICE INPS RATES: the enti pubblici economici sector uses FPLD apprenticeship IVS (10% employer, 5.84% worker, reduced employer IVS in the first two years for employers up to nine), NASpI 1.31% plus 0.30%, FIS at every size and CIGS over fifteen employees. INPS circular 104/2023 p. 6 explicitly includes apprentices of every type in FIS; there is no agricultural CISOA.
    
    INPS CLASSIFICATION: INPS circular 104/2023 (https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2023/12/Circolare_14369/Allegati/14523_Circolare-numero-104-del-14-12-2023.pdf, sha256 2a106520a08b9b2b4f2a4c27d8777f460c09f2a6bc515c72269a0b466afa7cd7), pp. 6-8: CSC 20201, CA 0V/0J, UniEmens. The FPLD sector charges NASpI, TFR guarantee, maternity, sickness (operai only), FIS and CIGS above fifteen, without CISOA or CIGO. CUAF 0.68% is charged by default: the p. 5 exemption requires a family treatment at least equal to ANF, and no existing employer fact represents that condition. CPDEL pension enrolment and consortia with CA 1D (fully public capital and industrial activity, exempt from CIGS under p. 7) are outside the model.
    
    Fraction of a month of the extra-month ratei: Art. 76 of the CCNL of 21 May 2025 gives a worker hired or leaving in the year 'tanti dodicesimi [...] quanti sono i mesi di servizio prestati e da prestarsi', without saying when a fraction of a month counts (art. 120, a 15-day rule, concerns the TFR to May 1982 only; the avventizi are paid the months as a percentage, art. 133). The engine default (at least 15 days) applies with a missing source, so a run with a partial month is not payable. A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/consorzi-di-bonifica-snebi.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/consorzi-di-bonifica-snebi.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/consorzi-di-bonifica-snebi.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/consorzi-di-bonifica-snebi.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/consorzi-di-bonifica-snebi/example.py"
```
