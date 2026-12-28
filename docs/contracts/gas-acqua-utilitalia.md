# CCNL Gas e Acqua — Utilitalia/Proxigas/Anfida/Assogas

| | |
|---|---|
| **CNEL code** | `K321` |
| **Sector** | gas e acqua |
| **Family** | `energia-utilities` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-05-08 |
| **Workers** | 55,914 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 6 of 105 |

[← Contracts index](index.md)

??? note "Signatories"
    - Utilitalia
    - Proxigas
    - Anfida
    - Assogas
    - FILCTEM-CGIL
    - FEMCA-CISL
    - UILTEC-UIL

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
| **Rule provenance** | 60 verified / 15 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-05-08 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-07-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** Values a primary-text verification found different from the printed tables (text layer).

    - 10 values corrected to the amounts printed on the cited pages.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 28 values found verbatim on the cited pages and marked verified; 18 left as they were (derived or not on a text page).

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 8 values read identically by both readings and equal to the file.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source text.

    - Added the comporto window of the CCNL.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:day_shift], bands[1:night_shift], bands[3:night_holiday_shift].
    - Left out: travel: kind delegated applied by hand.
    - Left out: the 31% of the holiday shift ("Esclusivamente turno ordinario festivo diurno"), a shift rule the holiday work of a worker not in shifts does not take.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Apprentice pay (art. 13, A, inquadramento e trattamento retributivo, PDF p. 35–36): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant EDR = true: La base comprende espressamente minimo tabellare integrato ed EDR; indennità di funzione quadri separata.
    - apprenticeship_pct_relevant IND_FUN = false: La base comprende espressamente minimo tabellare integrato ed EDR; indennità di funzione quadri separata.
    - Clause: (minimo tabellare integrato ed EDR) prevista dal CCNL per il livello di inqua-
       dramento assegnato;
    b) secondo periodo di apprendistato: 85% della retribuzione contrattuale minima
       prevista dal CCNL per il livello di inquadramento assegnato;
    c) terzo periodo di apprendistato: 90% della retribuzione contrattuale minima
       prevista dal CCNL per il livello di inquadramento ass

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[2:holiday].
    - Left out: bands[0:day_shift]: the bundle already has a day_shift band; bands[1:night_shift]: the bundle already has a night_shift band; bands[3:night_holiday_shift]: the bundle already has a night_holiday_shift band; travel: kind delegated applied by hand.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The trasferta clause of the research proposal, its quote found in the cited file by sha256.

    - Applied the trasferta rule.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Ordinary night work of the staff not on shifts (art. 26 c. 4).

    - Art. 26 c. 4 (PDF pp. 102-103): 25% on the hourly quota of the individual monthly pay for the ordinary night hours, 22 to 6, of the staff not on shifts; the renewal of 8 May 2025 marks art. 26 'invariato'.
    - Not changed here: the holiday band of 31% is the shift compensation of art. 25; the staff not on shifts has 35% on holiday (art. 26, lavoro festivo c. 1), and the bands carry no shift column for holiday work.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The INPS sector of the gas and water firms, and the holidays falling on a Sunday.

    - L. 88/1989 art. 49 c. 1 lett. a: the industria sector by activity; D.Lgs. 148/2015 art. 10 c. 1 lett. a names the production and distribution of energy, water and gas for the CIGO: the industria rates are the law's, not a proxy. The firms of public bodies with wholly public capital (art. 10 lett. l) are outside.
    - Art. 29 c. 4-5 (PDF p. 108) and art. 35 c. 5 (p. 117): a daily quota of the retribuzione globale for a holiday on a Sunday or the fixed rest day, the same for 4 November; daily quota = monthly / 167 x weekly hours / working days.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** Ordinary holiday work of the staff on shifts and not on shifts (art. 24 c. 10, art. 26 lavoro festivo c. 1).

    - Art. 24 c. 10 (p. 97): 31% for each hour worked on a holiday outside the night hours, only for the worker on shifts; U_HOLIDAY_2 now carries the role turnista.
    - Art. 26, lavoro festivo c. 1 (p. 103): the worker not on shifts is paid only the 35% on the hourly quota of the individual monthly pay for the holiday hours within the normal daily work; new band GA_FESTIVO_ORDINARIO without role. Before this the 31% applied to everyone.

??? note "Review 2026-12-16: claude-opus-5-5"
    **Scope:** The termination notice of art. 43, from a proposal by gpt-6-sol on the integral text of 8 May 2025 and the signed renewal.

    - The bands, the Quadro term, the 8-day term of the pension-eligible worker, the halving and the start match the text layer of PDF p. 123; art. 44 c. 2 n. 8 puts the indemnity in the TFR base.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Art. 32 of the CCNL of 8 May 2025 (integral text, PDF pp. 112-114): comporto and pay during sickness.

    - One illness ended at day 180 (max_duration_days): art. 32 keeps the job and the whole pay for 12 continuous months, 18 for a serious illness.
    - The 36-month window gains the 24 months of a serious illness (c. 5).

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The holidays paid on a Sunday or on the weekly rest day: Art. 29 c. 4-5, PDF p. 107-108, 118.

    - Art. 29 c. 1 lists 4 ottobre (S. Francesco), 'in vigore dal 1° gennaio 2026', and the Santo Patrono; c. 4 pays 'uno dei giorni festivi sopra indicati' on a Sunday or on the fixed rest day.
    - Art. 35, daily pay: the hourly pay times the weekly hours over the working days of the week, as the divisors in force.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The table of September 2024 is a tranche of the CCNL of 30 September 2022 and is part of the minimo before the renewal.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime: art. 27, PDF p. 104 and 105 (p. 105 as a page image); art. 29, p. 107 and 108 (page images).

    - Levels 7, 8 and Q were paid every hour of overtime: art. 27 c. 16 leaves out the levels above the 6th.
    - Overtime of a worker on shifts on a holiday of the turn was 38%: it is feriale, 30%, and the rest day is festivo.
    - Overtime on a Sunday with the rest on another day keeps the weekday rate, 30% and 35% at night: art. 29 c. 2 makes it a working day.
    - 30%, 35%, 38% and 45% match the text; the source was a company summary.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Level Q (Quadri) — par. 200.74 — managerial, highest responsibility | € 3,577.50 | 2026-07-01 |
| `8` | Level 8 — par. 181.29 — senior expert, broad managerial-technical responsibility | € 3,230.75 | 2026-07-01 |
| `7` | Level 7 — par. 167.50 — expert, advanced coordination | € 2,985.02 | 2026-07-01 |
| `6` | Level 6 — par. 153.69 — senior specialist, technical-organisational roles | € 2,738.99 | 2026-07-01 |
| `5` | Level 5 — par. 139.96 — highly skilled, broad autonomy | € 2,494.19 | 2026-07-01 |
| `4` | Level 4 — par. 131.42 — specialist, complex tasks requiring expertise | € 2,342.01 | 2026-07-01 |
| `3` | Level 3 — par. 122.95 — skilled operative, autonomous in standard tasks | € 2,191.09 | 2026-07-01 |
| `2` | Level 2 — par. 111.15 — semi-skilled, partial autonomy | € 1,980.76 | 2026-07-01 |
| `1` | Level 1 — par. 100 — unskilled, non-autonomous, routine operations | € 1,782.14 | 2026-07-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 0 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 0.00 |
| `2` | € 0.00 |
| `3` | € 0.00 |
| `4` | € 0.00 |
| `5` | € 0.00 |
| `6` | € 0.00 |
| `7` | € 0.00 |
| `8` | € 0.00 |
| `Q` | € 0.00 |

## Apprenticeship

**professionalizzante_24** (type: `percentage`)

Destination levels: `7`, `8`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 8 | 0.80 | not applicable |
| 8 | 16 | 0.85 | not applicable |
| 16 | 24 | 0.90 | not applicable |
| 24 | end of track | 1.00 | not applicable |

**professionalizzante_30** (type: `percentage`)

Destination levels: `2`, `4`, `5`, `6`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | 0.80 | not applicable |
| 10 | 20 | 0.85 | not applicable |
| 20 | 30 | 0.90 | not applicable |
| 30 | end of track | 1.00 | not applicable |

**professionalizzante_36** (type: `percentage`)

Destination levels: `3`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.80 | not applicable |
| 12 | 24 | 0.85 | not applicable |
| 24 | 36 | 0.90 | not applicable |
| 36 | end of track | 1.00 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "gas-acqua-utilitalia/industria_rates_proxy · inps_employer · impact unknown · resolved"
    INPS: employer rates of contribution/2026/industria.json. INPS classifies an employer by its activity, the production and distribution of gas and water in the industria sector (L. 88/1989 art. 49 c. 1 lett. a), whatever the CCNL or a municipal origin; the CIGO covers the firms producing and distributing energy, water and gas (D.Lgs. 148/2015 art. 10 c. 1 lett. a), and the CIGS those above 15 employees (art. 20). Outside this file: the industrial firms of public bodies with wholly public capital (art. 10 lett. l), whose position the caller checks.

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved on 2026-11-28: L. 88/1989 art. 49 (normattiva, sha256 085dc633f326ca01dd65909aef9dbfab34cbb63b14174ee747e2e083993746ea) and D.Lgs. 148/2015 art. 10 (sha256 d3e317cebf7dc4fa8a683b3b1182ca0dc9616d546e518e1991744be89a668f1b): the industria rates apply.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://sosvavsrl.it/media/attachments/2024/05/24/ccnl.pdf | altro | 2022-09-30 | [↗](https://sosvavsrl.it/media/attachments/2024/05/24/ccnl.pdf) |
| https://ilccnl.it/contratto/ccnl/gas-e-acqua---aziende-private-dal-010102 | altro | 2025-05-08 | [↗](https://ilccnl.it/contratto/ccnl/gas-e-acqua---aziende-private-dal-010102) |
| https://www.filctemcgil.it/index.php/notiziario/news/gas-acqua | altro | 2025-05-08 | [↗](https://www.filctemcgil.it/index.php/notiziario/news/gas-acqua) |

??? note "Coverage notes"
    SALARY MODEL: conglobated contingenza ('minimi tabellari integrati') with EDR 10.33 shown separately. Confirmed from scheda riassuntiva PDF (CCNL 30/09/2022, sosvavsrl.it), section heading 'Minimi tabellari integrati'. EDR is a fixed statutory element (frozen since 1997, Accordo interconfederale) shown as a distinct line in all salary tables; modelled as fixed_allowance for each level.
    
    HOURLY DIVISOR: 167. Stated explicitly in §4.3 of the PDF scheda riassuntiva: 'Coefficiente orario: 167'. Corresponds to 38h 30min contractual week (§4.4). Back-calculation: L1(2024-09-01)=1677.64/167=10.05 EUR/h.
    
    ADDITIONAL MONTHS: 14 (tredicesima + quattordicesima). Stated in §4.1: 'Mensilità: 14'. Tredicesima confirmed §5.3, quattordicesima confirmed §5.4.
    
    SENIORITY: abolished from 31/12/2015 (§5.5 CCNL K321). Frozen as 'elemento ad personam non riassorbibile' at the individual amount accrued as at 31/12/2015 — individual per-worker, not derivable from level. Workers hired after 2015 earn no seniority. Modelled as maximum_count=0 (all amounts 0.00), which is the correct model for new hires. The frozen elemento for pre-2016 hires is a structural engine limitation: it requires per-worker historical data not available from the CCNL alone.
    
    LEVEL Q ALLOWANCE: Indennità di funzione 51.65 EUR/month (12 mensilità) per §2.1 of the CCNL PDF. Shown separately from minimo and EDR in all salary tables.
    
    COVERAGE: CCNL covers approximately 50,000 workers in about 600 private gas and water distribution companies (source: filctemcgil.it, 2025 renewal announcement). CNEL code K321.
    
    APPRENTICE SENIORITY: the aumenti di anzianità are abolished from 31.12.2015 for every worker (§ 5.5), so an apprentice matures none (seniority_increments.apprentice_amount 0.00).
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 32 c. 3 (text from 8 May 2025), https://www.smatorino.it/wp-content/uploads/2026/08/CCNL-GAS-ACQUA-2025.pdf, sha256 a9bfe082f2d84f22b016c2423c6c041179ca9494b8f5d8dd57449d04b01c3292): 'Cesseranno per l'azienda gli obblighi di cui sopra qualora il lavoratore raggiunga, in complesso, anche in caso di una pluralità di eventi morbosi ed indipendentemente dalla durata dei singoli intervalli, il limite massimo di 18 mesi di assenza, durante l'arco temporale massimo dei 36 mesi consecutivi precedenti l'ultimo evento morboso. I periodi di assenza dovuti a ricovero ospedaliero debitamente certificato non vengono computati nel calcolo del periodo massimo di conservazione del posto.' Modelled as sickness_rules.comporto_windows; 18 months as 548 days, hospital stays left out; the 12 continuous months and the extensions for disability are not modelled.
    
    HOLIDAY WORK (art. 24 c. 10, art. 26 lavoro festivo c. 1): the day holiday hours of a worker on shifts are paid 31% (band U_HOLIDAY_2, role 'turnista'), those of a worker not on shifts 35% within the normal daily work (GA_FESTIVO_ORDINARIO). State Employment.roles: 'turnista' for a shift worker, an empty set otherwise; without roles the holiday hours are blocked as a missing fact.
    
    TERMINATION NOTICE (art. 43 of the CCNL of 8 May 2025): levels 1-8 1, 2, 3, 4 months up to 2, 5, 15, over 15 years; Quadro 4 months; resignation at half; 8 calendar days (4 on resignation) for a worker meeting the old-age pension requirements (role old_age_pension_eligible); from the next 16th or 1st; indemnity in the TFR base.
    

## Raw data

The contract file this page is generated from: [`agreement/gas-acqua-utilitalia.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/gas-acqua-utilitalia.json).

## Usage example

```python
--8<-- "docs/examples/agreement/gas-acqua-utilitalia/example.py"
```
