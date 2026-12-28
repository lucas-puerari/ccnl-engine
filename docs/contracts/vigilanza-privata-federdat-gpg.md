# CCNL Vigilanza Privata e Servizi Fiduciari FEDERDAT — GPG

| | |
|---|---|
| **CNEL code** | `HV51` |
| **Sector** | vigilanza privata — guardie particolari giurate (GPG) |
| **Family** | `vigilanza` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2026-07-09 |
| **Workers** | 596 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 15 of 120 |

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

2 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 34 verified / 3 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-07-09 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2026-12-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-13 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |

??? note "Review 2026-11-06: claude-opus-5-5"
    **Scope:** FEDERDAT CCNL of 4 May 2023 (CNEL 167336) and of 9 July 2026 (CNEL 245848): artt. 102/119 pay (p. 63, page images), 124 seniority (p. 64), 86/103 sickness (pp. 51), 32-33 apprenticeship, 4 validity.

    - The file held the HV17 tables (six tranches 2023-2026): FEDERDAT pays one table from May 2023 and the renewal's two from July and December 2026.
    - Six increments, not ten; sickness 100% days 1-3, 75% days 4-20, 100% from day 21 (the file had 75% throughout).

??? note "Review 2026-11-06: claude-opus-5-5"
    **Scope:** Apprentice seniority: artt. 32, 123-124 and 157 of the CCNL of 9 July 2026 (pp. 23, 64, 76, OCR).

    - Apprentices accrue the level increments in full: art. 32 c. 1 (p. 23 of the CCNL of 9 July 2026) sets their pay 'in applicazione del principio di parità di trattamento' (no percentage), art. 123 (p. 64) counts seniority 'dal giorno in cui il lavoratore inizia di fatto la prestazione lavorativa nell'Istituto, quali che siano le mansioni', and the six triennial increments are fixed per level (art. 124; art. 157 for the servizi fiduciari).

??? note "Review 2026-11-13: claude-opus-5-5"
    **Scope:** Arts. 21 and 64 of the renewal of 9 July 2026 (CNEL 245848, PDF pp. 16, 34-35) and arts. 21 and 48 of the text of 4 May 2023 (CNEL 167336, PDF pp. 17, 34), scanned pages read on the images.

    - Added health_funds ebilav (0,20% + 0,10%, alternative 25 EUR) and ebilav_sanitario (12 EUR, alternative 15 EUR), the same HV51 clauses as the FEDERDAT SF file; the substitutes are paid on the 14 monthly payments of this file.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Comporto over the calendar year and paid days, against the research of a separate model session; quotes checked on the source.

    - Comporto of 240 days over the calendar year; pay ends after 180 days.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[2:sunday], bands[3:holiday], none.shift_work.
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[4:rest_day]: more rest_day bands the engine cannot tell apart; bands[5:rest_day]: more rest_day bands the engine cannot tell apart; travel: kind share applied by hand.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Arts. 104, 105, 111 and 82 of the CCNL of 4 May 2023 (CNEL 167336) and arts. 100, 121 of the renewal of 9 July 2026 (CNEL 245848), read from the OCR of the scans by sha256.

    - Extended the Sunday and holiday bands to June 2023; added the daily night allowance by service and the travel share.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256.

    - Sourced: parameters.accrual_rule.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed.

    - The sickness transformation called the 240-day comporto of art. 105 unmodelled; comporto_calendar_year with max_duration_days 240 holds it. The 300 days of one illness stay unmodelled.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 135 of the CCNL of 9 July 2026 and art. 118 of the CCNL of 4 May 2023 (PDF p. 67 of each, page images): the notice of the guards.

    - The clause was left out because point c) names only the Quadro and the first level; the levels it does not name keep the last term they have.
    - The texts of 2023 and 2026 print the same terms.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** The notice article read a second time by an independent reader, and the clauses outside it that touch the notice (page images).

    - The terms agree with the second reading.
    - The coverage did not name the ferie during a dismissal notice nor the dismissal past the comporto without notice, nor the end after 180 days without the decree or the licence.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime: art. 128, PDF p. 65 (page image); art. 111 of the CCNL of 2023, p. 65 (OCR).

    - Overtime on a holiday was 35%: 40%.
    - Overtime on a weekday at night had no rate and was refused: 30%.
    - 30%, 35% on the rest day and 40% on the night of a holiday match.
    - Not modelled: the 50% of art. 84 when the institute does not give the union the overtime data.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The months the quattordicesima accrues over, its pay and its day of payment, Art. 129 - Tredicesima e quattordicesima, p. 65 (page image).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.
    - The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June.
    - Added the day of payment of the same clause, by 15 July: a year plan paid it in June.

??? note "Review 2026-12-24: gpt-6-sol"
    **Scope:** Blind reading of the clause by a separate model on the OCR text of p. 65 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the clause names the twelve months, 1 July to 30 June.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.
    - Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same.
    - MATCH: paid by 15 July.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Livello Q (Quadro) | € 2,434.74 | 2026-12-01 |
| `I` | Livello I | € 2,086.89 | 2026-12-01 |
| `II` | Livello II | € 1,946.09 | 2026-12-01 |
| `III` | Livello III | € 1,723.31 | 2026-12-01 |
| `IV` | Livello IV | € 1,528.88 | 2026-12-01 |
| `V` | Livello V | € 1,450.44 | 2026-12-01 |
| `VI` | Livello VI (convenzionale) | € 1,350.44 | 2026-12-01 |

## Seniority increments

**Cadence:** every 36 months

**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `VI` | € 19.66 |
| `V` | € 20.52 |
| `IV` | € 21.13 |
| `III` | € 22.46 |
| `II` | € 23.83 |
| `I` | € 26.12 |
| `Q` | € 31.30 |

## Apprenticeship

**professionalizzante** (type: `percentage`)

Destination levels: `VI`, `V`, `IV`, `III`, `II`, `I`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | end of track | 1.00 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "vigilanza-privata-federdat-gpg/leave_days_by_rota · leave · impact yes · resolved"
    LEAVE (Art. 89, 2026 text): 25 days with the 5+1 rota, 23 with 6+1+1, 22 with 5+2, read by Employment.rota; without it the 25 days of the 5+1 rota.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: leave_rules.rota_annual_days with Employment.rota, read on 2026-11-06.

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
    CCNL FEDERDAT (CNEL HV51), guardie particolari giurate. Conglobated pay, 14 months, hourly divisor 173, daily 26. The CCNL of 4 May 2023 pays one table (art. 102) until the renewal of 9 July 2026, in force 'da luglio 2026' (art. 4: read as 1 July), whose art. 119 gives the amounts in force and those of December 2026. The pay tables of the main CCNL (HV17) the file held before are those of vigilanza-privata-assiv.
    
    APPRENTICESHIP (Art. 32, 2026 text): 'La retribuzione, l'inquadramento e l'orario di lavoro dell'apprendista sono disciplinati [...] in applicazione del principio di parità di trattamento': modelled as 100% of the level; three years at most (art. 33).
    
    COMPORTO AND PAID DAYS (Artt. 101 and 105 (CNEL archive, PDF in base64), PDF p. 51, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/245848, sha256 6a3c337847f6be1a3bae390eff58b7d95b9ec2f7a21d79130cb6ae1519de3a29): 'ha diritto alla normale retribuzione netta mensile [...] per un periodo massimo di 180 giorni'; 'ha diritto alla conservazione del posto di lavoro per i seguenti periodi: - fino a 240 (duecentoquaranta) giorni di malattia riferibile a più episodi morbosi, nell'arco di un anno solare'. Modelled as sickness_rules.comporto_calendar_year with max_duration_days 240; day_bands end the pay on day 180 (day 181 on at 0) of the relapse chain.
    
    TERMINATION NOTICE (art. 135 of the CCNL of 9 July 2026): Quadro and level I 2, 3, 4 months up to 5, up to 10, over 10 years; II 1 month; III to VI 15 days. Point c) names no term over ten years for levels II to VI: they keep the one before it. From the next 1st or 16th, the same for resignation.
    
    TERMINATION NOTICE, special cases not read: 'le ferie non possono essere concesse durante il periodo di preavviso di licenziamento' (art. 89, p. 46), which the caller keeps to; past the comporto the employer may dismiss 'senza obbligo di preavviso' (p. 52): the run pays the notice there too, since art. 2110 c. 2 c.c. lets the employer withdraw 'a norma dell'art. 2118', the article of the notice (worker-favourable reading); 180 days without the decree of guard or the licence end the employment 'senza preavviso o indennità sostitutiva' (art. 132, p. 66): the employer then requests no NoticeIndemnityEvent.
    

## Raw data

The contract file this page is generated from: [`agreement/vigilanza-privata-federdat-gpg.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/vigilanza-privata-federdat-gpg.json).

## Usage example

```python
--8<-- "docs/examples/agreement/vigilanza-privata-federdat-gpg/example.py"
```
