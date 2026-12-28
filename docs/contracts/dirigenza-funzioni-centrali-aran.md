# CCNL Area Dirigenza Funzioni Centrali 2022-2024 — ARAN

| | |
|---|---|
| **CNEL code** | `S025` |
| **Sector** | Pubblica Amministrazione |
| **Family** | `dirigenza-pubblica` |
| **Tax sector** | `pubblica-amministrazione` |
| **Last renewal** | 2025-10-28 |
| **Workers** | 6,169 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 7 of 107 |

[← Contracts index](index.md)

??? note "Signatories"
    - ARAN
    - CISL FP
    - ANMI ASSOMED SIVEMP FPM
    - CIDA FC
    - FLEPAR
    - UIL PA
    - UNADIS
    - DIRSTAT FIALP UNSA

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ✅ |
| **Limits of this contract** | termination_notice |

0 documented simplification(s) and 1 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 6 verified / 16 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-10-28 |
| **Last review** | 2026-12-28 |
| **Latest salary tranche** | 2024-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | ai (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-28 | gpt-6-sol (ai) | corrected |

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - position_variable_and_result_pay: The existing POSIZIONE_FISSA allowances pay both fasce from 2024-01-01 (first €3276.78/month, second €1116.55/month, with 13 months). Employment.individual_elements plus compensation/individual/rules.py pays a caller-stated recurring variable-position amount; BonusEvent(kind="bon

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text.

    - Art. 71 c. 3 (PDF p. 71): 15% day, 30% 'nei giorni festivi o in orario notturno', 50% 'in orario notturno festivo'. The 30% band applied only to night_holiday and the 50% band to night_holiday past a weekly threshold of 8, so plain night and holiday overtime had no band and night holiday overtime with weekly_hours_before took 50% or 30% by the hours of the week. Now OT_NOTTURNO_O_FESTIVO (night, holiday) 30% and OT_NOTTURNO_FESTIVO (night_holiday) 50% with no threshold, as dirigenza-sanitaria-area-sanita-aran.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** The validity of the night-holiday overtime band against art. 71 c. 3.

    - Art. 71 c. 3 (PDF p. 71) sets 15%, 30% and 50% in one comma of the CCNL of 9 March 2020; OT_NOTTURNO_FESTIVO started on 2022-01-01 while the other two bands start on 2020-03-09: now 2020-03-09. The CCNL 2019-2021 and 2022-2024 have no overtime article replacing it.
    - Earlier text not checked: art. 71 covers the managers of art. 56 (without a structure), and no predecessor text of that section was found among the downloaded sources; the Area I Ministeri collection of 2017 is another lineage and has no overtime rates. No period before 2020-03-09 is stored.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** Who art. 71 covers, against capability_basis, the coverage notes and the hourly base of the overtime bands.

    - Art. 71 (PDF pp. 70-71) sits in Titolo V Capo I, 'Disposizioni per i dirigenti sanitari del Ministero della Salute e dell'Agenzia Italiana del Farmaco' (art. 55, PDF p. 61), and c. 1 reserves overtime to 'i soli dirigenti di cui all'art. 56' (without an incarico di struttura complessa); arts. 72 and 73 (shifts, rest day, weekday holiday) and the Fondo of art. 68 that pays them are of the same Capo. The levels of this bundle are the dirigenti of prima and seconda fascia (arts. 23 and 26 of the CCNL 2022-2024), to whom the Capo does not apply.
    - capability_basis overtime, night_work, holiday_work and shift_work: none_by_law (D.Lgs. 165/2001 art. 24 c. 3) holds for the stored levels and is kept; the transformation said 'the CCNL of the area sets none', which art. 71-73 contradict: reworded to name the Capo and the population it covers.
    - The coverage note said the engine assumes every dirigente is without a struttura complessa and owed overtime: wrong for prima and seconda fascia. Rewritten in English with the scope of art. 71.
    - Art. 71 c. 4 divides the stipendio tabellare plus the rateo of the tredicesima by 156; the bundle divisor 165 (38 hours) belongs to the stored levels and is not changed. The stipendio tabellare of the dirigenti sanitari (art. 66 c. 3, PDF p. 67: 45.260,77 euro a year) and its later increments are not stored, so the hourly base stays unverified and the caller states the hourly rate of a dirigente sanitario. Storing that level (with hourly_base_yearly_payments 13 and divisor 156, as Sanita art. 47 c. 7) is left to a later change.

??? note "Review 2026-12-10: ai"
    **Scope:** Art. 55-56, 66, 71 and subsequent signed Area FC pay increases: healthcare-only overtime bands and base salary.

    - Art. 71 c. 1 restricts paid overtime to healthcare managers without a complex-structure appointment under art. 56, not the general first and second managerial fasce. Its c. 4 divides monthly tabellare plus the thirteenth accrual by 156. Art. 66 c. 3 sets 45,260.77 yearly for 13 months; art. 39 of 2019-21 and art. 34 of 2022-24 increase the same base to 47,015.77 and 50,005.77.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The advance of the 2025-2027 renewal: the RGS table of 2025, L. 207/2024 art. 1 c. 128 on Normattiva and the clause of the CCNL that keeps it.

    - The advance of the 2025-2027 renewal, 0.6% of the tabellare from April 2025 and 1% from July 2025, was not in the file.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Leaves the administration pays itself: CCNL Area Funzioni Centrali 2019-2021, 16 novembre 2023, Art. 15 c. 2 (congedi dei genitori); CCNL Area Funzioni Centrali 2019-2021, 16 novembre 2023, Art. 15 c. 2 (congedi dei genitori); CCNL Area Funzioni Centrali 2019-2021, 16 novembre 2023, Art. 15 c. 3 (congedi dei genitori); CCNL Area Funzioni Centrali 2019-2021, 16 novembre 2023, Art. 15 c. 4 (congedi dei genitori); CCNL Area Funzioni Centrali 2019-2021, 16 novembre 2023, Congedi per le donne vittime di violenza, c. 3; L. 5 febbraio 1992 n. 104, art. 33 (Normattiva, testo vigente al 24/12/2026), Art. 33 c. 3 L. 104/1992.

    - The leaves had the INPS indemnity of the private sector, free of contributions, in place of the pay of the administration; the sickness of a child was deducted.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: CCNL Area Funzioni Centrali, triennio 2016-2018 (9 marzo 2020), Art. 18 cc. 2 and 4 (assenze retribuite); L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

??? note "Review 2026-12-28: gpt-6-sol"
    **Scope:** The quoted festive rates against the overtime bands of a Sunday worked with the weekly rest on another day.

    - The festive band also covers a Sunday worked with the weekly rest on another day. On a base of 30.00 euro an hour: 4.50 more by day, 6.00 at night.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `PRIMA_FASCIA` | Dirigenti di prima fascia (dirigenti generali): ministeri, agenzie | € 4,908.30 | 2024-01-01 |
| `SECONDA_FASCIA` | Dirigenti di seconda fascia (non generali): ministeri, agenzie fiscali, INPS, INAIL | € 3,846.60 | 2024-01-01 |
| `DIRIGENTE_SANITARIO` | Healthcare managers of the Ministry of Health and AIFA without a complex-structure appointment (arts. 55-56) | € 3,846.60 | 2024-01-01 |

## Seniority increments

**Cadence:** every 1 months

**Maximum:** 0 increments

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Testo ufficiale CCNL Area Funzioni Centrali 2022-2024. Art. 23: stipendio tabellare dirigenti I fascia = 63.807,87€/anno da 1/1/2024 (prev. 60.102,87€). Art. 26: stipendio tabellare dirigenti II fascia = 50.005,77€/anno da 1/1/2024 (prev. 47.015,77€, CCNL 16/11/2023). Firma 28/10/2025 — firmatari: CISL FP, ANMI ASSOMED SIVEMP FPM, CIDA FC, FLEPAR, UIL PA, UNADIS, DIRSTAT FIALP UNSA. FP CGIL non ha firmato. | altro | 2025-10-28 | [↗](https://trasparenza.lavoro.gov.it/archiviofile/minlavoro/2025_10_28_CCNL_A_FC_2022-2024_Pubblicazione-1%20vigente.pdf) |

??? note "Coverage notes"
    Nessuno scatto automatico di anzianità per i dirigenti. maximum_count=0.
    
    Layer 2 implemented. Part-time: the engine scales the pay by Employment.weekly_hours over full_time_weekly_hours. Fixed-term: PA is excluded from NASpI addizionale (lavoratori delle pubbliche amministrazioni in statutory exclusion list per INPS guidance); fixed_term_additional_rate=0.000 in knowledge/sector/2026/pubblica-amministrazione.json. Apprenticeship: no ARAN CCNL defines percentage or under-classification tracks; narrow high-qualification form under D.Lgs. 81/2015 Art. 47 exists for research profiles but is not operationalized in any examined CCNL (review of 2026-10-30).
    
    CNEL S025 inferito dalla struttura coerente dei codici ARAN: S005=comparto FC (confermato da sessione precedente), S025=area dirigenza FC, S105=comparto FL (confermato), S205=comparto Sanità (confermato), S225=area dirigenza Sanità (confermato). Il pattern S*05/S*25 (comparto/area) è consistente per tutti i comparti verificati.
    
    Hourly divisor 165 = 38h/settimana × 52/12 = 164.67 ≈ 165 (CCNL FC 2022-2024 / CCNL 09/03/2020 Art. per l'orario settimanale della dirigenza PA). L'orario dei dirigenti non è soggetto a controllo puntuale, ma 38h è il riferimento contrattuale standard per la PA.
    
    Valori mensili arrotondati: prima fascia 60.102,87/13 = 4.623,299 → 4.623,30€; dopo rinnovo 63.807,87/13 = 4.908,298 → 4.908,30€. Seconda fascia: 47.015,77/13 = 3.616,598 → 3.616,60€; dopo rinnovo 50.005,77/13 = 3.846,598 → 3.846,60€. Tutti derivano aritmeticamente dai valori annui certificati nel testo CCNL.
    
    OVERTIME SCOPE. Art. 71 c. 1 of the CCNL of 9 March 2020 reserves overtime to 'i soli dirigenti di cui all'art. 56', the dirigenti sanitari of the Ministero della Salute and AIFA without an incarico di struttura complessa (Titolo V Capo I, art. 55). The bands OT_DIURNO, OT_NOTTURNO_O_FESTIVO and OT_NOTTURNO_FESTIVO hold its rates (15%, 30%, 50%); art. 71 c. 4 values the hour at the stipendio tabellare plus the rateo of the tredicesima divided by 156, not by the hourly divisor 165 of this bundle. The levels of this bundle are the dirigenti of prima and seconda fascia, who are owed no overtime (D.Lgs. 165/2001 art. 24 c. 3, capability_basis); the dirigenti sanitari and their stipendio tabellare (art. 66: 45.260,77 euro a year for 13 months from the month after the signing) are not stored, so the bands derive no hourly rate: for a dirigente sanitario the caller states the hourly rate of art. 71 c. 4.
    
    Malattia: 100% mesi 1-9, 90% mesi 10-12, 50% mesi 13-18, comporto max 18 mesi (540 gg) — Art. 19 CCNL FC 09/03/2020. Modellato con SicknessTier; il tasso si applica giorno per giorno secondo il mese di malattia (mesi di 30 giorni), anche nei periodi di paga a cavallo di soglia (review of 2026-10-30).
    
    PENSION FUND. Perseo Sirio (1% + 1% of the retribuzione utile ai fini del TFR). Enrolment is a fact: the silenzio-assenso of the hires from 2 January 2019 (accordo ARAN 16/09/2021) is not inferred, nor the three months a fixed term needs to enrol. The TFR conferred stays a notional INPS accrual.
    
    Stipendio tabellare da testo ufficiale CCNL 28/10/2025 (Ministero del Lavoro, Art. 23 e Art. 26).
    
    Prima fascia — Art. 23 comma 1: previgente 60.102,87€/anno (CCNL 16/11/2023); incremento +285€/mese × 13 = +3.705€/anno; nuovo valore 63.807,87€/anno = 4.908,30€/mese per 13 mensilità.
    
    Seconda fascia — Art. 26 comma 1: previgente 47.015,77€/anno (CCNL 16/11/2023); incremento +230€/mese × 13 = +2.990€/anno; nuovo valore 50.005,77€/anno = 3.846,60€/mese per 13 mensilità.
    
    Firma 28/10/2025. FP CGIL non ha firmato (indicato come 'non firmato' nel frontespizio). CGIL confederale non ha firmato.
    

## Raw data

The contract file this page is generated from: [`agreement/dirigenza-funzioni-centrali-aran.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/dirigenza-funzioni-centrali-aran.json).

## Usage example

```python
--8<-- "docs/examples/agreement/dirigenza-funzioni-centrali-aran/example.py"
```
