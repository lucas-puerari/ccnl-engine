# CCNL per i lavoratori delle Banche di Credito Cooperativo, Casse Rurali ed Artigiane

| | |
|---|---|
| **CNEL code** | `J271` |
| **Sector** | credito |
| **Family** | `credito` |
| **Tax sector** | `credito` |
| **Last renewal** | 2024-07-09 |
| **Workers** | 36,344 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 20 of 127 |

[← Contracts index](index.md)

??? note "Signatories"
    - Federcasse
    - FABI
    - FIRST-CISL
    - FISAC-CGIL
    - UGL Credito
    - UILCA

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
| **Rule provenance** | 43 verified / 9 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-09 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-14 | claude-opus-5-5 (ai) | corrected |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-10 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-10-14: claude-opus-5-5"
    **Scope:** Second review of the credito group: stipendio of the eleven levels in the three tranches, scatti, number of monthly payments, against the testo coordinato signed on 19 December 2024.

    - The 33 stipendi match Allegato A (p. 149) except two 2026 values, one cent off: 3ª Area 1° livello 2742.35 corrected to 2742.34, 2ª Area 2° livello 2572.10 corrected to 2572.11.
    - 13 monthly payments: verified (Art. 46, tredicesima; no further monthly payment in the text).
    - Scatti: amounts match Allegato A; at most 8 for the 1st and 2nd level of the quadri, not 12: the 12 apply only to staff in service on 31 December 1997 (Art. 101). Corrected; the 1997 cohort is noted.
    - The FABI URL of the text no longer serves the PDF; the same signed text is cited from its Eutekne reproduction.
    - Not reviewed here: the hourly pay of Art. 114 (90.66% of one twelfth of the annual pay, divided by 160) and the overtime rates, which stay derived.

??? note "Review 2026-10-31: claude-opus-5-5"
    **Scope:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Art. 55 (p. 75) of the testo coordinato signed on 19.12.2024: the job and the whole pay are kept 6, 8, 12, one month per year up to 18, or 22 months by seniority, summing the absences of the 18 months before. The file kept 180 days of one illness: corrected to a cumulation over 18 months with ten seniority bands. The FABI copy cited before returns 404; the Eutekne copy of the same signed text is cited.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** Artt. 101 and 113 (PDF pp. 117, 128) of the testo coordinato of 19 December 2024, text layer.

    - Art. 101: 'al personale in servizio alla data del 31.12.1997, gli scatti di anzianità competono nel numero massimo di 12 più un ulteriore aumento periodico'; for the 3rd and 4th level 'resta confermato il numero complessivo di 9 scatti'. Art. 113: 12 for the aree professionali. Encoded as seniority_increments.in_service_cohort.

??? note "Review 2026-11-10: claude-opus-5-5"
    **Scope:** Art. 102, PDF p. 117: movement service, eligible levels, percentage and payment month.

    - 25 cumulative movement years; QD3/QD4 only; 90.66% of enumerated monthly items payable in the qualification month. The model uses caller-stated credited seniority and approximates the item base with run-chain monthly pay.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Art. 30 c. 1 derogation of art. 3 c. 3 (PDF p. 38), against the research of a separate model session.

    - The derogation follows the 18-month rule: the assumption is confirmed and the limitation closed.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:holiday], bands[1:rest_day], bands[2:day_shift], none.night_work.
    - Left out: bands[3:night_shift]: more night_shift bands the engine cannot tell apart; bands[4:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind bands applied by hand; none.sunday: skipped.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:holiday]: the bundle already has a holiday band; bands[1:rest_day]: the bundle already has a rest_day band; bands[2:day_shift]: the bundle already has a day_shift band; bands[3:night_shift]: more night_shift bands the engine cannot tell apart; bands[4:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind bands applied by hand; none.night_work: skipped; none.sunday: skipped.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** The trasferta allowance against the signed text.

    - The file had no travel allowance.

??? note "Review 2026-12-06: claude-opus-5-5"
    **Scope:** The INPS rates of credito and assicurazioni item by item against the statutes, the INPS table of 2012 and the INPS circulars 140/2012 and 70/2023 and msg. 59/2001.

    - INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.36% of D.I. 82761/2014 (parameters.solidarity_fund).

??? note "Review 2026-12-06: claude-opus-5-5"
    **Scope:** The scatti of artt. 100, 101, 112 and 113 and Allegato A punti 2, 3 and 5 against the signed testo coordinato, and the further increase of the 1997 cohort.

    - The scatti left out the importo ex ristrutturazione tabellare that artt. 100 and 112 (PDF pp. 115, 126) owe 'per ciascuno scatto di anzianità' (Allegato A punto 3, pp. 144-145): it is now part of each scatto.
    - SCATTI (artt. 101 and 113, Allegato A punto 5, testo coordinato of 19 December 2024, PDF pp. 115, 126 and 145, https://www.firstcisl.it/creditocooperativo/wp-content/uploads/sites/18/2025/10/20241219-CCNL-Federcasse-Testo-coordinato-AP-QD.pdf, sha256 3246e5ed065ca4a53d6369ff751e0b0314c86a8f7cdc685d588e8782dd01a429): at most 8 for the 1st and 2nd level of the quadri direttivi and for the aree professionali, 7 for the 3rd and 4th level of the quadri; 12 (9 for the 3rd and 4th level of the quadri) for the staff in service on 31 December 1997 (seniority_increments.in_service_cohort), read from the stated employment period. Each scatto carries the importo ex ristrutturazione tabellare (artt. 100 and 112, 'per ciascuno scatto di anzianità', Allegato A punto 3). The 1997 cohort is a closed historical group, so its residual items are stated by the caller (maintainer criterion of 2026-12-06 on rare and historical cases): the 'ulteriore aumento periodico' that artt. 101 and 113 grant 'più' the 12 scatti ('ULTERIORE SCATTO DOPO LA MATURAZIONE DEL 12°', 13 mensilità: 8.68 for the quadri direttivi and the 3a area, 7.35 for the 2a area 2nd level, 6.19 for the 1st level, 6.69 for the 1a area) is an IndividualElement with code 'ulteriore_aumento_periodico', not absorbable, on the extra months, from the month after the 12th scatto matures; the scatti matured before the triennial cadence of 2001 and the 30-month scatto in progress at that change are stated through SeniorityFact.earned. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'dopo la maturazione del 12°' gives no further wait, so the increase is due from the month after the 12th scatto matures, not one more cadence later; a quadro of the 3rd or 4th level (9 scatti by art. 101) is owed it when the 12th scatto matured before the promotion, which is why Allegato A lists those levels.

??? note "Review 2026-12-06: claude-opus-5-5"
    **Scope:** The loyalty award of art. 102 against the signed testo coordinato: the enumerated base and the service in the movement.

    - The award was valued on the whole monthly chain, any caller element included, and counted the service of the scatti.
    - LOYALTY AWARD (art. 102, testo coordinato of 19 December 2024, PDF p. 116, https://www.firstcisl.it/creditocooperativo/wp-content/uploads/sites/18/2025/10/20241219-CCNL-Federcasse-Testo-coordinato-AP-QD.pdf, sha256 3246e5ed065ca4a53d6369ff751e0b0314c86a8f7cdc685d588e8782dd01a429): 'Al compimento dei 25 anni di anzianità di servizio complessivamente maturati nel movimento, ai quadri direttivi di 3° e 4° livello' 90.66% of one month of the enumerated items, paid 'nel mese di maturazione' (parameters.loyalty_premium). The base is the stipendio and the scatti of the chain (the importo ex ristrutturazione included) and only the allowances the caller states under the codes of base_allowances: 'assegno_ex_differenza_valore_scatto' and 'assegno_ex_differenza_tabelle' (art. 45, ad personam for the staff in service on 31 December 2000), 'speciale_indennita_vice_direttore' and 'indennita_preposto_succursale' (Allegato A punti 7 and 8), 'ulteriore_aumento_periodico' (a scatto); any other element, a superminimo included, stays out. The service in the movement is SeniorityFact.career_months when stated (service_basis 'career'), else the recognised service of Employment.seniority. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'complessivamente' sums the service at every BCC and Cassa Rurale, breaks included, which the caller states in the career months. Explicit text: the award is owed only to a quadro of the 3rd or 4th level in the month of the 25th year; a later promotion does not pay it.

??? note "Review 2026-12-11: claude-opus-5-5"
    **Scope:** Art. 83-85, CCNL Federcasse coordinated text of 19 December 2024, PDF pp. 101-103.

    - Art. 84 sets the dismissal notice by ground (invalidity, justified reason, retirement), area and service; art. 85 the resignation notice by area.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime of the quadri direttivi: Artt. 98 e 128 and Art. 98, PDF pages 113, 114, 138 and 113 (page images read).

    - The four levels of the quadri direttivi took the overtime of the aree professionali, hour and premium, and the premiums of the ordinary hours on a holiday, a rest day or a Sunday, which stand in the same part of the text.
    - Past the normal hours of a working day nothing is due; the hours of a holiday, a rest day or a Saturday are stated only when they are not given back with time off, and are paid without a premium. A Sunday with the weekly rest on another day has been given back.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime and holiday work of the aree professionali: artt. 126, 127 and 128, PDF p. 136, 137 and 138 (page images).

    - Overtime on a free Saturday took the 25% of a weekday: art. 128 has 30%. The 30% stood on the holidays, for which the article has no such rate: 25%, one premium for the day and the overtime.
    - Ordinary hours on the weekly rest day took the 25% alone: art. 127 gives the time off 'oltre che al compenso di cui all'art. 128', which is the hour with the 25%.
    - The bands were read from a secondary table: now from the signed text. 25%, 55% and 65% match.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `QD4` | Executive Managers - 4th pay level | € 5,160.06 | 2026-01-01 |
| `QD3` | Executive Managers - 3rd pay level | € 4,396.88 | 2026-01-01 |
| `QD2` | Executive Managers - 2nd pay level | € 3,965.48 | 2026-01-01 |
| `QD1` | Executive Managers - 1st pay level | € 3,743.21 | 2026-01-01 |
| `3AP4` | 3rd Professional Area - 4th pay level | € 3,341.90 | 2026-01-01 |
| `3AP3` | 3rd Professional Area - 3rd pay level | € 3,059.49 | 2026-01-01 |
| `3AP2` | 3rd Professional Area - 2nd pay level | € 2,890.41 | 2026-01-01 |
| `3AP1` | 3rd Professional Area - 1st pay level | € 2,742.34 | 2026-01-01 |
| `2AP2` | 2nd Professional Area - 2nd pay level | € 2,572.11 | 2026-01-01 |
| `2AP1` | 2nd Professional Area - 1st pay level | € 2,406.80 | 2026-01-01 |
| `1AP` | 1st Professional Area - single level | € 2,241.53 | 2026-01-01 |

## Seniority increments

**Cadence:** every 36 months

**Maximum:** 8 increments

| Level | Increment (monthly) |
|---|---:|
| `QD4` | € 109.61 |
| `QD3` | € 109.61 |
| `QD2` | € 49.54 |
| `QD1` | € 49.54 |
| `3AP4` | € 49.54 |
| `3AP3` | € 49.54 |
| `3AP2` | € 49.54 |
| `3AP1` | € 49.54 |
| `2AP2` | € 42.40 |
| `2AP1` | € 34.66 |
| `1AP` | € 23.99 |

## Apprenticeship

**terza_area** (type: `under_classification`)

Destination levels: `3AP1`, `3AP2`, `3AP3`, `3AP4`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 18 | not applicable | 1 |
| 18 | end of track | not applicable | 0 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://apilavoro.eutekne.it/v1/notizie/allegato/f571390d-5db7-457d-bde1-59ed2112e1e9/CCNL%2009.07.2024.pdf/download | altro | 2024-07-09 | [↗](https://apilavoro.eutekne.it/v1/notizie/allegato/f571390d-5db7-457d-bde1-59ed2112e1e9/CCNL%2009.07.2024.pdf/download) |
| https://www.fabi.it/wp-content/uploads/2025/01/CCNL-BCC-testo-coordinato-19-dicembre-2024.pdf | altro | 2024-07-09 | [↗](https://www.fabi.it/wp-content/uploads/2025/01/CCNL-BCC-testo-coordinato-19-dicembre-2024.pdf) |
| https://www.kitech.it/tabelle-retributive/banche-credito-cooperativo/ | tabella_retributiva | 2024-07-09 | [↗](https://www.kitech.it/tabelle-retributive/banche-credito-cooperativo/) |

??? note "Coverage notes"
    Salary model is conglobated (stipendio per Art. 112 replaces paga base + scala mobile + EDR + other components). Modelled as base_salary with fixed_allowances: [].
    
    First period valid_from set to 2024-09-01 (first tranche date per Allegato A). Pre-tranche salaries belong to the previous CCNL and are not modelled.
    
    Seniority (Art. 113): first scatto after 4 years (48 months), then every 36 months; maximum 8 scatti for the Aree Professionali and the 1st and 2nd level of the Quadri Direttivi, 7 for the 3rd and 4th level (Art. 101), via maximum_count_by_level; each scatto includes the importo ex ristrutturazione tabellare of artt. 100 and 112 (review of 2026-12-06); 12 (9) only for the staff in service on 31 December 1997 (review of 2026-10-30).
    
    Apprenticeship (Art. 30) modelled for destination levels 3AP1-3AP4: months 0-18 one level below the destination, then the destination level. The Art. 3 comma 3 derogation keeps the same 18-month steps: 'le lavoratrici e/o i lavoratori di cui all'art. 3, comma 3, primo alinea del presente contratto sono inquadrati, per i primi diciotto mesi di apprendistato, nel primo livello retributivo della 2a area professionale e, per gli ulteriori diciotto mesi, al secondo livello retributivo della 2a area professionale' (CCNL 9 luglio 2024, art. 30 c. 1, PDF p. 38, https://apilavoro.eutekne.it/v1/notizie/allegato/f571390d-5db7-457d-bde1-59ed2112e1e9/CCNL%2009.07.2024.pdf/download, sha256 of the copy read 7e8c9343708f1005d92eb72a72e0af2f84a8a4e0b40378be80001bf9ff675f4d; the server returns copies with different hashes).
    
    Hourly divisor 160 in both periods per Art. 114 (rounding down to the nearest multiple of 5): 37.5h x 52 / 12 = 162.5 → 160 (pre-July 2025); 37h x 52 / 12 = 160.33 → 160 (from July 2025, Art. 118).
    
    Workers covered: approximately 36,000 (Federcasse / Banche di Credito Cooperativo, Casse Rurali ed Artigiane). Agreement signed 2024-07-09; valid until 2025-12-31 per Art. 9.
    
    INPS rates from 2026-credito.json (same sector as bancari-abi). IRPEF 2026 brackets applied (L. 199/2025).
    
    APPRENTICE SENIORITY (Art. 30 - Apprendistato professionalizzante, punto 4 Anzianità, p. 39): no increment during the apprenticeship; half of it counts for the increments when the employment continues, which the caller states in Employment.seniority.
    
    INPS RATES (credito e assicurazioni, contribution/2026/credito.json): no INPS table of the 2026 employee rates of the sector is published; the rates are kept as derived item by item from the statutes, by maintainer decision of 2026-12-06: IVS 33.00 (23.81 employer, 9.19 worker, plus the 1% of D.L. 384/1992 art. 3-ter above the first band), NASpI 1.31 + 0.30 (L. 92/2012 art. 2 c. 25, L. 845/1978 art. 25; INPS circ. 140/2012), Fondo di garanzia TFR 0.20 (L. 297/1982 art. 2, D.Lgs. 80/1992 art. 4; INPS circ. 70/2023), CUAF 2.48 less the exemptions of L. 388/2000 art. 120 (0.80) and L. 266/2005 art. 1 c. 361-362 (1.00) = 0.68, maternità 0.46, malattia 2.55 for the operai: employer 26.76, operai 29.31. The INPS table of 2012 (CSC 6.01.01, 6.01.02, 6.02.01) and the INPS open-data table of 2013 give the same totals. Resting only on the derivation: the IVS split, the gross CUAF 2.48, the maternità 0.46 and the malattia 2.55. The solidarity fund is outside the rate: 0.36% of D.I. 82761/2014 (parameters.solidarity_fund).
    
    SCATTI (artt. 101 and 113, Allegato A punto 5, testo coordinato of 19 December 2024, PDF pp. 115, 126 and 145, https://www.firstcisl.it/creditocooperativo/wp-content/uploads/sites/18/2025/10/20241219-CCNL-Federcasse-Testo-coordinato-AP-QD.pdf, sha256 3246e5ed065ca4a53d6369ff751e0b0314c86a8f7cdc685d588e8782dd01a429): at most 8 for the 1st and 2nd level of the quadri direttivi and for the aree professionali, 7 for the 3rd and 4th level of the quadri; 12 (9 for the 3rd and 4th level of the quadri) for the staff in service on 31 December 1997 (seniority_increments.in_service_cohort), read from the stated employment period. Each scatto carries the importo ex ristrutturazione tabellare (artt. 100 and 112, 'per ciascuno scatto di anzianità', Allegato A punto 3). The 1997 cohort is a closed historical group, so its residual items are stated by the caller (maintainer criterion of 2026-12-06 on rare and historical cases): the 'ulteriore aumento periodico' that artt. 101 and 113 grant 'più' the 12 scatti ('ULTERIORE SCATTO DOPO LA MATURAZIONE DEL 12°', 13 mensilità: 8.68 for the quadri direttivi and the 3a area, 7.35 for the 2a area 2nd level, 6.19 for the 1st level, 6.69 for the 1a area) is an IndividualElement with code 'ulteriore_aumento_periodico', not absorbable, on the extra months, from the month after the 12th scatto matures; the scatti matured before the triennial cadence of 2001 and the 30-month scatto in progress at that change are stated through SeniorityFact.earned. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'dopo la maturazione del 12°' gives no further wait, so the increase is due from the month after the 12th scatto matures, not one more cadence later; a quadro of the 3rd or 4th level (9 scatti by art. 101) is owed it when the 12th scatto matured before the promotion, which is why Allegato A lists those levels.
    
    LOYALTY AWARD (art. 102, testo coordinato of 19 December 2024, PDF p. 116, https://www.firstcisl.it/creditocooperativo/wp-content/uploads/sites/18/2025/10/20241219-CCNL-Federcasse-Testo-coordinato-AP-QD.pdf, sha256 3246e5ed065ca4a53d6369ff751e0b0314c86a8f7cdc685d588e8782dd01a429): 'Al compimento dei 25 anni di anzianità di servizio complessivamente maturati nel movimento, ai quadri direttivi di 3° e 4° livello' 90.66% of one month of the enumerated items, paid 'nel mese di maturazione' (parameters.loyalty_premium). The base is the stipendio and the scatti of the chain (the importo ex ristrutturazione included) and only the allowances the caller states under the codes of base_allowances: 'assegno_ex_differenza_valore_scatto' and 'assegno_ex_differenza_tabelle' (art. 45, ad personam for the staff in service on 31 December 2000), 'speciale_indennita_vice_direttore' and 'indennita_preposto_succursale' (Allegato A punti 7 and 8), 'ulteriore_aumento_periodico' (a scatto); any other element, a superminimo included, stays out. The service in the movement is SeniorityFact.career_months when stated (service_basis 'career'), else the recognised service of Employment.seniority. Maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'complessivamente' sums the service at every BCC and Cassa Rurale, breaks included, which the caller states in the career months. Explicit text: the award is owed only to a quadro of the 3rd or 4th level in the month of the 25th year; a later promotion does not pay it.
    

## Raw data

The contract file this page is generated from: [`agreement/bcc-credito-cooperativo.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/bcc-credito-cooperativo.json).

## Usage example

```python
--8<-- "docs/examples/agreement/bcc-credito-cooperativo/example.py"
```
