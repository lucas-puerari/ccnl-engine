# CCNL Panificazione e Settori Affini — Industria (Assipan/Fiesa)

| | |
|---|---|
| **CNEL code** | `E023` |
| **Sector** | alimentare |
| **Family** | `alimentare` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-02-26 |
| **Workers** | 43,149 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 9 of 68 |

[← Contracts index](index.md)

??? note "Signatories"
    - Assipan — Associazione Sindacale Panificatori Industriali
    - Fiesa-Assopanificatori — Federazione Italiana Esercenti Specializzati Alimentazione
    - Federpanificatori
    - FLAI-CGIL — Federazione Lavoratori Agro-industrie
    - FAI-CISL — Federazione Agroalimentare e Industriale
    - UILA-UIL — Unione Italiana Lavoratori Agroalimentari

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
| **Rule provenance** | 39 verified / 16 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-02-26 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-09-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Titolo XIX - Art. 52 - Tredicesima e quattordicesima mensilità (p. 66): "Il diritto alle mensilità aggiuntive matura per dodicesimi, intendendosi per mese intero la frazione di mese superiore a 15 giorni.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Review 2026-11-06: claude-opus-5-5"
    **Scope:** Apprentice seniority: artt. 28 and 51 of the testo unico of 26 February 2025 (pp. 43, 46, 65).

    - Art. 28 lett. a counts 'Il periodo di apprendistato [...] ai fini dell'anzianità aziendale e di servizio'; the apprentice percentage applies to 'paga base, ex indennità di contingenza, E.D.R.' and second-level elements only; art. 51 owes the industrial operai and impiegati an increment each biennio of service: the level increments in full.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 41 values found verbatim on the cited pages and marked verified; 1 left as they were (derived or not on a text page).

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Apprentice pay (Art. 28, Trattamento economico, PDF p. 46): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant PREMIO_PROD = false: Il premio di produzione nazionale è voce fissa separata, non è uno degli elementi elencati nella base percentuale; dovuto per intero se spettante.
    - Clause: Ai fini della determinazione della retribuzione, la percentuale si applica
sugli elementi retributivi di seguito specificati, propri del lavoratore non apprendista avente inquadramento
corrispondente a quello al cui conseguimento è finalizzato il contratto: paga base, ex indennità di contingenza,
E.D.R., eventuali elementi derivanti dalla contrattazione di secondo livello:

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], none.shift_work.
    - Left out: bands[2:sunday]: more sunday bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text.

    - OT_DIURNO_EXTRA (30% past 48 hours) had threshold 8 where the engine reads total weekly hours, and OT_DIURNO paid 20% for the 41st to 48th hour. Art. 33 (p. 53) pays all overtime at 30% and the Protocollo of 13 January 2024 (allegato 2, pp. 74-75) brought the 41st-48th hour tier to 30% from 1 February 2024: OT_DIURNO is now 30% and OT_DIURNO_EXTRA, identical to it, is removed.

??? note "Review 2026-12-11: claude-opus-5-5"
    **Scope:** Art. 54 notice against the full 2025 agreement and its level classifications

    - Art. 54 sets calendar days, with distinct clerical and other personnel durations; no service threshold or special start is stated.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** The start of the seven national production premiums, art. 50 bis (PDF pp. 64-65).

    - The seven amounts were a gap from 1 January 2023 to 31 January 2024; the table dates them from 1 August 1995 in lire and 28 February 2002 in euro: 35.20, 32.54, 30.09, 28.04, 23.55, 20.79 and 17.60 a month apply from the first day of the file.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** The notice of art. 54 (PDF p. 66) against the job examples of art. 23 (PDF pp. 38-39).

    - The 30 days were kept to levels I and II: an impiegato of IIIA to VI had no notice band. The clause goes by category at every level: 30 calendar days for the impiegati, 15 for the others.
    - The levels IIIB, IV and V were operaio only and the engine refused an impiegato there: art. 23 lists clerical and manual jobs at each, so their category is left to the caller. IIIA (capo squadra) and VI (manovalanza) stay operaio, I and II impiegato.
    - No clause sets the day the notice starts from: day_after stays, as a general rule on terms.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The tranche of February 2024 was agreed on 31 January 2024 as 'tranche di aumento sul futuro rinnovo' and taken into the renewal of 18 July 2024: both dates are inside the window.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Arts. 44 and 45 (PDF p. 57, page image), on the pay of a work injury.

    - Art. 45 sends the economic treatment of a work injury to the law: no top-up of the CCNL.
    - The advance of the INAIL indemnity depends on an agreement with INAIL, a fact the request does not hold.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime: arts. 33 to 36, PDF p. 53, 54 and 55 (page images).

    - Overtime at night was 50%: with the 30% of the overtime it reaches the cap of 55%.
    - Overtime on a holiday was 55%: 30% and 20% make 50%.
    - Overtime on a Sunday was 30%, and on the rest day 55%: 75% for bread, 55% for the other products.
    - Overtime on a holiday at night had no rate and was refused: 55%.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `I` | Level I — managers, senior professionals, plant directors | € 2,458.99 | 2026-09-01 |
| `II` | Level II — supervisors, senior specialists, department coordinators | € 2,305.51 | 2026-09-01 |
| `IIIA` | Level IIIA — highly skilled workers, senior technicians, team leaders | € 2,162.35 | 2026-09-01 |
| `IIIB` | Level IIIB — specialist workers, master bakers, experienced technicians | € 2,046.31 | 2026-09-01 |
| `IV` | Level IV — skilled workers, qualified bakers and production workers | € 1,806.45 | 2026-09-01 |
| `V` | Level V — semi-skilled workers, basic production tasks under supervision | € 1,664.67 | 2026-09-01 |
| `VI` | Level VI — entry-level workers, no qualification required, unskilled tasks | € 1,481.15 | 2026-09-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `I` | € 34.28 |
| `II` | € 31.67 |
| `IIIA` | € 29.25 |
| `IIIB` | € 27.24 |
| `IV` | € 22.91 |
| `V` | € 20.27 |
| `VI` | € 17.14 |

## Apprenticeship

**panif_track_a** (type: `percentage`)

Destination levels: `I`, `II`, `IIIA`, `IIIB`, `IV`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.70 | not applicable |
| 12 | 24 | 0.80 | not applicable |
| 24 | end of track | 0.90 | not applicable |

**panif_track_b** (type: `percentage`)

Destination levels: `V`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.70 | not applicable |
| 12 | end of track | 0.80 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Testo Unico CCNL Panificazione e Settori Affini Industria, signed 26 Feb 2025. Economic provisions effective from Feb 1, 2024 (AFAC advance). Art. 50 bis (retribuzione), Art. 51 (scatti di anzianita), Art. 52 (mensilita aggiuntive), Art. 28 (apprendistato). | altro | 2025-02-26 | [↗](https://www.assipan.it/contratto-collettivo-nazionale-lavoro/) |

??? note "Coverage notes"
    SALARY MODEL: conglobated. Art. 50 bis states the minimo tabellare is the conglobated figure (paga base + contingenza frozen 1 Nov 1991 + EDR) and that the quota oraria is obtained by dividing it by 173. The premio di produzione nazionale is articled separately in Art. 50 ter as a distinct element outside the conglobated minimum, therefore modelled as fixed_allowance per level.
    
    SIGNATORIES: Assipan/Fiesa-Assopanificatori/Federpanificatori (employer) — FLAI-CGIL/FAI-CISL/UILA-UIL (worker). CNEL code E023. NOTE: Aidepi is NOT a signatory to E023; Aidepi firms use CCNL Alimentari Industria (E012).
    
    HOURLY DIVISOR: 173, verbatim from Art. 50 bis: 'I minimi di cui sopra sono riferiti ad una prestazione di lavoro di 173 ore mensili. La quota oraria si ricava dividendo le retribuzioni per 173.'
    
    ADDITIONAL MONTHS: 14 — tredicesima (Art. 52, para 1) + quattordicesima (Art. 52, para 2, paid June 30). Both confirmed from Testo Unico 2025.
    
    SENIORITY: biennale (24 months), maximum 5 scatti. Amounts frozen since Aug 1, 1997 (Art. 51). Per-level EUR: I=34.28, II=31.67, IIIA=29.25, IIIB=27.24, IV=22.91, V=20.27, VI=17.14.
    
    PREMIO DI PRODUZIONE NAZIONALE: fixed cifra per level, frozen since Aug 1, 1995 (Art. 50 ter). All seven levels receive it. Modelled as fixed_allowance with code PREMIO_PROD.
    
    PREMIO DI PRODUZIONE FREQUENCY: modelled as monthly (14x). Evidence: (1) the prize is listed as component c) of 'trattamento economico' in Art. 50 bis alongside paga base — all components in that list are monthly recurring pay; (2) the prize amounts are in 'cifra mensile' (no 'annuale' qualifier); (3) the TFR computation clause includes it in the monthly average calculation, consistent with monthly payment; (4) the quattordicesima (Art. 53) uses the 'ultima mensilità percepita' which would include the prize if monthly. No evidence of single-annual-sum treatment found in the primary 2025 Testo Unico.
    
    APPRENTICESHIP: Art. 28 percentage model. Two tracks: Track A (levels I/II/IIIA/IIIB/IV) periods 0-12m=70%, 12-24m=80%, 24m+=90%; Track B (level V) periods 0-12m=70%, 12m+=80%. Level VI is excluded from apprendistato per Art. 28. Maximum contractual durations: I-IIIB=36m, IV=30m, V=24m — not enforced by engine but documented here. The 95% bracket (Art. 28, months 49+) is unreachable given max durations; omitted from both tracks.
    
    PRE-AFAC TRANCHE: now modelled. Confirmed from Testo Unico 2025 (assipan.it PDF, 26/02/2025), column 'Retribuzione al 31/01/2024': I=2102.30, II=1977.36, IIIA=1860.95, IIIB=1766.31, IV=1569.25, V=1452.44, VI=1302.81. These amounts are added as the 2023-01-01 period (valid until 31/01/2024) for all seven levels.
    
    HOURLY RATE: Art. 50 bis defines the official quota oraria as minimo_tabellare/173 (base only). work_rules.time_supplements.hourly_base_method is minimo_tabellare, so a derived hourly base leaves PREMIO_PROD out; while the hourly base provenance is not verified the engine derives none and overtime and absences take the caller's hourly rate. Monthly and annual figures are unaffected. (review of 2026-10-30)
    
    TERMINATION NOTICE: art. 54 goes by category. The levels IIIB, IV and V hold clerical and manual jobs (art. 23), so they fix no category: state Employment.category; without it the notice is not computed.
    
    WORK INJURY (arts. 44-45, PDF p. 57): 'le parti fanno riferimento alle norme di legge e alle disposizioni applicative dell’Istituto interessato': the CCNL adds nothing to the 60% of the law for the waiting days and to the INAIL indemnity. The company advances the indemnity only 'previa convenzione con l’Istituto' and when it is free of contributions and its refund is guaranteed: without a stated agreement INAIL pays the worker, declared; an advance would change who pays, not what the worker gets.
    

## Raw data

The contract file this page is generated from: [`agreement/panificazione-assipan.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/panificazione-assipan.json).

## Usage example

```python
--8<-- "docs/examples/agreement/panificazione-assipan/example.py"
```
