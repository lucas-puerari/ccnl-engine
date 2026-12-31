# Registro tecnico: CCNL per i dipendenti da agenti immobiliari professionali e mandatari a titolo oneroso

| | |
|---|---|
| **Codice CNEL** | `H0B1` |
| **Settore** | agenzie immobiliari |
| **Famiglia** | `servizi-immobiliari` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2025-05-19 |
| **Lavoratori** | 3.795 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 23 su 102 |

[← Scheda del contratto](../agenti-immobiliari-fiaip.md)

??? note "Firmatari"
    - FIAIP — Federazione Italiana Agenti Immobiliari Professionali
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTUCS-UIL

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
| **Provenienza delle regole** | 45 verified / 2 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-05-19 |
| **Ultimo controllo** | 2026-12-25 |
| **Ultimo aumento noto** | 2027-05-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | gpt-6-sol (ai) | flagged |

??? note "Controllo 2026-10-17: claude-opus-5-5"
    **Ambito:** The paga base nazionale conglobata of the seven levels against the signed ipotesi of 19 May 2025 and the final text of the CCNL 2025 (Ebnaip).

    - Tabelle retributive of the signed ipotesi (p. 7, scan checked on the page image): the 28 minimi from 1/5/2025 to 1/5/2027 match the file and move from assumed to verified. The final text of the CCNL (Ebnaip copy, art. 162-163, PDF pp. 96-97) prints the same base at April 2025, increments and final amounts.
    - The ruleset names the signed ipotesi published by FIAIP, the employer signatory: source_type contracting_party instead of estimated.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The indennità di funzione of the quadri, Art. 162 note (*) (p. 97).

    - Art. 162 note (*) (p. 97): 250.00 a month for 12 months to the quadri responsible for operational or local units: levels[Q].fixed_allowances[IND_FUNZIONE], role responsabile_unita, months_per_year 12.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The una tantum of Art. 163 (pp. 97-98).

    - Art. 163 (pp. 97-98): two installments of the table (Q 149.47 ... IV 100.00 ... VI 87.28) from 1 September 2025 and 1 May 2026, full for a hire before 1 January 2024, by the months worked to 1 May 2025 for a hire from 1 January 2024: parameters.una_tantum[UT_2025].

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The notice clause (Art. 176 (table); art. 177 (indemnity); art. 178 (TFR); art. 181 (resignations), p. 102-104).

    - Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Apprentice seniority: the CCNL Agenti immobiliari 2025 (apprenticeship and seniority articles).

    - The apprentice is classified one level below with 'lo stesso trattamento normativo'; 'Per l'anzianità di servizio maturata presso lo stesso datore di lavoro, il personale ha diritto a dieci scatti triennali': the increments of the level the apprentice is paid at.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - quadri_function_allowance: The agreement's Q fixed_allowances already contains IND_FUNZIONE at EUR 250.00/month from 2025-05-01, restricted to role responsabile_unita and months_per_year=12. compensation/element/rules.py gates on the worker's roles; element/types.py excludes 12-month allowances from extra-

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** EBNAIP contributions of art. 11 of the 2025 text, read on the text layer (analysis by a separate model session).

    - Added the QSC (1.60% employer, 0.30% worker of the monthly pay on 14 months; 2.40% E.A.R. to the worker when the employer does not pay, on 14 months, in the TFR) and the employer's flat quota of 12 EUR on twelve months.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Art. 15 of the CCNL FIAIP 2025 (PDF p. 26, text layer).

    - Fon.Te.: employer 1.55% and worker 0.55% of the TFR base, the 0.05 quota associativa included (the old note added it on top); TFR 50% or 100% at the worker's choice; una tantum 15.50 EUR at enrolment.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** Art. 163, una tantum table and hire-date clause, PDF pp. 97-98.

    - Verified both installments for all seven levels against the final PDF, including the 1 January 2024 full-payment cutoff and proportional payment for later hires through 1 May 2025. Removed an obsolete exclusion note.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Artt. 40 and 55, apprentice pay steps and the specialist track, PDF pp. 41 and 46.

    - Read both pages on the page image: Art. 55 gives 24 months from level V to level III; Art. 40 gives two levels below for the first half and one below for the second to the apprentices of the CCNL, with no exception for Art. 55. Added the 24-month track and closed the specialist_apprenticeship_track limitation.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Artt. 105, 122, 125, 160 and 161 of the CCNL 2025 (ferie, permits, deadline, quotas).

    - The file had no leave rules: added the ferie, the 32 + 56 hours of permits with their whole-month accrual, the December/June deadline and the termination quotas.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 110 Riposo settimanale - Festivita; Art. 112 Festivita civile soppressa cadente di domenica (holiday on a Sunday).

    - The file had no clause for a holiday falling on a Sunday, so its further daily quota was not paid: added the clause with the holidays the text lists and 4 November.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Artt. 106, 109 and 161 of the CCNL 2025.

    - The file had no overtime band, so overtime events had no CCNL premium: added the four bands of Art. 109 and the flexibility permits of Art. 106.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Artt. 107 and 113 of the CCNL 2025.

    - Added the holiday and rest-day premiums of Art. 113.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256.

    - Applied: work_rules.parental_hourly.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: none.night_work, none.shift_work.
    - Left out: travel: kind bands applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The trasferta clause of the research proposal, its quote found in the cited file by sha256.

    - Applied the trasferta rule.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The readings of the una tantum of art. 163, the daily quota of art. 160 and the scatti of art. 157 of the official edition of the CCNL of 19 May 2025.

    - Una tantum readings: the months of service from art. 163 and art. 152 (p. 93, a fraction of at least 15 days is a month); the part time from art. 64 (p. 61); the covered months, January 2024 to April 2025, as arrears from art. 193 (p. 107) with art. 158 and art. 178 keeping it out of the retribuzione and the TFR base. The una tantum leaves the engine limitation una_tantum_readings.
    - The signed ipotesi of 19 May 2025 published by FIAIP (p. 8, scan) prints other eligibility dates for the una tantum (hire before 1 January 2025; pro rata from 1 January 2023 to 1 September 2025); the official edition of the signatory unions prints 1 January 2024 and 1 May 2025, consistent with the end of the previous contract on 30 April 2025 (art. 193). The file keeps the official edition.
    - Absence: art. 160 (p. 96) sets the daily quota at the monthly pay over 26 for deductions and payments: work_rules.absence_rules by_26.
    - Seniority: art. 157 (p. 95) verified: ten scatti every 36 months, the per-level amounts unchanged; the apprentice is paid the amounts of the level of art. 40 (p. 41).

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Ordinary INPS-recognised sickness, arts. 136-137, PDF pp. 84-85.

    - The 180-day calendar-year limit and the 100%, 85%, 100% net target bands were checked with pdftotext against the signed edition. Employer top-up depends on the INPS indemnity being recognised.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The hiring windows of the una tantum in the definitive CCNL text and in the signed ipotesi of 19 May 2025.

    - The definitive text (art. 163, p. 98) pays the whole una tantum to a hire before 1 January 2024 and a share by months to a hire from 1 January 2024 to 1 May 2025. The signed ipotesi (art. 13, p. 8) says a hire before 1 January 2025 takes the whole amount and a hire from 1 January 2023 to 1 September 2025 a share: the two windows overlap for 2023 and 2024, so the ipotesi cannot be applied as written. The bundle keeps the definitive text, which is internally consistent and is the text the bilateral body publishes as the CCNL.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Fon.Te. enrolment fee: art. 15 of the 2025 CCNL (p. 26) against the fund's operating instructions of 28 November 2025 (p. 11).

    - The enrolment fee of art. 15, 11.88 EUR of the employer and 3.62 of the worker, was recorded as not modelled: it is now charged in the month of joining.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Arts. 177 and 178 (PDF p. 103): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause names both ratei. The amount does not change.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Art. 177 names the ratei of the 13th and the 14th for the employer and for the worker alike; art. 178 keeps the indemnity out of the TFR.
    - Open: art. 177 sends to art. 160, the daily quota, for a pay that art. 158 defines.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The month served in part of the ferie and of the permits: Art. 152, PDF p. 93, and the clause of the permits, PDF p. 71 (page images).

    - Art. 152 counts as a whole month a fraction of 15 days or more 'a tutti gli effetti contrattuali': the file left it open or asked for a month served whole.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Art. 71, Ferie (tempo parziale), PDF page 62: the pay of the ferie of a part-time worker whose hours have changed.

    - The ferie matured at one working time and taken or paid at another took the pay in force. They now take the hours of the months they matured in.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** How the ferie of a part-time worker are paid when the hours have changed, on the text of the clause alone, without the data nor our reading.

    - MATCH: the pay follows the ordinary hours of the period the leave accrued in, not those of the day it is taken; ten days accrued at 20 hours and taken at 30 of 40 are paid at 20.
    - The text sets no limit to the current year and does not speak of permits nor of the indemnity at the end.
    - AMBIGUOUS in the text: whether a worker who was, or is now, at full time is covered. The file keeps the reading that pays more in both cases, declared in the rule.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The months the quattordicesima accrues over, Art. 169 - Quattordicesima mensilità, p. 100 (text layer).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** Blind reading of the clause by a separate model on the text layer of p. 100 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.
    - A second reading it gives: 'suddetta data' may be the 30 June of the pay instead of the 1 July of the payment, and the twelve months are July to June on both.
    - Not settled by the page: whether the 15 days of March count, so 3/12 or 4/12; the file counts them, on the rule of the fractions (p. 99), which it was not shown.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** The 13th, the 14th and the paid permits in the periods without pay: arts. 105, 152, 168 and 169 (text of 19 May 2025, PDF pp. 71, 93 and 99-100).

    - April 2026 without pay, level IV: 13th and 14th from 1,782.68 to 1,634.12; fifteen days paid keep the twelfth.
    - The same month gives no permit in place of 2.67 and 4.67 hours; a month of optional parental leave too.

??? note "Controllo 2026-12-25: gpt-6-sol"
    **Ambito:** Arts. 105, 152, 168 and 169 (text of 19 May 2025, PDF pp. 71, 93 and 99-100), on the text of the pages, without this file nor its answers.

    - Confirmed: eleven twelfths of the 13th and of the 14th for a month without pay and for a leave from the 1st to the 16th of April, nothing lost for a leave to the 15th nor for a day; the words decide, not a choice of the parties. The same for the permits: eleven months, twelve and eleven.
    - Confirmed: a month of optional parental leave, and a leave from the 1st to the 16th, mature no permit.
    - OPEN: the compulsory maternity is not named; the file keeps its month.
    - OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay.
    - OPEN: the reader sees a second measure for the 13th and the 14th, less supported where a rule on the month is written: a share of the days, 1,150 of 1,200 for a leave from the 1st to the 15th of April and 1,196.67 for a day. The file counts by month, as the clauses of these texts on the fractions of the month say.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q` | Quadri — lavoratori con funzioni direttive e responsabilità di unità operative o locali (legge 190/85) | € 2,799.14 | 2027-05-01 |
| `I` | 1° livello — lavoratori con elevata professionalità e autonomia tecnica e gestionale | € 2,583.51 | 2027-05-01 |
| `II` | 2° livello — lavoratori con funzioni di coordinamento e autonomia operativa di rilievo | € 2,317.37 | 2027-05-01 |
| `III` | 3° livello — lavoratori con mansioni qualificate che richiedono specifica preparazione professionale | € 2,069.63 | 2027-05-01 |
| `IV` | 4° livello — lavoratori con mansioni esecutive richiedenti preparazione specifica o pratica acquisita | € 1,872.68 | 2027-05-01 |
| `V` | 5° livello — lavoratori con mansioni esecutive semplici o di supporto operativo | € 1,750.97 | 2027-05-01 |
| `VI` | 6° livello — lavoratori con mansioni elementari o di ausilio generale | € 1,623.19 | 2027-05-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: CatA and CatB (Art. 164) not modelled as levels. These are special mixed-salary categories for agencies with ≤15 employees where workers receive commission income, modelled at 90% of level II and III respectively with mandatory commission minimum and 2% guarantee. Conditional on employer size and pay structure; not standard classification levels.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.ebnaip.it/ | altro | 2025-05-19 | [↗](https://www.ebnaip.it/) |

??? note "Note di copertura"
    The art. 137 ordinary sickness targets assume INPS recognition. The contract denies employer sickness indemnities when INPS refuses payment and does not restore an INPS reduction; the existing sickness schema does not encode this conditional exception. Do not apply ordinary employer top-ups to denied or reduced INPS benefits without separate review.
    
    Salary model: CONGLOBATED. Art. 158 explicitly lists the composition: paga base nazionale conglobata comprising paga base + contingenza ex art. 98 CCNL 11/6/97 + EDR accordo interconfederale 21/07/92 + elemento economico di 2° livello ex art. 95 CCNL 11/6/97. Art. 162 title: 'Paga base nazionale conglobata'. Modelled as base_salary (TimeSeries per level) with fixed_allowances: [] for all levels.
    
    CatA/CatB cross-verification: Art. 164 defines CatA = 90% of level II and CatB = 90% of level III for agencies ≤15 employees with commission-based pay. Cross-check at 01/05/2025: 0.9×2156.50=1940.85 (CatA matches), 0.9×1925.95=1733.355≈1733.36 (CatB matches). This independently confirms all four tranche values for levels II and III.
    
    hourly_divisor: 168 — confirmed from Art. 161 explicit text ('La quota oraria della retribuzione, si ottiene dividendo l'importo mensile per 168'). Also consistent with Art. 67 (hourly divisor = 168) and Art. 103 (standard weekly hours = 40).
    
    additional_months: 14 — Art. 168 (tredicesima, December) and Art. 169 (quattordicesima, 1 July) both explicit in CCNL. Art. 7 ter also references tredicesima and quattordicesima as separate institutes.
    
    Seniority: 10 scatti triennali (cadence_months=36, maximum_count=10). Amounts from Art. 157 CCNL: Q=33.05, I=30.99, II=28.41, III=25.31, IV=23.24, V=22.21, VI=21.17 EUR.
    
    Tranche arithmetic verification: Art. 163 prints four tables. Q: 2500.20+104.63=2604.83, +59.79=2664.62, +59.79=2724.41, +74.73=2799.14. Level IV: 1672.68+70.00=1742.68, +40.00=1782.68, +40.00=1822.68, +50.00=1872.68. Both reconcile exactly. Tabelle retributive values treated as authoritative.
    
    Apprenticeship: apprendistato professionalizzante, under-classification model (Art. 40, 46, 48 CCNL 19/05/2025). Q and I excluded per Art. 46. Levels II-V eligible, all 36 months per Art. 48. Art. 40: first half 2 levels below, second half 1 level below. Special rule for dest=V: 1 level below throughout (Art. 40 'Per l'apprendistato al 5° livello l'inquadramento è di 1 livello inferiore per tutto il periodo formativo'). Source: signed CCNL 19/05/2025, Art. 40, 46, 48.
    
    tax_sector: terziario. Signatories include FILCAMS-CGIL, FISASCAT-CISL and UILTUCS-UIL — the three national federations that represent the commerce/services sector and sign terziario contracts. 2026-terziario.json exists; no new TaxSector needed.
    
    first valid_from is 2025-05-01 (decorrenza del rinnovo per le tabelle retributive). agreement_date 2025-05-19 is the signature date; these differ per precedent (IC91: agreement_date 2023-02-28, first tranche 2021-01-01). April 2025 table from Art. 162 is the previgente table — not modelled as a period.
    
    SPECIALIST APPRENTICESHIP (Art. 55, PDF p. 46): the apprendistato professionalizzante 'specialistico' for the mediazione immobiliare duties 'ha durata pari a 2 (due) anni con assunzione al 5° livello iniziale e conclusione al 3° livello'. Art. 40 (p. 41) sets the pay of every apprentice at '2 livelli inferiori [...] per la prima metà' and '1 livello inferiore [...] per la seconda metà': track III-mediazione-specialistico-24m pays V for months 0-11 and IV for months 12-23. Art. 55 states no middle level of its own; Art. 40 does not exempt it and its first half matches the hiring level V. The caller selects the track (Apprentice.track): a level III apprentice now needs it, between the 36-month Art. 48 track and this one. Eligibility (duties that require the CCIAA exam) is the caller's.
    
    Source provenance: values extracted from signed CCNL 19/05/2025 PDF distributed by FIAIP/EBNAIP. The direct PDF download URL was not recorded; the homepage https://www.ebnaip.it/ was used as the source anchor. All values verified page-by-page against the original document.
    
    Art. 15 (p. 26): Fon.Te., employer 1.55% and worker minimum 0.55% of the TFR base, the 0.05 quota associativa included in each (parameters.employer_funds FONTE); the TFR share, 50% or 100%, is the worker's choice. The una tantum of 15.50 EUR at enrolment is not paid by the engine.
    
    LEAVE (CCNL 2025, EBNAIP): ferie 26 working days on a week counted as six (Art. 122, p. 79), twelfths per month of service at termination (Art. 125); 56 hours of reduction and 32 of ex festività a year on both the 5- and 6-day week, a twelfth per whole month of service (Art. 105, pp. 70-71); not taken within the year paid with the December pay or, by agreement, taken by 30 June and the rest paid with the June pay (EmployerProfile.permit_carryover); daily quota 1/26 and hourly 1/168 (Artt. 160-161, p. 96), used for the leave left at termination.
    
    HOLIDAY ON A SUNDAY (Art. 110 Riposo settimanale - Festivita; Art. 112 Festivita civile soppressa cadente di domenica, p. 73-74): a listed holiday falling on a Sunday pays a further daily quota (1/26 of the monthly pay); 4 November, celebrated on the first Sunday of November, takes the same treatment.
    
    OVERTIME (Art. 109, pp. 72-73): on the hourly quota of the normal pay (1/168, Art. 161), 15% over the weekly hours, 30% on holidays, 30% at night (22-6), 50% at night on holidays. FLEXIBILITY (Art. 106, pp. 71-72): a week over 40 hours in a programme earns 45 minutes of permit up to 44 hours and 70 up to 48 (FlexibilityWeekEvent, EmployerProfile.flexibility_programme_month); the hours not taken are paid with the 15% premium in the sixth month after the programme year.
    
    ORDINARY PREMIUMS (Art. 113, p. 74): holiday work paid as holiday overtime (30%, Art. 109); rest-day work the premium alone, read as the 30% of holiday overtime. Ordinary night work is left to the single workplace (Art. 107): no CCNL premium.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/agenti-immobiliari-fiaip.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/agenti-immobiliari-fiaip.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/agenti-immobiliari-fiaip.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/agenti-immobiliari-fiaip.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/agenti-immobiliari-fiaip/example.py"
```
