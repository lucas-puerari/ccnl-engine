# CCNL Vetro (Industrie) — Settori Meccanizzati (Prime Lavorazioni)

| | |
|---|---|
| **CNEL code** | `B132` |
| **Sector** | vetro industria — settori meccanizzati |
| **Family** | `chimica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2026-04-09 |
| **Workers** | 28,035 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 3 of 96 |

[← Contracts index](index.md)

??? note "Signatories"
    - Assovetro
    - Filctem-CGIL
    - Femca-CISL
    - Uiltec-UIL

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

1 documented simplification(s) and 1 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🧑 Manual | How the values were read from the sources |
| **Rule provenance** | 411 verified / 1 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-04-09 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-07-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-09-17 | maintainer (human) | confirmed |
| 2026-10-12 | claude-opus-5-5 (ai) | flagged |
| 2026-11-13 | claude-opus-5-5 (ai) | corrected |
| 2026-11-13 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-17 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-09-17: maintainer"
    **Scope:** Whole file. The values checked were not recorded.

    - The review recorded no list of the documents it read.

??? note "Review 2026-10-12: claude-opus-5-5"
    **Scope:** File-level confidence against the provenance of its payable rules; no value re-read.

    - confidence was 'verified' while no payable rule is verified, 35 are assumed and the accrual rule is missing; the review of 2026-09-17 recorded neither the documents it read nor the values it checked. Confidence set to needs_review until the values are read in the signed text.

??? note "Review 2026-11-13: claude-opus-5-5"
    **Scope:** Signed tables of the renewal of 9 April 2026 (FILCTEM, PDF p. 3, scanned, read on the image) and art. TEM of the renewal (p. 16).

    - Added the minimums of October 2026, January 2027, June 2027 and July 2028; the January 2026 column matches the file; the Ipo of positions 2 and 3, never modelled, is now a limitation.

??? note "Review 2026-11-13: claude-opus-5-5"
    **Scope:** Tabella 'A' of the signed tables of 9 April 2026 (FILCTEM, p. 3) and art. 35 of the coordinated text (CNEL 135749, PDF p. 109), scanned pages read on the images.

    - Added the levels of positions 2 and 3 (Min. + Ipo); sourced the seniority increments from art. 35, which the renewals do not amend; limitations organizational_positions and seniority_assumed_constant removed.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256.

    - Sourced: parameters.accrual_rule.

??? note "Review 2026-12-04: claude-opus-5-5"
    **Scope:** Minimi of Tabella A (settori meccanizzati), Fonchim rates and the tredicesima: quotes located in the signed texts (CNEL 135749, 192160; rinnovo 9 April 2026; Fonchim scheda 25/03/2026) by sha256 and page.

    - 28 values equal to the signed texts; the 2023-2025 Tabella A read on the page image of the CCNL 21 May 2024 (CNEL 192160, p. 197).
    - Fonchim 1.75% from 2023: 1.50% plus the 0.25% insurance contribution of January 2022 (pp. 20-21).

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[2:holiday], bands[3:rest_day], bands[7:night_holiday_shift_compensatory_rest].
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:sunday]: more sunday bands the engine cannot tell apart; bands[6:sunday]: more sunday bands the engine cannot tell apart; bands[8:day_shift]: more day_shift bands the engine cannot tell apart; bands[9:day_shift]: more day_shift bands the engine cannot tell apart; bands[10:night_shift]: more night_shift bands the engine cannot tell apart; bands[11:night_shift]: more night_shift bands the engine cannot tell apart; travel: kind share applied by hand.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** The trasferta diaria against the signed text.

    - The file had no travel allowance.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Night and night-shift supplements of arts. 19-20 against the signed text.

    - The file had no night or shift band.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Overtime of art. 19 against the page image of the signed text (CNEL 135749, p. 91).

    - The file had no overtime band.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Tabelle B, B-bis, C and D as sub-sector levels (maintainer decision of 2026-12-05): minimums of every level and tranche against the signed tables 2023-2025 (text layer, pp. 5-6) and 2026-2028 (page images, pp. 3-4), EDR and superminimo footnotes, increments of art. 35 (CNEL 135749 pp. 110-111, page images) and the categories of the declaratorie (pp. 63-80, 161).

    - The file modelled Tabella A only; the tables B, C and D are added as levels of the sub-sectors trasformazione, trasformazione_vetro_piano, soffio and lampade_display, with Tabella A the main table of a run that states none.
    - Tabella B-bis has the amounts of Tabella B with the tranches of 1 April 2024 and 1 July 2025; the 2026 tables print one Tabella B, so the two sub-sectors share the amounts from 1 January 2026.
    - The tranches of 1 January 2027, 1 June 2027 and 1 July 2028 are read on the page images of the 2026 tables; each step is the level 1 step times the parameter of the level.
    - Art. 35 prints no increment for the levels 5A, 6A, 8A of Tabella B and 8A, 9A of Tabella C: recorded as the limitation subsector_a_levels_seniority.
    - Chapter XVII gives the lampade e display sector its own overtime percentages, not modelled: recorded as the limitation lampade_display_overtime.

??? note "Review 2026-12-06: claude-opus-5-5"
    **Scope:** Chapter XVII, art. 19 of the lampade e display (overtime, night, holiday and shift percentages, base, hours paid apart) and art. 15 and 23 (night and festivi), on the page images of CNEL 135749 pp. 159-160, 184-192 and of the text of 21 May 2024 (CNEL 192160) pp. 182-188. Art. 35 and the renewals of 2023 and 2026 searched for the increments of the A levels of Tabelle B and C.

    - The LD levels took the general art. 19 bands (18%, 22%, 30%, 50%, 55%, 65%, night 32%, night shift 43,34%); chapter XVII replaces them: modelled as the time supplements of the sub-sector lampade_display and the limitation lampade_display_overtime closed.
    - The 20% band names its base, minimo tabellare and contingenza; the other percentages are on points 1 and 2 of art. 25 'ove non diversamente previsto'.
    - No daytime holiday overtime rate is printed: 60% by the absorption clause; the night holiday overtime 65%.
    - Art. 15 defines the festivo by 'art. 21', the Festività of the former CCNL Lampade (art. 23 heading 'ex art. 21 CCNL Lampade'): the days of art. 23.
    - The 2024 text prints the same percentages (CNEL 192160 p. 188).
    - The weekly thresholds of OT_49 and OT_OLTRE_49 were 8 and 9, read by the engine as hours already worked in the week: a run stating weekly_hours_before paid every overtime hour at 30%. Corrected to 48 and 49 (the 49th hour and the following ones of art. 19).
    - Art. 35 searched again for the levels 5A, 6A, 8A (Tabella B) and 8A, 9A (Tabella C): no row in CNEL 135749 p. 110 nor CNEL 192160 p. 106, no clause in the renewals of 10 February 2023 (CNEL 165070) and 9 April 2026. Closed by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the next row up, the top row as cap; limitation subsector_a_levels_seniority removed.

??? note "Review 2026-12-06: claude-opus-5-5"
    **Scope:** The daily quota of an absence (art. 23, 28 and 40 of CNEL 135749, pp. 96, 100, 113, page images) and the fixed amount per night shift of art. 20 in the general sectors and in the lampade e display (CNEL 135749 pp. 93 and 191, CNEL 192160 pp. 88 and 189, renewal of 10 February 2023 p. 12, renewal of 9 April 2026). Art. 11 of chapter XVII (groups, pp. 161-162).

    - No absence rule: a daily quota of 1/26 by maintainer decision of 2026-12-06; the lampade e display quadri, impiegati and qualifiche speciali take the 1/25 of art. 28 (maintainer decision of 2026-12-06: the text is explicit, so the worker-favourable criterion does not apply), as absence_rules_by_category of the sub-sector.
    - The fixed amount per night shift of art. 20 was not modelled: added as a band on top of the night-shift percentage, 5,50 / 6,50 / 7,50 in the general sectors and 3,50 / 4,50 / 5,50 in the lampade e display.
    - The 25-day quota is derived on the Mondays to Saturdays, capped at the monthly pay, for a partial month and the sick days too; level LD_D, whose workers are impiegati or qualifiche speciali (both 1/25, the qualifiche speciali following the impiegati, pp. 161-162), is impiegato in the bundle.

??? note "Review 2026-12-11: claude-opus-5-5"
    **Scope:** Art. 52 sickness, coordinated CCNL Vetro (CNEL 135749), PDF pp. 121-123 (OCR).

    - Comporto 9/12/16 months over 36 by service; full pay, 70% and 50% bands; operai on net pay with paid waiting days, impiegati and intermedi on gross global pay.

??? note "Review 2026-12-17: claude-opus-5-5"
    **Scope:** Art. 73 and art. 11 of the coordinated text deposited at CNEL (192160) by sha256, OCR of pp. 40-41 and 148-151, for work_rules.notice.

    - Art. 73 bands of the first-working tables encoded as derived; the 2026 renewal not checked for art. 73; the other sectors' tables left missing.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Fonchim enrolment fee: the fund's manual for the employers 2026 (pp. 6-8), the scheda 'I costi' in force from 1 December 2026 (p. 1) and the circular 3/2026 (p. 1), against Capitolo III of the CCNL (pp. 20-21, page images).

    - The enrolment fee of Fonchim, 12 EUR of the employer and 4 of the worker, was not modelled; the fund charges it with the first contribution, the month after the joining.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 52 B) and C) of the coordinated text (CNEL 135749), page images 121-123: the seniority of the three treatments.

    - Corrected: 'fino a 3 anni compiuti', 'oltre 3 anni e fino a 6 anni compiuti' and 'oltre 6 anni': 37 and 73 to 36 and 72 months.
    - The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 11 of the coordinated text of the 2023 renewal (PDF pp. 40, 44-57), the table of the categories and their declaratorie, read on the page image.

    - Art. 11, table: E is 'I-O', E2, D and D2 'I-QS-O'; the file reserved the four positions to operai, so an impiegato was refused.
    - Checked and kept: F, E3 and D3 ('O'), C2, B and B2 ('I'), A and A2 ('Q'); the levels of the tables B, C and D.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The Sunday of a worker who rests on another day: arts. 19 (PDF p. 86), 20 (PDF p. 88) and 22 (PDF p. 90).

    - The overtime on the Sunday of who rests on another day was paid as festive overtime, 65%. Art. 19 counts as festive the Sunday 'senza riposo compensativo' only: out of the shifts the rate of a weekday, 18%, 22% and 30%, at night 50%; in the shifts 38%, at night 58%, the higher premium absorbing the lower.
    - The ordinary hours of that Sunday had no rate and stopped the run: 10%, and 38% in shifts.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `LD_A` | Tabella D (lampade e display), livello A | € 2,613.65 | 2028-07-01 |
| `LD_B` | Tabella D (lampade e display), livello B | € 2,347.03 | 2028-07-01 |
| `LD_C` | Tabella D (lampade e display), livello C | € 2,120.01 | 2028-07-01 |
| `LD_D` | Tabella D (lampade e display), livello D | € 1,899.12 | 2028-07-01 |
| `LD_E` | Tabella D (lampade e display), livello E | € 1,828.98 | 2028-07-01 |
| `LD_F` | Tabella D (lampade e display), livello F | € 1,697.52 | 2028-07-01 |
| `LD_G` | Tabella D (lampade e display), livello G | € 1,543.99 | 2028-07-01 |
| `LD_H` | Tabella D (lampade e display), livello H | € 1,452.32 | 2028-07-01 |
| `LD_I` | Tabella D (lampade e display), livello I | € 1,410.14 | 2028-07-01 |
| `LD_L` | Tabella D (lampade e display), livello L | € 1,230.28 | 2028-07-01 |
| `SO_9A` | Tabella C (soffio, mano e semiautomatiche), livello 9A | € 2,636.40 | 2028-07-01 |
| `SO_9` | Tabella C (soffio, mano e semiautomatiche), livello 9 | € 2,560.08 | 2028-07-01 |
| `SO_8A` | Tabella C (soffio, mano e semiautomatiche), livello 8A | € 2,306.05 | 2028-07-01 |
| `SO_8` | Tabella C (soffio, mano e semiautomatiche), livello 8 | € 2,282.43 | 2028-07-01 |
| `SO_7` | Tabella C (soffio, mano e semiautomatiche), livello 7 | € 2,001.65 | 2028-07-01 |
| `SO_6` | Tabella C (soffio, mano e semiautomatiche), livello 6 | € 1,886.99 | 2028-07-01 |
| `SO_5` | Tabella C (soffio, mano e semiautomatiche), livello 5 | € 1,720.39 | 2028-07-01 |
| `SO_4` | Tabella C (soffio, mano e semiautomatiche), livello 4 | € 1,582.26 | 2028-07-01 |
| `SO_3` | Tabella C (soffio, mano e semiautomatiche), livello 3 | € 1,477.63 | 2028-07-01 |
| `SO_2` | Tabella C (soffio, mano e semiautomatiche), livello 2 | € 1,376.34 | 2028-07-01 |
| `SO_1` | Tabella C (soffio, mano e semiautomatiche), livello 1 | € 1,274.31 | 2028-07-01 |
| `TR_8A` | Tabella B (trasformazione), livello 8A | € 2,636.40 | 2028-07-01 |
| `TR_8` | Tabella B (trasformazione), livello 8 | € 2,560.08 | 2028-07-01 |
| `TR_7` | Tabella B (trasformazione), livello 7 | € 2,282.43 | 2028-07-01 |
| `TR_6A` | Tabella B (trasformazione), livello 6A | € 2,051.41 | 2028-07-01 |
| `TR_6` | Tabella B (trasformazione), livello 6 | € 2,001.65 | 2028-07-01 |
| `TR_5A` | Tabella B (trasformazione), livello 5A | € 1,937.01 | 2028-07-01 |
| `TR_5` | Tabella B (trasformazione), livello 5 | € 1,872.45 | 2028-07-01 |
| `TR_4` | Tabella B (trasformazione), livello 4 | € 1,707.06 | 2028-07-01 |
| `TR_3` | Tabella B (trasformazione), livello 3 | € 1,592.70 | 2028-07-01 |
| `TR_2` | Tabella B (trasformazione), livello 2 | € 1,428.38 | 2028-07-01 |
| `TR_1` | Tabella B (trasformazione), livello 1 | € 1,274.31 | 2028-07-01 |
| `A2` | Livello A, posizione organizzativa 2 | € 3,168.65 | 2028-07-01 |
| `A` | Livello A — base | € 3,092.19 | 2028-07-01 |
| `B2` | Livello B, posizione organizzativa 2 | € 2,882.39 | 2028-07-01 |
| `B` | Livello B — base | € 2,810.56 | 2028-07-01 |
| `C2` | Livello C, posizione organizzativa 2 | € 2,574.94 | 2028-07-01 |
| `C` | Livello C — base | € 2,523.93 | 2028-07-01 |
| `D3` | Livello D, posizione organizzativa 3 | € 2,458.76 | 2028-07-01 |
| `D2` | Livello D, posizione organizzativa 2 | € 2,394.21 | 2028-07-01 |
| `D` | Livello D — base | € 2,225.92 | 2028-07-01 |
| `E3` | Livello E, posizione organizzativa 3 | € 2,154.87 | 2028-07-01 |
| `E2` | Livello E, posizione organizzativa 2 | € 2,109.83 | 2028-07-01 |
| `E` | Livello E — base | € 1,943.33 | 2028-07-01 |
| `F` | Livello F — base | € 1,792.09 | 2028-07-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 17.56 |
| `B` | € 16.53 |
| `C` | € 14.98 |
| `D` | € 12.91 |
| `E` | € 10.33 |
| `F` | € 8.26 |
| `E2` | € 12.39 |
| `E3` | € 12.39 |
| `D2` | € 13.94 |
| `D3` | € 13.94 |
| `C2` | € 14.98 |
| `B2` | € 16.53 |
| `A2` | € 17.56 |
| `TR_1` | € 8.26 |
| `TR_2` | € 10.33 |
| `TR_3` | € 12.39 |
| `TR_4` | € 12.91 |
| `TR_5` | € 13.94 |
| `TR_5A` | € 14.98 |
| `TR_6` | € 14.98 |
| `TR_6A` | € 16.53 |
| `TR_7` | € 16.53 |
| `TR_8` | € 17.56 |
| `TR_8A` | € 17.56 |
| `SO_1` | € 8.26 |
| `SO_2` | € 9.30 |
| `SO_3` | € 10.33 |
| `SO_4` | € 12.39 |
| `SO_5` | € 12.65 |
| `SO_6` | € 13.94 |
| `SO_7` | € 14.72 |
| `SO_8` | € 16.53 |
| `SO_8A` | € 17.56 |
| `SO_9` | € 17.56 |
| `SO_9A` | € 17.56 |
| `LD_A` | € 17.56 |
| `LD_B` | € 17.56 |
| `LD_C` | € 16.53 |
| `LD_D` | € 14.46 |
| `LD_E` | € 13.94 |
| `LD_F` | € 12.39 |
| `LD_G` | € 12.39 |
| `LD_H` | € 10.85 |
| `LD_I` | € 10.33 |
| `LD_L` | € 8.26 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

### Without monetary impact

!!! note ""
    APPRENTICESHIP: not modelled. Under-classification type confirmed (first half: 2 levels below; second half: 1 level below). Total duration not verified from post-2026 source.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Tabelle retributive CCNL Settori meccanizzati Vetro Industrie — KITech | tabella_retributiva | — | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=215) |
| Industrie del Vetro, Lampade e Display — Tabelle retributive 2023-2025 | tabella_retributiva | — | [↗](https://esterinocafasso.it/rubrica-mensile/industrie-del-vetro-lampade-e-display-nuovo-ccnl-diffuse-le-tabelle-dei-minimi-retributivi/) |
| CCNL Vetro Meccanizzato Industria — ilCCNL.it tabelle retributive | tabella_retributiva | — | [↗](https://ilccnl.it/ccnl/vetro---industria/vetro-meccanizzato---industria/tabelleretributive) |
| Accordo di rinnovo CCNL Vetro Industrie 2026-2028 — Assovetro | altro | — | [↗](https://confindustriatoscanacentroecosta.it/ccnl-vetro-industria-ipotesi-di-accordo-e-nuovi-minimi-tabellari/) |
| CCNL vetro e lampade, rinnovo 9 aprile 2026 (Assovetro, Filctem, Femca, Uiltec), tabelle retributive firmate | associazione | 2026-04-09 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/vetro_lampade/260409_VETRO_RINNOVO_ACCORDO_2026-2028_TABELLE.pdf) |
| CCNL vetro, lampade e display, testo coordinato sottoscritto (deposito CNEL, accordo 135749) | cnel | — | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/135749) |
| CCNL vetro e lampade, rinnovo 10 febbraio 2023 (Assovetro, Filctem, Femca, Uiltec), tabelle retributive 2023-2025 firmate | associazione | — | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/vetro_lampade/230224_VETRO_RINNOVO%20ACCORDO%20CCNL%20tabelle%20retributive%202023-2025.pdf) |

??? note "Coverage notes"
    SALARY MODEL: split — base_salary = minimo tabellare (paga base); fixed_allowance TER = Terzo Elemento della Retribuzione (EDR, 10.33 EUR, frozen). Sources: esterinocafasso.it for 2023-03-01 / 2024-01-01 / 2025-04-01 periods; kitech.it + ilccnl.it for 2026-01-01.
    
    HOURLY_DIVISOR: 173 — confirmed by ilccnl.it tabelle retributive (divisore orario column, 2026-01-01). Back-check D1: (2080.92+10.33)/173 = 12.09 EUR/h.
    
    FONCHIM: employer contribution 1.5%, raised by 0.5% to 2.0% from 1 January 2027 by the renewal of 9 April 2026 (source: Confindustria Toscana Centro e Costa summary of the ipotesi di accordo). No employee minimum is bundled.
    
    POSITIONS (Tabella 'A', signed tables of 9 April 2026, p. 3): levels E2, E3, D2, D3, C2, B2 and A2 are the organisational positions above the first, paid the Min. of the category plus the Ipo of the position, from January 2026; their increments follow art. 35 (D2-D3 13,94, E2-E3 12,39). A change of position keeps the increments accrued (art. 35 c. 4-5): not modelled, state the seniority amounts as individual elements.
    
    CATEGORIES (art. 11, PDF p. 40): the positions E and E2, D and D2 hold more than one qualifica (E impiegati and operai; E2, D and D2 the qualifica speciale too), so Employment.category states the worker's; F, E3 and D3 are operai only. A qualifica speciale states Employment.roles 'qualifica_speciale'. Without the category the general INPS rate applies, the INPS share of a sickness is left out and an issue asks for it.
    
    SUB-SECTORS (maintainer decision of 2026-12-05): Tabella 'A' (settori meccanizzati, levels F to A and the positions E2, E3, D2, D3, C2, B2, A2) is the main table and names no sub-sector: a run without EmployerProfile.subsector is priced on it. Tabelle 'B', 'C' and 'D' are levels of their sub-sector, selected by EmployerProfile.subsector: 'trasformazione' (Tabella B, seconde lavorazioni del vetro, levels TR_1 to TR_8A), 'trasformazione_vetro_piano' (Tabella B-bis of 2023-2025, the same levels and amounts with the tranches of 1 April 2024 and 1 July 2025; the 2026 tables print one Tabella B for every seconda lavorazione, so the two sub-sectors share the amounts from 1 January 2026), 'soffio' (Tabella C, settori a soffio, a mano e con macchine semi-automatiche, levels SO_1 to SO_9A) and 'lampade_display' (Tabella D, levels LD_L to LD_A). Sources: signed tables 2023-2025 pp. 5-6 and 2026-2028 pp. 3-4 (FILCTEM), art. 35 of the CNEL text 135749 pp. 110-111 for the increments. Tabelle B and C carry the EDR of 10,33 (TER) on every level and a superminimo on the level 1 minimum (5,16; Tabella C 5,28 from 1 January 2026); Tabella D has neither note. A level whose declaratoria admits more than one group has no category: the caller declares Employment.category.
    
    SUB-SECTOR A LEVELS, INCREMENTS: art. 35 (CNEL 135749, p. 110; the same table in CNEL 192160, p. 106) prints the biennial increment of the levels 1 to 8 of the trasformazione and 1 to 9 of the soffio sectors only; the levels 5A, 6A, 8A of Tabella B and 8A, 9A of Tabella C have no row, and the renewals of 10 February 2023 (CNEL 165070) and 9 April 2026 add none. By maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): an A level ranks above the level of its number (parameters 152 > 147, 161 > 157, 207 > 201 in Tabella B; 181 > 179, 207 > 201 in Tabella C), so it takes the increment of the next row up, the top row where none is higher: TR_5A 14,98 (row 6), TR_6A 16,53 (row 7), TR_8A 17,56 (row 8), SO_8A 17,56 (row 9), SO_9A 17,56 (row 9). The reading of the row of the same number would pay 1,04 (5A), 1,55 (6A) and 1,03 (SO_8A) less per increment.
    
    LAMPADE E DISPLAY, OWN RULES: chapter XVII of the CCNL (CNEL 135749, p. 159; the same in the text of 21 May 2024, CNEL 192160, pp. 182-188) makes the articles 15-24 of its chapter VIII 'integralmente sostitutive' of the general ones (p. 184). Its art. 19 (pp. 189-190) is modelled as the time supplements of the sub-sector lampade_display (work_rules.subsector_rules), which replace the general bands for its levels: overtime 20% from the 41st to the 48th weekly hour on minimo and contingenza, 26% beyond, 50% night, 60% on a festivo by day (the higher absorbs the lower), 65% night on a festivo; ordinary hours 60% on a festivo or the compensatory rest day (paid besides the monthly pay), 15% Sunday with compensatory rest, 38% night, 41,5% night shift, 5% day shift, 45% Sunday night shift; the other bands on the hourly quota of points 1 and 2 of art. 25. The festivi are those of art. 23 of the chapter (Sundays or compensatory rest days and the holidays): art. 15 cites 'art. 21', the Festività of the former CCNL Lampade. Art. 20 pays a fixed amount per night shift (U_NIGHT_SHIFT_FIXED). Not modelled, as for the other sectors: the averaged hours of art. 15 (10% on minimo and contingenza) and the discontinui of art. 18, whose hours the caller states as overtime only when the text makes them so.
    
    DAILY QUOTA OF AN ABSENCE AND NIGHT SHIFTS: the CCNL sets no daily quota of an absence for the general sectors (art. 28: hourly pay over 173; 1/25 in art. 23 and art. 40 for a day paid on top of the month): by maintainer decision of 2026-12-06, following the decisions for Legno-lapidei artigianato (2026-12-05) and Materiali da costruzione Confapi (2026-12-06): a day of absence is the monthly pay over 26. Art. 28 of the lampade e display prices a day of the stipendio of groups 1) and 2) (quadri, impiegati, qualifiche speciali) at 1/25, by maintainer decision of 2026-12-06 (the text is explicit, so the worker-favourable criterion does not apply): a 25th per Monday to Saturday, capped at the monthly pay, for a partial month, a sick day and an unpaid absence. Level D (impiegati and qualifiche speciali only, art. 11 p. 161) is impiegato in the bundle; the qualifiche speciali follow the impiegati where their rules are silent (p. 162). Art. 20 pays a fixed amount for each night shift of at least 6 hours, on top of the percentage: 5,50 / 6,50 (1.9.2022) / 7,50 (1.1.2025) in the general sectors, 3,50 / 4,50 / 5,50 on the same dates in the lampade e display (CNEL 192160 pp. 88 and 189; renewal of 10 February 2023).
    

## Raw data

The contract file this page is generated from: [`agreement/vetro-meccanizzato-assovetro.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/vetro-meccanizzato-assovetro.json).

## Usage example

```python
--8<-- "docs/examples/agreement/vetro-meccanizzato-assovetro/example.py"
```
