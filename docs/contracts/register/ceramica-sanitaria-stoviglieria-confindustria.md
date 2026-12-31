# Registro tecnico: CCNL Ceramica Industria (Confindustria) - Ceramica sanitaria e stoviglieria

| | |
|---|---|
| **Codice CNEL** | `B122` |
| **Settore** | ceramica |
| **Famiglia** | `chimica` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2024-07-22 |
| **Lavoratori** | 26.969 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 20 su 225 |

[← Scheda del contratto](../ceramica-sanitaria-stoviglieria-confindustria.md)

??? note "Firmatari"
    - Confindustria Ceramica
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
| **Limiti di questo contratto** | — |

Semplificazioni documentate: 1. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 74 verified / 14 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-07-22 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-06-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-sonnet-5-6 (ai) | confirmed |

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 100 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the OCR of the source.

    - Added the comporto window of the CCNL.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The holidays falling on a Sunday and the ex festività of 4 November.

    - PDF p. 102 (scanned, OCR): a holiday of letters b) and c) on a Sunday is paid a day of retribuzione di fatto; 4 November is paid 8/173 with the August pay.
    - The patron saint and the turnisti of the semicontinuous night shift (rest days in place of the pay) are not modelled.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Whether and how apprentices accrue seniority increments.

    - Accordo apprendistato 17 luglio 2012, art. 7 (PDF p. 7): the apprentice is paid 95% of the livello salariale (minimo di categoria and IPO) for the whole contract, with no increment; on confirmation the seniority runs from the start of the apprenticeship.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The elements the apprenticeship percentage applies to.

    - Accordo apprendistato 17 luglio 2012, art. 7 (PDF p. 7): 95% of the minimo di categoria and the indennità di posizione organizzativa: IPO apprenticeship_pct_relevant true on every level.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, supplements, shifts and overtime.

    - Maggiorazioni A) and B) (CCNL 2014, scanned, PDF p. 101, read on the page image): the overtime bands held 15/30/40% against 26% (30% beyond 48 hours for the operai, 44 for the impiegati), 55% / 70% at night and on a holiday by category: corrected.
    - Not modelled: the 5% of the hours from 38 to 40, the Sunday day shifts (20%), the multi-period schedules and Saturday (10%), the first 120 hours over 2024 a year (30%), and the 1.5% of minimo and IPO of two daily shifts.
    - Art. 42 (PDF p. 63) and art. 45 (p. 64): the trasferta by category as for the Ceramica industria (operai 25%, 20% after a month; impiegati 15% of minimo and IPO; over 24 hours) and the ratei by months of more than 15 days.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Art. 44 gratifica feriale, art. 42 c) travel hours, art. 21 annual hours premium.

    - Art. 44 (PDF p. 64, read on the page image): in July a gratifica feriale of 12% of minimo contrattuale and IPO, twelfths for a start or end within the year from 1 July to 30 June (fraction over 15 days whole), 100% of the twelfths of pregnancy, puerperium, sickness and injury: modelled as parameters.holiday_bonus; it was not modelled before. The renewals of 2016, 2020 and 2024 do not amend it. Art. 67 (PDF p. 83) lists the gratifica feriale in the TFR base.
    - Art. 42 point 1 c) (PDF p. 63): 50% of the hourly pay of minimo and IPO for the travel hours outside the schedule, operai only: travel_hours_share 0.5 on the CCNL hourly base, which also holds the scatti (approximation in the transformation); paid also on a one-day mission, the 24-hour condition following d) only. The ex-chimici cohort of the special part (p. 104) has its own art. 42, not modelled.
    - Art. 21 c. 30 as amended by the 2024 renewal (p. 4): 30% of the pay of the first 120 hours over 2024 a year (2530 for the discontinui), paid at year end or termination, out of the TFR base by art. 67: not computed, recorded as a coverage note with the caller's route (BonusEvent kind 'bonus').
    - Art. 45: additional_months 13 confirmed; the provenance now cites the CNEL text of this bundle and points to holiday_bonus for art. 44.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The termination notice of art. 49, from a proposal by gpt-6-sol on the OCR of the CNEL text of 2014 and the renewals of 2016, 2020 and 2024.

    - The two tables and the clauses match the OCR of pp. 104-105 (sha256 of the PDF recorded); the 2020 abrogation (OCR of p. 5) removes the extra indemnity on retirement or comporto, not the notice terms.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Foncer, FASIE and ferie of Capitolo VII; renewal of 16 November 2016.

    - Neither fund was in the bundle and the ferie were 20 at every seniority from an unsigned web page. The renewal of 2016 (signed ipotesi febcf735, definitive extract 9245068f) sets Foncer at 1.7% then 1.8% from July 2019 plus 0.2% for Capitolo VII, FASIE 140 + 140 a year for the workers who join, and the ferie of Capitolo VII at 4 weeks up to 10 years, 5 beyond.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 37 of the CCNL of 28 July 2014 (PDF p. 60) and its letter b) as amended by the renewal of 22 July 2024 (p. 4): what the comporto count leaves out.

    - The comporto counted every sick day: the hospital stays up to 60 days and the life-saving therapy days of a serious illness up to the comporto of the band are now left out.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Capitolo VII art. 65 of the CCNL of 28 July 2014 (PDF p. 123): the EAR of the quadri; the renewals of 2020 and 2024 checked for changes.

    - The bundle had no EAR for the quadri: 172 EUR a month added on level A, every worker of which is a quadro (p. 112).

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 37 of the CCNL of 28 July 2014 (PDF pp. 60-61), the sick pay by seniority, its prolongation by the hospital stays and its restart; the renewals of 2016, 2020 and 2024 checked for changes.

    - The bundle paid 100% of the gross pay for 180 days and nothing after: art. 37 pays the net pay in full, then 66% and 50% up to the comporto by seniority (3/3/2, 4/3/3, 7/5 months).
    - The comporto and its exclusions move from comporto_windows to the cumulation, which also restarts the pay after two months of work and prolongs the 50% by the hospital stays.
    - The therapy days of letter b) keep the job, not the pay: new engine flag therapy_unpaid.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The holidays paid on a Sunday: cap. VII, art. 34, PDF p. 102.

    - Page image: art. 34 letter c) lists the 'S. Patrono della località dove ha sede lo stabilimento o l'azienda' and pays 'una festività di cui alle lettere b) e c)' on a Sunday a day of pay; the turnisti of the semicontinuous shifts are left out, not told apart.
    - The divisor (L. 90/1954 and the CCNL absences) was not read again.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The top-up of the compulsory maternity leave: Art. 39 - Trattamento in caso di maternità/paternità, PDF p. 62 (page image).

    - The file had no maternity rule: the run paid the INPS indemnity alone, with the notice that the treatment of the CCNL was not modelled.

??? note "Controllo 2026-12-31: claude-sonnet-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid absence, read on the page text of the signed agreement with the rule of the file beside it.

    - PDF page 124: Art. 66, incl. multi-week schedules. 8h 92.49 on 2,000; 6-day 6h40 77.07.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `A` | Level A — quadri and workers with maximum autonomy and managerial responsibility | € 2,400.50 | 2027-06-01 |
| `B1` | Level B1 — workers with high professional skill or specialisation and full IPO | € 2,222.70 | 2027-06-01 |
| `B2` | Level B2 — workers with high professional skill or specialisation, without IPO | € 2,222.70 | 2027-06-01 |
| `C1` | Level C1 — workers with basic technical or managerial responsibility and full IPO | € 1,979.65 | 2027-06-01 |
| `C2` | Level C2 — workers with basic technical or managerial responsibility and reduced IPO | € 1,979.65 | 2027-06-01 |
| `C3` | Level C3 — workers with basic technical or managerial responsibility, without IPO | € 1,979.65 | 2027-06-01 |
| `D1` | Level D1 — workers with medium-complexity operative functions and full IPO | € 1,777.44 | 2027-06-01 |
| `D2` | Level D2 — workers with medium-complexity operative functions and reduced IPO | € 1,777.44 | 2027-06-01 |
| `D3` | Level D3 — workers with medium-complexity operative functions, without IPO | € 1,777.44 | 2027-06-01 |
| `E1` | Level E1 — workers with executive duties and position IPO allowance (CCNL IPO art.) | € 1,656.05 | 2027-06-01 |
| `E2` | Level E2 — workers with executive duties, standardised operative tasks | € 1,656.05 | 2027-06-01 |
| `E3` | Level E3 — workers with executive duties (sanitary ware and tableware only) | € 1,656.05 | 2027-06-01 |
| `F` | Level F — entry-level workers performing basic operations | € 1,644.34 | 2027-06-01 |

## Semplificazioni note

### Di questo contratto

Ogni voce è un limite noto del modello. Un limite aperto che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento di ogni risultato a cui si applica (`open_limitation`); il risultato elenca quelli che lo riguardano in `assurance.limitations`.

!!! note "ceramica-sanitaria-stoviglieria-confindustria/apprentice_seniority_amount · seniority · effetto sugli importi: unknown · resolved"
    APPRENTICE INCREMENT: apprentice_amount=null. No confirmation from any accessible primary source for B122 industria. The EUR 6 value is confirmed only for CCNL Ceramica Artigianato (V751), not B122. Italian CCNLs frequently exclude apprentices from seniority accrual during the training period (D.Lgs 81/2015 Art. 47), so null may be the correct answer rather than a gap. Verification requires full CCNL text (Arts. 80-82 of the July 2024 rinnovo), which is not publicly machine-readable.

    **Quando:** si applica `seniority`; tipo di rapporto: apprentice.

    **Come si risolve:** Resolved as a duplicate of ceramica-industria-confindustria/apprentice_seniority, which stays open (review of 2026-10-30): both track the missing parameters.seniority_increments.apprentice_amount, which makes seniority_first_cadence pay apprentices no increment.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027_TABELLE.pdf | tabella_retributiva | 2024-07-22 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027_TABELLE.pdf) |

??? note "Note di copertura"
    SALARY MODEL: conglobated tabular minimum + IPO (Organisational Position Allowance) as a separate fixed_allowance for the levels that receive it (all but F). Source: official FILCTEM-CGIL tables (PDF signed 22/07/2024, CERAMICA SANITARIA E STOVIGLIERIA).
    
    HOURLY_DIVISOR: 173 hours/month (40h weeks × 52/12 = 173.33 rounded). Verified on lavoro-economia.it for CCNL B122.
    
    SENIORITY: 5 biennial increments (cadence 24 months, maximum 5). Amounts from kitech.it (B122, primary levels). Amounts for B2, C2, C3, D2, D3, E2 confirmed equal to B1, C1, D1, E1 respectively: kitech.it (B122, 2026-07-01) shows B1=B2=17.56, C1=C2=C3=12.91, D1=D2=D3=12.14, E1=E2=8.78 EUR. All sub-levels within a grade share the same scatto amount per CCNL B122 category rule (same tabular minimum, standard practice for CCNL ceramica); not confirmed from a primary source.
    
    APPRENTICESHIP: 95% of destination level (base + IPO) for full contract duration. Confirmed by ISFOL official monitoring report (old.isfol.it, citing the ceramica apprendistato agreement of 17/07/2012): 'La retribuzione dell’apprendista per tutta la durata del contratto formativo di qualificazione è fissata nella misura del 95% del livello salariale (minimo di categoria più indennità di posizione)'. The 22/07/2024 renewal modifies Arts. 75 and 80-82 but independent sources confirm no change to apprenticeship structure. Maximum legal duration per D.Lgs 81/2015 Art. 44.
    
    SUB-SECTOR: CERAMICA SANITARIA E STOVIGLIERIA of CCNL B122 (table on p. 3 of the 2024 renewal tables): a lower minimum and a higher IPO than Piastrelle and Refrattari, which the sibling ceramica-industria-confindustria models, and a level E3 they do not have. The other rules are copied from that sibling.
    
    APPRENTICE SENIORITY (accordo apprendistato 17 luglio 2012, art. 7, PDF p. 7): 'Il trattamento retributivo dell’apprendista, per tutta la durata del contratto formativo di qualificazione, viene fissato nella misura del 95% del livello salariale (minimo di categoria più indennità di posizione organizzativa)': no increment during the apprenticeship (apprentice_amount 0); 'L’anzianità di servizio sarà computata, in caso di conferma del rapporto a tempo indeterminato, dalla data di instaurazione dell’apprendistato' (apprenticeship_credit_share 1).
    
    LEVEL E3: the seniority increment of E3 is the one of the other E levels (8.78), the increments being set by category letter; the level description and the apprenticeship track are those of E2.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 37 (CNEL 2014, scanned), PDF p. 60, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/68, sha256 6a62203105c06f3b9d53b1278bce2271beb9a1dcd9a6538b336b461b0a19c154): '1) 8 mesi per anzianità di servizio fino a 3 anni compiuti; 2) 10 mesi per anzianità di servizio oltre i 3 e fino a 6 anni compiuti; 3) 12 mesi per anzianità di servizio oltre i 6 anni compiuti. [...] In caso di più assenze i periodi di conservazione del posto suindicati si intendono riferiti ad un arco temporale pari a 36 mesi.' Modelled as sickness_rules.comporto_windows; 8, 10 and 12 months as 243, 304 and 365 days (x 365/12); the 'arco temporale' read as the 36 months before the day. Left out of the count (comporto_windows[].exclusions): 'a) [...] i periodi di ricovero ospedaliero fino ad un massimo di 60 giorni complessivi di calendario', hospital_max_days 60 over the window, the stays of a serious illness included; 'b) [...] per i lavoratori affetti da patologie oncologiche, Sclerosi Laterale Amiotrofica (SLA), Parkinson e Alzheimer i giorni di assenza per malattia, anche non continuativi, richiesti per terapie salvavita, certificati dalla struttura pubblica o convenzionata, fino ad un massimo di periodo pari al 100% del periodo di comporto spettante' (renewal of 22 July 2024, p. 4, https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027.pdf, sha256 b3ba1b4418666d8e2dfb9e98787a93006734fb1b887feba2159f0058cdb5593d), serious_max_days equal to the comporto of the band (243, 304, 365): the caller states the illness as SicknessEpisode.serious_illness and the therapy days as excluded_comporto_days. The 50% of the 2014 text, in force before 22 July 2024, is not modelled.
    
    APPRENTICESHIP PERCENTAGE (accordo apprendistato 17 luglio 2012, Confindustria Ceramica, art. 7, PDF p. 7): 'Il trattamento retributivo dell’apprendista [...] viene fissato nella misura del 95% del livello salariale (minimo di categoria più indennità di posizione organizzativa)': the percentage applies to the minimum and to the IPO (apprenticeship_pct_relevant).
    
    ANNUAL HOURS PREMIUM (art. 21 as amended by the renewal of 22 July 2024, p. 4, https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027.pdf, sha256 b3ba1b4418666d8e2dfb9e98787a93006734fb1b887feba2159f0058cdb5593d): at the end of each calendar year, or at the termination, 'un importo pari al 30% della retribuzione relativa alle sole prime 120 ore prestate oltre il limite globale annuo convenzionalmente stabilito in 2024 ore (2530 per i lavoratori discontinui di cui all'art. 22)', the 2024 hours counting ferie, holidays on working days, paid assemblies and union permits, bereavement, the rest days and annual reduction of art. 35, blood and marrow donation, the birth permits of art. 39 and the conto ore permits. Art. 21 c. 32: the 2024 hours and the 120 are reproportioned for a hire, a termination or a zero-hour CIG within the year; the special part of the ex-chimici workers (PDF p. 99) reads 2,429 for the discontinui, the renewal 2,530. Not computed: the engine keeps no annual count of the hours worked and credited. The caller pays it as a BonusEvent (kind 'bonus') of December or of the termination month: 30% x the hourly pay x min(120, hours over the limit); ordinary IRPEF and INPS, out of the TFR base, which art. 67 (PDF p. 83) limits to the elements it lists.
    
    TERMINATION NOTICE (art. 49 of the coordinated text of 2014, as amended in 2020): operai 15 days; qualifiche speciali (role qualifica_speciale) C-D 1, 1.5, 2 months, E 1, 1, 1.5; impiegati and quadri A-B 2, 3, 4 months, C-D 1.5, 2, 3, up to 5, 10, over 10 years; resignation at half (22.5 days rounded down to 22); from the next 16th or 1st; indemnity in the TFR base. Impiegati of E and F have no band in the text.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/ceramica-sanitaria-stoviglieria-confindustria.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/ceramica-sanitaria-stoviglieria-confindustria.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/ceramica-sanitaria-stoviglieria-confindustria.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/ceramica-sanitaria-stoviglieria-confindustria.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/ceramica-sanitaria-stoviglieria-confindustria/example.py"
```
