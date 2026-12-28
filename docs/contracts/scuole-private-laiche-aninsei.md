# CCNL Scuole Private Laiche (ANINSEI-Assoscuola)

| | |
|---|---|
| **CNEL code** | `T231` |
| **Sector** | istruzione privata laica |
| **Family** | `istruzione-formazione` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-06-15 |
| **Workers** | 63,999 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 24 of 128 |

[← Contracts index](index.md)

??? note "Signatories"
    - ANINSEI
    - Assoscuola
    - UIL Scuola RUA
    - CONFSAL-SNALS
    - ANIEF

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
| **Rule provenance** | 45 verified / 67 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-06-15 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 90 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Review 2026-11-09: claude-opus-5-5"
    **Scope:** Historic scatti, thirteenth and TFR, pp. 51, 53, 82.

    No findings recorded.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Travel allowance: the clause located in the cited file by sha256.

    - Applied: travel delegated to second-level bargaining.

??? note "Review 2026-11-29: claude-opus-5-5"
    **Scope:** Art. 38 (PDF p. 68), holidays falling on a Sunday.

    - The clause lists no holiday: by the maintainer's decision of 2026-11-29 'tutte le festività civili e religiose' are the national holidays and the patron (art. 39 declares it festivo), without Easter Sunday, with 4 November and without 4 October; a 26th of the retribuzione globale each.

??? note "Review 2026-12-02: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:sunday], none.shift_work.
    - Left out: travel: kind delegated applied by hand.

??? note "Review 2026-12-02: claude-opus-5-5"
    **Scope:** Art. 38 c. 8 (overtime coefficients, PDF p. 68) art. 21 (tredicesima, PDF p. 51) and art. 24 (salario di anzianità, pp. 58-59) of the CCNL ANINSEI 2024-2027, located in the cited file by sha256.

    - Corrected: the overtime is 25% weekday, 45% night, 50% holiday, 65% night holiday (coefficients 1,25, 1,45, 1,50, 1,65), not 35/40/50/60.
    - The preserved salario di anzianità of earlier contracts is stated as an individual element.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority.

    - The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 57 (PDF p. 78) and art. 66 (p. 82): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause takes the computation of art. 2121 c.c., which holds the rateo. The amount does not change.

??? note "Review 2026-12-23: gpt-6-sol"
    **Scope:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - The clause computes the pay 'ai sensi dell'Art. 2121 CC' and does not name the 13th: its rateo rests on that article, which the model was not given.
    - Silent on the indemnity in the TFR base: out of it, as the file has it by default.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Parte seconda, arts. 2, 5, 19, 27, 33 and 38 (PDF pp. 26, 32, 50, 54-55, 58-64 and 68): the hourly quota of each week; the pages of arts. 27 and 33 a) on the image.

    - The weeks shorter than the one of the general divisor took that divisor with no warning: the hours of overtime, night and holiday work of those workers were underpaid.
    - The contract runs from 1 September 2024 (art. 2), not from 1 January 2024 as the coverage note said.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Parte seconda, arts. 5 and 33 (PDF pp. 28-33 and 58-59): the levels whose staff has a week shorter than 38 hours.

    - Added: the levels of each week, for the notice of a week not stated.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The Sunday of a worker who rests on another day: art. 38 (PDF pp. 67-68), page images.

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 50%, at night 65%.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `VIII_B` | Livello VIII B — quadro superiore con massima responsabilita gestionale | € 1,819.62 | 2027-01-01 |
| `VIII_A` | Livello VIII A — quadro superiore, direttore o responsabile di sede | € 1,725.56 | 2027-01-01 |
| `VII` | Livello VII — quadro intermedio, responsabile di plesso o coordinatore | € 1,646.17 | 2027-01-01 |
| `VI` | Livello VI — docente coordinatore o tecnico senior con responsabilita | € 1,619.64 | 2027-01-01 |
| `V` | Livello V — docente o impiegato di concetto con autonomia operativa | € 1,619.64 | 2027-01-01 |
| `IV` | Livello IV — impiegato o tecnico di concetto | € 1,519.52 | 2027-01-01 |
| `III` | Livello III — operatore specializzato, mansioni tecnico-pratiche | € 1,446.24 | 2027-01-01 |
| `II` | Livello II — operatore qualificato, mansioni esecutive di supporto | € 1,379.61 | 2027-01-01 |
| `I` | Livello I — personale ausiliario e operatore generico | € 1,347.46 | 2027-01-01 |

## Seniority increments

**Cadence:** every 1 months

**Maximum:** 0 increments

| Level | Increment (monthly) |
|---|---:|
| `I` | € 0.00 |
| `II` | € 0.00 |
| `III` | € 0.00 |
| `IV` | € 0.00 |
| `V` | € 0.00 |
| `VI` | € 0.00 |
| `VII` | € 0.00 |
| `VIII_A` | € 0.00 |
| `VIII_B` | € 0.00 |

## Apprenticeship

**professionalizzante_36** (type: `percentage`)

Destination levels: `I`, `II`, `III`, `IV`, `V`, `VI`, `VII`, `VIII_A`, `VIII_B`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.85 | not applicable |
| 12 | 24 | 0.90 | not applicable |
| 24 | 36 | 1.00 | not applicable |
| 36 | end of track | 1.00 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://foe.it/files/2024/07/CCNL-ANINSEI_2024-2027cd.pdf | altro | 2024-06-15 | [↗](https://foe.it/files/2024/07/CCNL-ANINSEI_2024-2027cd.pdf) |

??? note "Coverage notes"
    RENEWAL: CCNL signed 2024-06-15 by ANINSEI and Assoscuola with UIL Scuola RUA, CONFSAL-SNALS and ANIEF. Validity 01/09/2024-31/12/2027 (parte seconda, art. 2, PDF p. 26), normative part included. Economic effects from 01/01/2025.
    
    CONGLOBATED MINIMUMS (Art. 23): contingenza maturata al 30/11/1991 comprensiva dell'EDR e' inglobata nella retribuzione tabellare (Art. 22). Values are fully conglobated — no separate contingenza or EDR column.
    
    SALARY TABLE (Art. 22): four tranches. Carry-over base from old CCNL 2021-2023 dal 01/09/2023 applies from 2024-06-15 to 2024-12-31. All four tranches read directly from Art. 22 table in PDF (pdftotext -layout, pages 51-53).
    
    HOURLY DIVISOR (Art. 27, PDF pp. 54-55): 165 for the week of 38 hours, 156 for 36, 147 for 34, 139 for 32, 104 for 24, 78 for 18, by Employment.full_time_weekly_hours; 99.67 and 90.91 for the 23 and 21 conventional hours of the teachers on annual hours (Art. 33 b). Level VI takes 78 and level VII 90.91 without a week stated; for the other levels the run takes 38 hours, with a notice on levels II to V: state the week of the teachers of levels IV and V and of the educators. Their pay is the whole one of the level (Art. 19 proportions it to the week of Art. 33), so 24 or 18 hours are a full time, not a part time. Another week has no divisor and its hour is refused.
    
    ADDITIONAL MONTHS (Art. 21): 13 (tredicesima only, paid by 16 December).
    
    SALARIO DI ANZIANITA' (art. 24, PDF pp. 58-59): the hire-date cohort amounts are modelled. A worker who already had a salario di anzianità of earlier contracts adds it ('tale importo va ad incrementare quanto già percepito'): the caller states the preserved monthly balance of the scatti of 1997 as IndividualElement(code='pre_1998_scatti', absorbable=False, extra_months=True, tfr_relevant=True); it is not rebuilt from the 5% rate.
    
    APPRENTICESHIP (Art. 9.7): percentages 85/90/100% over 36 months confirmed from Art. 9.7 of ANINSEI CCNL 2024-2027 PDF. Destination level list not specified in available pages; all nine levels modelled as destinations (conservative assumption — no restriction applied). This may overstate eligible levels but never understates payroll cost.
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own, and no apprentice amount is modelled. The engine pays no increment during the apprenticeship (provisional); the run is affected when the apprentice has matured increments the level pays. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    

## Raw data

The contract file this page is generated from: [`agreement/scuole-private-laiche-aninsei.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/scuole-private-laiche-aninsei.json).

## Usage example

```python
--8<-- "docs/examples/agreement/scuole-private-laiche-aninsei/example.py"
```
