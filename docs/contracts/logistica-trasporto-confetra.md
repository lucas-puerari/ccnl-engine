# CCNL Logistica, Trasporto Merci e Spedizione (Confetra)

| | |
|---|---|
| **CNEL code** | `I100` |
| **Sector** | logistica |
| **Family** | `trasporti-logistica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-12-06 |
| **Workers (est.)** | ~430k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🔍 Reviewed |

[← Contracts index](index.md)

??? note "Signatories"
    - AITI
    - ASSOESPRESSI
    - ASSOLOGISTICA
    - FEDESPEDI
    - FEDIT
    - FISI
    - TRASPORTOUNITO FIAP
    - ANITA
    - Confetra
    - FILT-CGIL
    - FIT-CISL
    - UILTrasporti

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

7 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 200 verified / 3 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🔍 Reviewed | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-12-06 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-06-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-11 | claude-opus-5-5 (ai) | Every payable rule of the file (55 records) read again in the signed testo unico of the renewal of 6 December 2024 (Verbale di accordo 25 September 2025), published by Confetra; the URLs the file cited return 404. | corrected | Corrected: every one of the 36 salary periods. The base salary is the minimo plus the EPA of the tables of pp. 80-81 for non-travelling staff; the file held values about 88-110 EUR too high. The printed Totale of the 1 January 2027 table already includes the minimo increase of 1 June 2027; the Legacoop circular of 19 December 2024 (p. 2) confirms that January 2027 is an EPA-only step, so the period holds minimo plus EPA.<br>Corrected: the Quadri receive the indennità di funzione of 51.65 EUR a month (Art. 6 c. 4, p. 17), which the file lacked.<br>Corrected: the daily quota is 1/22 (Art. 61 c. 3, Sezione prima, p. 86), not 1/26, which applies to a six-day week of non-travelling staff and to Sezione seconda (Art. 73 c. 5).<br>Verified: 14 monthly payments (Artt. 18-19), the accrual of fractions over 15 days (Art. 18 c. 2, Art. 19 c. 2), seniority (Art. 17) and 22 days of leave (Art. 24). Pages are PDF page numbers, equal to the printed ones.<br>Assumed: sickness. Art. 63 A) c. 7-12 keeps the job 245 or 365 days and pays 3 months in full and 5 at half (up to 5 years of service) or 5 and 7, counted over 24 or 30 months; the cumulation model holds one window in whole years for every band, so the rule is not expressible and the file's 100% for 180 days is wrong.<br>Left derived: the overtime rates (30%, 50%, 65%, 75%, Art. 13 c. 6) match, but their start of 2023-05-01 is not stated; the level descriptions are paraphrases.<br>Not modelled: the EDR of Art. 60 c. 8 (10 EUR at level 3S, re-parametrised) for workers in service on 26 January 2011, which affects every entitlement, and level 6J and travelling staff. |
| 2026-10-12 | claude-opus-5-5 (ai) | Sickness rule of art. 63 A), now expressible with a window and steps per seniority band; readiness of the file. | corrected | The sickness rule was assumed (100% for 180 days, not the CCNL's): it is now 90 days in full and 150 at half within 24 months, comporto 245 days, up to 5 years of seniority; 150 in full and 210 at half within 30 months, comporto 365 days, above.<br>With no assumed or missing payable rule left and the salary tables, additional months, divisor and seniority verified on 2026-10-11, the file is promoted to reviewed. |
| 2026-10-12 | claude-opus-5-5 (ai) | Malattie particolarmente gravi (art. 63 cc. 8 and 12). | corrected | The serious illnesses of INPS circ. 95/2016 were a limitation (grave_illness): now paid in full for 18 months and left out of the comporto when SicknessEpisode.serious_illness says so. |
| 2026-10-14 | claude-opus-5-5 (ai) | P1 audit: the salary tables of pp. 80-81 for every tranche, the overtime rates of Art. 13 c. 6 and the remaining derived records. | corrected | The minimo plus EPA of every level at 1.1.2025, 1.1.2026, 1.1.2027 and 1.6.2027 match the bundle.<br>Overtime 30/50/65/75%: verified from 1 January 2025 (the start of the salary series); the unsourced start of 2023-05-01 is dropped.<br>The 50% of the sixth day of a five-day week is not modelled: declared.<br>The EDR of 2011 (re-parametrisation by level not stated) and of 2021 (TFR treatment contradictory, pp. 54 and 83) stay derived. |
| 2026-10-15 | claude-opus-5-5 (ai) | Registry check: CNEL code, name, signatories and term against the 21st CNEL report of CCNLs in force (30 June 2025) and the term clause of the text read in the P1 review. | confirmed | CNEL I100 matches; the report lists the same associations and FILT, FIT, UILTRASPORTI.<br>Term: 'Il presente contratto scadrà il 31 dicembre 2027' (testo unico), the same in the report. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'scatti di anzianità, indennità e altri elementi fissi': the scatti and fixed allowances of the file against the text read in the P1 review. | confirmed | EDR ex accordo 18 maggio 2021 (p. 82, personale non viaggiante): the nine amounts match (Quadri 12,80 to 6° 8,26); 13 mensilità, no effect on other institutes (p. 83). Verified.<br>EDR of Art. 60 c. 8 (p. 85, 10 euro at 3° Super, staff in service on 26 January 2011): the eight amounts match (Quadro 12,89 to 6° 8,26) and the file gates it with in_service_on 2011-01-26. Verified. The 5-euro table of p. 93 belongs to another article and is not modelled here.<br>Scatti (Art. 17) were verified in the P1 review; IND_FUN verified. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'part-time, tempo determinato, apprendistato e periodo di prova': the apprenticeship tracks and the part-time supplementary hours of the file against the text read in the P1 review. | corrected | Tabella A (p. 75) matches the standard track. Tabella B, 90, 95 and 100% for the profili artigiani, was not modelled: added as a track; an apprentice now names it.<br>Part-time supplementary hours at 18% (40% past the annual limit, Art. 56, p. 71): declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'fondi sanitari, previdenza complementare, bilateralità e quote a carico di lavoratore e datore': the pension, health and bilateral contributions of the file against the text read in the P1 review. | corrected | Priamo (Art. 50, pp. 63-64): 1% of the employer and 1% of the worker; no pension fund was modelled: added as an employer fund on the TFR base, derived because the text names the monthly pay.<br>Sanilog (150 euro a year, employer) and Ebilog (3,50 euro a month employer, 0,50 worker, or an EAR of 8 euro): declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'confrontare lordo, netto e costo azienda con esempi indipendenti': a run of the engine against the cost table of the Ministry of Labour (DD 135 of 19 December 2025, impiegati non viaggianti, January 2026). | flagged | Impiegato 3S with 3 scatti, January 2026: minimo plus EPA 2000.37 ((23.644,44 + 360) / 12), scatti 74.37 and EDR 10.00 a month match the table (p. 9); the TFR of the month is the table's TFR base over 13.5 less the 0.5% IVS offset. Match.<br>Deviation: the table applies an employer INPS rate of 29.44%; the engine applies 29.06% from 16 to 50 employees and 29.36% from 51. Cause not established (the table does not state the class of employer and size); decision: flagged for the INPS review of the logistica contribution class. Sanilog (165 euro) and Ebilog (46,20 euro) of the table equal the declared 150 and 42 euro plus the 10% solidarity contribution. INAIL 0.404%: not computed by the engine. No independent net pay example. |
| 2026-10-15 | claude-opus-5-5 (ai) | Closure of the divergence left open by the review 2026-10-15-ai-cost-check: the employer INPS rate against the cost table of the Ministry of Labour (DD 135/2025). | flagged | The table prints 'Inps (29,44%)' on every row, operai and impiegati non viaggianti alike (30,68% for the personale viaggiante), with no composition and no class of employer. The 0.08 points above the 29.36% of the engine fit more than one composition (the whole 0.90% CIGS and a 0.24% maternità, for one), and a single rate for operai and impiegati does not fit the industria class of the file, where the operai pay the 2.22% malattia. The class is not established.<br>Divergence (source_context_missing): Employer INPS rate of an impiegato non viaggiante, January 2026: 29.44% in DD 135/2025 against 29.06% (16-50 employees) or 29.36% (51 and more) in the engine. Cause: The table does not state the INPS class of the employer nor the composition of its rate; the class of the file (industria) is not confirmed. |
| 2026-10-16 | claude-opus-5-5 (ai) | Follow-up of the source_context_missing divergence of 2026-10-15-ai-divergences: the composition of the 29.44% of DD 135/2025 for the personale non viaggiante. | flagged | The INPS rate tables of January 2023 (reproduced by GIA Parma) have no row of 29.44%: impiegati of class industria pay 29.06% from 16 to 50 employees and 29.36% above. The 30.68% of the personale viaggiante of the same decree is the class industria rate of operai up to 15 employees (review 2026-10-16-ai-inps-composition of logistica-trasporto-confetra-viaggiante).<br>The composition of 29.44% and the class of the employer remain unknown; the divergence stays open and its limitation keeps blocking the runs. |
| 2026-10-17 | claude-opus-5-5 (ai) | The INPS sector of the employers of the CCNL against the INPS classification manual, after the review 2026-10-16-ai-inps-composition left the class of the employer open. | corrected | The Manuale di classificazione dei datori di lavoro of INPS (May 2021, ATECO 2007) classifies the activities of this CCNL in two sectors: autotrasporto, traslochi, movimento merci and corrieri in the industria (CSC 11501, 11505, 11507), magazzini di custodia, spedizionieri, intermediari dei trasporti and servizi logistici in the terziario (CSC 70401). The file applied the industria to every employer.<br>Corrected: meta.inps_sectors lists industria and terziario; EmployerProfile.inps_sector states the sector of the employer and the run reads its INPS rates, sickness cover and every rule that follows the sector; a run without it reads the industria with a missing_fact inps_sector blocker.<br>INPS circ. 71/2025 adopted ATECO 2025 from 1 April 2025 and announced a new edition of the manual; that edition was not found: the classification above is the one of the 2021 edition.<br>The 29.44% of DD 135/2025 for the personale non viaggiante is still no INPS rate of either sector: industria impiegati 29.06% (16 to 50 employees) and 29.36% (above 50), terziario 29.31% to 30.11%. The table states neither the class nor the composition; the engine follows the classification of the employer.<br>Divergence (accepted_external_variance): Employer INPS rate of an impiegato non viaggiante, January 2026: 29.44% in DD 135/2025 against 29.06% or 29.36% (industria) and 29.31% to 30.11% (terziario) in the engine. Cause: The cost table of the Ministry of Labour applies one rate to operai and impiegati and states neither the INPS class of the employer nor the composition of the rate; no composition of the INPS rates of the industria or of the terziario of 2026 gives 29.44%. INPS rates follow the CSC of the employer (art. 49 L. 88/1989), which the employer now states. |
| 2026-10-17 | claude-opus-5-5 (ai) | The rate of the supplementary hours of the part-time workers. | corrected | Art. 56 of the testo unico (p. 71), read in review 2026-10-15-ai-contracts (the Confetra site was down on 2026-10-17): supplementary hours at 18%, 40% past the yearly limit. The 18% band is added for OvertimeKind.SUPPLEMENTARY; the 40% needs the yearly count and is not modelled. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice clause (Art. 36, lett. a–d; artt. 18–19, p. 53–54 (art. 36); 42 (artt. 18–19)). | corrected | Notice bands by level, category and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice. |
| 2026-11-01 | claude-opus-5-5 (ai) | Hourly base of the time supplements (art. 13 c. 8, art. 61 c. 1) and the supplements of ordinary Sunday and holiday work (art. 12 c. 4), read in the text layer of the testo unico. AI review only: the same model extracted and checked the values. | corrected | hourly_base_method gross_incl_allowances (was minimo_tabellare), now verified: the retribuzione globale of art. 61 c. 1 divided by 168 (art. 13 c. 8), without the EDR of 2021; the engine derives the hourly rate of an event without one.<br>individual_elements included: art. 61 c. 1 punto 3 counts 'eventuali altri aumenti comunque denominati'.<br>Band FESTIVO added: 50% on holiday work within the ordinary hours (art. 12 c. 4). The night (20/15/25%) and Sunday (20% by day, 50% by night) rates of art. 12 c. 4 are left out: they depend on the guardian role, the shift and the hours of the Sunday, which the request does not carry. |
| 2026-11-05 | claude-opus-5-5 (ai) | The daily divisor of a six-day week of the non-travelling staff, art. 61 c. 3, p. 86 of the testo unico. | confirmed | Art. 61 c. 3 divides by 26 the monthly pay of the non-travelling staff on a six-day week, by 22 otherwise: week_days_methods 6 -> by_26, read when Employment.full_time_week_days is 6. |
| 2026-11-05 | claude-opus-5-5 (ai) | Artt. 51-52 (PDF pp. 64-65) of the Testo Unico of 25 September 2025, text layer. | corrected | Sanilog and Ebilog, owed for every worker of the CCNL, were not modelled: employer cost and worker share were short. |
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: artt. 17 and 57 of the testo unico of 25 September 2025 (pp. 40-41, 73, 75). | corrected | Apprentices accrue the level increments in full: art. 17 c. 1 (pp. 40-41 of the testo unico of 25 September 2025) gives 'Ai lavoratori, per l'anzianità di servizio maturata presso la stessa azienda' a fixed amount of the level each biennio; art. 57 c. 7 (p. 73) counts the apprentice's probation 'agli effetti dell'anzianità di servizio'; cc. 8-9 and tables A-B (pp. 73, 75) apply the percentage to the 'minimo contrattuale' only. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.maternity.<br>Added work_rules.insured_absence.injury. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 71(1)(b,c), (5), cached PDF p. 93; Art. 60(2-3), p. 85. | confirmed | National weekday holidays are within art. 71(b,c); reduced sickness pay reaches full daily actual pay. Injury, patron saint and art. 60 coincident-holiday payment remain outside this rule.<br>A separate review found art. 71 c. 5 restricted to the Sezione seconda (ex Magazzini Generali): the holiday target is removed and kept as a limitation. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 64 c. 1(b), cached Confetra PDF p. 90; maternity integration periods. | corrected | The sixth-month target is 50% inclusive of statutory indemnity, not an additional payment. |
| 2026-11-08 | claude-opus-5-5 (ai) | Level 6 junior classification and pay, PDF pp. 25, 41, 80, 82. | corrected | The 2025 minimum is 1464.53, the biennial step is 18.78, the separate element is 7.58, and the level ceases at the end of 2025; promotion after twelve months applies to hires since 2020. |
| 2026-11-08 | claude-opus-5-5 (ai) | Junior hire cohorts and mandatory cutoff, cached PDF pp. 25, 41, 80, 82. | corrected | The junior minimum of 1464.53 ends with 2025; 2018/2019/2020 cohorts wait 24/18/12 months. Later junior salary values only mirror level 6 to satisfy the no-gap invariant and are never paid; prior-level matured increments and unfinished biennia must be preserved or affected runs refused. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 64 c. 1(b), cached Confetra PDF p. 90; sixth-month parental leave after compulsory maternity. | corrected | The sixth month of absence targets 50% of global pay inclusive of statutory indemnity even when the leave after compulsory maternity is parental. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 56 supplementary hours on either side of the annual limit. | corrected | Art. 56, PDF p. 71: 'non possono superare, annualmente, il 30% della prestazione già concordata' at 18%; 'oltre il limite massimo complessivo annuale ... maggiorazione ... del 40%'. The 18% band remains; the 40% requires caller-split hours with an explicit multiplier because annual cumulative hours are unavailable. Corrected the limitation status to open. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 71(5), section-two eligibility, physical PDF pp. 92-93; sickness and injury holiday targets. | corrected | Only employers covered before 29 January 2005 by the previous agreement qualify for the holiday top-up. |
| 2026-11-10 | claude-opus-5-5 (ai) | Cached Confetra consolidated text pp. 92-93, section-two eligibility and art. 71(5) injury holiday top-up. | confirmed | The existing conditional injury holiday target reaches full actual daily pay; the separate art. 60 coincident-holiday payment remains unmodelled. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 60(1)(b), (2-4) coincident national holiday quota, cached consolidated text pp. 84-85. | confirmed | The national letter (b) holiday quota is 1/22 of monthly global pay on Saturday, Sunday or another holiday; local patron holidays are not calendared. |
| 2026-11-14 | gpt-6-sol (ai) | Part-time supplementary work clause, read by a separate model session. | confirmed | Confirmed: 18% of the hourly quota of the retribuzione globale up to 30% of the agreed annual hours, 40% past it (art. 56 cc. 16-17, PDF p. 70-71). |
| 2026-11-15 | claude-opus-5-5 (ai) | Relevance of the EDR of 18 May 2021, OCR of the scanned renewal, against the research of a separate model session. | corrected | EDR_2021 left out of the daily quota of absences and sickness. |
| 2026-11-15 | gpt-6-sol (ai) | EDR of the renewal of 18 May 2021 and its place in the testo unico, read by a separate model session. | confirmed | Confirmed: the EDR of 18 May 2021 is paid for 13 months and 'non avrà incidenza su alcun istituto contrattuale'; the testo unico keeps it. |
| 2026-11-15 | gpt-6-sol (ai) | Sixth-day overtime of art. 13 c. 6, read by a separate model session. | confirmed | Confirmed: 50% on the overtime of the sixth day for non-travelling staff on a five-day week; 30% on weekday daytime overtime. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (Art. 55, commi 8–9, PDF p. 73): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant EDR_2011 = false: Riservato a lavoratori in servizio al 26 gennaio 2011: non dovuto a nuovi apprendisti.<br>apprenticeship_pct_relevant EDR_2021 = false: Elemento separato dal minimo contrattuale: non subisce la percentuale, dovuto intero ove spettante.<br>apprenticeship_pct_relevant IND_FUN = false: Indennità esclusiva dei quadri; l’apprendistato è ammesso fino al primo livello, non ai quadri: non dovuta.<br>Clause: 8.       Salvo quanto previsto dal successivo comma 9), la durata del contratto di apprendistato è
stabilita dalla tabella A) riportata nel presente articolo che fissa durate differenziate a seconda dei livelli di
inquadramento, definendo altresì per ciascuno di essi il trattamento retributivo da calcolarsi in percentuale sul
minimo contrattuale.
           9.       In deroga a quanto previsto dal |
| 2026-11-28 | claude-opus-5-5 (ai) | Night and shift supplements (art. 12), the trasferta of the non-travelling staff by section (artt. 62 and 79) and the 6J apprentice (art. 6, art. 57 Table A), read in the cited file by sha256 (pdftotext -layout). | corrected | Added: night bands 25% (night), 15% (night_shift) and 20% for the role guardiano on both (art. 12 c. 4, p. 38); hours_paid_apart false, art. 12 c. 1 'nell'ambito del proprio orario normale'.<br>Added: travel_allowance with the art. 62 c. 3 bands for the role affiancato_viaggiante only, the first band above 6 hours (c. 8), TFR above the exemption (c. 7), and the art. 79 diaria of the Sezione seconda as legacy_section (50% of the daily retribuzione di fatto over 26, past 12 hours, without EDR_2021).<br>Corrected: the 6J apprentice was refused; art. 6 promotes it to level 6 after 24 months of apprenticeship (transition_apprentice_months) and Table A pays 6J 75% and 85% (standard track now covers 6J); the level_6j_apprenticeship limitation is resolved.<br>Corrected: the APPRENTICESHIP note cited art. 106; Table A belongs to art. 57 (p. 75). |
| 2026-12-13 | claude-opus-5-5 (ai) | The conglobated minimi and fixed allowances of the impiegati non viaggianti, January 2026, against the labour cost table of the Ministry of Labour (DD 135 of 19 December 2025). | confirmed | PDF p. 9, January 2026: (Retribuzione base + EPA) / 12 equals the bundle's base_salary at levels 5 (1,761.64), 4 (1,850.23), 3S (2,000.37) and Q (2,574.98); EDR / 12 and the Q indennità di funzione / 12 equal its fixed allowances. Levels 3S and Q are verified reference cases. |
| 2026-12-13 | gpt-6-sol (ai) | Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked. | corrected | R1 — MISMATCH: ordinary Sunday 20%/50% bands absent; hourly base and present bands match. R2 — MATCH: six-day nontravelling daily pay = monthly / 26. R3 — MATCH for apprentice full level increments; historical pre-2000 exceptions to five-step maximum. R4 — MATCH for eligible legacy reduced-paid sickness; Oct 4 exclusion not independently evidenced. R5 — MATCH monthly targets 100% × 5 and 50% × 1; exact 150/30 calendar days UNVERIFIABLE. R6 — MATCH actual 2025 6J pay/EDR/step and cutoff; MISMATCH literal post-cutoff 6J salary mirrors. R7 — MATCH 2018–2020 cohorts and cutoff; MISMATCH omitted historic nonapprentice 30-month cohort. R8 — UNVERIFIABLE: sixth-month parental-leave eligibility not explicit in art. 64. R9 — MISMATCH stale “40% not modelled” description; 18%/40% and 30% threshold match. R10 — MATCH legacy 100% sickness/injury holiday top-up; Oct 4 exclusion unverified. R11 — MATCH legacy injury holiday top-up; Oct 4 exclusion unverified. R12 — MATCH 1/22 coincident-holiday quota; Oct 4 2026 statutory inclusion UNVERIFIABLE from supplied sources. R13 — MATCH EDR amounts, 13 months, absence exclusion; TFR expressly includes EDR. R14 — MATCH night/travel/apprentice rates; MISMATCH unconditional `above_exempt` TFR on occasional travel.<br>Corrected: the Sunday work with compensatory rest of art. 12 c. 4 (20% by day, 50% at night) was missing, now DOMENICALE and DOMENICALE_NOTTURNO; the OT_SUPPLEMENTARE description no longer says the 40% is not modelled; the trasferta TFR share is a worker-favourable reading of art. 62 c. 7. Kept: the 6J salaries after 31 December 2025 mirror level 6 and are never paid (every 6J moves to 6 on 1 January 2026), and the 30-month cohort of the 6J hired by 2017 ends before the window. |
| 2026-12-16 | claude-opus-5-5 (ai) | Art. 36 of the signed consolidated text of 25 September 2025: the resignation of the impiegati, the operai and the TFR base, missing from the notice. | corrected | The notice held only the dismissal of quadri and impiegati: the halved resignation (c. 1), the six working days of the operai (c. 1 d) and the TFR count of c. 4 were missing; added from the text layer of the signed PDF, pp. 53-54. |
| 2026-12-16 | claude-opus-5-5 (ai) | Arts. 9 c. 14, 14, 18, 19, 24, 61 c. 3 and the EDR of 18 May 2021 of the signed consolidated text of 25 September 2025, read for the hand oracle of the 3rd level Super. | corrected | The leave accrual was not encoded: the residual ferie, ROL and ex festività were not paid at a termination. Added from arts. 24, 9 c. 14 and 14, with the 1/22 and 1/168 basis of art. 61 c. 3 and the deadline of April of the next year.<br>The quattordicesima was paid in June and the tredicesima with the December pay: art. 19 c. 2 pays it by 10 July, art. 18 c. 1 on 16 December.<br>The EDR of 18 May 2021 entered the leave and notice indemnities, against "non avrà incidenza su alcun istituto contrattuale" (pp. 82-83). |
| 2026-12-16 | gpt-6-sol (ai) | Independent recheck, by a separate model, of every value the same-process reviews of 16 December 2026 checked (notice, payment days of the extra months, leave and permit rules, EDR of 18 May 2021) against the signed consolidated text of 25 September 2025. | confirmed | Art. 36 (pp. 53-54): every dismissal band, the halved resignation of the impiegati, the six working days of the operai, the start on the 1st or the 16th and the TFR count confirmed; the half of 15 days and of a month and 15 days is rounded down to 7 and 22 days, by the decision of 13 December on fractions of a day; the quadri take the rules of the impiegati (L. 190/1985 art. 2 c. 2).<br>Arts. 18 c. 1 and 19 c. 2 (pp. 41-42): the tredicesima on 16 December and the quattordicesima by 10 July confirmed.<br>Arts. 24, 9 c. 14, 14 and 61 c. 3 (pp. 28, 40, 45, 86): 22 days of ferie (26 on six days), the month credited over 15 days, the half-day rounding, 40 hours of ROL, four ex festività, the 1/22, 1/26 and 1/168 bases confirmed. The permits lapse at the end of their year and are paid 'con la retribuzione in atto al momento della scadenza entro il mese di aprile successivo': the engine pays them with the April pay at its rate, which exceeds the December rate when the minimum rises in January (coverage note).<br>EDR of 18 May 2021 (pp. 82-83): the amount of every level, 13 months and no incidence on the contractual institutes confirmed; it stays in the TFR base (art. 37 c. 2, p. 54). Level 6J ends on 1 January 2026 (art. 10, 'passerà al 6° livello'), so its EDR ends with it. |
| 2026-12-18 | claude-opus-5-5 (ai) | Art. 63 A c. 7-14 and B c. 5 bis-10 (pp. 87-89) and art. 77 c. 8 and 11 (pp. 95-96) of the signed consolidated text of 25 September 2025, read on the page images: the work injury of the staff. | corrected | The staff injury rule carried no top-up: an injured worker of section one got INAIL alone, against B c. 5 bis (the total treatment of A c. 12). Added the seniority bands of the travelling bundle.<br>A staff worker of a Sezione seconda employer had no art. 77 rule: added legacy_section_injury, INAIL topped up to 100% of the net pay until recovery, as for the travelling staff.<br>Open: A c. 14 tops up only against the part of the indemnity for the normal monthly pay, grossed up by the worker's contributions; the engine subtracts the whole indemnity, ratei of the extra months included, with no gross-up, and does not offset the ratei part against the extra months. The monthly top-up and the extra months therefore differ from the text. |
| 2026-12-18 | claude-opus-5-5 (ai) | Arts. 51 and 52 of the signed consolidated text of 25 September 2025 (pp. 64-65), read on the page images: Sanilog, Ebilog and the EAR. | corrected | Sanilog left the apprentices out: art. 51 c. 2 covers the permanent workers 'ivi compreso l'apprendistato'.<br>Sanilog and Ebilog were charged in the probation: art. 51 c. 2 covers the workers 'non in prova' and art. 52 c. 2 funds Ebilog 'per ciascun lavoratore in forza, non in prova'. |
| 2026-12-18 | claude-opus-5-5 (ai) | Art. 50 (Previdenza complementare, pp. 63-64) of the signed consolidated text of 25 September 2025, read on the page images: the base of the Priamo contributions. | corrected | Priamo was charged on the 13th and the 14th too: the 1% of each party is 'calcolato sugli elementi della retribuzione mensile', so the extra months now pay none.<br>Open: the engine reads the TFR base of the month, which may hold items the clause does not list (the EDR of art. 60 c. 8): a residual difference of cents. |
| 2026-12-18 | claude-opus-5-5 (ai) | Art. 56 cc. 7-17 of the signed consolidated text of 25 September 2025 (pp. 70-71), read on the page images: elastic clauses and supplementary hours. | corrected | The 15% of the elastic clauses (art. 56 c. 13) was not encoded: an elastic hour had no band and the run asked the caller for the rate. Added for moved hours (premium alone) and added hours (hour plus 15%). |
| 2026-12-19 | claude-opus-5-5 (ai) | The sickness of section two, art. 77 cc. 7-8. | corrected | An employer of section two paid the sickness of section one (art. 63). Art. 77 c. 8 pays the net pay in full for 6 months and at half for 6 more, within 30 months; c. 7 keeps the job 15 months. |
| 2026-12-19 | claude-opus-5-5 (ai) | The EPA of the minimum tables and the apprentice percentage of art. 57. | corrected | The base salary summed the minimo and the EPA, so the apprentice percentage reduced the EPA too; art. 57 c. 8 applies it 'sul minimo contrattuale' and the tables print the EPA apart: the EPA is now an allowance paid whole to the apprentices (maintainer decision of 2026-12-19). |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 50 c. 2 (pp. 63-64), the elements of the Priamo contribution base. | corrected | Priamo was computed on the TFR base of the month, which also holds the EDRs of 2011 and 2021 the clause does not list; it is now the sum of the listed elements (minimo, EPA, scatti, superminimi, indennità di funzione). |
| 2026-12-22 | claude-opus-5-6 (ai) | Priamo enrolment fee: the fund's nota informativa of 29 October 2026, scheda 'I costi' (PDF p. 9). | corrected | The enrolment fee of Priamo, 5.16 EUR of the employer and 5.16 of the worker, was not modelled. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 9, 10, 22, 48, 50, 56 c. 20, 59, 69 and the artisan section arts. 1-2 (PDF pp. 27-30, 44, 63-64, 71, 84, 92, 103-107), read on the text layer of the testo unico. | corrected | The flexible hours had no band: art. 9 c. 16 pays 20%, art. 59 c. 4 (section one) 17% and art. 69 c. 4 (section two) 25%, a premium alone.<br>The ordinary Saturday of a six-day week took no premium and its Sunday the 20% of art. 12: art. 9 c. 2 pays 20% and 35%.<br>The rest day moved without the notice of art. 10 c. 3 had no 40%.<br>The study permits of art. 22 (30 hours a year, 200 in three years) and the two months art. 48 c. 5 adds to the 90 statutory days of the gender-violence leave had no data.<br>A cooperative was offered Priamo alone: art. 50 c. 2 gives it Previdenza Cooperativa, 1% a side on the same base.<br>An artisan firm was charged the Sanilog and the Ebilog: the artisan section gives it EBNA (11.65 a month, or 30 on 13 payments) and SAN.ARTI. (10.42 a month, or 25 on 14). |
| 2026-12-22 | claude-opus-5-6 (ai) | The part of the INPS indemnity set against the top-up of sickness and maternity: arts. 61 c. 1, 63 A cc. 12-15, 64 c. 1 b) of the testo unico (pp. 85-90). | corrected | The whole INPS indemnity was subtracted from the top-up, with no gross-up. Art. 63 A c. 14 subtracts only the part for the minimum, the scatti and the individual increases, grossed up by the worker's INPS rate: the ratei of the 13th and 14th and the share of the EPA, the EDR of 2011 and the function allowance are no longer subtracted.<br>The 50% of the sixth month of maternity was measured on the INPS daily base, ratei included; art. 64 c. 1 b) measures it on the retribuzione globale mensile.<br>Open: whether the ratei share of a sickness or maternity indemnity stays with the worker or is withheld as B c. 8 says for an injury. Letter A and art. 64 state no withholding: the worker keeps it (worker-favourable reading). |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 18 c. 3, 19 c. 3 (PDF p. 42) and 36 cc. 2 and 4 (pp. 53-54): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva). | corrected | The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause is completed by arts. 18 and 19, which name both extra months. The amount does not change. |
| 2026-12-23 | claude-opus-5-6 (ai) | The INAIL indemnity set against the top-up of a work injury: art. 63 B cc. 5 bis, 8 and 9, with A cc. 12 and 14 (pp. 88-89). | confirmed | The whole INAIL indemnity stays set against the top-up, with no gross-up: B c. 5 bis recalls c. 12 of letter A and not c. 14. The text is ambiguous (B c. 9 speaks of the part of the indemnity used for the top-up): the reading that favours the worker applies, under the general criterion of 2026-12-06. Top-up of a full month, level 3 in March 2026, INAIL 1436.95: 509.89 on the whole indemnity, 383.69 under c. 14.<br>Open: B c. 9 leaves the whole INAIL indemnity to the worker when it exceeds the treatment; the ratei part of the INAIL daily pay is not computed. |
| 2026-12-23 | claude-opus-5-6 (ai) | The pay elements by section of the employer and without a territorial agreement: arts. 17, 37, 38, 60 c. 8, 61 and 71 c. 6 of the testo unico (pp. 41, 54-56, 85-86, 93-94). | corrected | The EDR of the workers in service on 26 January 2011 was paid at the amounts of art. 60 c. 8 (Sezione prima) to every employer. Art. 71 c. 6 gives the firms of Sezione seconda half of them (3rd Super and C3: 5.00 and not 10.00): added, chosen by the section the employer states.<br>The norma transitoria of art. 17 for the staff hired before 1 June 2000, 8 increments and not 5, was missing: added for the firms of Sezione prima.<br>The elemento perequativo of art. 38 c. 5 was missing: added, owed only when the employer states that no territorial agreement was reached within the terms.<br>Open in the text: the day the elemento perequativo becomes definitive ('Trascorso tale termine'), and whether its 1.5% is owed on the 14 mensilità (paid: art. 61 c. 1 point 5). An unstated section keeps the EDR of art. 60 and the 8 increments, with a missing fact.<br>The note that a fixed term from 1 January to 31 December is shorter than 12 months for SAN.ARTI. (art. 2, p. 107) is no longer true and is removed. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text. | flagged | Confirmed: arts. 18 c. 3 and 19 c. 3 count the 13th and the 14th for the indemnity.<br>Open: art. 36 c. 4 counts for the TFR the period of notice 'anche se sostituito dalla corrispondente indennità', while art. 37 c. 2 closes the TFR pay on a list ('composta tassativamente') that does not name the indemnity. The file reads the first as the indemnity in the base. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 36 c. 4 and 37 c. 2 (PDF p. 54): whether the indemnity in lieu of notice is in the TFR base. | confirmed | The two clauses can be read against each other; the file did not say so. The opposite reading is now in the provenance; the value is unchanged. |
| 2026-12-23 | gpt-6-sol (ai) | What art. 17 (norme transitorie), art. 60, art. 61 c. 2, arts. 71, 73 c. 5 and 74 of the testo unico say and leave open, read on the pages alone, without the data or our reasoning. | confirmed | Its answers were then compared with the data and agree: 8 increments for the staff of the ex autotrasporto CCNL hired before 1 June 2000; art. 60 c. 2 a 22nd for a Saturday, a Sunday or another holiday, with the holidays the authority adds; art. 71 c. 2 the Sunday only, 1/26 by art. 73 c. 5, no rule for a holiday the authority adds; EDR of 2011 of 10 and 5 euro.<br>NOT THERE: art. 17 gives no amount for the increments matured at the ex magazzini generali between 30 December 1983 and 1 January 2013. |
| 2026-12-23 | gpt-6-sol (ai) | What art. 38 c. 5 and art. 37 c. 2 of the testo unico say and leave open on the elemento perequativo, read on the pages alone, without the data or our reasoning. | flagged | OPEN: whether the 'minimo conglobato' of the 1.5% includes the EPA; the data leaves it out, the other reading pays more.<br>OPEN: how often it is paid (the data: monthly) and whether it counts in the 13th, the 14th and the overtime (the data: it does).<br>Agrees: 1.5%, absorbed by the agreements of the triennio and then definitive, in the TFR unless a second-level agreement excludes it. NOT THERE: how the absence of an agreement is known. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays of Sezione seconda (arts. 71, 73 and 74) against art. 60, and the base of art. 38 c. 5 of the testo unico. | corrected | The further 1/22 for a holiday on a Saturday, a Sunday or another holiday (art. 60 c. 2) was paid by the firms of Sezione seconda too. Art. 71 c. 2 names the Sunday only and art. 73 c. 5 sets the day at 1/26: added as the clause of the legacy section, without 4 October.<br>An unstated section keeps the quota of art. 60, with a missing fact in the months where the two sections pay another amount.<br>The base of the elemento perequativo (art. 38 c. 5) is not defined by the text: both readings on the EPA are now in its provenance; the amounts do not change.<br>Not corrected here: art. 73 c. 5 sets the daily pay of Sezione seconda at 1/26, while the absences are deducted at 1/22 for both sections. |
| 2026-12-23 | gpt-6-sol (ai) | What art. 15 of the testo unico, with arts. 61 and 74, says and leaves open on the cash indemnity, read on the pages alone, without the data or our reasoning. | flagged | Agrees: 5% to the cassiere and 4% to the others, the travelling staff not excluded; the minimo, the increments, the superminimo, the EPA and the EDR of 2011 are in the base, the EDR of 2021 is not; not owed only with a prior written exemption; out of the pay of art. 61 and in the retribuzione globale of art. 74, not in the retribuzione di fatto.<br>OPEN: whether the function allowance of the quadri and the 1.5% of art. 38 are in the base (the data: in); whether the base of an apprentice is the own pay or the minimo of the level (the data: the own pay, the lower of the two).<br>OPEN: whether a non-cashier who keeps the 5% also takes the 4% (the data: one percentage), and the payment in the 13th, the 14th and the months without work, which art. 15 does not name (the data: arts. 61 c. 2 and 74 by section).<br>NOT THERE: the earlier conditions the workers of the ex magazzini generali keep from 29 January 2005. |
| 2026-12-23 | claude-opus-5-6 (ai) | The cash and money-handling indemnity: arts. 15, 37 c. 2, 61 and 74 of the testo unico (pp. 40, 54, 85-86, 94). | corrected | The cash indemnity of art. 15 was missing: 5% for the cassiere, on the levels that hold impiegati, and 4% for the other workers who normally handle money: added as role allowances.<br>Sezione prima pays it on 12 months, outside the retribuzione (art. 61 c. 2); Sezione seconda also in the 13th and the 14th (art. 74).<br>A run that does not state Employment.roles is now incomplete, as in the other CCNLs with a role allowance.<br>Open in the text and read for the worker: the function allowance of the quadri and the elemento perequativo of art. 38 are in the base; an apprentice takes the rate on the own pay, with the EPA whole.<br>Open: the earlier conditions the workers of the ex magazzini generali keep from 29 January 2005 are not in the text.<br>Known limits: in a sickness the indemnity is topped up with the rest of the pay, and the leave left at the termination counts it, where art. 61 c. 2 leaves it out of the retribuzione of Sezione prima: one flag of the engine covers the notice and the leave. |
| 2026-12-23 | claude-opus-5-6 (ai) | What Sezione seconda says on the pay of the ferie left (arts. 24, 61 c. 3 and 73 c. 5) of the testo unico. | confirmed | Sezione seconda, ferie left at the termination: the 1/22 of art. 61 c. 3 is kept over the 1/26 of art. 73 c. 5, which on 22 working days would lower the pay; both are now in the provenance. The amounts do not change. |
| 2026-12-23 | gpt-6-sol (ai) | What arts. 1 and 2 of Sezione quarta - artigiana of the testo unico (pp. 103-107) say and leave open, read on the pages alone, without the data or our reasoning. | flagged | Agrees: the section applies to every artisan firm, the travelling staff included; FSBA 0.45% and 0.15% of the INPS base, with no rate by headcount in the CCNL; SAN.ARTI. 10.42 on 12 months for the permanent workers, the apprentices and the fixed terms of at least 12 months, and 25.00 on 14 payments when not enrolled.<br>OPEN: whether the 11.65 of the agreement of 2021 replaces the earlier fixed amounts (the data: it does), and the 30.00 on 13 payments the earlier 25.00 on 14 (the data: it does, the later clause and the higher yearly amount).<br>OPEN: whether the funds of the section replace the Sanilog and the Ebilog; a note of p. 103 lets the firms of other employer associations join 'gli altri istituti bilaterali' (the data: they replace them).<br>OPEN: who bears the fixed amounts, which the firms pay (the data: the employer). NOT THERE: whether a cooperative can be artisan too and which section prevails. |
| 2026-12-23 | claude-opus-5-6 (ai) | The FSBA of the artisan firms: Sezione quarta art. 1 points 8 and 9 and the table of the agreement of 17 December 2021 (pp. 104, 107), against art. 3 of the Regolamento of the fund. | corrected | The FSBA was missing, and the CCNL did not accept the INPS sector artigianato, so an artisan firm was charged the INPS rates of another sector: both added.<br>The CCNL prints 0.45% + 0.15% alone; the tier above 15 employees comes from the Regolamento of the fund.<br>A firm of the INPS sector artigianato that does not state its sub-sector is now a blocking missing fact: it was charged the Sanilog and the Ebilog with no notice. |
| 2026-12-23 | claude-opus-5-6 (ai) | The daily quota of the non-travelling staff of the firms of Sezione seconda: art. 73 c. 5 (p. 94) against art. 61 c. 3 (p. 86). | corrected | Every daily quota of a firm of Sezione seconda was 1/22, the rate of Sezione prima: 1/26 added.<br>Art. 61 c. 3 also gives 1/26 to the staff on six days in Sezione prima: with that week the two sections divide alike.<br>An employer that does not state its section is now asked for it when the run divides the month by days.<br>The ferie left at the termination stay at 1/22: the reason now rests on art. 24 cc. 1 and 1 bis and art. 24 bis a), which count the days without or with the Saturday. No amount changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | 4 October in the sickness and the injury of the non-travelling staff of Sezione seconda: art. 71 (p. 93) and art. 73 c. 1 (p. 94) against L. 90/1954 art. 2. | confirmed | L. 260/1949 art. 5, extended to sickness and injury by L. 90/1954 art. 2, owes the whole holiday to workers paid by the hours they work. Both sections pay by the month (art. 61 cc. 1 and 4, art. 73 c. 1): leaving out 4 October stands. No amount changes.<br>Only Sezione seconda leaves out 4 October: art. 60 c. 1 b) takes into Sezione prima any holiday the authority adds.<br>Not covered: the cooperative section (art. 9 c. 3, p. 98) speaks of 'cooperative che utilizzano il sistema della retribuzione mensilizzata', so one may pay by the hour. The law would then owe the whole holiday in sickness and injury, and the engine does not model that pay. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 33 cc. 3-5 (p. 52) with art. 37 c. 2 (p. 54): the diaria of a transfer, in both sections. | corrected | The diaria of a transfer was missing: one month of retribuzione globale and a quarter for each member of the family who moves along, added.<br>The quarter is read on the same monthly pay as the worker's diaria: the clause says 'retribuzione mensile' for the family and 'retribuzione globale mensile' for the worker, and defines no second pay.<br>It is left out of the TFR base, whose list in art. 37 c. 2 is closed. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 5 (p. 16), cc. 1 and 4-6: the pay of an employment that ends in the probation. | corrected | The pay to the half or to the end of the month of an impiegato dismissed in the probation past the first month was missing: the run paid the days served. Added.<br>The quadri are read with the impiegati: c. 5 names their term of two months, which has no other use. The reading without them is declared in the provenance. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 45 (p. 61) with arts. 37 c. 2, 38 c. 5 and 61 c. 1: the substitute allowance of the special transports. | corrected | The 9.80% of the minimo owed by the firms of the special transports was missing: added on every level, paid on the employer's choice.<br>The declaration limits the base to the minimo, so the EPA is out.<br>Three readings are declared in the provenance with the amounts of the other one: the 14 payments a year, the TFR base that keeps it in and the sickness that leaves its part of the INPS indemnity to the worker. The CCNL of 1 March 1991, which art. 37 c. 2 cites, was not found. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and premiums in the TFR base: Art. 37 c. 2 - Trattamento di fine rapporto (p. 54). | corrected | Every overtime and premium stayed out of the TFR base, with a notice that the clause was not read.<br>Art. 37 c. 2 is a closed list ('tassativamente') and names neither the overtime nor the premiums of arts. 9, 10, 12, 13 and 56: all out, regular or not. The 'indennità di lavoro notturno a norma del precedente art. 16' of the list is the 0.93 of the travelling staff (p. 40), paid and counted by TravelAllowanceEvent, not the night premium of art. 12. |
| 2026-12-23 | claude-opus-5-6 (ai) | EDR of 18 May 2021 (p. 83), arts. 21 c. 4, 26 c. 3, 31 c. 1 and 54 c. 2. Whether the element is owed in a month wholly without pay. | corrected | EDR_2021: a month wholly without pay still paid it, 7.58 to 12.80 by level. The clauses on the unpaid leaves give no pay of any kind: it is not owed. The other reading is declared. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 20 cc. 2-6, 36 c. 6, 61 c. 3 and 73 c. 5: the deduction of an absence of hours. | corrected | An absence of hours without the hourly rate of the caller was refused, while the CCNL states the hourly quota: 1/168. |
| 2026-12-24 | claude-opus-5-6 (ai) | The working week and the hourly divisor, PDF pages 27, 86 and 94, on the page images. | corrected | The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 39 hours. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 41, 54 bis and 63 A cc. 12-14 and B cc. 8-10, PDF pages 58, 66, 88 and 89, on the page images. | corrected | Art. 63 B c. 9: on the half-pay days the worker keeps the whole INAIL indemnity, the parts for the extra months and the ferie included: they were not computed.<br>Art. 63 A c. 13 can be read by the days or by the whole month: the amounts stay on the days, the reading more favourable to the worker, and the other one is declared with its amount.<br>Art. 54 bis c. 4: the first three days of the fourth and later sickness next to a rest day were paid whole.<br>Art. 41: the paid hours of a meeting outside the working hours, in a unit of up to fifteen, had no rule. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 23, 41, 50 c. 2, 75 and 9 cc. 6, 8, 15 and 16, PDF pages 28, 45, 58, 63, 64, 94, 99 and 103. | corrected | Art. 75: the 0.06 a day of a workplace without a canteen, in the Sezione seconda, had no rule.<br>Art. 50 c. 2: the canteen allowance was left out of the base of the pension fund.<br>Art. 23: the interrupted hours are paid with the events of the engine; nothing changed in the data.<br>Art. 41: the craft and the cooperative sections do not take the eight hours of c. 1; the note says so.<br>Art. 9 cc. 15 and 16: the 50 euro a week and the 8 euro a day of a changed schedule had no rule.<br>Art. 9 cc. 6 and 8: the 35% of the tenth hour and the 10% of a stretched lunch break had no rule; the second was not in the census either. |
| 2026-12-24 | claude-opus-5-6 (ai) | Craft section, art. 5, PDF page 108. | corrected | The reduced pay of a hire over 29 by a craft firm, 85% to 95% of the minimo in the first five years, had no rule.<br>The clause was suspended for the contracts of 1 August 2023 to 31 March 2024: such a hire is refused the reduced pay. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 70 and craft section, art. 1, PDF pages 92, 93 and 103-107. | corrected | The note of the EBNA said that the FSBA is not modelled: it is, as a solidarity fund.<br>Art. 70 c. 3: the 17% of the hours over the 40th of a week in the monthly shift programme of the section two had no rule and no census row. |
| 2026-12-24 | claude-opus-5-6 (ai) | Craft section art. 6 F and art. 20 cc. 7-8, PDF pages 43 and 110. | corrected | The notice a fixed-term worker of a craft firm owes had no rule: six days for an operaio who does not travel, twenty for the others.<br>The seven days INPS owes on the marriage leave of an operaio were not offset: the employer bore the contributions of the whole month. |
| 2026-12-24 | claude-opus-5-6 (ai) | Cooperative section arts. 9, 11 and 63, PDF pages 97 to 101. | corrected | The sickness of a member of a cooperative was paid by art. 63: since 1 January 2025 it follows the number of the event in the calendar year.<br>The work injury of a member was paid by art. 63 B: the second, third and fourth day after it reach 90%. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 4 bis, 11, 17, 24, 55, 56, 57, 59 and 76, PDF pages 16, 31, 33, 36, 41, 45, 46, 60, 68, 69, 71 to 73, 84 and 95. | corrected | The hires of a plan agreed with the unions matured whole ROL, ex festività and days of permit and counted the increments from the hire: art. 4 bis c. 3 reduces them for three years.<br>The flexible hours not recovered at the end of the employment, the on-call allowance and the minimum of a call of the Sezione seconda had no pay.<br>The example in the note of the work injury was on the week of 40 hours: the figures are now those of 39.<br>The staff of the general warehouses in service in 1975 kept 22 days of ferie instead of 25.<br>The staff of the general warehouses in service on 30 December 1983 was paid the increments of the table instead of its frozen ones. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 50, 61 and 66, PDF pages 63, 83, 86, 90 and 91, and the pages of the fund for the employers. | corrected | The FASC of the impiegati and the quadri of the firms in terziario had no rule: 2.5% of the worker and 3.1% of the firm were missing from every payslip.<br>The staff the FASC covers was paid the 1% of the firm to Priamo, which art. 50 c. 2 keeps for the others. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 32 B cc. 2 and 13, PDF pages 50 and 51, on the page images. | corrected | The file had no measure of the damages charged to the worker: the caller stated the sum and the instalment, and nothing kept them within the clause. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 13 (Lavoro straordinario cc. 1 bis and 1 ter, Banca ore) and art. 63 E, PDF pages 38 to 40 and 89, on the page images. | corrected | The file had no rule on the banked overtime: a run with it was refused.<br>The file had no rule on the thermal cures: stated as an illness they were paid the percentages of the illness. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 37 c. 2 and art. 38 on the second-level bonus, PDF page 54 on the page image, 55 and 56 on the text layer. | corrected | The productivity bonus never entered the TFR base, against the sixth item of the list. |
| 2026-12-24 | claude-opus-5-6 (ai) | Craft section art. 8, PDF page 111, and cooperative section art. 61 c. 1, PDF page 98, on the page images. | corrected | The ratei of the extra months could not be paid by the month in a craft firm.<br>A month served in part by the member of a cooperative matured by the threshold of 15 days, not by the hour. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 13 c. 13, PDF page 39. | corrected | The hours of training outside the working time had no band and could only be stated as overtime at 30%. |
| 2026-12-24 | gpt-6-sol (ai) | The testo unico (PDF pages 15-117, those of the clauses encoded), the Priamo note and the FSBA regulation, on the page images alone, in four parts. | confirmed | The model answered 64 questions on the page images alone, without the data or our reasoning. Its answers were then compared with the data field by field: every number it reads on a page is the one in the data.<br>It leaves these points open, and the data hold our reading of each: the notice of a rider and of a driver of qualifica 1 (6 working days, as the operai); the pay past the paid months of an injury; the rate of the eight hours of assembly (the plain hour); the share of the hours of a month in a cooperative, measured on its days from Monday to Friday; the canteen allowance of 0.06 a day counted on 26 days.<br>Not seen on its pages: art. 55 c. 11, art. 32 B c. 1, art. 48 cc. 1-4. The entries of 18 December name parameters.pension_funds[PRIAMO] and work_rules.travel, now parameters.employer_funds and work_rules.travel_allowance: the comparison is on the present fields.<br>Not cleared, because a field holds a value or a choice no page shows: cooperative-members, craft-notice-marriage, flexibility-study-artisan, holiday-law, probation-exit, section-day, section-leave-options. |
| 2026-12-24 | claude-opus-5-6 (ai) | The tables of the minimi and of the EPA, and of the EDR of 2021, PDF pages 80-83, every level and date, by script on the text layer with the values in view: not a blind reading. The values were written by another model, claude-opus-5-5. | confirmed | All 89 amounts of the two files agree, and so does the EDR of 2021 of every level (pp. 82-83). Of the fixed allowances only these two were compared here. The tables of art. 57 (p. 75) reduce the minimo alone and do not say what an apprentice gets of the EPA: paying it whole is our reading, not a line of the page. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 56 c. 22, PDF page 71. | corrected | The ferie matured at one working time and paid or taken at another took the pay in force: 22 days of a year half at full time and half at 20 hours were paid 11 full days to who ended at half time and 22 to who ended at full time. Each is 16.5. |
| 2026-12-24 | claude-opus-5-6 (ai) | The solidarity contribution on the FASC, pages of the fund for the employers read on 24 December 2026. | corrected | The contribution INPS asks for was named in the note of the file alone: the payslip now has a notice with the amount. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadro — quadro with high directional and managerial expertise | € 2,541.12 | 2027-06-01 |
| `1` | Level 1 — management role / area manager | € 2,386.84 | 2027-06-01 |
| `2` | Level 2 — operational unit manager / junior management role | € 2,192.61 | 2027-06-01 |
| `3S` | Level 3 Super — reference technical/operational expert or process manager | € 1,980.37 | 2027-06-01 |
| `3` | Level 3 — highly specialised operator / department coordinator | € 1,926.54 | 2027-06-01 |
| `4` | Level 4 — specialist operator (CED operator) | € 1,832.80 | 2027-06-01 |
| `4J` | Level 4 Junior — recently graded senior operator | € 1,785.27 | 2027-06-01 |
| `5` | Level 5 — qualified operator (specialist warehouse worker) | € 1,747.10 | 2027-06-01 |
| `6` | Level 6 — worker assigned to generic operational support tasks | € 1,633.67 | 2027-06-01 |
| `6J` | Level 6 junior — simple tasks requiring practical training | € 1,633.67 | 2027-06-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 30.99 |
| `1` | € 29.44 |
| `2` | € 26.86 |
| `3S` | € 24.79 |
| `3` | € 24.27 |
| `4` | € 23.24 |
| `4J` | € 22.34 |
| `5` | € 22.21 |
| `6` | € 20.66 |
| `6J` | — |

## Apprenticeship

**standard** (type: `percentage`)  
Destination levels: `1`, `2`, `3`, `3S`, `4`, `4J`, `5`, `6`, `6J`  
percentage: 1.00

**profili_artigiani** (type: `percentage`)  
Destination levels: `1`, `2`, `3`, `3S`, `4`, `4J`, `5`, `6`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "logistica-trasporto-confetra/holiday_during_injury · sickness · impact yes · resolved"
    Art. 71(5) tops up letter (b) and (c) holidays in reduced paid sickness or injury for eligible legacy-section employers when EmployerProfile.legacy_section_applicable is true; an unknown fact blocks the target. The separate art. 60 coincident-holiday quota is calculated for national letter (b) holidays; the local patron holiday and any locally substituted day are not calendared.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: art. 71(5) injury holidays reach full actual daily pay for eligible legacy-section employers; the national coincident-holiday quota is calculated separately; local patron holidays remain outside the calendar.

!!! note "logistica-trasporto-confetra/edr_2021_in_daily_base · absence · impact unknown · resolved"
    EDR: the EDR of EUR 10.33/month (agreement 26 Jan 2001) is conglobated into the minimum pay tables (Art. 61 note). The EDR of art. 60 c. 8 (workers in service on 26 January 2011; art. 71 c. 6 sets half of it for the firms of Sezione seconda, EmployerProfile.legacy_section_applicable true) and the EDR of the agreement of 18 May 2021 (13 mensilità, no effect on other institutes) are paid as allowances; The 2021 EDR 'non avrà incidenza su alcun istituto contrattuale' (renewal of 18 May 2021, CNEL deposit, PDF p. 3, scanned, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/136045, sha256 0462ec99c68e13a4444203cfafba20142016ba20175c443fae43ccdeeb9feb39): absence_relevant false keeps it out of the daily quota of absences and sickness.

    **Applies when:** `absence` applies.

    **Remediation:** Resolved: EDR_2021 has absence_relevant false (renewal of 18 May 2021 read on 2026-11-15).

!!! note "logistica-trasporto-confetra/sixth_day_overtime · overtime · impact yes · resolved"
    SIXTH DAY: Art. 13 c. 6 (p. 39) pays 50% for the overtime of the sixth day of a non-travelling worker whose normal week is spread over five days: OT_SESTO_GIORNO, for an overtime event of kind saturday.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: the sixth-day overtime is the saturday kind with its 50% band (2026-11-15).

!!! note "logistica-trasporto-confetra/health_and_bilateral_funds · bilateral_funds · impact yes · resolved"
    HEALTH AND BILATERAL FUNDS (artt. 51-52, pp. 64-65): Sanilog EUR 150 a year from the employer for the permanent workers with the 10% INPS solidarity, Ebilog EUR 3.50 + 0.50 a month, and the EAR of EUR 8 on 12 months of an employer that does not pay Ebilog, when it states so in EmployerProfile.contractual_funds. An employer of the artisan section (EmployerProfile.subsector artigianato) pays EBNA and SAN.ARTI. in their place; one of the INPS sector artigianato (EmployerProfile.inps_sector) pays the FSBA too (0.45% + 0.15%, 0.75% + 0.25% above 15 employees). An employer of the INPS sector artigianato that does not state its sub-sector is charged the funds of the main sector with a blocking missing fact.

    **Applies when:** `bilateral_funds` applies.

    **Remediation:** Resolved: parameters.health_funds sanilog and ebilog, read on 2026-11-05.

!!! note "logistica-trasporto-confetra/inps_employer_class_unconfirmed · inps_employer · impact unknown · resolved"
    INPS CONTRIBUTION CLASS: the file applies the rates of the industria (impiegati 29.06% from 16 to 50 employees and 29.36% from 51, operai 31.28% and 31.58% with the 2.22% malattia). The cost table of the Ministry of Labour for this CCNL (DD 135 of 19 December 2025) applies 29.44% to operai and impiegati alike, and states neither the INPS class of the employer nor the composition of the rate: the class of a logistica employer is not confirmed, and the employer and worker contributions may differ.

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved: the employer states its INPS sector (EmployerProfile.inps_sector, industria or terziario by the CSC of its ATECO in the INPS manual); without it the run has a missing_fact inps_sector blocker. Tested in tests/integration/ccnl_engine/api/test_engine_modes.py.

!!! note "logistica-trasporto-confetra/level_6j_apprenticeship · base_salary · impact yes · resolved"
    Level 6J uses the 2018, 2019 and 2020 hire cohorts until the mandatory 1 January 2026 promotion. Pre-2018 non-apprentice hires are refused without verified prior classification. An apprentice at 6J is paid 75% and 85% of the 6J minimum in the first and second year (Table A, 6° Junior) and moves to level 6 after 24 months of apprenticeship (art. 6), or on 1 January 2026 if earlier; there it continues on the level 6 row of Table A by the same apprenticeship year (Table A: 'Dopo un biennio di apprendistato al 6° livello Junior il lavoratore prosegue l'apprendistato per un ulteriore anno al 6° livello'). Promotions with matured seniority increments are refused unless the worker states earned increments at their original amounts; that fact preserves the unfinished biennium.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: Level.transition_apprentice_months 24 promotes the 6J apprentice on Apprentice.months_elapsed; the standard track covers 6J (2026-11-28).

!!! note "logistica-trasporto-confetra/part_time_supplementary_rate · overtime · impact yes · resolved"
    PART-TIME SUPPLEMENTARY HOURS: Art. 56 pays 18% of the global hourly pay on supplementary hours up to 30% of agreed annual hours, and 40% on the excess. The rate past the yearly share is paid when the event states the supplementary hours worked earlier in the year and the agreed annual hours (OvertimeEvent.supplementary_hours_before, agreed_annual_hours); without them the base rate is paid and the run carries this limitation. Saturday work has separate Art. 13 rates.

    **Applies when:** `overtime` applies; the run takes the engine code path.

    **Remediation:** Resolved (2026-11-15): the supplementary hours without the earlier hours or the agreed annual hours have a missing_fact supplementary_hours_before or agreed_annual_hours (overtime_supplementary_share_unknown).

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

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.confetra.com/wp-content/uploads/Nuovo-Testo-Unico-del-CCNL-logistica-trasporto-e-spedizione_pulito.pdf | altro | 2024-12-06 | [↗](https://www.confetra.com/wp-content/uploads/Nuovo-Testo-Unico-del-CCNL-logistica-trasporto-e-spedizione_pulito.pdf) |

??? note "Coverage notes"
    Art. 60 c. 2-3: the letter (b) holidays falling on a Saturday, a Sunday or another holiday are paid a further 1/22 of the monthly pay, also in sickness, injury, maternity, leave and permits; the patron saint of the place of work (EmployerProfile.patron_saint_day, or its locally agreed replacement stated there) is one of them. An employer of Sezione seconda (EmployerProfile.legacy_section_applicable true) pays art. 71 c. 2 instead: 1/26, for a Sunday only, 4 October left out.
    
    STAFF: tables for non-travelling staff (clerical employees and sedentary workers). The travelling staff (personale viaggiante, drivers and riders: letters C3 to L of pp. 25-26, tables pp. 81-82) is modelled in logistica-trasporto-confetra-viaggiante.
    
    CONGLOBATED MINIMUMS: base_salary values are the conglobated monthly minimum pay (minimum pay table + contingenza per Art. 61 note + EPA). Primary check: Art. 61 of the consolidated text September 2025 — 'From 1.1.2001 the indennità di contingenza has been conglobated into the minimum pay tables together with the EDR of EUR 10.33 per month'. fixed_allowances is empty for all levels.
    
    HOURLY DIVISOR: 168 hours/month. Primary source: Art. 61 para. 3 consolidated text September 2025 — 'The hourly pay is obtained by dividing the monthly pay by 168'.
    
    DAILY DIVISOR: a day is 1/22 of the month in Sezione prima (art. 61 c. 3, p. 86), by 26 for a week of six days (Employment.full_time_week_days), and 1/26 in Sezione seconda (art. 73 c. 5, p. 94; EmployerProfile.legacy_section_applicable true). It prices the absences, the sick and insured days, the polling days and a month partly employed. A run that needs it asks the section when it is not stated. A day of ferie left at the termination is 1/22 in both: art. 24 c. 1 counts the 22 days of ferie without the Saturday.
    
    TRANCHES: four tranches for level 3S: 1.1.2025 +120 (minimo 90 + EPA 30), 1.1.2026 +40 (minimo), 1.1.2027 +30 (EPA), 1.6.2027 +40 (minimo 10 + EPA 30). Source: the tables of pp. 80-81 of the testo unico of 25 September 2025 and the Legacoop circular of 19 December 2024 (p. 2).
    
    ICE: the Indennità di Copertura Economica (ICE) was a provisional element in force until 31.12.2024. It ceases from 1.1.2025 with the renewal taking effect. base_salary values do not include ICE (ceased element). The consolidated text cites net increases of EUR 230 at 3S compared to the previous pay including ICE — the difference from the algebraic sum of the tranches (EUR 290 from base without ICE) corresponds to the pre-existing ICE value for that level.
    
    ADDITIONAL MONTHS: 14 (tredicesima Art. 18 + quattordicesima Art. 19 consolidated text September 2025).
    
    SENIORITY INCREMENTS: biennial (24-month cadence), max 5 biennial periods. Amounts from Art. 17 consolidated text September 2025. Non-travelling staff. The staff hired before 1 June 2000 has a maximum of 8 (norma transitoria, p. 41), not at the firms of Sezione seconda.
    
    EPA: Elemento Professionale d'Area, a component introduced by the 6.12.2024 renewal, from 1.1.2025. The bundle keeps it as the allowance EPA, apart from base_salary: Confetra circ. 283/2024 calls it an integral part of the minimum pay, which the allowance honours (it enters the extra months, the TFR, the absences and the hourly pay), but art. 57 c. 8 applies the apprentice percentage to the minimo contrattuale alone, so the apprentice is paid the EPA whole (maintainer decision of 2026-12-19).
    
    INPS: meta.inps_sectors lists industria (contribution/2026/industria.json), terziario (contribution/2026/terziario.json) and artigianato (contribution/2026/artigianato.json, the artisan firms of Sezione quarta); EmployerProfile.inps_sector chooses, and without it the run reads the industria with a missing_fact inps_sector blocker (see the INPS SECTOR OF THE EMPLOYER note) (review of 2026-10-30)
    
    APPRENTICESHIP: percentage type from TABELLA A of art. 57 (consolidated text September 2025, p. 75): 75% year 1 (m1-12), 85% year 2 (m13-24), 100% from m25 for levels 1, 2, 3, 3S, 4, 4J, 5, 6; level 6J 75% and 85%, then level 6 after 24 months (art. 6). Level Q excluded (art. 57 c. 6: levels from 6° Junior to 1°). TABELLA B (profili artigiani): 90%, 95%, then 100%.
    
    APPRENTICESHIP TABELLA B (testo unico p. 75): the profili artigiani and equivalent profiles (addetti al magazzinaggio, alla manutenzione veicoli, alla movimentazione) are paid 90% in the first year, 95% in the second and 100% after, not the 75 and 85% of Tabella A. The profile, not the level, selects the table: track 'profili_artigiani' beside 'standard'; set Apprentice.track.
    
    NIGHT AND SHIFT WORK (art. 12 cc. 1-4, p. 38): ordinary night hours 22:00-6:00 (magazzini generali inside a port area 20:00-24:00 and 1:00-5:00) pay 25% outside shifts (night), 15% in shifts (night_shift) and 20% to the guardiano (Employment.roles guardiano) in or out of shifts, on the hourly base of art. 13 c. 8 (monthly pay over 168); the monthly pay covers the hours. Art. 9 cc. 10-13 (p. 28) set the shift breaks and the shorter night turn but no day-shift supplement. Art. 13 c. 7: the supplements do not cumulate, the higher absorbs the lower, except the guardiano, whose night overtime hours also take the 20%: the caller posts them as night work as well. Art. 62 c. 11: a worker on trasferta has no night supplement.
    
    TRASFERTA (art. 62, pp. 86-87; art. 79, p. 96): a non-travelling worker on a mission is refunded its costs (c. 1) and paid no allowance; the staff sent beside the travelling staff on an extra-urban service (Employment.roles affiancato_viaggiante) has the bands of c. 3 for more than 6 hours away. An employer of the Sezione seconda (EmployerProfile.legacy_section_applicable true) pays every worker on a mission 50% of the daily retribuzione di fatto (1/26) past 12 hours (art. 79); its event states the TFR rule, which art. 79 does not set.
    
    TERZO ELEMENTO (art. 61, p. 86 of the consolidated text of 25 September 2025, sha256 99d743d0924958c9cea8e80ec97377763090ad2b3b84d1a4bb8aa5900f0d6e24): a further element (EUR 17.52 at the 3rd level) is due only to workers with seniority up to 30 September 1981. A rare historical case, not modelled on the levels: the caller states it as an individual element (general criterion: rare cases through existing inputs).
    
    PERMITS AT THE DEADLINE: art. 9 c. 14 and art. 14 c. 3 pay the ROL and ex festività not taken in their year 'con la retribuzione in atto al momento della scadenza entro il mese di aprile successivo'. The engine pays them with the April pay of the next year at the hourly quota of that month: when the minimum rises on 1 January the amount is a few cents an hour above the December rate.
    
    FLEXIBLE HOURS (art. 9 c. 16, p. 29; art. 59, p. 84; art. 69, p. 92): the hours above the normal week a calendar balances take a premium alone, OvertimeKind.MULTIWEEK: 20% of the four-month calendars, 17% for the role flessibilita_sezione_prima, 25% for the role flessibilita_sezione_seconda. The event needs Employment.roles, an empty set for the general 20%.
    
    SIX-DAY WEEK AND MOVED REST (art. 9 c. 2, p. 27; art. 10 c. 3, p. 30): ordinary hours on a Saturday of a six-day week take 20% (HolidayWorkKind.SATURDAY_SIXTH_DAY), those on a Sunday 35% with the service orario_sei_giorni of the event (20% without it, art. 12 c. 4), and those on a rest day moved with less than three days of notice 40%, a REST_DAY event of the service riposo_spostato.
    
    INPS SECTOR OF THE EMPLOYER: INPS classifies an employer by the activity it carries out (art. 49 L. 88/1989), not by the CCNL it applies. The Manuale di classificazione dei datori di lavoro of May 2021 (ATECO 2007, PDF pp. 199-206) gives CSC 11501 (industria, trasporti) to 49.41.00 trasporto di merci su strada and 49.42.00 traslochi, 11505 (industria) to 52.24 movimento merci and 52.21.90, 11506 to 52.21.40 interporti, 11507 to 53.20.00 corrieri, and 70401 (terziario, intermediari) to 52.10.10 magazzini di custodia e deposito, 52.29.10 spedizionieri, 52.29.21 intermediari dei trasporti and 52.29.22 servizi logistici. The employers of this CCNL are therefore in the industria or in the terziario, and the artisan firms of Sezione quarta in the artigianato: meta.inps_sectors lists the three and EmployerProfile.inps_sector chooses; without it the run reads the industria and has a missing_fact inps_sector blocker. INPS circ. 71/2025 moved the classification to ATECO 2025 from 1 April 2025 and announced a new edition of the manual, not found in this review: the CSC above are those of the 2021 edition.
    
    Art. 71(5), section two, PDF p. 93: a holiday listed in (b) or (c) during paid, reduced sickness or injury is topped up to the full daily actual remuneration only for employers covered by the carried-forward section (eligibility on p. 92). EmployerProfile.legacy_section_applicable selects the target; an unknown fact blocks the holiday top-up. The section-two daily quota and other section-specific treatment remain unmodelled.
    

## Raw data

The contract file this page is generated from: [`agreement/logistica-trasporto-confetra.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/logistica-trasporto-confetra.json).

## Usage example

```python
--8<-- "docs/examples/agreement/logistica-trasporto-confetra/example.py"
```
