# CCNL Impianti e Attività Sportive Profit e No-profit

| | |
|---|---|
| **CNEL code** | `H077` |
| **Sector** | impianti sportivi, palestre e attività sportive |
| **Family** | `sport` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-01-12 |
| **Workers** | 27,029 |
| **Ruleset version** | `2024.1` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 12 of 127 |

[← Contracts index](index.md)

??? note "Signatories"
    - CUSI
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTUCS-UIL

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
| **Rule provenance** | 52 verified / 5 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-01-12 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-07-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | flagged |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | corrected |
| 2026-11-13 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-05: claude-opus-5-5"
    **Scope:** Artt. 83-84 (PDF p. 76) of the CCNL of 12 January 2024, text layer.

    - Art. 83: 20% past the 48th weekly hour was missing.
    - Art. 84: the 10% is for ordinary night work only; the note claiming 50% + 10% on night overtime is resolved.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 1 values found verbatim on the cited pages and marked verified; 28 left as they were (derived or not on a text page).

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 28 values read identically by both readings and equal to the file.

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - integration_75_days_4_20: JSON sickness_rules.day_bands is [4,21) at 0.75 and [21,infinity) at 1; carenza_integration_rate=1, net_basis=true and apprentices_excluded=true. SickPayRules.target_rate(index) selects the matching band and _segment_pay() tops up INPS to that target (does not add 75% on top). Th

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** Art. 107 (PDF p. 85, text layer).

    - Art. 107: the festività in a sickness or injury are topped up to 100% of the pay, net of the INPS and INAIL indemnity: sickness_rules.holiday rate 1; the injury part stays a limitation.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** Holiday pay during work injury, including the applicable holiday calendar and the offset against statutory and contractual daily pay.

    - Covered weekday holiday target reaches full daily pay after INAIL and ordinary CCNL integration; employer-specific holidays remain outside the national calendar.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** Art. 105 - Injury pay, ordinary injury integration and waiting days against the cached PDF.

    - The first three days following the injury are paid at 60%; the ordinary non-apprentice net-pay target is 90% on calendar days 5–20 (offsets 4–19) and 100% from day 21 (offset 20). Apprentices have different targets and are not distinguished by the injury model.

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Art. 105 against the injury integration bands, by a separate model session.

    - Confirmed the waiting days at 60%, the bands from the INAIL indemnity and the day mapping from the injury day.
    - Flagged, kept as limitations: the apprentice rates of 80% and 90% are not selected; the general bands apply to them.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** Art. 105 - Injury pay, PDF pp. 84-85: the integration targets of apprentices.

    - The clause sets the targets of points 2) and 3) at 80% and 90% for apprentices; point 1) (60% for the waiting days) is unchanged.
    - Encoded as apprentice_bands at offsets 4 and 20, selected when the contract is an apprenticeship.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** Local patron saint day in sickness and work injury holiday clauses.

    - Art. 107 - Festività nel periodo di malattia o infortunio (p. 85): Ai sensi della legge 31 marzo 1954, n. 90, per le festività cadenti nel periodo di malattia o infortunio, il lavoratore ha diritto a un'indennità integrativa di quella a carico rispettivamente dell'INPS e dell'INAIL da corrispondersi a carico del datore di lavoro in modo da raggiungere complessivamente il 100% (cento per cento) della retribuzione di fatto di cui all'art. 117. The stated local patron saint day is covered when the target opts in; unstated days leave other holidays unchanged.

??? note "Review 2026-11-09: claude-opus-5-5"
    **Scope:** Art. 116(b) balance versus 14th-derived declining amount, pp. 88-89, 91, 94.

    No findings recorded.

??? note "Review 2026-11-09: claude-opus-5-5"
    **Scope:** Art. 107 and the patron saint holiday list, cached 2024 PDF p. 85.

    - Sickness and injury holiday targets already include the stated patron saint day; the local holiday limitation is stale.

??? note "Review 2026-11-09: claude-opus-5-5"
    **Scope:** Art. 83 weekly overtime thresholds against the cached PDF page 76.

    - Both bands were already present; weekly hours preceding an event were not available to the resolver.

??? note "Review 2026-11-13: claude-opus-5-5"
    **Scope:** Artt. 116-117 (pp. 88-89, text layer) and Tabella C (p. 106, image) of the signed text of 12 January 2024.

    - Added the two pre-2015 elements by level from Tabella C; the limitations that said no schedule was printed are removed; the level II cell of 2024-2026 (109,45) conflicts with the other columns and is kept as a limitation.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Tabella C level II of the text deposited at the CNEL (PDF p. 106), read on the page image, against the research of a separate model session.

    - Level II ante-2015 superminimo 63.36 -> 64.36 and ex-14th 109.45 -> 139.45, misprints of the CUSI copy.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:sunday], bands[2:holiday], bands[3:rest_day], none.shift_work.
    - Left out: travel: kind share applied by hand.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The holiday clauses of sickness, injury and maternity against L. 260/1949 as amended by L. 151/2025: open or closed list of festività.

    - 4 October covered from 2026 by 2 holiday clauses that name the festività without a closed list.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:sunday]: the bundle already has a sunday band; bands[2:holiday]: the bundle already has a holiday band; bands[3:rest_day]: the bundle already has a rest_day band; travel: kind share applied by hand; none.shift_work: skipped.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The apprenticeship tracks of destinations V and VI and the weekly overtime tiers. The trasferta of art. 97.

    - Art. 30 (PDF p. 41) places the first half of the V and VI apprenticeships at a VII level the 2024 table does not price (research of 13 November 2026): both declared unsourced residuals, the engine paying VI.
    - Art. 83 weekly tiers: the engine's weekly split with overtime_tier_not_applied, as for Concia (#1936): an info note.
    - Art. 97 (PDF p. 80): diaria of twice the daily quota (art. 119: monthly / 26), a third less without an overnight stay, 10% less over a month or habitual travel. The ratei of art. 89 and the tredicesima count 'mesi interi di servizio', without a day threshold: accrual_rule left open.

??? note "Review 2026-11-29: claude-opus-5-5"
    **Scope:** Art. 125 (PDF p. 91) of the CCNL of 12 January 2024, text layer.

    - Art. 125: the tredicesima accrues by whole months of service only; recorded as accrual_rule whole_month.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis.

    - The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Readings the signed texts leave open, settled by the maintainer decisions of 2026-12-05: level_v_first_semester_overpaid, level_vi_whole_track_at_destination.

    - A level below the lowest that exists reads as the lowest existing level (maintainer decision of 2026-12-05).
    - A level the 2024 renewal abolished reads as the lowest existing level, here the destination (maintainer decision of 2026-12-05).

??? note "Review 2026-12-07: claude-opus-5-5"
    **Scope:** Overtime bands against the supplement bands of arts. 83-84.

    - LAVORO_NOTTURNO (10%, ordinary night work of art. 84) sat among the overtime bands, which the engine reads only by the OT_ prefix: dead data, duplicating the supplement band U_NIGHT_0 (10%). Removed.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** Art. 83 (PDF p. 76) of the CCNL of 12 January 2024: the holiday and night overtime bands against the weekly hours.

    - OT_FESTIVO (30%) and OT_NOTTURNO (50%) carried hour_threshold_per_week 40, so a holiday or night overtime hour with fewer than 40 hours before it in the week had no band and was blocked, and one without the weekly hours stated too. Art. 83 ties only the weekday 15% and 20% to the weekly hours; the holiday and night paragraphs carry no such condition. Threshold removed; rates unchanged.
    - The provenance of both bands (manual, unverified, no quote) now quotes p. 76, text layer checked against the file.
    - Not changed: the night paragraph excludes 'turni regolari di servizio'; the band does not tell shift workers apart.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** Art. 83 (PDF p. 76) and art. 74 (p. 71) of the CCNL of 12 January 2024: the night overtime of workers in regular shifts.

    - OT_NOTTURNO (50%) paid every night overtime hour; art. 83 excludes 'turni regolari di servizio'. Kept to the workers outside regular shifts (shift_workers false, the turnista status of OvertimeEvent.in_periodic_shift, as Federmeccanica); an unstated status keeps the 50%.
    - Added OT_NOTTURNO_TURNO (15%, hours 41-48) and OT_NOTTURNO_TURNO_OLTRE_48 (20%, past the 48th) for the night overtime of a turnista: the general rates of the first paragraph. Text layer checked against the file.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Arts. 130 and 131 (PDF p. 94): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause names the ratei of the 13th. The amount does not change.

??? note "Review 2026-12-23: gpt-6-sol"
    **Scope:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Confirmed: art. 130 names the ratei of the 13th, art. 131 keeps the indemnity out of the TFR.
    - Open: arts. 131 and 136 send to art. 132, which is about the transfer of the firm: read as art. 130, and the debt of the worker rests on that reading.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Arts. 129 to 133 and 136 (PDF pp. 93-96): the articles the clauses on the notice send to.

    - The references to art. 132 for the indemnity are read as art. 130, with the reason in the provenance; no value changes.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The holiday falling in a sickness: Art. 107 (p. 85).

    - The holiday was measured on the net pay as the ordinary days of art. 103; Art. 107 says 'retribuzione di fatto', without 'netta'.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Weekly tiers of the overtime: art. 83 (PDF p. 76), page image.

    - The overtime by day, and at night in regular shifts, stopped the run when the caller did not state the hours of the week before it: the 15% of the hours from the 41st to the 48th is the first tier of the overtime, as in the CCNLs with the same clause. The 20% past the 48th hour keeps its threshold.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadro | € 2,083.49 | 2026-07-01 |
| `I` | Primo livello | € 1,989.04 | 2026-07-01 |
| `II` | Secondo livello | € 1,807.04 | 2026-07-01 |
| `III` | Terzo livello | € 1,636.42 | 2026-07-01 |
| `IV` | Quarto livello | € 1,506.82 | 2026-07-01 |
| `V` | Quinto livello | € 1,413.42 | 2026-07-01 |
| `VI` | Sesto livello | € 1,336.82 | 2026-07-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 0 increments

## Apprenticeship

**apprendistato_II_III_IV_36mesi** (type: `under_classification`)

Destination levels: `II`, `III`, `IV`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 18 | not applicable | 2 |
| 18 | end of track | not applicable | 1 |

**apprendistato_V_36mesi_semplificato** (type: `under_classification`)

Destination levels: `V`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | end of track | not applicable | 1 |

**apprendistato_VI_24mesi_semplificato** (type: `under_classification`)

Destination levels: `VI`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | end of track | not applicable | 0 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "impianti-sportivi-sport/long_week_divisor_195 · workplace_injury · impact unknown · resolved"
    SIMPLIFICATION: Divisore orario. Art. 120 prevede 173 (40h) e 195 (45h). Solo il divisore 173 e modellato. Le assunzioni a 45h settimanali non sono gestite.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: work_rules.time_supplements.week_divisors holds 195 for a full_time_weekly_hours of 45 (Art. 120 lett. b, p. 90).

!!! note "impianti-sportivi-sport/night_overtime_cumulation · overtime · impact unknown · resolved"
    NIGHT OVERTIME (Artt. 83-84, p. 76): the night overtime is paid at 50% (OT_NOTTURNO); the 10% of art. 84 is for 'le ore di lavoro ordinario prestate di notte' (the supplement band U_NIGHT_0, ordinary night work only), so the two do not add up on an overtime hour.

    **Applies when:** `overtime` applies.

    **Remediation:** Resolved: art. 84 covers ordinary night work only; the ordinary night premium is the supplement band U_NIGHT_0, read on 2026-11-05.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Tabella retributiva completa 4 tranche (01/01/2024, 01/07/2024, 01/07/2025, 01/07/2026). Livelli Q–VI. Retribuzione conglobata (contingenza=0, terzo elemento=0). 13 mensilità (tredicesima). Modello confermato da ilccnl.it e kitech.it. | tabella_retributiva | 2024-01-12 | [↗](https://www.sindacato.it/il-ccnl-impianti-sportivi-o-lavoratori-dello-sport/) |
| CUSI PDF 2024-2026. Art. 116: retribuzione normale conglobata (componente a). Art. 119: divisore giornaliero 26. Art. 120: divisore orario 173 (40h settimanali) o 195 (45h settimanali) — solo 173 modellato. Art. 121: tabella livelli I–VI più quadro Q. Art. 125: tredicesima mensilità. Art. 30: apprendistato sotto-inquadramento (2 livelli primo semestre, 1 livello secondo semestre). Art. 37: durate apprendistato II–VI. Art. 83: straordinario 15%/20%/30%/50%. Art. 84: notturno ordinario 10%. Art. 85: ferie 26 giorni lavorativi. Art. 102: comporto 180 giorni. Art. 103: integrazione malattia 100%/75%/100%. | altro | 2024-01-12 | [↗](https://www.cusi.it/wp-content/uploads/2024/02/CCNL-Sport-2024-2026.pdf) |
| Kitech tabella 01/07/2026: conferma IND_FUN Q = EUR 60.00 (13 mensilità). Scatto anzianità da EUR 21.69 (VI) a EUR 28.92 (Q) — transitional amounts ante-22/12/2015; no new scatti under 2024 CCNL. | tabella_retributiva | 2024-01-12 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=13) |
| CCNL per i lavoratori dello sport, 12 gennaio 2024 (Confederazione italiana dello sport-Confcommercio, SLC-CGIL, FISASCAT-CISL, UILCOM-UIL), copia CUSI | associazione | 2024-01-12 | [↗](https://www.cusi.it/wp-content/uploads/2024/02/CCNL-Sport-2024-2026.pdf) |

??? note "Coverage notes"
    CCNL H077 Impianti Sportivi e Palestre, rinnovo 12/01/2024 (vigenza 01/01/2024-31/12/2026). 7 livelli: Q (quadro) + livelli I-VI. Art. 121 CCNL dice 'sei livelli' perche Q e categoria quadro sopra la scala ordinaria. Conglobato confermato da ilccnl.it (contingenza=0.00, terzo elemento=0.00 su 4 livelli). Divisore orario 173 da Art. 120 (40h settimanali).
    
    OVERTIME (art. 83): 15% for the weekly hours 41 to 48 and 20% beyond the 48th; both bands are present and the engine splits them from OvertimeEvent.weekly_hours_before, flagging overtime_tier_not_applied when the position is unstated, as for every CCNL with weekly tiers.
    
    Hires before 22/12/2015 (art. 116 and norma transitoria, Tabella C p. 106): SUPERMINIMO_ANTE_2015 (non-absorbable, out of the retribuzione di fatto, 12 payments) and EX_QUATTORDICESIMA_ANTE_2015 (the former 14th, decreasing on 1 November 2026 and 1 January 2028, nothing from 2029), paid to the workers whose employment started by 21 December 2015. A worker whose individual balances differ from the table (more favourable individual rights preserved by the nota a verbale) states them as individual elements. Art. 116 says the transitory element is paid until 31 October 2029, the table prints nothing from 1 January 2029: outside the declared window.
    
    TABELLA C, level II: the text deposited at the CNEL (H077, PDF p. 106) prints 64,36 and 139,45 where the CUSI copy prints 63,36 and 109,45; the deposited values are used, consistent with the parameter and with the una tantum.
    
    SIMPLIFICATION: Apprendistato livello V (Art. 30). Il livello V ha ordine 2 e il livello a ordine 0 non esiste; il primo semestre a 2 livelli sotto non e applicabile. SEMPLIFICAZIONE: primo semestre a 1 livello sotto (VI). L'apprendista percepisce piu del previsto contrattualmente nella prima meta. L'intera durata (36 mesi) e al livello VI. A level below the lowest that exists reads as the lowest existing level (maintainer decision of 2026-12-05).
    
    SIMPLIFICATION: Apprendistato livello VI (Art. 30 + Art. 37). Art. 30 prevedeva il primo semestre al VII livello, che il rinnovo 2024 ha eliminato. SEMPLIFICAZIONE: l'intera durata apprendistato VI (24 mesi) e al livello di destinazione VI (levels_below=0). L'apprendista percepisce piu del previsto contrattualmente. A level the 2024 renewal abolished reads as the lowest existing level, here the destination (maintainer decision of 2026-12-05).
    
    SICKNESS (Art. 103): the CCNL integrates up to a share of the net daily pay ('retribuzione giornaliera netta') without saying how the net pay is computed. The engine grosses up the INPS indemnity by the worker's INPS rate (the 'lordizzazione' of payroll practice, Ordine dei Consulenti del Lavoro di Salerno) and tops it up to the measure of the gross daily quota; IRPEF is left out, as it falls on both. Day bands, carenza by event, the yearly comporto and the exclusion of apprentices are modelled. The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).
    

## Raw data

The contract file this page is generated from: [`agreement/impianti-sportivi-sport.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/impianti-sportivi-sport.json).

## Usage example

```python
--8<-- "docs/examples/agreement/impianti-sportivi-sport/example.py"
```
