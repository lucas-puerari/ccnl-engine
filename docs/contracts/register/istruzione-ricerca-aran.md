# Registro tecnico: CCNL Comparto Istruzione e Ricerca 2022-2024 e 2025-2027 (trattamento economico) - ARAN

| | |
|---|---|
| **Codice CNEL** | `S305` |
| **Settore** | Pubblica Amministrazione |
| **Famiglia** | `pubblico-impiego` |
| **Settore fiscale** | `pubblica-amministrazione` |
| **Ultimo rinnovo** | 2026-07-01 |
| **Lavoratori** | 1.254.737 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 197 su 198 |

[← Scheda del contratto](../istruzione-ricerca-aran.md)

??? note "Firmatari"
    - ARAN
    - CISL FSUR
    - FLC CGIL
    - UIL SCUOLA RUA
    - SNALS CONFSAL
    - GILDA UNAMS
    - ANIEF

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
| **Provenienza delle regole** | 60 verified / 161 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-07-01 |
| **Ultimo controllo** | 2026-12-28 |
| **Ultimo aumento noto** | 2027-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-09-18 | maintainer (human) | confirmed |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-10-17 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-28 | gpt-6-sol (ai) | corrected |

??? note "Controllo 2026-09-18: maintainer"
    **Ambito:** Whole file. The values checked were not recorded.

    - The review recorded no list of the documents it read.

??? note "Controllo 2026-10-12: claude-opus-5-5"
    **Ambito:** Salary tables of the seven scuola profiles, leave, sickness, seniority, overtime and the daily quota, against the signed ARAN texts of 2007, 2024, 2025 and 2026.

    - Every monthly tabellare was the annual amount over 13; the tables are per 12 mensilità plus the tredicesima: the values were about 7.7% low (e.g. Docente infanzia 2024: 1,724.65 -> 1,868.37).
    - The pre-2024 periods were back-calculated with the increments times 13 and started on 2022-01-01; they are now the tables of the CCNL 2019-2021, in force from 1 February 2023.
    - The CCNL 2025-2027 on the economic treatment, signed definitively on 1 July 2026, was missing: periods from 1.1.2025, 1.1.2026 and 1.1.2027 added.
    - Signatories: FLC CGIL did not sign the CCNL 2022-2024 (it signed the 2025-2027); ANIEF signed both and was missing.
    - Ferie: 32 days, 30 for the first 3 years (CCNL 2007 art. 13), not 28.
    - Sickness: comporto of 18 months with 9 months at 100%, 3 at 90% and 6 at 50% (art. 17), not 270 days at 100%.
    - Overtime: the scuola pays fixed hourly amounts, not percentages: the 15/30/30/50% bands had no basis and are removed.
    - Daily quota: no scuola text fixes it; by_26 is now assumed.

??? note "Controllo 2026-10-12: claude-opus-5-5"
    **Ambito:** Overtime of the scuola ATA staff: Tabella E1.7 of the CCNL 2019-2021 and the overtime articles of the CCNL 2022-2024 and 2025-2027.

    - The ATA 'prestazioni aggiuntive' are paid at fixed hourly amounts by area from 1 January 2024 (Tabella E1.7): nine bands in EUR per hour by area and time of day, now paid by the engine.
    - The CCNL 2022-2024 (art. 23) and 2025-2027 (art. 11) update only the università overtime (Tabella B4): the scuola amounts stay those of 2024.
    - The docenti ore aggiuntive (Tabella E1.6) are by activity, not by time of day: left to the caller (limitation fixed_hourly_overtime, docenti levels).

??? note "Controllo 2026-10-12: claude-opus-5-5"
    **Ambito:** Fasce stipendiali of the scuola staff, 2023-2027.

    - Every worker was paid the first fascia (0-8 years): the five higher fasce are now seniority steps, read on the tables of the three CCNL.
    - DOCENTE_SECONDARIA joined the scuola media and the laureato di II grado, equal in the first fascia only: split into DOCENTE_SECONDARIA (scuola media) and DOCENTE_LAUREATO_SECONDARIA_II.

??? note "Controllo 2026-10-12: claude-opus-5-5"
    **Ambito:** Months from 1.1.2022 to 31.1.2023 (CCNL 2019-2021 Tabella C1).

    - The file started on 1.2.2023 (limitation before_february_2023): the tabellare dal 1.1.2021 and the elemento perequativo by fascia of Tabella C1 now cover 2022 and January 2023.

??? note "Controllo 2026-10-17: claude-opus-5-5"
    **Ambito:** The number of instalments of the elemento perequativo of the CCNL 19/04/2018 the file pays until its conglobamento.

    - The 35 elemento perequativo records of the Scuola levels move from assumed to derived: INPS msg. 3224/2018 reads the element as paid 'con cadenza mensile', Tabella D2 of the CCNL 19/04/2018 gives 10 monthly instalments in 2018, and Tabella C1 of the CCNL 6/12/2022 (p. 244) prints the yearly amount as twelve monthly ones (308,04 = 12 x 25,67). No text puts it in the tredicesima. Art. 37 of the Scuola section was not read, so the records stay derived.
    - The absence rule stays assumed: no text of the comparto fixes the daily quota of an unpaid absence of the scuola staff.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** RPD tables of the CCNL 2019-2021 (E1.2), 2022-2024 (A3) and 2025-2027 (A3), text layer, against the research of a separate model session.

    - Added the RPD of the docenti by seniority band, 2022-2027; it is not an indennità di funzione by order of school.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Tabella 2 IIS of the CCNL scuola 24 luglio 2003 (PDF p. 121), text layer.

    - The IIS conglobata of the docenti di scuola materna ed elementare is 6,384.11 a year at every position: left out of the ENAM base.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Leaves the administration pays itself: CCNL Comparto Istruzione e Ricerca 2019-2021, 18 gennaio 2024, Art. 34 c. 2 (congedi dei genitori); CCNL Comparto Istruzione e Ricerca 2019-2021, 18 gennaio 2024, Art. 34 c. 2 (congedi dei genitori); CCNL Comparto Istruzione e Ricerca 2019-2021, 18 gennaio 2024, Art. 34 c. 3 (congedi dei genitori); CCNL Comparto Istruzione e Ricerca 2019-2021, 18 gennaio 2024, Art. 34 c. 4 (congedi dei genitori); CCNL Comparto Istruzione e Ricerca 2019-2021, 18 gennaio 2024, Art. 17 c. 3 (congedi per le donne vittime di violenza); CCNL Comparto Istruzione e Ricerca 2019-2021, 18 gennaio 2024, Art. 68 c. 1 (permessi previsti da particolari disposizioni di legge).

    - The leaves had the INPS indemnity of the private sector, free of contributions, in place of the pay of the administration; the sickness of a child was deducted.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: CCNL Comparto Scuola 2006-2009, 29 novembre 2007, Art. 15 cc. 3 and 5 (permessi retribuiti); L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

??? note "Controllo 2026-12-28: gpt-6-sol"
    **Ambito:** The quoted festive rates against the overtime bands of a Sunday worked with the weekly rest on another day.

    - The festive band also covers a Sunday worked with the weekly rest on another day. For an assistente: 2.20 euro an hour more by day, 2.75 at night.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `FUNZIONARIO_ED_ESPERTO` | ATA: Funzionario ed esperto (ex dsga, direttori servizi generali) | € 2,249.26 | 2027-01-01 |
| `DOCENTE_LAUREATO_SECONDARIA_II` | Docente laureato degli istituti secondari di II grado | € 2,141.60 | 2027-01-01 |
| `DOCENTE_SECONDARIA` | Docente scuola secondaria di I grado (scuola media, educazione fisica) | € 2,141.60 | 2027-01-01 |
| `DOCENTE_DIPLOMATO_SECONDARIA` | Docente diplomato degli istituti secondari di II grado | € 1,978.53 | 2027-01-01 |
| `DOCENTE_INFANZIA_PRIMARIA` | Docente scuola dell'infanzia e primaria | € 1,978.53 | 2027-01-01 |
| `ASSISTENTE` | ATA: Assistente amministrativo, assistente tecnico, cuoco, infermiere | € 1,717.20 | 2027-01-01 |
| `OPERATORE` | ATA: Operatore scolastico (nuovo profilo dal 1/5/2024 CCNL 18/1/2024) | € 1,615.41 | 2027-01-01 |
| `COLLABORATORE_SCOLASTICO` | ATA: Collaboratore scolastico (ex bidello, ex commesso) | € 1,540.49 | 2027-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    CNEL S305 confermato per comparto, include tutte le sezioni (scuola, università, ricerca, AFAM).

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| CCNL 2025-2027 sui principali aspetti del trattamento economico, signed definitively on 1 July 2026 by ARAN and every union of the comparto. Tabella A2 (pp. 18-19): tabellare from 1.1.2025, 1.1.2026, 1.1.2027. | altro | 2026-07-01 | [↗](https://www.aranagenzia.it/wp-content/uploads/2026/07/2026_07_01_CCNL_C_IR_2025-2027.pdf) |
| CCNL 2022-2024 (FLC CGIL did not sign). Tabella A2 (pp. 50-51): tabellare from 1.1.2024. | altro | 2025-12-23 | [↗](https://www.aranagenzia.it/wp-content/uploads/2025/12/2025_12_23_COMP-IR_2022-2024.pdf) |
| CCNL 2019-2021. Tabelle C1 and E1.5 (pp. 246, 256): tabellare from 1.2.2023. | altro | 2024-01-18 | [↗](https://www.aranagenzia.it/wp-content/uploads/2024/01/2024_01_18_COMP-IR_2019-2021.pdf) |
| CCNL Scuola 2006-2009, still in force for ferie (art. 13), malattia (art. 17) and tredicesima (art. 80). | altro | 2007-11-29 | [↗](https://www.aranagenzia.it/wp-content/uploads/2024/07/CCNL-SCUOLA-2006-2009.pdf) |
| Fondo Scuola Espero, Scheda I costi, 17 December 2026 | altro | — | [↗](https://www.fondoespero.it/cms/resource/open/574/scheda-i-costi(1).pdf) |

??? note "Note di copertura"
    Workforce counts are not used in payroll. Published press estimates are descriptive only; no headcount is inferred for an employer or this school section.
    
    RPD (Retribuzione Professionale Docenti, art. 83 CCNL 2007; Tabella A3): the same for every order of school, by service seniority (0-14, 15-27, 28 and over years), on 12 monthly payments: 205.10 / 252.10 / 320.30 from 1 January 2025, 210.40 / 258.70 / 328.60 from 1 January 2027; the worker's recognised seniority (Employment.seniority) chooses the band.
    
    Part time uses the stated contractual ratio. L. 92/2012 art. 2 c. 29 excludes public-administration employees from NASpI addizionale. The high-qualification apprenticeship mentioned in D.Lgs. 81/2015 art. 47 is not modeled as a school wage track.
    
    This knowledge file implements the Scuola section. University, technologist, research and AFAM have their own agreement files.
    
    ATA: 156 is derived from 36 hours x 52 / 12 (2007 art. 51 c. 1). For teachers, retain 156 as the worker-favourable deduction reading, not a signed teacher divisor: D.Lgs. 297/1994 art. 595 fixes no numeric divisor. For hourly supplements requiring a derived base, the minimo_tabellare is a declared reading, not a verified ordinary rate (2007 art. 16 c. 4 only says retribuzione spettante). Scheduled school pay, not INAIL daily indemnity, covers eligible State-school injury.
    
    Espero enrollment must be stated; the engine does not infer silent assent or fixed-term enrollment eligibility. 1% + 1% is sourced to Art. 11(2) and the information sheet. The cash shares count only the pay the agreement and the sheet name; the gap of rates before 2026 is declared; the TFR conferred stays a notional INPS accrual.
    
    Declared scope: State-school employers modeled here are outside ex ENPDEP. The bundle cites INPS circ. 104/2014 for the classification; that primary circular was not independently read for this review.
    
    LEVELS. The Tabelle A1 and A2 of the CCNL 2022-2024 (from 1.1.2024) list 'Docente scuola dell'infanzia ed elementare' and 'Docente diplomato istituti sec. II grado' as two rows with the same amounts (22,420.48 a year in the first band): two levels with the same minimum, DOCENTE_INFANZIA_PRIMARIA and DOCENTE_DIPLOMATO_SECONDARIA, since only the first owes the ENAM.
    
    ENAM (L. 93/1957 art. 3): 1% of 80% of the stipendio of a permanent teacher of the scuola dell'infanzia and primaria, the IIS conglobata in the tabellare left out: EUR 6,384.11 a year on 12 months (CCNL 24.7.2003 Tabella 2, PDF p. 121), 532.01 a month (parameters.enam_iis_monthly).
    
    The ore aggiuntive of the docenti are paid at fixed hourly amounts by activity (CCNL 2019-2021 Tabella E1.6: corsi di recupero 55,00, insegnamento 38,50, non di insegnamento 19,25): bands OT_CORSO_RECUPERO_DOC, OT_INSEGNAMENTO_DOC and OT_NON_INSEGNAMENTO_DOC on the overtime kinds corso_recupero, insegnamento_aggiuntivo and non_insegnamento_aggiuntivo. The ATA areas are paid by the bands of Tabella E1.7.
    
    FASCE STIPENDIALI: the six fasce of anzianità di servizio (0-8, 9-14, 15-20, 21-27, 28-34, da 35) are paid as five seniority steps after 9, 15, 21, 28 and 35 years, each the difference between the monthly tabellari of two fasce (CCNL 2019-2021 Tabelle C1 and E1.5, 2022-2024 and 2025-2027 Tabella A2). The seniority is the anzianità di servizio recognised for the fasce (ricostruzione di carriera), which the caller states; the engine does not reconstruct it. The scuola media and the laureato di II grado have the same first fascia and differ above it: two levels, DOCENTE_SECONDARIA and DOCENTE_LAUREATO_SECONDARIA_II.
    
    FROM 1.1.2022 TO 31.1.2023: the tabellare dal 1.1.2021 of Tabella C1 of the CCNL 2019-2021 (column 1) and, apart, the elemento perequativo by fascia (column 2, 12 instalments assumed), conglobated in the tabellare from 1.2.2023. Exclude separate EP from TFS and TFR (INPS 3224 §3); apply the published MEF/RGS anticipation bands separately for 2022 and 2023 and the distinct statutory 2023 supplement.
    
    SALARY TABLES: monthly tabellare = annual tabellare of the fascia 0-8 over 12 (the tables are 'per 12 mensilità cui aggiungere la 13^ mensilità'). 1.2.2023-31.12.2023: CCNL 2019-2021 Tabelle C1 and E1.5; 2024: CCNL 2022-2024 Tabella A2; 2025, 2026, 2027: CCNL 2025-2027 Tabella A2.
    
    S305 is the declared agreement identifier for the Comparto Istruzione e Ricerca. This is classification metadata, not a payroll entitlement or an independent confirmation of S325.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/istruzione-ricerca-aran.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/istruzione-ricerca-aran.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/istruzione-ricerca-aran.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/istruzione-ricerca-aran.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/istruzione-ricerca-aran/example.py"
```
