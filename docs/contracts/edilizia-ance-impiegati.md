# CCNL Edilizia — Industria (ANCE), impiegati e quadri

| | |
|---|---|
| **CNEL code** | `F012` |
| **Sector** | edilizia |
| **Family** | `edilizia` |
| **Tax sector** | `edilizia` |
| **Last renewal** | 2025-02-21 |
| **Workers (est.)** | — |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🔍 Reviewed |

[← Contracts index](index.md)

??? note "Signatories"
    - ANCE
    - Legacoop Costruzioni
    - Confcooperative Lavoro e Servizi
    - AGCI
    - Fillea-CGIL
    - Filca-Cisl
    - Feneal-Uil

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
| **Rule provenance** | 103 verified / 22 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🔍 Reviewed | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-02-21 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-03-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-13 | claude-opus-5-5 (ai) | Every payable rule of the impiegati and quadri read in the ANCE minimi table of the CCNL of 21 February 2025, the CCNL of 19 April 2010 (FILLEA text), the Art. 92 apprenticeship text of 2019 and the ANCE provincial tables, for the production tier; new file split from edilizia-ance. | corrected | 47 records verified, 19 derived (contingenza, EDR, contractual fund, absence quota, seniority of levels 1-2, payment day of the premio annuo).<br>Split by category (Art. 77): the operai of levels 1-4 in edilizia-ance, the impiegati and quadri of levels 1-7 in edilizia-ance-impiegati.<br>base_salary is now the national minimo of the ANCE table; the ex contingenza and the EDR 10.33 are fixed allowances (derived, ANCE provincial tables), the EDR outside the TFR base. The previous consolidated values (minimo + contingenza + EDR) matched.<br>Aggregator sources (idealista, leggeinchiaro, businessonline, kitech) removed.<br>Absence quota: by_hourly 8 hours (1/173 of Art. 44 and Allegato A), not by_26, which no clause supports.<br>contractual_fund_uncovered closed: every operaio level has an hourly Prevedi amount and every impiegato or quadro level a monthly one.<br>No renewal changing the national minimi after the verbale of 21 February 2025 through October 2026.<br>Fourteen monthly payments: tredicesima (Art. 63, 20 December) and premio annuo (Art. 64, 30 June, stored 28 June).<br>Night overtime 47% (Art. 54), not the 40% of the operai.<br>Seniority 8.20 for levels 1-2 (printed 'Imp. 4ª 8,2'), not 8.22: derived.<br>Quadri indennità di funzione EUR 140 (Art. 76) added.<br>Sickness: 100% for 180 days without INPS (Art. 66 band up to two years); the longer bands declared. |
| 2026-10-13 | claude-opus-5-5 (ai) | Scope of the declared limitations. | corrected | edilizia_impiegati_sickness (the art. 66 treatment beyond two years of service) is recorded on every sickness run of a worker with 24 months of seniority or more, or of unknown seniority. |
| 2026-10-17 | claude-opus-5-5 (ai) | A year and a termination of an impiegato of the 3rd level against a hand oracle, and the 23 derived rules of the file. | corrected | Engine corrected: at a termination the June pay settles the ratei of the tredicesima; the Prevedi contributo contrattuale, 'applicato anche per 13° e 14° mensilità', was not charged on them (6,50 EUR and its 10% solidarity contribution short), while an extra-month run of the same ratei charges it. The settled ratei now owe it (tests/mutation/ccnl_engine/pension_fund/services/test_prevedi.py::test_a_termination_owes_the_ratei_it_settles).<br>Engine corrected: the ratei settled at a termination entered the TFR base whole, the EDR included, while the EDR stays out of the TFR base in the monthly pay and in an extra-month run (0,38 EUR of TFR too much here). The settled ratei now leave out the allowances outside the TFR base.<br>Hand oracle (tests/knowledge/ccnl_engine/period/sector, scenarios edilizia-impiegati-year and edilizia-impiegati-june): an impiegato of the 3rd level hired on 1 January 2026 by an employer with 30 employees, across the tranche of March 2026; after the two corrections every payment and the year (gross, contributions, tax, net, TFR, employer cost) match the engine to the cent. The CCNL now covers every total of the definition of done.<br>The 23 derived rules stay derived: the contingenza and EDR of each level (14) are read from the ANCE provincial tables, not tabulated in the CCNL; the Prevedi amounts are rebuilt from two verbali and the fund scheda; two scatti differ between the table (8,2) and the secondary tables (8,22); the payment day of the quattordicesima and the absence divisor are stated transformations. No signatory text states them directly. |
| 2026-11-02 | claude-opus-5-5 (ai) | The premiums on ordinary hours of Art. 54 (PDF p. 71) and their base of Art. 44 (pp. 66-67). | corrected | Art. 54: supplement_bands ANCE_IMP_* (night 34%, night in periodic shifts 10%, festivo 45%); festivo notturno 50% left as the narrowed limitation.<br>Art. 44 points 1-6, 8, 9 over 173: hourly_base_provenance verified, individual elements included (point 3).<br>A separate session without the reasoning of the extraction re-read art. 54 (p. 71) and art. 44 (pp. 66-67) on the PDF and confirmed the table (34%, 10%, 45%, festivo notturno 50%), the elements 1-6, 8, 9 and the divisor 173; it found the EDR named in neither article: its place in point 9 stays a reading. |
| 2026-11-02 | claude-opus-5-5 (ai) | Art. 54 (PDF p. 71). | corrected | Art. 54 (p. 71): 'lavoro festivo notturno escluso quello compreso in turni periodici' 50%, confirmed by a separate session without the reasoning of the extraction; no other row covers ordinary night holiday work, and none gives the rate of the periodic shifts it excludes (kept as the ordinary_hours_premiums limitation). |
| 2026-11-08 | gpt-6-sol (ai) | Art. 92 in the ANCE text of 4 April 2019 (pp. 4-8), applied to contracts from 1 April 2019. Final encoding (dual_apprenticeship JSON) checked against the PDFs by a separate model session (.private flv2). | flagged | Semesters, conventional levels 2 and 1 and the third-level table match. The base also names the premio di produzione and the elemento variabile, which the bundle does not hold (limitations provincial_production_premium and provincial_evr).<br>A failed-title prorogation keeps the pay of the previous year (p. 6): recorded as dual_apprenticeship_prorogation.<br>Ambiguous in the text, kept as read: the base of the 10% training share ('di quella che gli sarebbe dovuta'). |
| 2026-11-08 | gpt-6-sol (ai) | Art. 66 of the CCNL edilizia industria 2010 (PDF p. 78). A separate model session rejected a first encoding (pay counted over the 30-month window); the merged per-illness encoding was checked again by a separate session (.private flv2), which confirmed the bands and kept the three extra months of several illnesses as unmodelled. | flagged | Replaced the six-month rule with the seniority bands of one illness and the 30-month comporto of art. 66.<br>The separate session read the 30-month periods as job retention only: the pay of the three extra months of several illnesses is left as a limitation. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 43 (PDF p. 66) and art. 61 (PDF p. 75) of the CCNL 19 April 2010, the renewals of 2014, 2018, 2022 and 2025 for amendments, and the Sunday-holiday code of the engine, by a separate model session. | flagged | Confirmed: the quota of '11-04' at 1/25 is paid on the first Sunday of every November, a second quota when 1 November is that Sunday (art. 61 and art. 43); no renewal amends art. 43.<br>Flagged, kept under november_4_holiday: a worker not employed on the first Sunday of November gets no quota; the 'retribuzione stessa' is read as the monthly pay of the chain. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 65, 44, 63, 72 and 76 of the CCNL 19 April 2010 against the loyalty premium encoding, by a separate model session. | flagged | Confirmed: one month of the art. 44 elements 1-15 on the hire anniversary after 20 years of uninterrupted actual service, then every year; impiegati and quadri (art. 76, with the function allowance); in the TFR base (art. 72); out of the 13th (art. 63, item 18 of art. 44).<br>Flagged, kept in the limitation loyalty_premium: the run chain stands for the elements 1-15, the employment start for the qualifying service, the anniversary month for the date; the pro rata at a non-disciplinary dismissal is not paid. |
| 2026-11-09 | gpt-6-sol (ai) | Art. 92 (PDF pp. 4-6), extension of a first-level apprenticeship after a failed qualification, by a separate model session. | corrected | Confirmed: the employer may extend the contract up to one year; only when the title is not obtained does the pay stay at the previous contract year (p. 6).<br>Confirmed: the previous year is read by semester (85% at month 36, 90% at month 42 for the qualifica track).<br>Corrected: an extension starting before the end of the original contract of the track (p. 4) was accepted and could underpay; it is now rejected. |
| 2026-11-09 | gpt-6-sol (ai) | Art. 50 (PDF p. 70), cash-handling allowance, and arts. 44, 47, 52, 63-64, 76 for the remaining limitations, by a separate model session. | confirmed | Confirmed: 8% of the monthly minimum and the ex-contingenza for an impiegato who normally handles money with liability for errors; no allowance without the attested role.<br>Confirmed: the allowance enters the thirteenth and the annual premium (art. 44 item 12, arts. 63-64).<br>Flagged: 1 February 2025 is the first salary tranche in the data, not the clause start; earlier eligibility is not encoded.<br>Confirmed: the art. 47, art. 52, art. 76 and provincial premium limitations stay open. |
| 2026-11-09 | gpt-6-sol (ai) | Art. 54 (PDF p. 71), night-holiday work in periodic shifts against the 50% band, by a separate model session. | corrected | Confirmed: the 50% night-holiday band excludes the hours comprised in periodic shifts; ordinary holiday and other bands are unaffected.<br>Flagged and corrected: an excluded hour is now provisional, not final at zero, since no combined night-holiday periodic-shift rate is printed; the 10% night-shift band of the same page stays as encoded.<br>Confirmed: a missing in_periodic_shift fact blocks only the restricted band. |
| 2026-11-16 | claude-opus-5-5 (ai) | Apprentice pay (Art. 92, apprendistato professionalizzante, PDF p. 125): the elements the percentage applies to, read in the cited file by sha256. | corrected | apprenticeship_pct_relevant CASH_HANDLING = true: Art. 50: 8% dello stipendio minimo e dell’ex contingenza; il sottoinquadramento riduce lo stipendio minimo usato per calcolare l’indennità.<br>Clause: L’inquadramento e il trattamento economico dei lavoratori in apprendistato pro-
fessionalizzante è quello di un livello inferiore a quello della categoria per la quale
è finalizzato il relativo contratto. |
| 2026-11-28 | claude-opus-5-5 (ai) | Whether apprentices accrue seniority increments. | confirmed | The signed texts read are silent on the seniority of apprentices and the law sets no amount: apprentice_seniority declared an unsourced residual (SILENT criterion). |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority. | corrected | The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount). |
| 2026-12-05 | claude-opus-5-5 (ai) | The provincial elements of the CCNL read from the edilizia-industria tables of six Casse Edili (Milano, Roma, Torino, Napoli, Modena, Alessandria), each value checked on the cited page of the downloaded document, and the percentage base of Art. 24 in the CCNL of 19 April 2010. | corrected | The premio di produzione, EVR, mensa and trasporto of the impiegati are read from the provincial table of the work province.<br>The premio di produzione is paid on the extra months (Art. 63-64 compute them on elements 1-15 of Art. 44); the EVR is not (Art. 46). |
| 2026-12-06 | claude-opus-5-5 (ai) | The provincial elements of the CCNL read from the edilizia-industria tables of twelve more Casse Edili (Bologna, Bari with BAT, Palermo, Genova, Verona, Vicenza, Padova, Venezia, Brescia, Bergamo, Catania; Firenze not added), each value checked on the cited page of the downloaded document (sha256 checked). | corrected | The premio di produzione, EVR, mensa and trasporto of the impiegati are read from the provincial table of the work province.<br>Values the documents do not print, and amounts of provincial agreements expired with no later document, are missing gaps, never zero.<br>The yearly EVR paid on the hours or months of the year before (Verona, Vicenza and Padova in August, Venezia in April, Brescia in April and September) is not owed in the other months and a missing gap in the payment month. |
| 2026-12-06 | claude-opus-5-5 (ai) | The provincial elements of the CCNL read from the edilizia-industria tables of five more Casse Edili (Ancona, Cagliari with Sud Sardegna, Perugia, Salerno, and the C.E.I.V. for Treviso and Rovigo beside Padova), each value checked on the cited page of the downloaded document (sha256 checked; scanned pages read on the image). | corrected | The premio di produzione, EVR, mensa and trasporto of the impiegati are read from the provincial table of the work province.<br>Values the documents do not print, and amounts of provincial agreements expired with no later document, are missing gaps, never zero; an amount a later Cassa table still prints as in force is paid (Perugia, Salerno).<br>Salerno EVR from the signed verbali of 12 February 2025 and 9 February 2026, not from the Cassa tables, which print 55.240 for impiegati level 4 in 2025 and 85.350 for level 7 in 2026.<br>The C.E.I.V. impiegati tables of Treviso differ from those of Padova, so Treviso and Rovigo have their own tables; Rovigo has no impiegati table and no mensa (premio and mensa missing gaps), and its own rate column. |
| 2026-12-06 | claude-opus-5-5 (ai) | The provincial elements of the CCNL read from the edilizia-industria tables of six more Casse Edili (Varese, Como, Reggio Emilia, Parma, Lecce, Udine), each value checked on the cited page of the downloaded document (sha256 checked against a fresh download; scanned pages read on the image). | corrected | The premio di produzione, EVR and mensa of the impiegati are read from the provincial table of the work province.<br>Values the documents do not print, and amounts of provincial agreements expired with no later document, are missing gaps, never zero (Udine mensa; Reggio Emilia mensa from June to December 2026); the Varese contratto provinciale keeps its effects until renewed and is paid.<br>Reggio Emilia: the ITS and the premio are the composite column PP-ITS-ex EET; the EVR unitario of the provincial accordi is applied by level number as the worked examples of the circolari do, its eighth impiegati row and fifth operai row not applied; the mensa is 5.50 EUR from 1 June 2024, not the 5.00 EUR of 2023.<br>Lecce: the EVR follows the signed CIPL 6 dicembre 2024 art. 4 and the Confindustria tables (operai 0.17 to 0.24 an hour), not the Cassa table of 1 February 2025 (0.120 to 0.170).<br>Parma: the EVR 2025 paid in four rate from June to September 2026 is a missing gap in those months under the once-a-year rule; Udine: the June EVR (January to June summed) is a gap, July to December are paid. |
| 2026-12-07 | claude-opus-5-5 (ai) | The pay of the three extra months of several illnesses of the impiegati (Art. 66) against the 2010 text. | corrected | The days of several illnesses past the comporto of one illness were paid by the schedule of their illness: they are now paid in full for the first extra month and at 50% for the others, counted on the comporto of the window. Months of 30 days, as the bands. |
| 2026-12-07 | claude-opus-5-5 (ai) | The premio di fedeltà (Art. 65) and the 4 November (Art. 43) against the FILLEA text of 2010 (text layer). | corrected | The premio di fedeltà was not paid pro rata on a non-disciplinary dismissal: the whole months since the last award are now paid in twelfths.<br>The 1/25 of 4 November was paid only to a worker employed on the first Sunday of November: it is now paid with every November pay.<br>The indennità di funzione of the quadri was paid in full beside a superminimo: the individual superminimo now absorbs it up to 50%. |
| 2026-12-07 | claude-opus-5-5 (ai) | The trasferta (Art. 21, Art. 56) against the FILLEA text of 2010 (text layer). | corrected | The trasferta was left to the caller: the operai take 10% of the hourly elements for each hour worked away without an overnight stay, the impiegati 15% of the board and lodging. |
| 2026-12-07 | claude-opus-5-5 (ai) | The special allowances of the impiegati (Artt. 47, 50, 52; Art. 20 C) against the FILLEA text of 2010 (text layer). | corrected | The 25% of the directive staff (Art. 47), the tunnel allowance and the compressed-air caisson percentages (Art. 52) were not paid: now role allowances; the optional deduction of Art. 47 and the Art. 52 absorption of the caissons lower the superminimo the employer states, the tunnel allowance is absorbed by the absorbable individual elements. |
| 2026-12-07 | claude-opus-5-5 (ai) | The conditions of the provincial EVR, mensa and trasporto (Art. 38, Art. 48, Art. 55) against the FILLEA text of 2010 and the Bari agreement of 10 January 2024 (text layer), and the site meal exemption of TUIR art. 51 c. 2 lett. c. | corrected | The EVR, mensa and trasporto were paid in full with no word of their conditions: they now carry a non-blocking notice and take the share the employer states (EmployerProfile.territorial_shares).<br>The mensa of a site worker was taxed in full: up to 5.29 EUR a day at the site now leaves the IRPEF and INPS bases. |
| 2026-12-07 | claude-opus-5-5 (ai) | The part time of the impiegati (Art. 78) against the FILLEA text of 2010 (text layer). | corrected | The supplementary hours of the impiegati and the elastic and flexible clauses had no band: 20% on the Art. 44 elements, 20% and 10%. |
| 2026-12-07 | claude-opus-5-5 (ai) | The hourly base of the overtime and part-time premiums of the impiegati (Art. 54, Art. 78, Art. 44) against the FILLEA text of 2010 (text layer). | corrected | The hourly base took every allowance of the level: the Art. 47, 50 and 52 allowances, the quadri indennità di funzione and the provincial mensa, trasporto and EVR, which are not among the Art. 44 elements 1-6, 8 and 9, now stay out of it. |
| 2026-12-07 | claude-opus-5-5 (ai) | Sanedil of the impiegati (verbale 18 luglio 2018, scanned, p. 11 read on the image) and the INPS solidarity on it (Assimpredil ANCE minimali INPS 2026, p. 2, text layer). | corrected | Sanedil was not posted: 0.26% of minimo, contingenza, EDR and premio di produzione, on the extra months too, with the 10% INPS solidarity, paid by default with a notice. |
| 2026-12-08 | claude-opus-5-5 (ai) | The Contribuzione Fondo Prevedi 0.12% of the Como table of the Cassa Edile delle Province di Como e Lecco (tabelle dei contributi of 1 October 2025 and 1 January 2026, p. 1; adempimenti contributivi of the same dates, pp. 1-2, text layer, sha256 checked) against the 15% of L. 153/1969 art. 12 c. 6 and the solidarity of L. 166/1991 art. 9-bis. | corrected | The Cassa lists the funds that take the 15% and its formula leaves the 0.12% out (no asterisk on the line in either table): the element took 15% of the CCNL share; now territorial inps_base_share 0.<br>Read as an employer contribution to the Prevedi pension fund, the 10% solidarity of L. 166/1991 art. 9-bis c. 2 applies to it (solidarity_rate 0.10), maintainer decision of 2026-12-08; the Cassa does not name the purpose of the line.<br>The line is not the national contributo contrattuale Prevedi, which the adempimenti list apart: both stay, no double count. |
| 2026-12-08 | claude-opus-5-5 (ai) | The fund rates of every edilizia-industria provincial table against the 15% list or coefficient of its own Cassa Edile document already sourced (text layer, sha256 checked; the Bari, Milano and Roma web pages and the Vicenza archives read from the saved copies): Alessandria, Bari, Bergamo, Brescia, Como, Genova, Lecce, Milano, Napoli, Padova, Palermo, Roma, Rovigo, Salerno, Torino, Treviso, Vicenza; the other tables state no fund rate. | corrected | User decision of 2026-12-08: each Cassa Edile's own document governs its 15%; a line the Cassa leaves out takes territorial inps_base_share 0, and a table without a list keeps the literal 15%.<br>Como: the 'Contributo Indumenti da Lavoro' 0.55% carries no asterisk and stays out of the Cassa's formula (adempimenti, pp. 1-2): it took 15%, now 0.<br>Como: the 'Contribuzione Fondo Prevedi' 0.12% is a Cassa mutualisation fund, like the Lecce 'Fondo Prevedi' of the CIPL 2024 Art. 12 bis (user decision of 2026-12-08): the 10% solidarity of the earlier reading is removed (L. 166/1991 art. 9-bis c. 4); its share stays 0.<br>Brescia: the Cassa excludes the fondo mutualizzazione Prevedi 0.05% from its 15% (p. 2): it took 15%, now 0; vestiario 0.2% is inside its 6,770%.<br>Torino: the Cassa's 15% prospetto (p. 2) leaves out the fondo territoriale per la qualificazione del settore 0.20%: it took 15%, now 0; the prospetto may predate that fund (contribution from 1 October 2023).<br>Vicenza: the Cassa's list, closed by its coefficients 0,56775% and 0,58275% (p. 4), leaves out the CPT 0.5% and the RLST 0.055%: they took 15%, now 0.<br>Alessandria (forfait 1,08%), Napoli (5,87 with the Fo.M.O.I.P.) and the C.E.I.V. (coefficients 0,64% and 0,72%) count every modelled line; Bergamo's list meets no modelled line; Bari, Genova, Lecce, Milano, Palermo, Roma and Salerno state no list: no change. |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The note named the engine limitation dual_apprenticeship_contributions, resolved: it now states the INPS contributions the engine applies to first- and third-level apprentices (INPS circ. 108/2018 par. 3.4).<br>A separate session checked the reworded texts against the bundle data and the engine code on the same day: all true; its two precisions (the small-firm first-level rates, the note the net-basis decision points to) applied. |
| 2026-12-10 | claude-opus-5-5 (ai) | Art. 92 (ANCE text of 4 April 2019, pp. 5, 6 and 8): the elements of the retribuzione the first- and third-level percentages apply to, against the dual_apprenticeship tracks and the provincial tables of edilizia-industria. Encoding checked by a separate session of the same model, which read the PDF afresh (sha256 checked, pdftotext) without the extracting session's reasoning. | corrected | p. 5 and p. 8: 'percentuali della retribuzione calcolata su minimo di paga base o stipendio mensile, ex indennità di contingenza, indennità territoriale di settore per gli operai o premio di produzione per gli impiegati, EDR, eventuale elemento variabile della retribuzione'. The tracks listed only minimo, contingenza and EDR: the provincial elements now in the bundle's territorial tables were left out of the weighting and, quoted per hour, paid whole on every hour of the month. Added to work_elements and company_training_elements ('di quella che gli sarebbe dovuta', p. 6).<br>p. 6: 'Per le ore di formazione svolte nell’istituzione formativa il datore di lavoro è esonerato da ogni obbligo retributivo'. The mensa and trasporto indemnities of the tables are outside the list: presence_elements, paid whole on the work and training hours, nothing on the school hours (maintainer decision of 2026-12-06, general criterion: worker-favourable reading).<br>Separate-session check: the element list (p. 5 and p. 8, word for word), the 10% on the training hours and the unpaid school hours (p. 6 and p. 8), the rates and the conventional levels (p. 4) match the text; the text is silent on mensa and trasporto, recorded as the worker-favourable reading. Noted outside this change: a third-level contract past the 6th semester is refused (p. 8 sets no length), and the cumulation rule of p. 2 ('la retribuzione iniziale dell’apprendista è quella relativa al semestre nel quale il precedente periodo è stato interrotto') is not part of dual_apprenticeship. |
| 2026-12-10 | claude-opus-5-5 (ai) | Art. 92 (ANCE text of 4 April 2019, p. 7): the elements of the retribuzione the professionalising apprenticeship percentages apply to, against the percentage tracks and the provincial tables of edilizia-industria. Encoding checked by a separate session of the same model, which read the PDF afresh (sha256 checked, pdftotext) without the extracting session's reasoning. | corrected | p. 7: 'percentuali della retribuzione calcolata su minimo di paga base o stipendio mensile, ex indennità di contingenza, indennità territoriale di settore per gli operai o premio di produzione per gli impiegati, EDR, eventuale elemento variabile della retribuzione'. The indennità territoriale di settore and the EVR of the provincial tables are quoted per hour: the percentage reduced their zero monthly placeholder and the run paid the whole rate on the hours. The engine now reduces the hourly rate of an allowance the percentage reduces (Milano, January 2026, level 2 at 72%: 226.80 of indennità territoriale becomes 163.30).<br>The provincial mensa and trasporto indemnities are outside the list: whole_elements, so the percentage reduces neither the monthly nor the hourly ones (the monthly ones were reduced before). The same list the dual tracks keep as presence_elements.<br>Outside this change: p. 8 sets no length and leaves the 7th and 8th semester columns empty for the third-level contract, which the engine refuses past the 6th semester; the cumulation rule of p. 2 ('la retribuzione iniziale dell’apprendista è quella relativa al semestre nel quale il precedente periodo è stato interrotto') is not modelled.<br>Separate-session check: the p. 7 quotes, the percentages by semester (six for levels 2-7, eight for the artistic works) and the element list match the text; 'mensa' and 'trasporto' occur nowhere in the document, so paying them whole rests on the text's silence (maintainer decision of 2026-12-06, general criterion: worker-favourable reading); reducing an hourly rate before the hours equals reducing the product. Its precisions applied: the artistic-works quote put in document order, EVR named in its base. Noted outside this change: the 'Clausola di salvaguardia' keeps the 2018 tables for contracts signed before 1 April 2019, not modelled. |
| 2026-12-11 | gpt-6-sol (ai) | Independent download and pdftotext verification of Art. 92 pp. 7-8, 2010 CCNL Arts. 47/50/52 (PDF pp. 68/70), classification caposquadra (PDF p. 103), and 2025 coordinated CCNL PDF pp. 85-88; professionalising apprentice role allowances and pre-2019 safeguard in both ANCE bundles. | confirmed | 2019 Art. 92 p. 7 says 'percentuali della retribuzione calcolata su minimo di paga base o stipendio mensile, ex indennità di contingenza, indennità territoriale di settore per gli operai o premio di produzione per gli impiegati, EDR, eventuale elemento variabile della retribuzione'. The enumerated percentage base does not include DIRETTIVO, CASH_HANDLING, GALLERIA, CASSONE_* or CAPOSQUADRA. Paying applicable role allowances whole follows the worker-favourable interpretation; the clause gives a minimum ('non può essere inferiore'), not an explicit general rule for every allowance.<br>2010 CCNL Art. 47 PDF p. 68 grants directive personnel an indennità speciale of 25% of minimo, ex contingenza and premio di produzione; Art. 50 PDF p. 70 grants cash handlers 8% of minimo and ex contingenza. Art. 52 PDF p. 70 grants qualifying impiegati in compressed-air caissons the operai treatment and in tunnels EUR 25.82 monthly. The quoted fragments in the prior coverage note are verbatim after rejoining PDF line wraps/hyphenation; none of these provisions imposes an apprentice-specific reduction. Art. 47 also permits deduction from a superminimo fixed for the special duties, and Art. 52 permits absorption into certain pre-existing superminimi: these are distinct from apprenticeship percentage reductions.<br>2010 classification PDF p. 103 grants caposquadra a 10% supplement computed on Art. 24(3) elements while assigned; this defines its calculation base, not an apprentice-specific discount. The 2025 coordinated CCNL PDF pp. 85-88 retains the enumerated professionalising percentage base and safeguard.<br>2019 Art. 92 p. 8 applies the new rules to contracts signed from 1 April 2019; contracts signed earlier retain the 2018 CCNL pay tables effective 1 July 2018. Both bundles' coverage notes correctly disclose that historical treatment is caller-supplied, not automatically reconstructed. The whole-element decision applies to the current percentage tracks, not a reconstruction of pre-2019 tables. |
| 2026-12-13 | gpt-6-sol (ai) | The base of the 20% on the supplementary hours of the impiegati (Art. 78), read again in the coordinated text of the CCNL of 21 February 2025 by a separate model. | corrected | The coordinated text (p. 69) lists the Art. 44 elements '1,2,3,4,5, 8 e 9' where the 2010 text (p. 105) lists '1,2,3,4,5,6,8 e 9'; Art. 44 of the coordinated text marks element 6 '[abrogato]'. Same amount; the band now cites the text in force. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 66 of the text of 2010 (PDF p. 78): the seniority of the three points. | corrected | Corrected: 'fino a due anni compiuti', 'da oltre due anni e fino a sei anni compiuti' and 'superiore a sei anni compiuti': 25 and 73 to 24 and 72 months.<br>The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 71, 72, 76 and 77 and the apprenticeship annex of the coordinated text of the CCNL of 21 February 2025 (PDF pp. 53-56, 66, 84): the notice of the impiegati. | corrected | The notice was not encoded because the 2010 categories had no level; art. 77 of the 2025 text gives the parameter table that maps each category to levels 1 to 7.<br>The resignation terms are a second table and not half of the first: 2a categoria over five years owes one month against two of a dismissal, and one month and a half for a dismissal answers one month for a resignation. |
| 2026-12-22 | claude-opus-5-6 (ai) | The apprenticeship annex of the coordinated text of the CCNL of 21 February 2025 (PDF p. 84, page image): the withdrawal at the end of the training. | corrected | The annex sends the length to art. 71 by the level of the apprentice and starts it from the end of the training: an act given before it no longer starts the notice early. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: Art. 61 - Festività - Riposo settimanale; Art. 43 - Orario di lavoro - Permessi individuali, PDF p. 44, 51. | corrected | Art. 61 point 3) lists '4 ottobre – San Francesco (dall’anno 2026)' and the 'ricorrenza del Santo Patrono'; a coincidence with a Sunday pays the monthly pay over 25.<br>Art. 43 (PDF p. 44): 4 November, 1/25 with the November pay, unchanged. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 67, Trattamento in caso di infortunio o di malattia professionale; art. 66 (pp. 51-52) (PDF p. 52, page image), on the pay of a work injury. | corrected | The file had no injury rule: the run paid the waiting days at the 60% of the law and no top-up.<br>Art. 67 gives the treatment of art. 66 and, past its months, 50% to the recovery.<br>Art. 67 calls it an 'integrazione' of the INAIL indemnity and names no advance. |
| 2026-12-23 | claude-opus-5-6 (ai) | The maternity top-up: Art. 81 - Tutela della maternità e della paternità, PDF p. 73 (page image). | corrected | The file had no maternity rule: the leave had the indemnity of the INPS alone, and the clause gives 100% of the pay. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 43-bis, 44, 49, 62, 72, 75, 78 and 90 of the testo coordinato of 2025, on the page images for the amounts (PDF pp. 42-44 and 50). | corrected | The 88 hours of permits of art. 43-bis were missing: neither the hours left on 30 June nor those left at the end were paid.<br>The ferie left at the end of the employment were not paid.<br>The scatto of the 4th category was 8.20: the text has 8.22.<br>Added: the 150 hours of study and the union dues of a delegation. |
| 2026-12-24 | claude-opus-5-6 (ai) | The accord of 4 July 2025 on the Prevedi contribution, tables A and B on the page images, and the addendum of 15 July 2025. | corrected | The accord starts from the hires of 1 October 2025; a fixed term of up to three months of a worker hired before owed the contribution and paid none.<br>A permanent hire paid the contribution from the first month instead of the fourth, and the sum at the end of an employment of up to three months was not paid.<br>The indemnity of the permits left entered the TFR base: art. 72 does not list it. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 43, 43-bis, 54, 61 and 78 of the testo coordinato signed on 24 March 2026 (PDF pp. 42-43, 46, 49-50 and 68-70): hours, overtime, night, holidays and part time. | corrected | The 8% of the Saturday of a week on six days (art. 43) was missing. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 44, 47, 50, 52, 63 to 65, 72 and 76 and annex B, read on the pages of the coordinated text: the minimi, the allowances of a role and what enters the TFR. | corrected | The caisson allowance was in the monthly base of the TFR: art. 72 does not list it.<br>The part of the EDR inside the tredicesima and the premio annuo was out of the TFR: art. 72 lists the two whole.<br>MATCH: the seven minimi of the three dates of annex B, the 8% of art. 50, the 25% of art. 47, the 25.82 of art. 52 and the 140 of art. 76. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 42, 43, 44, 64, 66 and 77 on the pages of the coordinated text: sickness and end in the probation, graduates and holders of a diploma, team leaders. | corrected | A sickness in the probation was paid whole: arts. 42 and 66 give nothing.<br>A dismissal in the probation paid the days served: art. 42 pays to the 15th or to the end of the month.<br>The 5% of the graduates, the 8% of the holders of a diploma and the 10% of the team leader were missing.<br>An end in the probation paid the twelfths of the premio annuo: art. 64 gives it to who is 'non in prova'.<br>The absence rule cited the text of 2010 and was derived: art. 44 of the text of 2025 has the same clause, so an unpaid absence is valued without a rate from the caller. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `7` | Livello 7: quadri e impiegati di 1a categoria super (art. 77) | € 2,334.71 | 2027-03-01 |
| `6` | Livello 6: impiegati di 1a categoria (art. 77) | € 2,101.23 | 2027-03-01 |
| `5` | Livello 5: impiegati di 2a categoria (art. 77) | € 1,751.02 | 2027-03-01 |
| `4` | Livello 4: impiegati di quarto livello (art. 77) | € 1,634.31 | 2027-03-01 |
| `3` | Livello 3: impiegati di 3a categoria (art. 77) | € 1,517.56 | 2027-03-01 |
| `2` | Livello 2: impiegati di 4a categoria (art. 77) | € 1,365.81 | 2027-03-01 |
| `1` | Livello 1: impiegati di 4a categoria primo impiego (art. 77) | € 1,167.36 | 2027-03-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 8.22 |
| `2` | € 8.22 |
| `3` | € 8.99 |
| `4` | € 9.62 |
| `5` | € 10.46 |
| `6` | € 12.85 |
| `7` | € 13.94 |

## Apprenticeship

**standard** (type: `percentage`)  
Destination levels: `2`, `3`, `4`, `5`, `6`, `7`  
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

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://ance.it/wp-content/uploads/allegati/Tabella_nuovi_minimi_orari-_CCNL_2025.pdf | tabella_retributiva | 2025-02-21 | [↗](https://ance.it/wp-content/uploads/allegati/Tabella_nuovi_minimi_orari-_CCNL_2025.pdf) |
| https://ance.it/wp-content/uploads/allegati/20250221_Verbale_accordo_rinnovo_CCNL_firmato.pdf | altro | 2025-02-21 | [↗](https://ance.it/wp-content/uploads/allegati/20250221_Verbale_accordo_rinnovo_CCNL_firmato.pdf) |
| https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/EDILIZIA/CCNL_EDILIZIA_INDUSTRIA_2010_TESTO_COMPLETO.pdf | altro | 2010-04-19 | [↗](https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/EDILIZIA/CCNL_EDILIZIA_INDUSTRIA_2010_TESTO_COMPLETO.pdf) |
| https://ance.it/wp-content/uploads/archive/37937-Art%20%2092%20Apprendistato-Nota%20a%20verbale.pdf | altro | 2019-04-04 | [↗](https://ance.it/wp-content/uploads/archive/37937-Art%20%2092%20Apprendistato-Nota%20a%20verbale.pdf) |

??? note "Coverage notes"
    ART. 92 SALVAGUARDIA (2019 p. 8): apprenticeships signed before 1 April 2019 retain the pay tables agreed with the 18 July 2018 CCNL (effective 1 July 2018). Rare historical case outside the current percentage track: caller states the applicable 2018 treatment through the closest existing input, an individual pay element (general criterion 2, maintainer decision of 2026-12-06); no automatic reconstruction of historical tables.
    
    ART. 92 RENEWALS: the publicly available 2025 coordinated CCNL (PDF p. 85-88) repeats the 2019 professionalising percentages and base and the pre-2019 safeguard; no amendment to that formula found in the 21 February 2025 signed renewal (scanned; text search alone inconclusive). The 3 March 2022 signed renewal and any separate 2024 national renewal were not independently verified; no claim of exhaustive absence of amendments.
    
    RENEWAL: verbale di accordo of 21 February 2025 (ANCE, Legacoop Produzione e Servizi, Confcooperative Lavoro e Servizi, AGCI Produzione e Lavoro, Feneal-Uil, Filca-Cisl, Fillea-Cgil) renewing the CCNL of 3 March 2022 to 30 June 2028; three tranches of the minimi from 1 February 2025, 1 March 2026 and 1 March 2027 (ANCE table of the new minimi, the same as Allegato 10 of the verbale). Normative text: CCNL of 19 April 2010 (FILLEA text), as amended by the verbali of 2014, 2018, 2022 and 2025. The testo coordinato signed on 24 March 2026 is in the ANCE members' area and was not read.
    
    STRUCTURE: the CCNL treats operai and impiegati differently (extra months, seniority, sickness, night overtime), so the bundle splits it: edilizia-ance holds the operai of levels 1-4, edilizia-ance-impiegati the impiegati of levels 1-7 and the quadri of level 7 (Art. 77).
    
    PAY ELEMENTS: base_salary is the national minimo of the ANCE table; the ex indennità di contingenza and the EDR of EUR 10.33 (frozen national elements of the Protocollo of 31 July 1992) are fixed allowances read from the ANCE provincial tables. The EDR is outside the TFR base (Art. 33 and 72). hourly_divisor 173: Allegato A and Art. 44 last comma.
    
    INPS: the rates of contribution/2026/edilizia.json, by category of the worker.
    
    IMPIEGATI E QUADRI: fourteen monthly payments, the tredicesima (Art. 63, by 20 December) and the premio annuo of one month (Art. 64, paid on 30 June for the service from 1 July to 30 June, stored as 28 June). Five biennial scatti (Art. 49). Quadri: indennità di funzione of EUR 140 a month (Art. 76), by Employment.roles 'quadro'. Prevedi: a monthly contractual contribution by level, also on the extra months.
    
    FIRST- AND THIRD-LEVEL APPRENTICES (Art. 92, ANCE text of 4 April 2019): modelled in dual_apprenticeship (first level at the conventional level 2 or 1, 65-90% by semester; third level 70-90% by semester for six semesters; on minimo, ex contingenza and EDR; training at the employer 10% of the work pay, school hours unpaid). The provincial elements of the edilizia-industria table of the work province join the level of the run; whether the dual apprenticeship percentages reduce them is not stated by Art. 92 and not checked. The INPS contributions of these apprentices are those of D.Lgs. 81/2015 artt. 43 and 45: a third-level apprentice pays those of the professionalising one, a first-level one the employer rate of INPS circ. 108/2018 par. 3.4 (5%, or the 1.5% and 3% of a firm with up to nine employees in the first two years), without NASpI, the 0.30% and the dismissal contribution.
    
    EVR COMPANY VERIFICATION (Art. 38, PDF pp. 61-62): the table pays the territorial EVR in full, owed when both company indicators (hours declared to the Cassa Edile, or worked for a firm of impiegati only, and the IVA volume) are equal or positive against the three years before, and by a new firm. The outcome of the company verification is a fact of the employer: the run pays the full amount with a non-blocking territorial_condition_unstated notice (parameters.territorial_conditions), and an employer whose verification reduces the EVR states the share it owes as EmployerProfile.territorial_shares evr (0.65 in Roma or Bari with one negative indicator, the 30% plus part of the excess of Ancona and Salerno computed into the share, 0 when not owed), by the general criterion of 2026-12-06 (an employer option without a contractual default pays by default, with a notice). An EVR the provincial agreement pays once a year on the hours or months of the year before (Veneto, Venezia, Brescia, Parma; Udine for January to June) is not owed in the other months of the table and named unpriced in its payment month, where the employer states it with share 0 and a BonusEvent of the amount. The substitute tax of L. 208/2015 art. 1 c. 182 applies only when the employer meets its conditions (a deposited agreement, the income ceiling): such an employer states the EVR with share 0 and a BonusEvent of kind productivity_bonus, which the premio di risultato regime taxes.
    
    PREMIO DI FEDELTÀ (Art. 65, PDF p. 78): one month of the Art. 44 items 1-15 each year after twenty uninterrupted years, on the hire anniversary; on a dismissal not for disciplinary reasons after the first award, the whole months since the last award in twelfths. The monthly pay of the run stands for the Art. 44 items; the service is the uninterrupted actual service the caller states (conventional military and similar seniority excluded).
    
    SPECIAL ALLOWANCES (Artt. 47, 50 and 52, PDF pp. 68 and 70). Art. 47: the directive staff without limits of hours (role direttivo_senza_limitazione_orario) take DIRETTIVO, 25% of minimo, ex contingenza and the provincial premio di produzione (premio_produzione of the edilizia-industria table, or the one the employer states). 'È in facoltà dell’impresa di dedurre l’importo dell’indennità suddetta dall’eventuale superminimo': the deduction lowers the superminimo fixed for those duties, so the allowance is paid whole and an employer that deducts states that superminimo net of it as the individual element (general criterion of 2026-12-06: an employer option without a contractual default pays by default). Art. 50: CASH_HANDLING, 8% of minimo and ex contingenza (role cash_handler_with_error_liability). Art. 52, continuous work in the conditions of the operai: tunnel GALLERIA 25.82 a month (role lavori_galleria), absorbed by the absorbable individual elements (the caller states a superminimo given for merit or another specific reason as not absorbable); compressed-air caissons at the national percentages of the operai (Art. 20 C: 54%, 72%, 120%, 180% by depth, roles cassone_fino_10_metri to cassone_oltre_22_metri, the higher excluding the lower) on the Art. 44 elements 1-6 and 8 (minimo, the individual elements, ex contingenza, premio_produzione, scatti); their absorption by a superminimo leaves the worker the higher of the two, so the employer states such a superminimo net of the allowance. The high-mountain treatment is the local one of the operai (Art. 23: 'situazioni in atto, localmente concordate'), which no bundled table states: the employer states it as a territorial SecondLevelElement (general criterion of 2026-12-06: the rare local case through the closest existing input).
    
    PROVINCIAL MEAL, TRANSPORT AND TRASFERTA CONDITIONS (Art. 38 lett. j, Art. 48, PDF pp. 60 and 68): the mensa and the trasporto of the table are paid in full with a non-blocking territorial_condition_unstated notice of their conditions (parameters.territorial_conditions). The employer states the share it owes as EmployerProfile.territorial_shares: mensa 0 with a company canteen, a ticket or the Bologna buono pasto in its place, or for an impiegato off the sites where the agreement limits it to them (Veneto); trasporto 0 with free company transport (Art. 55: 'sempreché l’impresa non provveda con mezzi propri al trasporto del personale'); the share of the month for the days a provincial agreement does not count in full (Bologna, Brescia, Ancona: a day of less than 4 hours; Lecce: divisible by the hour; Varese: staff working 4 hours a day or less off the site; Salerno: the mensa and trasporto on the days worked), by the general criterion of 2026-12-06. The vertical part time of Napoli 2026 (the monthly amounts over 21.625 days) is the proration of the monthly element by the part-time share the run applies. The indennità sostitutiva di mensa is exempt from IRPEF and INPS up to 5.29 EUR a day at the site (TUIR art. 51 c. 2 lett. c, parameters.site_meal_codes): the run takes the paid mensa, up to 5.29 times PeriodFacts.site_presence_days, out of both bases, and notices a month without them. A provincial trasferta allowance (the kilometric diaria of Alessandria, accordo 2026 p. 16) is stated through TravelAllowanceEvent.daily_amount; the reimbursement of the worker's own car is a reimbursement of expenses, not pay. A mensa whose agreement gives no amount (Venezia, Catania, Udine) is an element the employer states (caller_stated, with a notice), and one of an expired agreement with no later amount (Torino from 2026, Reggio Emilia from June to December 2026) a missing gap the run names unpriced: never a guessed amount.
    
    4 NOVEMBER (Art. 43, PDF p. 66): 1/25 of the monthly pay with every November pay, whatever day it falls on (work_rules.sunday_holidays.ex_november_fourth).
    
    QUADRI (Art. 76, PDF p. 84): the indennità di funzione of 140 a month absorbs the individual superminimo up to 50% of its amount (absorbed_by_individual_excess, absorbed_share 0.5). The una tantum premio di ingresso of the verbale of 3 March 2022 and the riduzione contributiva edile concern the operai only.
    
    FIRST-LEVEL FAILED-TITLE EXTENSION (Art. 92, p. 6): for up to one year after failing the qualification, use the previous year's apprenticeship pay phase. Set Apprentice.failed_title_extension_start_month to the first month of the extension; leave it unset for ordinary or competence-consolidation pay.
    
    NIGHT HOLIDAY WORK IN PERIODIC SHIFTS (Art. 54): lett. g) pays 50% to the night holiday hours outside periodic shifts; a turnista takes the holiday 45% of lett. b) and the periodic night 10% of lett. e) together, 55% (periodic_shift_rate), by the worker-favourable reading of 2026-12-07.
    
    CASSA EDILE SUMS IN THE INPS BASE: no share (parameters.cassa_edile_inps_base_share unset). L. 153/1969 art. 12 c. 6 puts 15% of the sums paid to the Casse Edili in the INPS base; the impiegati are not enrolled with the Cassa Edile, which the CCNL ties to the operai (Art. 36, PDF p. 58: 'Con l’iscrizione alla Cassa Edile i datori di lavoro e gli operai sono vincolati al rispetto del presente contratto'; 'La quota di contribuzione a carico dell’operaio deve essere trattenuta dal datore di lavoro'), and every fund rate of the edilizia-industria tables applies to the operai only. Sanedil of the impiegati is a health fund with its 10% solidarity (parameters.health_funds), not a Cassa sum. Maintainer decision of 2026-12-08 (general criterion: statutory INPS derivation).
    
    TERMINATION NOTICE, special case not read: the longer 'ad personam' term of art. 71 (pp. 53-54 of the coordinated text) for the impiegati in service when the CCNL came into force is a right of the single worker.
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own, and no apprentice amount is modelled. The engine pays no increment during the apprenticeship (provisional); the run is affected when the apprentice has matured increments the level pays. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    
    EVR (Art. 46 and 38): paid from the edilizia-industria provincial table of PeriodFacts.work_province, monthly, not on the extra months, outside every institute of the CCNL and the TFR ('non avrà incidenza sui singoli istituti retributivi previsti dal vigente contratto, ivi compreso il trattamento di fine rapporto'). The table amount is the territorial one, owed in full when both company indicators are equal or positive. Where the agreement pays the EVR once a year on the hours or months of the year before (Verona, Vicenza, Padova, Treviso, Rovigo: with the August pay; Venezia: April, March in 2025; Brescia: April and September; Parma: the EVR 2025 in four rate, June to September 2026; Udine: January to June summed in the June pay, then month by month), the table carries it as not owed (not_applicable) in the other months and as a missing gap in the payment month, so only that month is named unpriced; an EVR owed only from April to December (Reggio Emilia) is not owed from January to March. Bundled tables (knowledge/territorial/edilizia-industria): Alessandria; Ancona; Bari and Barletta-Andria-Trani (the comuni the Bari agreements name, not Margherita di Savoia, San Ferdinando di Puglia and Trinitapoli); Bergamo; Bologna; Brescia; Cagliari and Sud Sardegna (the tables name Cagliari, Carbonia-Iglesias and Medio Campidano; a comune of Sud Sardegna outside those former provinces is not told apart); Catania; Como (not Lecco, which the same Cassa covers with its own rates and no pay table found); Genova; Lecce; Milano, Lodi and Monza e Brianza; Modena; Napoli; Padova; Palermo; Parma; Perugia; Reggio Emilia; Roma; Rovigo; Salerno; Torino; Treviso; Udine; Varese; Venezia; Verona; Vicenza. A province with no table raises territorial_table_missing, an element of a table with no amount on the day (a missing gap, never zero) territorial_value_missing; an unstated province raises work_province_unknown.
    
    Mensa and trasporto of the impiegati: paid from the edilizia-industria provincial table as the agreement states them, monthly (Milano, Napoli, Alessandria, Bologna trasporto, Bergamo, Salerno; not on the extra months) or per day of presence (Roma, Torino 2025, Bologna mensa, Palermo, Verona, Vicenza, Padova, Treviso, Brescia, Perugia, Varese, Reggio Emilia, Lecce: state PeriodFacts.presence_days); in the TFR base (Art. 72). Bundled tables (knowledge/territorial/edilizia-industria): Alessandria; Ancona; Bari and Barletta-Andria-Trani (the comuni the Bari agreements name, not Margherita di Savoia, San Ferdinando di Puglia and Trinitapoli); Bergamo; Bologna; Brescia; Cagliari and Sud Sardegna (the tables name Cagliari, Carbonia-Iglesias and Medio Campidano; a comune of Sud Sardegna outside those former provinces is not told apart); Catania; Como (not Lecco, which the same Cassa covers with its own rates and no pay table found); Genova; Lecce; Milano, Lodi and Monza e Brianza; Modena; Napoli; Padova; Palermo; Parma; Perugia; Reggio Emilia; Roma; Rovigo; Salerno; Torino; Treviso; Udine; Varese; Venezia; Verona; Vicenza. A province with no table raises territorial_table_missing, an element of a table with no amount on the day (a missing gap, never zero) territorial_value_missing; an unstated province raises work_province_unknown.
    
    PREMIO DI PRODUZIONE (Art. 44 n. 5, Art. 46 nota verbale): paid monthly from the edilizia-industria provincial table of PeriodFacts.work_province, also on the tredicesima and the premio annuo (Art. 63-64: elements 1-15 of Art. 44) and in the TFR base (Art. 72), to impiegati and quadri. Amounts bundled for Milano, Napoli, Alessandria, Bologna, Palermo (from April 2026), Verona, Vicenza, Padova, Treviso, Brescia, Catania, Perugia, Salerno, Cagliari (to February 2026), Reggio Emilia (the column PP-ITS-ex EET), Lecce and Udine; the tables of Roma, Torino, Modena, Genova, Bari, Venezia, Bergamo, Ancona, Rovigo, Cagliari (from March 2026), Varese, Como and Parma carry it as a missing gap, so their runs name it unpriced. Bundled tables (knowledge/territorial/edilizia-industria): Alessandria; Ancona; Bari and Barletta-Andria-Trani (the comuni the Bari agreements name, not Margherita di Savoia, San Ferdinando di Puglia and Trinitapoli); Bergamo; Bologna; Brescia; Cagliari and Sud Sardegna (the tables name Cagliari, Carbonia-Iglesias and Medio Campidano; a comune of Sud Sardegna outside those former provinces is not told apart); Catania; Como (not Lecco, which the same Cassa covers with its own rates and no pay table found); Genova; Lecce; Milano, Lodi and Monza e Brianza; Modena; Napoli; Padova; Palermo; Parma; Perugia; Reggio Emilia; Roma; Rovigo; Salerno; Torino; Treviso; Udine; Varese; Venezia; Verona; Vicenza. A province with no table raises territorial_table_missing, an element of a table with no amount on the day (a missing gap, never zero) territorial_value_missing; an unstated province raises work_province_unknown.
    

## Raw data

The contract file this page is generated from: [`agreement/edilizia-ance-impiegati.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/edilizia-ance-impiegati.json).

## Usage example

```python
--8<-- "docs/examples/agreement/edilizia-ance-impiegati/example.py"
```
