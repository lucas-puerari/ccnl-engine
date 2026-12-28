# CCNL Area Dirigenza Istruzione e Ricerca 2022-2024 — ARAN

| | |
|---|---|
| **CNEL code** | `S325` |
| **Sector** | Pubblica Amministrazione |
| **Family** | `dirigenza-pubblica` |
| **Tax sector** | `pubblica-amministrazione` |
| **Last renewal** | 2026-08-06 |
| **Workers** | 8,126 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 6 of 40 |

[← Contracts index](index.md)

??? note "Signatories"
    - ARAN
    - ANP
    - FLC CGIL
    - CISL FSUR
    - DIRIGENTI SCUOLA
    - UIL SCUOLA RUA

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
| **Rule provenance** | 0 verified / 17 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-08-06 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2024-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text. The CCNL text read is silent: the law applies.

    - work_rules.sunday_holidays: 04-25, 05-01, 06-02

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Injury pay (art. 23 CCNL Area IR 8/7/2019) and the hourly divisor, read in the cited files by sha256.

    - Applied: the whole pay during the injury.
    - The divisor 165 is not in the Area IR texts nor in those of the former areas V and VII: declared unsourced.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** A reading the texts leave open, settled by the maintainer decision of 2026-12-05: approximate_hourly_divisor.

    - The divisor 165 is the rule: it only splits the injury pay, paid in full, between the INAIL indemnity and the employer's integration (maintainer decision of 2026-12-05).

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The advance of the 2025-2027 renewal: the RGS table of 2025, L. 207/2024 art. 1 c. 128 on Normattiva and the clause of the CCNL that keeps it.

    - The advance of the 2025-2027 renewal, 0.6% of the tabellare from April 2025 and 1% from July 2025, was not in the file.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Leaves the administration pays itself: CCNL Area Istruzione e Ricerca 2019-2021, 7 agosto 2024 (copia di un sindacato firmatario), Art. 14 c. 2 (congedi dei genitori); CCNL Area Istruzione e Ricerca 2019-2021, 7 agosto 2024 (copia di un sindacato firmatario), Art. 14 c. 2 (congedi dei genitori); CCNL Area Istruzione e Ricerca 2019-2021, 7 agosto 2024 (copia di un sindacato firmatario), Art. 14 c. 3 (congedi dei genitori); CCNL Area Istruzione e Ricerca 2019-2021, 7 agosto 2024 (copia di un sindacato firmatario), Art. 14 c. 4 (congedi dei genitori); CCNL Area Istruzione e Ricerca 2019-2021, 7 agosto 2024 (copia di un sindacato firmatario), Art. 15 c. 3 (congedi per le donne vittime di violenza); L. 5 febbraio 1992 n. 104, art. 33 (Normattiva, testo vigente al 24/12/2026), Art. 33 c. 3 L. 104/1992.

    - The leaves had the INPS indemnity of the private sector, free of contributions, in place of the pay of the administration; the sickness of a child was deducted.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: CCNL Area Istruzione e Ricerca 2022-2024, 6 agosto 2026 (copia di un sindacato), Art. 4 cc. 2 and 4 (assenze retribuite); L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `PRIMA_FASCIA` | Dirigenti di prima fascia: enti di ricerca (INFN, CNR, ecc.) e ASI | € 4,908.30 | 2024-01-01 |
| `SECONDA_FASCIA` | Dirigenti scolastici, direttori università e AFAM, dir. enti ricerca II fascia | € 3,846.59 | 2024-01-01 |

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
| Tabelle retributive CCNL Area Dirigenza Istruzione e Ricerca 2022-2024. Seconda fascia: 47.015,73 → 50.005,73€/anno da 1/1/2024 (+230€/mese). Prima fascia: 60.102,87 → 63.807,87€/anno (+285€/mese). Firma definitiva 6 agosto 2026. | altro | 2026-08-06 | [↗](https://quifinanza.it/lavoro/ccnl-istruzione-ricerca-2022-2024-tabelle-retributive/1011686/) |
| CCNL Area Dirigenza Istruzione e Ricerca 2019-2021, firmato 7 agosto 2024. Stabilisce il tabellare previgente di 47.015,73€/anno per 13 mensilità. Retribuzione di posizione fissa 13.345,11€/anno. Incremento +230€/mese decorre da 1/1/2024 per il CCNL 2022-2024. | altro | 2024-08-07 | [↗](https://m.flcgil.it/contratti/documenti/istruzione-e-ricerca/ccnl-personale-area-dirigenza-istruzione-e-ricerca-2019-2021-del-7-agosto-2024.flc) |
| Conferma firma definitiva 6 agosto 2026. Signatari: ANP, FLC CGIL, CISL FSUR, Dirigenti Scuola, UIL Scuola RUA. ANCODIS non ha firmato. | altro | 2026-08-06 | [↗](https://www.flcgil.it/scuola/dirigenti/dirigenti-scolastici-siglato-in-via-definitiva-ccnl-area-istruzione-e-ricerca-2022-2024.flc) |

??? note "Coverage notes"
    POSITION PAY, FIXED PART (CCNL 6 August 2026, Artt. 7, 11 and 15, pp. 12-17): 42.598,20 a year for the prima fascia and 14.515,11 for the dirigenti scolastici, AFAM and the other seconda fascia, over 13 months from 1 January 2024 (allowance POSIZIONE_FISSA); before 2024 less the increases of 215,00 and 90,00 a month. The variable part depends on the assignment and is the caller's.
    
    Nessuno scatto automatico di anzianità per i dirigenti. maximum_count=0.
    
    Layer 2 implemented. Part-time: engine scales by part_time_pct. Fixed-term: PA is excluded from NASpI addizionale (lavoratori delle pubbliche amministrazioni in statutory exclusion list per INPS guidance); fixed_term_additional_rate=0.000 in tax file. Apprenticeship: no ARAN CCNL defines percentage or under-classification tracks; narrow high-qualification form under D.Lgs. 81/2015 Art. 47 exists for research profiles but is not operationalized in any examined CCNL.
    
    CNEL S325 inferito dalla struttura coerente dei codici ARAN: S005/S025 (FC), S105/S125 (FL), S205/S225 (Sanità), S305/S325 (IR). I codici S005, S105, S205, S225, S305 sono verificati; S325 è inferito dal pattern *25=area dirigenza.
    
    Period 1 valid_from=2021-01-01: corrisponde all'ultima tranche del CCNL Area IR 2019-2021 (+135€/mese da 1/1/2021), firmato retroattivamente il 7/8/2024. Valore 3.616,59€/mese (seconda fascia) confermato dalle note di fonte. Struttura storica documentata correttamente.
    
    Seconda fascia include categorie eterogenee (dirigenti scolastici, direttori università/AOU, dirigenti II fascia enti ricerca). Modellate come unico livello: il tabellare è uniforme per fascia (50.005,73€/anno dalla fonte disponibile). Scelta strutturale deliberata.
    
    Nessun straordinario: principio di onnicomprensività della retribuzione dirigenziale PA (Art. 3 D.Lgs. 165/2001). overtime_bands vuoto è corretto.
    
    Assenza non retribuita: prassi PA divisore 30 (mensile/30 per giorno di assenza). Modellato con by_30, coerente con le altre aree ARAN dirigenza.
    
    Malattia: 100% mesi 1-9, 90% mesi 10-12, 50% mesi 13-18, comporto max 18 mesi (540 gg) — CCNL Area IR 2022-2024 (stessa disciplina delle altre aree ARAN). Modellato con SicknessTier; ogni giorno di malattia riceve il tasso del mese dell'episodio in cui cade, anche in un periodo di paga a cavallo di una soglia (review of 2026-10-30)
    
    PENSION FUND. Perseo Sirio (1% + 1% of the retribuzione utile ai fini del TFR). Enrolment is a fact: the silenzio-assenso of the hires from 2 January 2019 (accordo ARAN 16/09/2021) is not inferred, nor the three months a fixed term needs to enrol. The TFR conferred stays a notional INPS accrual.
    
    PENSION FUND. Two funds: Fondo Scuola Espero for the dirigenti scolastici and Perseo Sirio for the dirigenti of universities and research bodies; PensionFundEnrolment.fund_code names the worker's.
    
    Tabellare previgente da CCNL Area Dirigenza Istruzione e Ricerca 2019-2021 (firmato 7/8/2024). Seconda fascia: 47.015,73€/anno = 3.616,594...€/mese → 3.616,59€. Prima fascia: 60.102,87€/anno = 4.623,298...€/mese → 4.623,30€.
    
    Incremento CCNL 2022-2024 (firmato 6/8/2026): seconda fascia +230€/mese × 13 = 50.005,73€/anno = 3.846,594...€/mese → 3.846,59€. Prima fascia +285€/mese × 13 = 63.807,87€/anno = 4.908,298...€/mese → 4.908,30€.
    
    Signatari (6/8/2026): ANP, FLC CGIL, CISL FSUR, Dirigenti Scuola, UIL Scuola RUA. ANCODIS non ha firmato (flcgil.it).
    
    Platea: ~7.550 dirigenti scolastici + ~360 direttori università/ricerca = ~7.910 totale (quifinanza.it).
    
    Hourly divisor 165 = 38 hours a week x 52 / 12, not set by the Area IR texts. Since the injury is paid in full (art. 23 CCNL 8/7/2019), it only splits the total between the INAIL indemnity and the employer's integration. The divisor 165 is the rule: it only splits the injury pay, paid in full, between the INAIL indemnity and the employer's integration (maintainer decision of 2026-12-05).
    

## Raw data

The contract file this page is generated from: [`agreement/dirigenza-istruzione-ricerca-aran.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/dirigenza-istruzione-ricerca-aran.json).

## Usage example

```python
--8<-- "docs/examples/agreement/dirigenza-istruzione-ricerca-aran/example.py"
```
