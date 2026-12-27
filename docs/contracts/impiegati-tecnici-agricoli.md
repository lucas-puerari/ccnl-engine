# CCNL Impiegati e Tecnici Agricoli — Confagricoltura/CIA/Coldiretti

| | |
|---|---|
| **CNEL code** | `A021` |
| **Sector** | agricoltura |
| **Family** | `agricoltura` |
| **Tax sector** | `agricoltura` |
| **Last renewal** | 2024-06-18 |
| **Workers (est.)** | ~80k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Confagricoltura — Confederazione Generale dell'Agricoltura Italiana
    - CIA — Confederazione Italiana Agricoltori
    - Coldiretti — Confederazione Nazionale Coldiretti
    - FLAI-CGIL — Federazione Lavoratori Agroindustria
    - CONFEDERDIA — Confederazione Italiana dei Dirigenti e delle Alte Professionalità dell'Agricoltura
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

2 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 32 verified / 19 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-06-18 |
| **Last review** | 2026-12-27 |
| **Latest salary tranche** | 2024-07-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | The minimi nazionali di stipendio mensile conglobato of the seven categories against the signed CCNL of 18 June 2024. | confirmed | Art. 31, Tab. 1 (PDF p. 35, signed scan with text layer, read on the page image): the minimi nazionali di stipendio mensile conglobato from 01/07/2024 for Q and categories 1-6 match the 7 values of the file (file 1Q = Q, 1-6 = 1°-6°); they move to verified. Q is printed as 1.788,38 without the indennità di funzione, which Art. 18 lett. b (p. 24, 'una indennità mensile pari a 100 euro, da corrispondersi per 14 mensilità') grants on top, as the file models it.<br>Art. 31 (p. 34) applies the 5% from 1/04/2024 and 1.9% from 1/01/2025 to the stipendi contrattuali of the territorial contracts, not to the national minimi; Tab. 1 has a single date, 01/07/2024 (for territorial contracts renewed under the CCNL 7/07/2021 the minimi apply from the date of their next renewal and no later than 1/01/2027, p. 35). The coverage note that calls the 2025 tranche of the national table missing is wrong: there is no 2025 national minimo, and the open-ended period is correct.<br>The national minimo is conglobated (minimo base + contingenza + EDR, footnote p. 34 citing the Verbale 4.6.2008), matching the file's base_salary; territorial contracts may set higher stipendi contrattuali, and the minimo di stipendio integrativo is outside this table.<br>The ruleset names this source, published by FLAI-CGIL, a signatory: source_type contracting_party. |
| 2026-11-01 | claude-opus-5-5 (ai) | The notice clause (Art. 51 - Preavviso di risoluzione del rapporto, p. 47-48). | corrected | Notice bands by level, category and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | tranche_2025_01_missing: Art. 31 applies 5% (01/04/2024) and 1.9% (01/01/2025) to territorial contractual salaries, not a second national table. Tab. 1 has a single national minimum table dated 01/07/2024; all seven amounts match levels[*].base_salary, whose periods remain in force in 2025. The engine re |
| 2026-11-08 | gpt-6-sol (ai) | Allegato F (accordo 19 giugno 2018) of the CCNL 18 June 2024, pp. 85-88. Final encoding (dual_apprenticeship JSON) checked against the PDFs by a separate model session (.private flv2). | flagged | The third level (70% above 12 months, 80% up to 12) matches.<br>The first level follows 'l'anno scolastico/formativo di effettiva frequenza' (All. F p. 86) through the correspondence table of pp. 86-87, not the year of the contract the data keys it by: recorded as dual_apprenticeship_school_year.<br>Ambiguous in the text, kept as read: the base of the 10% training share ('di quella che gli sarebbe dovuta'). |
| 2026-11-15 | claude-opus-5-5 (ai) | Sick pay of art. 39 against the research of a separate model session; quote checked on the source. | corrected | Replaced 100% for 180 days of one episode with the 3+3, 5+5, 6+6 months of art. 39 summed over 12 months. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base, bands[0:night], bands[1:holiday], bands[3:night_holiday], none.shift_work.<br>Left out: bands[2:sunday]: quote quote_not_in_file; none.rest_day: skipped. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256, read from the OCR of the page where the PDF is scanned. | corrected | Applied: work_rules.parental_hourly. |
| 2026-11-16 | claude-opus-5-5 (ai) | Number of monthly pays: the article on the additional months located in the cited file by sha256. | corrected | Sourced: 14 monthly pays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Trasferta (art. 38), Agrifondo (art. 43), the contributo di assistenza contrattuale funding EBAN (artt. 7, 67) and the first-level apprenticeship table (All. F) against the signed text; quotes checked on the text layer of each page and on the page images of the table. | corrected | Art. 38 pays 15 EUR a day of trasferta outside the comune, 25 EUR abroad: work_rules.travel_allowance, none within the comune.<br>Art. 43: Agrifondo 1.2% employer and 1.2% worker of the retribuzione imponibile, read on the TFR base the Agrifondo scheda states; the 10 EUR contributo aggiuntivo runs to 31/12/2027 on 14 payments, part time in proportion (ENPAIA-Agrifondo circular). A partial month has no rule: contractual_fund_partial.<br>Artt. 7 and 67: EBAN is funded by a share of the contributo di assistenza contrattuale, 1.72 EUR a month for 12 months, half each (ENPAIA manual, October 2025).<br>All. F point 4: the first level is paid by course and school year, five tracks replace the one keyed by year of the contract.<br>Art. 35 makes the extra months 'frazionabili in dodicesimi' with no rule for a fraction of a month: parameters.accrual_rule stays unsourced. |
| 2026-11-28 | claude-opus-5-5 (ai) | The FIA health fund and the Agrifondo additional contribution of a month in part. | corrected | Art. 42 (FLAI copy, PDF p. 36): FIA employer 520 / worker 100 euro a year from 2025 (470 / 100 until 2024): modelled as a health fund; the written waiver stays the open limitation.<br>Nota a verbale art. 43: the 10 euro Agrifondo additional contribution of a month in part is not ruled (separate agreement of 16 March 2022 not found): declared an unsourced residual. |
| 2026-11-29 | claude-opus-5-5 (ai) | Art. 42 (p. 36) of the CCNL of 18 June 2024, FLAI text layer. | corrected | Art. 42: every quadro and impiegato is enrolled unless waiving in writing; modelled with opt_in_from and fund_opt_ins.<br>Art. 42: the yearly contribution is paid in two equal instalments by 10 January and 30 June, the worker share withheld each half-year; charged in January and June instead of twelfths. |
| 2026-11-29 | claude-opus-5-5 (ai) | FIA regulation in force from 1 January 2025, arts. 6, 11 and 15, text layer. | corrected | Arts. 6 and 15: an enrolment after 10 January owes the twelfths of the months left, the month of enrolment excluded, in one payment; art. 11: on a dismissal the employer owes the whole year. Modelled with enrolment_twelfths.<br>Art. 11: on a resignation the employer owes the period served; no rule on a month in part or a refund: declared residual. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: accrual_fraction_silent. | corrected | A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule). |
| 2026-12-05 | claude-opus-5-5 (ai) | Readings the texts leave open, settled by the maintainer decisions of 2026-12-05: contractual_fund_partial, health_fund_partial_year. | corrected | A month employed in part owes the whole monthly contributo aggiuntivo, a fixed monthly amount (maintainer decision of 2026-12-05).<br>The instalments charged as they fall already cover the months served: nothing is recovered on a resignation, a mutual agreement or a death (maintainer decision of 2026-12-05). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The note named the engine limitation dual_apprenticeship_contributions, resolved: it now states the INPS contributions the engine applies to first- and third-level apprentices (INPS circ. 108/2018 par. 3.4). |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 39 A) of the CCNL of 18 June 2024 (PDF pp. 39-40): the seniority of the third band. | corrected | Corrected: 'da 5 a 10 anni' and 'oltre i 10 anni': 121 to 120 months; the band from 5 years was already at 60.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 51 (PDF p. 48, page image): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva). | corrected | The provenance read the indemnity as without the rateo of the extra months, while the run pays it (14 payments over 12). The amount is right and stays; the text now says why. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime: artt. 19, 20 and 21, PDF p. 26 and 27 (page images). | corrected | Overtime on a holiday was 50%, the rate of the ordinary holiday work: art. 20 d) has 60%.<br>Overtime on a Sunday took the weekday or the night rate: art. 21 gives it the 60% and the 65% of the holiday.<br>30%, 50% and 65% match the text.<br>Not modelled: the Banca delle ore, by option of the worker, with the premiums paid at once. |
| 2026-12-27 | gpt-6-sol (ai) | National minimum, seniority increments, contractual divisors and payment deadlines, arts. 18 and 31-36, PDF pp. 24, 34-37. Checked at 2026-12-27T10:50:48+01:00. | flagged | Seven national minima and the 24-month fixed increments agree with tables 1 and art. 34; 169 hours and 26 days are printed in art. 31. Art. 35 specifies 15 December and 10 August, previously missing. The accrual year of the fourteenth is not expressly specified. |
| 2026-12-27 | gpt-6-sol (ai) | Checked at 2026-12-27T10:52:24+01:00. Arts. 19-25, pp. 26-31: hours, bank, leave and national holidays. | corrected | The signed text pays only the overtime premium immediately when an hour is banked; 30 working days of holiday leave yearly; 4 November is working, but its celebration on the first Sunday of November pays one daily quota. The closed list does not include 4 October. |
| 2026-12-27 | gpt-6-sol (ai) | Checked at 2026-12-27T10:54:02+01:00. Art. 12 p. 18; arts. 39-43 pp. 39-43; arts. 46-56 pp. 45-51. | corrected | First employment under art. 12 has 70/80/90 percent in three five-month periods, previously absent. Notice is calendar months starting at half or end of month and its indemnity contributes to TFR. Sickness pays whole then half wages over rolling twelve months. |
| 2026-12-27 | gpt-6-sol (ai) | Checked at 2026-12-27T10:59:12+01:00. Art. 40 lett. c, PDF p. 41: mandatory maternity top-up. | corrected | Compulsory maternity is integrated to 100% of normal pay for the whole compulsory absence, not optional parental leave; previously missing. |
| 2026-12-27 | gpt-6-sol (ai) | Twelve census clauses compared directly with signed text at 2026-12-27T11:04:06+01:00. | confirmed | Exact Italian quotations and page numbers for twelve rows are in the census. Job placement and territorial starting pay are caller inputs; paid leave and scheduled hours do not add wages to monthly salary. |
| 2026-12-27 | gpt-6-sol (ai) | Q function allowance compared against signed Art. 18(b), PDF p. 24 at 2026-12-27T11:08:28+01:00. | confirmed | 100 EUR monthly for fourteen payments; national Q minimum is 1788.38, so an entire regular month and an accrued extra month each total 1888.38. |
| 2026-12-27 | gpt-6-sol (ai) | Holiday night premium checked against the signed Art. 20(e), PDF p. 27 at 2026-12-27T11:09:51+01:00. | confirmed | Holiday work at night pays the 65% premium, not an additive combination of the separate night and holiday rates. |
| 2026-12-27 | gpt-6-sol (ai) | Part-time supplementary and elastic hours checked against signed Art. 11, PDF pp. 16-17 at 2026-12-27T11:11:12+01:00. | confirmed | Supplementary and elastic hours pay 15%; supplementary hours above a quarter of the agreed annual reduced hours pay 35% instead. A territorial flat substitute has no national amount. |
| 2026-12-27 | gpt-6-sol (ai) | Yearly hours limits checked against signed Art. 11, PDF pp. 16-17 and Art. 20, p. 26 at 2026-12-27T11:13:17+01:00. | confirmed | Annual supplementary and elastic shares are 25% of agreed reduced hours; overtime is limited to 300 hours per year. Exceeding an hours limit does not forfeit payment. |
| 2026-12-27 | gpt-6-sol (ai) | Allegato E pp. 72-74 professional and seasonal apprenticeship; Allegato F pp. 86-88 first-level rates; Arts. 11 and 22 monthly and holiday work. | corrected | Annex E has 12-month periods for level 4, with pay two levels below, then one, then the destination; level 5 has only two 12-month periods. Seasonal apprentice pay must not fall below level 4.<br>Annex F qualification year 3 uses 55% and diploma year 5 70%, with company training paid 10% of the work rate.<br>Art. 11 halves level 6 monthly pay at 19.5/39 hours; Art. 22 pays worked weekday holidays at the holiday-work rate in addition to the monthly salary.<br>Art. 17 higher duties cannot be safely configured with the current HigherDutiesPay model: it requires a split_passage rule that the signed text does not state. |
| 2026-12-27 | gpt-6-sol (ai) | Art. 54 PDF p. 50 and Art. 67 PDF p. 55 against signed text; payroll scenarios for the statutory TFR and recorded bilateral contribution. | flagged | Art. 54 refers post-June-1982 TFR to L. 297/1982; level 6 ordinary month accrues 84.08 EUR, using the statutory 13.5 divisor and 0.5% IVS offset.<br>Art. 67 requires an annual contribution and delegates its amount to a separate agreement. The current 0.86 EUR per side monthly is supported by a recorded quote of an external ENPAIA manual, not independently re-read in this continuation; scenario confirms the engine pays it, not the manual itself. |
| 2026-12-27 | gpt-6-sol (ai) | Art. 36 p. 37 cashier ordinary pay checked against signed text at 2026-12-27T11:30:53+01:00. | flagged | Cash handling on an ongoing basis pays 45 EUR monthly in twelve whole instalments, outside remuneration. Absence exceeding a month is an exception not represented by this fixed allowance. |
| 2026-12-27 | gpt-6-sol (ai) | ENPAIA contribution rates and age limit in section 11, printed p. 8 and section 12, printed p. 9 of the October 2025 manual. | confirmed | Compared fund rates: TFR 6% employer; FP 2.5% employer and 1.5% worker before 65; injury 0.5% each at all ages; employer surcharge 4% on the contributions; FP stops on the birthday. |
| 2026-12-27 | claude-opus-5-6 (ai) | Art. 34 for the apprentices, and the note on the apprenticeship tracks, false since they are modelled. | corrected | The increments of the apprentices had no rule: whole, like the other workers.<br>A note said the agreement has no apprentice percentages: Allegato F has them and the file computes them. |
| 2026-12-27 | gpt-6-sol (ai) | Second reading of signed arts. 9, 20-22, 31 and 40, PDF pp. 15, 27-28, 34, 41. | corrected | Sunday compensatory rest pays only the premium; art. 31 excludes cashier and function allowances but includes territorial stipendio; probation exits pay through month end; art. 40 sets the ENPAIA contractual floor, not the INPS minimum. |
| 2026-12-27 | claude-opus-5-6 (ai) | The table of 1 August 2021 of the CCNL of 7 July 2021 (p. 18), for the increment the 5% tax falls on; art. 46 of the CCNL of 2024 (p. 45); notes the second reading asked to complete. | corrected | The seven minimi of 2021 are read on the page: the renewal of 2024 raised each by ten per cent, 110.66 at level 6 and 121.45 at level 4. The recall to arms had no rule and posted nothing. |
| 2026-12-27 | claude-sonnet-5-6 (ai) | Second reading of the values written by the other model, each statement from scratch against the cleaned text of the CCNL and the ENPAIA manual; the parts corrected after it were read once more. The list is of the names of the statements, fixed before each reading. Entry written at 13:09. | corrected | No amount of a table is contradicted: the minimi, the increments, the sickness bands and the ENPAIA rates are on the pages.<br>Corrected after it: work on an ordinary Sunday with rest on another day pays 50% (65% at night), 28.81 for eight hours at level 6; the hourly base leaves out the function and the cashier's allowance (art. 31); the pay runs to the end of the month when the probation is ended (art. 9); the base of ENPAIA is the actual pay, never under the contractual one (art. 40). These were read once more.<br>Its last reading contradicted three notes (flat allowances of the territorial contracts, refunds and trips, the recall to arms), rewritten or turned into a rule since.<br>Left as declared readings: overtime at night 50% and not 80%, the ratei of the first three days of an injury, the quadri in the overtime bands. |
| 2026-12-27 | claude-opus-5-6 (ai) | Arts. 9, 23, 31, 48-50, 53 and 55 of the CCNL of 18 June 2024 (PDF pp. 15, 29, 34, 45-50): the clauses the census did not list. | corrected | The ferie left at the end of the employment were not paid by any rule: 2.5 days for a month of service, 117.04 at level 6.<br>The rule of the unpaid absences was not marked as verified, so that a day off without pay was refused: a 26th of the month, 46.82 at level 6. |
| 2026-12-27 | gpt-6-sol (ai) | Second reading of the values written by Claude, each statement from scratch against the cleaned text of the CCNL, p. 18 of the CCNL of 2021 and the ENPAIA manual. The list is of the names of the statements, fixed before each reading. Entry written at 13:27. | corrected | The seven minimi of 1 August 2021 and that of level 6 of 2024 match the signed pages.<br>It does not find on the pages the rates of INPS, FIA Sanitario and Agrifondo and the tax rules: they come from other sources, not given to it.<br>Disagreement on the recall to arms: the three months of art. 46 are an obligation of the employer, not said to be set against the indemnity of L. 653/1940. Kept as declared: not added, up to 1217.23 once at level 6.<br>Disagreement on the overtime at night: art. 20 names 50% and 65% for night work, not for overtime at night. Kept as declared, the other reading being 80%.<br>Disagreement on the injury: the indemnity of the first three days holds the share of the extra months, 7.80 a day at level 6. Kept as declared: the extra months are paid whole at their date.<br>Exactly ten years of service are in the band 'da 5 a 10 anni' of the sickness, where the file opens the next one at 120 months: one day of difference.<br>The ferie left at the end, the fine of four hours, the day without pay at a 26th and the whole month of the probation are on the pages; that a fraction above fifteen days is a month of ferie is ours, declared. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1Q` | Livello 1Q — Quadri (dirigenti intermedi con autonomia gestionale) | € 1,788.38 | 2024-07-01 |
| `1` | Livello 1 — Funzionari e tecnici direttivi con responsabilita di settore | € 1,686.76 | 2024-07-01 |
| `2` | Livello 2 — Tecnici specializzati, impiegati di concetto superiore | € 1,541.41 | 2024-07-01 |
| `3` | Livello 3 — Tecnici e impiegati con funzioni di concetto di grado superiore | € 1,417.89 | 2024-07-01 |
| `4` | Livello 4 — Impiegati con mansioni di concetto o amministrative qualificate | € 1,335.93 | 2024-07-01 |
| `5` | Livello 5 — Impiegati d'ordine con compiti esecutivi | € 1,278.60 | 2024-07-01 |
| `6` | Livello 6 — Impiegati d'ordine di prima nomina, manovalanza di fatica | € 1,217.23 | 2024-07-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 12 increments

| Level | Increment (monthly) |
|---|---:|
| `1Q` | € 33.05 |
| `1` | € 33.05 |
| `2` | € 29.44 |
| `3` | € 26.86 |
| `4` | € 24.79 |
| `5` | € 23.76 |
| `6` | € 22.21 |

## Apprenticeship

**seasonal_third** (type: `under_classification`)  
Destination levels: `3`

**seasonal_upper** (type: `under_classification`)  
Destination levels: `1Q`, `1`, `2`

**seasonal_fourth** (type: `under_classification`)  
Destination levels: `4`

**professional_36** (type: `under_classification`)  
Destination levels: `1Q`, `1`, `2`, `3`, `4`

**professional_24** (type: `under_classification`)  
Destination levels: `5`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "impiegati-tecnici-agricoli/eban_agrifondo_missing · bilateral_funds · impact yes · resolved"
    BILATERAL AND PENSION FUNDS. Agrifondo (art. 43): employer 1.2% and worker 1.2% of a worker enrolled voluntarily (employer_funds AGRIFONDO), and the contributo contrattuale aggiuntivo of 10 EUR a month for every quadro and impiegato until 31/12/2027 (contractual_fund_contribution). EBAN: art. 7 funds the committee for these workers from a share of the contributo di assistenza contrattuale of art. 67, whose measure a separate agreement sets; ENPAIA collects it at 1.72 EUR a month for 12 months, half each (health_funds cac).

    **Applies when:** `bilateral_funds` applies.

    **Remediation:** Resolved: art. 7, 43 and 67 of the CCNL, the ENPAIA manual of October 2025 and the ENPAIA-Agrifondo circular of 15 June 2022 read on 2026-11-28.

!!! note "impiegati-tecnici-agricoli/dual_apprenticeship_school_year · base_salary · impact yes · resolved"
    FIRST-LEVEL PERIOD (All. F, pp. 86-87): 'la retribuzione, in ragione del titolo da conseguire e dell'anno scolastico/formativo di effettiva frequenza, è stabilita in percentuale'. The tracks qualifica, diploma, attivato_primo_anno, corso_integrativo and diploma_o_certificato_annuale follow the rows of the table by course and school year (Apprentice.track and Apprentice.school_year).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: the first-level tracks are keyed by the course and the school year attended (Apprentice.school_year), read on 2026-11-28.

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

!!! note "mid_month_level_change · base_salary · impact unknown · resolved"
    A promotion on a day other than the first of a month splits the monthly pay of the run between the level before and the new level by the payable days of the CCNL daily quota on each side of the promotion, component by component, as a month of hire or termination; the hourly quotas of the month read the same split chain. No source sets the split (art. 2103 c.c. gives the higher pay from the assignment): by the maintainer's decision of 2026-11-15 the partial-month rule of the CCNL applies.

    **Applies when:** `base_salary` applies; the run takes the engine code path.

    **Remediation:** Resolved by the decision of 2026-11-15: the month is split by the partial-month rule of the CCNL.

!!! note "arrears_unused_deductions · contract_renewal_arrears · impact yes · resolved"
    The engine computes the rate of the separate taxation of arrears from PriorYearTaxFacts.net_income_biennio (art. 21 cc. 1, 3 TUIR) and reduces the tax by ArrearsEvent.unused_deductions, the deductions of artt. 12 and 13 cc. 1-2 the worker did not use in the years the arrears refer to (art. 21 c. 4). An arrears event that does not state them, among which the una tantum the engine pays itself, is taxed without the reduction, so the tax may be overstated.

    **Applies when:** `contract_renewal_arrears` applies; the run takes the engine code path.

    **Remediation:** Resolved: art. 21 c. 4 TUIR (Normattiva, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1986-12-22;917~art21!vig=, sha256 aafc3e5d5cd7254c7eb52e74051e86f1243b3a7b3cbadcd951daf7bc5e113fc6): 'Gli aventi diritto agli arretrati devono dichiarare al soggetto che li corrisponde l'ammontare delle detrazioni fruite per ciascuno degli anni cui si riferiscono'. The deductions are a fact the worker declares: ArrearsEvent.unused_deductions, and PriorYearTaxFacts.arrears_unused_deductions for the una tantum the engine pays as arrears; unstated, the run carries the missing-fact issue arrears_unused_deductions_unknown. Read on 2026-11-14.

!!! note "dual_apprenticeship_contributions · inps_employer · impact unknown · resolved"
    A first- or third-level apprentice (D.Lgs. 81/2015 artt. 43 and 45) is paid by the CCNL dual_apprenticeship tracks. The INPS contributions of a third-level apprentice are those of the professionalising one (L. 296/2006 art. 1 c. 773); a first-level one pays the employer 5% (D.Lgs. 150/2015 art. 32 c. 1 lett. b, made structural by L. 205/2017 art. 1 c. 110), the 1.5% and 3% of a firm with up to nine employees staying in the first two years, with no NASpI, no 0.30% (lett. c) and no dismissal contribution (lett. a): INPS circ. 108/2018 par. 3.4 (HTML sha256 6704846f...).

    **Applies when:** `inps_employer` applies; the run takes the engine code path; contract type in apprentice.

    **Remediation:** Resolved: the first-level rates of INPS circ. 108/2018 par. 3.4 (first_level_employer_rate) and no dismissal contribution; the hours of the final settlement are dual_final_settlement_hours (review of 2026-11-16).

!!! note "dual_final_settlement_hours · base_salary · impact unknown · resolved"
    A final-settlement run of a first- or third-level apprentice pays its month at Apprentice.hours and the ratei of the extra months at Apprentice.ratei_hours, the hours of the period they accrued over; a run liquidating ratei without them raises a missing-fact error.

    **Applies when:** `base_salary` applies; the run takes the engine code path; contract type in apprentice; run kind in termination.

    **Remediation:** Resolved: the ratei of the final settlement are weighed by Apprentice.ratei_hours.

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
| CNEL code A021, agreement date 18/06/2024, effective 01/07/2024. Contract covers impiegati, tecnici and quadri in agricultural sector. Expiry 31/12/2027. | altro | 2024-06-18 | [↗](https://www.contratticcnl.it/ccnl/a021/) |
| Salary levels: 1Q=1888.38 (base 1788.38 + IND_FUN 100.00), 1=1686.76, 2=1541.41, 3=1417.89, 4=1335.93, 5=1278.60, 6=1217.23. Hourly divisor 169. Daily divisor 26. Additional months 14 (tredicesima + quattordicesima). Seniority: biennale (24 months), 12 scatti, per-level amounts confirmed. Level 1Q listed as 1888.38 'with function allowance'; confirmed base 1788.38 + IND_FUN 100.00. | tabella_retributiva | 2024-06-18 | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=3) |

??? note "Coverage notes"
    SALARY MODEL: the national Table 1 supplies one conglobated minimum by level, not the complete territorial stipendio contrattuale. Art. 31 expressly lists minimo, contingenza, EDR and territorial integrative minimum as separate components; the caller must supply missing territorial components for the relevant province. Example: EUR 1217.23 at level 6 without a stated territorial component versus EUR 1317.23 when the caller states EUR 100.00. Level 1Q additionally carries the art. 18 function allowance EUR 100.00 for fourteen months.
    
    NATIONAL MINIMA: Art. 31, PDF pp. 34-35 has one table from 1 July 2024. The increase of 1 January 2025 applies to territorial wages, not the national minima; territorial renewal timing varies (up to 1 January 2027).
    
    CNEL CODE: A021; signed CCNL of 18 June 2024.
    
    LEVELS: 7 levels (1Q, 1, 2, 3, 4, 5, 6). Level 1Q = Quadri (managerial cadre). Levels 1-6 = Impiegati/Tecnici from senior professional to entry-level clerk.
    
    HOURLY DIVISOR: Art. 31, PDF p. 34: monthly pay divided by 169 for the contractual hourly quota; daily pay is divided by 26.
    
    ADDITIONAL MONTHS: Art. 35, PDF p. 37: 13th by 15 December, 14th by 10 August, using December and August pay respectively.
    
    SENIORITY: biennale (cadence 24 months), maximum 12 scatti. Per-level EUR amounts: 1Q and 1 = 33.05, 2 = 29.44, 3 = 26.86, 4 = 24.79, 5 = 23.76, 6 = 22.21. Levels 1Q and 1 share the same scatto amount.
    
    TAX SECTOR: AGRICOLTURA. INPS rates follow Gestione Previdenziale Speciale Agricola (impiegati OTI). Reuses 2026-agricoltura.json.
    
    INCREMENTS OF APPRENTICES (art. 34, PDF p. 36): 'L'impiegato, per l'anzianità di servizio prestato presso la stessa azienda, ha diritto, per ogni biennio di anzianità, ad un aumento retributivo in cifra fissa'. The text names no exception for apprentices. DECLARED READING: an apprentice has the whole increment of the level of classification, 22.21 a month at level 6 after two years.
    
    INDENNITA DI FUNZIONE: art. 18(b), PDF p. 24 (https://www.flai.it/wp-content/uploads/2018/11/CCNL-quadri-e-impiegati-agricoli-2024-2027.pdf, sha256 94fba8a7cda3856266ed91ab8eec45264803a5396179772d67fbc995b7f7f076): "una indennità mensile pari a 100 euro, da corrispondersi per 14 mensilità". Level 1Q receives EUR 100.00/month in IND_FUN, outside the art. 31 hourly base.
    
    INPS CONTRIBUTION BASE: operai agricoli use their separate regime, not the impiegati base. For impiegati the 2026 statutory daily minimum is EUR 67.84 (contribution/2026/agricoltura.json): 26 days give EUR 1763.84, greater than the national level 6 EUR 1217.23. The engine charges employee INPS EUR 155.94 and employer INPS EUR 452.11 on that minimum in a whole month, not on EUR 1217.23. ENPAIA contributions are separate from INPS. Art. 40, PDF p. 41: "I contributi sono calcolati dall’Ente in base alla retribuzione lorda anzidetta e, comunque, in base ad una retribuzione non inferiore a quella minima contrattuale". ENPAIA uses actual pay, at least the contractual minimum (EUR 1217.23 for level 6), not the INPS minimum of EUR 1763.84.
    
    APPRENTICE INPS RATES (contribution/2026/agricoltura.json): employer 10% plus NASpI 1.61% (INPS circ. 108/2018 par. 3.2, applied to the agricultural contribution by circ. 116/2013 par. 1) plus CISOA 1.50% (circ. 1/2023; 'CIS operai agricoli 1,5000' of circ. 43/2026 allegato 1) = 13.11% (4.61% and 6.11% in the first two years up to nine employees); worker 5.84%.
    
    FIRST- AND THIRD-LEVEL APPRENTICES (Allegato F): modelled in dual_apprenticeship (first level 45/55/60/70% by year at the conventional level, third level 70% or 80% by length; training at the employer 10% of the work pay, school hours unpaid). The INPS contributions of these apprentices are those of D.Lgs. 81/2015 artt. 43 and 45: a third-level apprentice pays those of the professionalising one, a first-level one the employer rate of INPS circ. 108/2018 par. 3.4 (5%, or the 1.5% and 3% of a firm with up to nine employees in the first two years), without NASpI, the 0.30% and the dismissal contribution.
    
    SICKNESS (Art. 39 A, CCNL 18 giugno 2024, PDF pp. 39-40, https://www.flai.it/wp-content/uploads/2018/11/CCNL-quadri-e-impiegati-agricoli-2024-2027.pdf, sha256 94fba8a7cda3856266ed91ab8eec45264803a5396179772d67fbc995b7f7f076): comporto of 12 months; full pay for 3/5/6 months and half pay for 3/5/6 months by seniority (under 5 years, 5 to 10, over 10), the sick periods summed over 12 months. Modelled as sickness_rules.cumulation over a 1-year window, months of 30 days; how the comporto itself sums the episodes is not stated, and 365 days within one year end it only after a whole year of sickness. The day_until bounds 181/301/361 are exclusive: the last half-pay days are 180/300/360; no extra day is paid.
    
    Art. 22: four former festivities normally grant rest, EUR 0.00 extra; to take EUR 1/26 instead, the caller states a HolidayWorkEvent for the date with supplement_amount=0. Ascension and Corpus Domini are movable.
    
    Art. 39 B declared reading: ENPAIA advance is posted in the existing INAIL-labelled work injury line (e.g. EUR 43.70 for one day at level 6); it is treated as an insurer indemnity outside employer INPS but inside ordinary IRPEF (EUR 43.70 of taxable indemnity, about EUR 10.05 at 23% before credits); this tax treatment is uncertain for ENPAIA. The worker must refund the advance after ENPAIA pays: the refund is not automatically posted (EUR 43.70 for that day). The first three days are treated as the injury day plus two waiting days; ratei on waiting days are not separately paid (EUR 7.80 per day at level 6). The injury-day ratei also do not enter the normal day wage (EUR 7.80). This must be reconciled with ENPAIA tax and settlement evidence.
    
    Art. 17 higher duties become definitive after two continuous months, EXCEPT temporary quadri duties: Art. 18(c) requires three months. The caller changes the level after the applicable threshold. The cash difference for ten level 5 days at level 6 in March 2026 is EUR 23.61 (rounded segments). Art. 54: ENPAIA, not the employer or an INPS treasury fund, holds and pays the TFR (EUR 81.35 accrual in the example month). The internal TFR ledger does not direct the remittance.
    
    Art. 56 has no numeric maximum for cumulative war credit. The conventional_seniority_max_months value 1200 (100 years) is a technical ceiling, not a contractual limit: additional service beyond it does not change the highest notice band (EUR 0.00 difference), but the caller checks unusually large credits manually.
    
    ENPAIA Manuale contributi, October 2025, section 11 Aliquote, printed p. 8 (PDF p. 10), https://www.enpaia.it/wp-content/uploads/2025/11/Manuale-Contributi-per-aziende-iscritti-consulenti-ottobre-2025.pdf, sha256 6954efa5ae4bab40aa77f43071555eb84e0adfb295534aa66beedf60c37390ea: "Impiegati e quadri 6% 4% 1% 11%"; "FP 2,5% 1,5%"; "INF. 0,5% 0,5%"; "Alla contribuzione complessiva va aggiunto il contributo addizionale del 4% sui contributi, a totale carico del datore di lavoro"; section 12: "dal giorno del compimento del 65mo anno d’età si interrompe l’accantonamento del fondo di previdenza". Art. 40, PDF p. 41: "I contributi sono calcolati dall’Ente in base alla retribuzione lorda anzidetta e, comunque, in base ad una retribuzione non inferiore a quella minima contrattuale"; actual level 6 pay EUR 1217.23, not INPS EUR 1763.84 minimum; suspended figurative income has no ENPAIA base. A birthday month splits the actual paid calendar span; without a supplied birth date the rate remains the under-65 rate. The ENPAIA TFR fund contribution replaces the TFR accrual in employer cost; the accrual remains informational. Section 25 excludes sending the TFR to a pension fund.
    
    Art. 19, PDF p. 26: the normal week can be 39 hours on average over up to twelve months and reach 44, within 85 hours a year, the longer weeks set off by shorter ones, without overtime. The caller states only true overtime (EUR 0 premium for five hours of a long week at level 6); hours not set off by the end of the period are overtime to state.
    
    Refunds are stated by the caller, EUR 0 without them. Art. 37, PDF pp. 37-38: the travel between home and the firm, a fifth of the price of petrol for each km, one return trip a day. Art. 38, p. 38: the documented costs of a trip, with 10% on board and lodging for the small ones; the daily 15.00 euro (25.00 abroad) of a trip out of the municipality is computed from a TravelEvent. Art. 48, p. 45: 15% on the costs of a relocation.
    
    Art. 20, PDF p. 27, and art. 11, p. 17: territorial agreements may substitute specific indemnities for overtime or part-time premiums; the caller states the replacement (EUR 0 without it).
    
    Art. 46, PDF p. 45: in the first three months of a military recall the family keeps the lodging and the goods in kind, or their value: the caller states it (EUR 0 if not supplied). The pay of the recall is computed (military_recall).
    
    Art. 20, PDF p. 27: DECLARED READING: night overtime 50% and night holiday overtime 65%, since no separate combined overtime rows are printed. At level 6, one hour is EUR 10.80 or EUR 11.88 including the hour (1217.23 / 169 x 1.50 or 1.65), versus EUR 12.96 or EUR 14.04 for summed 30+50 or 30+65.
    
    Art. 21, PDF p. 27: ordinary Sunday work with rest elsewhere in the week pays only a 50% premium (eight level 6 hours: EUR 28.81); night Sunday pays 65% (EUR 37.45).
    
    Art. 22, PDF p. 28: 4 November is observed on the first Sunday of November and grants one additional daily quota (level 6: EUR 46.82).
    
    Art. 31, PDF p. 34: the hourly base includes the caller-supplied territorial integrative minimum but excludes the function and cashier allowances. A caller-supplied individual superminimo is excluded by gross_incl_allowances; if it is instead classified as a non-individual allowance it enters the base. Clarify its contractual classification before calculation.
    
    Art. 9, PDF p. 15: a probation exit by either party pays the entire exit month plus accrued leave, extra months and TFR. Level 6 on 10 March receives EUR 1217.23 rather than EUR 374.53 (eight payable Monday-to-Saturday days / 26) for the salary month; the longest probation is six months. If the employer ends it, the worker is also owed the refund of the journey home, and of moving the furniture when the family had agreed to move: the caller states them (EUR 0 without them).
    
    The Agrifondo contributo contrattuale aggiuntivo (10 EUR a month) has no rule for a month employed in part: neither the nota a verbale of art. 43 nor the ENPAIA-Agrifondo circular of 15 June 2022 (which rules the 14 payments and the part time) says whether a month of hiring or termination owes it whole or in part. Such a month pays the full amount. A month employed in part owes the whole monthly contributo aggiuntivo, a fixed monthly amount (maintainer decision of 2026-12-05).
    
    FIA SANITARIO on an end in the year other than a dismissal: the FIA regulation 2025 (art. 11) has the employer pay 'solo per il periodo di servizio prestato' on a resignation, and nothing on a mutual agreement or a death; it says neither how a month served in part counts nor whether the instalments already charged (January, June), which always cover the months served, are recovered. The engine charges the instalments as they fall and recovers nothing. The instalments charged as they fall already cover the months served: nothing is recovered on a resignation, a mutual agreement or a death (maintainer decision of 2026-12-05).
    
    Fraction of a month of the extra-month ratei: Art. 35 of the CCNL of 18 June 2024 makes the 13th and 14th 'frazionabili in dodicesimi' for a year begun or ended in its course, without saying when a fraction of a month counts; so did art. 34 of 2021 and art. 31 of 2017 (footnote 9 concerns resident workers). The recorded reading (more than 15 days, not 15) counts a fraction as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).
    

## Raw data

The contract file this page is generated from: [`agreement/impiegati-tecnici-agricoli.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/impiegati-tecnici-agricoli.json).

## Usage example

```python
--8<-- "docs/examples/agreement/impiegati-tecnici-agricoli/example.py"
```
