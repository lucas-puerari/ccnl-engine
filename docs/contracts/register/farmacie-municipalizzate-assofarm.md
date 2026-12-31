# Registro tecnico: CCNL Dipendenti delle Farmacie Municipalizzate (ASSOFARM)

| | |
|---|---|
| **Codice CNEL** | `H124` |
| **Settore** | Farmacie municipalizzate e partecipate da enti locali |
| **Famiglia** | `farmacie` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2022-07-07 |
| **Lavoratori** | 5.401 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 2 su 36 |

[← Scheda del contratto](../farmacie-municipalizzate-assofarm.md)

??? note "Firmatari"
    - ASSOFARM
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTuCS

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
| **Provenienza delle regole** | 87 verified / 12 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2022-07-07 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2029-07-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Articolo 20 - Tredicesima e quattordicesima mensilita' (p. 20): "Le frazioni di mese pari o superiori a 15 giorni vengono computate come mese intero e si trascurano quelle inferiori.". Match: at_least 15.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Apprentice seniority: art. 23 (p. 21, OCR) and Allegato F of the CCNL of 7 July 2022, with art. 41 c. 1 D.Lgs. 81/2015.

    - Art. 23 c. 1: 'Il lavoratore a tempo indeterminato ha diritto a 15 scatti biennali di anzianità'; apprenticeship 'è un contratto di lavoro a tempo indeterminato' (D.Lgs. 81/2015 art. 41 c. 1) and the CCNL excludes no apprentice: the increments of the level the apprentice is paid at.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Ipotesi Farmacie comunali 2027-2029 of 15 September 2026: art. 10 and Allegati B-E (pp. 10, 20-22, page images).

    - Four tranches of the retribuzione base mensile from October 2026 to July 2029; level 6 abolished into level 5; quadri allowances and seniority amounts unchanged; the base of level 1C at 31 December 2024 is printed 2,266.38 (the file has 2,266.37).

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 37 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Sick pay and comporto against the research of a separate model session; quotes checked on the source.

    - Replaced 180 days of one episode with the chain of art. 32 reset after 60 days, comporto 16 or 24 months, 6 months in full and 6 at half pay.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, none.shift_work.
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: work/role/rate not applicable (personale addetto alla vendita nella farmacia; servizio a porte/battenti aperti); bands[2:night]: work/role/rate not applicable (personale addetto alla vendita nella farmacia; servizio a porte/battenti chiusi); bands[3:night_holiday_compensatory_rest]: work/role/rate not applicable (personale addetto alla vendita nella farmacia); bands[4:night_holiday]: work/role/rate not applicable (personale addetto alla vendita nella farmacia); bands[5:sunday]: more sunday bands the engine cannot tell apart; bands[6:holiday]: more holiday bands the engine cannot tell apart; bands[7:sunday]: more sunday bands the engine cannot tell apart; bands[8:holiday]: more holiday bands the engine cannot tell apart; travel: kind share applied by hand.

??? note "Controllo 2026-12-02: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: work/role/rate not applicable (personale addetto alla vendita nella farmacia; servizio a porte/battenti aperti); bands[2:night]: work/role/rate not applicable (personale addetto alla vendita nella farmacia; servizio a porte/battenti chiusi); bands[3:night_holiday_compensatory_rest]: work/role/rate not applicable (personale addetto alla vendita nella farmacia); bands[4:night_holiday]: work/role/rate not applicable (personale addetto alla vendita nella farmacia); bands[5:sunday]: more sunday bands the engine cannot tell apart; bands[6:holiday]: more holiday bands the engine cannot tell apart; bands[7:sunday]: more sunday bands the engine cannot tell apart; bands[8:holiday]: more holiday bands the engine cannot tell apart; travel: kind share applied by hand; none.shift_work: skipped.

??? note "Controllo 2026-12-02: claude-opus-5-5"
    **Ambito:** Una tantum 2027 (art. 60, pp. 17-18) and former level 6 (art. 10 p. 10, Allegato E p. 22) of the accordo 22/10/2026, located in the cited file by sha256.

    - Applied: UT_2027 period_reductions: the months of unpaid aspettativa and of part time are stated in Employment.una_tantum_reduced_months.
    - The scatti kept at the level 6 amounts are stated as SeniorityFact.earned on 1 October 2026.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** A reading the signed texts leave open, settled by the maintainer decision of 2026-12-05: terziario_rates_proxy.

    - The terziario rates are the default: a società partecipata is classified by its activity (retail pharmacy), and for an azienda speciale (CSC 2.02.02, INPS circ. 53/2024) the INPS gives the terziario minor rates (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Apprenticeship destinations of art. 7 c. 4 and the Annex F progression, PDF pp. 10 and 46.

    - Art. 7 c. 4 admits the Primo, Secondo, Terzo and Quarto livello; Annex F prints the entry, intermediate and exit levels only for the Farmacista Collaboratore and the Quarto livello posts, read on the OCR of the scanned pages.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 7 paragraphs 4, 6 and 9, signed CCNL PDF page 10, OCR checked against page image; training end and suspension threshold.

    - Art. 7(4): 'La durata dell’apprendistato è fissata in quella massima prevista dalla legge di tre anni'; art. 7(6): 'In caso di mancato esercizio della facoltà di recesso, il rapporto prosegue come ordinario rapporto di lavoro subordinato a tempo indeterminato.'; art. 7(9): suspensions longer than 30 consecutive days extend the end by their full length and the employer communicates the new date.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 43 notice and art. 44 c. 2, CCNL 2022-2024 signed text, PDF pp. 31-32.

    - Three service bands per level group, the same for a dismissal and a resignation; start on the 16th or the 1st; sickness and injury suspend the notice; indemnity out of the TFR.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Level 1C from 1 July 2024: Allegato B of the CCNL 2022-2024 (PDF p. 44) and of the renewal of 15 September 2026 (PDF p. 21).

    - The base pay of 1C was 2,266.37, the sum of the tranches; both tables print 2,266.38. The other ten levels match the columns of 1 July 2022, 2023 and 2024 on p. 44.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** 4 October among the holidays: art. 13 cc. 5-6 of the renewal of 22 October 2026, PDF p. 12, and art. 1 of L. 151/2025.

    - The clause names the holidays 'stabiliti dalla legge': 4 October is one from 2026 and its Sunday was missing.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The table of July 2024 is a tranche of the renewal of 7 July 2022, signed before the window: no 5% tax before October 2026.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 32 cc. 6, 7 and 9, Trattamento di malattia o infortunio (PDF p. 25, page image), on the pay of a work injury.

    - The file had no injury rule: the run paid the waiting days at the 60% of the law, no top-up and no advance.
    - Art. 32 cc. 6 and 7 top the INAIL indemnity up for twelve months, c. 9 has the company advance it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The end of the advance of the INAIL indemnity, PDF p. 25, on the page image.

    - The clause advances the indemnity with no end: it does not stop with the top-up.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 22 of the CCNL 2022-2024, PDF p. 21, and of the renewal of 15 September 2026, p. 15 (page images); art. 13, p. 17, and art. 2 of the renewal (OCR).

    - Overtime on a holiday at night was 50%, which is not in the text: 40%.
    - Overtime on a holiday stayed at 30%: 40% from 15 September 2026.
    - 20% and 40% match.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 18: monthly pay divided by 26 for the day.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1Q` | 1o livello Q - Direttore responsabile e area manager | € 2,712.11 | 2029-07-01 |
| `1S` | 1o livello super - Direttore responsabile con funzioni direttive | € 2,618.86 | 2029-07-01 |
| `1C` | 1o livello C - Farmacista collaboratore con funzioni speciali | € 2,501.78 | 2029-07-01 |
| `1_12` | 1o livello + 12 anni - Farmacista collaboratore con 12+ anni di servizio | € 2,329.97 | 2029-07-01 |
| `1_2` | 1o livello + 2 anni - Farmacista collaboratore con 24+ mesi di servizio | € 2,329.97 | 2029-07-01 |
| `1` | 1o livello - Farmacista collaboratore | € 2,329.97 | 2029-07-01 |
| `2` | 2o livello - Lavoratori con funzioni di coordinamento o tecnico-specialistiche | € 2,070.16 | 2029-07-01 |
| `3` | 3o livello - Lavoratori con conoscenze tecnico-pratiche qualificate | € 1,966.49 | 2029-07-01 |
| `4` | 4o livello - Lavoratori con compiti esecutivi e conoscenze tecnico-pratiche | € 1,850.81 | 2029-07-01 |
| `5` | 5o livello - Lavoratori qualificati con normali conoscenze operative | € 1,719.37 | 2029-07-01 |
| `6` | 6o livello - Lavoratori con mansioni di pulizia e operazioni semplici | € 1,719.37 | 2029-07-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.assofarm.it/wp-content/uploads/2024/12/CCNL2022.2024.signedcorrect.pdf | altro | 2022-07-07 | [↗](https://www.assofarm.it/wp-content/uploads/2024/12/CCNL2022.2024.signedcorrect.pdf) |
| Ipotesi di accordo di rinnovo CCNL Farmacie comunali 2027-2029, 15 settembre 2026 | associazione | 2026-09-15 | [↗](https://www.assofarm.it/wp-content/uploads/2026/09/CCNL-Assofarm-2027-2029-firmato.pdf) |

??? note "Note di copertura"
    Salary model: conglobated. Allegato B shows unified retribuzione di base with no separate contingenza or EDR columns. Back-calculation: L1=2109.97/173=12.20 EUR/h, L3=1777.29/173=10.27 EUR/h, L6=1421.48/173=8.22 EUR/h (all consistent with divisor 173).
    
    Hourly divisor 173: Art. 18 explicit: 'La quota oraria di retribuzione si ottiene dividendo la retribuzione mensile per 173'.
    
    Additional months: 14. Art. 20 explicit: quattordicesima (luglio) + tredicesima (dicembre).
    
    IQ (Indennita Quadri): Allegato C, effective 01/07/2022. Levels 1Q=160, 1S=150, 1C=145 EUR/month.
    
    IS (Indennita Speciale): Art. 19bis + Allegato A. Level 1+12anni=130, Level 1+2anni=100 EUR/month. Unchanged in 2022 renewal (Allegato C covers only IQ increments; Art. 19bis refers to Tabella A 2015 values).
    
    Seniority: 15 scatti biennali per Allegato E, decorrenza 1 gennaio 2014.
    
    Apprenticeship: Allegato F, under-classification. Farmacista collaboratore stays at Primo livello for all 36 months (levels_below=0). Non-pharmacist roles (Coadiutore, Capo settore, Addetto amministrativo): months 1-12 at Sesto, months 13-36 at Quinto, exit Quarto.
    
    Contract valid 07/07/2022-31/12/2024, ultrattivo since 01/01/2025 (no successor deposited at CNEL as of 2026-09-05). Third tranche (01/07/2024) modelled open-ended.
    
    Headcount: 6,389 workers, 335 employers (ASSOFARM primary source).
    
    Levels 1_12 and 1_2 (Farmacista Collaboratore with 12+ or 2+ years continuous service) are automatic time-in-grade progressions under Art. 19bis. Engine cannot model auto-advancement; implemented as static level codes distinguishable by IS allowance amount (1_12=130, 1_2=100 EUR/month). Structural engine limitation — correct payroll calculation requires knowing the worker's actual time-in-grade.
    
    Function and Tech-Prof allowances shown in kitech for L2/L3/quadri sub-levels are EXCLUDED. They appear in no allegato of the signed CCNL; Art. 17 defines retribuzione di base as Tabelle A+B only. Verification: 1Q base+IQ=2456.91+160=2616.91 vs kitech 2758.68; delta 141.77 = sum of the two extra kitech lines — confirming they are historical/personal elements outside the contractual minimum. Exclusion is correct.
    
    SICKNESS (Art. 32, CCNL 7 luglio 2022, PDF pp. 24-25; the renewal of 2026 leaves it unchanged): comporto 'mesi 16' up to three years of service and 'mesi 24' above; 'Si considera prosecuzione del periodo di malattia e/o infortunio quella che intervenga non oltre i 60 giorni dalla ripresa del servizio'; integration 'a partire dal primo giorno di malattia e per un massimo di 12 mesi', 100% for the first 6 and 50% for the next 6. Modelled as sickness_rules.cumulation over the chain; the 365 days in full of an oncological illness (c. 17) and the TBC rules (c. 4) are not modelled. Source: https://www.assofarm.it/wp-content/uploads/2024/12/CCNL2022.2024.signedcorrect.pdf, sha256 31dbf30a09f942830176634dff56320a55b830e07cee11f5629595192d852365.
    
    UNA TANTUM 2027 (art. 60, accordo 22/10/2026 pp. 17-18): pro quota by the months in force from 1 January 2025 to 30 September 2026, a fraction of 15 days a whole month, 'con esclusione dei soli periodi di aspettativa non retribuita ex art. 31 Legge 300/70 o per motivi personali', and 'con criteri di proporzionalità' for the part time: the caller states the full-time months lost to the unpaid aspettativa and to the part time in Employment.una_tantum_reduced_months (UnaTantum.period_reductions), and the hours of the run do not reduce it. Paid to the staff in force on the signing of 15 September 2026 and on each payment: the workers hired from 16 to 30 September 2026 get nothing (in_service_on).
    
    FORMER LEVEL 6 (art. 10, accordo 22/10/2026 p. 10; Allegato E p. 22): the level 6 is abolished and its workers move to level 5 from 1 October 2026, keeping the scatti matured at level 6 at the level 6 amounts (19.63 each): the caller states them as SeniorityFact(as_of=2026-10-01, earned=EarnedIncrements(count, monthly=count x 19.63)); the later scatti take the level 5 amount (20.14).
    
    INPS RATES. Terziario proxy used. ASSOFARM entities operate as aziende speciali or società di gestione farmacia (private-law entities under municipal control); the contract is registered CNEL H124 and negotiated by UGL Terziario — standard private-sector INPS regime (terziario) is the expected classification. Note: CCNL text references "INPS Gestione ex INPDAP" in benefit provisions, suggesting legacy workers transferred from public-sector management may retain the ex-INPDAP pension regime — contribution rates for those workers differ. No sector-specific INPS circular identified; kitech.it does not list a dedicated contribution table for farmacie municipalizzate. Simplification retained. The terziario rates are the default: a società partecipata is classified by its activity (retail pharmacy), and for an azienda speciale (CSC 2.02.02, INPS circ. 53/2024) the INPS gives the terziario minor rates (maintainer decision of 2026-12-05).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/farmacie-municipalizzate-assofarm.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/farmacie-municipalizzate-assofarm.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/farmacie-municipalizzate-assofarm.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/farmacie-municipalizzate-assofarm.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/farmacie-municipalizzate-assofarm/example.py"
```
