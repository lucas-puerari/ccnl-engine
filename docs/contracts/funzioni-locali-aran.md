# CCNL Comparto Funzioni Locali 2022-2024 — ARAN

| | |
|---|---|
| **CNEL code** | `S105` |
| **Sector** | Pubblica Amministrazione |
| **Family** | `pubblico-impiego` |
| **Tax sector** | `pubblica-amministrazione` |
| **Last renewal** | 2026-02-23 |
| **Workers** | 382,820 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 12 of 169 |

[← Contracts index](index.md)

??? note "Signatories"
    - ARAN
    - CISL FP
    - UIL FPL
    - CSA RAL

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ✅ |
| **Limits of this contract** | — |

1 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 22 verified / 21 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-02-23 |
| **Last review** | 2026-12-28 |
| **Latest salary tranche** | 2027-01-01 |

## Review history

| Date | Reviewer | Outcome |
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

??? note "Review 2026-09-18: maintainer"
    **Scope:** Whole file. The values checked were not recorded.

    - The review recorded no list of the documents it read.

??? note "Review 2026-10-12: claude-opus-5-5"
    **Scope:** Salary tables, additional months, hourly and daily divisors, overtime, leave, sickness and seniority, against the CCNL of 16 November 2022 and of 23 February 2026.

    - Salary amounts confirmed (annual table over 12).
    - The first period started on 2022-11-16, the signing date; the new classification of Tabella G applies from 1 April 2023 (art. 13 c. 1).
    - Overtime is in art. 32 c. 5 of the CCNL 16.11.2022, not in the CCNL 2022-2024.
    - Sickness: comporto of 18 months with 9 months at 100%, 3 at 90% and 6 at 50% (art. 36), not 270 days at 100%.
    - Leave: 26 days for the first three years of a first public employment (art. 28 cc. 4-5).
    - The 2025-2027 renewal is an ipotesi of 21 July 2026, not in force.

??? note "Review 2026-10-17: claude-opus-5-5"
    **Scope:** Periodic review due 2026-12-31: the tabellare of 2024 and of the conglobamento of 2026 against Tabella B of the CCNL of 23 February 2026, and the status of the 2025-2027 renewal.

    - Tabella B (p. 83): the eight annual amounts of the four areas, from 1 January 2024 and from the conglobamento, over 12 give the monthly amounts of the file (for example 24.941,67 / 12 = 2.078,47). Match.
    - The 2025-2027 renewal is still an ipotesi of 21 July 2026 under the checks of art. 47 D.Lgs. 165/2001 on 2026-10-17; the limitation renewal_2025_2027_missing stays open with the status recorded. The next review is moved to 2027-01-31 to model it once signed.
    - No verified reference case is added: it needs a provider output (a payslip or an official example) whose request the engine can state; the two Funzioni Locali payslips replayed pay individual elements (posizione, ad personam, IVC) that no request input states, so only their base salary is compared.

??? note "Review 2026-11-01: claude-opus-5-5"
    **Scope:** The notice clause (Art. 39, commi 1–4 e 9, p. 55–56).

    - Notice bands by level, category and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** CCNL Funzioni locali 2025-2027 of 28 October 2026: artt. 35, 36, 36-bis and Tabelle A-C (pp. 47-48, 55-56, text layer).

    - Three tabellare tranches (each the 23 February 2026 tabellare plus the Tabella A increment, equal to Tabella B over 12) and the indennità di comparto from 1 July 2027 (Tabella C).

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:night], bands[1:holiday], bands[2:night_holiday], bands[3:rest_day], bands[4:day_shift], bands[5:night_shift], bands[6:night_holiday_shift], travel.
    - Left out: bands[7:holiday]: work/role/rate not applicable (turnista).

??? note "Review 2026-12-13: gpt-6-sol"
    **Scope:** Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked: CCNL Funzioni locali 2025-2027 of 28 October 2026: artt. 35, 36, 36-bis and Tabelle A-C (pp. 47-48, 55-56, text layer).

    - R1 `levels.base_salary`: **MATCH** — 12 reviewed monthly amounts across four levels, PDF pp. 48, 55, art. 35 and Tabelle A–B (art. 36 effects confirmed on p. 48). R1 `levels.fixed_allowances`: **MATCH** — four reviewed July 2027 amounts, plus four 2026 starting amounts checked for context, PDF pp. 49, 56, art. 36-bis and Tabella C.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 39 cc. 4, 7 and 9 (PDF p. 56): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause names the rateo of the 13th. The amount does not change.

??? note "Review 2026-12-23: gpt-6-sol"
    **Scope:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Confirmed: art. 39 c. 9 names 'il rateo della tredicesima mensilità maturato'.
    - Not verifiable on this text: the monthly pay of art. 74 of the CCNL of 2022 and the TFR items the clause sends to. Silent on the indemnity in the TFR base: out of it, as the file has it by default.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Leaves the administration pays itself: CCNL Comparto Funzioni Locali 2025-2027, 28 ottobre 2026, Art. 29 c. 2 (congedi dei genitori); CCNL Comparto Funzioni Locali 2025-2027, 28 ottobre 2026, Art. 29 c. 2 (congedi dei genitori); CCNL Comparto Funzioni Locali 2025-2027, 28 ottobre 2026, Art. 29 c. 3 (congedi dei genitori); CCNL Comparto Funzioni Locali 2025-2027, 28 ottobre 2026, Art. 29 c. 4 (congedi dei genitori); CCNL Comparto Funzioni Locali 2019-2021, 16 novembre 2022, Art. 43 c. 3 (congedi per le donne vittime di violenza); L. 5 febbraio 1992 n. 104, art. 33 (Normattiva, testo vigente al 24/12/2026), Art. 33 c. 3 L. 104/1992.

    - The leaves had the INPS indemnity of the private sector, free of contributions, in place of the pay of the administration; the sickness of a child was deducted.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The pay an unpaid absence divides, apart from that of a strike: CCNL 16.11.2022 arts. 74 and 83.

    - An unpaid day left the indennità di comparto to the worker: 0.87 to 1.40 a day in 2026.
    - An absence of some hours asked the caller for its amount.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The first day the six hours of parental leave count for one day.

    - The clause started in 2026, with the last renewal; the agreement of 2022 had it already, and the runs in between used the half day of the law.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: CCNL Comparto Funzioni Locali 2022-2024, 23 febbraio 2026, Art. 31 cc. 2 and 4 (permessi retribuiti); L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

??? note "Review 2026-12-25: claude-opus-5-6"
    **Scope:** Whether the hours of an unpaid absence on one date stop at the day, and the hours of a strike: the articles on the hour, the day and the strike shorter than the day.

    - The hours of one date had no limit: 7 hours and 12 minutes took off 94.69 where the day is 78.91. They stop at the day, our reading.
    - The strike shorter than the day keeps the price of each hour, as its clause says.

??? note "Review 2026-12-28: gpt-6-sol"
    **Scope:** The quoted festive rates against the overtime bands of a Sunday worked with the weekly rest on another day.

    - The festive band also covers a Sunday worked with the weekly rest on another day. On a base of 14.025355 euro an hour: about 2.10 more by day, 2.81 at night.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `FUNZIONARI_EQ` | Funzionari ed Elevata Qualificazione (ex Area D) | € 2,231.36 | 2027-01-01 |
| `ISTRUTTORI` | Istruttori (ex Area C) | € 2,055.86 | 2027-01-01 |
| `OPERATORI_ESPERTI` | Operatori Esperti (ex Area B) | € 1,828.80 | 2027-01-01 |
| `OPERATORI` | Operatori (ex Area A) | € 1,755.04 | 2027-01-01 |

## Seniority increments

**Cadence:** every 1 months

**Maximum:** 0 increments

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "funzioni-locali-aran/renewal_2025_2027_missing · base_salary · impact unknown · resolved"
    RENEWAL 2025-2027 (CCNL signed 28 October 2026, art. 35 and Tabelle A-B, art. 36-bis and Tabella C, pp. 47-48, 55-56): the tabellare from 1 January 2025, 2026 and 2027 and the indennità di comparto from 1 July 2027 are modelled. Arrears for the months already paid are a caller event (ArrearsEvent).

    **Applies when:** `base_salary` applies; from 2025-01-01.

    **Remediation:** Resolved: the definitive CCNL 2025-2027, read on 2026-11-07.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL Comparto Funzioni Locali triennio 2022-2024, firmato 23 febbraio 2026. Art. 56 (incrementi stipendi tabellari), Art. 60 (parziale conglobamento indennità di comparto), Tabella A (incrementi mensili per 13 mensilità), Tabella B (retribuzione tabellare annua per 12 mensilità + 13^). Orario settimanale 36h, divisore orario 156 da Art. 74 CCNL 16.11.2022. FP CGIL non firmatario. | altro | 2026-02-23 | [↗](https://www.aranagenzia.it/wp-content/uploads/2026/02/CCNL-Comparto-2022-2024-23-02-26.pdf) |
| SIMPLIFICATION: conferma codice CNEL S105 per CCNL Comparto Funzioni Locali (fonte secondaria lavoro-economia.it). | altro | — | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=396) |
| CCNL comparto Funzioni locali 2025-2027, sottoscritto il 28 ottobre 2026 | amministrazione | 2026-10-28 | [↗](https://www.aranagenzia.it/wp-content/uploads/2026/10/CCNL-comparto-FL-25-27-_-firmato-2.pdf) |

??? note "Coverage notes"
    Layer 2 implemented. Part-time: engine scales by part_time_pct. Fixed-term: PA is excluded from NASpI addizionale (lavoratori delle pubbliche amministrazioni in statutory exclusion list per INPS guidance); fixed_term_additional_rate=0.000 in tax file. Apprenticeship: no ARAN CCNL defines percentage or under-classification tracks; narrow high-qualification form under D.Lgs. 81/2015 Art. 47 exists for research profiles but is not operationalized in any examined CCNL.
    
    Seniority via differenziali stipendiali (Art. 14 and Art. 78 CCNL 16.11.2022): selective procedure, not automatic — maximum_count=0.
    
    CNEL code S105 confirmed via multiple secondary sources: kitech.it lists 'CCNL Comparto Funzioni Locali [Cnel: S105]', lavoro-economia.it concurs. Not stated in official ARAN PDF; CNEL archive not separately queried.
    
    PENSION FUND. Perseo Sirio (1% + 1% of the retribuzione utile ai fini del TFR). Enrolment is a fact: the silenzio-assenso of the hires from 2 January 2019 (accordo ARAN 16/09/2021) is not inferred, nor the three months a fixed term needs to enrol. The TFR conferred stays a notional INPS accrual.
    
    PENSION FUND. The contractual adherence to Perseo Sirio of art. 98 CCNL 16/11/2022 (polizia locale) is funded by the fines of art. 208 D.Lgs. 285/1992, not by the payroll: it is not modelled.
    
    INDENNITÀ DI COMPARTO: fixed monthly amount per area, paid for 12 months (Tabella C CCNL 23.2.2026): column 1 until 31.12.2025, column 4 from 1.1.2026, after the partial conglobamento of columns 2 and 3 in the tabellare (art. 60).
    
    SALARY TABLES: 1.4.2023-31.12.2023 CCNL 16.11.2022 Tabella G (new classification in force from 1.4.2023); from 1.1.2024 and 1.1.2026 CCNL 23.2.2026 Tabella B. Monthly = annual / 12. The anticipation increments of 2022-2023 and the old categories before 1.4.2023 are not modelled.
    
    Salary tables from CCNL Comparto Funzioni Locali 2022-2024 (ARAN, 23.02.2026). Art. 56 Tabella A (monthly increments per 13 months) and Tabella B (annual amounts per 12 months + 13th). Monthly values = Tabella B / 12.
    
    Tranche 3 (2026-01-01) from parziale conglobamento indennità di comparto (Art. 60): Tabella B col.2 / 12. ARAN announcement explicitly states 'decorrenza retroattiva al 1/1/2026'. DATE CORRECTED 2026-09-09: was incorrectly set to 2027-01-01 in initial extraction; confirmed as 2026-01-01 via ilccnl.it (values match exactly) and ARAN press release.
    
    Hourly divisor 156 from Art. 74 CCNL 16.11.2022 (36h/week standard working time for comparto Funzioni Locali).
    
    13 mensilità confirmed by Art. 56 comma 1 terzo alinea ('per tredici mensilità') and Tabella A header.
    

## Raw data

The contract file this page is generated from: [`agreement/funzioni-locali-aran.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/funzioni-locali-aran.json).

## Usage example

```python
--8<-- "docs/examples/agreement/funzioni-locali-aran/example.py"
```
