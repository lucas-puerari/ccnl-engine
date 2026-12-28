# CCNL Area Dirigenza Funzioni Locali 2022-2024 — ARAN

| | |
|---|---|
| **CNEL code** | `S125` |
| **Sector** | Pubblica Amministrazione |
| **Family** | `dirigenza-pubblica` |
| **Tax sector** | `pubblica-amministrazione` |
| **Last renewal** | 2026-02-23 |
| **Workers** | 8,222 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 9 of 142 |

[← Contracts index](index.md)

??? note "Signatories"
    - ARAN
    - FEDIRETS
    - CISL FP
    - UIL FPL
    - UNSCP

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
| **Rule provenance** | 2 verified / 11 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-02-23 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2024-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-12-16: claude-opus-5-5"
    **Scope:** Art. 16 of the CCNL Area Funzioni Locali of 23 February 2026: notice of RAL and PTA dirigenti and of secretaries.

    - The notice was not modelled: the yearly 15-day increment is a finite ladder of nine bands (semester rounding, 4-month cap).
    - The RAL resignation quarter drops the fraction of a day, as the halves of the other CCNL do; the last band is 3 months, not 2 months 30 days.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The advance of the 2025-2027 renewal: the RGS table of 2025, L. 207/2024 art. 1 c. 128 on Normattiva and the clause of the CCNL that keeps it.

    - The advance of the 2025-2027 renewal, 0.6% of the tabellare from April 2025 and 1% from July 2025, was not in the file.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Leaves the administration pays itself: CCNL dell'Area Funzioni Locali, triennio 2022-2024, 23 febbraio 2026 (ARAN), Art. 12 c. 2 (congedi dei genitori); CCNL dell'Area Funzioni Locali, triennio 2022-2024, 23 febbraio 2026 (ARAN), Art. 12 c. 2 (congedi dei genitori); CCNL dell'Area Funzioni Locali, triennio 2022-2024, 23 febbraio 2026 (ARAN), Art. 12 c. 3 (congedi dei genitori); CCNL dell'Area Funzioni Locali, triennio 2022-2024, 23 febbraio 2026 (ARAN), Art. 12 c. 4 (congedi dei genitori); CCNL Area Funzioni Locali 2019-2021, 16 luglio 2024, Art. 18 c. 3 (congedi per donne vittime di violenza); L. 5 febbraio 1992 n. 104, art. 33 (Normattiva, testo vigente al 24/12/2026), Art. 33 c. 3 L. 104/1992.

    - The leaves had the INPS indemnity of the private sector, free of contributions, in place of the pay of the administration; the sickness of a child was deducted.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: CCNL Area Funzioni Locali 2019-2021, 16 luglio 2024, Art. 14 cc. 2 and 4 (assenze retribuite); L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `DIRIGENTE` | Dirigente enti locali (RAL, PTA, Segretari comunali fascia A e B) | € 3,846.60 | 2024-01-01 |
| `SEGRETARIO_C` | Segretari comunali e provinciali fascia C | € 3,077.28 | 2024-01-01 |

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
| Riepilogo CCNL Area Dirigenza Funzioni Locali 2022-2024. Conferma tabellare 50.005,77€/anno per dirigenti e segretari fascia A/B, incremento +230€/mese da 1/1/2024, signatari. | altro | 2026-02-23 | [↗](https://www.truenumbers.it/ccnl-dirigenti-enti-locali-aumenti-arretrati/) |
| Dettaglio incrementi: dirigenti RAL +491€/mese totale, segretari +400€, dirigenti PTA +377€ (comprensivi di tabellare + posizione). | altro | 2026-02-23 | [↗](https://www.logospa.it/contratto-dirigenza-funzioni-locali-2022-2024-tutte-le-novita-su-stipendi-e-normativa/) |
| SIMPLIFICATION: codice CNEL S125 da fonte secondaria (ilccnl.it). Non riportato nel testo ufficiale ARAN. | altro | — | [↗](https://ilccnl.it/ccnl/dirigenti---funzioni-locali/dirigenti---enti-locali-dal-010195) |

??? note "Coverage notes"
    RETRIBUZIONE DI POSIZIONE (CCNL Area Funzioni Locali 2022-2024 of 23 February 2026, art. 22 c. 6, https://www.aranagenzia.it/wp-content/uploads/2026/02/2026_02_23_AREA-FL-2022-2024.pdf, sha256 2f2980b58b803cb535dc8f86c895a491049c7cc835021100e07341dabfa407bd): 'i nuovi valori minimi e massimi a regime della retribuzione di posizione sono rispettivamente rideterminati nel valore minimo di € 14.515,11 e nel valore massimo di € 48.084,81' a year for 13 months for the dirigenti; the segretari comunali and provinciali have the ranges of art. 38 by class of ente (fascia A metropolitan 46,707.00 to 68,139.96, down to 8,829.00 to 11,617.87); the ente grades each incarico within its range. The amount of the incarico is a fact of the employer: the caller states it as a non-absorbable individual element (Employment.individual_elements, monthly = annual / 13, on the extra months), which the engine pays like the stipendio tabellare.
    
    SEGRETARI FASCIA C (Art. 35 c. 1 and 3, CCNL 23 February 2026, pp. 50-51): stipendio tabellare 40.004,59 a year with the tredicesima from 1 January 2024 (184,00 a month of increase, against 230,00 of fasce A and B), level SEGRETARIO_C at 3077.28 a month; before 2024 the same less the increase, 2893.28.
    
    Layer 2 implemented. Part-time: the engine scales the pay by Employment.weekly_hours over full_time_weekly_hours. Fixed-term: PA is excluded from NASpI addizionale (lavoratori delle pubbliche amministrazioni in statutory exclusion list per INPS guidance); fixed_term_additional_rate=0.000 in knowledge/sector/2026/pubblica-amministrazione.json. Apprenticeship: no ARAN CCNL defines percentage or under-classification tracks; narrow high-qualification form under D.Lgs. 81/2015 Art. 47 exists for research profiles but is not operationalized in any examined CCNL (review of 2026-10-30).
    
    Nessuno scatto automatico di anzianità per i dirigenti. maximum_count=0.
    
    CNEL S125 inferito dalla struttura coerente dei codici ARAN: S005/S025 (FC), S105/S125 (FL), S205/S225 (Sanità) — pattern *05=comparto, *25=area dirigenza. I codici S005, S105, S205 e S225 sono verificati; S125 è inferito dal pattern.
    
    Hourly divisor 165 = 38h/settimana × 52/12 = 164.67 ≈ 165 (CCNL Area FL 2022-2024 / CCNL 17/12/2020 Art. sull'orario). Standard contrattuale PA per la dirigenza. L'orario non è soggetto a controllo puntuale.
    
    Tabellare pre-2024 3.616,60€/mese = back-calculation: 50.005,77 - 230×13 = 47.015,77€/anno / 13 = 3.616,60€/mese. Incrociato con il valore identico confermato per Area FC e Area Sanità (ARAN allinea i tabellari tra le aree dirigenziali). Aritmeticamente esatto rispetto alle fonti secondarie verificate.
    
    Un unico livello DIRIGENTE modella dirigenti RAL, PTA e segretari fascia A/B (stesso tabellare 50.005,77€/anno). I segretari fascia C (incremento +184€/mese, valore stimato 3.800,60€/mese) sono esclusi — fonte primaria non disponibile in formato leggibile. Scelta strutturale deliberata.
    
    Nessun straordinario: principio di onnicomprensività della retribuzione dirigenziale PA (Art. 3 D.Lgs. 165/2001). overtime_bands vuoto è corretto per questa categoria.
    
    Assenza non retribuita: prassi PA divisore 30 (mensile/30 per giorno di assenza). Modellato con by_30, coerente con le altre aree ARAN.
    
    Malattia: 100% mesi 1-9, 90% mesi 10-12, 50% mesi 13-18, comporto max 18 mesi (540 gg) — CCNL Area FL 2022-2024 (stessa disciplina delle altre aree ARAN). Modellato con SicknessTier; il tasso si applica giorno per giorno secondo il mese di malattia (mesi di 30 giorni), anche nei periodi a cavallo di soglia (review of 2026-10-30).
    
    PENSION FUND. Perseo Sirio (1% + 1% of the retribuzione utile ai fini del TFR). Enrolment is a fact: the silenzio-assenso of the hires from 2 January 2019 (accordo ARAN 16/09/2021) is not inferred, nor the three months a fixed term needs to enrol. The TFR conferred stays a notional INPS accrual.
    
    Stipendio tabellare da fonte secondaria (truenumbers.it, logospa.it): valore a regime dall'1.1.2024 = 50.005,77€/anno per 13 mensilità = 3.846,60€/mese. Incremento +230€/mese per dirigenti e segretari comunali fascia A e B.
    
    Tabellare pre-2024 (47.015,77€/anno = 3.616,60€/mese) back-calcolato: 50.005,77 - 230×13 = 47.015,77. Stesso valore base del CCNL Area Sanità e Area Funzioni Centrali (ARAN allinea tabellari tra aree dirigenziali).
    
    Signatari: ARAN, FEDIRETS, CISL FP, UIL FPL, UNSCP. CGIL non ha firmato (truenumbers.it).
    
    Contratto applicato a ~13.000 dirigenti: 5.500 dirigenti RAL, 5.200 dirigenti PTA (enti locali sanitari), 2.300 segretari comunali e provinciali (truenumbers.it). Platea GOAL.md (~40k) era sovrastimata.
    

## Raw data

The contract file this page is generated from: [`agreement/dirigenza-funzioni-locali-aran.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/dirigenza-funzioni-locali-aran.json).

## Usage example

```python
--8<-- "docs/examples/agreement/dirigenza-funzioni-locali-aran/example.py"
```
