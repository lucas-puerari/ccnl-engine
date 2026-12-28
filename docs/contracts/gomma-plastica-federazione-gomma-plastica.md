# CCNL Gomma e Plastica Industria (Federazione Gomma Plastica)

| | |
|---|---|
| **CNEL code** | `B371` |
| **Sector** | gomma-plastica |
| **Family** | `chimica` |
| **Tax sector** | `industria` |
| **Last renewal** | — |
| **Workers (est.)** | ~90k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - Federazione Gomma Plastica
    - FILCTEM-CGIL
    - FEMCA-CISL
    - UILTEC-UIL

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
| **Rule provenance** | 133 verified / 0 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | — |
| **Last review** | 2026-12-27 |
| **Latest salary tranche** | 2028-12-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The TEM minimi of the ten levels against the minimi tables of the renewals of 26 January 2023 (2023-2025) and 10 December 2025 (2026-2028), both published by FILCTEM-CGIL. | corrected | Rinnovo 26 gennaio 2023 (signed scan with the integration of 2 February 2023, PDF p. 15, read on the page image): Art. 17 c. 3 prints the minimi of levels I-Q from 1/1/2023, 1/1/2024 and 1/4/2025. The 30 values of the file match.<br>Rinnovo 10 dicembre 2025: the signed ipotesi (45-page scan, PDF p. 31) states only the level F increment (60 from 1/01/2026, 60 from 1/04/2027, 60 from 1/04/2028, 15 from 1/12/2028); FILCTEM-CGIL publishes the per-level table of Art. 17 as a separate one-page file, which prints the minimi of the ten levels on the four dates and the per-level increments. The 40 values of the file were derived parametrically from level F; 11 differ by one or two cents from the printed table and are corrected.<br>The file's base_salary is the conglobated TEM (Art. 17 Paragrafo A), the same item the tables print. The ruleset names a source published by FILCTEM-CGIL, a signatory: source_type contracting_party.<br>Corrected to the printed table: I 2027-04-01: 1662.67 -> 1662.66; I 2028-04-01: 1710.60 -> 1710.59; I 2028-12-01: 1722.59 -> 1722.57; G 2028-04-01: 1995.28 -> 1995.27; E 2027-04-01: 2136.42 -> 2136.43; E 2028-04-01: 2198.02 -> 2198.03; E 2028-12-01: 2213.42 -> 2213.43; D 2028-04-01: 2290.45 -> 2290.44; D 2028-12-01: 2306.50 -> 2306.49; B 2028-04-01: 2350.47 -> 2350.48; B 2028-12-01: 2366.94 -> 2366.95. |
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: art. 2 par. A c. 9 and art. 19 c. 1 of the stesura of 12 April 2021 (pp. 13, 30). | corrected | Apprentices are paid the minimo contrattuale of their level alone; the scatti are a separate element of the pay: none during the apprenticeship. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto of several illnesses, against the research of a separate model session; quote checked on the OCR of the source. | corrected | Added the comporto window; the pay bands of the CCNL are recorded as a limitation. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256, read from the OCR of the page where the PDF is scanned. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 13 monthly pays. |
| 2026-11-29 | claude-opus-5-5 (ai) | Art. 25 (PDF p. 79) of the testo definitivo of 8 January 2014, OCR; renewals 2020, 2023, 2025 checked. | corrected | Art. 25 c. 3: a fraction of a month over 15 days counts whole; recorded as accrual_rule. |
| 2026-12-04 | claude-opus-5-5 (ai) | Sickness pay and comporto of art. 39: quotes located in the signed stesura 2020 (CNEL 138012) by sha256 and page, read on the page images by a pi job. | corrected | The file paid 100% for 180 days of an episode; art. 39 sets bands by seniority and category over a 36-month window with a 4-month restart. |
| 2026-12-04 | claude-opus-5-5 (ai) | Overtime, night, holiday, shift and trasferta of artt. 12, 13, 18, 19, 30 of the signed stesura 2020 (CNEL 138012), read on the page images; the renewals of 2023 and 2025 leave these articles unchanged. | corrected | The overtime bands came from a consulting site and paid 25% up to the 56th hour; art. 12 c. 4 pays 25% for the 49th hour only and 35% after, and sets night, holiday and shift rates the file lacked.<br>The hourly base is the monthly pay of art. 19 c. 1 (minimo, scatti, superminimi) over 173 (art. 18). |
| 2026-12-04 | claude-opus-5-5 (ai) | Fixed amount per night shift of art. 12 c. 5 and art. 13 c. 2 of the signed stesura 2020 (CNEL 138012), read on the page image; the 2023 and 2025 renewals leave it unchanged. | corrected | The fixed amount per night shift was an open limitation; it is now an added band by level. |
| 2026-12-04 | claude-opus-5-5 (ai) | Apprenticeship classification and pay of art. 2 par. A of the signed stesura 2020 (CNEL 138012). | corrected | The file moved every apprentice 2 then 1 level below at 12 and 24 months, from a consulting site; art. 2 c. 8 leaves the level to the contract within two levels below, with a forced move to H after 12 months for the destinations H and G. |
| 2026-12-10 | claude-opus-5-5 (ai) | The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text. | corrected | Art. 12 c. 4 (pp. 37-38): 'dalla 41a alla 48a ora settimanale 18% per la 49a ora 25% per le ore successive 35%', the same tiers for night overtime (A and B) and 'festivo e domenicale dalla 41a alla 48a ora settimanale 50% per le ore successive 70%'. The thresholds were 8 and 9 (overtime hours) where the engine reads total weekly hours already worked: now 48 for the 49th hour and the holiday second tier, 49 for the hours after. |
| 2026-12-13 | claude-opus-5-5 (ai) | The notice, proposed by a separate model from the signed text in force in 2026 and checked on its pages. | corrected | Notice article read on PDF p. 86: every band of the table and the resignation rule checked against the proposal; 30 bands encoded. |
| 2026-12-22 | claude-opus-5-6 (ai) | Fondo Gomma Plastica: Titolo III of the renewal 2026-2028 (p. 12, page image) and of the 2020 text (PDF pp. 12-13, OCR), with the fund's scheda 'I costi' in force from 18 December 2026 (p. 1). | corrected | The fund was not modelled: 1.56% each of the TFR pay, 1.78% of the employer from 2027, and the one-off fee of 3.62 EUR of the worker. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 18, 20 and 50 c. 2 of the CCNL (CNEL 138012, p. 46, and the stesura of 12 April 2021, pp. 30 and 31, page images), with the articles the renewals of 2023 and of 2026-2028 amend, on the deduction of an unpaid absence; Arts. 38 and 39 (pp. 64-66 of CNEL 138012, page images), on the daily quota of a sick or injured day. | corrected | The file held 1/26 from an aggregator and no clause of the CCNL states it: an unpaid absence was refused.<br>Art. 20 cc. 8-9 divides the monthly pay by the working hours of the month, weekday holidays included.<br>The sickness and injury clauses state no daily quota: the sick day keeps 1/26, declared, so the amounts of sickness and injury stay as they were.<br>Art. 38 c. 4 gives the injury at work the treatment of art. 39, the net pay with the insurer's indemnity: the file has no injury rule yet. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 38 c. 4; art. 39 cc. 8-9 e chiarimento a verbale n. 1 (PDF pp. 64-67), on the page images: the pay of a work injury. | corrected | The top-up of the INAIL indemnity to the whole net pay was not in the file: a work injury was paid the measures of the law alone. |
| 2026-12-23 | claude-opus-5-6 (ai) | Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement. | corrected | The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.<br>The tables of 2024 and April 2025 are tranches of the CCNL of 26 January 2023 and are part of the minimo before the renewal. |
| 2026-12-23 | claude-opus-5-6 (ai) | The end of the advance of the INAIL indemnity, p. 67, on the page image. | confirmed | The clause advances the indemnity with no end: it does not stop with the top-up. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 20 c. 10 (p. 47): the hours of the full-time day, for an absence of less than a day. | corrected | The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused. |
| 2026-12-27 | gpt-6-sol (ai) | Read complete signed 2020 Art. 2 par. A pp. 21-23, Art. 23 pp. 50-51, renewal 2025 Art. 2 par. A pp. 18-22 and Art. 70 p. 38 at 2026-12-27T19:46:29+01:00; settle 1-rules 5 and 8, confirm 1-values 4 with the existing Art. 23 review. No automatic cohort or qualification inferred. | flagged | The new 2026 maximum of 36 months is shortened by 6 months for relevant EQF 4/5 or 12 for relevant EQF 6/7; up to 6 documented prior apprenticeship months with another CCNL employer may instead reduce it. The greater, not the sum, applies. Existing apprentices keep 2023 rules. Level I cannot be the professionalising destination. These clear words have no diploma/cohort input in the agreement model: a D destination on January 2026 minima reaches EUR 2162.08 rather than F EUR 2021.12 six months sooner when qualified (EUR 140.96 monthly difference in that interval), not for every apprentice.<br>Art. 2 counts apprenticeship service after continuation; Art. 23 begins a D scatto of EUR 16.53 per month from the month after 24 completed months of counted service, without paying a scatto during training. An apprentice confirmed after 36 months does not begin a new 24-month clock. Existing promotion conversion retains whole and fractional steps, EUR 30.99 for three I steps plus EUR 11.88 for one H step is EUR 42.87; no modelled euro changes here. |
| 2026-12-27 | gpt-6-sol (ai) | Read signed Art. 27 a PDF p. 58, Art. 19 cc. 1-3 p. 45 and the entire Art. 57 p. 87 at 2026-12-27T19:40:59+01:00; settle 1-rules 3 and identical 3-groups 24. | flagged | The cash indemnity is 8% of the minimum for a Group 1 worker normally handling cash with financial liability. Declare the existing separate special-indemnity treatment: exclude it from the Art. 19 c. 1 hourly base and the Art. 57 enumerated TFR base. Competing reading includes it as 'eventuali altre eccedenze sul minimo contrattuale' in both. At D minimum EUR 2162.08, the indemnity is EUR 172.97 monthly either way; inclusion versus exclusion would add EUR 2.00 to eight hours at 25% and EUR 12.81 to one month's TFR provision (1/13.5). The text does not expressly decide whether this special indemnity is an 'eccedenza'. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 11 cc. 1-7 and final chiarimento PDF pp. 36-37 on 2026-12-27T18:29:37+01:00; settle 1-rules 18's missing actual-duties and holiday-pay sentence. | corrected | When the usual combination of duties removes discontinuity in fact, treat the worker like a continuous operaio; the employer cannot apply a discontinuous premium schedule merely from an old job title. The caller must state duties. Art. 11 c. 5 calculates holiday, ferie and thirteenth pay from the discontinuous worker's own normal 45/48-hour pay. I 41st weekday hour with actual continuous duties: illustrative EUR 9.33 base plus EUR 1.68 premium versus EUR 9.33 base alone on a genuinely discontinuous 45-hour week, but this sentence does not change automatic cash without the duty facts. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 57 PDF p. 87 on 2026-12-27T18:29:37+01:00; settle 2-notes-and-rows 13 by expanding the abbreviated closed-list sentence, without introducing absent payroll facts. | corrected | The word 'esclusivamente' makes the complete enumerated list material: it includes seniority and individual excess, quadro function, production and piecework and discontinuous compensation, plus thirteenth and notice indemnity derived from those elements. The existing EUR 1,744.73 I example already includes the EUR 30 substitute and EUR 80 shift retention; no amount changes for that example. The additional elements require caller facts, not invented constant payments. |
| 2026-12-27 | gpt-6-sol (ai) | Read complete signed Art. 9 cc. 1-5, PDF pp. 34-35 on 2026-12-27T18:29:37+01:00; settle 3-groups 48 and 1-rules 21 for ex-festivita CIG. | corrected | Art. 9 c. 3 explicitly includes suspension with Cassa integrazione guadagni for the four substitute rest days; c. 4 separately prorates ROL against actual work with listed equivalents, and c. 5 absorbs company-level reductions. Calendar-day fraction remains a declared worker-favourable method, not signed words. For an entire CIG year, 32 hours must not accrue: EUR 298.68 at I if the /173 minimum hourly rate is EUR 9.33375; no automatic reduction without caller suspension facts. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed renewal 2023 Art. 34 par. B cc. 5-bis and 5-ter pp. 16-17 at 2026-12-27T18:09:02+01:00 alongside the 2020 general reference p. 62. | corrected | Corrected the false claim that the CCNL has no contract-specific hourly parental leave fraction. The 2023 renewal gives two/four-hour blocks, one/two for short part-time and four for shift workers; no additional contractual wage is asserted. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 43 par. A p. 75 at 2026-12-27T18:09:02+01:00; separate ordinary exams from university diploma and degree exams. | corrected | One paid day per ordinary exam, four for a diploma universitario or laurea exam; corrected the census sentence. Four days preserve ordinary wages, not four extra wage payments. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 20 p. 46 at 2026-12-27T18:09:02+01:00; late payment may trigger a worker-elected exit, not merely interest. | corrected | Corrected the census omission of the worker's right to terminate with TFR and notice indemnity after an employer-caused uncontested delay exceeding ten days. No automatic exit or fixed indemnity without notice and pay facts. |
| 2026-12-27 | gpt-6-sol (ai) | Checked 2026-12-27 at 13:26:38 +0100: signed base Art. 18 PDF p. 45 and signed minimum table PDF p. 1; reviewed census applicability of classification, scheduling and paid absence clauses. | confirmed | At F, the 2026 monthly minimum is EUR 2021.12, the 2027 minimum is EUR 2081.12 and the monthly-to-hourly divisor is 173.<br>Reviewed paid absence clauses preserve ordinary pay rather than create additional monthly wage items; placement and shift planning depend on employer inputs. |
| 2026-12-27 | gpt-6-sol (ai) | Checked 2026-12-27 at 13:32:06 +0100: signed base Art. 25, PDF pp. 57-58. | corrected | The signed base expressly pays a thirteenth before Christmas; 13 monthly pays are correct, but the prior value cited only a secondary edition. No fourteenth entitlement was found in the signed base or renewals. |
| 2026-12-27 | gpt-6-sol (ai) | Checked 2026-12-27T13:39:56+01:00: signed base arts. 12, 13, 15, 24, 27, 30, 36, 39 and 65; 2023 Art. 34; 2025 replacement of the 2023 leave. | flagged | Six already configured shift, illness-window, holiday-list and travel-rate variants agree with the signed clauses; five tests compare hand-transcribed amounts and dates.<br>Six non-fixed or paid-time/historical variants are classified with signed quotations; the 2025 renewal replaces the old two-month domestic-violence extension with three months.<br>Corrected the mistaken 22-06 description of the operaio non-shift night band to 02-06 from signed Art. 12, PDF p. 37. The night-work categories row remains open until the correct time windows are demonstrated in calculation. |
| 2026-12-27 | gpt-6-sol (ai) | Checked at 2026-12-27T13:47:39+01:00 against signed base Arts. 23 and 28 (PDF pp. 50-51, 59). | corrected | Replaced an unsourced seniority provenance and a derived Q allowance provenance with signed clauses; Q allowance is also in the Art. 19 and 57 lists. Art. 28 c. 5 'potrà assorbire' allows but does not require absorption. Declared: supplying an absorbing individual code signals the company's election; if no election, both are paid. For Q with EUR 30 superminimo, elected EUR 50 versus unelected EUR 80 monthly; the alternative would automatically absorb EUR 30 even without election. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T13:49:20+01:00 against signed base Arts. 2, 4, 12, 52; PDF pp. 24, 27-28, 37, 83. | corrected | Three-hour fine cap; three-day suspension; non-shift night rates by group. Fixed-term comporto and manual job placement do not themselves create additional wages. |
| 2026-12-27 | gpt-6-sol (ai) | Checked at 2026-12-27T13:51:56+01:00 against signed base Arts. 8 and 10 (pp. 32, 35) and 2025 renewal Art. 10 (p. 30). | corrected | Art. 8 cc. 14-16 p. 32: 50% is the default recovery share, but 'Eventuali diverse Intese sulla percentuale di recupero' permit a different company/RSU or territorial-union agreement; caller supplies actual banked hours. For I, one overtime hour normally banks 0.5 hour (EUR 4.67 at EUR 1,614.73 / 173); a company-agreed 25% banks 0.25 hour (EUR 2.33), EUR 2.34 less rest credit, premium still paid next month. New elastic premium 16%; old struck-through 40% not effective. Declared worker-favourable payment of unused hours after deadline. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T13:54:19+01:00 against signed base Arts. 12, 25, 27 and 56, PDF pp. 39, 57-58, 86. | corrected | Cash handler role pays 8% of level minimum; G/H resignation minimum is three calendar weeks; flexible Saturday EUR 5.16 outside the TFR; thirteenth accrues after strictly more than 15 days. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:03:39+01:00 with signed 2025 renewal Art. 2 pp. 19-20 and base Art. 39 p. 67. | corrected | Six months of job protection, eight with certified disability; INPS-linked 75% of net pay for first two months across episodes, read as 61 days in the worker's favour; the observation window is a declared reading. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:05:59+01:00 to signed 2025 renewal Art. 39 c. 8 p. 33 and base Art. 39 c. 9 pp. 65-66. | corrected | Disability increases ordinary comporto from six/nine/twelve to eight/twelve/sixteen months, with certified lifesaving therapy left out up to the ordinary comporto. Group 3 half pay only after INPS ceases. The additional months use a worker-favourable half-pay reading. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:09:38+01:00 with signed base Art. 24 p. 52, All. 1 p. 99, Arts. 19 and 57 pp. 45 and 87, and 2025 renewal Art. 24 p. 32. | corrected | Annex 1 p. 99 has ten distinct per-level amounts, not a single I value: H EUR 33 versus I EUR 30, conditional EUR 3 monthly difference; data already stores all ten. Art. 24 c. 5 applies to firms of at most 100 without past bargaining; c. 6 three-year condition starts only 1 January 2022 under the p. 57 clarification. The pre-2022 employer-size/eligibility split and R25 p. 19 apprentice-only minimum remain pending. The existing unknown-company-facts default paying the substitute is declared worker-favourable, not signed eligibility; a stated company result premium displaces it. Art. 19 c. 2 and Art. 57 include the substitute but Art. 19 c. 1 does not. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:12:34+01:00 to signed 2023 renewal Title IV paragraphs A-C, pp. 6-7; no 2025 health amendment found. | corrected | From January 2024 eligible workers are registered, EUR 14 employer contribution for either industry or existing company scheme, and EUR 7 withheld only for the optional upgraded plan. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:15:32+01:00 with signed base Art. 3 cc. 2-4, pp. 24-25; 2025 renewal Art. 3 p. 23 has only a new c. 6. | corrected | Only groups 1 and 2 have extra pay to the half or end of the month after the first or second probation month on dismissal; no mutual notice during probation. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:23:42+01:00 with signed base Art. 9 pp. 34-35, Art. 16 pp. 41-43 and Art. 40 p. 68; renewals leave Art. 16 and Art. 40 unchanged. | corrected | Four abolished-holiday days are distinct from 52 to 116 ROL hours; five calendar months of gross maternity integration. Category-dependent ferie remain open. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:28:11+01:00 with signed base Art. 11 cc. 1-5, PDF pp. 36-37. | corrected | Discontinuous 9-hour days use a 45-hour normal week; 10-hour days use 48; premiums after 60 rise only for the 61st and later hours. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:30:20+01:00 with signed base Art. 31 cc. 1-6, PDF p. 60, and Art. 19 c. 1, PDF p. 45. | corrected | An ordered relocation with family pays one whole month; without family half; reimbursement of actual expenses requires actual cost facts. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:31:55+01:00 with signed base Art. 11 c. 6, PDF p. 37, and Art. 12 c. 4 n. 5, PDF p. 37. | corrected | A guard working nights exclusively receives five cents per day regardless of the 8/9/10-hour schedule; a day is represented by a shift event. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:35:36+01:00 with signed 2023 renewal Art. 9 c. 4, PDF p. 14, and base Art. 9 cc. 1-4, PDF pp. 34-35. | corrected | Compulsory paternity and three L. 104 days preserve ROL accrual since February 2023; other sickness exclusions remain open. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:37:02+01:00 with signed base Art. 39 Chiarimenti a verbale c. 3, PDF p. 67 and Art. 25 c. 1, PDF p. 57. | confirmed | Art. 39 p. 67: 'Nell'ambito della corresponsione del trattamento economico di malattia previsto dal comma 9 del presente articolo, l'azienda corrisponderà un'integrazione dell'indennità a carico degli istituti assicuratori, anche con riferimento alla 13? mensilità.' A three-month recognized sickness does not diminish the whole I December EUR 1,644.73 thirteenth; latest renewals do not delete this clarification. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:37:43+01:00 with signed base Art. 16 c. 8, PDF p. 42; Art. 8 c. 1, p. 30; Art. 18, p. 45; and Art. 30 note, p. 60. | corrected | Corrected /25 (only a travel-day convention) to 8 hours /173 for a usual five-day week as worker-favourable declared reading; EUR 10.08 more per leave day at I. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:40:07+01:00 with signed base Art. 9 c. 3 PDF p. 35, Art. 16 cc. 8-9 p. 42 and Art. 18 p. 45. | corrected | Art. 9 c. 3: 'I riposi di cui al comma 1 del presente articolo saranno riproporzionati qualora nel corso dell’anno si verifichino i seguenti casi: assunzione, risoluzione del rapporto di lavoro, assenze non retribuite, sospensione del rapporto di lavoro con l'intervento della Cassa integrazione guadagni.' The text has no express permit settlement price: declared worker-favourable reading pays remaining hours at /173 rather than forfeiting EUR 298.68 for 32 ex-festivita hours at I. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T14:46:18+01:00 with signed base Art. 16 c. 9 and Norma transitoria, PDF pp. 42-43. | corrected | Art. 16 Norma transitoria, PDF pp. 42-43: 'assunti precedentemente al 31.3.1996, al compimento del 18mo anno di anzianità' and 'pari a 27,5 giorni lavorativi'. For a hire on 30 March 1996 or earlier, all 18 years have elapsed by 2020; a hire on 31 March does not qualify. Group 1 or 2 must be supplied as an employment role. This does not close the open row for the other seniority tiers or termination. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:01:51+01:00 with signed base Art. 15 par. A cc. 1-2, PDF p. 41. | corrected | Art. 15 par. A c. 2, PDF p. 41, expressly includes 'con il giorno destinato al riposo compensativo, qualora non si proceda a spostamento'; Tuesday 6 January 2026 at level I pays (1614.73 + 30)/25 = EUR 65.79. The moved-holiday branch remains open; 4 November is outside the closed holiday list. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:10:10+01:00 with signed 2023 renewal Art. 17 PDF p. 15 and 2025 tables p. 1. | corrected | The signed 2023 table column Dal 1/4/2025 gives the prior minimum before the 2026 tranche. At level I the minimum moves from EUR 1,566.80 to EUR 1,614.73, a EUR 47.93 increment. The OCR reads the level glyph I as ] and F as È; row amounts agree with the previously verified 2025 periods. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:20:19+01:00 with signed base Art. 16 c. 1, PDF pp. 41-42. | flagged | Group 3 reaches 25 working days only after 18 years, at month 217. The 10-year threshold for groups 1 and 2 is still open; the shared tier is not enough. At level I five days are EUR 1,614.73 * 5 / (173 / 8) = EUR 373.35. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:26:48+01:00 with signed base Art. 16 c. 1, PDF p. 42. | corrected | Groups 1 and 2 move from 20 to 25 working days after ten years; group 3 only after eighteen. Five days at level I are EUR 373.35 on the January 2026 minimum. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:30:19+01:00 with signed base Art. 16 c. 1 and Norma transitoria, PDF pp. 42-43, and Art. 52, PDF p. 83. | corrected | Art. 52 c. 1 caps the fine at three hourly pays and suspension at three days, consistent with the existing rule. The Art. 16 legacy group 1/2 cohort keeps 27.5 days; its earlier note that other tiers were still open is stale after the new 121-month category tier. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:32:16+01:00 with signed base Art. 58, PDF p. 88, and Art. 56, PDF p. 86. | confirmed | Art. 58 sends the indemnity in place of notice and TFR to the statutory beneficiaries. The dismissal notice band for F at under five years is one month; Art. 19 and Art. 25 give (EUR 2,021.12 + EUR 37) * 13 / 12 = EUR 2,229.63, in addition to TFR. The allocation among beneficiaries is not computed. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:35:37+01:00 with signed base Art. 22 cc. 2-4, PDF p. 47. | confirmed | 8% of the minimum plus EUR 0.52 monthly; level I in 2026 is EUR 129.70 for 173 hours. A shortfall beyond the worker’s control is topped up. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:36:16+01:00 with signed base Art. 22 cc. 15, 17, PDF pp. 48-49. | confirmed | For 40 hours, the 90% guarantee of EUR 1.00 hourly average is EUR 36.00; with EUR 0.50 average the 8% floor of EUR 29.99 prevails. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:37:14+01:00 with signed base Art. 22 cc. 22-24, PDF p. 49, Art. 19 p. 45 and Art. 57 p. 87. | confirmed | After over 15 years, once the move has lasted six months, 80% of the caller-stated loss on a three-year average is retained, in the 13th and TFR. EUR 100 lost produces EUR 80 monthly, EUR 60 for nine twelfths of the 13th. No stacking with piecework on return. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:38:45+01:00 with signed base Art. 26, PDF p. 58, and Art. 57 p. 87. | confirmed | More than 20 years of shifts, permanent removal after six months, 80% of loss measured from the preceding three years. EUR 100 monthly loss yields EUR 80 as an individual element. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:40:33+01:00 with signed base Art. 20 c. 2, PDF p. 46. | confirmed | Interest of five points above the official discount rate arises when the employer pays more than ten days after its own due date; the payroll engine calculates wages due, not late payment compensation after a breach. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 22 cc. 1–32 pp. 47–50 and Art. 57 p. 87 at 2026-12-27T18:24:13+01:00; paced non-pieceworkers' minimum. | corrected | Art. 22 c. 30: 'Quando i lavoratori siano vincolati nel loro lavoro al ritmo di altri lavoratori retribuiti a cottimo sarà ad essi corrisposta, in aggiunta alla paga base, la percentuale minima di cottimo'. The same minimum event can pay a paced time worker; caller must state paced hours. Art. 22 c. 2 names '8% ... con l'aggiunta ... € 0,52 mensili'. Declared worker-favourable reading includes that addition: level I 40 hours EUR 29.99 rather than EUR 29.87 (EUR 0.12). Art. 22 c. 29 preserves existing piece earnings on an unchanged transfer; c. 24 says the larger amount absorbs the smaller on return. No default automatic event can be inferred without workplace facts. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 57 p. 87 and Art. 24 c. 5–6 p. 52 at 2026-12-27T18:24:13+01:00; cross-check note 12 arithmetic. | confirmed | Art. 57 expressly includes 'indennità sostitutiva del premio di risultato di cui al comma 5 e al comma 6'. The reader's EUR 1,714.73 omits the level I EUR 30 substitute. EUR 1,614.73 + EUR 30 + EUR 80 + EUR 20 = EUR 1,744.73, plus EUR 20 reimbursement = EUR 1,764.73 gross. The €30 is stored by level I through Q, not a single printed level. The note now makes the arithmetic explicit. No pay change. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 16 cc. 1–10 p. 42 and Art. 2 cc. 9–14 p. 22 at 2026-12-27T18:21:51+01:00; under-16 leave in all employment categories. | corrected | Art. 16 c. 5 says 'Per gli adolescenti che non hanno compiuto i 16 anni, il periodo di cui al 1° comma è stabilito in 30 giorni di calendario.' No apprenticeship condition. Art. 2 c. 10 separately names apprentices. An ordinary level I adolescent on a five-day schedule earns 150/7 rather than 20 working days, about EUR 106.67 more on a EUR 1,614.73 minimum. Converting calendar to 150/7 five-day working days is a declared schedule reading rather than awarding 30 working days: the latter would overstate annual leave by 60/7 working days. The signed entitlement itself is mandatory for every adolescent, not just apprentices. |
| 2026-12-27 | gpt-6-sol (ai) | Compared again at 2026-12-27T18:18:05+01:00 with the full signed base Art. 14 PDF p. 40, Art. 15 p. 41, Art. 19 p. 45 and Art. 57 p. 87. | confirmed | The premiums of regular shifts averaged over the preceding twelve months enter festivities as well as ferie, 13th, sickness, injury, and additional rest. EUR 100 stated monthly average adds EUR 4.00 to one Art. 15 extra holiday quota (EUR 100 / 25) and EUR 100 to a full 13th. This is signed wording, not a declared optional reading. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:44:29+01:00 with signed base Art. 2 c. 10, PDF p. 22. | confirmed | Thirty calendar days convert to 150/7 working days on a five-day week, rather than thirty working days; at level I the extra 10/7 days over four weeks are approximately EUR 106.67. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:50:30+01:00 with signed base Art. 22 Norme transitorie c. 2, PDF p. 50. | confirmed | Only employees already in service on 30 April 2000 retain their historically fixed personal allowance. EUR 30 becomes EUR 25.87 when they also receive the result substitute; the caller must supply that historical sum. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:54:00+01:00 with signed base Art. 57 PDF pp. 87-88. | confirmed | Thirteen and a half as denominator, 30/30 of the monthly pay, and caller-stated historical fund; at I in September 2026 the 1644.73 minimum plus result substitute yields a TFR monthly quota EUR 113.60 after the statutory employee deduction. The scan of the special legacy sums on p. 88 is doubtful and remains open. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:56:00+01:00 with signed base Art. 15 par. A c. 2, PDF p. 41. | confirmed | The clause pays 1/25 for a Sunday, coincident or compensatory rest day holiday «qualora non si proceda a spostamento». DECLARED: any actually moved holiday suppresses the extra quota; the caller records the move, independently of who requested it. The competing reading limits the exception to employer-initiated moves or requires a rest within the same month: neither condition appears on the page. I Epiphany with EUR 30 substitute: EUR 65.79 without a move, EUR 0 extra cash with a move (EUR 65.79 difference); ordinary pay and the actual substitute rest are unaffected. No permission is implied merely by a request without an actual move. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T15:59:27+01:00 with signed base Arts. 18-19 PDF p. 45 and Art. 15 PDF p. 41. | confirmed | Article 19 c. 1 expressly includes the Q function allowance: a Q shift premium on eight hours at 28% includes 50 / 173 * 8 * 28% = EUR 0.65, not zero. Art. 12 c. 11 makes the EUR 5.16 Saturday TFR exclusion conditional on no different company provision; it is not an absolute prohibition. Article 19 c. 2 also takes the result substitute into holiday pay. Re-read all Art. 12 cc. 1-11 at 2026-12-27T19:25:25+01:00 (gpt-6-sol): c. 8 says 'elementi retributivi', not the statement's typo 'computivi'; its base and amounts were already correct. No rate changes without a different company rule. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T16:04:19+01:00 with signed base Art. 7 cc. 2-3 PDF p. 29 and Art. 16 p. 42. | confirmed | Half of prior operaio service counts for leave on qualification change; whole service counts for scatti. With 120 earlier months out of 180, the 121-month tier is not reached. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 24 Nota a verbale cc. 1-2 PDF p. 57 at 2026-12-27T18:15:10+01:00. | corrected | Hires from 16 April 2000 also receive the company-established consolidated premium: full after four years, pro rata before that on company terms. A hypothetical EUR 100 company amount remains EUR 100 after year four; before that, no national percentage is given. No unconditional payroll amount changed. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T16:06:04+01:00 with signed base Art. 32 PDF pp. 60-61 and Art. 18 PDF p. 45. | confirmed | Art. 32 c. 1 restricts paid interruptions of at most 60 minutes to Gruppo 3; c. 2 pays retained presence beyond 60 minutes without that restriction. Other workers' short interruption is not automatically paid. An hour recovered at normal rate adds EUR 9.33 at level I. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T16:07:28+01:00 with signed base Art. 57 PDF p. 87. | confirmed | At level I the monthly minimum and EUR 30 result substitute enter; EUR 80 shift retention and EUR 20 meal pay enter; EUR 20 expense reimbursement does not. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T16:14:05+01:00 with signed base Art. 14 PDF p. 40. | confirmed | Art. 14 requires inclusion but states neither the leave-day nor hourly conversion divisor. DECLARED worker-favourable reading: 21.625 working days and 173 hours; on EUR 100 average five ferie days pay EUR 23.12 versus EUR 20.00 at 25 days, and five ROL hours EUR 2.89 versus EUR 2.78 at 180 hours. Both comparisons are conditional, not additional ordinary wages. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T16:15:57+01:00 with signed base Art. 57 PDF p. 88, historical balances only. | confirmed | EUR 60,000 of caller-stated reserve produces EUR 217.81 of January 2026 revaluation. Historical lump-sum figures remain OCR-uncertain and are not inferred. |
| 2026-12-27 | gpt-6-sol (ai) | Compared at 2026-12-27T16:17:38+01:00 with signed base Arts. 20 and 50 PDF pp. 46 and 81. | confirmed | Level F EUR 2,021.12 / 176 is EUR 11.48 for one unpaid hour and EUR 91.87 for an eight-hour day in January 2026. Provenance status is verified. |
| 2026-12-27 | gpt-6-sol (ai) | Art. 29 c. 2 damage instalment cap against signed base PDF p. 59. | confirmed | Art. 29 cc. 1-2 p. 59 requires prompt contestation of known damages and instalments no greater than 10% of 'retribuzione mensile'. DECLARED READING: use regular monthly pay, not all gross monthly earnings. For D with EUR 2,162.08 regular pay and hypothetical EUR 100 variable pay, maximum deduction is EUR 216.21 rather than EUR 226.21, EUR 10 less per month; the alternative treats variable earnings as part of monthly remuneration. |
| 2026-12-27 | gpt-6-sol (ai) | Unenrolled pension worker still gets the mandatory employer health contribution, signed renewal Title III and 2023 Title IV. | confirmed | Title III states contributions on membership; Title IV states the EUR 14 monthly employer health contribution without opt-in for eligible workers. |
| 2026-12-27 | gpt-6-sol (ai) | Signed base Art. 10 c. 11 PDF p. 36, 16% read on page image and 50% beyond the annual limit. | confirmed | Signed image shows 16%, rather than OCR 1 %, up to 30% of annual part-time hours; beyond 30% the rate is 50%. |
| 2026-12-27 | gpt-6-sol (ai) | Art. 23 cc. 4-6 signed base PDF p. 51, level change keeps the matured euro amount. | confirmed | Old increments remain at their euro amounts and count, including fractions, towards five at the new level; the running biennium continues. |
| 2026-12-27 | gpt-6-sol (ai) | Art. 57 Nota a verbale, signed base PDF p. 88, historical sums read from page image. | confirmed | OCR EUR 2841 is EUR 28.41 on image; EUR 64.56 is clear. Only in-force, out-of-probation workers on the respective historical date; already paid amounts are excluded. |
| 2026-12-27 | gpt-6-sol (ai) | Art. 64 signed base PDF p. 94; unpaid public and union office leave. | confirmed | Office leave keeps seniority, excludes thirteenth and ferie, and pays nothing; the maximum duration depends on prior continuous service. |
| 2026-12-27 | gpt-6-sol (ai) | Forklift logistics progression at H, signed 2025 renewal PDF p. 26. | confirmed | From January 2027 an eligible H logistics forklift operator moves to G after twelve completed months at H; an unstated role has no automatic passage.<br>DECLARED READING: 'A partire dal 1° gennaio 2027' for carrellisti prevails even at employers with 30 or fewer workers; alternative: the earlier 'Per le aziende ... fino a 30 ... 1° giugno 2028' defers this as a new position. In January 2027 G EUR 1,883.45 vs H EUR 1,796.11, EUR 87.34 monthly minimum difference, EUR 89.34 including the result substitute. This applies only after twelve months at H. |
| 2026-12-27 | gpt-6-sol (ai) | Level I eliminated for five named roles from December 2028, signed renewal PDF p. 26. | confirmed | The signed renewal specifies five positions from December 2028, not all level I workers; the struck-through January 2021 passage is superseded. |
| 2026-12-27 | gpt-6-sol (ai) | Minor rotating shift paid break and absorbed daytime premium, signed base Art. 12 c. 10 PDF p. 39. | confirmed | An eight-hour rotating day shift includes half an hour of paid rest for a minor; its 4% daytime premium is absorbed, and the monthly salary still covers the full shift. Night shifts do not absorb the day-only premium. |
| 2026-12-27 | gpt-6-sol (ai) | Second pass of 2023 pp. 1-19 and 2025 pp. 1-45; salary, function allowance, seniority and tranche source notes. | corrected | Old coverage notes cited outside wage sites and wrongly said only Q has a fixed allowance; replaced with signed Art. 17, Art. 23, Art. 28 and minimum-table citations. The old Q page reference was 40; the signed base clause is PDF p. 59. |
| 2026-12-27 | gpt-6-sol (ai) | Second page-by-page audit of 2023 pp. 1-19 and 2025 pp. 1-45, two previously uncensused time-at-work clauses. | confirmed | 12 employer-scheduled on-the-job training hours exclude probationary and fixed-term employees; no added wages. The safety-day permit is extra to regular RLSSA permissions but has no fixed hours or separate cash amount. |
| 2026-12-27 | gpt-6-sol (ai) | Signed 2020 Titolo III, PDF pp. 12-13, paragraphs 5-8, and signed 2025 renewal Titolo III, PDF p. 12; checked each enrolment fee and TFR share clause. | corrected | The firm pays EUR 3.62 per employee in force unless already paid, in addition to the worker's EUR 3.62 at enrolment. Contributions start in the month after delivery of the application, not necessarily the month after joining; first employed after 28 April 1993 remit all TFR, whereas earlier workers select 33/50/75/100%. The payroll fee is placed in the joining month. |
| 2026-12-27 | gpt-6-sol (ai) | Read signed 2020 Titolo IV pp. 14-15 in full and signed 2023 renewal Titolo IV pp. 6-7: 2020 contribution retained in 2023, replaced in January 2024. | corrected | For a stated 2023 member: EUR 8 of the employer and EUR 8 of the worker monthly; not automatic. The signed EUR 2.50 one-off each remains unmodelled pending an enrolment date and worker-fee support for health funds. |
| 2026-12-27 | gpt-6-sol (ai) | Read signed 2020 Art. 12 cc. 5-11, PDF pp. 38-39, and Art. 13 c. 2 PDF p. 40, including the continuous-cycle supplement. | corrected | The fixed night-shift allowance at every level is on top of the percentage but already includes effects on indirect and deferred pay; c. 6 explicitly excludes it from every other institute, including TFR. Each of the fourteen level/shift-count bands must exclude TFR; the 28%/40% percentage is not excluded by this sentence. |
| 2026-12-27 | gpt-6-sol (ai) | Read all of Art. 39 cc. 7–17, 2020 pp. 65–67, and Art. 7 c. 3, p. 29. At exactly 36 and 72 completed months the worker remains in the lower seniority band; Art. 38 c. 4 imports the same pay bands for work injury. | corrected | "fino a 3 anni" includes 36 months; "oltre 3 e fino a 6 anni" includes 72. Move higher pay and comporto thresholds from 36/72 to 37/73 completed months, also for disability and injury. This is clear text, not a declared choice. |
| 2026-12-27 | gpt-6-sol (ai) | Read 2020 Art. 38 cc. 1–6, p. 64 and Art. 39 cc. 7–17 and chiarimento 1, pp. 65–67: separate retention until recovery from limited pay and conditional INAIL advances. | corrected | Art. 38 c. 5: "fino alla guarigione clinica o stabilizzazione" is job retention, not unlimited employer wage. Chiarimento 1 conditions the INAIL advance on no contribution liability and guaranteed insurer reimbursement, also for probation. No signed clause states INAIL pays 75%; the previous transformation inferred zero employer top-up after 3/4/5 months without evidence. Rule values unchanged; insurer and employee facts remain required. |
| 2026-12-27 | gpt-6-sol (ai) | Read all signed 2025 renewal Art. 39 c. 8, p. 33, against base 2020 Art. 39 cc. 7–17 pp. 65–67: disability comporto eligibility and worker notice. | corrected | Renewal: "certificata ai sensi degli articoli 3 e 5 della Legge n. 104/1992 e/o computati/e ai sensi della Legge n. 68/1999, e comunicata al datore di lavoro". The role certified_disability must be set by caller only for a certified AND employer-notified disability. No automatic 8/12/16-month retention for an unreported disability. No separate monetary-rate change: at D January 2026 half a 1/26 daily minimum is EUR 41.58 when the extended period is payable. |
| 2026-12-27 | gpt-6-sol (ai) | Read signed 2025 renewal Art. 2 cc. 9-10 pp. 19-20, transitory provision p. 22 and Art. 70 p. 38 at 2026-12-27T17:56:28+01:00. | corrected | The eight-month disability comporto starts 1 January 2026, not the signing date; at I the additional 61 days allow up to EUR 46.58 target per full-pay day only within the first two months; the added days carry no employer top-up. Apprentices already in force retain the 2023 rules and require cohort selection not represented by this undifferentiated rule. |
| 2026-12-27 | gpt-6-sol (ai) | Read 2020 Art. 39 cc. 1–18 and clarifications pp. 64–67 at 2026-12-27T17:57:58+01:00, for sickness of Groups 1 and 2. | corrected | Removed unsupported claim that industry impiegati have no insurer sickness indemnity. Clear words 'sempreché non risultino superati i limiti temporali' condition the two-thirds rate: half instead if b) cannot apply. D daily 1/26 of EUR 2,162.08 gives EUR 55.44 versus EUR 41.58, EUR 13.86 contingent difference. Engine lacks insurer-limit input; pay change remains pending, not declared away. |
| 2026-12-27 | gpt-6-sol (ai) | Read full Art. 40 and clarification p. 68 with Art. 19 c. 2 p. 45 at 2026-12-27T17:59:59+01:00; compare gross and net readings. | confirmed | Declared gross-target reading of '100% della retribuzione' rather than net; Art. 39 expressly uses 'netto' for operai sickness, but the maternity clause does not. At D minimum EUR 2,162.08, a hypothetical net of EUR 1,800 and zero insurer benefit would yield EUR 2,162.08 instead of EUR 1,800 integration, +EUR 362.08; actual net and insurer amounts are unknown. No rule change. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed 2020 Art. 10 cc. 1–14 and clarification, pp. 35–36, Art. 19 pp. 45–46, and 2025 renewal Art. 10 p. 30 at 2026-12-27T18:35:41+01:00. Re-extracted part-time base inclusion with gpt-6-sol at 2026-12-27T19:20:31+01:00 against distinct Art. 12 c. 8 base. Re-read the clarification and c. 6 and c. 11 with gpt-6-sol on 2026-12-27T19:25:25+01:00: employee-requested variations and the seven-day notice window require caller facts; the inclusive deferred premium needs no duplicate TFR accrual. | corrected | Art. 10 c. 5 already grants 10% on relocated and increased hours until the 2025 revision raises increased hours to 16% from 2026; c. 6 already grants 20% for short notice. Pre-2026 zero is contrary to clear text: on four eligible level-I hours at the minimum EUR 1,614.73 / 173, the 10% premium alone is EUR 3.73 rather than zero, and short notice is EUR 7.47. The Art. 19 c. 2 base now includes the result substitute in all five part-time bands, unlike Art. 12 c. 8 ordinary overtime. At level I the extra EUR 30 raises four-hour premiums by EUR 0.07 at 10%, EUR 0.11 at 16%, EUR 0.14 at 20%, and EUR 0.34 at 50% after rounding each four-hour premium (EUR 18.67 to EUR 19.01); The final clarification expressly removes the c. 5 premium when the worker requests a variation for personal need: a level-I four-hour relocation is EUR 0 rather than EUR 3.80 (2020–2026). Increased hours still earn the ordinary hourly amount; omitting the event without supplying that pay would underpay. C. 6 raises only the hours worked in the days between effective notice and the normal seven-day notice to 20%: for two qualifying and two later level-I hours the premium is EUR 5.70 (EUR 3.80 + EUR 1.90), not EUR 7.61 on four short-notice hours. The caller must split the hours; no event currently carries the worker-request fact or the notice dates. Supplementary c. 11 calls its 16%/50% premium 'comprensiva dell'incidenza ... indiretti e differiti'; retained TFR exclusion reads this as already incorporating deferred pay, versus adding separate TFR on the same premium. On four level-I supplementary hours the 16% premium is EUR 6.08, with no second EUR 0.45 TFR provision on that premium (EUR 6.08 / 13.5, rounded). This does not deny the TFR relevance of the separately paid ordinary hour. Pending: explicit engine input for worker request and notice dates. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed renewal 2025 Art. 4 par. C cc. 16–18, pp. 25–26 at 2026-12-27T18:35:41+01:00: specify which level-I production jobs move to H on completion of probation. | corrected | C.17 limits the post-probation change to production machinery operators and assembly workers; it does not move all level-I workers. The correct 2026 minimum for an eligible worker after employer reclassification is H EUR 1,796.11 rather than I EUR 1,614.73, a conditional EUR 181.38/month. Other positions are governed by a separate C.18 effective December 2028. The engine already takes the worker's recorded level; this fixes the overbroad census sentence. |
| 2026-12-27 | gpt-6-sol (ai) | Read complete signed Art. 15 par. A and B p. 41 and Art. 19 p. 45 at 2026-12-27T18:44:21+01:00; settle the closed-list sentence of 1-rules 24. | corrected | Art. 15 par. A expressly includes 'le altre che eventualmente, in sostituzione o in aggiunta, venissero stabilite': its holiday list is not closed against future established holidays. A 4 November holiday cannot be inferred merely from this contract; caller must state that it was established and its date. If an established holiday overlaps Sunday or compensatory rest without moving it, the same Art. 15 additional 1/25 quota applies: at I EUR 1,614.73 minimum plus EUR 30 substitute is EUR 1,644.73; one extra quota EUR 65.79 instead of EUR 0 when a future holiday is actually established. This is clear text, not a declared exception. No new holiday was added by this reading. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Arts. 20 cc. 1–10 pp. 46–47 and 64 p. 94 at 2026-12-27T18:44:21+01:00; settle 1-rules 20. | corrected | Art. 20 expressly counts 'ore lavorative ... secondo l'intero orario contrattuale' of the individual worker. Eight hours per weekday is only the default 40-hour five-day schedule, not a universal deduction; the caller must supply the actual schedule. The unsupported universal-eight-hour alternative would deduct more for a shorter day: at D EUR 2,162.08 in a month with 184 scheduled hours, a missed eight-hour day deducts EUR 94.00 versus EUR 91.65 for a stated 7.8-hour day with the same monthly denominator (EUR 2.35 more pay). If all 23 days are 7.8 hours, the denominator is instead 179.4 hours and the daily quota remains EUR 94.00. Art. 64 unpaid leave retains seniority but not 13th/ferie; no alternate day count is prescribed. Retain the caller-specific schedule when stated, not a universal eight-hour claim. |
| 2026-12-27 | gpt-6-sol (ai) | Read complete signed Art. 3 cc. 1–5 pp. 24–25 and Art. 20 pp. 46–47 at 2026-12-27T18:44:21+01:00; settle 1-rules 31. | confirmed | DECLARED READING: for an employer dismissal of a group 1/2 worker beyond the initial service-month exception, 'fino alla metà o alla fine del mese in corso' pays until the 15th or end of the month, not merely a fixed half-month quota regardless of the actual termination day. At F EUR 2,021.12 in January 2026, dismissal on 10 January pays EUR 1,010.56 through the 15th versus EUR 643.08 for seven worked weekdays (EUR 367.48 more). The competing fixed half-month reading coincides here in amount but can differ with calendar and schedule; no such uplift for resignations or group 3. Apprentices have their own probation duration, but the clause does not expressly decide applicability of this payment rule; no unsupported blanket exclusion is inferred. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 27 pp. 58–59 at 2026-12-27T18:52:32+01:00; settle 2-notes-and-rows 20. | corrected | Art. 27 applies only to Gruppo 1 and requires both no lodging and no adequate public transport to the centres, the nearest centre at least 5 km away, and no employer transport. Corrected the incomplete census sentence. No nationally fixed euro amount: at D EUR 2,162.08 basic monthly pay before and after; a hypothetical locally agreed EUR 50 indemnity yields EUR 2,212.08 only on proof of every condition, not automatically. |
| 2026-12-27 | gpt-6-sol (ai) | Read complete signed renewal 2025 section E pp. 9–10 at 2026-12-27T18:52:32+01:00; settle 2-notes-and-rows 18 only, not the separate cumulative-month question in row 19. | corrected | The three additional paid months require a woman in the statutory protection path who requests them from the employer; the old sentence omitted both conditions. At D the retained minimum during one qualifying month is EUR 2,162.08 before and after; without the statutory path or a request this additional paid-leave entitlement is EUR 0, not EUR 2,162.08. This is clear text, not a declared reading. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 60 par. A cc. 1–15 pp. 89–90 at 2026-12-27T18:52:32+01:00; settle 2-notes-and-rows 32. | corrected | Clause 10 grants the RSU 1.5 paid hours per employee per year; clause 12 separately grants the named signatory associations half an hour per employee, normally used by delegated RSU members. Added the second pool and 24-hour normal request condition. For 20 employees that is 30 plus 10 collective hours, not two personal hours. At D EUR 2,162.08 / 173, one approved hour preserves EUR 12.50 before and after rather than creating new pay; an unauthorized absence does not qualify. No automatic payroll change without approval. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed Art. 2 c. 26 p. 24 and Art. 39 cc. 7–17 pp. 65–67 at 2026-12-27T18:59:20+01:00; settle 2-notes-and-rows 35 only. | confirmed | Art. 2 c. 26 sets fixed-term retention to one quarter of contract duration (max six months); Art. 39 c. 9 ties sick pay to the retention limits 'sopra indicati'. Declared worker-favourable reference to the limits immediately above in Art. 39 c. 8 rather than importing Art. 2's cap into pay. Under the alternative a D sick day 92 in a 12-month fixed term could lose EUR 55.44 daily after the three-month job-retention cap, if employment continues despite the expiry of mandatory job retention; neither reading overrides a real contract end. No engine payout on unstated facts. |
| 2026-12-27 | gpt-6-sol (ai) | Read whole signed 2025 renewal Title V A p. 13 and 2023 renewal Art. 41 par. A c. 11 p. 18 at 2026-12-27T18:59:20+01:00; settle 2-notes-and-rows 42. | confirmed | The 2025 'apposito permesso' does not expressly say paid; 2023 Art. 41 calls the ordinary RLSSA permit 'permesso retribuito'. Declared worker-favourable paid permission rather than the alternative unpaid new permit. I eight ordinary hours: EUR 74.67 preserved versus EUR 0 unpaid, EUR 74.67 difference; no additional EUR 74.67 wage and no fixed hours in the clause. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed renewal 2025 Art. 45 cc. 1–8 p. 35 at 2026-12-27T18:59:20+01:00; settle 2-notes-and-rows 41. | corrected | Art. 45 grants 12 training hours per eligible worker over the renewal period, with on-the-job training a priority, not an exclusive format. The hours' place in the paid schedule is not express. Declared worker-favourable paid normal schedule versus an off-schedule unpaid alternative: D twelve hours preserve EUR 149.97 versus EUR 0, conditional EUR 149.97 difference, no extra wage or cash-out. Corrected census sentence that had treated all hours as on-the-job. |
| 2026-12-27 | gpt-6-sol (ai) | Read full signed renewal 2023 Art. 34 c. 5-quater p. 17 and signed renewal 2025 section E pp. 9-10 at 2026-12-27T19:06:32+01:00; settle 2-notes-and-rows 19, distinct from row 18's eligibility. | confirmed | DECLARED worker-favourable cumulative interpretation: 2023 'ulteriore periodo retribuito di due mesi' survives 2025 'periodo retribuito ulteriore di tre mesi fermo restando ... primi tre mesi'; competing replacement reading is 3+3 rather than 3+2+3. Signed 2025 words do not expressly revoke the two months. At D, five post-statutory months preserve EUR 10,810.40 rather than EUR 6,486.24 for three, conditional difference EUR 4,324.16, never a double salary. |
| 2026-12-27 | gpt-6-sol (ai) | Read complete signed Art. 39 cc. 8-18 and Chiarimento 2 pp. 65-67 at 2026-12-27T19:06:32+01:00; partially settle 2-notes-and-rows 9, neutral 10-month leave; rolling-window implementation remains open. | flagged | Art. 39 c. 16 says 'periodo neutro' and excludes approved unpaid leave from both job retention and the 36-month window. The calendar-day conversion remains a declared model reading, not printed in the clause. No leave interval input can pause the rolling window yet. Conditional D day after the three-month full-pay stage: EUR 55.44 retained if still within the extended limit versus EUR 0 outside it; no automatic award. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Q — senior manager grade (quadro under L. 190/1985), highest responsibility | € 2,664.67 | 2028-12-01 |
| `A` | A — quadro, highly specialised technical or functional expert | € 2,508.94 | 2028-12-01 |
| `B` | B — technical or administrative manager, high professional grade | € 2,366.95 | 2028-12-01 |
| `C` | C — department head, white-collar employee with operational autonomy | € 2,335.85 | 2028-12-01 |
| `D` | D — team leader, qualified technical/administrative employee | € 2,306.49 | 2028-12-01 |
| `E` | E — highly skilled worker, expert technical employee | € 2,213.43 | 2028-12-01 |
| `F` | F — skilled worker, technical employee (CCNL reference level) | € 2,156.12 | 2028-12-01 |
| `G` | G — qualified worker 2nd category, white-collar employee | € 2,009.25 | 2028-12-01 |
| `H` | H — qualified worker 1st category, clerical staff | € 1,916.08 | 2028-12-01 |
| `I` | I — elementary tasks, simple operations with brief training | € 1,722.57 | 2028-12-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 20.14 |
| `A` | € 18.59 |
| `B` | € 16.53 |
| `C` | € 16.53 |
| `D` | € 16.53 |
| `E` | € 13.94 |
| `F` | € 13.94 |
| `G` | € 13.43 |
| `H` | € 11.88 |
| `I` | € 10.33 |

## Apprenticeship

**professionalizzante** (type: `under_classification`)  
Destination levels: `Q`, `A`, `B`, `C`, `D`, `E`, `F`  
under-level: `2`

**professionalizzante_g** (type: `under_classification`)  
Destination levels: `G`  
under-level: `1`

**professionalizzante_h** (type: `under_classification`)  
Destination levels: `H`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "gomma-plastica-federazione-gomma-plastica/q_allowance_2023_unverified · base_salary · impact unknown · resolved"
    QUADRO FUNCTION ALLOWANCE: signed base Art. 28 c. 5, PDF p. 59: "Ai lavoratori con qualifica di quadro è riconosciuto con decorrenza 1° settembre 2008 un nuovo elemento retributivo denominato Indennità di funzione, pari a euro 50,00 lordi". The 2023 and 2025 renewals do not amend it.

    **Applies when:** `base_salary` applies; level in Q; before 2025-04-01.

    **Remediation:** Resolved: 50 EUR from 1 September 2008 (2021 stesura, p. 40); read on 2026-11-06.

!!! note "gomma-plastica-federazione-gomma-plastica/sickness_pay_bands · sickness · impact yes · resolved"
    SICKNESS PAY BANDS (art. 39 cc. 8-10, stesura 2020 CNEL 138012 pp. 65-67): operai topped up to the net pay for 3/4/5 months then half after INPS stops; impiegati and quadri full pay for 3/4/5 months, two thirds for 3/5/7 months, then half; comporto 6/9/12 months over 36 months; restart after 4 months without sickness. Modelled with SicknessCumulation (review of 2026-12-04).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: art. 39 bands by seniority and category (review of 2026-12-04).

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
| Signed rubber, cables and plastics industry agreement, CNEL 138012 | cnel | — | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/138012) |
| Ipotesi di accordo di rinnovo CCNL gomma plastica 2023-2025, 26 gennaio 2023 con integrazione del 2 febbraio 2023 (scansione firmata, copia FILCTEM-CGIL) | associazione | 2023-02-02 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/gomma_plastica/230126_GOMMAPLASTICA_RINNOVO%20CCNL%202023-2025.pdf) |
| Accordo di rinnovo del CCNL gomma, cavi elettrici e materie plastiche 2026-2028 | associazione | — | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/gomma_plastica/251002-_GOMMAPLASTICA_RINNOVO%20CCNL%202026-2028.pdf) |
| Rinnovo CCNL gomma plastica 2026-2028 (ipotesi 10 dicembre 2025): tabella dei minimi retributivi per livello, Art. 17 (copia FILCTEM-CGIL) | associazione | 2025-12-11 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/gomma_plastica/251002-_GOMMAPLASTICA_RINNOVO%20CCNL%202026-2028_tabelle_minimi.pdf) |

??? note "Coverage notes"
    SALARY MODEL: signed base Art. 17 (PDF p. 44) defines treatment; the signed 2023 renewal Art. 17 (PDF p. 15) and signed 2025 minima table (PDF p. 1) state the monthly minimum for each level and date directly. Fixed allowances, including the Art. 24 result substitute and quadro function allowance, are additional pay elements and not inferred from ratios.
    
    MINIMUM CHECK: the signed 2023 renewal Art. 17, PDF p. 15, lists all 2023-2025 amounts by level; the signed 2025 minima table, PDF p. 1, prints the 2026-2028 figures by level and date. The engine stores those printed values, not coefficients inferred from another source.
    
    TRANCHE DATES: signed 2023 renewal Art. 17 PDF p. 15 sets 1 January 2023, 1 January 2024 and 1 April 2025; signed 2025 renewal Art. 17 PDF p. 31 and its signed minimum table PDF p. 1 set 1 January 2026, 1 April 2027, 1 April 2028 and 1 December 2028, including level F increments of EUR 60, 60, 60 and 15. All ten levels use their printed monthly minima rather than a derived coefficient.
    
    SENIORITY: signed base Art. 23, PDF p. 51, lists fixed biennial euro steps by level and retains the matured euro amount across promotion. The signed 2023 renewal pp. 1-19 and signed 2025 renewal pp. 1-45 leave Art. 23 unchanged (Omissis). No outside wage-table site is used to establish a step.
    
    INPS: reuses 2026-industria.json (Confindustria/CIGO). Federazione Gomma Plastica is a member of Confindustria; CIGO applicable pursuant to D.Lgs. 148/2015.
    
    ADDITIONAL MONTHS: 13 (tredicesima). A quattordicesima is not provided for by the CCNL Gomma e Plastica Industria.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 39, chiarimento a verbale 2° (testo definitivo 2021, scanned), PDF p. 67, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/138012, sha256 2ec73cf8b46366b973eb3e1a6f5067071f6c070208969fd55a0c5183f61120d4): 'I periodi di conservazione del posto di cui al 8° comma, nel caso di più assenze, si intendono riferiti ad un arco temporale di 36 mesi' Modelled as sickness_rules.comporto_windows (6, 9 and 12 months as 183, 274 and 365 days; the 'arco temporale' read as the 36 months before the day).
    
    SHIFT RETENTION (Art. 26, signed base PDF p. 58): Ai lavoratori che si siano avvicendati su tre o su due turni per oltre 20 anni, qualora vengano definitivamente spostati ad orari diurni, sarà riconosciuto “ad personam” un importo in cifra corrispondente all'80% dell'eventuale conseguente perdita di guadagno calcolata in base alla maggiorazione a tale titolo mediamente realizzata negli ultimi tre anni precedenti la decorrenza dell'“ad personam” stesso. After over 20 years on two or three shifts and six months permanently on days, the caller states 80% of the lost three-year average as IndividualElement(code="ad_personam_turni", extra_months=True, tfr_relevant=True). Art. 57 p. 87 includes this amount in TFR. EUR 100 monthly lost at level I: EUR 80 retained. On renewed shifts the caller states only the higher sum. Source: https://pub-44429b7b330a431e94aea589bd6b8bed.r2.dev/B371/138012.pdf sha256 2ec73cf8b46366b973eb3e1a6f5067071f6c070208969fd55a0c5183f61120d4. Transformation: three-year average and employment history are caller-stated, not invented by payroll.
    
    Art. 32, base PDF pp. 60-61: at most 60 minutes of force-majeure interruption stays paid ONLY for Gruppo 3; if kept at the plant during an interruption longer than 60 minutes all presence hours are paid without a group restriction; caller omits unpaid absence events only for eligible hours. Recoverable hours within 30 days are stated as OvertimeEvent with multiplier 1. EUR 9.33 per recovered hour at level I in January 2026. Source: https://pub-44429b7b330a431e94aea589bd6b8bed.r2.dev/B371/138012.pdf sha256 2ec73cf8b46366b973eb3e1a6f5067071f6c070208969fd55a0c5183f61120d4. Transformation: normal hourly pay (EUR 1,614.73 / 173); no overtime premium.
    
    TFR closed list, signed base Art. 57 PDF p. 87: monthly minimum, seniority increments, individual merit and excess pay, quadro function allowance, rotating-shift and retained shift premiums, production premium, result substitute, piecework and protected ad personam piecework, discontinuous pay through 48 weekly hours and meal allowance enter, as do the listed elements in thirteenth pay and notice indemnity; reimbursements do not. Caller-stated IndividualElement must mark its TFR relevance according to the clause. EUR 1,744.73 TFR base = EUR 1,614.73 minimum + EUR 30 result substitute (Art. 24 cc. 5-6) + EUR 80 shift retention + EUR 20 meal pay; EUR 1,764.73 gross adds EUR 20 expense reimbursement. The EUR 30 is not an arithmetic error. Source: https://pub-44429b7b330a431e94aea589bd6b8bed.r2.dev/B371/138012.pdf sha256 2ec73cf8b46366b973eb3e1a6f5067071f6c070208969fd55a0c5183f61120d4. Transformation: listed elements enter the TFR base; other sums do not.
    
    HISTORIC TFR (Art. 57 Nota a verbale, signed base PDF p. 88): EUR 28.41 for a worker in force and not in probation on 31 March 1977, and EUR 64.56 for one in force and not in probation on 14 July 1980. Amounts already paid must not be paid again. Caller supplies historic entitlement and payment status; no unconditional grant to current workers.
    
    HOURLY DIVISOR: signed base Art. 18, PDF p. 45: 'Per tutti i lavoratori la retribuzione oraria si ottiene dividendo la retribuzione mensile per 173.' The divisor is contractual, not a rounded weekly-hours estimate.
    

## Raw data

The contract file this page is generated from: [`agreement/gomma-plastica-federazione-gomma-plastica.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/gomma-plastica-federazione-gomma-plastica.json).

## Usage example

```python
--8<-- "docs/examples/agreement/gomma-plastica-federazione-gomma-plastica/example.py"
```
