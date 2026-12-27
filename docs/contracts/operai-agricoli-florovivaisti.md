# CCNL Operai Agricoli e Florovivaisti — Coldiretti/Confagricoltura/CIA

| | |
|---|---|
| **CNEL code** | `A011` |
| **Sector** | agricoltura |
| **Family** | `agricoltura` |
| **Tax sector** | `agricoltura` |
| **Last renewal** | 2026-05-28 |
| **Workers (est.)** | ~600k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Coldiretti — Confederazione Nazionale Coldiretti
    - Confagricoltura — Confederazione Generale dell'Agricoltura Italiana
    - CIA — Confederazione Italiana Agricoltori
    - Assoverde — Associazione Italiana Costruttori del Verde
    - FLAI-CGIL — Federazione Lavoratori Agroindustria
    - FAI-CISL — Federazione Agro Alimentare
    - UILA-UIL — Unione Italiana Lavoratori Agroalimentari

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
| **Rule provenance** | 33 verified / 8 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-05-28 |
| **Last review** | 2026-12-27 |
| **Latest salary tranche** | 2026-06-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-09-18 | maintainer (human) | Whole file. The values checked were not recorded. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-14 | claude-opus-5-5 (ai) | P1 audit: the salary tranches of the renewal of 28 May 2026 against the signed verbale (Art. 50, Art. 54-bis, Allegato n. 1). | corrected | Allegato n. 1 prints the minimi of area 1532,999 / 1398,093 / 1042,434: the January 2027 salaries, compounded in the bundle (1533.84 / 1398.86 / 1043.00), are corrected to the printed minimi taken to the cent (1533.00 / 1398.09 / 1042.43) and verified.<br>June 2026: +3.4% of the 28 May 2026 salary (Art. 50): derived, the verbale prints no amount.<br>Art. 54-bis (0.4% for fixed-term workers with three years of 150 days) is new and not modelled: declared.<br>Art. 54 (seniority) is not amended by the verbale; the amounts stay aggregator-sourced (seniority_amounts_unconfirmed). |
| 2026-10-15 | claude-opus-5-5 (ai) | Registry check: CNEL code, name, signatories and term against the 21st CNEL report of CCNLs in force (30 June 2025) and the term clause of the text read in the P1 review. | confirmed | CNEL A011 matches; the verbale of 28 May 2026 is signed by Confagricoltura, Coldiretti and CIA with FLAI, FAI and UILA. The report also lists Assoverde, API, the family-farm federations and UGL Agroalimentare as parties of the earlier text.<br>Term: the verbale renews the CCNL 'scaduto il 31 dicembre 2025' and is titled 2026-2029 (quadriennale): 1/1/2026 to 31/12/2029. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'straordinario, notturno, festivo, turni e maggiorazioni cumulabili': the overtime bands and the night, holiday and shift premiums of the file against the text read in the P1 review. | flagged | The overtime bands (20% weekday, 40% night, 50% holiday) stay derived: the CCNL of 23 May 2022 is not published by a party, and the verbale of 28 May 2026 does not amend the overtime article. Provincial contracts may set higher rates. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'ferie, permessi, festività, assenze, malattia e comporto': the leave, accrual, absence and sickness rules of the file against the text read in the P1 review. | corrected | Ferie 26 working days (Art. 36, p. 22), comporto 180 days (Art. 61, p. 37) and daily divisor 26 (Art. 50, p. 29): match and verified, cited to the verbale of 28 May 2026 instead of an aggregator.<br>Art. 62 (p. 38) gives the florovivaisti an employer integration of 25% of the daily wage for 90 days a year that the single file cannot pay: declared as an outside-input limitation. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'scatti di anzianità, indennità e altri elementi fissi', re-read on the full text published by a party, found on 15 October 2026. | corrected | Art. 54 (p. 55): the scatti are biennial, not triennial: cadence corrected from 36 to 24 months; amounts 8,99 / 10,33 / 11,36 and the maximum of 5 match: verified. The super profiles (10,85 and 11,62) are declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'straordinario, notturno, festivo, turni e maggiorazioni cumulabili', re-read on the full text published by a party, found on 15 October 2026. | corrected | Art. 43 (p. 48): straordinario 25% (was 20%), straordinario festivo 40% (was 50%), notturno 40%, festivo notturno 45% (added): corrected and verified. The florovivaisti rates of Art. 44 (p. 49) are declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'part-time, tempo determinato, apprendistato e periodo di prova', re-read on the full text published by a party. | flagged | Allegato n. 10 (pp. 122-125): the under-classification counts provincial levels inside the areas, not the national areas the file uses: apprentice runs are now blocked by a limitation instead of paying the Area3 and Area2 minima. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'confrontare lordo, netto e costo azienda con esempi indipendenti': a run of the engine against the labour cost table of the Regione Toscana price list (Allegato 3, section 4, operai agricoli e florovivaisti, CCNL 2022-2025). | flagged | The table prices the provincial wages of Firenze, Arezzo and the other provinces, not the national area minima of the file: only its structure compares. TFR: 1.312,85 on 17.723,44 a year is 1/13.5, as the engine accrues (991.85 / 13.5 = 73.47 for Area3). Match.<br>Deviation: the table's employer contributions in zona normale are 35.37% of the pay including INAIL; the engine applies 33.953% including the 8.50% INAIL of INPS circ. 43/2026 (25.453% without it). Cause not established (the table states neither its year nor its composition beyond the INAIL share of 13.24%); decision: flagged, the engine keeps the rates of circ. 43/2026. No independent net pay example. |
| 2026-10-15 | claude-opus-5-5 (ai) | Closure of the divergence left open by the review 2026-10-15-ai-cost-check: the employer contributions against the labour cost table of the Regione Toscana price list. | confirmed | Year: the price list is the edition of December 2025 (file metadata 2 December 2025; the idraulico-forestale tables are dated 2025 and 2026), but its agricultural section (pp. 29-37) is headed 'CCNL operai agricoli e flovivaistici 2022-2025', prices the provincial wages of that contract and states 'in agricoltura i contributi inail sono compresi nell'inps e sono il 13,24% del totale'. The 2026 rates replace the INAIL share with the unified 8.50% of INPS circ. 43/2026, which the engine applies. The table's 35.37% (6.268,78 on 17.723,44, Firenze e Prato, comune) is built on rates before 2026 and does not split them further.<br>The engine keeps the 2026 rates of circ. 43/2026; the table compares for the TFR structure only.<br>Divergence (external_artifact_error): Employer contributions of an operaio comune in zona normale: 35.37% of the pay with INAIL in the Regione Toscana table against 33.953% with the 8.50% INAIL in the engine for 2026. Cause: The table applies the agricultural rates of the CCNL 2022-2025 years, INAIL included as 13.24% of the total, not the 2026 rates with the unified INAIL of INPS circ. 43/2026: it is no evidence for 2026 contributions. |
| 2026-10-18 | claude-opus-5-5 (ai) | The accrual rule of the tredicesima (fractions of a month) against the full CCNL text. | corrected | Art. 52 - Tredicesima mensilità (p. 54-55): "l'operaio ha diritto a tanti dodicesimi dell'ammontare della tredicesima quanti sono i mesi di servizio prestati presso l'azienda. [...] La frazione di mese superiore ai quindici giorni viene considerata, a questi effetti, come mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days). |
| 2026-10-18 | claude-opus-5-5 (ai) | Base salaries (minimi salariali di area mensili, operai agricoli, Areas 1-3) of every period, checked against the signed verbali of 23 May 2022 and 28 May 2026. | corrected | The 2023 values (1.389,15 / 1.266,90 / 944,62) match Allegato n. 1, Tabella n. 1 of the signed verbale of 23 May 2022 (scanned, OCR plus visual check of p. 33).<br>Date of the 2023 period: Art. 49 of the 2022 verbale applies the minimi from 1 June 2022 in provinces without a CPL under the CCNL 19 June 2018 and, elsewhere, from the CPL renewal date and not later than 1 January 2025; the accord of 27 October 2023 brought that date forward to 1 January 2024. The file start 2023-01-01 comes from the INPS label 'in vigore dall'1.1.2023' and is not a date stated by the parties; the value is in force throughout the file period in provinces without a CPL.<br>The 2025 values are not printed in any signatory text found: they follow from the 2022 minimi plus 5% (accord of 27 October 2023, signed text not located; the rule is reported by Confagricoltura Rovigo and Belluno) and are confirmed exactly by the 2026 minimi, which equal them times 1.051. Area 2 rounds 1330.245 half-up to 1330.25, which is the base the 2026 table uses (1330.25 x 1.051 = 1398.093).<br>The 2027 values are printed to three decimals (1532,999 / 1398,093 / 1042,434) and kept rounded to the cent.<br>Art. 50 of the 2026 verbale applies the new minimi (which already include both tranches) from 1 June 2026 in provinces without a CPL renewed under the CCNL of 23 May 2022, and elsewhere from the CPL renewal date and not later than 1 January 2029. No text supports a national minimo of 1025.57 / 1375.48 / 1508.20 for June to December 2026: those figures apply the 3.4% first tranche (which raises provincial salari contrattuali) to the 2025 minimi. The 2026-06-01 periods are left unbacked.<br>Maintainer decision: the 2026-06-01 periods take the printed minimi of Allegato n. 1 (p. 52), +5.1%, replacing the file values built on +3.4% (1508.20, 1375.48, 1025.57); the 2027-01-01 periods carried the same printed minimi and are merged into them.<br>Corrected to the printed table: Area1 2026-06-01: 1508.20 -> 1533.00; Area2 2026-06-01: 1375.48 -> 1398.09; Area3 2026-06-01: 1025.57 -> 1042.43. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice clause (Art. 77 — Preavviso di risoluzione del rapporto (testo non modificato dal rinnovo 28 maggio 2026), p. 69–70). | corrected | Notice bands checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | inps_on_actual_not_conventional_pay: The cited DL 338/1989 rule establishes a minimum contributory base, not a fixed annual conventional base replacing actual contractual pay; the cited INPS annex tabulates CCNL minima. The engine calculates INPS on monthly_gross + event_inps_base, raised to any configured minimum. <br>mountain_zone_reductions: INPS 43/2026 §7 sets 75% ex-mountain and 68% disadvantaged, excluding the article 25(4) contribution. The 2026 agricultural contribution JSON sets mountain=0.75, disadvantaged=0.68 and excluded_rate=0.0030; EmployerProfile.agricultural_zone feeds with_zone_reduction, which reduce |
| 2026-11-08 | claude-opus-5-5 (ai) | Artt. 44, 50, 52, 53 and Allegato 14 of the CCNL 23 May 2022 (PDF pp. 48-58), text layer. | corrected | Added parameters.fixed_term_pay: hourly pay with the 30.44% terzo elemento, twelve monthly payments and no leave for the OTD.<br>Added parameters.fixed_term_pay.tfr_rate: 8.63% TFR of the OTD (Allegato 14).<br>Added parameters.fixed_term_pay.overtime_tfr_rate 0.10 on the non-occasional overtime hours (OvertimeEvent.non_occasional). |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 43–44 overtime and ordinary night/holiday premiums by sub-sector against cached FLAI PDF pp. 48–49. | corrected | Selected agricultural and floriculture time premiums with the existing sub-sector mechanism.<br>Regular night-shift exception and provincial salary inputs remain limited. |
| 2026-11-09 | claude-opus-5-5 (ai) | FLAI full text pp. 49, 53 and signed 2026 Annex 1 p. 52: floriculture hourly floor, provenance, effective dates and open exceptions. | corrected | Corrected the 29% quote and /169 page; the signed annex prints hourly floriculture rates.<br>The 2022–2025 text begins 1 January 2022; its time bands now start then.<br>Regular-shift exceptions, provincial tariffs, third element and bank of hours remain limitations. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 62 p. 38 and Art. 17(c) p. 10 of the signed renewal, checked against the cached PDF and SHA-256. | corrected | The daily 25% remains payable with zero monthly quota units; count only employed paid days toward 90 and the known relapse chain toward the more-than-three-day threshold.<br>Art. 17(c) p. 10: 'applicazione di tutti gli istituti diretti ed indiretti previsti dal presente CCNL per la prestazione ad orario ordinario, in proporzione all'orario ridotto.' The caller supplies the prorated part-time wage; previously posted months require rerunning after an extension; fixed-term 45-day entitlement remains unimplemented. |
| 2026-11-09 | claude-opus-5-5 (ai) | Article 54 seniority profile amounts and provincial qualification in the cached 2022-2025 signed text, PDF pages 55-56. | corrected | The older figures on page 55 are superseded by the post-2006 figures on page 56 for provincial profile assignments; the provincial contracts and actual profile assignments remain unsourced. |
| 2026-11-09 | claude-opus-5-5 (ai) | Article 54 permanent-worker eligibility, cached signed text PDF page 55. | corrected | Art. 54 explicitly grants biennial increments to permanent workers only; fixed-term workers have a separate, unmodelled element under the 2026 renewal. |
| 2026-11-14 | claude-opus-5-5 (ai) | Apprentice seniority increments against art. 54 of the CCNL and art. 41 D.Lgs. 81/2015, from the targeted research of a separate model session; text layer. | confirmed | Art. 54 covers the operai a tempo indeterminato; the apprenticeship is a contract a tempo indeterminato: the apprentice accrues the increments of the classification level. |
| 2026-11-14 | gpt-6-sol (ai) | Apprentice seniority increments against art. 54 and Allegato 10 of the CCNL and art. 41 D.Lgs. 81/2015; text layer. | flagged | Confirmed for the permanent apprentice: art. 54 covers the operai a tempo indeterminato and does not exclude apprentices.<br>Allegato 10 allows seasonal fixed-term apprentices, outside art. 54: declared as the open limitation seasonal_apprentice_seniority. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly payments against artt. 52-53 of the CCNL 2022-2025. | corrected | 14 monthly payments sourced: tredicesima (art. 52) and quattordicesima (art. 53). |
| 2026-11-16 | claude-opus-5-5 (ai) | Holidays on a Sunday: artt. 41 and 42 of the verbale of 28 May 2026. | corrected | Operai agricoli: the law's national holidays and 4 November up to 2026, the infrasettimanali added from 1 January 2027 (art. 41); florovivaisti: every listed holiday but the Patrono (art. 42). |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority. | corrected | The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount). |
| 2026-12-07 | claude-opus-5-5 (ai) | Minimi di area 2025-2026 against the signed accord of 27 October 2023 and the verbale of 28 May 2026; art. 54-bis start; Allegato 10 apprenticeship; art. 7 EBAN; art. 43 shift premiums; CPL timing and provincial seniority profiles. | corrected | The 2025 minimi (1458.61 / 1330.25 / 991.85; florovivaisti 8.83 / 8.09 / 7.60) match the signed table of the accord of 27 October 2023 (PDF p. 6), the 2026 ones the verbale of 28 May 2026 (PDF p. 52).<br>Art. 54-bis is in force from 1 January 2027: rate 0 before, so the tables cover the whole window.<br>The apprentice stays in the destination area: the file paid an Area1 apprentice two areas below.<br>EBAN 0.30% (OTI, apprentices) and 0.60% (OTD) of the INPS taxable pay is computed, with the 10% solidarity contribution on it.<br>Holiday day hours in regular shifts of the agricoli: 10% (art. 43). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | Two texts pointed to the cpl_minimi_timing limitation, resolved on 2026-12-07: the national floor applies from 1 June 2026 everywhere.<br>The florovivaisti sickness transformation called the fixed-term entitlement a limitation; fixed_term_daily_share holds it. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 77 (PDF pp. 69-70) and art. 58 (p. 57): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva). | corrected | The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause does not name the extra months: the ratei rest on the civil code. The amount does not change. |
| 2026-12-23 | gpt-6-sol (ai) | Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text. | flagged | Not confirmed by the text, nor denied: the clause does not say whether the ratei of the extra months enter. The run counts them by art. 2121 c.c., which the model was not given.<br>Silent on the indemnity in the TFR base: out of it, as the file has it by default. |
| 2026-12-23 | claude-opus-5-6 (ai) | The Sunday of a worker who rests on another day: arts. 41 (PDF p. 44), 43 (PDF pp. 47-48) and 44 (PDF p. 49), page images. | corrected | The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 40% for the operai agricoli and 45% at night, 50% and 55% for the florovivaisti. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>The table of January 2025 is of the accord of 27 October 2023, signed before the window: no 5% tax before June 2026. |
| 2026-12-24 | claude-opus-5-6 (ai) | The pay an unpaid absence divides, apart from the base of the overtime premiums. | corrected | Art. 54 of the CCNL of 23 May 2022 (pp. 55-56, page images) makes the increments "frazionabili ad ora e/o a giornata secondo le norme sulla retribuzione". The quota of an absence took the contractual wage alone: the increments are now in.<br>Area 1 with five increments, one day in March 2026: 56.10 before, 58.50 now. |
| 2026-12-27 | claude-opus-5-6 (ai) | The pay of the month: the provincial wage, the minimi, the extra months, the holidays, EBAN and the union dues, read clause by clause on the signed renewal of 28 May 2026 and on the CCNL of 23 May 2022. Written at 00:13. | corrected | A run on the minimo di area gave no warning: it now asks for the wage of the contratto provinciale (art. 50, R pp. 29-30), and again after the rises of June 2026 and January 2027.<br>The four abolished holidays paid nothing: a day more, 52.47 at Area 2 in March 2026 and 110.17 in June (arts. 41 and 42).<br>The 14th was counted from July to June and lost at an end in June: from May to April, 332.56 in April 2026 for who is hired on 1 February.<br>Fixed-term worker: 10% on the regular overtime was added to the 8.63% on the same hours, 96.96 for 87.19; the hours of a holiday were paid twice, 62.97 on eight hours.<br>EBAN: the 13.00 euro a month of a firm that does not pay it was not computed.<br>Sunday 4 October 2026 is paid to the agricoli, 55.08 (note 1 of art. 41, R p. 25): before it was not.<br>The minimi and the increments are those of the texts: no change. |
| 2026-12-27 | claude-opus-5-6 (ai) | The hour of the supplements, the part time, the travel, the TFR of the overtime and the apprentices of first and third level. Written at 00:13. | corrected | The hour of the overtime left the provincial wage out: ten hours with 200.00 of excess at Area 2 were 98.39 and are 115.70 (florovivaisti 104.36 and 122.23).<br>The table of the hours of the florovivaisti was kept twice, by the hour and by the month: only the month is left.<br>Part time: the supplementary and elastic hours at 15% were missing, and past a quarter of the year the rate was 25% in place of 35% (art. 17, R p. 10).<br>Landscaping: the daily allowance by distance was missing (Allegato 2 art. 5, R p. 57), as the seven days of a transfer (art. 49, C p. 51).<br>The banca delle ore was not read: ten hours banked pay 20.18 at once and 80.73 in December if not rested (C pp. 48-50).<br>The regular overtime was out of the TFR of the permanent workers: 120.33 and 128.90 on ten hours. |
| 2026-12-27 | claude-opus-5-6 (ai) | Ferie, injury, fines, maternity, marriage leave, parental leave and study permits. Written at 00:13. | corrected | The ferie did not accrue and those left at the end were not paid: 110.85 for one month of service at Area 2, 1,330.25 for a year (art. 36, R p. 22).<br>Injury of a florovivaista: the difference up to the whole wage from the fourth day (art. 62, R p. 38) was missing: 204.81 for 2-31 March 2026 at Area 2, 86.84 for a fixed-term worker (45 days a year).<br>The 150 hours of study in three years (art. 40, R p. 24) are held as a limit, in proportion for a part time.<br>A fine of a florovivaista is held to half a day, 26.95, in place of the four hours of the law, 33.17 (art. 79, R p. 47).<br>The normal week is 39 hours (art. 34, C p. 39): INAIL took 40 and the top-up came out 25.15 lower. |
| 2026-12-27 | claude-opus-5-6 (ai) | The coverage notes, rewritten on the two texts: 24 before, 29 now. Written at 00:13. | corrected | Every note names the page of the signed renewal or of the CCNL of 2022 and the euro of its reading; the notes on other sites, on the CNEL code and on the history of the file are gone.<br>The note on the apprentice INPS rates was not read again. |
| 2026-12-27 | claude-opus-5-6 (ai) | The clauses left open: the TFR paid with the month, the fixed-term workers paid as permanent, the contributo contrattuale, the ferie under sixteen, the CISOA and its 10%. Written at 01:11. | corrected | The TFR of a seasonal fixed term may be paid with the month (art. 58, R p. 35; Allegato 14, R p. 64): 67.93 less 15.62 of separate tax on 100 hours at Area 2; before the run refused it.<br>Who is paid as permanent has the 13th and the 14th by the days over 312 (arts. 21 and 22, R pp. 14 and 16): 85.27 each for 9-31 March 2026 at Area 2, 110.85 by the month before.<br>The contributo contrattuale of art. 88 (C p. 76) is withheld at the shares of the province the employer states; before the run withheld nothing.<br>The thirty days of art. 23 of L. 977/1967 are days of the calendar: 26 working days hold them.<br>A day of CISOA in March 2026 at Area 2 takes 52.47 off, pays 46.12 of INPS advanced and 5.12 of the firm (art. 64, R p. 40); before the run was incomplete. |
| 2026-12-27 | claude-opus-5-6 (ai) | The rows a second reader did not find supported: the first day of the tables, the injury of the florovivaisti, the TFR of the fixed-term workers, the CISOA, the notes and the census. Written at 02:37. | corrected | The injury of a florovivaista is topped up to the contractual wage of 1 February (art. 62, C p. 61) and not to that of the month: 176.08 for 2-31 March 2026 at Area 2, 204.81 before.<br>The 45 days of a fixed-term florovivaista are of the year and not of each injury (C p. 61): the days of the earlier injuries are stated.<br>The 10% of the TFR is of all the hours 'di lavoro non ordinario' that are not occasional (art. 58, C p. 58): 40 regular hours of the night add 4.31.<br>The tables started on 1 January 2023, a day no text gives; the minimi of 2022 take effect on 1 January 2024 (A p. 4).<br>The share of the firm for a provincial Cassa extra legem is income of the worker (Allegato 7, C p. 110): 3.38 of tax on 14.17, not taxed before.<br>INPS measures the CISOA on the pay of the month before: it can be stated, and the run asks for it in the month of a new table. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Area1` | Area 1 — Operai Specializzati (specialised agricultural workers) | € 1,533.00 | 2026-06-01 |
| `Area2` | Area 2 — Operai Qualificati (qualified agricultural workers) | € 1,398.09 | 2026-06-01 |
| `Area3` | Area 3 — Operai Comuni (unskilled general agricultural workers) | € 1,042.43 | 2026-06-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `Area1` | € 12.50 |
| `Area2` | € 11.36 |
| `Area3` | € 9.89 |

## Apprenticeship

**apprendistato_professionalizzante** (type: `under_classification`)  
Destination levels: `Area1`, `Area2`, `Area3`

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

!!! note "sickness_cumulation_equity · sickness · impact unknown · resolved"
    The CCNL sets the comporto (180 days, arts. 61-62 of the operai agricoli e florovivaisti) without saying whether separate episodes are summed or over which window, and the law gives no default: art. 2110 c. 2 c.c. leaves the period to the law, the usages or equity, and Cass. 23596/2018 has the judge set both limits of the comporto per sommatoria by equity. The engine counts the comporto over one episode and its relapses; a judge may sum separate episodes. The run is affected when an earlier episode outside the relapse chain is recorded. The comporto counted over one episode and its relapses is the rule where the CCNL does not sum separate episodes (maintainer decision of 2026-12-05).

    **Applies when:** `sickness` applies; the run takes the engine code path.

    **Remediation:** None from the sources: the window is set by a judge case by case; a provincial contract or usage that sets it can be added as the sickness rule of the CCNL.

!!! warning "provisional_ruleset · irpef · impact unknown · awaiting_publication"
    The run reads a tax ruleset marked provisional: the sources of its year are not published yet (budget law of the year; regional and municipal surtax resolutions), so the values are those of the year before, carried over. Rules in force by statute (the IRPEF brackets of art. 11 and the deductions of art. 13 of the testo unico of D.Lgs. 117/2026) carry over unchanged; any change of the budget law is not applied.

    **Applies when:** `irpef` applies; the run takes the engine code path.

    **Remediation:** Replace each provisional ruleset of the year with the values of its published sources, drop its provisional flag, then resolve this limitation.

!!! warning "provisional_inps_ruleset · inps_employer · impact unknown · awaiting_publication"
    The run reads an INPS ruleset marked provisional: the INPS circulars of its year are not published yet, so the rates, the massimale and the minimale (and the hourly contributions of domestic work) are those of the year before, carried over. The indexed amounts change every January: the carried-over values understate them.

    **Applies when:** `inps_employer` applies; the run takes the engine code path.

    **Remediation:** Replace each provisional INPS ruleset of the year with the values of the INPS circulars of the year, drop its provisional flag, then resolve this limitation.

!!! note "inps_minimum_base_exempt_category · inps_employer · impact unknown · resolved"
    D.L. 463/1983 art. 7 c. 5 keeps the operai agricoli out of the 9.50% minimum daily base, and the run applies no minimum to them. Tabella A of INPS circ. 6/2026 still lists 51.70 for the operai agricoli, 'non soggetto all'adeguamento' of art. 7 c. 1; no source found says whether it is a floor of their contribution base. A base below it may understate the contributions.

    **Applies when:** `inps_employer` applies; the run takes the engine code path.

    **Remediation:** Resolved: Tabella A gives the operai agricoli the 51.70, kept by art. 7 c. 5 from the 9.50% adjustment; circ. INPS 43/2026 recalls the legal minimums for the OTI and OTD and gives their part time 58.13 x 6/39 = 8.94. contribution/2026/agricoltura.json holds both as daily_by_category and hourly_categories. Tests: tests/mutation/ccnl_engine/contribution/minimum_base/test_rules.py.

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

!!! note "sickness_agricultural_fixed_term_days · sickness · impact unknown · resolved"
    INPS pays an operaio agricolo a tempo determinato for as many days as the registration in the elenchi of the year before (at most 180 a calendar year) when they are 51, else 30 days with 51 days of the current year before the illness, else none. An episode that does not state SicknessEpisode.agricultural_days is paid by INPS up to the 180 days a year, the 51-day requirements unchecked.

    **Applies when:** `sickness` applies; the run takes the engine code path; contract type in fixed_term.

    **Remediation:** Resolved: SicknessEpisode.agricultural_days limits the days INPS pays (ccnl_engine.sickness.agricultural.rules); an episode that does not state them is paid up to 180 days a year with the provisional issue sickness_agricultural_days_unknown, which names the fact.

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
| https://www.contratticcnl.it/agricoltura-florovivaisti/tabelle-retributive/ | tabella_retributiva | 2026-05-28 | [↗](https://www.contratticcnl.it/agricoltura-florovivaisti/tabelle-retributive/) |
| https://ciatreviso.it/contributi-inps-inail-2026-agricoli-aliquote-e-le-scadenze-per-operai-otd-e-oti/ | inps_circolare | 2026-01-01 | [↗](https://ciatreviso.it/contributi-inps-inail-2026-agricoli-aliquote-e-le-scadenze-per-operai-otd-e-oti/) |
| INPS Circolare n. 94 del 13/11/2024 — Allegato 1: minimi salariali mensili di area in vigore dall'1.1.2023 (Area1=1389.15, Area2=1266.90, Area3=944.62). Fonte primaria per periodi 2022-2025. | inps_circolare | 2024-11-13 | [↗](https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2024/11/Circolare_14697/Allegati/15379_Circolare-numero-94-del-13-11-2024_Allegato-n-1.pdf) |
| Dottrinalavoro — Retribuzioni al 1° gennaio 2025: minimi OTI agricoltura (Area1=1458.61, Area2=1330.25, Area3=991.85). Confermato coerente con +5% su valori INPS Jan 2023. | tabella_retributiva | 2025-01-01 | [↗](https://www.dottrinalavoro.it/wp-content/uploads/2024/12/Retribuzioni-al-1_1_2025.pdf) |

??? note "Coverage notes"
    SCOPE AND TEXTS: the operai of the farms, the florovivaisti, the landscaping and the aquaculture firms. R is the signed renewal of 28 May 2026, valid 2026-2029; C is the CCNL of 23 May 2022 printed by the unions, for the articles the renewal leaves; A the accord of 27 October 2023. Pages are those of the PDF files. The tables start on 1 January 2024, when the minimi of the CCNL of 2022 take effect in every province (A p. 4); where the province had no contract art. 50 had them from 1 June 2022 (C p. 53). EmployerProfile.subsector is agricoli or florovivaisti, whose tables, supplements, sickness and injury differ. The figures below are Area 2 hired in January 2020, March 2026: 1,330.25 and three increments of 11.36.
    
    PROVINCIAL WAGE: art. 50 (R pp. 29-30) leaves the salario contrattuale to the contratto provinciale and prints only the floor of each area. The run asks for the wage of the province (issue provincial_wage_unstated) and is incomplete until the employer states it as a territorial SecondLevelElement, or states provincial_pay_element False when the wage is the minimo. The element is the excess over the minimo of the run: the wage a month, a day x 26 or an hour x 169, without the terzo elemento. 1,600.00 a month is an element of 269.75. No provincial table is in this file.
    
    RISES OF THE PROVINCIAL WAGE: 3.4% on 1 June 2026 and 1.7% on 1 January 2027, both on the wages in force on 28 May 2026 (art. 50, R p. 30). The minimo moves too, so an excess stated from an earlier day is asked again on those days (issue provincial_wage_outdated): 1,600.00 becomes 1,654.40, 256.31 over 1,398.09, and 1,681.60 in January 2027. The 3.5% of the accord of 2023 (A p. 4) went to the provincial renewals, not to the national table.
    
    MINIMI: the minimi di area from June 2026 are those of the renewal (Allegato 1, R p. 52), 1,533.00, 1,398.09 and 1,042.43 a month: the table holds both rises (x 1.051), so nothing more is due in January 2027. Before them those of the accord of 2023 from 1 January 2025 (A p. 6, +5%). In a province with a contract made under the CCNL of 2022 the new floor starts on the day its renewal sets, by 1 January 2029 (R p. 30). DECLARED CHOICE of the maintainer: it starts everywhere on 1 June 2026, up to 67.84 a month more at Area 2 for a wage between the two floors; a wage above both does not change.
    
    FLOROVIVAISTI: Allegato 1 prints their minimi by the hour (R p. 52: 9.28033, 8.50259 and 7.9876 from June 2026). The month is the hour x 169 (art. 50, R p. 29): 1,367.21 in March 2026 at Area 2, 1,436.94 from June. The areas of Allegato 2, landscaping, are the same (R pp. 55-56) and its wage is that of the province where the worker is hired; the firm that works in several provinces has that of its seat, or of another seat a company accord names (R pp. 56-57).
    
    DIVISORS: 26 for a day, 169 for an hour (art. 50, R p. 29). The hour of a supplement holds the salario contrattuale with the provincial wage and the increments, which art. 54 (C p. 55) splits by the hour. DECLARED READING on the increments: arts. 43 and 44 name the retribution of art. 50, which does not list them; with five of them an hour of overtime is 0.42 more. For the agricoli art. 43 (C p. 48) adds the 'eventuali generi in natura': the run does not know the goods a province or a custom gives, and the caller states the rate of the hour (OvertimeEvent.hourly_rate): 100.00 a month of goods are 0.15 on an hour at 25%. The individual elements of the worker enter the hour but not the percentage.
    
    OPERAI A TEMPO DETERMINATO: the hours worked x the wage / 169, and the terzo elemento of 30.44% on them (art. 50, R p. 29: holidays 5.45%, ferie, 13th and 14th 8.33% each). 5.45% is 17 days of 312, the thirteen holidays of the CCNL of 2022 and the four abolished ones; the renewal lists 4 October too, eighteen in all, and leaves the percentage: no holiday, no ferie and no extra month is paid apart. 100 hours: 787.13 + 239.60. It is paid on the overtime hours too, 'nella misura in atto per le ore ordinarie' (C pp. 48-49). The hours worked on a holiday are among the hours the caller states, and the event adds the supplement alone. Who becomes permanent has the pay of the permanent workers from that moment and no terzo elemento (R p. 29).
    
    FIXED-TERM WORKERS PAID AS PERMANENT: the workers of letters b) and c) of arts. 21 and 22 (R pp. 13-16), more than 100 days a year guaranteed or over 180 in one employment, 'possono essere retribuiti con le stesse modalità previste per gli operai a tempo indeterminato' (FixedTerm.paid_as_permanent): the monthly wage, the ferie and the holidays, no terzo elemento. The 13th and the 14th go by the days over 312, 85.27 each for the twenty days from 9 to 31 March 2026 at 1,330.25, where a permanent worker has a twelfth, 110.85. DECLARED READING: the days with pay and no work count as worked, 4.26 a day on each extra month; a day without pay does not.
    
    ELEMENTO AGGIUNTIVO: from 1 January 2027 a fixed-term worker with three consecutive years of at least 150 days at the same employer has 0.4% of the salario contrattuale from the fourth (art. 54 bis, R p. 34): 3.31 on 100 hours at Area 2, 827.27. FixedTerm.qualifying_years states the years, 0 for none: from 2027 a run that does not know them is refused.
    
    INCREMENTS: every two years, at most five, for the permanent workers alone (art. 54, C pp. 55-56): 12.50, 11.36 and 9.89 a month by area, 12.78 and 11.93 for the profiles 'super' (roles specialized_super and qualified_super). Each is paid from the first day of the month after the two years: who is hired on 15 March 2020 has the third from April 2026. In a higher profile the number stays and the amount is that of the new profile. The province puts the profiles of the agricoli in the areas (R p. 18), the CCNL those of the florovivaisti. An increment of a provincial contract above these is an individual element.
    
    THIRTEENTH: by 23 December (art. 55, C p. 56), a twelfth of the pay of December for each month, more than fifteen days counting as one (art. 52, C pp. 54-55). FOURTEENTH: on 30 April, at the pay of that day (art. 53, C p. 55). Twelfths of the TFR count fifteen days as one (art. 58, C p. 57), but the run takes the pay of each month, not twelfths. The value of a lodging not granted, set by the province, is an individual element: it enters both extra months and the TFR, as art. 50 asks (R p. 29). DECLARED READING: the fourteenth is earned from May to April, the twelve months before its payment, as the text does not say; who is hired on 1 February 2026 has three twelfths in April, 332.56, and who leaves on 30 June two. A contract that counts the calendar year pays the same twelfths, at another time.
    
    HOLIDAYS of the permanent workers (art. 41, R pp. 25-26, agricoli; art. 42, R pp. 27-28, florovivaisti). San Giuseppe, Ascensione, Corpus Domini and SS. Pietro e Paolo are worked and pay one day more, a 26th: 52.47 in March and May 2026, 110.17 in June. The parties may agree a day of rest instead (PeriodFacts.holidays_as_permit). 4 November is kept on the first Sunday of November, whatever the day it falls on (R pp. 25 and 28): 55.08 on 1 November 2026. DECLARED READING: a florovivaista has two quotas that day, as Ognissanti falls on it too, 110.53 at Area 2 without increments. A suspended worker has the national holidays, and the midweek ones of the first two weeks (R pp. 25 and 27): the caller leaves those days out of the absence. On a Sunday a holiday pays a 26th: every listed one for the florovivaisti; for the agricoli the national ones, and all of them from 1 January 2027. DECLARED READING: for the agricoli Sunday 4 October 2026 is paid, 55.08 at Area 2: the bracket of art. 41 names four national holidays without it, but the note of the same article calls it a national holiday from 2026. The patron saint on a Sunday moves to a weekday for the florovivaisti.
    
    SUPPLEMENTS on the hour (art. 43, C pp. 47-48, agricoli; art. 44, C pp. 49-50, florovivaisti): overtime 25% and 29%, a holiday 35% and 40%, a night 40% and 48%, overtime on a holiday 40% and 50%, a night of a holiday 45% and 55%. In regular shifts 10%. An hour the worker puts in the banca delle ore (OvertimeEvent.banked) pays its premium with the month, 20.18 on ten hours; the hours not rested are paid at the ordinary hour, 80.73 (C pp. 48-50). DECLARED READING: with the pay of December, as the term is of the provinces. The special tariffs a province may set for nights and holidays of the agricoli (C p. 48) replace the percentages: the caller states the amount of the event.
    
    PART TIME: every item in proportion to the hours (art. 17, R pp. 10-11). The hours past those agreed pay 15%, and 35% past a quarter of the hours of the year; the hours moved or added by an elastic clause 15%. Ten hours at 24 of 39: 92.84, 108.98 and, when only moved, 12.11.
    
    SICKNESS: the place is kept 180 days, and INPS alone pays the agricoli (art. 61, R p. 37); the provincial Casse top it up (art. 63, C pp. 62-63). The florovivaisti have from the firm 25% of the daily contractual wage of 1 February, for 90 days a year and from the first day when the illness lasts more than three; a fixed-term worker from day 31 of the employment and for 45 days a year (art. 62, R p. 38). The caller states that wage. DECLARED READINGS: every calendar day of the illness counts, 184.06 for 2-15 March at 52.59 a day; by working days it would be 157.77. The clause asks a fixed-term worker for thirty days of work in a row and then counts from the hire: the run takes day 31 of the employment and says so when the share starts before five weeks of six days, at most five days or 65.75. The 45 days are of the illnesses, and as many of the injuries ('rispettivamente'): one limit for both would take off at most 45 days of one of them.
    
    INJURY: the place is kept until recovery and at most fifteen months (arts. 61 and 62, R pp. 37-38). The three days before INAIL are paid 60% by law. The florovivaisti have from the firm the difference up to the whole contractual daily wage of 1 February of the year, from the fourth day and for 180 days (C p. 61; the copy of R p. 38 does not show the number): 176.08 for 2-31 March 2026 at Area 2, 114.29 for 2-30 June, when the wage of the month is higher. The run takes the minimo and the provincial element of 1 February; WorkInjuryEvent.contractual_wage_by_year replaces them. A fixed-term florovivaista has it from day 31 of the employment and for 45 days of each year, 86.95 for the same month; the caller states the days of the earlier injuries of the year (top_up_days_in_year). DECLARED READINGS: the wage 'relativo al profilo professionale' is without the increments, though art. 54 counts them 'ad ogni effetto': with them March would be 204.90; the wage is paid for the 22 working days and INAIL pays for the 26 of the calendar, so that both together do not pass the wage of the month; paid for every day too the top-up would be 386.44, and the month of the injured worker 117 above that of who works; the terzo elemento is in the average pay INAIL counts and not in the daily wage of the contract, which art. 50 (R p. 29) keeps apart from it: with it in both the top-up would be 352.18 higher.
    
    WEATHER STOPS (CISOA, art. 64, R p. 40): the caller states the days with a WeatherStopEvent. A day of a permanent worker at Area 2 in March 2026 takes 52.47 off the month (1,364.33 / 26); the firm advances the CISOA of INPS, 46.12, and adds 10% of the daily contractual wage, 5.12 (1,330.25 / 26). The CISOA is 80% of the daily pay with the twelfths of the 13th and 14th, less 5.84%, with no ceiling for the weather (D.Lgs. 148/2015 art. 18 c. 2), for whole days and 90 a year (L. 457/1972 art. 8); the firm advances it to the workers of this contract (INPS circ. 118/2007, par. 4) and taxes it. The 180 days of work a year are checked by INPS later: the run says so. From July to December 2026 INPS pays the weather stops itself, from half a day, to the fixed-term workers too (INPS message 2418/2026): the payslip has the 10% alone. DECLARED READINGS: the contractual wage is the element 1 of art. 50, without the increments, 0.13 a day; the fixed-term workers have the 10% in those months by the last sentence of the article, 5.38 a day from the minimo of July; the firm pays the 13th and the 14th whole, though the CISOA holds their twelfths, 6.59 a day; the TFR counts the whole pay of the days (art. 2120 c. 3 of the civil code), those INPS pays a fixed-term worker too, 4.64 a day at 8.63%; INPS measures the CISOA on the pay of the month before (WeatherStopEvent.daily_pay_before): not stated, the run takes that of its own month, 2.30 a day more in June 2026 at Area 2, and asks for it in the month of a new table. A firm that has the hours given back has no CISOA for them (C p. 50). The month has no INPS minimum of 51.70 a day, as INPS pays a benefit in it. Past six months in a row of another cause a ceiling applies, which the run does not read.
    
    FERIE: 26 days a year for the permanent workers, a twelfth for each month of who is hired or leaves, more than fifteen days counting as one (art. 36, R p. 22). The days left at the end are paid a 26th of the month each (art. 50, R p. 29): 110.85 for one month of service at Area 2, 1,330.25 / 12. The days are 26 whatever the week; a part-timer has them in proportion to his hours, each a 26th of his month (art. 17, R p. 10). For who is under sixteen art. 36 sends to art. 23 of L. 977/1967, in force since 23 October 1999: 'non può essere inferiore a giorni 30', 20 past sixteen (https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1967-10-17;977~art23!vig=). DECLARED READING: the law says days and not working days, so they are of the calendar, and the 26 of a week of six are 30.33: nothing more is due. As working days they would be four more, 96.79 a year for an apprentice at 45% of 1,398.09.
    
    INDEMNITIES ADVANCED: art. 65 (R p. 41) has the firm advance to the permanent workers the family allowance, the sickness, the injury, the wage guarantee, the days of a gift of blood and the paternity leave, from the day each body lets it set them off in its returns. The run posts the INPS one of a sickness, 236.14 for 2-15 March. DECLARED READING: INAIL has no such set-off that we know, so its indemnity, 980.90 for the injury above on a florovivaista, is paid by INAIL and is not on the payslip.
    
    PAID LEAVES (arts. 39 and 40, R pp. 23-24): fifteen days of marriage and eight hours a year for the old parents, of the permanent workers alone; two days for a birth, three for each bereavement, four hours a year for the permit of stay; 150 hours of study in three years, of the fixed-term workers too. Further, 200 hours of training in three years (art. 38, C p. 42), 30 of them for courses on health (art. 69, C p. 66), assemblies of thirteen hours a year, eleven hours a month for the union officers and four for the delegates (arts. 85-86, C p. 75), three days a year for the assembly of Agrifondo (art. 87, C p. 76), 6.5, 12.5 or 20.5 hours a year for the safety representative by the days of work of the firm (Allegato 6, C p. 103) and twenty for his training (C p. 104). Unpaid: nine months for a serious illness (R pp. 37-38), three years for an addiction (C p. 67), ten days a year for the union officers (C p. 75). A paid leave needs no event: the month is whole. The hours of study are checked against their limit. A fixed-term worker is paid the hours the caller states.
    
    TRAVEL: no amount for the agricoli: the expenses are refunded on their receipts (art. 56, C p. 57). In the landscaping firms (role manutenzione_verde) a day out of the town pays 8.00, 11.00, 16.00 or 26.00 by the distance (Allegato 2 art. 5, R p. 57): to who comes back the same day, and to who sleeps near the site only when the site is out of the town where he sleeps. The others have their expenses alone: the caller states no event. A province may set a flat sum. The use of the own car pays a fifth of the price of the petrol for each kilometre, a refund the run does not post. DECLARED READING: the text is silent on the TFR, so the allowance is in it, 0.81 on 11.00. A florovivaista who is transferred has seven days of pay (art. 49, C p. 51): 377.27.
    
    APPRENTICES: the professional track (Allegato 10, C pp. 121-126) goes up by the levels of the province inside the area, and none may be under the minimo of the area (R p. 30): the run pays that minimo in every month, and the wage of the level of the province is the territorial element. First and third level (Allegato 11, C pp. 138-141): 45 to 70% and 70 or 80% of the pay for the hours of work, a tenth of that for the training in the firm, nothing for the school.
    
    INCREMENTS OF THE APPRENTICES: the apprenticeship is a contract without a term (D.Lgs. 81/2015 art. 41 c. 1), so the apprentice matures the increments of art. 54 (maintainer decision of 2026-12-05); a seasonal one hired with a term (Allegato 10, C pp. 124-125; Apprentice.fixed_term) does not.
    
    EBAN (art. 7, C pp. 10-11): 0.30% of the pay subject to INPS for the permanent workers and the apprentices, 0.60% for the others, all of the employer: 4.25 on 1,416.80, with the 10% of solidarity. The firm says what it pays (EmployerProfile.contractual_funds, codes eban and eban_otd). One that does not pay owes the worker 13.00 euro a month, 0.50 a day, out of the TFR (R p. 30); a fixed-term worker in proportion to his hours, 7.69 on 100. DECLARED READING: also on the 13th and the 14th, 26.00 a year, as the article calls it a 'quota aggiuntiva di retribuzione' and takes it out of the TFR alone; 0.50 for 312 days, 156.00, would be twelve months. The 10% of solidarity is of the law; Allegato 7 names it for the Casse. The provincial Casse (art. 8, R p. 7) and the sum of who does not pay them are set in each province: a BilateralFundEvent and an individual element. Allegato 7 (C p. 110) puts the share of the firm for the Cassa in the income the worker is taxed on (BilateralFundEvent.employer_amount_taxable): 1% of 1,416.80 is 3.38 of tax. The 10% of solidarity on it, 1.42, is a cost of the firm the run does not add.
    
    AGRIFONDO (art. 60, R p. 36): 1% of the employer and 1% of the worker on the pay of the TFR, in the months of sickness, injury and maternity too (Allegato 15, C p. 152): 14.32 each in September 2026. The TFR goes to it whole, or at least half, for who was first employed after 28 April 1993; Allegato 15 has the whole for every fixed-term worker, and the renewal gives the half as a choice; the others give 2% of the pay, which is a tfr_share of 0.27. The employer owes no 1% to who is in another fund.
    
    TFR (art. 58, R p. 35): art. 2120 of the civil code for the permanent workers, the regular overtime in it. A fixed-term worker has 8.63% of the salario contrattuale, 67.93 on 787.13, and 10% on the hours of work 'non ordinario' that is not occasional (C p. 58): the overtime (OvertimeEvent.non_occasional), and the regular nights and holidays (regular), whose hours have the 8.63% with the others: 40 regular hours of the night add 4.31. DECLARED READING: a night of a shift is one of them unless stated occasional. It is paid at the end of the last employment of the year, by 31 December (Allegato 14, R p. 64); to the workers of the harvest it may be in the pay of the hours, where the province says so (same page).
    
    TFR WITH THE MONTH: 'può essere corrisposto congiuntamente alla retribuzione mensile' to a fixed-term worker of a seasonal activity (art. 58, R p. 35; Allegato 14 and its authentic interpretation, R p. 64). The firm says so with a TfrAdvanceEvent without an amount: 67.93 paid in March, 15.62 withheld as an advance (art. 19 c. 4 TUIR: the average rate, 23%, no deduction; Agenzia delle Entrate circ. 29/E of 2001, par. 1.1.5), and off the TFR accrued. The tax of the end has deductions, 15.49 (art. 19 c. 1-ter) and 67.77 (D.M. 20 March 2008) for three months, which are more than the 23% of 203.79: the 46.87 withheld go back whole. The months before 28 May 2026 can be paid so too: Allegato 14 is an accord of 31 July 1992 and the clause of the renewal is its 'interpretazione autentica'; read as a new rule, 'Dal: 28 maggio 2026', it would hold from that day. From 2027 the tax rules are of another law, not in the engine: the quota is paid without its tax and the run blocks. DECLARED READING: no contributions. INPS message 1493 of 5 May 2026 (par. 2.2) speaks of the Fondo di Tesoreria alone: for the harvest workers of a provincial contract that pays the TFR with the wage, the accrual is met by the payment and nothing is due to that Fondo; it does not name the contributions. INL note 616 of 3 April 2025 says the contrary for the private firms at large: a TFR moved into every month by rule is pay, with contributions; it does not name the farms. On 67.93 the worker's 8.84% would be 6.01.
    
    END: a probation of 26, 20 and 14 working days by area, two for a fixed-term worker of more than thirty days, ends without notice (art. 15, C p. 20). Then two months of notice of the firm and one of the worker (art. 77, C pp. 69-70): 3,131.25 at Area 2 for an act on 31 March 2026: two months of 1,364.33 with the twelfths of the extra months, 3,183.44, less the first day of the 61, which is worked and paid. It is due to the heirs too when the worker dies (C p. 70). A fine of a florovivaista is of two hours or half a day at most (art. 79, R p. 47): the run holds the half day, 26.95, and does not know the lighter cases of the two hours, 16.58.
    
    CONTRIBUTO CONTRATTUALE (CAC): art. 88 (C p. 76) has the firm and the worker pay it for each day of work, the share of the worker withheld, 'modalità ed entità' by separate accords. The provinces set it: 0.30% each in Trento (https://ebta.it/imprese/contribuzione-ad-ebta), 0.20% the firm and 0.80% the worker in Verona (https://agribi.verona.it/it-IT/ente-bilaterale). The employer names the fund assistenza_contrattuale in EmployerProfile.contractual_funds with the shares of its province in fund_rates, on the INPS pay: 3.08 or 8.21 withheld on 1,026.73. Named without them, nothing is withheld and the run says so; not named, nothing is said. INPS collected a national share too (circ. 85/1998): its amount of today was not found.
    
    INPS AND INAIL: the rates of the agricoltura (contribution/2026/agricoltura.json), the minimum of 51.70 a day, the reductions of the disadvantaged and mountain areas (EmployerProfile.agricultural_zone). INAIL is 8.50% of the pay, collected by INPS (circ. 43/2026, allegato 1); a cooperative of L. 240/1984 states its own rate (EmployerProfile.inail_rate).
    
    APPRENTICE INPS RATES (contribution/2026/agricoltura.json): employer 10% plus NASpI 1.61% (INPS circ. 108/2018 par. 3.2, applied to the agricultural contribution by circ. 116/2013 par. 1) plus CISOA 1.50% (circ. 1/2023; 'CIS operai agricoli 1,5000' of circ. 43/2026 allegato 1) = 13.11% (4.61% and 6.11% in the first two years up to nine employees); worker 5.84%.
    

## Raw data

The contract file this page is generated from: [`agreement/operai-agricoli-florovivaisti.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/operai-agricoli-florovivaisti.json).

## Usage example

```python
--8<-- "docs/examples/agreement/operai-agricoli-florovivaisti/example.py"
```
