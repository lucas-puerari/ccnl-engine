# CCNL Vigilanza Privata e Servizi Fiduciari FEDERDAT — SF

| | |
|---|---|
| **CNEL code** | `HV51` |
| **Sector** | vigilanza privata — servizi fiduciari (SF) |
| **Family** | `vigilanza` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2026-07-09 |
| **Workers** | 596 |
| **Ruleset version** | `2026.1` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 10 of 87 |

[← Contracts index](index.md)

??? note "Signatories"
    - FEDERDAT
    - CIU Unionquadri
    - FLAITS
    - CONSIL
    - CONFIAL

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

4 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 31 verified / 0 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-07-09 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-12-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-10 | claude-opus-5-5 (ai) | corrected |
| 2026-11-13 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-06: claude-opus-5-5"
    **Scope:** FEDERDAT CCNL of 4 May 2023 (CNEL 167336) and of 9 July 2026 (CNEL 245848), servizi fiduciari: artt. 139-141/156-158 pay, seniority, 13th (pp. 76-77, page images), 126/143 overtime (p. 72), 134/151 ferie (p. 74), 86/103 sickness (p. 51), 32 apprenticeship.

    - New file: the servizi fiduciari of the FEDERDAT CCNL had no ruleset (the old federdat-sf file held the HV17 tables, now vigilanza-privata-assiv-sf).

??? note "Review 2026-11-06: claude-opus-5-5"
    **Scope:** Apprentice seniority: artt. 32, 123-124 and 157 of the CCNL of 9 July 2026 (pp. 23, 64, 76, OCR).

    - Apprentices accrue the level increments in full: art. 32 c. 1 (p. 23 of the CCNL of 9 July 2026) sets their pay 'in applicazione del principio di parità di trattamento' (no percentage), art. 123 (p. 64) counts seniority 'dal giorno in cui il lavoratore inizia di fatto la prestazione lavorativa nell'Istituto, quali che siano le mansioni', and the six triennial increments are fixed per level (art. 124; art. 157 for the servizi fiduciari).

??? note "Review 2026-11-10: claude-opus-5-5"
    **Scope:** 2023 level F classification and pay (pp. 69-70, 76); 2026 renewal table (p. 76).

    - The 2023 table pays F 865.68; the 2026 renewal omits F without printing a transition.

??? note "Review 2026-11-13: claude-opus-5-5"
    **Scope:** Arts. 21 and 64 of the renewal of 9 July 2026 (CNEL 245848, PDF pp. 16, 34-35) and arts. 21 and 48 of the text of 4 May 2023 (CNEL 167336, PDF pp. 17, 34), scanned pages read on the images.

    - Added health_funds ebilav (0,20% + 0,10%, alternative 25 EUR) and ebilav_sanitario (12 EUR, alternative 15 EUR); limitation health_and_bilateral_funds replaced by the narrower federdat_sf_fund_substitutes_fourteen.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Comporto over the calendar year and paid days, against the research of a separate model session; quotes checked on the source.

    - Comporto of 240 days over the calendar year; pay ends after 180 days.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.
    - Left out: none.night_work: skipped; none.shift_work: skipped.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256.

    - Sourced: parameters.accrual_rule.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, none.night_work, none.shift_work.
    - Left out: travel: kind expenses_only applied by hand.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Review 2026-12-07: claude-opus-5-5"
    **Scope:** Art. 156 table from July 2026 and the end of level F, art. 143 ordinary-hour premiums, arts. 21 and 64 fund substitutes, on the page images of the CNEL scan.

    - Art. 156 (PDF p. 76): A-E 2003.05 / 1822.65 / 1534.00 / 1281.43 / 1188.57 in force from July 2026, 2032.24 / 1849.18 / 1556.29 / 1300.00 / 1207.14 from December 2026, as encoded; no F row.
    - Level F ends on 30 June 2026: a former F in the first months of D duties is classified E.
    - Art. 143 (PDF p. 72): Sunday night 50% and sixth-day 10% added as bands.
    - Arts. 21 and 64 (PDF pp. 16, 34): the two elements are owed on 14 payments in a 13-payment section.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 164 of the CCNL of 9 July 2026 (PDF p. 80) and art. 147 of the CCNL of 4 May 2023 (PDF p. 80), both on the page image: the notice of the fiduciary services.

    - The notice was not encoded for want of a level F; the bundle has it (EUR 865.68 until June 2026) and the 2023 text gives it 15 days with C, D and E.
    - The two texts agree on every term: 15, 30 and 40 calendar days, from the middle or the end of the month, for both parties; arts. 124 (2023) and 141 (2026), p. 71, owe none during the probation.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - Level F has no table of this agreement, so it carries no increment.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A` | Livello A (servizi fiduciari) | € 2,032.24 | 2026-12-01 |
| `B` | Livello B (servizi fiduciari) | € 1,849.18 | 2026-12-01 |
| `C` | Livello C (servizi fiduciari) | € 1,556.29 | 2026-12-01 |
| `D` | Livello D (servizi fiduciari) | € 1,300.00 | 2026-12-01 |
| `E` | Livello E (servizi fiduciari) | € 1,207.14 | 2026-12-01 |
| `F` | Entry level F (fiduciary services, first 12 months on D duties) | € 865.68 | 2023-06-01 |

## Seniority increments

**Cadence:** every 36 months

**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 21.00 |
| `B` | € 19.00 |
| `C` | € 17.00 |
| `D` | € 15.00 |
| `E` | € 0.00 |

## Apprenticeship

**professionalizzante** (type: `percentage`)

Destination levels: `E`, `D`, `C`, `B`, `A`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | end of track | 1.00 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "vigilanza-privata-federdat-sf/level_f_transition_2026 · base_salary · impact yes · resolved"
    LEVEL F: the 2023 table pays level F until June 2026; the 2026 renewal (from July 2026) drops it from the table (art. 156) and the classification, and gives E to the months 13-24 of D duties. From July 2026 a run at F asks the caller to restate the level: E for the first 24 months of D duties, D after them.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): the F of the first 12 months of D duties is classified E from July 2026 (1188.57, 1207.14 from December 2026), the lowest level the 2026 table pays; the text prints no wage below E and keeps E as the step of months 13-24, so D for the first months would undo it. The level is stated by Employment.level_code; the F level ends on 30 June 2026 and a later run at F is rejected with the instruction to restate it.

!!! note "vigilanza-privata-federdat-sf/ordinary_hours_premiums · overtime · impact yes · resolved"
    ORDINARY HOURS (Art. 143): the premiums of 40% on ordinary Sunday and holiday work by day, 50% on Sunday and holiday work by night (SF_DOMENICA_NOTTURNO, SF_FESTIVO_NOTTURNO) and the indennità sesto giorno of 10% (SF_SESTO_GIORNO) are modelled as supplement bands.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07). The 50% of ordinary Sunday work by night is the band SF_DOMENICA_NOTTURNO (HolidayWorkEvent kind night_sunday), the 10% of the sixth day the band SF_SESTO_GIORNO (kind saturday_sixth_day), both on the hourly quota of art. 142 (normale retribuzione over 173). Maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): the sixth-day 10% is paid on each hour of the sixth day worked in the week and adds to the Sunday or holiday premium of the same hours.

!!! note "vigilanza-privata-federdat-sf/federdat_sf_fund_substitutes_fourteen · contractual_funds · impact yes · resolved"
    Arts. 21 and 64: the elements an employer owes when it does not pay EBILAV (25 EUR) or the health fund (15 EUR) are paid 'per 14 mensilità', while this section has 13 monthly payments (art. 158): the engine pays the fourteenth in twelfths on the regular runs.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): the clause owes the elements on 14 payments whatever the monthly payments of the section, so each regular run pays a twelfth of the fourteenth on top (alternative_extra_payments 1: 25 x 13/12 = 27.08 and 15 x 13/12 = 16.25 a month, the full element on the tredicesima), which also accrues it in proportion to the months served.

### Without monetary impact

!!! note ""
    COMPORTO OF ONE ILLNESS: up to 300 days of the same illness in the calendar year when certified as such before the 240 days; the engine ends the comporto at 240 days. The days past 180 are unpaid either way.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL Vigilanza privata e servizi fiduciari FEDERDAT, 9 luglio 2026 (archivio CNEL HV51, accordo 245848) | cnel | 2026-07-09 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/245848) |
| CCNL Vigilanza privata e servizi fiduciari FEDERDAT, 4 maggio 2023 (archivio CNEL HV51, accordo 167336) | cnel | 2023-05-04 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/167336) |

??? note "Coverage notes"
    CCNL FEDERDAT (CNEL HV51), servizi fiduciari. Conglobated pay, 13 months, hourly divisor 173, daily 26 on six days and 22 on five (Employment.full_time_week_days). The CCNL of 4 May 2023 pays one table (art. 139) until the renewal of 9 July 2026, in force 'da luglio 2026' (art. 4: read as 1 July), whose art. 156 gives the amounts in force and those of December 2026.
    
    APPRENTICESHIP (Art. 32, 2026 text): pay, classification and hours of the apprentice follow the CCNL 'in applicazione del principio di parità di trattamento': modelled as 100% of the level; three years at most (art. 33).
    
    SICKNESS COMPORTO (Art. 105): the job is kept for 240 days of several illnesses in a calendar year, 300 of one; the file keeps the 180 paid days.
    
    COMPORTO AND PAID DAYS (Artt. 101 and 105 (CNEL archive, PDF in base64), PDF p. 51, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/245848, sha256 6a3c337847f6be1a3bae390eff58b7d95b9ec2f7a21d79130cb6ae1519de3a29): 'ha diritto alla normale retribuzione netta mensile [...] per un periodo massimo di 180 giorni'; 'ha diritto alla conservazione del posto di lavoro per i seguenti periodi: - fino a 240 (duecentoquaranta) giorni di malattia riferibile a più episodi morbosi, nell'arco di un anno solare'. Modelled as sickness_rules.comporto_calendar_year with max_duration_days 240; day_bands end the pay on day 180 (day 181 on at 0) of the relapse chain.
    
    TERMINATION NOTICE (art. 164 of the CCNL of 9 July 2026): 15 calendar days for levels C, D and E (F until June 2026), 30 for B, 40 for A, at any service, the same for resignation; from the next 1st or 16th.
    

## Raw data

The contract file this page is generated from: [`agreement/vigilanza-privata-federdat-sf.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/vigilanza-privata-federdat-sf.json).

## Usage example

```python
--8<-- "docs/examples/agreement/vigilanza-privata-federdat-sf/example.py"
```
