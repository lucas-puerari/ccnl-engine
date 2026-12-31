# Registro tecnico: CCNL per il personale dipendente non dirigente delle imprese di assicurazione (ANIA)

| | |
|---|---|
| **Codice CNEL** | `J121` |
| **Settore** | assicurazioni |
| **Famiglia** | `assicurazioni` |
| **Settore fiscale** | `credito` |
| **Ultimo rinnovo** | 2026-05-13 |
| **Lavoratori** | 57.281 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 12 su 193 |

[← Scheda del contratto](../assicurazioni-ania.md)

??? note "Firmatari"
    - ANIA
    - FIRST-CISL
    - FISAC-CGIL
    - FNA
    - SNFIA
    - UILCA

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
| **Provenienza delle regole** | 64 verified / 9 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-05-13 |
| **Ultimo controllo** | 2026-12-24 |
| **Ultimo aumento noto** | 2028-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Apprentice seniority: art. 113 (p. 81) and Allegato 18 cap. 3 artt. 5, 8 and 9 (pp. 250, 253, OCR) of the CCNL of 22 February 2017.

    - The apprentice is classified up to two levels below, then one; the period 'è computato integralmente nella maturazione dell'anzianità e degli automatismi' (art. 8), the general CCNL applies to what the accordo does not settle (art. 9) and art. 113 counts the seniority of the scatto from the hire month: the increments of the level the apprentice is paid at.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 24 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Allegati 2/A and 2/B (tranches 1.1.2026, 1.1.2027, 1.1.2028) of the signed annex, scanned pp. 3, 5, 7, 9, transcribed cell by cell by a separate model session; art. 113 of the CCNL 2017 (CNEL 224217, p. 81). Class 1 of 2/B checked against the base salaries of the file and on the page image (L5 2027).

    - Added Level.class_tables for both cohorts.
    - Corrected the 2027 base salary of L5 to the printed 2391.48 (was 2391.49).

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Sickness of artt. 44 and 46 against the research of a separate model session; quotes checked on the OCR of the source.

    - Replaced 360 days of one episode with the chain of art. 46 reset after four months, by seniority, with the serious-illness and hospital rules of art. 44.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: none.shift_work.
    - Left out: bands[0:holiday]: work/role/rate not applicable (personale della Disciplina Speciale, Parte prima); bands[1:sunday]: work/role/rate not applicable (personale della Disciplina Speciale, Parte prima); bands[2:rest_day]: work/role/rate not applicable (personale della Disciplina Speciale, Parte prima); bands[3:night_early]: quote quote_not_in_file; travel: kind delegated applied by hand.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:holiday], bands[1:sunday], bands[2:rest_day], none.night_work.
    - Left out: travel: kind delegated applied by hand; none.shift_work: skipped.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: accrual_fraction_silent.

    - A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The indennità economica of the funzionari against the signed tables of 13.5.2026.

    - The indennità of the funzionari was an outside-input limitation; 33 allowances now carry it.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** The INPS rates of credito and assicurazioni item by item against the statutes, the INPS table of 2012 and the INPS circulars 140/2012 and 70/2023 and msg. 59/2001.

    - INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.30% of D.I. 78459/2014, dirigenti excluded (parameters.solidarity_fund).

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** The sickness limits of artt. 44 and 46 of the ipotesi di intesa of 13 May 2026 (scanned pages viewed) and art. 6 of the apprenticeship rules of the testo coordinato of 2017.

    - The chain summed every day past the 40 months, the excluded hospital days lost the full pay, the life-saving therapy months and the stays over 7 days of the serious illnesses were not applied and the apprentices kept the comporto of art. 44.
    - SICKNESS LIMITS (art. 44 and art. 46 of the ipotesi di intesa of 13 May 2026, PDF pp. 7-8 (scanned), https://www.fisac-cgil.it/wp-content/uploads/CCNL-ANIA_compressed.pdf, sha256 b93a0549d28901da9a9c4d5d50b5a76e659cdead9e8d89313fa240b194f202ae; art. 6 of the apprenticeship rules, testo coordinato of 15 December 2017, PDF pp. 312-313, https://www.firstcisl.it/wp-content/uploads/2017/12/2017-12-15-ANIA-ccnl-testo-coordinato.pdf, sha256 8ece938521408684e42e603a94c334b9e9d2c62e0517cc7eef18e5fc6e9cf5be): the chain counts the absences of the '40 mesi precedenti ciascun giorno di assenza', 1200 days by the nota a verbale 'ciascun mese equivale a 30 giorni' (band window_days); the full pay follows the comporto ('Per l'intera durata dei periodi suindicati sarà corrisposto un importo pari all'intera retribuzione'), so the hospital days the comporto leaves out are paid in full too (chain_limits.pay_over_comporto). From 13 May 2026 (art. 173, PDF p. 17: 'decorre dal 13 maggio 2026'), for the serious illnesses of comma 2 (SicknessEpisode.serious_illness): 'In caso di svolgimento di terapie c.d. salvavita i predetti periodi già aumentati, si incrementano ulteriormente di due mesi', 60 days more of comporto and full pay for an episode of serious_illness_kind 'certified_related_life_saving_therapy', which implies the serious illness; and 'sono escluse dal computo dei periodi di cui ai commi 1 e 2 le assenze dovute a ricoveri di durata superiore a 7 giorni continuativi (compreso il day hospital) e sino ad un massimo di 150 giorni complessivi'. The caller lists the day hospital days among the hospital_stays. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the 150 days add to the 120 of the stays over 15 days of every illness, since comma 5 excludes from the periods of commi 1 and 2 and does not replace comma 4, which excludes from those of comma 1; each day is left out once, at most 270 days of stays over 15 days. Apprentices (art. 6): 'l'impresa conserva il posto per un periodo complessivo di assenza a tali titoli pari a sei mesi per i rapporti di apprendistato di tre anni, a quattro mesi per quelli di due anni e a due mesi per quelli di un anno' (180, 120, 60 days by Apprentice.programme_months); maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): a programme longer than two years takes 6 months, longer than one year 4, an unstated length 6. The ANIA recommendation to apply art. 44 to the seriously ill apprentices is not binding: their comporto stays that of art. 6.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 68-69 and 132 notice, CCNL ANIA 2017 (CNEL 224217), PDF pp. 49 and 87; 2022 renewal OCR checked for changes.

    - 6 or 9 months (7 or 10 for Funzionari) by 25 years of service for every dismissal but just cause; one month for a resignation; the 2022 renewal leaves them unchanged.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: arts. 103 to 107, PDF p. 78 (page image); art. 109, p. 79, art. 122, p. 84, and the 14 months (text layer); renewal of 2026 (OCR).

    - The hour was a fourteenth of the yearly pay: art. 104 c. 2 takes a twelfth.
    - Level 7 (Funzionari) was paid every hour of overtime: the rules stop at the 6th level.
    - On the rest day the hour was paid too: art. 106 gives 30% and the rest on another day.
    - Overtime on a Sunday was that of a working day: 30%.
    - Overtime on a holiday at night had no rate and was refused: 45%.
    - 25%, 45% and 30% match.
    - Not modelled: the banca ore of the first 50 hours of the year (art. 109), a notice.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Who sits on the 6th level, art. 92, read on the page images of the text of 2017 (PDF pp. 104-106).

    - The level was reserved to the category quadro: a clerk of the Area professionale B, posizione organizzativa 3, was refused or paid as a quadro. It now admits both.
    - The 74.09 asked for the role 'quadro_6' beside the category: a quadro stated by the category alone was not paid it. The role 'quadro_6' is replaced by the category.
    - OPEN: the nota a verbale of art. 109 (PDF p. 128) extends the overtime rules to the impiegati of the Area professionale B, posizione organizzativa 3. The text does not say here whether the quadri of the 6th level have them: the bundle pays both, as before.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Arts. 104, 105 and 106, p. 78: the hour of the ordinary work on a holiday, a Sunday and a rest day.

    - The ordinary hours of a holiday, a Sunday and a rest day were on a month over 160: arts. 105 and 106 name the hour of art. 104, a twelfth of the yearly pay over 160.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `L7` | 7° livello — Funzionario | € 3,112.27 | 2028-01-01 |
| `L6` | 6° livello — Quadro; Area professionale B, posizione organizzativa 3 | € 2,629.37 | 2028-01-01 |
| `L5` | 5° livello — Impiegato | € 2,463.96 | 2028-01-01 |
| `L4` | 4° livello — Impiegato | € 2,324.66 | 2028-01-01 |
| `L3` | 3° livello — Impiegato | € 2,130.75 | 2028-01-01 |
| `L2` | 2° livello — Impiegato | € 1,946.58 | 2028-01-01 |
| `L1` | 1° livello — Impiegato | € 1,846.38 | 2028-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "assicurazioni-ania/inps_credit_rate_unverified · inps_employer · effetto sugli importi: unknown · resolved"
    INPS employer_rate 26.76% flat from kitech.it (Credito e Assicurazioni 2026); reuses 2026-credito.json. Verify against the annual INPS circular.

    **Ambito registrato:** si applica `inps_employer`.

    **Nota di chiusura:** Resolved as a duplicate of assicurazioni-ania/inps_sector_rates_unsourced (review of 2026-10-30), itself closed on 2026-12-06 by maintainer decision: both say the credito employer rate is not confirmed by a 2026 INPS source. contribution/2026/credito.json now takes 26.76 from the INPS 2012 table and keeps the Fondo di solidarietà out of the totals, in parameters.solidarity_fund.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.first-cisl.it/ | tabella_retributiva | 2026-05-13 | [↗](https://www.first-cisl.it/) |
| https://www.contratticcnl.it/ | altro | — | [↗](https://www.contratticcnl.it/) |

??? note "Note di copertura"
    First tranche decorrenza 01/01/2026 is retroactive; CCNL signed 13/05/2026. Arretrati January–July 2026 paid in July 2026 (Allegato 7). Period start is 2026-01-01 in the engine.
    
    Additional months = 14 (tredicesima + quattordicesima). Monthly amounts are 1/14 of annual retribuzione. Source: Allegato 2/B header, FirstCISL PDF rinnovo 13/05/2026.
    
    Seniority: cl 1 = anni 1-4 (48 months, quadriennale); cl 2 onward = 3 years each (36 months, triennale). Source: Art. 113 CCNL + Allegato 2/B class table.
    
    L7 maximum seniority class is CL08 (anni 23-25); L1-L6 reach CL12 (oltre 34 anni). maximum_count_by_level overrides L7 to 7 advances.
    
    Hourly divisor 160 (37h/week). Source: ilccnl.it, confirmed from Art. orario di lavoro CCNL ANIA.
    
    Seniority increment amounts vary across tranches (e.g. L4: 67.51 → 70.17 → 72.30). Represented exactly via TimeSeries in amount_by_level.
    
    Indennità profilo J) 4° livello (Allegato 2/E) — modelled as fixed_allowance IND_PROFILO_J on L4 with role 'profilo_j'. Amounts: €57.26/mese dal 01/01/2026, €59.51 dal 01/01/2027, €61.32 dal 01/01/2028. Set Employment.roles=profilo_j to include it (review of 2026-10-30).
    
    Indennità economica 6° livello quadro (Allegato 2/F): fixed_allowance IND_QUADRO_6 on L6, 74.09 a month from 1 January 2026, for a worker stated as quadro (Employment.category, or the role quadro). The impiegati of the Area professionale B, posizione organizzativa 3, are on the same pay level and have none: state the category.
    
    SOLIDARITY FUND: Fondo di solidarietà del settore assicurativo (accord ANIA of 20 May 2013, D.I. 78459 of 17 January 2014): ordinary contribution 0.30% of the INPS taxable pay of permanent workers, 0.20% employer and 0.10% worker, dirigenti excluded (INPS circ. 56/2015 p. 11); collected by INPS in the overall rate.
    
    CLASS TABLES (art. 113; Allegati 2/A and 2/B of the renewal 2026, signed annex pp. 3, 5, 7, 9): the salary of the personale amministrativo is the cell of its level and seniority class, in Allegato 2/A for the staff in service on 18 December 1999 and 2/B for the later hires (Level.class_tables, by the hire date and the months of service); the increments of parameters.seniority_increments are then not paid. Classes of 2/A: two years each up to cl 6, three after, cl 13 'oltre'; of 2/B: four years, then three, cl 12 'oltre'. The art. 113 rule that counts the service from the first of the month of hire (hired by the 15th) or of the next month is read off SeniorityFact.months.
    
    SICKNESS (Artt. 44 and 46, ipotesi di intesa 13 maggio 2026, PDF pp. 7-8 (scanned), https://www.fisac-cgil.it/wp-content/uploads/CCNL-ANIA_compressed.pdf, sha256 b93a0549d28901da9a9c4d5d50b5a76e659cdead9e8d89313fa240b194f202ae): comporto of 12 months up to 10 years of seniority and 18 above, 'Per l'intera durata dei periodi suindicati sarà corrisposto un importo pari all'intera retribuzione'; the absences 'si sommano a meno che, tra una assenza ed un'altra, non intercorra un intervallo di almeno quattro mesi', over the 40 months before each day. Modelled as sickness_rules.cumulation: a chain reset after 120 days of work with the comporto over the chain, 360/540 days in full, 450/720 for a serious illness, hospital stays over 15 days left out up to 120.
    
    Indennità economica funzionari (Allegati 2/C and 2/D, tables signed with the accordo of 13.5.2026, from 1.1.2026, 1.1.2027 and 1.1.2028): IND_FUNZ_* allowances on L7 by role (funzionario_senior, funzionario_business, funzionario_ex_f2 for the assegno ad personam), by class of years as funzionario (Employment.level_started_on) and by Allegato (role assunto_ante_18_12_1999 for 2/C).
    
    Salary tables: FirstCISL Gruppo Unipol, Allegato 2/B — Tabella omnicomprensiva post-1999, decorrenza 01/01/2026, 01/01/2027, 01/01/2028.
    
    Apprenticeship: Art. 5, Allegato 18 (Accordo apprendistato professionalizzante), CCNL testo 2017/2018, confirmed applicable post-rinnovo 2026.
    
    Class cadence: Art. 113 CCNL + column 'Anni serv.' Allegato 2/B.
    
    INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.30% of D.I. 78459/2014, dirigenti excluded (parameters.solidarity_fund).
    
    SICKNESS LIMITS (art. 44 and art. 46 of the ipotesi di intesa of 13 May 2026, PDF pp. 7-8 (scanned), https://www.fisac-cgil.it/wp-content/uploads/CCNL-ANIA_compressed.pdf, sha256 b93a0549d28901da9a9c4d5d50b5a76e659cdead9e8d89313fa240b194f202ae; art. 6 of the apprenticeship rules, testo coordinato of 15 December 2017, PDF pp. 312-313, https://www.firstcisl.it/wp-content/uploads/2017/12/2017-12-15-ANIA-ccnl-testo-coordinato.pdf, sha256 8ece938521408684e42e603a94c334b9e9d2c62e0517cc7eef18e5fc6e9cf5be): the chain counts the absences of the '40 mesi precedenti ciascun giorno di assenza', 1200 days by the nota a verbale 'ciascun mese equivale a 30 giorni' (band window_days); the full pay follows the comporto ('Per l'intera durata dei periodi suindicati sarà corrisposto un importo pari all'intera retribuzione'), so the hospital days the comporto leaves out are paid in full too (chain_limits.pay_over_comporto). From 13 May 2026 (art. 173, PDF p. 17: 'decorre dal 13 maggio 2026'), for the serious illnesses of comma 2 (SicknessEpisode.serious_illness): 'In caso di svolgimento di terapie c.d. salvavita i predetti periodi già aumentati, si incrementano ulteriormente di due mesi', 60 days more of comporto and full pay for an episode of serious_illness_kind 'certified_related_life_saving_therapy', which implies the serious illness; and 'sono escluse dal computo dei periodi di cui ai commi 1 e 2 le assenze dovute a ricoveri di durata superiore a 7 giorni continuativi (compreso il day hospital) e sino ad un massimo di 150 giorni complessivi'. The caller lists the day hospital days among the hospital_stays. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the 150 days add to the 120 of the stays over 15 days of every illness, since comma 5 excludes from the periods of commi 1 and 2 and does not replace comma 4, which excludes from those of comma 1; each day is left out once, at most 270 days of stays over 15 days. Apprentices (art. 6): 'l'impresa conserva il posto per un periodo complessivo di assenza a tali titoli pari a sei mesi per i rapporti di apprendistato di tre anni, a quattro mesi per quelli di due anni e a due mesi per quelli di un anno' (180, 120, 60 days by Apprentice.programme_months); maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): a programme longer than two years takes 6 months, longer than one year 4, an unstated length 6. The ANIA recommendation to apply art. 44 to the seriously ill apprentices is not binding: their comporto stays that of art. 6.
    
    Fraction of a month of the extra-month ratei: Arts. 112, 148 and 167 of the testo coordinato of 22 February 2017 give the two additional months 'in proporzione al periodo di servizio prestato' to a worker hired or leaving in the year, without saying when a fraction of a month counts; the renewals of 2022 and 2026 do not amend them (Allegato 13, a 15-day rule, concerns the pension fund only). The engine default (at least 15 days) applies with a missing source, so a run with a partial month is not payable. A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/assicurazioni-ania.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/assicurazioni-ania.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/assicurazioni-ania.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/assicurazioni-ania.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/assicurazioni-ania/example.py"
```
