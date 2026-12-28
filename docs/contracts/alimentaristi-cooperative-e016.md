# CCNL Alimentaristi Cooperative (Fedagripesca/Legacoop Agroalimentare/AGCI-Agrital)

| | |
|---|---|
| **CNEL code** | `E016` |
| **Sector** | industria alimentare — cooperative di produzione e lavoro |
| **Family** | `alimentare` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-05-14 |
| **Workers** | 15,290 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 9 of 163 |

[← Contracts index](index.md)

??? note "Signatories"
    - Fedagripesca-Confcooperative
    - Legacoop Agroalimentare
    - AGCI-Agrital
    - FLAI-CGIL
    - FAI-CISL
    - UILA-UIL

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

0 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 63 verified / 28 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-05-14 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | gpt-6-sol (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 47 - Tredicesima e quattordicesima mensilità (p. 52): "Nel caso di inizio o cessazione del rapporto durante il corso dell’anno il lavoratore non in prova avrà diritto a tanti dodicesimi dell’ammontare della tredicesima e della quattordicesima mensilità per quanti sono i mesi interi di servizio prestato. Le frazioni di mese non superiori a quindici giorni non saranno calcolate, mentre saranno calcolate come mese intero le frazioni superiori ai quindici giorni.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Review 2026-10-31: claude-opus-5-5"
    **Scope:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Art. 41 (pp. 45-47): comporto 6 months up to 5 years of seniority within the 17 months before, 12 months above within the 24 months before; 6 months of whole net pay and, above 5 years, 6 of half. The file kept 180 days of one illness: corrected to a cumulation with two seniority bands.

??? note "Review 2026-11-07: gpt-6-sol"
    **Scope:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 72 values read identically by both readings and equal to the file.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Art. 21 (V.P. classification), art. 23 (quadri) and the V.P. protocol of the TU 2019-2023, against the research of a separate model session and the 2024 renewal p. 49.

    - Added the indennità di funzione of the quadri, EUR 120 at 1A and EUR 90 at level 1, role 'quadro'.
    - V.P. are level 2 and 3 workers; the open note becomes the travelling_salesmen_protocol limitation.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Travel allowance: the clause located in the cited file by sha256.

    - Applied: travel delegated to second-level bargaining.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:night], bands[1:holiday], bands[2:rest_day], bands[3:sunday], bands[4:night_shift], bands[5:night_holiday], bands[6:day_shift].
    - Left out: travel: kind delegated applied by hand.
    - Left out: the day-shift band of 5%, of the alimenti zootecnici only (seconda nota a verbale), which the bundle has no sub-sector for.
    - Left out: the day-shift band of 5%, of the alimenti zootecnici only (seconda nota a verbale), which the bundle has no sub-sector for. Hours paid apart: holiday, rest day and night holiday ('oltre alla normale retribuzione' for work outside the schedule); ordinary night, night shift and Sunday with compensatory rest pay the premium only.
    - Overtime corrected on the table of art. 29 (PDF p. 41): by day 45% (was 40%), on a holiday beyond 8 hours 60% (was 50%), at night 50%; hourly base verified (p. 40: retribuzione mensile di fatto / 173).
    - Art. 47 (PDF p. 52): a tredicesima at Christmas and a quattordicesima in June: additional_months 14 verified.

??? note "Review 2026-12-02: claude-opus-5-5"
    **Scope:** Protocollo aggiuntivo V.P., art. 5 (14th) and art. 8 (diaria fissa), TU 2019-2023 PDF p. 63, located in the cited file by sha256.

    - Applied: the 14th of the V.P. on minimo, contingenza and scatti: the IAR is left out of it ('La 14ma mensilità del viaggiatore o piazzista sarà computata sul minimo tabellare, l'indennità di contingenza e sugli aumenti biennali di anzianità').
    - The diaria fissa is stated by the caller: half as pay ad ogni effetto, half as a travel allowance.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 56 of the CCNL 2019-2023 (PDF p. 55) with the classification (pp. 30-31), arts. 24 and 57 (pp. 34, 55); the renewal of 14 May 2024 (PDF pp. 53-57, OCR and page image of p. 56).

    - The earlier note gave the notice of the operai in working hours: those are the terms of the sugar industry alone (p. 90); art. 56 sets calendar days by level for everyone.
    - The renewal of 2024 does not print art. 56 among the articles it changes.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The holidays paid on a Sunday: Art. 32 - Giorni festivi - Festività infrasettimanali e nazionali, PDF p. 42.

    - Art. 32 point d) lists the Santo Patrono and pays 'una delle giornate festive sopra indicate' on a Sunday a 26th; the local organisations may replace a patron on a Sunday with another day by January.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 5 C on the page images of the signed agreement of 14 May 2024 (pp. 3-4) and of the text of 2 December 2020 (p. 8).

    - The element was missing: 50.37 (1A) to 21.90 (6) a month from 1 January 2023 and 75.55 to 32.85 from 1 January 2027, on 12 months, to the workers of a firm without the premio per obiettivi.
    - It has no effect on the other institutes: absence_relevant and indemnity_relevant are false. The clause does not name the absences, and the other reading is declared.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The first tranche runs from 1 December 2023, before the signature: the minimo before the renewal is the column of 30 November 2023. The rise of the IAR is not part of the measured increment.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1A` | Livello 1A | € 2,836.32 | 2027-01-01 |
| `1` | Livello 1 | € 2,466.34 | 2027-01-01 |
| `2` | Livello 2 | € 2,034.77 | 2027-01-01 |
| `3A` | Livello 3A | € 1,788.12 | 2027-01-01 |
| `3` | Livello 3 | € 1,603.17 | 2027-01-01 |
| `4` | Livello 4 | € 1,479.82 | 2027-01-01 |
| `5` | Livello 5 | € 1,356.52 | 2027-01-01 |
| `6` | Livello 6 | € 1,233.20 | 2027-01-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `6` | € 22.35 |
| `5` | € 24.59 |
| `4` | € 26.83 |
| `3` | € 29.06 |
| `3A` | € 32.42 |
| `2` | € 36.89 |
| `1` | € 44.71 |
| `1A` | € 51.42 |

## Apprenticeship

**professionalizzante_5** (type: `under_classification`)

Destination levels: `5`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | not applicable | 1 |
| 6 | end of track | not applicable | 0 |

**professionalizzante_4** (type: `under_classification`)

Destination levels: `4`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | not applicable | 2 |
| 6 | 20 | not applicable | 1 |
| 20 | end of track | not applicable | 0 |

**professionalizzante_3_2** (type: `under_classification`)

Destination levels: `3`, `3A`, `2`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 2 |
| 10 | 22 | not applicable | 1 |
| 22 | end of track | not applicable | 0 |

**professionalizzante_1** (type: `under_classification`)

Destination levels: `1`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 2 |
| 10 | 20 | not applicable | 1 |
| 20 | end of track | not applicable | 0 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Paga base confirmed for all 8 levels at all 5 tranches. Contingenza and EDR confirmed as frozen per standard interconfederal protocol. | tabella_retributiva | 2024-05-14 | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=E016) |

??? note "Coverage notes"
    CCNL E016 renewed 14/05/2024, valid 01/12/2023-30/11/2027. Signatories: Fedagripesca-Confcooperative, Legacoop Agroalimentare, AGCI-Agrital + FLAI-CGIL/FAI-CISL/UILA-UIL.
    
    SPLIT model: paga base (time-series, 5 tranches) + CONTINGENZA (frozen, 14 months) + EDR (EUR 10.33, all levels, 13 months) + IAR (Indennita Aggiuntiva dei Redditi, per-level, 14 months, 2 periods).
    
    8 core levels: 6 (lowest, order 1) to 1A (highest, order 8). Divisor 173, 14 months. Seniority: 24-month cadence, max 5 scatti biennali.
    
    IAR first period from 01/12/2023: 1A=151.11, 1=131.39, 2=108.40, 3A=95.26, 3=85.41, 4=78.84, 5=72.27, 6=65.70. Second period from 01/09/2027.
    
    INPS: uses 2026-industria.json (TaxSector.INDUSTRIA). Alimentaristi cooperative are classified as industria for INPS purposes.
    
    VIAGGIATORI O PIAZZISTI (art. 21; protocollo aggiuntivo, TU 2019-2023 pp. 123-127, PDF p. 63): levels 2 and 3 with their minimi, role viaggiatore_piazzista; the tredicesima holds the average of the commissions (art. 2), and so does the TFR base of a sickness, an injury or a maternity, paternity or gender-violence leave (art. 57, TU 2019-2023 p. 109, PDF p. 55: 'provvigioni, interessenze, target e incentivi di carattere non occasionale per VV.PP.', 'anche nei casi delle assenze dal lavoro previste dal 3° comma dell'art. 2120 C.C.'); the 14th is computed on the minimo, the contingenza and the scatti only (art. 5): the EDR is paid 13 times and the IAR is left out of it for the role (role_months_per_year); the cash-handling allowance is 6.50% of minimo and contingenza for 12 months (art. 6, role vp_maneggio_denaro). The diaria fissa (art. 8), whose amount the company sets, is 'ad ogni effetto per il 50 per cento parte integrante della retribuzione': the caller states that half as an IndividualElement (in the extra months and the TFR) and the other half as a TravelAllowanceEvent with its daily_amount and tfr_base 'none'.
    
    APPRENTICESHIP (Art. 24): only the 5°, 4°, 3°, 3°A, 2° and 1° livello are destinations of the apprendistato professionalizzante; the 6° and the 1°A are not.
    
    APPRENTICE SENIORITY (Art. 24 - Apprendistato professionalizzante, p. 34): no increment during the apprenticeship; a third of it counts for the increments when the employment continues, which the caller states in Employment.seniority.
    
    QUADRI (art. 23, TU 2019-2023 p. 33): quadri are found within levels 1A and 1, not by the level alone; the indennità di funzione of at least EUR 120 (1A) and EUR 90 (1) is paid with the role 'quadro', on every monthly payment and in the TFR.
    
    TERMINATION NOTICE, special cases not read: the sugar industry (Disposizioni specifiche, point 24, p. 90: impiegati in months, operai 48, 88 or 120 working hours; discontinuous workers, p. 77) and the travelling salespeople (art. 14, pp. 66-67).
    

## Raw data

The contract file this page is generated from: [`agreement/alimentaristi-cooperative-e016.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/alimentaristi-cooperative-e016.json).

## Usage example

```python
--8<-- "docs/examples/agreement/alimentaristi-cooperative-e016/example.py"
```
