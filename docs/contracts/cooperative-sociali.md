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
| **Readiness** | 🏁 Production |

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
| **Core payroll path** | ✅ |
| **Limits of this contract** | — |

0 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 80 verified / 59 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-11-20 |
| **Last review** | 2026-12-26 |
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
| 2026-12-07 | claude-opus-5-5 (ai) | Artt. 10, 28, 35, 47, 54-60, 71, 75, 77, 78 and 86 of the CCNL Cooperative sociali, testo completo 2025, against the rule proposals of a separate model; every quote read on the text layer of the downloaded PDF (sha256 checked), physical PDF pages. D.M. 148/2014 art. 8 and INPS circ. 27/2019 par. 6 for the detainees of L. 381/1991 art. 4 c. 3-bis. | corrected | Added the per-night allowance and the custody 10% of Art. 54.1, the pronta disponibilità of Art. 58 and the 20 EUR night of Art. 57 as standby, the ferie accrual and termination basis of Art. 60, the 4 days of ex festività, the 26 hours of the night workers, the probation and therapy rules of the sickness and the 24-month track of the titled educatore.<br>Corrected: the Art. 56 shift allowance on the hourly quota of the whole monthly pay ('quota oraria lorda'), not on the minimi only.<br>Closed by maintainer decision of 2026-12-07: inps_rate_not_reconciled (statutory rates item by item, no CUAF exemption), role_conditions_caller_stated (the role is the fact, gated by level), coop_sociali_unmodelled_elements (PTR, primo ingresso, gradualità and the fund quota have no national amount).<br>Added the 95% relief of the detainees of c. 3-bis (D.M. 148/2014 art. 8, still in force pending a new decree), the 0.30% of L. 845/1978 left out: type_b_disadvantaged_exemption closed. |
| 2026-12-13 | claude-opus-5-5 (ai) | The minimi of levels A1-F2 of January 2026 against the labour cost table of the Ministry of Labour (DD 30 of 14 June 2024, national table of January 2026). | confirmed | Table 'GENNAIO 2026' (PDF p. 9), 'Minimi contr.li conglobati' a year over 12: A1 1,359.85, C1 1,545.21, D2 1,727.83, the monthly minimi of the bundle from 1 January 2026. Levels C1 and D2 are verified reference cases (cooperative-sociali_c1_2026_ministry, cooperative-sociali_d2_2026_ministry).<br>Not compared: the three seniority increments and the 'Altre indennità' (3.00% of the minimi) the Ministry assumes for its cost, and its sections B, C and D. |
| 2026-12-13 | gpt-6-sol (ai) | Fixed allowances of the quadro levels E2Q, F1Q and F2Q against Artt. 47, 57, 78 and 81 of the CCNL Cooperative sociali, testo completo 2025, read by a separate model. | corrected | Art. 47 (p. 86): the pay of a quadro is that of its category and position 'oltre che' the indennità di funzione, so the role allowances of E2, F1 and F2 apply to E2Q, F1Q and F2Q too: the professional indemnity of the medico (Art. 78, p. 109, E2 and F1) and of the direttore (F2), the reperibilità in struttura (Art. 57, p. 93), the cassa (Art. 81, p. 111) and the affiancamento (Art. 78, pp. 109-110). The quadro levels held the function allowance only; they now hold the same role-gated allowances as their base level, paid only for a stated role. |
| 2026-12-13 | gpt-6-sol (ai) | Independent recheck, by a separate model, of the health fund (Art. 87), every fixed allowance of every level (Artt. 47, 57, 78, 79, 81) and the coverage notes on allowances and events, against the CCNL Cooperative sociali, testo completo 2025. | corrected | Art. 87 (p. 114): EUR 5 a month from 1 May 2013, EUR 10 from 1 January 2025, employer, permanent staff: match. Apprentices are permanent staff by D.Lgs. 81/2015 art. 41 c. 1 ('contratto di lavoro a tempo indeterminato'); the 10% solidarity contribution on the fund is statutory (D.L. 103/1991 art. 9-bis, L. 166/1991).<br>Fixed allowances: rates and roles of R, C, A, the professional indemnities and the ETDR match; the quadro levels lacked the role allowances of their position, corrected in 2026-12-13-gpt-cooperative-sociali-quadri-allowances.<br>Coverage notes: the quadro and role notes match; the events note did not state the conditions of the shift allowance (Art. 56, at least 5 nights a month) and of the reperibilità in struttura (Art. 57), now stated.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 4 to 3, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes). With them go 1 of the 3 ids of rechecks, whose list the entry no longer covers: 2026-11-08-ai-fixed-elements-audit. |
| 2026-12-23 | claude-opus-5-6 (ai) | How long the maternity top-up lasts: Art. 63 — Tutela della maternità, PDF p. 99 (page image). | corrected | The file counted 150 days of leave, which the clause does not say: "Limitatamente al periodo di astensione obbligatoria": the compulsory leave, with no length of its own.<br>The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 72 (PDF p. 105, page image), on the last day of the injury top-up. | corrected | The top-up ended on the 179th day after the injury: 'dal 1° giorno di assenza e fino al 180° giorno' covers the 180th.<br>RSA Aiop, with the same words, ends after the 180th day too. |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the cash allowance belongs to a common job of the level. | corrected | Art. 81 (p. 111): who 'effettua normalmente maneggio di denaro con onere per errori'. The job lists of art. 47 name no cashier and no job that takes money, at any category.<br>At the levels A1, A2, B, C1, C2, C3, D1, D2, D3, E1, E2, E2Q, F1, F1Q, F2, F2Q a run without the roles has a notice in place of a block. No amount changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | The working week and the hourly divisor, PDF pages 90, 91 and 106, on the page images. | corrected | The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 38 hours. |
| 2026-12-24 | claude-opus-5-6 (ai) | The clauses of the hour of work, of the part time, of the absences, of the quadri and the tables of the two last renewals, on the page images of the text of 2025 (PDF pp. 39, 53, 54, 69, 74, 86, 92, 93, 96, 97, 106) and of 2019 (p. 85). | corrected | The renewal of 26 January 2024 was not recorded: the increases paid in 2026 were left under the ordinary IRPEF instead of the 5% of L. 199/2025 art. 1 c. 7.<br>A quadro of E2, F1 or F2 stated by the category was not paid the indennità di funzione.<br>The hour of overtime was paid on the minimo alone; the clause puts only the maggiorazione on it.<br>The supplementary hours at 27% and the elastic clauses at 2% had no band: the run stopped.<br>An unpaid absence stopped the run unless its rate was stated: the hours are at 1/165.<br>Nothing was said of the premiums in the TFR, and the run left them out: the law puts the regular ones in.<br>The 26th of a holiday was paid in an unpaid leave too: no ordinary pay is there to add it to. |
| 2026-12-24 | claude-opus-5-6 (ai) | Fines, union dues, study hours, recall to arms, enrolment fee of the pension fund and contributo di servizio contrattuale, read on the page images of the signed text. | corrected | Seven clauses of the text had no data: they are encoded with the quote of each article. |
| 2026-12-24 | claude-opus-5-6 (ai) | The two deposits of the CNEL signed by the parties, the renewal of 26 January 2024 (24 pages) and the end of the reserve of 5 March 2024 with the cost tables (7 pages), read whole on the page images and compared with the file and with the edition of 2025; then the articles the renewal does not touch, compared by a script between the editions of 2025 and of 2019. | corrected | The minimi of the three signed tables are those of the file at every level: 48 amounts of 48. The scatti, a third of the three the tables print, are those of the file too.<br>The amounts and the dates of arts. 47 (temporary element 41 and 41), 57, 63, 79 bis, 85 and 87 are the same in the signed agreement, in the edition of 2025 and in the file.<br>The edition of 2025 leaves out a paragraph of the signed art. 79 bis: no 14th for the periods of unpaid leave. The run already accrued none; the quote is now that of the signed page.<br>C3 has a scatto of 20.66 in the signed tables and in the CCNL of 2019: the 20,63 of the edition of 2025 is a misprint.<br>In the signed tables the professional allowances enter the 13th and the 14th: a nurse of D2 has 12.91 and 6.45 more. The run pays the same.<br>LIMIT: the renewal deposits only the articles it changes. These articles that carry an amount, a rate or a number of days are known from the editions of 2019 and of 2025, not from a signed deposit: 26, 28, 33, 41, 42, 48, 50, 52, 53, 54, 55, 56, 58, 59, 60, 61, 62, 64, 69, 70, 71, 72, 75 (divisor 165), 79, 81 and 86, the 50 euro of art. 78, and the final provision on the contributo di servizio. The signed tables confirm the other allowances of art. 78, those of the quadri (art. 47 E) and the scatti (art. 80). No difference of amounts was found between the two editions, but the C3. |
| 2026-12-24 | gpt-6-sol (ai) | Fifty questions in four blind parts, without the data nor our answers. Three on the text of the edition of 2025 (its text layer): pay, scatti, hours, extra months and allowances; ferie, absences, sickness, injury, maternity, permits and discipline; apprenticeship, probation, notice, change of level, funds, travel and TFR. The fourth on extracts of the editions of 2025 and 2019 and of circ. 2/E/2026: the renewal and its 5%, the base of the hour, the TFR, the holidays. The process that keeps this file then compared each answer with the file. | flagged | The minimi, the scatti but C3, the divisors, the percentages and their base, the night and standby amounts, the part time, the days of ferie and of permit, the 180 days, the maternity, the notice (1,801.10 for a C1 with three scatti), the apprentices, the funds, the fines and the allowances agree with the file.<br>Among them: the maternity top-up is 'limitatamente al periodo di astensione obbligatoria', with no number of days; the injury one runs from the first day to the 180th; the hour is a month over 165 for a week of 38 hours.<br>The renewal: the minimi before it are those of the file at every level, 120.00 of a C1 take the 5%, 6.00 a month, and the scatti never do. In six rows the increases printed do not add up to the minimo printed, by 3 cents at most: the file takes the minimi, which are also those of the signed tables.<br>C3: it reads the 20,63 printed in the edition of 2025. The file keeps 20.66, of the signed tables.<br>It leaves these as doubts of the text, and the file declares its reading: the 14th at an end in the probation, paid; the 13th inside the notice indemnity, included; the scatti at a change of level, those of the new level (D1 1,658.23 and not 1,656.16); the day of the higher duties, a 26th; the 150 hours of study of a part-time worker, whole; the union dues, twelve a year.<br>ANSWERED, the recall to arms: silent on ferie, 13th and seniority; accruing them would favour the worker. The file accrues no ferie: art. 64 counts the like period of the leva 'ai soli fini del TFR e degli scatti d'anzianità'. The twelfths of the extra months are paid inside the indemnity.<br>ANSWERED, the new 14th: the circular does not settle whether it takes the 5% whole or on its increase alone (60.00 of a C1, 3.00 of tax). The file takes the increase alone: L. 199/2025 art. 1 c. 7 taxes the increases of pay of the renewal.<br>ANSWERED, a holiday on the rest day in a week of unpaid leave: the clause is silent, and a payment would favour the worker. The file pays none: L. 90/1954 art. 2 lists the absences that keep the pay of the holiday, among the suspensions only the one 'indipendente dalla volontà del lavoratore', and a leave the worker asks for is not one.<br>OPEN, the premiums of overtime and of Sunday work in the TFR: art. 35 refers to the law. The file puts the regular ones in.<br>OPEN, the first three days of an illness: no exclusion in the text, but for longer illnesses the treatment depends on the insurer paying. The file pays them whole.<br>A slip of its arithmetic: ten hours of overtime are 108.82 by its own factors, not 108.70. |
| 2026-12-24 | gpt-6-sol (ai) | Five blind questions on the text layer of arts. 47 (job lists) and 81 (cash allowance) of the edition of 2025, without the data nor our answers. | confirmed | No job of art. 47 is said to handle money or to work at a cash desk.<br>Art. 81: 30.99 a month to who 'effettua normalmente maneggio di denaro con onere per errori'. Neither the level nor the job decides it: it takes the fact of the single worker, as the notice of the run says.<br>It infers that some office jobs (A1, B1, C1, D1, D2, E1) might handle money in practice: the text does not say so. |
| 2026-12-24 | claude-opus-5-6 (ai) | The unpaid absence of a part-timer, arts. 26, 41, 59 and 75 (PDF pp. 51-55, 74, 96 and 106), on the page images. | confirmed | The clauses of arts. 26 F, 41, 59 and 75 are read again. No amount of a full-timer changes, nor of an absence of a part-timer stated in hours. The day of a part-timer was refused; it is now 1/26 of the pay at his hours, declared as our reading with the amount of the other one. |
| 2026-12-24 | gpt-6-sol (ai) | The unpaid absence of a full-timer and of a part-timer, arts. 26, 41, 59 and 75 (PDF pp. 51-55, 74, 96 and 106), on the page images with open questions, without this file nor its answers. | flagged | Confirmed: art. 41 takes the pay of the hours not worked, art. 75 divides by 165 for a week of 38 hours, and art. 26 F sends the hour of a part-timer to art. 75.<br>OPEN: the 1/26 of art. 59 is the pay of a holiday on the weekly rest, and its use for a whole day of absence is an inference, for a full-timer too. The words of art. 41 favour the hours scheduled on the day. The file keeps 1/26 for an absence stated in days and declares the amount by the hour.<br>OPEN: no clause gives the deduction of one day of a part-timer; the text does not settle it for a worker present on fewer days of the week. |
| 2026-12-24 | claude-opus-5-6 (ai) | The clause on an absence of hours, read on the signed text: whether it prices each hour or the day. | confirmed | No change of the amounts: the clause that prices each hour of absence, whatever the day costs, is recorded apart from the 26th of the day. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | confirmed | MATCH: the hour is the monthly pay over 165 (art. 75, p. 106): on 1,720.00 it finds 10.42 for one hour, 31.27 for three and 83.39 for eight at the hourly quota.<br>MATCH: art. 41 (p. 74) takes off the pay 'corrispondente alla non effettuazione delle ore lavorabili'; it does not print the 1/165, which art. 75 gives 'per i vari istituti contrattuali'.<br>DIFFERS, declared: it lists as possible the 1/26 of art. 59 for a whole day, 66.15, printed for a holiday on the rest day. A day stated in working days takes it, hours do not. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: coopsoc (5 packets, 55 questions; blind); cash role (1 packet, 3 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. | corrected | Readings that the second model contradicts and the file keeps, declared; open: note 5: 20.63 printed in art. 80, 20.66 paid; declared.<br>The second model contradicts these notes; read again on the page, the file is right: note 1: the note says itself that the qualification is not automatic; note 9: the note says on which hours the 2% runs, days or month; the reader stopped at its first words.<br>Every note was read: a reading of ours counts as read when the second model had the clause and said whether its words allow it. |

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

**professionalizzante_educatore_titolato_24m** (type: `percentage`)  
Destination levels: `D2`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "apprentice_seniority_simplified · seniority · impact unknown · resolved"
    Apprentices accrue only the CCNL apprentice-specific seniority increment, paid in full: the apprenticeship percentage no longer reduces it a second time. A CCNL that declares no apprentice amount pays none and carries its own open limitation <ccnl_id>/apprentice_seniority, recorded when the level pays matured increments.

    **Applies when:** `seniority` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the remaining CCNLs are tracked by their own apprentice_seniority limitation.

!!! note "sickness_inps_daily_base · sickness · impact unknown · resolved"
    The INPS share of a sick day is computed on the INPS daily base of the episode, on the days INPS pays (the weekdays of an operaio, every day but the national holidays on a Sunday of an impiegato, points 7.2.1 and 7.2.2 of INPS circ. 134368/1981): the retribuzione media globale giornaliera of the month before the illness (INPS circ. 134368/1981 point 11; circ. 55/2024 Allegato 1), whole or partial month, impiegato or operaio, or for the lavoratori dello spettacolo the average pay of the last 40 daily contributions, capped for a fixed-term worker (INPS circ. 132/2021 par. 2.4). The base is a fact of the payroll history the episode states (SicknessEpisode.inps_base).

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

!!! note "gender_violence_daily_base · gender_violence_leave · impact unknown · resolved"
    The INPS indemnity of the gender-violence leave is computed on the pay of the month before, its fixed and continuous items, as the maternity base (art. 24 c. 4 D.Lgs. 80/2015; art. 23 D.Lgs. 151/2001 by INPS circ. 65/2016 par. 1): an operaio's pay over the days worked or paid with the monthly share of the extra months over 25, a month not worked in full over its days worked or paid; the pay of the month before, its days and the pay of a whole month are facts of the leave, missing when not stated. The run keeps its own pay only when the category or the monthly payments of the CCNL are unknown.

    **Applies when:** `gender_violence_leave` applies; the run takes the engine code path.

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

!!! note "inps_minimum_extra_month · inps_employee · impact unknown · resolved"
    A thirteenth or a fourteenth paid by a run of its own is contributed on its pay, and the ordinary run of the same month is still raised to the minimum daily pay of D.L. 463/1983 art. 7 c. 1 when it is below it. No source found says for every employee whether the extra month counts toward the minimum of the month it is paid in. Reading not taken: it counts, as INPS circ. 196/1995 says for the Fondo Volo, so all or part of the raise of the ordinary run is not due and the contributions shown are too high. The same holds for the ratei paid with a month, by consent or at the end of the employment, for the leave left and for the notice indemnity: they are added to the month raised by itself, and the notice of the run states the base of the other reading (full-time workers who leave on 31 March 2026, at every level of every CCNL whose full month is below the minimum: from 0.09 to 38.81 euros for the worker, the most at level I1 of sistemazioni-idraulico-forestali-impiegati, and from 0.30 to 116.88 for the employer, the most at level VI of vigilanza-privata-federdat-gpg; in the files of tier production at most 26.00 and 81.17, at level 1 of autoscuole-unasca). Two texts lean toward the reading not taken for the ratei paid every month and do not settle it: the UniEmens technical document 4.33 of 29 September 2026, pp. 46 and 54, lets RetribTeorica, brought up to the minimum, hold the extra months already in the monthly pay, for the unemployment benefits; INAIL circ. 25/2026, p. 14, counts the extra months in the contractual hourly pay of a part-timer, compared with the hourly minimum, for the INAIL premium. The base of the run of the extra month is the same in both readings. Largest difference measured in 2026 (full time, no apprentices): sistemazioni-idraulico-forestali-impiegati level I1, June and December, 438 euros of base each, 38.72 for the worker and 112.26 for the employer.

    **Applies when:** `inps_employee` applies; the run takes the engine code path.

    **Remediation:** Closed as a declared reading, not by a source: general criterion for a silent text. The run of the extra month and the raised ordinary run carry the notice inps_minimum_base_extra_month, which does not block. An INPS text for every employee that counts the extra month in its month would lower the raise of the ordinary run. A run that adds pay to a month already paid by another run (an adjustment, a settlement after the last month) stays blocked, since there the reading can move the base of the run.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL Cooperative sociali 2023-2025, testo completo (edizione Legacoopsociali 2025) | associazione | 2025-11-20 | [↗](https://www.legacoopsociali.it/wp-content/uploads/low-LEGACOOP-Contratto-Collettivo-2025-COMPLETO.pdf) |
| Legacoop, circolare 1 febbraio 2024 (rev. 1.1): rinnovo del CCNL cooperative sociali, tabelle dei minimi | associazione | 2024-02-01 | [↗](https://www.legacoop.coop/wp-content/uploads/2024/03/20240307-circolare-rinnovo-CCNL-sociali_rev.1.1.pdf) |
| CNEL T151: verbale di accordo per il rinnovo del CCNL Cooperative sociali, 26 gennaio 2024 | cnel | 2024-01-26 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/179967) |
| CNEL T151: verbale di scioglimento della riserva, 5 marzo 2024, con le tabelle del costo | cnel | 2024-03-05 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/183378) |

??? note "Coverage notes"
    CONSOLIDATED MINIMUMS: base_salary is the minimo contrattuale conglobato mensile of Art. 76 (PDF p. 106) of the Legacoopsociali full text 2025, those of February 2024 also in the cost tables of the Ministry, D.D. 30/2024 (PDF p. 186). Hourly divisor 165 for 38 hours a week (Art. 75). Level B is position B1 of Art. 76.
    
    QUADRO LEVELS: levels E2Q, F1Q, F2Q are modelled as separate levels with fixed_allowances (function allowance EUR 77.47, EUR 154.94, EUR 232.41/month respectively). The base_salary is identical to the corresponding non-Q level; the allowance is fixed and unchanged across tranches. The qualifica of quadro is not automatic for a position (Art. 47 E): a worker of E2, F1 or F2 stated as quadro by the category, or by the role 'quadro', is paid the same allowance, and the levels E2Q, F1Q and F2Q state him by the level. Seniority increments for Q levels carry the same amount as the corresponding base level.
    
    ADDITIONAL MONTHS: 13 until 31 December 2024 (thirteenth month only). From 1 January 2025: 13.5 (thirteenth month + fourteenth month equal to 50% of one monthly salary, paid in June, introduced by the 26 January 2024 renewal, Art. 79 bis). The 5% tax of L. 199/2025 art. 1 c. 7 is on the increase of the minimo inside the fourteenth, not on the whole of it: AdE circ. 2/E/2026 p. 5 speaks of the 'soli incrementi retributivi' that go into the twelve monthly pays, the 13th and the 14th, and says nothing of an extra month that is itself new. Declared reading: a withheld tax relief is not applied beyond the text (the circular names the yearly return only for who has no withholding agent). C1 in June 2026: 60.00 at 5%; the wide reading would put the whole 772.61 at 5%, about 95 euro a year more net. No twelfth of the 14th accrues in an unpaid leave: the paragraph is in the signed agreement of 26 January 2024 (deposit CNEL T151 179967, PDF p. 22) and missing from the edition of 2025. An end in the probation pays its twelfths (declared reading).
    
    TRANCHES: February 2024, October 2024 and October 2025 ('con la mensilità di febbraio 2024 / ottobre 2024 / ottobre 2025', verbale 26 January 2024, reserve lifted 5 March 2024). The CCNL 2023-2025 runs to 31 December 2025 and is renewed tacitly without a notice (Art. 7). The file holds no later renewal, una tantum or IVC: its runs keep the October 2025 minimi.
    
    LEVELS WITH THE SAME BASE: C3 and D1 have identical minimums at each tranche (orders 6/7). D3 and E1 are identical (orders 9/10). Q levels (E2Q/F1Q/F2Q) have the same base as the non-Q level but the next order: the engine allows equal salaries between adjacent levels.
    
    SENIORITY INCREMENTS: one scatto per biennio, at most 5 (Art. 80, pp. 110-111). C3 is printed 20,63 in Art. 80 but 20.66 in art. 80 of the CCNL of 2019, in the tables signed on 5 March 2024 (three scatti 61,98), in D.D. 30/2024 and in the D1 row: 20.66 is paid, since C3 and D1 'hanno uguale parametro e retribuzione' (nota esplicativa of Art. 47, PDF p. 84); declared reading, the more favourable one. Apprentices accrue none (Art. 28 I.5, apprentice_amount 0); the recognised seniority of a qualified ex-apprentice starts at the end of the apprenticeship (caller's SeniorityFact).
    
    APPRENTICESHIP (professionalizzante, Art. 28 L and N, PDF pp. 59-60): category A (A2) and the OSS of C2 18 months (85% / 90% at month 10); categories B and C (B, C1, C3) 24 months (85% / 90% at month 13); D and E 36 months (85% / 90% at month 19), on the minimo of the target position. A1, F and the health profiles are excluded (Art. 28 B.3).
    
    INPS: the tax_sector terziario applies the 2026 terziario employer rates of contribution/2026/terziario.json (29.31% to 30.11% by headcount), derived item by item from the statutes. Social cooperatives are classified by INPS by their activity: the INPS Manuale di classificazione dei datori di lavoro (May 2021) gives CSC 70704 (terziario) to 87.30.00 strutture di assistenza residenziale per anziani e disabili, 88.10.00 assistenza sociale non residenziale and 88.91.00 asili nido (41601 too), and 70706 (terziario) to 87.20.00. The 'Inps (28,03%)' of the Ministry D.D. 30/2024 cost tables (PDF p. 186) is, by our sum, the rate above 15 employees of an employer exempt from CUAF (NASpI 0.15 in place of 1.31, CUAF and maternità 0): the tables state neither the headcount nor the exemption, which is a benefit of the single employer, not of the CCNL. The ordinary statutory rates apply item by item, with no CUAF exemption and no employer fact for it: maintainer decision of 2026-12-07 (general criterion: INPS rates by statutory derivation item by item).
    
    TYPE-B COOPERATIVES: the contributions on the pay of the disadvantaged workers of c. 1 'sono ridotte a zero' (L. 381/1991 art. 4 c. 3, PDF p. 248), both shares (INPS circ. 296/1992): Employment.type_b_disadvantaged zeroes them and takes no 0.50% additional IVS from the TFR. The detainees and internees of c. 3-bis, the former patients of the ospedali psichiatrici giudiziari and the convicts admitted to external work take 95% of both shares instead: D.M. 24 luglio 2014 n. 148 art. 8 c. 1, 'sono ridotte nella misura del 95 per cento per gli anni a decorrere dal 2013 e fino all'adozione di un nuovo decreto ministeriale' (copy annexed to INPS circ. 27/2019, PDF p. 7, sha256 b941c6632a8d271ee6f565cc4a54390145bbaee97e542cf378ea81b14d2d1ee2); the relief leaves out the 0.30% of L. 845/1978 art. 25 c. 4 and covers the 0.50% additional IVS (INPS circ. 27/2019 par. 6, PDF p. 5, sha256 3607a14037514c0f9512fa47f224927ac584ed4ddf02f372020615b08dd29940). Employment.type_b_detainee states it, during the detention and for the 18 or 24 months after it (art. 8 c. 2); no 0.50% is taken from the TFR, which the circular allows (maintainer decision of 2026-12-07, general criterion: worker-favourable reading).
    
    EVENTS, LEAVE AND SECOND-LEVEL ITEMS (2026-12-07). Art. 54 night work: EUR 12.39 a night beyond four hours up to eight, EUR 6.20 beyond two up to four, nothing up to two (NightShiftEvent with shifts and service 'oltre_4_ore' or 'da_2_a_4_ore'); the night-only custody staff not on shifts take 10% of the gross hourly pay for each hour instead (service 'custodia_notturna'); not due with the Art. 56 shift allowance (ShiftWorkEvent). Art. 55: 15% of the minimi on Sunday and holiday hours (supplement bands). Art. 56: 10% of the quota oraria lorda on every shift hour, on the hourly quota of the whole monthly pay, owed only in services on rotating shifts over the 24 hours with at least 5 nights a month for the worker ('comprensivi di almeno 5 notti al mese', p. 93): the caller states ShiftWorkEvent only then. Art. 57: EUR 77.47 a month by role (residential services where the worker is on standby staying in the structure on a schedule, p. 93), EUR 20 a night with 7 hours of standby 00-07 (StandbyEvent kind 'night'). Art. 58: pronta disponibilità EUR 1.55 an hour on turns of 4 to 12 hours (StandbyEvent hours), the calls as overtime of Art. 53. Art. 53: the hour at the whole pay over 165 and 15%, 30%, 30% or 50% of the minimo over 165; the clause is silent on the hour. Art. 26: supplementary hours of a part time at 27% of the whole hourly pay, out of the TFR; 2% on the hours moved (OvertimeKind elastic placement: all the hours the contract sets for the days moved, or for the month when they pass 30% of it) and on the hours added by an elastic clause. Art. 41: an unpaid absence stated in hours costs 1/165 an hour, in working days 1/26 a day. Art. 59: the 1/26 of a holiday on the rest day and the 4 November (sunday_holidays), not in an unpaid absence the worker chose or caused (AbsenceEvent.reason). Art. 60: ferie of 26 days by twelfths (a fraction above 15 days counts whole), paid at 1/26 at the end of the employment, and the 4 days of ex festività (giornate_permesso). Art. 54.2: the 26 hours a year of the night workers (ROL of the role 'lavoratore_notturno'). Art. 71 and Art. 28 M: no integration during the prova (EmploymentPeriod.probation_until), comporto of 12 months in 36 with the life-saving therapy days left out. Art. 28 N.2: the educatore professionale with the specific title on D2 takes the 24-month track (Apprentice.track 'professionalizzante_educatore_titolato_24m'). No national amount, closed by maintainer decision of 2026-12-07 (general criteria): the PTR of Art. 10 is set by the territorial agreement and stated by the caller as a BonusEvent, outside the TFR as the clause wants ('non è utile ai fini del calcolo di alcun istituto di legge o contrattuale'); the salari di primo ingresso of Art. 2 B.4 have no national rate, so the minimum is paid (worker-favourable reading); the territorial gradualità of Art. 77 can only delay a tranche, so the national dates apply (worker-favourable reading; the February 2024 tranche is excluded from any slip); the EUR 10 quota d'iscrizione of Previdenza Cooperativa (Art. 86) is a one-off employer fee to the fund, neither pay nor a contribution on pay, left out (rare case).
    
    Role allowances of the cooperative sociali: the role code is the worker fact (Employment.roles) and the data gates each by level and date: 'educatore_etdr' on D1 only, from 1 January to 31 December 2025, for an educatore of the servizi per l'infanzia (DM 378/2018) or socio-pedagogico (L. 205/2017 c. 597) (Art. 47); 'medico' on E2 and F1 (Art. 78 pays the indennità to the profile medico, which Art. 47 places in E2 and, with five years in the cooperative sector, in F1: the five years decide the level, not the allowance); 'reperibilita_struttura' for the standby with the duty to stay in a residential structure as programmed by the cooperative (Art. 57); 'affiancamento_inserimento' for the months of the assignment (Art. 78: 'riconoscerà' read over 'potrà', the worker-favourable reading). The caller states the role only when its condition holds: maintainer decision of 2026-12-07 (general criterion: ask the caller the least possible, the role is the fact).
    

## Raw data

The contract file this page is generated from: [`agreement/cooperative-sociali.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/cooperative-sociali.json).

## Usage example

```python
--8<-- "docs/examples/agreement/cooperative-sociali/example.py"
```
