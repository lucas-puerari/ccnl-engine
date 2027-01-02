# Registro tecnico: CCNL per i lavoratori dell'industria alimentare (Federalimentare)

| | |
|---|---|
| **Codice CNEL** | `E012` |
| **Settore** | industria |
| **Famiglia** | `alimentare` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2024-03-01 |
| **Lavoratori** | 210.296 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 152 su 332 |

[← Scheda del contratto](../alimentari-federalimentare.md)

??? note "Firmatari"
    - Federalimentare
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
| **Provenienza delle regole** | 274 verified / 238 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-03-01 |
| **Ultimo controllo** | 2026-12-24 |
| **Ultimo aumento noto** | 2027-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-13 | claude-opus-5-5 (ai) | corrected |
| 2026-10-13 | claude-opus-5-5 (ai) | corrected |
| 2026-10-17 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-02 | claude-opus-5-5 (ai) | corrected |
| 2026-11-02 | claude-opus-5-5 (ai) | corrected |
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-09 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-13 | gpt-6-sol (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |

??? note "Controllo 2026-10-13: claude-opus-5-5"
    **Ambito:** Every payable rule read again in the signed CCNL of 1 March 2024 (FLAI-CGIL text, 470 pages; FAI-CISL copy identical in the tables), for the production tier.

    - 87 records verified; every aggregator and union press source replaced by the signed text. Pages are physical PDF pages, one above the printed page number.
    - IAR from 1 September 2027: the printed Art. 51 lett. D column (73.73 to 169.57), not a scaling on level 4 (the 11 euro are on parameter 137).
    - EDR paid for 13 months (Art. 52): months_per_year 13.
    - Overtime 45% day, 50% night, 60% holiday (Art. 31, first table), not 30/37/45; the other sub-sector tables are a declared limitation.
    - Absence by the hour (monthly/173, 8 hours a day), not 1/26; ferie 22 working days on the 5-day week, not 20.
    - Sickness: 186 days at 100% of the net normal pay (Art. 47), not 180; the 50% band and the comporto windows are a declared limitation.
    - Apprenticeship: the period boundaries of Art. 21 per level (4 at 6/20, 1 at 10/20, 5 at 6); apprentice_seniority closed with a zero amount (derived).
    - Alifond 1.50%/1% from 1 January 2025 (Art. 74). Contingenza frozen at 1 November 1991, seniority amounts since 1 August 1998.
    - Art. 51 bis, Art. 74 bis, Art. 51 ter and the other contributions declared in one limitation. No renewal or verifica after the CCNL of 1 March 2024 through October 2026.

??? note "Controllo 2026-10-13: claude-opus-5-5"
    **Ambito:** Scope of the declared limitations.

    - sickness_half_pay_and_comporto (the comporto of every worker and the half-pay days above five years) is recorded on every run with a sickness event.

??? note "Controllo 2026-10-17: claude-opus-5-5"
    **Ambito:** Periodic review due 2026-12-01: the minimi of every level and tranche, the ex contingenza, the EDR, the IAR, the scatti, the indennità di funzione and the extra months against the CCNL of 1 March 2024, and a year and a termination of a 3rd level impiegato against a hand oracle.

    - Art. 51 lett. A (PDF p. 116): the 40 minimi of the eight levels from December 2023 to January 2027 match the file.
    - Art. 52 (PDF p. 121): ex contingenza of the eight levels (1S 545,72 to 6 515,31) and EDR of 10,33 on 13 mensilità. Match.
    - Art. 51 lett. D (PDF p. 118): IAR of the eight levels from December 2023 and September 2027. Match. Art. 53: five biennial scatti, 1S 51,42 to 6 22,35. Match. Art. 23: indennità di funzione of the quadri, 100 euro. Match.
    - Art. 54 (PDF p. 123): tredicesima and quattordicesima of the monthly pay, in twelfths for a hire within the year; the EDR is paid on 13 mensilità, so the quattordicesima leaves it out, as the engine does. Art. 54 states neither the accrual period nor the payment month of the quattordicesima of the impiegati: the engine and the oracle read them from the gratifica speciale of the operai (PDF p. 215: paid with the June pay, accrued from 1 July to 30 June), an interpretation, not a statement of Art. 54.
    - Hand oracle (tests/knowledge/italian_payroll_engine/period/sector, scenarios alimentari-year and alimentari-june): a 3rd level impiegato hired on 1 January 2026 by an employer with 50 employees; every payment and the year (gross, contributions, tax, net, TFR, employer cost) match the engine to the cent.
    - Triage: overtime_subsector_tables (the overtime percentages of the subsector tables) and sickness_half_pay_and_comporto (half pay and the comporto) change pay only on runs with overtime or sickness events; each needs an engine change and stays open for a separate pull request.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The notice of Art. 72 (PDF pp. 149-150).

    - Art. 72 (pp. 149-150): impiegati by level and service from the middle or end of the month, operai 12/20 days from any day, intermedi apart (not modelled), indemnity at the pay of the period: work_rules.notice. Found by a delegated search, checked again on the PDF text.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The premio di campagna of Art. 51 ter (PDF p. 120).

    - Art. 51 ter: the monthly premio di campagna by level of the seasonal workers on tomatoes and fresh peas, 142.57 to 61.99, found by a delegated search and read again in the PDF text layer: levels[].fixed_allowances[PREMIO_CAMPAGNA].

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The trattamento economico per mancata contrattazione di secondo livello of Art. 51 bis (PDF p. 119).

    - Art. 51 bis: paid from 1 January 2027 on 12 months, 75.55 (1S) to 32.85 (6), out of the TFR, by the firms without the premio per obiettivi: levels[].fixed_allowances[MANCATA_CONTRATTAZIONE]. The note read a start of 1 January 2023 for the first column; the clause pays from 2027.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The overtime tables of Art. 31 by sub-sector (PDF pp. 87-90).

    - Art. 31: day, weekday night and holiday overtime of the eleven further sub-sector tables, operai and impiegati columns, read in the PDF text layer: work_rules.time_supplements.overtime_bands; the first table's bands now name their four sub-sectors.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The comporto of a fixed-term worker, Art. 47 prima nota a verbale (PDF p. 111).

    - Art. 47 prima nota a verbale: the comporto of a fixed-term worker is at most 4 months, read again in the PDF text layer: work_rules.sickness_rules.cumulation.fixed_term_comporto_days 120. The bands and windows of the rule are unchanged.

??? note "Controllo 2026-11-02: claude-opus-5-5"
    **Ambito:** The premiums on ordinary hours of the Art. 31 tables (PDF pp. 87-92) and their base (p. 85).

    - Art. 31 tables: rows of rest-day, holiday, night outside shifts, night shift (the 2009 rates of the notes) and Sunday with compensatory rest, by sub-sector and category: supplement_bands ALIM_* (SupplementBand.subsectors and categories).
    - Art. 31 base (p. 85): retribuzione mensile di fatto over 173 (minimo, contingenza, scatti, superminimo, aumento individuale): hourly_base_provenance verified, the other allowances excluded, individual elements included. The overtime bands now use the same base.

??? note "Controllo 2026-11-02: claude-opus-5-5"
    **Ambito:** The 'Lavoro notturno festivo' rows of the Art. 31 tables (PDF pp. 87-92).

    - Art. 31: the notturno festivo rows of carni group, vini-liquori, acque minerali, conserve vegetali and avicoli (HolidayWorkKind.NIGHT_HOLIDAY).

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** Artt. 74 bis-quinquies (PDF pp. 155-158) and Allegato 38 (p. 424) of the CCNL of 1 March 2024, text layer.

    - The four contributions and the EDR of art. 74 bis were not modelled: employer cost, and the net pay with the EDR, were short.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Art. 21 of the 2024 text (PDF p. 50), text layer.

    - Added work_rules.apprentice_sickness_rules: normal pay up to six months a year.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Art. 31 terza nota a verbale of the 2024 text (PDF p. 86), text layer.

    - Added supplement band ALIM_TURNO_DIURNO_ZOOTECNICI (5% on the day shifts).

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Art. 74 quinquies and its prima dichiarazione comune of the 2024 text (PDF p. 158), text layer.

    - Added health fund bilateralita_aspettativa_sindacale (EUR 1.50, 2.00 from 2025) in the bilateralita group.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Art. 21 B and C of the 2024 text (PDF pp. 56 and 58; the table read on the page image).

    - Added dual_apprenticeship: five first-level tracks by course and one third-level track.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer.

    - Added work_rules.insured_absence.maternity.
    - Added work_rules.insured_absence.injury.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image.

    - The injury rule had no top-up of the INAIL indemnity; added: {"integration_rate": "1", "net_basis": true}

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** FASA coverage of art. 74 quater (PDF p. 157), text layer.

    - FASA was permanent-only; the text covers fixed terms of at least nine months in the calendar year: permanent_only false, minimum_fixed_term_months 9, fixed_term_months_in_year.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** Sugar-industry supplementary rule 25 (physical PDF p. 230), once-only award and outstanding eligibility facts.

    - The sugar rule pays one normal monthly salary to clerical employees or 200 normal hourly wages to manual workers after 25 uninterrupted years in the same company or group. Early death/incapacity, direct transfers and group continuity require facts not available in the run.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** FASA Regolamento 2024 art. 9 and the beneficiary notices 2026 and 2027, against the research of a separate model session.

    - The family member fee is paid by the worker to FASA by MAV only, not through the payslip: the fasa_family_members limitation had no payroll effect and becomes an info note.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Sugar-industry punto 25 (gratifica venticinquennale, PDF p. 230) and punto 14 (hourly normal pay over 174, PDF p. 212), read in the cited file by sha256.

    - The 200 hours of the operai were valued over the general divisor 173: punto 14 sets 174.
    - Applied: the ratei of 8 and 7 hours a whole year on death or permanent incapacity before 25 years.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Art. 74 quater (FASA, PDF p. 157): the worker share and the opt-in from 1 June 2029, read in the cited file by sha256.

    - Applied: the EUR 2 worker share from 1 June 2029 and the end of the enrolment, employer share included, of a worker who does not opt in.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed.

    - The note named the engine limitation dual_apprenticeship_contributions, resolved: it now states the INPS contributions the engine applies to first- and third-level apprentices (INPS circ. 108/2018 par. 3.4).
    - The overtime note said the night, shift and Sunday rows were not modelled; they are supplement_bands of the same sub-sector tables.

??? note "Controllo 2026-12-13: gpt-6-sol"
    **Ambito:** Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked.

    - R1 — MISMATCH: missing resignation/intermedi and beer/poultry-specific notice. R2 — MATCH: eight campaign amounts; employer agreement can override. R3 — MATCH: eight omission amounts commence January 2027, not 2026. R4 — MISMATCH: 65 generic overtime bands omit special night-holiday and turnist overtime. R5 — MISMATCH: four calendar months and contract-end cap are not simply 120 days. R6 — MISMATCH: basic rates/base match, but non-cumulation and special extra-work rule not explicit. R7 — MATCH: eight night-holiday ordinary-hour rates match. R8 — MISMATCH: six months per year is not invariably 180 calendar-year days. R9 — MATCH: 5%, restricted to two day shifts on continuous alternating three-shift schedule. R10 — MATCH: reduced €1.50 plus €0.50 = €2.00 in 2026. R11 — MATCH: dual work/training rates and phases; eligibility-level assumptions not source-verifiable. R12 — MATCH: FASA nine-month fixed-term threshold and €16 employer/month in 2026. R13 — MATCH: sugar 25 years, one month/200 hours and 7/8-hour ratei; historical transfer conditional. R14 — MISMATCH: 2026 nondependent partners may enroll; 2027 notice UNVERIFIABLE. R15 — MATCH for present amounts; sugar transfer note omits signing-date restriction, and historical wording-change claim UNVERIFIABLE.
    - Corrected: the notice of a resigning impiegato (half the dismissal term), of the intermedi and of the birra e malto and avicoli tables (art. 72); the night overtime on a holiday of every table, the greater of its rows absorbing the lesser (art. 31); the turnisti rows of the birra (impiegati 100%) and of the distillatori (60%); the FASA family note. Kept as engine conventions: the 30-day month of the 4-month fixed-term and 6-month apprentice sickness limits; the turnisti rows lower than the night overtime, which the greater premium absorbs; the extra 50% for unavoidable slaughter hours (fourth note), a caller-rated overtime.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The holidays paid on a Sunday: Art. 34 - Giorni festivi - Festività infrasettimanali e nazionali; Art. 30 - Orario di lavoro, PDF p. 77, 94.

    - Art. 34 point d) lists the 'giorno del Santo Patrono della località ove ha sede l’unità produttiva' and pays 'una delle giornate festive sopra indicate' on a Sunday a 26th; the local associations may replace a patron on a Sunday with another day by January.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 51 bis on the page images of the text of 2024 (p. 119), of the text of 31 July 2020 (p. 100) and of the signed agreement of 1 March 2024 (p. 40).

    - The review of 1 November 2026 read the start of 1 January 2027 for the whole table and left December 2023 to December 2026 without the element. The text of 2020 pays 50.37 (1S) to 21.90 (6) from 1 January 2023, the column 'fino al 31/12/2026' of 2024 prints them again, and the signed agreement of 2024 ties the date of 2027 to the new amounts only: they are now paid.
    - The element has no effect on the other institutes: absence_relevant and indemnity_relevant are now false. The clause does not name the absences, and the other reading is declared.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The first tranche runs from 1 December 2023, before the signature: the minimo before the renewal is the column of 30 November 2023. The rise of the IAR (p. 118), paid in the extra months and the TFR, is not part of the measured increment.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** How long the maternity top-up lasts: Art. 46 - Tutela delle lavoratrici madri, p. 107.

    - The clause says five months and the file counted 150 days: the top-up ended up to three days early.
    - The page of the clause is PDF p. 107: the file gave the printed one, 106.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The pay an unpaid absence divides, apart from the base of the overtime premiums.

    - Art. 51 lettera A b) (p. 117) divides "la retribuzione mensile" by 173, made of the table and of the accessory elements (pp. 116-117, page images). The quota of an absence took the base of the overtime premiums of art. 31, which has neither the EDR nor the allowance of the quadri. Both are now in; the IAR, the element of art. 51 bis and the premio di campagna stay out.
    - Level 3 with increments, one day in March 2026: 103.30 before, 103.77 now. Quadro 1S: 165.26 before, 170.36 now.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `OL1` | Olio e margarina, livello 1 (parametro 217) | € 2,674.68 | 2027-01-01 |
| `OL2` | Olio e margarina, livello 2 (parametro 202) | € 2,490.42 | 2027-01-01 |
| `OL3` | Olio e margarina, livello 3 (parametro 182) | € 2,243.12 | 2027-01-01 |
| `OL4` | Olio e margarina, livello 4 (parametro 161) | € 1,981.34 | 2027-01-01 |
| `OL5` | Olio e margarina, livello 5 (parametro 147) | € 1,811.90 | 2027-01-01 |
| `OL6` | Olio e margarina, livello 6 (parametro 136) | € 1,673.87 | 2027-01-01 |
| `OL7` | Olio e margarina, livello 7 (parametro 124) | € 1,527.76 | 2027-01-01 |
| `OL8` | Olio e margarina, livello 8 (parametro 117) | € 1,442.16 | 2027-01-01 |
| `OL9` | Olio e margarina, livello 9 (parametro 110) | € 1,355.76 | 2027-01-01 |
| `OL10` | Olio e margarina, livello 10 (parametro 100) | € 1,231.73 | 2027-01-01 |
| `1S` | 1S level — senior managers and executives (under L. 190/1985 for workers classified as Quadri) | € 2,836.32 | 2027-01-01 |
| `1` | 1st level — managers with significant managerial and directional responsibilities | € 2,466.34 | 2027-01-01 |
| `2` | 2nd level — intermediate managers and workers with coordination responsibilities | € 2,034.77 | 2027-01-01 |
| `3A` | 3A level — specialist workers with significant operational responsibilities | € 1,788.12 | 2027-01-01 |
| `3` | 3rd level — specialist workers with operational autonomy | € 1,603.17 | 2027-01-01 |
| `4` | 4th level — qualified workers with specific tasks and limited responsibilities | € 1,479.82 | 2027-01-01 |
| `5` | 5th level — qualified workers with simple executive tasks | € 1,356.52 | 2027-01-01 |
| `6` | 6th level — entry-level workers, simple operations | € 1,233.20 | 2027-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.flai.it/wp-content/uploads/2018/11/CCNL-Industria-Alimentare-2023-2027.pdf | altro | 2024-03-01 | [↗](https://www.flai.it/wp-content/uploads/2018/11/CCNL-Industria-Alimentare-2023-2027.pdf) |

??? note "Note di copertura"
    SALARY MODEL: split, as the CCNL of 1 March 2024 (FLAI-CGIL text). Minimo tabellare (T.E.M.) by level and tranche, Art. 51 lett. A (1/12/2023, 1/9/2024, 1/1/2025, 1/1/2026, 1/1/2027); ex contingenza frozen at 1 November 1991 and EDR EUR 10.33 for 13 months (Art. 52); I.A.R. of Art. 51 lett. D, which bears only on the tredicesima, the quattordicesima and the TFR, as separate allowances.
    
    IAR tranche September 2027: EUR 11 on parameter 137, reparametrised; the per-level amounts are the column 'Nuovo I.A.R. dal 1/09/2027' printed in Art. 51 lett. D (from 73.73 at level 6 to 169.57 at level 1S).
    
    CONTINGENCY ALLOWANCE: the amounts frozen at 1 November 1991 of Art. 52: 1S=545.72, 1=538.70, 2=530.51, 3A=525.83, 3=522.32, 4=519.99, 5=517.65, 6=515.31. The I and II category of the viaggiatori o piazzisti are levels 2 and 3, with the roles sales_representative or travelling_salesperson.
    
    FUNCTION ALLOWANCE 1S: EUR 100 a month for the Quadri (Art. 23, L. 190/1985), modelled as an allowance with role 'quadro' (Employment.roles=quadro) (review of 2026-10-30).
    
    APPRENTICESHIP under_classification (Art. 21 A, CCNL 1 March 2024): two levels below in the first period, one below in the second, the destination in the third, with the periods of the Durata table: levels 3, 3A, 2 at 10/12/14 months, level 4 at 6/14/16, level 1 at 10/10/16; level 5 at 24 months, at the destination from the second period (month 6), the first period at level 6 being the reading of 'two levels below' kept. Level 6 and 1S are not destinations. First-level and alta formazione apprenticeships are not modelled.
    
    ADDITIONAL MONTHS: 14, the tredicesima paid at Christmas and the quattordicesima (Art. 54).
    
    SICKNESS (Art. 47): the 100% and 50% bands of the net normal pay and the comporto of 186 days in 17 months (up to 5 years) and 365 days in 24 months (over 5) are counted over the sickness of every episode in the window. Modelled: the apprentice's 'retribuzione normale, per un massimo di sei mesi per ogni anno' (Art. 21, PDF p. 50), 100% of the gross pay for 180 days a calendar year; the comporto of a fixed-term worker 'limitata al periodo massimo di 4 mesi' (prima nota a verbale, PDF p. 111), 120 days. Already right without a model: the fixed-term integration stops with the INPS indemnity (the days past the D.L. 463/1983 limit are unpaid), and the 90 more days of comporto of a disabled worker (L. 68/99) carry 'non decorrerà retribuzione né si avrà decorrenza di anzianità', which is what a day past the comporto already pays. The net pay is computed by grossing up the INPS indemnity by the worker's INPS rate, as for the Commercio file.
    
    FIRST- AND THIRD-LEVEL APPRENTICES (Art. 21 B-C, PDF pp. 56-58): modelled in dual_apprenticeship (school hours unpaid, 20% of T.E.M. and I.A.R. for the training at the employer, the table percentages at the conventional level 3A for the first level, one or two levels below the destination for the third). The INPS contributions of these apprentices are those of D.Lgs. 81/2015 artt. 43 and 45: a third-level apprentice pays those of the professionalising one, a first-level one the employer rate of INPS circ. 108/2018 par. 3.4 (5%, or the 1.5% and 3% of a firm with up to nine employees in the first two years), without NASpI, the 0.30% and the dismissal contribution. The first school year of qualifica and diploma, which the table leaves out, is refused.
    
    HEALTH AND BILATERAL FUNDS (artt. 74 bis-quinquies, pp. 155-158): FASA EUR 12 (16 from 2025) for the permanent workers and the fixed terms of at least nine months in the calendar year, Cassa maternità EUR 3.50 (4.50), Cassa rischio vita EUR 30 a year and bilateralità EUR 2 (2.50) a month are modelled, with the EDR of EUR 20 of an employer outside the bilateralità, owed to each worker (art. 74 bis), so also to a fixed term of fewer than nine months, whom no fund covers, and the reduced bilateralità of EUR 1.50 (2.00 from 2025) of a company with better union-leave terms (fund bilateralita_aspettativa_sindacale). From 1 June 2029 the worker's optional EUR 2 a month to FASA, without which the enrolment and the company contribution end (art. 74 quater), is modelled: Employment.fund_opt_ins.
    
    FASA FAMILY MEMBERS (art. 74 quater): each fiscally dependent family member may be enrolled in FASA with EUR 2 a month from 1 January 2022, 'modalità attuative ... demandate al Cda del Fondo'. The FASA Regolamento 2024 (art. 9, p. 5) puts it 'a carico del lavoratore, per ciascun soggetto da iscrivere', and the notice of 2026 opens it to the spouse or cohabitant not fiscally dependent too (the children must be dependent) and collects EUR 24 a year per member 'con bollettino MAV ... Non sono ammessi altri metodi di versamento', the MAV 'intestato al lavoratore Iscritto' (https://www.fondofasa.it/wp-content/uploads/2024/05/REGOLAMENTO-2024.pdf sha256 a3a3d6186f46fc72f13ab282bf6ec9641ec756b40ca1fb395068c1c9f37118fa; https://www.fondofasa.it/wp-content/uploads/2025/11/INFORMATIVA-2026-DEFINITIVA.pdf sha256 1762a7112fb0b886d57122982da64a171e12df7a4508ae692f4e9cf95b1c0ea1, p. 2-3): the worker pays the fund directly, outside the payslip, so no payroll amount follows.
    
    OVERTIME (Art. 31): the overtime rates above 40 hours (day, weekday night, holiday) of each sub-sector table, by EmployerProfile.subsector (carni, dolciari, alimenti_zootecnici, lattiero_caseari, vini_liquori, bevande_gassate, acque_minerali, distillatori, birra_malto, conserve_vegetali, alimentari_varie, risiera, molitoria_pastificazione, conserve_ittiche, avicoli) and category (the operai column, the impiegati column for impiegati and quadri). The non-overtime rows (night not in shifts, shifts, Sunday with compensatory rest) are the supplement_bands of the same tables; the intermedi and the involucri of p. 287 are not modelled: the caller states those rates.
    
    ORDINARY HOURS PREMIUMS (Art. 31): the Saturday or sixth-day work of birra e malto (50%) and avicoli (65%) is paid on HolidayWorkEvent of kind saturday_sixth_day; the 5% of the two day shifts of the alimenti zootecnici on three continuous alternating shifts (terza nota a verbale, p. 86) on ShiftWorkEvent of kind day.
    
    Sugar-industry supplementary rule 25 (PDF p. 230): the once-only award at 25 uninterrupted years, one normal month for the impiegati and 200 normal hours over 174 (punto 14, PDF p. 212) for the operai, and the ratei of 7 and 8 hours a whole year when the employment ends before by death or permanent incapacity (EmploymentPeriod.permanent_incapacity), are modelled for the sugar branch. The uninterrupted company or group service, with the conventional seniority of a direct sugar-sector transfer the dichiarazione aggiuntiva extends to the award, is EmploymentPeriod.uninterrupted_service_started_on.
    
    OIL AND MARGARINE (sub-sector olio_margarina): the ten categories are the levels OL1 to OL10 from 1 September 2024, with their own steps, divisor 175, notice, overtime and apprenticeship. The quattordicesima is 35% in a firm of up to 10 employees, 50% from 11 to 40 and whole above, by EmployerProfile.headcount, with a notice: the clause counts the permanent staff on 1 January. The role oil_industry is refused without the sub-sector, and the higher duties without the role. Not modelled: the 46% of the continuous night shift, the sum of shift and Sunday or holiday premiums, the 30% over 2024 hours a year, and the annual leave and hour reductions of the sector. The operatori di vendita of the sector (levels OL4 and OL6) take the sickness of the sales protocol, which the oil rules do not replace, and the notice of the oil table; the 6.5% for their cash handling is not loaded.
    
    SUGAR (sub-sector saccarifero, with the role sugar_industry for the higher duties; the role is refused without the sub-sector, and the higher duties without the role): the fixed production premium, divisor 174, premiums, leave, notice of the operai and sickness of the clerks are modelled. The quattordicesima is 226 hours of normal pay (minimo, merit, steps and contingenza), the fixed premium and the IAR one month; the top-up of an absence an insurer pays counts it as one month. Not modelled: the 80% for a call from home, the 10% of the night guards, the 20% of flexible hours and the extra hours of three-shift workers.
    
    SENIORITY: five biennial increments (Art. 53); the per-level amounts of the table 'Importi singolo scatto dal 1/8/1998' are consolidated and not recalculated, in force for the whole ruleset. Apprentices accrue none; on confirmation half the apprenticeship counts (Art. 21).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/alimentari-federalimentare.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/alimentari-federalimentare.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: [4_2026](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/reference_case/alimentari-federalimentare_4_2026.json).
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/alimentari-federalimentare.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/alimentari-federalimentare.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/alimentari-federalimentare/example.py"
```
