# Registro tecnico: CCNL Comparto Funzioni Locali 2022-2024 e 2025-2027 — ARAN

| | |
|---|---|
| **Codice CNEL** | `S105` |
| **Settore** | Pubblica Amministrazione |
| **Famiglia** | `pubblico-impiego` |
| **Settore fiscale** | `pubblica-amministrazione` |
| **Ultimo rinnovo** | 2026-10-28 |
| **Lavoratori** | 382.820 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 161 su 170 |

[← Scheda del contratto](../funzioni-locali-aran.md)

??? note "Firmatari"
    - ARAN
    - FP CGIL
    - CISL FP
    - UIL FPL
    - CSA RAL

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
| **Provenienza delle regole** | 19 verified / 41 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-10-28 |
| **Ultimo controllo** | 2026-12-28 |
| **Ultimo aumento noto** | 2027-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-09-18 | maintainer (human) | confirmed |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-10-17 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-12-13 | gpt-6-sol (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-28 | gpt-6-sol (ai) | corrected |

??? note "Controllo 2026-09-18: maintainer"
    **Ambito:** Whole file. The values checked were not recorded.

    - The review recorded no list of the documents it read.

??? note "Controllo 2026-10-12: claude-opus-5-5"
    **Ambito:** Salary tables, additional months, hourly and daily divisors, overtime, leave, sickness and seniority, against the CCNL of 16 November 2022 and of 23 February 2026.

    - Salary amounts confirmed (annual table over 12).
    - The first period started on 2022-11-16, the signing date; the new classification of Tabella G applies from 1 April 2023 (art. 13 c. 1).
    - Overtime is in art. 32 c. 5 of the CCNL 16.11.2022, not in the CCNL 2022-2024.
    - Sickness: comporto of 18 months with 9 months at 100%, 3 at 90% and 6 at 50% (art. 36), not 270 days at 100%.
    - Leave: 26 days for the first three years of a first public employment (art. 28 cc. 4-5).
    - The 2025-2027 renewal is an ipotesi of 21 July 2026, not in force.

??? note "Controllo 2026-10-17: claude-opus-5-5"
    **Ambito:** Periodic review due 2026-12-31: the tabellare of 2024 and of the conglobamento of 2026 against Tabella B of the CCNL of 23 February 2026, and the status of the 2025-2027 renewal.

    - Tabella B (p. 83): the eight annual amounts of the four areas, from 1 January 2024 and from the conglobamento, over 12 give the monthly amounts of the file (for example 24.941,67 / 12 = 2.078,47). Match.
    - The 2025-2027 renewal is still an ipotesi of 21 July 2026 under the checks of art. 47 D.Lgs. 165/2001 on 2026-10-17; the limitation renewal_2025_2027_missing stays open with the status recorded. The next review is moved to 2027-01-31 to model it once signed.
    - No verified reference case is added: it needs a provider output (a payslip or an official example) whose request the engine can state; the two Funzioni Locali payslips replayed pay individual elements (posizione, ad personam, IVC) that no request input states, so only their base salary is compared.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The notice clause (Art. 39, commi 1–4 e 9, p. 55–56).

    - Notice bands by level, category and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** CCNL Funzioni locali 2025-2027 of 28 October 2026: artt. 35, 36, 36-bis and Tabelle A-C (pp. 47-48, 55-56, text layer).

    - Three tabellare tranches (each the 23 February 2026 tabellare plus the Tabella A increment, equal to Tabella B over 12) and the indennità di comparto from 1 July 2027 (Tabella C).

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:night], bands[1:holiday], bands[2:night_holiday], bands[3:rest_day], bands[4:day_shift], bands[5:night_shift], bands[6:night_holiday_shift], travel.
    - Left out: bands[7:holiday]: work/role/rate not applicable (turnista).

??? note "Controllo 2026-12-13: gpt-6-sol"
    **Ambito:** Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked: CCNL Funzioni locali 2025-2027 of 28 October 2026: artt. 35, 36, 36-bis and Tabelle A-C (pp. 47-48, 55-56, text layer).

    - R1 `levels.base_salary`: **MATCH** — 12 reviewed monthly amounts across four levels, PDF pp. 48, 55, art. 35 and Tabelle A–B (art. 36 effects confirmed on p. 48). R1 `levels.fixed_allowances`: **MATCH** — four reviewed July 2027 amounts, plus four 2026 starting amounts checked for context, PDF pp. 49, 56, art. 36-bis and Tabella C.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 39 cc. 4, 7 and 9 (PDF p. 56): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause names the rateo of the 13th. The amount does not change.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Confirmed: art. 39 c. 9 names 'il rateo della tredicesima mensilità maturato'.
    - Not verifiable on this text: the monthly pay of art. 74 of the CCNL of 2022 and the TFR items the clause sends to. Silent on the indemnity in the TFR base: out of it, as the file has it by default.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Leaves the administration pays itself: CCNL Comparto Funzioni Locali 2025-2027, 28 ottobre 2026, Art. 29 c. 2 (congedi dei genitori); CCNL Comparto Funzioni Locali 2025-2027, 28 ottobre 2026, Art. 29 c. 2 (congedi dei genitori); CCNL Comparto Funzioni Locali 2025-2027, 28 ottobre 2026, Art. 29 c. 3 (congedi dei genitori); CCNL Comparto Funzioni Locali 2025-2027, 28 ottobre 2026, Art. 29 c. 4 (congedi dei genitori); CCNL Comparto Funzioni Locali 2019-2021, 16 novembre 2022, Art. 43 c. 3 (congedi per le donne vittime di violenza); L. 5 febbraio 1992 n. 104, art. 33 (Normattiva, testo vigente al 24/12/2026), Art. 33 c. 3 L. 104/1992.

    - The leaves had the INPS indemnity of the private sector, free of contributions, in place of the pay of the administration; the sickness of a child was deducted.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The pay an unpaid absence divides, apart from that of a strike: CCNL 16.11.2022 arts. 74 and 83.

    - An unpaid day left the indennità di comparto to the worker: 0.87 to 1.40 a day in 2026.
    - An absence of some hours asked the caller for its amount.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The first day the six hours of parental leave count for one day.

    - The clause started in 2026, with the last renewal; the agreement of 2022 had it already, and the runs in between used the half day of the law.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: CCNL Comparto Funzioni Locali 2022-2024, 23 febbraio 2026, Art. 31 cc. 2 and 4 (permessi retribuiti); L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** Whether the hours of an unpaid absence on one date stop at the day, and the hours of a strike: the articles on the hour, the day and the strike shorter than the day.

    - The hours of one date had no limit: 7 hours and 12 minutes took off 94.69 where the day is 78.91. They stop at the day, our reading.
    - The strike shorter than the day keeps the price of each hour, as its clause says.

??? note "Controllo 2026-12-28: gpt-6-sol"
    **Ambito:** The quoted festive rates against the overtime bands of a Sunday worked with the weekly rest on another day.

    - The festive band also covers a Sunday worked with the weekly rest on another day. On a base of 14.025355 euro an hour: about 2.10 more by day, 2.81 at night.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `FUNZIONARI_EQ` | Funzionari ed Elevata Qualificazione (ex Area D) | € 2,231.36 | 2027-01-01 |
| `ISTRUTTORI` | Istruttori (ex Area C) | € 2,055.86 | 2027-01-01 |
| `OPERATORI_ESPERTI` | Operatori Esperti (ex Area B) | € 1,828.80 | 2027-01-01 |
| `OPERATORI` | Operatori (ex Area A) | € 1,755.04 | 2027-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "funzioni-locali-aran/renewal_2025_2027_missing · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    RENEWAL 2025-2027 (CCNL signed 28 October 2026, art. 35 and Tabelle A-B, art. 36-bis and Tabella C, pp. 47-48, 55-56): the tabellare from 1 January 2025, 2026 and 2027 and the general indennità di comparto from 1 July 2027 are modelled. For Art. 43 bodies the allocation decree is a prerequisite (Art. 36-bis(3), p. 49: 'costituisce presupposto per l’applicazione del presente articolo'). The engine applies the general table and cannot check that decree; before it applies, use the prior residual rate for those bodies. Every month from January 2025 is computed on the new tables, so a run of those months holds the increase already. Arrears are a caller event (ArrearsEvent) only for a month really paid on the old table, and net of the anticipation paid in it (art. 35 c. 3, p. 48: 'devono intendersi comprensivi dell’anticipazione'). Istruttore, one month of 2026 paid 1,928.23 with 17.83 of anticipation: 2,019.63 - 1,946.06 = 73.57. For 2024 take off the payment of December 2023 too (2022-2024 art. 56 c. 3, p. 79).

    **Ambito registrato:** si applica `base_salary`; dal 2025-01-01.

    **Nota di chiusura:** Resolved: the definitive CCNL 2025-2027, read on 2026-11-07.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| CCNL Comparto Funzioni Locali triennio 2022-2024, firmato 23 febbraio 2026. Art. 56 (incrementi stipendi tabellari), Art. 60 (parziale conglobamento indennità di comparto), Tabella A (incrementi mensili per 13 mensilità), Tabella B (retribuzione tabellare annua per 12 mensilità + 13^). Orario settimanale 36h, divisore orario 156 da Art. 74 CCNL 16.11.2022. FP CGIL non firmatario. | altro | 2026-02-23 | [↗](https://www.aranagenzia.it/wp-content/uploads/2026/02/CCNL-Comparto-2022-2024-23-02-26.pdf) |
| SIMPLIFICATION: conferma codice CNEL S105 per CCNL Comparto Funzioni Locali (fonte secondaria lavoro-economia.it). | altro | — | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=396) |
| CCNL comparto Funzioni locali 2025-2027, sottoscritto il 28 ottobre 2026 | amministrazione | 2026-10-28 | [↗](https://www.aranagenzia.it/wp-content/uploads/2026/10/CCNL-comparto-FL-25-27-_-firmato-2.pdf) |

??? note "Note di copertura"
    Layer 2 implemented. Part-time: engine scales by part_time_pct. Fixed-term: PA is excluded from NASpI addizionale (lavoratori delle pubbliche amministrazioni in statutory exclusion list per INPS guidance); fixed_term_additional_rate=0.000 in tax file. Apprenticeship: no ARAN CCNL defines percentage or under-classification tracks; narrow high-qualification form under D.Lgs. 81/2015 Art. 47 exists for research profiles but is not operationalized in any examined CCNL.
    
    Seniority via differenziali stipendiali (Art. 14 and Art. 78 CCNL 16.11.2022): selective procedure, not automatic — maximum_count=0.
    
    CNEL code S105 confirmed via multiple secondary sources: kitech.it lists 'CCNL Comparto Funzioni Locali [Cnel: S105]', lavoro-economia.it concurs. Not stated in official ARAN PDF; CNEL archive not separately queried.
    
    PENSION FUND. Perseo Sirio (1% + 1% of the retribuzione utile ai fini del TFR). Enrolment is a fact: the silenzio-assenso of the hires from 2 January 2019 (accordo ARAN 16/09/2021) is not inferred, nor the three months a fixed term needs to enrol. The TFR conferred stays a notional INPS accrual.
    
    PENSION FUND. The contractual adherence to Perseo Sirio of art. 98 CCNL 16/11/2022 (polizia locale) is funded by the fines of art. 208 D.Lgs. 285/1992, not by the payroll: it is not modelled.
    
    INDENNITÀ DI COMPARTO: fixed monthly amount per area, paid for 12 months (Tabella C CCNL 23.2.2026): column 1 until 31.12.2025, column 4 from 1.1.2026, after the partial conglobamento of columns 2 and 3 in the tabellare (art. 60).
    
    Use the employer's restored classification and economic position as employment inputs. Do not copy previous RIA or other prior personal allowances into the new employment; classification approval is an employer fact.
    
    CCNL 2022-2024 Art. 47(1), PDF p. 63: Submit the local daily rate (maximum EUR 15) times actual qualifying police service days. For local hourly fractions, submit the approved fraction already valued.
    
    CCNL 2022-2024 Art. 59(3-bis), PDF p. 83: Post the revised award from its local effective date, using at least EUR 2 per eligible day. Do not date a local revision from the fund table.
    
    CCNL 2022-2024 Art. 59(2)(c), PDF p. 82: Post only the approved work-condition award for actual qualifying exposure; days without the exposure add nothing.
    
    CCNL 2019-2021 Art. 84-bis(1), PDF p. 105: Use the approved work-condition rate up to EUR 15 per eligible day, not EUR 15 on every scheduled day.
    
    CCNL 2022-2024 Art. 59(2)(e), PDF p. 82: Pay the instalment from the formal responsibility award and its approved schedule; do not treat the pooled fund as pay.
    
    CCNL 2019-2021 Art. 84(1), PDF p. 103: Use the approved amount within EUR 3,000 a year for formally assigned responsibility without an EQ appointment.
    
    CCNL 2019-2021 Art. 84(1), PDF p. 104: Use the approved upper-area award within EUR 4,000 a year; area membership is not itself an EQ appointment.
    
    CCNL 2019-2021 Art. 97(2), PDF p. 116: Pay one twelfth of the approved Istruttore police function award, no more than EUR 3,000 a year and without a responsibility award for the same worker.
    
    CCNL 2019-2021 Art. 97(2), PDF p. 116: Pay one twelfth of the graded upper-area police award, up to EUR 4,000 annually, only where the worker has no EQ appointment.
    
    CCNL 2019-2021 Art. 51(2), PDF p. 63: Record the approved unpaid doctorate interval without importing outside scholarship pay. Declare the exceptional retained pay separately if applicable.
    
    CCNL 2019-2021 Art. 47(7), PDF p. 59: Split the authorised absence at the accepted interruption and submit sickness or service injury for the affected dates, without overlapping unpaid hours.
    
    Deduct only short-leave hours which the employer certifies remain unrecovered at the contractual deadline.
    
    CODES OF THE INDIVIDUAL ELEMENTS. State differenziale, differenziale_coordinamento, assegno_personale_non_riassorbibile (art. 29 c. 4 CCNL 22.1.2004) and assegno_personale_riassorbibile (art. 15 c. 3 CCNL 16.11.2022): they enter the hour of overtime and of ordinary night, holiday and rest day work (CCNL 16.11.2022 art. 74 c. 2 lett. b), pp. 94-95). ria, posizione_eq, posizione_eq_ente_utilizzatore, maggiorazione_posizione_eq and assegno_personale_continuativo (any other continuing personal allowance that is not absorbed) enter the shift supplements and a short strike with them (lett. c)). A suspension for a criminal case halves the tabellare and the two differentials. An element with another code enters none of them.
    
    SALARY TABLES: 1.4.2023-31.12.2023 CCNL 16.11.2022 Tabella G (new classification in force from 1.4.2023); from 1.1.2024 and 1.1.2026 CCNL 23.2.2026 Tabella B. Monthly = annual / 12. The anticipation increments of 2022-2023 and the old categories before 1.4.2023 are not modelled.
    
    Salary tables from CCNL Comparto Funzioni Locali 2022-2024 (ARAN, 23.02.2026). Art. 56 Tabella A (monthly increments per 13 months) and Tabella B (annual amounts per 12 months + 13th). Monthly values = Tabella B / 12.
    
    Tranche 3 (2026-01-01) from parziale conglobamento indennità di comparto (Art. 60): Tabella B col.2 / 12. ARAN announcement explicitly states 'decorrenza retroattiva al 1/1/2026'. DATE CORRECTED 2026-09-09: was incorrectly set to 2027-01-01 in initial extraction; confirmed as 2026-01-01 via ilccnl.it (values match exactly) and ARAN press release.
    
    Hourly divisor 156 from Art. 74 CCNL 16.11.2022 (36h/week standard working time for comparto Funzioni Locali).
    
    13 mensilità confirmed by Art. 56 comma 1 terzo alinea ('per tredici mensilità') and Tabella A header.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/funzioni-locali-aran.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/funzioni-locali-aran.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/funzioni-locali-aran.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/funzioni-locali-aran.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/funzioni-locali-aran/example.py"
```
