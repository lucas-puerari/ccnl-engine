# CCNL Logistica, Trasporto Merci e Spedizione (Confetra) - Personale viaggiante

| | |
|---|---|
| **CNEL code** | `I100` |
| **Sector** | logistica |
| **Family** | `trasporti-logistica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-12-06 |
| **Workers (est.)** | ~430k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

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

2 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 182 verified / 29 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-12-06 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-06-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-11 | claude-opus-5-5 (ai) | Inherited from logistica-trasporto-confetra, of which this file is a copy: the review covered that file's levels; here it stands for the shared rules (work rules, parameters) only. Every payable rule of the file (55 records) read again in the signed testo unico of the renewal of 6 December 2024 (Verbale di accordo 25 September 2025), published by Confetra; the URLs the file cited return 404. | corrected | Corrected: every one of the 36 salary periods. The base salary is the minimo plus the EPA of the tables of pp. 80-81 for non-travelling staff; the file held values about 88-110 EUR too high. The printed Totale of the 1 January 2027 table already includes the minimo increase of 1 June 2027; the Legacoop circular of 19 December 2024 (p. 2) confirms that January 2027 is an EPA-only step, so the period holds minimo plus EPA.<br>Corrected: the Quadri receive the indennità di funzione of 51.65 EUR a month (Art. 6 c. 4, p. 17), which the file lacked.<br>Corrected: the daily quota is 1/22 (Art. 61 c. 3, Sezione prima, p. 86), not 1/26, which applies to a six-day week of non-travelling staff and to Sezione seconda (Art. 73 c. 5).<br>Verified: 14 monthly payments (Artt. 18-19), the accrual of fractions over 15 days (Art. 18 c. 2, Art. 19 c. 2), seniority (Art. 17) and 22 days of leave (Art. 24). Pages are PDF page numbers, equal to the printed ones.<br>Assumed: sickness. Art. 63 A) c. 7-12 keeps the job 245 or 365 days and pays 3 months in full and 5 at half (up to 5 years of service) or 5 and 7, counted over 24 or 30 months; the cumulation model holds one window in whole years for every band, so the rule is not expressible and the file's 100% for 180 days is wrong.<br>Left derived: the overtime rates (30%, 50%, 65%, 75%, Art. 13 c. 6) match, but their start of 2023-05-01 is not stated; the level descriptions are paraphrases.<br>Not modelled: the EDR of Art. 60 c. 8 (10 EUR at level 3S, re-parametrised) for workers in service on 26 January 2011, which affects every entitlement, and level 6J and travelling staff. |
| 2026-10-12 | claude-opus-5-5 (ai) | Inherited from logistica-trasporto-confetra, of which this file is a copy: the review covered that file's levels; here it stands for the shared rules (work rules, parameters) only. Sickness rule of art. 63 A), now expressible with a window and steps per seniority band; readiness of the file. | corrected | The sickness rule was assumed (100% for 180 days, not the CCNL's): it is now 90 days in full and 150 at half within 24 months, comporto 245 days, up to 5 years of seniority; 150 in full and 210 at half within 30 months, comporto 365 days, above.<br>With no assumed or missing payable rule left and the salary tables, additional months, divisor and seniority verified on 2026-10-11, the file is promoted to reviewed. |
| 2026-10-12 | claude-opus-5-5 (ai) | Travelling staff: levels, salary tables of the four tranches, seniority, EDR 2011 and 2021, apprenticeship, overtime, against the signed testo unico (Verbale 25 September 2025). | corrected | This file was created from logistica-trasporto-confetra for the travelling staff, which that file left out: same rules and review history, with the travelling levels, seniority amounts, EDR and apprenticeship tracks.<br>51 of the 52 salary values equal minimo plus EPA and the printed Totale of pp. 81-82; F2 prints a Totale 0.06 above the sum at every tranche. The Legacoop circular of December 2024 confirms the F2 minimo (1.791,51 + 87,63), so the Totale is the misprint: F2 takes the sum and stays derived.<br>Saturday and Sunday overtime of the travelling staff is 30% (art. 13 c. 6); the engine has one holiday band, left as a limitation.<br>Tabella B (p. 75) reads by year: drivers A3-C3 over 5 years and D2-F2 over 4, 90% the first year, 95% the second, 100% after. |
| 2026-10-12 | claude-opus-5-5 (ai) | Weekend overtime and working time of the travelling staff (artt. 11, 11 bis, 13). | corrected | Sunday overtime of the travelling staff is 30% (art. 13 c. 6), not the 65% of the holiday band: new band OT_RIPOSO on the rest_day overtime kind.<br>The 47-hour regime of art. 11 bis changes the overtime threshold, not the pay: the hourly divisor is 168 under every regime (art. 13 c. 8); the limitation travelling_working_time is closed. |
| 2026-10-12 | claude-opus-5-5 (ai) | Malattie particolarmente gravi (art. 63 cc. 8 and 12). | corrected | The serious illnesses of INPS circ. 95/2016 were a limitation (grave_illness): now paid in full for 18 months and left out of the comporto when SicknessEpisode.serious_illness says so. |
| 2026-10-12 | claude-opus-5-5 (ai) | Indennità di trasferta of the travelling staff (art. 62). | corrected | The allowance amounts of art. 62 c. 3 from 1.1.2025 and the TFR rule of c. 7 are now CCNL data: a TravelAllowanceEvent without daily_amount takes the amount of its hours away. |
| 2026-10-16 | claude-opus-5-5 (ai) | The employer INPS rate of the personale viaggiante in the cost table of the Ministry of Labour (DD 135 of 19 December 2025) against the INPS rate tables and the classes of the bundle. | flagged | DD 135/2025 prints 'Inps (30,68%)' on every table of the personale viaggiante, with no composition, no class of employer and no number of employees.<br>30.68% is, to the cent, the employer rate of an INPS class industria employer up to 15 employees for operai and intermedi: IVS 23.81 + NASpI 1.61 + CUAF 0.68 + CIG ordinaria 1.70 + Fondo garanzia TFR 0.20 + malattia 2.22 + maternità 0.46 (INPS tables of January 2023 reproduced by GIA Parma, row 'Industria, aziende fino a 15 dipendenti, Operai - Intermedi'). The engine applies the same 30.68% to an operaio viaggiante of an employer up to 15 employees, and 31.28% from 16 to 50 and 31.58% above (CIG straordinaria 0.90 and the higher CIG ordinaria): match for the smallest band, no evidence for the others.<br>Not established: whether the Ministry assumes an employer up to 15 employees or a class other than industria. A press article (Euroconference, 24 November 2021) classifies a road haulage employer in the INPS sector terziario, CSC 7.04.01, which would give other rates; the class is a fact of the employer, so it is not decided here. |
| 2026-10-17 | claude-opus-5-5 (ai) | The INPS sector of the employers of the CCNL against the INPS classification manual, after the review 2026-10-16-ai-inps-composition left the class of the employer open. | corrected | The Manuale di classificazione dei datori di lavoro of INPS (May 2021, ATECO 2007) classifies the activities of this CCNL in two sectors: autotrasporto, traslochi, movimento merci and corrieri in the industria (CSC 11501, 11505, 11507), magazzini di custodia, spedizionieri, intermediari dei trasporti and servizi logistici in the terziario (CSC 70401). The file applied the industria to every employer.<br>Corrected: meta.inps_sectors lists industria and terziario; EmployerProfile.inps_sector states the sector of the employer and the run reads its INPS rates, sickness cover and every rule that follows the sector; a run without it reads the industria with a missing_fact inps_sector blocker.<br>INPS circ. 71/2025 adopted ATECO 2025 from 1 April 2025 and announced a new edition of the manual; that edition was not found: the classification above is the one of the 2021 edition. |
| 2026-11-01 | claude-opus-5-5 (ai) | Hourly base of the time supplements (art. 13 c. 8, art. 61 c. 1) and the supplements of ordinary Sunday and holiday work (art. 12 c. 4), read in the text layer of the testo unico. AI review only: the same model extracted and checked the values. | corrected | hourly_base_method gross_incl_allowances (was minimo_tabellare), now verified: the retribuzione globale of art. 61 c. 1 divided by 168 (art. 13 c. 8), without the EDR of 2021; the engine derives the hourly rate of an event without one.<br>individual_elements included: art. 61 c. 1 punto 3 counts 'eventuali altri aumenti comunque denominati'.<br>The travelling staff take 50% on Sunday and holiday work (art. 12 c. 4): bands VIAG_DOMENICA and VIAG_FESTIVO. |
| 2026-11-05 | claude-opus-5-5 (ai) | Artt. 51-52 (PDF pp. 64-65) of the Testo Unico of 25 September 2025, text layer. | corrected | Sanilog and Ebilog, owed for every worker of the CCNL, were not modelled: employer cost and worker share were short. |
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: artt. 17 and 57 of the testo unico of 25 September 2025 (pp. 40-41, 73, 75). | corrected | Apprentices accrue the level increments in full: art. 17 c. 1 (pp. 40-41 of the testo unico of 25 September 2025) gives 'Ai lavoratori, per l'anzianità di servizio maturata presso la stessa azienda' a fixed amount of the level each biennio; art. 57 c. 7 (p. 73) counts the apprentice's probation 'agli effetti dell'anzianità di servizio'; cc. 8-9 and tables A-B (pp. 73, 75) apply the percentage to the 'minimo contrattuale' only. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 71(1)(b,c), (5), cached PDF p. 93; Art. 60(2-3), p. 85. | confirmed | National weekday holidays are within art. 71(b,c); reduced sickness pay reaches full daily actual pay. Injury, patron saint and art. 60 coincident-holiday payment remain outside this rule.<br>A separate review found art. 71 c. 5 restricted to the Sezione seconda (ex Magazzini Generali): the holiday target is removed and kept as a limitation. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 71(5), section-two eligibility, PDF pp. 92-93; sickness holiday target. | corrected | Only legacy-section employers qualify; injury treatment is still absent for travelling staff. |
| 2026-11-10 | claude-opus-5-5 (ai) | Cached Confetra consolidated text pp. 92-95, arts. 71(5) and 77(8,11): travelling injury and holiday top-up. | confirmed | Art. 77(8) integrates work injury to full actual net pay until clinical recovery; art. 71(5) tops up a reduced-pay holiday to full actual pay only for eligible section-two employers. The distinct coincident-holiday payment remains open. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 60(1)(b), (2-4) coincident national holiday quota, cached consolidated text pp. 84-85. | confirmed | The national letter (b) holiday quota is 1/22 of monthly global pay on Saturday, Sunday or another holiday; local patron holidays are not calendared. |
| 2026-11-15 | claude-opus-5-5 (ai) | Relevance of the EDR of 18 May 2021, OCR of the scanned renewal, against the research of a separate model session. | corrected | EDR_2021 left out of the daily quota of absences and sickness. |
| 2026-11-15 | gpt-6-sol (ai) | EDR of the renewal of 18 May 2021 and its place in the testo unico, read by a separate model session. | confirmed | Confirmed: the EDR of 18 May 2021 is paid for 13 months and 'non avrà incidenza su alcun istituto contrattuale'; the testo unico keeps it. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (art. 50 apprendistato, PDF p. 73): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant EDR_2011 = false: Percentuale sul solo minimo contrattuale; EDR 2011 riservato ai lavoratori già in servizio nel 2011; EDR 2021 è elemento distinto, non minimo.<br>apprenticeship_pct_relevant EDR_2021 = false: Percentuale sul solo minimo contrattuale; EDR 2011 riservato ai lavoratori già in servizio nel 2011; EDR 2021 è elemento distinto, non minimo.<br>Clause: inquadramento, definendo altresì per ciascuno di essi il trattamento retributivo da calcolarsi in percentuale sul
minimo contrattuale. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: none.shift_work.<br>Left out: bands[0:night]: work/role/rate not applicable (personale viaggiante cui spetta l'indennità di trasferta). |
| 2026-12-06 | claude-opus-5-5 (ai) | The employer option of art. 60 c. 7 (patron saint holiday or 10 hours of paid permits) and its default by the maintainer decision of 2026-12-06, against the signed testo unico. | corrected | The file paid the patron as a holiday with no way for the employer to state the art. 60 c. 7 replacement.<br>Art. 60 c. 7 pays the permits not taken as art. 9 c. 14 does (p. 28): they lapse at 31 December and are paid at the pay in force at that date by the next April; the accrual and the payout are not modelled. |
| 2026-12-06 | claude-opus-5-5 (ai) | The leave ledger of the travelling staff: ferie accrual (art. 24 c. 1-4), the 32 hours of the abolished festivities of art. 14, the 4.5 permit days of art. 11 c. 11, the 10 patron hours of art. 60 c. 7, their lapse and payout (art. 9 c. 14) and the daily and hourly pay of art. 61 c. 3, against the signed testo unico; closes travelling_allowances and patron_permit_accrual. | corrected | The file accrued no leave: ferie, the abolished festivities, the 4.5 days and the patron hours were neither accrued nor paid.<br>Art. 11 c. 11 (p. 32) states no lapse, payout, month fraction or part-time rule for the 4.5 days: lapse with the December pay as art. 9 c. 14, month fraction of art. 24 c. 2, whole days for a part time, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading).<br>Art. 60 c. 7 (p. 85) accrues the 10 hours on the patron day and pays those not taken as art. 9 c. 14 (p. 28): paid with the December pay at the pay in force at the lapse, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading). |
| 2026-12-07 | claude-opus-5-5 (ai) | The night work of the travelling staff: art. 12 c. 2 and 4, art. 13, art. 16, art. 62 c. 11 and the night clauses of the special sections, against the signed testo unico. | corrected | The file had no night band: the night work was left to the caller. Art. 12 c. 4 excludes the travelling staff from the night maggiorazioni: band VIAG_NOTTE at 0%.<br>Art. 62 c. 11 removes the night part of the art. 13 overtime of a worker on trasferta: the weekend overtime note said a night hour is always night overtime at 50%; corrected. |
| 2026-12-13 | gpt-6-sol (ai) | Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked. | corrected | R1 — MATCH: global pay/168, individual increases, 50% Sunday/holiday and 0% ordinary night. R2 — MATCH: apprentice increments at level amounts, biennial up to five (historical eight-increment exception outside apprentice scope). R3 — MATCH: conditional section-two reduced-paid-sickness holiday top-up. R4 — MATCH: legacy-section eligibility and conditional sickness holiday. R5 — MISMATCH: unconditional 100%-net injury to recovery incorrectly applies section-two art. 77 to section-one travelling staff; art. 63 gives 3/5 months full then 5/7 months half. R6 — MATCH for section-one art. 60; MISMATCH if unconditional rule is applied to section-two employers (Saturday/1⁄22 not in art. 71). R7 — MATCH: 2021 EDR level amounts and 13-month non-incidence on contractual institutes.<br>Corrected: the work injury of the travelling staff of section one is the total treatment of art. 63 A 12 (100% then 50% of the gross retribuzione globale, 3+5 or 5+7 months), not the 100% net of art. 77 of section two, which stays for an employer of the legacy section (legacy_section_injury). Kept: the Saturday coincidence and 1/22 of art. 60 (section one) for every employer; section two's art. 71, a day on a Sunday only, is not modelled apart. |
| 2026-12-16 | claude-opus-5-5 (ai) | The termination notice of art. 36 for the travelling staff, from a proposal by gpt-6-sol on the signed consolidated text. | corrected | The quotes match the text layer of the signed PDF (sha256 recorded), pp. 53-54. The proposal left the TFR base unset: c. 4 counts the notice paid in lieu for the TFR. |
| 2026-12-16 | claude-opus-5-5 (ai) | Arts. 18 and 19 of the signed consolidated text of 25 September 2025, common to the travelling staff. | corrected | The quattordicesima was paid in June and the tredicesima with the December pay: art. 19 c. 2 pays it by 10 July, art. 18 c. 1 on 16 December. |
| 2026-12-18 | claude-opus-5-5 (ai) | Arts. 51 and 52 of the signed consolidated text of 25 September 2025 (pp. 64-65), read on the page images: Sanilog, Ebilog and the EAR. | corrected | Sanilog left the apprentices out: art. 51 c. 2 covers the permanent workers 'ivi compreso l'apprendistato'.<br>Sanilog and Ebilog were charged in the probation: art. 51 c. 2 covers the workers 'non in prova' and art. 52 c. 2 funds Ebilog 'per ciascun lavoratore in forza, non in prova'. |
| 2026-12-18 | claude-opus-5-5 (ai) | Art. 62 c. 8 of the signed consolidated text of 25 September 2025, read on the page image: the first band of the travelling staff's trasferta. | corrected | The first trasferta band paid at exactly six hours away: art. 62 c. 8 pays it only past six hours, so the band now starts after the sixth hour (hours_from_exclusive). |
| 2026-12-18 | claude-opus-5-5 (ai) | Art. 56 cc. 7-17 of the signed consolidated text of 25 September 2025 (pp. 70-71), read on the page images: elastic clauses and supplementary hours. | corrected | The travelling bundle had no part-time premium although art. 56 names the parametri I and L (cc. 4, 8 bis, 12, 14): added the 18% supplementary band, the 40% past 30% of the agreed annual hours (cc. 16-17) and the 15% of the elastic clauses (c. 13). |
| 2026-12-18 | claude-opus-5-5 (ai) | Art. 64 of the signed consolidated text of 25 September 2025 (p. 90), read on the page image: the maternity top-up of the Sezione prima. | corrected | The travelling bundle had no maternity top-up: a travelling worker on maternity leave got the INPS indemnity alone. Art. 64 c. 1 b) gives the whole retribuzione globale for the first five months and half of it for the sixth, as the staff bundle already modelled.<br>Open: art. 64 imports the criteria of art. 63 A c. 14, which subtract only the part of the indemnity for the normal monthly pay, grossed up by the worker's contributions; the engine subtracts the whole indemnity, with no gross-up. The monthly top-up differs from the text. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 6 (Rider, p. 26) of the signed consolidated text of 25 September 2025, read on the page: the steps of the parametri 110, 116 and 119. | corrected | The rider levels had no step: a rider stated at parametro 110 stayed there. Art. 6: 'Lettera I [...] parametro 110 che trascorsi 6 mesi passerà al parametro 116; Lettera L [...] parametro 110 che trascorsi 6 mesi passerà al parametro 116 e trascorsi ulteriori 9 mesi passerà al parametro 119'. I110 and L110 now pass to 116 after 6 months on the level, L116 to L119 after 9 more. |
| 2026-12-19 | claude-opus-5-5 (ai) | The EPA of the minimum tables and the apprentice percentage of art. 57. | corrected | The base salary summed the minimo and the EPA, so the apprentice percentage reduced the EPA too; art. 57 c. 8 applies it 'sul minimo contrattuale' and the tables print the EPA apart: the EPA is now an allowance paid whole to the apprentices (maintainer decision of 2026-12-19). |
| 2026-12-22 | claude-opus-5-6 (ai) | Priamo: art. 50 of the testo unico of 6 December 2024 (pp. 63-64), with the enrolment fee of the fund's nota informativa of 29 October 2026, scheda 'I costi' (PDF p. 9). | corrected | The fund of art. 50 was not modelled for the travelling staff: 1% each of minimo, EPA, scatti and superminimi, and the one-off fee of 5.16 EUR each. |
| 2026-12-22 | claude-opus-5-6 (ai) | The EDR of 18 May 2021 of the travelling staff in the indemnities of the termination: the table and the clause of PDF pp. 82-83, read in the text layer of the signed consolidated text of 25 September 2025. | corrected | The EDR of the 'Personale viaggiante' column (C3 10,04 to L 8,27) entered the notice indemnity and the residual leave; p. 83: 'sarà erogato da gennaio 2022 per 13 mensilità e non avrà incidenza su alcun istituto contrattuale'. It is now left out of both (indemnity_relevant false). |
| 2026-12-22 | claude-opus-5-6 (ai) | The part of the INPS indemnity set against the top-up of sickness and maternity: arts. 61 c. 1, 63 A cc. 12-15, 64 c. 1 b) of the testo unico (pp. 85-90). | corrected | The whole INPS indemnity was subtracted from the top-up, with no gross-up. Art. 63 A c. 14 subtracts only the part for the minimum, the scatti and the individual increases, grossed up by the worker's INPS rate: the ratei of the 13th and 14th and the share of the EPA, the EDR of 2011 and the function allowance are no longer subtracted.<br>The 50% of the sixth month of maternity was measured on the INPS daily base, ratei included; art. 64 c. 1 b) measures it on the retribuzione globale mensile.<br>Open: whether the ratei share of a sickness or maternity indemnity stays with the worker or is withheld as B c. 8 says for an injury. Letter A and art. 64 state no withholding: the worker keeps it (worker-favourable reading). |
| 2026-12-23 | claude-opus-5-6 (ai) | The INAIL indemnity set against the top-up of a work injury: art. 63 B cc. 5 bis, 8 and 9, with A cc. 12 and 14 (pp. 88-89). | confirmed | The whole INAIL indemnity stays set against the top-up, with no gross-up: B c. 5 bis recalls c. 12 of letter A and not c. 14. The text is ambiguous (B c. 9 speaks of the part of the indemnity used for the top-up): the reading that favours the worker applies, under the general criterion of 2026-12-06. Top-up of a full month, level C3 in March 2026, INAIL 1492.14: 529.47 on the whole indemnity, 413.79 under c. 14.<br>Open: B c. 9 leaves the whole INAIL indemnity to the worker when it exceeds the treatment; the ratei part of the INAIL daily pay is not computed. |
| 2026-12-23 | claude-opus-5-6 (ai) | The pay elements by section of the employer and without a territorial agreement: arts. 17, 37, 38, 60 c. 8, 61 and 71 c. 6 of the testo unico (pp. 41, 54-56, 85-86, 93-94). | corrected | The EDR of the workers in service on 26 January 2011 was paid at the amounts of art. 60 c. 8 (Sezione prima) to every employer. Art. 71 c. 6 gives the firms of Sezione seconda half of them (3rd Super and C3: 5.00 and not 10.00): added, chosen by the section the employer states.<br>The norma transitoria of art. 17 for the staff hired before 1 June 2000, 8 increments and not 5, was missing: added for the firms of Sezione prima.<br>The elemento perequativo of art. 38 c. 5 was missing: added, owed only when the employer states that no territorial agreement was reached within the terms.<br>Open in the text: the day the elemento perequativo becomes definitive ('Trascorso tale termine'), and whether its 1.5% is owed on the 14 mensilità (paid: art. 61 c. 1 point 5). An unstated section keeps the EDR of art. 60 and the 8 increments, with a missing fact. |
| 2026-12-23 | gpt-6-sol (ai) | What art. 17 (norme transitorie), art. 60, art. 61 c. 2, arts. 71, 73 c. 5 and 74 of the testo unico say and leave open, read on the pages alone, without the data or our reasoning. | confirmed | Its answers were then compared with the data and agree: 8 increments for the staff of the ex autotrasporto CCNL hired before 1 June 2000; art. 60 c. 2 a 22nd for a Saturday, a Sunday or another holiday, with the holidays the authority adds; art. 71 c. 2 the Sunday only, 1/26 by art. 73 c. 5, no rule for a holiday the authority adds; EDR of 2011 of 10 and 5 euro.<br>NOT THERE: art. 17 gives no amount for the increments matured at the ex magazzini generali between 30 December 1983 and 1 January 2013. |
| 2026-12-23 | gpt-6-sol (ai) | What art. 38 c. 5 and art. 37 c. 2 of the testo unico say and leave open on the elemento perequativo, read on the pages alone, without the data or our reasoning. | flagged | OPEN: whether the 'minimo conglobato' of the 1.5% includes the EPA; the data leaves it out, the other reading pays more.<br>OPEN: how often it is paid (the data: monthly) and whether it counts in the 13th, the 14th and the overtime (the data: it does).<br>Agrees: 1.5%, absorbed by the agreements of the triennio and then definitive, in the TFR unless a second-level agreement excludes it. NOT THERE: how the absence of an agreement is known. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays of Sezione seconda (arts. 71, 73 and 74) against art. 60, and the base of art. 38 c. 5; the artisan funds of the travelling staff (Sezione quarta, arts. 1-2, pp. 103-107) of the testo unico. | corrected | The further 1/22 for a holiday on a Saturday, a Sunday or another holiday (art. 60 c. 2) was paid by the firms of Sezione seconda too. Art. 71 c. 2 names the Sunday only and art. 73 c. 5 sets the day at 1/26: added as the clause of the legacy section, without 4 October.<br>An unstated section keeps the quota of art. 60, with a missing fact in the months where the two sections pay another amount.<br>The base of the elemento perequativo (art. 38 c. 5) is not defined by the text: both readings on the EPA are now in its provenance; the amounts do not change.<br>Not corrected here: art. 73 c. 5 sets the daily pay of Sezione seconda at 1/26, while the absences are deducted at 1/22 for both sections.<br>The EBNA and SAN.ARTI. of the artisan section were missing for the travelling staff: added, in place of the Ebilog and the Sanilog an artisan firm was charged. The FSBA stays open. |
| 2026-12-23 | gpt-6-sol (ai) | What art. 15 of the testo unico, with arts. 61 and 74, says and leaves open on the cash indemnity, read on the pages alone, without the data or our reasoning. | flagged | Agrees: 5% to the cassiere and 4% to the others, the travelling staff not excluded; the minimo, the increments, the superminimo, the EPA and the EDR of 2011 are in the base, the EDR of 2021 is not; not owed only with a prior written exemption; out of the pay of art. 61 and in the retribuzione globale of art. 74, not in the retribuzione di fatto.<br>OPEN: whether the function allowance of the quadri and the 1.5% of art. 38 are in the base (the data: in); whether the base of an apprentice is the own pay or the minimo of the level (the data: the own pay, the lower of the two).<br>OPEN: whether a non-cashier who keeps the 5% also takes the 4% (the data: one percentage), and the payment in the 13th, the 14th and the months without work, which art. 15 does not name (the data: arts. 61 c. 2 and 74 by section).<br>NOT THERE: the earlier conditions the workers of the ex magazzini generali keep from 29 January 2005. |
| 2026-12-23 | claude-opus-5-6 (ai) | The cash and money-handling indemnity: arts. 15, 37 c. 2, 61 and 74 of the testo unico (pp. 40, 54, 85-86, 94). | corrected | The cash indemnity of art. 15 was missing: 4% for the travelling staff who normally handle money (c. 2, Parte comune: 'agli altri lavoratori'): added as role allowances.<br>Sezione prima pays it on 12 months, outside the retribuzione (art. 61 c. 2); Sezione seconda also in the 13th and the 14th (art. 74).<br>A run that does not state Employment.roles is now incomplete, as in the other CCNLs with a role allowance.<br>Open in the text and read for the worker: the elemento perequativo of art. 38 is in the base; an apprentice takes the rate on the own pay, with the EPA whole.<br>Known limits: in a sickness the indemnity is topped up with the rest of the pay, and the leave left at the termination counts it, where art. 61 c. 2 leaves it out of the retribuzione of Sezione prima: one flag of the engine covers the notice and the leave. |
| 2026-12-23 | claude-opus-5-6 (ai) | What Sezione seconda says on the pay of the ferie left (arts. 24, 61 c. 3 and 73 c. 5) and on the patron holiday (arts. 60 c. 7 and 71) of the testo unico. | corrected | Sezione seconda, ferie left at the termination: the 1/22 of art. 61 c. 3 is kept over the 1/26 of art. 73 c. 5, which on 22 working days would lower the pay; both are now in the provenance. The amounts do not change.<br>A firm of Sezione seconda could replace the patron holiday with the 10 hours of permits of art. 60 c. 7, which art. 71 does not give it: now refused. |
| 2026-12-23 | gpt-6-sol (ai) | What arts. 1 and 2 of Sezione quarta - artigiana of the testo unico (pp. 103-107) say and leave open, read on the pages alone, without the data or our reasoning. | flagged | Agrees: the section applies to every artisan firm, the travelling staff included; FSBA 0.45% and 0.15% of the INPS base, with no rate by headcount in the CCNL; SAN.ARTI. 10.42 on 12 months for the permanent workers, the apprentices and the fixed terms of at least 12 months, and 25.00 on 14 payments when not enrolled.<br>OPEN: whether the 11.65 of the agreement of 2021 replaces the earlier fixed amounts (the data: it does), and the 30.00 on 13 payments the earlier 25.00 on 14 (the data: it does, the later clause and the higher yearly amount).<br>OPEN: whether the funds of the section replace the Sanilog and the Ebilog; a note of p. 103 lets the firms of other employer associations join 'gli altri istituti bilaterali' (the data: they replace them).<br>OPEN: who bears the fixed amounts, which the firms pay (the data: the employer). NOT THERE: whether a cooperative can be artisan too and which section prevails. |
| 2026-12-23 | claude-opus-5-6 (ai) | The FSBA of the artisan firms: Sezione quarta art. 1 points 8 and 9 and the table of the agreement of 17 December 2021 (pp. 104, 107), against art. 3 of the Regolamento of the fund. | corrected | The FSBA was missing, and the CCNL did not accept the INPS sector artigianato, so an artisan firm was charged the INPS rates of another sector: both added.<br>The CCNL prints 0.45% + 0.15% alone; the tier above 15 employees comes from the Regolamento of the fund.<br>A firm of the INPS sector artigianato that does not state its sub-sector is now a blocking missing fact: it was charged the Sanilog and the Ebilog with no notice. |
| 2026-12-23 | claude-opus-5-6 (ai) | The daily quota of the travelling staff of the firms of Sezione seconda: art. 73 c. 5 (p. 94) against art. 61 c. 3 (p. 86). | corrected | Every daily quota of a firm of Sezione seconda was 1/22, the rate of Sezione prima: 1/26 added.<br>The section prints its own levels for the travelling staff (art. 71 c. 6, p. 94: C3 to G1) and art. 73 c. 5 has no exception for them.<br>An employer that does not state its section is now asked for it when the run divides the month by days.<br>The ferie left at the termination stay at 1/22: the reason now rests on art. 24 cc. 1 and 1 bis and art. 24 bis a), which count the days without or with the Saturday. No amount changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | 4 October in the sickness and the injury of the travelling staff of Sezione seconda: art. 71 (p. 93) and art. 73 c. 1 (p. 94) against L. 90/1954 art. 2. | confirmed | L. 260/1949 art. 5, extended to sickness and injury by L. 90/1954 art. 2, owes the whole holiday to workers paid by the hours they work. Both sections pay by the month (art. 61 cc. 1 and 4, art. 73 c. 1): leaving out 4 October stands. No amount changes.<br>Only Sezione seconda leaves out 4 October: art. 60 c. 1 b) takes into Sezione prima any holiday the authority adds.<br>Not covered: the cooperative section (art. 9 c. 3, p. 98) speaks of 'cooperative che utilizzano il sistema della retribuzione mensilizzata', so one may pay by the hour. The law would then owe the whole holiday in sickness and injury, and the engine does not model that pay. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 10 c. 3, 22 cc. 3 and 6, 48 cc. 5-9 and the cooperative arts. 9 c. 4 and 50 (pp. 30, 44, 63, 98, 102), read for the travelling staff. | corrected | Arts. 10, 22 and 48 are in the common part and leave no worker out, but this file did not have them: the 40% of a rest moved without notice, the hours of study and the fourth and fifth month of the leave for gender violence added.<br>Before, a leave for gender violence past the 90 days of INPS and the hours of study were refused.<br>Previdenza Cooperativa was missing, so a driver of a cooperative could not be enrolled: added at 1.5% of the employer, 1.7% for who joined after 1 January 2025 before turning 35.<br>The 30% on the hours past the 504 a quarter of a cooperative (art. 9 c. 4) is the weekday overtime rate, already here. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 33 cc. 3-5 (p. 52) with art. 37 c. 2 (p. 54): the diaria of a transfer, read for the travelling staff. | corrected | The diaria of a transfer was missing: one month of retribuzione globale and a quarter for each member of the family who moves along, added.<br>The quarter is read on the same monthly pay as the worker's diaria: the clause says 'retribuzione mensile' for the family and 'retribuzione globale mensile' for the worker, and defines no second pay.<br>It is left out of the TFR base, whose list in art. 37 c. 2 is closed. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 45 (p. 61) with arts. 37 c. 2, 38 c. 5 and 61 c. 1: the substitute allowance of the special transports. | corrected | The 9.80% of the minimo owed by the firms of the special transports was missing: added on every level, paid on the employer's choice.<br>The declaration limits the base to the minimo, so the EPA is out.<br>Three readings are declared in the provenance with the amounts of the other one: the 14 payments a year, the TFR base that keeps it in and the sickness that leaves its part of the INPS indemnity to the worker. The CCNL of 1 March 1991, which art. 37 c. 2 cites, was not found. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and premiums in the TFR base: Art. 37 c. 2 - Trattamento di fine rapporto (p. 54). | corrected | Every overtime and premium stayed out of the TFR base, with a notice that the clause was not read.<br>Art. 37 c. 2 is a closed list ('tassativamente') and names neither the overtime nor the premiums of arts. 9, 10, 12, 13 and 56: all out, regular or not. The 'indennità di lavoro notturno a norma del precedente art. 16' of the list is the 0.93 of the travelling staff (p. 40), paid and counted by TravelAllowanceEvent, not the night premium of art. 12. |
| 2026-12-23 | claude-opus-5-6 (ai) | EDR of 18 May 2021 (p. 83), arts. 21 c. 4, 26 c. 3, 31 c. 1 and 54 c. 2. Whether the element is owed in a month wholly without pay. | corrected | EDR_2021: a month wholly without pay still paid it, 8.27 to 10.04 by level. The clauses on the unpaid leaves give no pay of any kind: it is not owed. The other reading is declared. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 20 cc. 2-6, 36 c. 6, 61 c. 3 and 73 c. 5: the deduction of an absence of hours. | corrected | An absence of hours without the hourly rate of the caller was refused, while the CCNL states the hourly quota: 1/168. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 6 (riders), 16 c. 1, 33 c. 4 and 62: who has the trasferta. | corrected | A rider away 6 to 12 hours was paid 23.80 a day without the text giving it, and 0.93 for a night: art. 6 excludes the riders from the trasferta. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 13 c. 6 (pp. 38-39, page images): the four overtime rates that also hold for the travelling staff. | corrected | The rates of 30, 50, 65 and 75% match the text; they had no quote or page and named a document without a hash.<br>The start of 2023-05-01 came from no source: they start on 1 January 2025 with the salary series. |
| 2026-12-24 | claude-opus-5-6 (ai) | The working week and the hourly divisor, PDF pages 30, 33, 36 and 86, on the page images. | corrected | The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 39 hours. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 41, 54 bis and 63 A cc. 12-14 and B cc. 8-10 and 11 ter, PDF pages 58, 66, 88 and 89 and 34, on the page images. | corrected | Art. 63 B c. 9: on the half-pay days the worker keeps the whole INAIL indemnity, the parts for the extra months and the ferie included: they were not computed.<br>Art. 63 B cc. 9-10: the employer advances the INAIL indemnity. The payslip left it out, while the staff file, on the same clause, had it.<br>Art. 63 A c. 13 can be read by the days or by the whole month: the amounts stay on the days, the reading more favourable to the worker, and the other one is declared with its amount.<br>Art. 54 bis c. 4: the first three days of the fourth and later sickness next to a rest day were paid whole.<br>Art. 41: the paid hours of a meeting outside the working hours, in a unit of up to fifteen, had no rule.<br>Art. 11 ter: the entry pay of the new drivers had no rule. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 23, 41, 50 c. 2, 75, 11 quinquies c. 7 and 11 sexies c. 4, PDF pages 36, 37, 45, 58, 63, 64, 94, 99 and 103. | corrected | Art. 75: the 0.06 a day of a workplace without a canteen, in the Sezione seconda, had no rule.<br>Art. 50 c. 2: the canteen allowance was left out of the base of the pension fund.<br>Art. 23: the interrupted hours are paid with the events of the engine; nothing changed in the data.<br>Art. 41: the craft and the cooperative sections do not take the eight hours of c. 1; the note says so.<br>Art. 11 quinquies c. 7: the 13 euro and the 8 euro of level G are minimums of a company agreement, stated by the caller.<br>Art. 11 sexies c. 4: the two hours of a day bind the hours the caller states. |
| 2026-12-24 | claude-opus-5-6 (ai) | Craft section, art. 1, PDF pages 103-107. | corrected | The note of the EBNA said that the FSBA is not modelled: it is, as a solidarity fund. |
| 2026-12-24 | claude-opus-5-6 (ai) | Craft section arts. 5 and 6 F and art. 20 cc. 7-8, PDF pages 43, 108 and 110. | corrected | The reduced pay of a driver over 29 hired by a craft firm had no rule beside art. 11 ter.<br>The notice a fixed-term worker of a craft firm owes had no rule: six days for an operaio who does not travel, twenty for the others.<br>The seven days INPS owes on the marriage leave of an operaio were not offset: the employer bore the contributions of the whole month. |
| 2026-12-24 | claude-opus-5-6 (ai) | Cooperative section arts. 9, 11 and 63, PDF pages 97 to 101. | corrected | The sickness of a member of a cooperative was paid by art. 63: since 1 January 2025 it follows the number of the event in the calendar year.<br>The work injury of a member was paid by art. 63 B: the second, third and fourth day after it reach 90%. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 4 bis, 11, 17, 24, 55, 56, 57, 59 and 76, PDF pages 16, 31, 33, 36, 41, 45, 46, 60, 68, 69, 71 to 73, 84 and 95. | corrected | The hires of a plan agreed with the unions matured whole ROL, ex festività and days of permit and counted the increments from the hire: art. 4 bis c. 3 reduces them for three years.<br>The flexible hours not recovered at the end of the employment, the on-call allowance and the minimum of a call of the Sezione seconda had no pay.<br>The example in the note of the work injury was on the week of 40 hours: the figures are now those of 39.<br>The travel and the waiting of a second driver past the ordinary hours had no pay at 50%, nor the 17% of the flexible hours.<br>The staff of the general warehouses in service on 30 December 1983 was paid the increments of the table instead of its frozen ones. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 32 B cc. 2 and 13, PDF pages 50 and 51, on the page images. | corrected | The file had no measure of the damages charged to the worker: the caller stated the sum and the instalment, and nothing kept them within the clause. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 13 (Lavoro straordinario cc. 1 bis and 1 ter, Banca ore) and art. 63 E, PDF pages 38 to 40 and 89, on the page images. | corrected | The file had no rule on the banked overtime: a run with it was refused.<br>The file had no rule on the thermal cures: stated as an illness they were paid the percentages of the illness. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 37 c. 2 and art. 38 on the second-level bonus, PDF page 54 on the page image, 55 and 56 on the text layer. | corrected | The productivity bonus never entered the TFR base, against the sixth item of the list. |
| 2026-12-24 | claude-opus-5-6 (ai) | Linee guida per forfettizzazione, letter A, PDF pages 116 and 117, on the page images. | corrected | No input stated the agreed pay of the trips: nothing kept it above the flat trasferta of the days. |
| 2026-12-24 | claude-opus-5-6 (ai) | Craft section art. 8, PDF page 111, and cooperative section art. 61 c. 1, PDF page 98, on the page images. | corrected | The ratei of the extra months could not be paid by the month in a craft firm.<br>A month served in part by the member of a cooperative matured by the threshold of 15 days, not by the hour. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 13 c. 13, PDF page 39. | corrected | The hours of training outside the working time had no band and could only be stated as overtime at 30%. |
| 2026-12-24 | gpt-6-sol (ai) | The testo unico (PDF pages 15-117, those of the clauses encoded), the Priamo note and the FSBA regulation, on the page images alone, in four parts. | confirmed | The model answered 64 questions on the page images alone, without the data or our reasoning. Its answers were then compared with the data field by field: every number it reads on a page is the one in the data.<br>It leaves these points open, and the data hold our reading of each: the notice of a rider and of a driver of qualifica 1 (6 working days, as the operai); the pay past the paid months of an injury; the rate of the eight hours of assembly (the plain hour); the share of the hours of a month in a cooperative, measured on its days from Monday to Friday; the canteen allowance of 0.06 a day counted on 26 days.<br>Not seen on its pages: art. 55 c. 11, art. 32 B c. 1, art. 48 cc. 1-4. The entries of 18 December name parameters.pension_funds[PRIAMO] and work_rules.travel, now parameters.employer_funds and work_rules.travel_allowance: the comparison is on the present fields.<br>Not cleared, because a field holds a value or a choice no page shows: common-part, cooperative-members, craft-notice-marriage, holiday-law, plan-hires-and-calls, section-day, section-leave-options. |
| 2026-12-24 | claude-opus-5-6 (ai) | The tables of the minimi and of the EPA, and of the EDR of 2021, PDF pages 80-83, every level and date, by script on the text layer with the values in view: not a blind reading. The values were written by another model, claude-opus-5-5. | confirmed | All 89 amounts of the two files agree, and so does the EDR of 2021 of every level (pp. 82-83). Of the fixed allowances only these two were compared here. The tables of art. 57 (p. 75) reduce the minimo alone and do not say what an apprentice gets of the EPA: paying it whole is our reading, not a line of the page. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 56 c. 22, PDF page 71. | corrected | The ferie matured at one working time and paid or taken at another took the pay in force: 22 days of a year half at full time and half at 20 hours were paid 11 full days to who ended at half time and 22 to who ended at full time. Each is 16.5.<br>The days of permit of art. 11 c. 11 had the same fault. |
| 2026-12-24 | gpt-6-sol (ai) | The testo unico (PDF pages 15-117, those of the clauses encoded) and the FSBA regulation, on the page images alone, in three further parts. | confirmed | The model answered a second set of questions on the page images alone, without the data or our reasoning; the answers of the first reading on the same pages were used too. Compared field by field, every number of the entries cleared here is on a page and is the one in the data, the EDR of 2011 of both sections and the EDR of 2021 at every level.<br>Now seen, and in agreement: art. 55 c. 11 (20% to the tenth day, 40% to the twentieth, no rate after it), art. 32 B c. 1 (a fine of at most three hours to INPS, suspensions of 1 to 5 and of 6 to 10 days), art. 48 cc. 1-4 (no sum and no paid time), art. 56 c. 22 (22 days of a year half at 40 and half at 20 hours are worth 16.5 whole days at both ends).<br>Wrong answers, settled on the page image: a holiday of art. 60 c. 2 is worth 1/22 and not 1/26, and art. 71 names the Sunday alone, as two other answers of the model on the same pages say; art. 5 of the craft section is for the workers over 29, 'più di 29 anni', as its last answer says, where two earlier ones had them under it; the incentives of art. 4 bis bring the whole ROL and ex festività from the third year, 'avverranno dal terzo anno dall’assunzione', and not from their start; the E.A.R. of the craft section is out of the TFR, 'escluso il TFR', as another answer says.<br>Open on the pages, with our reading declared in the data: the base and the period of the 1.5% of art. 38; the payments a year and the TFR of the 9.80% of art. 45; the EDR of 2021 in a month without pay; the days of ferie of an earlier year; the days before the first paid one in the second, third and fourth sickness of a cooperative member; the scale of art. 55 c. 15; the split of the further 0.40% of the FSBA above 15 employees.<br>Art. 20 c. 8 pays the fifteen days of the marriage leave and does not say what INPS owes: that is national data with a source of its own. The two months of the leave for gender violence on the employer are the five of art. 48 c. 5 less the three of the law. |
| 2026-12-24 | gpt-6-sol (ai) | The base of the 1.5% of art. 38 (PDF p. 56): whether the 'minimo conglobato' holds the EPA. Pages 56, 61, 63, 82 and 86 of the testo unico, on the page images, without this file nor its answers. | flagged | OPEN: the pages do not settle whether the 'minimo conglobato' of the 1.5% holds the EPA. Art. 50 c. 2 (p. 63) lists 'minimo tabellare conglobato, EPA' one after the other; p. 82 says 'L’EPA avrà effetto su tutti gli istituti contrattuali e di Legge'. The reader leans to the EPA out, with moderate confidence and not conclusively. |
| 2026-12-24 | claude-opus-5-6 (ai) | The base of the 1.5% of art. 38 c. 5, after the blind reading of its pages. | corrected | The text does not settle the point, so the reading that favours the worker is taken, against the lean of the blind reader: the EPA enters the base of the rate. C3 in 2026: 29.57 before, 30.32 now; from June 2027 29.72 before, 31.97 now. The other reading is declared with its amount at each level. |
| 2026-12-24 | claude-opus-5-6 (ai) | The renewal of 6 December 2024 for the 5% of L. 199/2025 art. 1 c. 7: the minimo before it (tables of pp. 80-81, each value less the increase printed) and the EPA it created (p. 82), against circ. 2/E/2026 par. 1. | corrected | The file listed no renewal, so every run of an eligible worker had a blocker and the ordinary IRPEF on the whole pay. |
| 2026-12-24 | gpt-6-sol (ai) | The circular on the 5%, the tables of pp. 80-82 and arts. 15, 38 and 45, on the page images alone, without the data nor our reasoning. | flagged | Every minimo before the renewal is the one in the data.<br>The EPA is part of the increase and has effect on every institute, so its increase is under the 5% in the twelve months, the 13th and the 14th. The reader notes that no page says it did not exist before: the increase of 120.00 at B3 and 90.00 at 3S against the same EPA in the last table answers it.<br>OPEN: the circular does not name an allowance measured on the minimo. For the 5%: the allowance rises with the minimo, it is monthly pay, and it is not on the list of what is excluded. Against: the circular speaks of increases 'previsti dai rinnovi contrattuali interessati', and the renewal does not state this one. The reader calls the 5% on the share of the renewal plausible and not certain. |
| 2026-12-24 | gpt-6-sol (ai) | The labour cost tables of the Ministry of Labour (DD 135 of 19 December 2025), personale viaggiante, January 2026, PDF pp. 13 and 25, transcribed from the page images without this file nor its answers; the transcription was then compared with the file. | confirmed | Base salary and EDR of 2021 are equal at the thirteen levels. Levels C3 and H1 are the verified reference cases.<br>L, parametro 110: the table has an EPA of 120.00 a year, 10.00 a month. The signed text prints 16.67 (testo unico of 25 September 2025, p. 81), and so does the table of the same decree for January 2025 (p. 24): the file keeps it. The table is 6.67 a month less.<br>G1: the table has a seniority increment of 23.24. The signed text prints 23.14 (p. 41): the file keeps it. The table is 0.10 a month more for each increment. The columns of the first months of I and L have no increment, so those levels are not compared.<br>The table counts the EDR of 2021 in the thirteenth and in the TFR and leaves it out of the fourteenth, as this file does: at every column the thirteenth is the total A over 12, the fourteenth is the same less the EDR, the TFR is A and B over 13.5. |
| 2026-12-24 | gpt-6-sol (ai) | The base of the 1.5% of art. 38 (PDF p. 56) and of the 9.80% of art. 45 (p. 61), read again on the page images after the correction, without this file nor its answers. | flagged | The rate and the words are confirmed: 'un’erogazione pari al 1,5% del minimo conglobato' (p. 56).<br>OPEN: whether that base holds the EPA. The page says neither 'minimo tabellare' nor the whole pay, and the reader finds in it no ground to count the EPA. The file keeps the EPA in, the reading that favours the worker, and declares the other with its amount. |
| 2026-12-24 | claude-opus-5-6 (ai) | How long the maternity top-up lasts: art. 64 c. 1 b) and c. 2, p. 90, on the page image. | corrected | The clause counts months, 'per i primi 5 mesi della sua assenza ed il 50% di essa per il 6° mese'. The file counted 150 days and 30: the full top-up ended up to three days early, and the sixth month had 30 days whatever its length. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `C3` | Qualifica 3, lettera C (parametro 133.5): driver of the highest qualification | € 1,981.65 | 2027-06-01 |
| `B3` | Qualifica 3, lettera B (parametro 133): driver | € 1,980.37 | 2027-06-01 |
| `A3` | Qualifica 3, lettera A (parametro 132.5): driver | € 1,979.11 | 2027-06-01 |
| `F2` | Qualifica 2, lettera F (parametro 129.5): driver | € 1,927.83 | 2027-06-01 |
| `E2` | Qualifica 2, lettera E (parametro 129): driver | € 1,926.61 | 2027-06-01 |
| `D2` | Qualifica 2, lettera D (parametro 128.5): driver | € 1,925.34 | 2027-06-01 |
| `H1` | Qualifica 1, lettera H (parametro 124.5): driver | € 1,866.23 | 2027-06-01 |
| `G1` | Qualifica 1, lettera G (parametro 124): driver | € 1,858.72 | 2027-06-01 |
| `L119` | Lettera L, parametro 119: rider on a moped or motorcycle, after further 9 months | € 1,771.92 | 2027-06-01 |
| `L116` | Lettera L, parametro 116: rider on a moped or motorcycle, after 6 months | € 1,727.23 | 2027-06-01 |
| `I116` | Lettera I, parametro 116: rider on a bicycle, after 6 months | € 1,727.24 | 2027-06-01 |
| `L110` | Lettera L, parametro 110: rider on a moped or motorcycle, first 6 months | € 1,637.91 | 2027-06-01 |
| `I110` | Lettera I, parametro 110: rider on a bicycle, first 6 months | € 1,637.91 | 2027-06-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `C3` | € 24.79 |
| `B3` | € 24.79 |
| `A3` | € 24.79 |
| `F2` | € 24.27 |
| `E2` | € 24.27 |
| `D2` | € 24.27 |
| `H1` | € 23.24 |
| `G1` | € 23.14 |
| `I110` | € 22.18 |
| `I116` | € 22.18 |
| `L110` | € 21.62 |
| `L116` | € 21.62 |
| `L119` | € 21.62 |

## Apprenticeship

**drivers_g_h** (type: `percentage`)  
Destination levels: `H1`, `G1`  
percentage: 1.00

**drivers_a_f** (type: `percentage`)  
Destination levels: `C3`, `B3`, `A3`, `F2`, `E2`, `D2`  
percentage: 1.00

**riders** (type: `percentage`)  
Destination levels: `I110`, `I116`, `L110`, `L116`, `L119`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "logistica-trasporto-confetra-viaggiante/holiday_during_injury · sickness · impact yes · resolved"
    Art. 71(5) tops up letter (b) and (c) holidays in reduced paid sickness for eligible legacy-section employers when EmployerProfile.legacy_section_applicable is true; an unknown fact blocks the target. In a work injury the travelling staff of section one take the total treatment of art. 63 A 12 (art. 63 B 5 bis: 100% then 50% of the gross retribuzione globale for 3+5 or 5+7 months); an employer of the legacy section (section two) pays art. 77(8), full actual net pay and art. 71(5) tops a covered reduced-pay holiday up to full actual pay; the injury holiday target is conditional on the legacy-section employer fact. The separate art. 60 coincident-holiday quota is calculated for national letter (b) holidays; the local patron holiday and any locally substituted day are not calendared.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: art. 77 injury treatment and the conditional art. 71(5) holiday target reach full actual daily pay; the national coincident-holiday quota is calculated separately; local patron holidays remain outside the calendar.

!!! note "logistica-trasporto-confetra-viaggiante/edr_2021_in_daily_base · absence · impact unknown · resolved"
    EDR: the EDR of EUR 10.33/month (agreement 26 Jan 2001) is conglobated into the minimum pay tables (Art. 61 note). The EDR of art. 60 c. 8 (workers in service on 26 January 2011; art. 71 c. 6 sets half of it for the firms of Sezione seconda, EmployerProfile.legacy_section_applicable true) and the EDR of the agreement of 18 May 2021 (13 mensilità, no effect on other institutes) are paid as allowances; The 2021 EDR 'non avrà incidenza su alcun istituto contrattuale' (renewal of 18 May 2021, CNEL deposit, PDF p. 3, scanned, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/136045, sha256 0462ec99c68e13a4444203cfafba20142016ba20175c443fae43ccdeeb9feb39): absence_relevant false keeps it out of the daily quota of absences and sickness.

    **Applies when:** `absence` applies.

    **Remediation:** Resolved: EDR_2021 has absence_relevant false (renewal of 18 May 2021 read on 2026-11-15).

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
    STAFF: travelling staff (personale viaggiante) of the CCNL Logistica: drivers of qualifiche 3 (C, B, A), 2 (F, E, D) and 1 (H, G) and riders of letters I (bicycle) and L (moped or motorcycle), art. 2 pp. 25-26, tables pp. 81-82. The non-travelling staff is logistica-trasporto-confetra. Every level is an operaio.
    
    RIDER PARAMETERS: letter I starts at parametro 110 and moves to 116 after 6 months; letter L starts at 110, moves to 116 after 6 months and to 119 after further 9 months (art. 2, p. 26). Each parametro is a level (I110, I116, L110, L116, L119): the request names the parametro reached, the engine does not move the worker.
    
    TRANCHES: four tranches: 1.1.2025, 1.1.2026, 1.1.2027 (EPA), 1.6.2027 (minimo and EPA), +260.00 at B3 in all (140 minimo, 120 EPA, p. 82). base_salary is the minimo, the EPA the allowance EPA.
    
    SENIORITY INCREMENTS: biennial, at most 5 bienni, amounts of the travelling column of art. 17 c. 2 (p. 41). The staff hired before 1 June 2000 has a maximum of 8 (norma transitoria, p. 41), not at the firms of Sezione seconda.
    
    APPRENTICESHIP: Tabella A (p. 75): drivers G1 and H1 75%, 85%, then 100%; riders I and L 100% throughout. Tabella B: drivers A3, B3, C3 (5 years) and D2, E2, F2 (4 years) 90%, 95%, then 100%.
    
    WORKING TIME: drivers work 39 hours a week (art. 11 c. 1) over up to 6 days, averaged over 4 weeks; the discontinuous drivers of art. 11 bis (qualifiche 3 A-C and 2 D-F, after the verification procedure) work 47 hours ordinary. The regime moves only the threshold beyond which an hour is overtime: the monthly pay is the same and the hourly pay divides it by 168 under every regime (art. 13 c. 8), so the request declares the overtime hours beyond the worker's own regime.
    
    TRAVELLING WEEKEND OVERTIME: Saturday and Sunday overtime of the travelling staff is 30% (art. 13 c. 6, p. 39): Saturday as weekday overtime, Sunday as rest_day overtime (OT_RIPOSO). Overtime on the festività of artt. 60 and 71 is holiday overtime at 65%, 75% at night. The rates do not add up and the higher absorbs the lower (c. 7): a weekend overtime hour at night is night overtime (50%), reported as night. The ordinary night hours of the travelling staff take no maggiorazione (art. 12 c. 4: 'escluso il personale viaggiante'; band VIAG_NOTTE at 0%). A worker on trasferta takes no night maggiorazione on overtime either (art. 62 c. 11, p. 87: the hours from 22 to 6 'non danno luogo alla maggiorazione per lavoro notturno di cui ai precedenti artt. 12 e 13', paid by the night allowance of art. 16): the request states his night overtime by its day kind (weekday, rest_day or holiday), not as night.
    
    CONGLOBATED MINIMUMS: base_salary values are the conglobated monthly minimum pay (minimum pay table + contingenza per Art. 61 note + EPA). Primary check: Art. 61 of the consolidated text September 2025 — 'From 1.1.2001 the indennità di contingenza has been conglobated into the minimum pay tables together with the EDR of EUR 10.33 per month'. fixed_allowances is empty for all levels.
    
    HOURLY DIVISOR: 168 hours/month. Primary source: Art. 61 para. 3 consolidated text September 2025 — 'The hourly pay is obtained by dividing the monthly pay by 168'.
    
    DAILY DIVISOR: a day is 1/22 of the month in Sezione prima (art. 61 c. 3, p. 86), and 1/26 in Sezione seconda (art. 73 c. 5, p. 94; EmployerProfile.legacy_section_applicable true). It prices the absences, the sick and insured days, the polling days and a month partly employed. A run that needs it asks the section when it is not stated. A day of ferie left at the termination is 1/22 in both: art. 24 c. 1 counts the 22 days of ferie without the Saturday.
    
    ICE: the Indennità di Copertura Economica (ICE) was a provisional element in force until 31.12.2024. It ceases from 1.1.2025 with the renewal taking effect. base_salary values do not include ICE (ceased element). The consolidated text cites net increases of EUR 230 at 3S compared to the previous pay including ICE — the difference from the algebraic sum of the tranches (EUR 290 from base without ICE) corresponds to the pre-existing ICE value for that level.
    
    ADDITIONAL MONTHS: 14 (tredicesima Art. 18 + quattordicesima Art. 19 consolidated text September 2025).
    
    EPA: Elemento Professionale d'Area, a component introduced by the 6.12.2024 renewal, from 1.1.2025. The bundle keeps it as the allowance EPA, apart from base_salary: Confetra circ. 283/2024 calls it an integral part of the minimum pay, which the allowance honours (it enters the extra months, the TFR, the absences and the hourly pay), but art. 57 c. 8 applies the apprentice percentage to the minimo contrattuale alone, so the apprentice is paid the EPA whole (maintainer decision of 2026-12-19).
    
    INPS: meta.inps_sectors lists industria (contribution/2026/industria.json), terziario (contribution/2026/terziario.json) and artigianato (contribution/2026/artigianato.json, the artisan firms of Sezione quarta); EmployerProfile.inps_sector chooses, and without it the run reads the industria with a missing_fact inps_sector blocker (see the INPS SECTOR OF THE EMPLOYER note) (review of 2026-10-30)
    
    TERZO ELEMENTO (art. 61, p. 86 of the consolidated text of 25 September 2025, sha256 99d743d0924958c9cea8e80ec97377763090ad2b3b84d1a4bb8aa5900f0d6e24): a further element (EUR 17.52 at the 3rd level) is due only to workers with seniority up to 30 September 1981. A rare historical case, not modelled on the levels: the caller states it as an individual element (general criterion: rare cases through existing inputs).
    
    TERMINATION NOTICE (art. 36 of the signed text of 25 September 2025): travelling staff of qualifica 3 20 calendar days, of qualifica 2 15 calendar days, qualifica 1 and riders six working days; from any day, dismissal and resignation alike; counted for the TFR (c. 4).
    
    HEALTH AND BILATERAL FUNDS (arts. 51-52, pp. 64-65; Sezione quarta arts. 1-2, pp. 103-107): an employer of the artisan section (EmployerProfile.subsector artigianato) pays EBNA and SAN.ARTI. in place of the Ebilog and the Sanilog; one of the INPS sector artigianato (EmployerProfile.inps_sector) pays the FSBA too (0.45% + 0.15%, 0.75% + 0.25% above 15 employees). An employer of the INPS sector artigianato that does not state its sub-sector is charged the funds of the main sector with a blocking missing fact.
    
    Art. 60 c. 7: the employer may replace the patron saint holiday of the travelling staff with 10 hours of paid permits a year, accrued on the day of the holiday (EmployerProfile.options patron_permits = permits; the default is the holiday): the run then pays no coincidence quota on the patron day and accrues the 10 hours on it (EmployerProfile.patron_saint_day) in the permit bucket patrono, within the employment and in proportion to a part time; the worker takes them with LeaveTakenEvent. Art. 60 c. 7 pays the hours not taken within the year as art. 9 c. 14 does (p. 28): they lapse at 31 December and are paid at the pay then in force by the next April; the run pays them at the hourly pay (monthly pay over 168) with the December pay, the pay in force at the lapse (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): the earliest payment the text allows). A termination before the year end pays the hours left in the closing run.
    
    Art. 11 c. 11: the 4.5 days of paid leave a year of the travelling staff accrue a twelfth a month in the permit bucket giornate_permesso, counted in days, reduced by the unpaid absences that suspend the accrual; the worker takes them with LeaveTakenEvent. The text states no lapse: the days not taken lapse at 31 December and are paid with the December pay at the daily pay of art. 61 c. 3 (monthly pay over 22), as the 40 hours of art. 9 c. 14 of which they are the travelling counterpart (art. 24 bis c. 1 c)); a termination pays those left in the closing run (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): paid within the year rather than left open; a part time keeps the 4.5 days valued at its own daily pay). The 32 hours of the four abolished festivities of art. 14 (p. 40), which art. 11 c. 11 grants the travelling staff in addition, accrue a twelfth a month in the bucket ex_festivita, in proportion to a part time, and lapse and are paid the same way at the hourly pay (monthly pay over 168). The ferie accrue a twelfth a month (art. 24 c. 2, more than 15 days a month) and round up to the half day in the year of termination (c. 3). The trasferta of art. 62 and the night allowance of art. 16 (from 18 hours, or on an absence overlapping the night hours) are paid by TravelAllowanceEvent; the 50% on Sunday and holiday work of art. 12 c. 4 by the supplement bands VIAG_DOMENICA and VIAG_FESTIVO.
    
    INPS SECTOR OF THE EMPLOYER: INPS classifies an employer by the activity it carries out (art. 49 L. 88/1989), not by the CCNL it applies. The Manuale di classificazione dei datori di lavoro of May 2021 (ATECO 2007, PDF pp. 199-206) gives CSC 11501 (industria, trasporti) to 49.41.00 trasporto di merci su strada and 49.42.00 traslochi, 11505 (industria) to 52.24 movimento merci and 52.21.90, 11506 to 52.21.40 interporti, 11507 to 53.20.00 corrieri, and 70401 (terziario, intermediari) to 52.10.10 magazzini di custodia e deposito, 52.29.10 spedizionieri, 52.29.21 intermediari dei trasporti and 52.29.22 servizi logistici. The employers of this CCNL are therefore in the industria or in the terziario, and the artisan firms of Sezione quarta in the artigianato: meta.inps_sectors lists the three and EmployerProfile.inps_sector chooses; without it the run reads the industria and has a missing_fact inps_sector blocker. INPS circ. 71/2025 moved the classification to ATECO 2025 from 1 April 2025 and announced a new edition of the manual, not found in this review: the CSC above are those of the 2021 edition.
    
    Art. 71(5), section two, physical PDF p. 93: a letter (b) or (c) holiday in paid reduced sickness or injury is topped up to full actual daily remuneration for employers carried forward from the previous agreement (eligibility p. 92). EmployerProfile.legacy_section_applicable selects the sickness target; the section-two daily quota is still not modelled for travelling staff.
    

## Raw data

The contract file this page is generated from: [`agreement/logistica-trasporto-confetra-viaggiante.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/logistica-trasporto-confetra-viaggiante.json).

## Usage example

```python
--8<-- "docs/examples/agreement/logistica-trasporto-confetra-viaggiante/example.py"
```
