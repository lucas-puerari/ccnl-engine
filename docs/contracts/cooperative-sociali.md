# CCNL Cooperative Sociali (Confcooperative/Legacoop/AGCI)

| | |
|---|---|
| **CNEL code** | `T151` |
| **Sector** | servizi socio-assistenziali |
| **Family** | `socio-sanitario` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2025-11-20 |
| **Workers (est.)** | ~380k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 👁 Reviewed |

[← Contracts index](index.md)

??? note "Signatories"
    - Confcooperative-Federsolidarietà
    - Legacoop Sociali
    - AGCI-Solidarietà
    - FP-CGIL
    - CISL-FPS
    - UIL-FPL

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | base_salary, inps_employer |

4 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 67 verified / 47 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 👁 Reviewed | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/readiness.md)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-11-20 |
| **Last review** | 2026-12-05 |
| **Latest salary tranche** | 2025-10-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-13 | claude-opus-5-5 (ai) | Every payable rule read again in the Legacoopsociali full text 2025 of the CCNL Cooperative sociali 2023-2025, with the Legacoop circular of 1 February 2024 and the CNEL T151 deposits of 26 January and 5 March 2024, for the reviewed tier. | corrected | 83 records verified; the two aggregator sources replaced by the Legacoopsociali full text.<br>32 salary periods differed by 1-3 cents from Art. 76 (A1, B, C3, D1, D3, E1, E2, E2Q, F2, F2Q, and F1, F1Q from October 2025): corrected.<br>Ferie 26 working days on a six-day week (Art. 60), not 20.<br>Sickness: 100% of the normale retribuzione from day 1 to day 180 (Art. 71), no 50% carenza.<br>Apprenticeship: the OSS of C2 on the 18-month track (Art. 28 N.3); apprentices accrue no seniority (Art. 28 I.5): the apprentice_seniority limitation closed.<br>Added Previdenza Cooperativa (Art. 86: employer 1.5%, worker minimum 1% of the TFR base).<br>C3 seniority 20.66 stays derived: Art. 80 prints 20,63, the cost tables 20.66.<br>Absence by_26 stays derived: Art. 41 deducts hours at 1/165.<br>Open: the INPS rate of the cost tables (28.03%) vs terziario, and the type-B exemptions of L. 381/1991.<br>The CCNL expired on 31 December 2025; no renewal found through October 2026. |
| 2026-10-17 | claude-opus-5-5 (ai) | The INPS class of the employers of the CCNL against the INPS classification manual. | flagged | The activities of the social cooperatives of type A are classified by INPS in the terziario: CSC 70704 for 87.30.00, 88.10.00 and 88.91.00, 70706 for 87.20.00 (manual of May 2021, ATECO 2007, PDF pp. 265-266). The file applies the terziario rates: the class is confirmed.<br>The 28.03% of the Ministry cost tables (D.D. 30/2024) is still unexplained: no composition of the 2026 terziario rates gives it, and the tables state none. inps_rate_not_reconciled stays open; a cooperative may also fall in the DPR 602/1970 regime for its members, which the file does not model. |
| 2026-11-06 | claude-opus-5-5 (ai) | Art. 87 health contribution in the 2025 coordinated text (p. 114). Art. 28 c. 1 apprenticeship (p. 55). | confirmed | 5 EUR a month from 1 May 2013 and 10 EUR from 1 January 2025, employer only, for the permanent workers.<br>Art. 28 calls apprenticeship 'contratto di lavoro a tempo indeterminato': the apprentices are owed the contribution. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.maternity.<br>Added work_rules.insured_absence.injury. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | asi_health_contribution: Art. 87 covers permanent employees from 2013-05-01 at €5 employer/month, increased by €5 to €10 from 2025-01-01; Art. 28(A)(1), PDF p. 55, calls apprenticeship an open-ended contract. cooperative-sociali.json already specifies these periods and amounts, permanent_only=true and ap |
| 2026-11-08 | gpt-6-sol (ai) | Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image. | corrected | The injury rule had no top-up of the INAIL indemnity; added: {"integration_bands": [{"day_from": 4, "rate": "1"}, {"day_from": 180, "rate": "0"}], "carenza_rate": "1"} |
| 2026-11-08 | claude-opus-5-5 (ai) | Artt. 47, 57, 78 and 79 of the CCNL Cooperative sociali, testo completo 2025 (PDF pp. 78-86, 93-94, 109-110, text layer). | confirmed | Art. 78: indennità professionali 61.97 (infermiere generico, D1), 154.94 (infermiere, terapisti, D2), 258.23 (medico, E2 or F1), 232.41 (direttore, F2): role allowances.<br>Art. 47: ETDR educatore 41 EUR from 1 January 2025, 82 from 1 September 2025, ended on 1 January 2026.<br>Art. 57: reperibilità in struttura 77.47 EUR a month; the 20 EUR a night stays outside. |
| 2026-11-08 | gpt-6-sol (ai) | Artt. 47, 57, 78, 79 and 81 of the CCNL Cooperative sociali 2025 against the role allowances, by a separate model session. | corrected | Confirmed the indennità professionali, their levels and amounts, the ETDR and the reperibilità in struttura.<br>Corrected: the indennità di cassa 30.99 (art. 81) and the affiancamento 50 (art. 78) are fixed monthly amounts too: added as role allowances.<br>Flagged: the conditions of the roles (ETDR categories, medico F1 experience, reperibilità programming) are caller-stated: limitation role_conditions_caller_stated. |
| 2026-11-08 | claude-opus-5-5 (ai) | Fixed role allowances and remaining event-based limitations against the cached consolidated CCNL, PDF pp. 84, 92-94, 109-111. | corrected | Fixed ETDR, professional, in-structure availability, assignment and cash-handling allowances were already encoded with role gates and dated provenance; no duplicate amounts added.<br>Narrowed the limitation to the remaining event, shift, leave and probation logic; maternity and injury top-ups are already modeled. |
| 2026-11-15 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text. | confirmed | work_rules.sunday_holidays: 01-01, 01-06, easter_monday, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, patron; divisor 26 |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[5:day_shift], bands[6:night_shift].<br>Left out: bands[0:night]: quote quote_not_in_file; bands[1:night]: quote quote_not_in_file; bands[2:night]: work/role/rate not applicable (addette e addetti ai servizi di sorveglianza e custodia non soggetti a turni, attività esclusivamente notturna); bands[3:holiday]: quote quote_not_in_file; bands[4:sunday]: quote quote_not_in_file. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[3:holiday], bands[4:sunday], travel.<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[2:night]: work/role/rate not applicable (addette e addetti ai servizi di sorveglianza e custodia non soggetti a turni, attività esclusivamente notturna); bands[5:day_shift]: the bundle already has a day_shift band; bands[6:night_shift]: the bundle already has a night_shift band. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (art. 28, lett. L, PDF p. 59): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant ETDR_EDUCATORE = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>apprenticeship_pct_relevant IND_AFFIANCAMENTO = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>apprenticeship_pct_relevant IND_CASSA = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>apprenticeship_pct_relevant IND_FUN = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>apprenticeship_pct_relevant IND_PROF_DIRETTORE = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>apprenticeship_pct_relevant IND_PROF_INFERMIERE = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>apprenticeship_pct_relevant IND_PROF_INFERMIERE_GENERICO = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>apprenticeship_pct_relevant IND_PROF_MEDICO = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>apprenticeship_pct_relevant IND_PROF_TERAPISTA = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>apprenticeship_pct_relevant IND_REPERIBILITA_STRUTTURA = false: Percentuale esclusivamente sul minimo contrattuale conglobato; indennità di funzione, professionali, di cassa, reperibilità e ETDR sono voci distinte; i profili sanitari indicati nell’art. 28 sono esclusi dall’apprendistato.<br>Clause: Il trattamento economico per gli apprendisti è determinato applicando le
sottoindicate percentuali sul minimo contrattuale conglobato mensile, come
previsto dall’articolo 76 del CCNL, relativo alle posizioni economiche in cui è
inquadrata la mansione professionale da conseguire, per la quale è svolto l’ap-
prendistato, con le seguenti progressioni: |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[2:night]: work/role/rate not applicable (addette e addetti ai servizi di sorveglianza e custodia non soggetti a turni, attività esclusivamente notturna); bands[3:holiday]: the bundle already has a holiday band; bands[4:sunday]: the bundle already has a sunday band; bands[5:day_shift]: the bundle already has a day_shift band; bands[6:night_shift]: the bundle already has a night_shift band; travel: kind expenses_only applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[2:night]: work/role/rate not applicable (addette e addetti ai servizi di sorveglianza e custodia non soggetti a turni, attività esclusivamente notturna); bands[3:holiday]: the bundle already has a holiday band; bands[4:sunday]: the bundle already has a sunday band; bands[5:day_shift]: the bundle already has a day_shift band; bands[6:night_shift]: the bundle already has a night_shift band; travel: kind expenses_only applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta basis from a pi proposal with its quote checked on the signed text. | corrected | The file had no travel allowance and no basis for its absence. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `F2Q` | Level F2Q — general director Quadro (with function allowance) | € 2,504.09 | 2025-10-01 |
| `F2` | Level F2 — general director / highest responsibility function | € 2,504.09 | 2025-10-01 |
| `F1Q` | Level F1Q — area director Quadro (with function allowance) | € 2,192.54 | 2025-10-01 |
| `F1` | Level F1 — area director / senior managerial function | € 2,192.54 | 2025-10-01 |
| `E2Q` | Level E2Q — senior manager Quadro (with function allowance) | € 1,985.42 | 2025-10-01 |
| `E2` | Level E2 — senior manager / service director | € 1,985.42 | 2025-10-01 |
| `E1` | Level E1 — junior manager / coordinator | € 1,839.15 | 2025-10-01 |
| `D3` | Level D3 — senior technician | € 1,839.15 | 2025-10-01 |
| `D2` | Level D2 — qualified technician | € 1,727.83 | 2025-10-01 |
| `D1` | Level D1 — junior technician | € 1,637.57 | 2025-10-01 |
| `C3` | Level C3: capo squadra, capo cuoco, coordinating assistente domiciliare / operatore socio-assistenziale (ex 5° livello) | € 1,637.57 | 2025-10-01 |
| `C2` | Level C2: Operatore Socio-Sanitario operating in socio-sanitary services and structures | € 1,591.06 | 2025-10-01 |
| `C1` | Level C1: operaio specializzato, cuoco, conducente, assistente domiciliare, operatore socio-assistenziale (ex 4° livello) | € 1,545.21 | 2025-10-01 |
| `B` | Level B — qualified auxiliary worker | € 1,436.79 | 2025-10-01 |
| `A2` | Level A2 — basic auxiliary worker | € 1,372.53 | 2025-10-01 |
| `A1` | Level A1 — generic entry-level worker | € 1,359.85 | 2025-10-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `A1` | € 11.62 |
| `A2` | € 13.43 |
| `B` | € 16.27 |
| `C1` | € 18.59 |
| `C2` | € 19.63 |
| `C3` | € 20.66 |
| `D1` | € 20.66 |
| `D2` | € 23.24 |
| `D3` | € 26.86 |
| `E1` | € 26.86 |
| `E2` | € 31.50 |
| `E2Q` | € 31.50 |
| `F1` | € 39.51 |
| `F1Q` | € 39.51 |
| `F2` | € 46.48 |
| `F2Q` | € 46.48 |

## Apprenticeship

**professionalizzante_18m** (type: `percentage`)  
Destination levels: `A2`, `C2`  
percentage: 1.00

**professionalizzante_24m** (type: `percentage`)  
Destination levels: `B`, `C1`, `C3`  
percentage: 1.00

**professionalizzante_36m** (type: `percentage`)  
Destination levels: `D1`, `D2`, `D3`, `E1`, `E2`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! warning "cooperative-sociali/inps_rate_not_reconciled · inps_employer · impact yes · open"
    INPS: the tax_sector terziario applies the terziario employer rates (29.31% to 30.11%), while the Ministry D.D. 30/2024 cost tables agreed by the signatories (PDF p. 186) apply 'Inps (28,03%)' to every level. Social cooperatives are classified by INPS by their activity; no primary INPS circular for their contribution set was read, so the difference is not reconciled. CLASS CHECKED 2026-10-17: the INPS Manuale di classificazione dei datori di lavoro (May 2021) gives CSC 70704 (terziario) to 87.30.00 strutture di assistenza residenziale per anziani e disabili, 88.10.00 assistenza sociale non residenziale and 88.91.00 asili nido, and 70706 (terziario) to 87.20.00: the class the file applies. RECONCILED 2026-11-09: the 28.03% of the cost tables equals the 2026 terziario rate above 15 employees (30.11333%) for an employer exempt from CUAF: NASpI 0.15 in place of 1.31 (-1.16), CUAF 0 (-0.68), maternity 0 (-0.24), the other items unchanged (28.03333%). The tables state neither the headcount nor the exemption, so the file keeps the ordinary terziario rates; a CUAF-exempt cooperative pays less than the file computes (on 2,000 EUR: 602.27 against 560.67).

    **Applies when:** `inps_employer` applies.

    **Remediation:** Model the CUAF exemption of an employer (with its INPS source: activity, CSC and the benefits it implies) as an employer fact, and apply the exempt composition when it is stated.

!!! warning "cooperative-sociali/type_b_disadvantaged_exemption · inps_employer · impact yes · open"
    TYPE-B COOPERATIVES: the contributions on the pay of the disadvantaged workers of c. 1 'sono ridotte a zero' (L. 381/1991 art. 4 c. 3, PDF p. 248), both shares (INPS circ. 296/1992): Employment.type_b_disadvantaged zeroes them and takes no 0.50% additional IVS from the TFR. Not modelled: the detainees and internees of c. 3-bis, whose rates are reduced by 95% under DM 24 July 2014 n. 148 (INPS circ. 27/2019) except the 0.30% of L. 845/1978, until a new decree; a run states them as ordinary workers.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Model the 95% reduction of c. 3-bis with the 0.30% left out, once the decree in force is confirmed.

!!! warning "cooperative-sociali/coop_sociali_unmodelled_elements · base_salary · impact yes · open"
    NOT MODELLED AMOUNTS: the night allowance of EUR 12.39 / 6.20 per night and the 10% of night-only custody staff (Art. 54); 15% on Sunday and holiday ordinary hours (Art. 55); the 10% shift allowance (Art. 56); the EUR 20 a night of the reperibilità in struttura (Art. 57; the 77.47 a month is a role allowance); pronta disponibilità EUR 1.55 an hour (Art. 58); the extra 1/26 of a holiday on the rest day (Art. 59) and the 4 days of ex festività (Art. 60); the 26 hours of night workers' permessi (Art. 54); the PTR (Art. 10, outside every institute); the salari di primo ingresso of type B (Art. 2 B.4); the territorial gradualità agreements (Art. 77); the EUR 10 quota d'iscrizione of Previdenza Cooperativa (Art. 86). Sickness: no integration during the prova (Art. 71, Art. 28 M) and the comporto of 12 months in three years are not inputs. Apprenticeship: the 24-month track of the educatore professionale with title (Art. 28 N.2) is not expressible by level.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Model per-night night work and in-structure availability, hourly rotating-shift, Sunday/holiday and pronta disponibilità events; leave and holiday settlement, probation-sensitive sickness, the qualified educator apprenticeship track, and the remaining named employer-specific or event-based items. Fixed ETDR, professional, in-structure monthly availability, cash-handling and temporary assignment allowances are already role-gated.

!!! warning "cooperative-sociali/role_conditions_caller_stated · base_salary · impact yes · open"
    Role allowances of the cooperative sociali: the caller states the role only when its condition holds: 'educatore_etdr' for an educatore of the servizi per l'infanzia (DM 378/2018) or socio-pedagogico (L. 205/2017 c. 597) on D1; 'medico' on F1 with five years in the cooperative sector; 'reperibilita_struttura' for the reperibilità with the duty to stay in a residential structure, as programmed by the cooperative (Art. 57); 'affiancamento_inserimento' for the months of the assignment (Art. 78). The engine does not check these conditions.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** State the conditions of each role as worker facts the engine can check.

!!! note "apprentice_seniority_simplified · seniority · impact unknown · resolved"
    Apprentices accrue only the CCNL apprentice-specific seniority increment, paid in full: the apprenticeship percentage no longer reduces it a second time. A CCNL that declares no apprentice amount pays none and carries its own open limitation <ccnl_id>/apprentice_seniority, recorded when the level pays matured increments.

    **Applies when:** `seniority` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the remaining CCNLs are tracked by their own apprentice_seniority limitation.

!!! note "sickness_inps_daily_base · sickness · impact unknown · resolved"
    The INPS share of a sick day is computed on the INPS daily base of the episode, on the days INPS pays (the weekdays of an operaio, every day but the national holidays on a Sunday of an impiegato, point 7.3 of INPS circ. 134368/1981): the retribuzione media globale giornaliera of the month before the illness (INPS circ. 134368/1981 point 11; circ. 55/2024 Allegato 1), whole or partial month, impiegato or operaio, or for the lavoratori dello spettacolo the average pay of the last 40 daily contributions, capped for a fixed-term worker (INPS circ. 132/2021 par. 2.4). The base is a fact of the payroll history the episode states (SicknessEpisode.inps_base).

    **Applies when:** `sickness` applies; the run takes the engine code path.

    **Remediation:** Resolved: the INPS share is computed on the base of every regime of the bundle; an episode that states no base the engine can read has the missing_fact issue sickness_inps_base_unknown (fact inps_base), which blocks the run. Tests: tests/mutation/ccnl_engine/sickness/base/test_rules_wiring.py, tests/mutation/ccnl_engine/sickness/base/test_rules.py.

!!! warning "provisional_ruleset · irpef · impact unknown · awaiting_publication"
    The run reads a tax ruleset marked provisional: the sources of its year are not published yet (budget law of the year; regional and municipal surtax resolutions), so the values are those of the year before, carried over. Rules in force by statute (the IRPEF brackets of art. 11 and the deductions of art. 13 of the testo unico of D.Lgs. 117/2026) carry over unchanged; any change of the budget law is not applied.

    **Applies when:** `irpef` applies; the run takes the engine code path.

    **Remediation:** Replace each provisional ruleset of the year with the values of its published sources, drop its provisional flag, then resolve this limitation.

!!! warning "provisional_inps_ruleset · inps_employer · impact unknown · awaiting_publication"
    The run reads an INPS ruleset marked provisional: the INPS circulars of its year are not published yet, so the rates, the massimale and the minimale (and the hourly contributions of domestic work) are those of the year before, carried over. The indexed amounts change every January: the carried-over values understate them.

    **Applies when:** `inps_employer` applies; the run takes the engine code path.

    **Remediation:** Replace each provisional INPS ruleset of the year with the values of the INPS circulars of the year, drop its provisional flag, then resolve this limitation.

!!! note "tfr_compensation_apprentice_guarantee_fund · inps_employer · impact yes · resolved"
    An apprentice whose TFR goes to a pension fund or to the Fondo Tesoreria takes the 0.28-point relief of D.L. 203/2005 art. 8 and no Fondo di garanzia exemption: the 10% apprentice rate of L. 296/2006 art. 1 c. 773 is split by the D.M. 28 marzo 2007 among FPLD 9.01, CUAF 0.11, malattia 0.53, maternità 0.05 and INAIL 0.30, with no Fondo di garanzia share to exempt.

    **Applies when:** `inps_employer` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the apprentice rate holds no Fondo di garanzia share, so none is exempted.

!!! note "maternity_daily_base · maternity_leave · impact unknown · resolved"
    The INPS indemnity of the leave is computed on the pay of the month before, as the sickness base (art. 23 D.Lgs. 151/2001): an operaio's pay over the days worked or paid with the monthly share of the extra months over 25, a month not worked in full over its days worked or paid; the pay of the month before, its days and the pay of a whole month are facts of the leave, missing when not stated. The run keeps its own pay only when the category or the monthly payments of the CCNL are unknown.

    **Applies when:** `maternity_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: the base of an operaio and of a partial month is the sickness base of the month before.

!!! note "paternity_daily_base · paternity_leave · impact unknown · resolved"
    The INPS indemnity of the leave is computed on the pay of the month before, as the sickness base (art. 23 D.Lgs. 151/2001): an operaio's pay over the days worked or paid with the monthly share of the extra months over 25, a month not worked in full over its days worked or paid; the pay of the month before, its days and the pay of a whole month are facts of the leave, missing when not stated. The run keeps its own pay only when the category or the monthly payments of the CCNL are unknown.

    **Applies when:** `paternity_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: the base of an operaio and of a partial month is the sickness base of the month before.

!!! note "parental_daily_base · parental_leave · impact unknown · resolved"
    The INPS indemnity of the leave is computed on the pay of the month before, as the sickness base (art. 23 D.Lgs. 151/2001): an operaio's pay over the days worked or paid with the monthly share of the extra months over 25, a month not worked in full over its days worked or paid; the pay of the month before, its days and the pay of a whole month are facts of the leave, missing when not stated. The run keeps its own pay only when the category or the monthly payments of the CCNL are unknown.

    **Applies when:** `parental_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: the base of an operaio and of a partial month is the sickness base of the month before.

!!! warning "parental_income_condition · parental_leave · impact unknown · awaiting_publication"
    The days of parental leave beyond the indemnified months are paid 30% when the parent's individual income (ParentalLeaveEvent.individual_income) is below 2.5 times the yearly trattamento minimo di pensione (art. 34 c. 3 D.Lgs. 151/2001); a year whose minimum the INPS has not published yet (2027) pays them nothing.

    **Applies when:** `parental_leave` applies; the run takes the engine code path.

    **Remediation:** Add the trattamento minimo of each new year to the parental rates when the INPS circular publishes it.

!!! note "parental_month_split · parental_leave · impact unknown · resolved"
    When a rate band or the indemnified months of the parental leave end inside a calendar month, the days of that month are paid in order at the rate of the period each falls in, one day of counter each, the last day what is left of the thirty. INPS attributes the rates to the periods of leave by day, within a month too: circ. 57/2024, example A, gives 30% to 21-31 December 2023 and 80% to 1-20 January 2024, and counts '10 giorni residui' of the further month after 20 days taken.

    **Applies when:** `parental_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: the rates follow the days of each period, as INPS circ. 57/2024.

!!! note "parental_extra_month_share · parental_leave · impact unknown · resolved"
    The days of parental leave accrue the 13th and the other extra months in full at the employer's charge: the leave does not reduce them (art. 34 c. 5 D.Lgs. 151/2001), and no source sets a netting of the share the INPS indemnity holds in its base (art. 23 c. 2); by the maintainer's decision of 2026-11-15 the employer pays the whole rateo, as the text reads.

    **Applies when:** `parental_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved by the decision of 2026-11-15: the employer pays the whole rateo of the extra months.

!!! note "disability_permit_tfr · disability_permits · impact unknown · resolved"
    The days of permit under L. 104/1992 art. 33 c. 3 keep the TFR base. Art. 33 c. 4 refers to art. 43 D.Lgs. 151/2001, which applies art. 34 c. 5: the days are paid and counted in the seniority; no primary source states their TFR base, and by the maintainer's decision of 2026-11-15 they stay in it, as payroll practice holds.

    **Applies when:** `disability_permits` applies; the run takes the engine code path.

    **Remediation:** Resolved by the decision of 2026-11-15: the permit days stay in the TFR base.

!!! note "notice_indemnity_partial · termination_notice · impact unknown · resolved"
    A notice partly worked pays the share of its calendar days left of the indemnity the CCNL band gives in monthly pays; the CCNL clause read (Federmeccanica Sez. Quarta Tit. VIII Art. 1) states the indemnity of the whole notice only, and practice also measures the rest by 30ths or 26ths of the monthly pay.

    **Applies when:** `termination_notice` applies; the run takes the engine code path.

    **Remediation:** Resolved: art. 2118 c. 2 c.c. (https://www.normattiva.it/atto/caricaArticolo?art.versione=1&art.idGruppo=267&art.flagTipoArticolo=2&art.codiceRedazionale=042U0262&art.idArticolo=2118&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=1942-04-04&art.progressivo=0&, sha256 834213e542e77f0f1079835b14c444432e208be59a9d3d4c859ff5ede6c8e11d): 'un'indennità equivalente all'importo della retribuzione che sarebbe spettata per il periodo di preavviso'; a notice partly worked owes the pay of the days left, as the engine computes. How a day of that pay is measured stays the declared residual notice_indemnity_day_measure. Read on 2026-11-15.

!!! note "notice_indemnity_extra_months · termination_notice · impact yes · resolved"
    The indemnity is the monthly pays of the CCNL band on the monthly pay of art. 2121 c.c.; the 13th and 14th the notice would have accrued are not added, although art. 2121 counts 'ogni altro compenso di carattere continuativo', so the indemnity may be understated.

    **Applies when:** `termination_notice` applies; the run takes the engine code path.

    **Remediation:** Resolved: art. 2121 c. 1 c.c. (Normattiva, https://www.normattiva.it/atto/caricaArticolo?art.versione=2&art.idGruppo=267&art.flagTipoArticolo=2&art.codiceRedazionale=042U0262&art.idArticolo=2121&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=1942-04-04&art.progressivo=0, sha256 d0e0175efc4dd4c7e4cc4d8431ed107547531932ccfc6dc5e078b94f0a45e7ec): 'L'indennità di cui all'articolo 2118 deve calcolarsi computando [...] ogni altro compenso di carattere continuativo'. The indemnity carries the rateo of the extra months; read on 2026-11-15.

!!! note "notice_indemnity_tfr · termination_notice · impact yes · resolved"
    The notice indemnity enters the TFR base only when the CCNL puts it there: the Cassazione holds that it is out of it, being referable to a period not worked after the end of the employment, and art. 2120 c. 2 c.c. leaves a different rule to the collective agreement.

    **Applies when:** `termination_notice` applies; the run takes the engine code path.

    **Remediation:** Resolved: the indemnity is out of the TFR base unless the CCNL notice sets tfr_base true.

!!! note "notice_indemnity_day_measure · termination_notice · impact unknown · resolved"
    A notice in calendar days is paid at the monthly pay over 30 for each calendar day ('la retribuzione che sarebbe spettata', art. 2118 c. 2 c.c.): no law sets a daily measure, and by the maintainer's decision of 2026-11-15 a calendar day is a thirtieth of the month unless the CCNL sets its own. A CCNL whose daily quota differs records its own limitation.

    **Applies when:** `termination_notice` applies; the run takes the engine code path.

    **Remediation:** Resolved by the decision of 2026-11-15: a calendar day of notice is a thirtieth of the monthly pay.

!!! note "extraordinary_leave_daily_base · extraordinary_leave · impact unknown · resolved"
    The daily indemnity of the extraordinary leave is the last monthly pay of fixed and continuous items times the monthly payments of a year, over 365 days (366 in a leap year), as INPS circ. 64/2001 par. 4 sets for a month worked full time; for a vertical part time the circular divides the pay of the month by its paid days, rest days included, which ExtraordinaryLeaveEvent.last_month_paid_days states. A vertical or mixed part time that does not state them is paid on the full-time measure, so its indemnity may be misstated.

    **Applies when:** `extraordinary_leave` applies; the run takes the engine code path.

    **Remediation:** Resolved: ExtraordinaryLeaveEvent.last_month_paid_days divides the pay of a vertical part time by its paid days (INPS circ. 64/2001 par. 4); a leave that does not state them is paid on the full-time measure with the provisional issue extraordinary_paid_days_unknown, which names the fact.

!!! note "naspi_dismissal_exceptions · naspi_dismissal · impact unknown · resolved"
    The NASpI contribution of the end of an employment that does not state its case (EmploymentPeriod.naspi_case) is read from the cause, the just cause and the contract type alone: a resignation in the protected period of maternity and a mutual agreement before the labour office or on a transfer over 50 km would owe it (INPS circ. 44/2013 par. 1), a collective dismissal would owe 82% for an employer owing the CIGS contribution (L. 205/2017 art. 1 c. 137) and three times without union agreement (L. 92/2012 art. 2 c. 35), the changes of contractor with a social clause and the closures of a construction site of c. 34 would leave it out. The service counts the fixed-term periods before the open-ended contract and leaves out the leave of art. 42 c. 5 D.Lgs. 151/2001 only through EmploymentPeriod.started_on.

    **Applies when:** `naspi_dismissal` applies; the run takes the engine code path.

    **Remediation:** Resolved: EmploymentPeriod.naspi_case states the cases that owe, leave out or multiply the contribution; an end that could be one and does not state it is decided from its cause alone with the provisional issue naspi_dismissal_case_unknown, which names the fact.

!!! note "personal_withholding_same_kind · personal_withholdings · impact unknown · resolved"
    Two garnishments of the same kind, or two salary assignments, share the measure of their kind (a fifth, or the tenth or seventh of the agente della riscossione) in the order of notification: art. 545 c. 4 c.p.c. sets 'un quinto per i tributi ... ed in eguale misura per ogni altro credito' and art. 5 DPR 180/1950 a cessione 'fino al quinto', but no text read says how two orders of the same kind split the measure, so the later order may be under- or overstated.

    **Applies when:** `personal_withholdings` applies; the run takes the engine code path.

    **Remediation:** Resolved: art. 553 c. 1 c.p.c. (Normattiva, https://www.normattiva.it/atto/caricaArticolo?art.versione=4&art.idGruppo=93&art.flagTipoArticolo=1&art.codiceRedazionale=040U1443&art.idArticolo=553&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=1940-10-28&art.progressivo=0&, sha256 b41bf831e63fcaacfe95231f9595da5d0e5619c162cc455a80632bba90c147cd): the judge 'le assegna in pagamento [...] ai creditori concorrenti' and 'L'obbligo di pagamento decorre, per il terzo, dalla notifica dell'ordinanza di assegnazione'. The amount each garnishment takes is the fact of its ordinanza: PersonalWithholding.installment, and two garnishments of one kind without it give the missing-fact issue personal_withholding_unassigned. Read on 2026-11-15.

!!! note "mid_month_level_change · base_salary · impact unknown · resolved"
    A promotion on a day other than the first of a month splits the monthly pay of the run between the level before and the new level by the payable days of the CCNL daily quota on each side of the promotion, component by component, as a month of hire or termination; the hourly quotas of the month read the same split chain. No source sets the split (art. 2103 c.c. gives the higher pay from the assignment): by the maintainer's decision of 2026-11-15 the partial-month rule of the CCNL applies.

    **Applies when:** `base_salary` applies; the run takes the engine code path.

    **Remediation:** Resolved by the decision of 2026-11-15: the month is split by the partial-month rule of the CCNL.

!!! note "arrears_unused_deductions · contract_renewal_arrears · impact yes · resolved"
    The engine computes the rate of the separate taxation of arrears from PriorYearTaxFacts.net_income_biennio (art. 21 cc. 1, 3 TUIR) and reduces the tax by ArrearsEvent.unused_deductions, the deductions of artt. 12 and 13 cc. 1-2 the worker did not use in the years the arrears refer to (art. 21 c. 4). An arrears event that does not state them, among which the una tantum the engine pays itself, is taxed without the reduction, so the tax may be overstated.

    **Applies when:** `contract_renewal_arrears` applies; the run takes the engine code path.

    **Remediation:** Resolved: art. 21 c. 4 TUIR (Normattiva, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1986-12-22;917~art21!vig=, sha256 aafc3e5d5cd7254c7eb52e74051e86f1243b3a7b3cbadcd951daf7bc5e113fc6): 'Gli aventi diritto agli arretrati devono dichiarare al soggetto che li corrisponde l'ammontare delle detrazioni fruite per ciascuno degli anni cui si riferiscono'. The deductions are a fact the worker declares: ArrearsEvent.unused_deductions, and PriorYearTaxFacts.arrears_unused_deductions for the una tantum the engine pays as arrears; unstated, the run carries the missing-fact issue arrears_unused_deductions_unknown. Read on 2026-11-14.

!!! note "pension_extra_deduction_first_employed · pension_fund_contribution · impact unknown · resolved"
    A worker first employed after D.Lgs. 252/2005 came into force may deduct, in the twenty years after the fifth year of membership, the contributions above the annual cap within the room the first five years left, up to half the annual cap (art. 8 c. 6). The withholding agent applies it (AdE circ. 70/E/2007: the employer excludes the deductible contributions from the income of the ritenute): the worker states the deduction of the year as PensionFundEnrolment.extra_deduction, and contributions above the cap left with none stated carry the missing fact extra_deduction.

    **Applies when:** `pension_fund_contribution` applies; the run takes the engine code path.

    **Remediation:** Resolved: the extra deduction is an input of the enrolment.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL Cooperative sociali 2023-2025, testo completo (edizione Legacoopsociali 2025) | associazione | 2025-11-20 | [↗](https://www.legacoopsociali.it/wp-content/uploads/low-LEGACOOP-Contratto-Collettivo-2025-COMPLETO.pdf) |
| Legacoop, circolare 1 febbraio 2024 (rev. 1.1): rinnovo del CCNL cooperative sociali, tabelle dei minimi | associazione | 2024-02-01 | [↗](https://www.legacoop.coop/wp-content/uploads/2024/03/20240307-circolare-rinnovo-CCNL-sociali_rev.1.1.pdf) |
| CNEL T151: verbale di accordo per il rinnovo del CCNL Cooperative sociali, 26 gennaio 2024 | cnel | 2024-01-26 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/179967) |
| CNEL T151: verbale di scioglimento della riserva, 5 marzo 2024, con le tabelle del costo | cnel | 2024-03-05 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/183378) |

??? note "Coverage notes"
    CONSOLIDATED MINIMUMS: base_salary is the minimo contrattuale conglobato mensile of Art. 76 (PDF p. 106) of the Legacoopsociali full text 2025, the same figures as the Legacoop circular of 1 February 2024 and the Ministry D.D. 30/2024 cost tables. Hourly divisor 165 for 38 hours a week (Art. 75). Level B is position B1 of Art. 76.
    
    QUADRO LEVELS: levels E2Q, F1Q, F2Q are modelled as separate levels with fixed_allowances (function allowance EUR 77.47, EUR 154.94, EUR 232.41/month respectively). The base_salary is identical to the corresponding non-Q level; the allowance is fixed and unchanged across tranches. Seniority increments for Q levels carry the same amount as the corresponding base level.
    
    ADDITIONAL MONTHS: 13 until 31 December 2024 (thirteenth month only). From 1 January 2025: 13.5 (thirteenth month + fourteenth month equal to 50% of one monthly salary, paid in June, introduced by the 26 January 2024 renewal).
    
    TRANCHES: February 2024, October 2024 and October 2025 ('con la mensilità di febbraio 2024 / ottobre 2024 / ottobre 2025', verbale 26 January 2024, reserve lifted 5 March 2024). The CCNL 2023-2025 expired on 31 December 2025 (Art. 7); no renewal, una tantum or IVC was found through October 2026, so the October 2025 minimi stay in force.
    
    LEVELS WITH THE SAME BASE: C3 and D1 have identical minimums at each tranche (orders 6/7). D3 and E1 are identical (orders 9/10). Q levels (E2Q/F1Q/F2Q) have the same base as the non-Q level but the next order: the engine allows equal salaries between adjacent levels.
    
    SENIORITY INCREMENTS: one scatto per biennio, at most 5 (Art. 80, pp. 110-111). C3 is printed 20,63 in Art. 80 but 20.66 in the D.D. 30/2024 and CNEL cost tables and in the D1 row: 20.66 kept as derived. Apprentices accrue none (Art. 28 I.5, apprentice_amount 0); the recognised seniority of a qualified ex-apprentice starts at the end of the apprenticeship (caller's SeniorityFact).
    
    APPRENTICESHIP (professionalizzante, Art. 28 L and N, PDF pp. 59-60): category A (A2) and the OSS of C2 18 months (85% / 90% at month 10); categories B and C (B, C1, C3) 24 months (85% / 90% at month 13); D and E 36 months (85% / 90% at month 19), on the minimo of the target position. A1, F and the health profiles are excluded (Art. 28 B.3).
    

## Raw data

The contract file this page is generated from: [`agreement/cooperative-sociali.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/cooperative-sociali.json).

## Usage example

```python
--8<-- "docs/examples/agreement/cooperative-sociali/example.py"
```
