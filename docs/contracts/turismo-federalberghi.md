# CCNL Turismo — Federalberghi/Faita

| | |
|---|---|
| **CNEL code** | `H052` |
| **Sector** | Turismo |
| **Family** | `turismo` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-07-05 |
| **Workers (est.)** | ~220k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🔍 Reviewed |

[← Contracts index](index.md)

??? note "Signatories"
    - Federalberghi
    - Faita (L'Ospitalità Italiana)
    - Filcams-CGIL
    - Fisascat-CISL
    - UILTuCS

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

1 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 85 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🔍 Reviewed | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-05 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-11-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-13 | claude-opus-5-5 (ai) | Every payable rule read again in the signed texts: the ipotesi of 5 July 2024 (scan, Federalberghi copy), the renewal of 18 January 2014 and the CCNL of 20 February 2010. | corrected | 82 records verified. The salary periods cited the 2010 text: the 2016 values are in the 2014 renewal (p. 17), the 2024-2027 values in the 2024 ipotesi (p. 42). The 2024 text has no text layer: its quotes are OCR, checked on the page images.<br>Level B is quadro (art. 48 c.1), not impiegato; levels 1-7 have no category of their own (art. 50, by mansione): null.<br>Added the Quadri function allowance of art. 145: A 75.00, B 70.00 from January 2009.<br>Sickness: 75% for days 4-20 and 100% from day 21 of the net daily pay, 180 days a calendar year (art. 228), not a flat 100%.<br>Accrual: hotels and campsites counted twenty-sixths before 2024 too (artt. 225, 277): the cumulated-fractions clause dropped.<br>Seniority from 1 May 1990 (art. 158 c.4); Fon.Te. from 29 November 1996 (art. 162), no longer from 2026; ruleset and validity from the decorrenza of 1 July 2024 (art. 199); the ruleset source is the 2024 ipotesi.<br>Holiday overtime 30% stays derived from art. 219 c.1: the CCNL sets no festive overtime rate.<br>Overtime is paid on the retribuzione of art. 148 divided by 172 (art. 151): hourly_base_method gross_incl_allowances.<br>Production blocked: no signed copy of the accordo apprendistato of 17 April 2012 (base durations, art. 13) in the CNEL archive of H052 or at the signatories; only art. 14 bis is read in the 2014 renewal.<br>No renewal after the ipotesi of 5 July 2024 through October 2026. |
| 2026-10-13 | claude-opus-5-5 (ai) | Scope of the declared limitations. | corrected | sickness_net_basis is recorded on every run with a sickness event (trigger run), not only documented.<br>The apprenticeship durations without a signed source are now a limitation on every apprentice run (apprenticeship_durations_unsourced); with every remaining gap flagged on the runs it concerns, the file moves to production. |
| 2026-10-17 | claude-opus-5-5 (ai) | Periodic review due 2026-12-01: the paga base nazionale of every level and tranche from July 2024, the extra months against the ipotesi of 5 July 2024, the scatti and the hourly divisor against the CCNL of 20 February 2010, and a year and a termination of a 4th level worker against a hand oracle. | confirmed | Art. 152 c. 1 as replaced in 2024 (p. 42, scan read by OCR): the 50 amounts of the ten levels from July 2024 to November 2027 match the file.<br>Art. 160 (p. 45): tredicesima of one monthly pay at Christmas; art. 161 (p. 46): quattordicesima of the pay in force on 30 June, paid with the July pay, in twelfths of the twelve months before 1 July. Match with the fourteen payments of the file.<br>Art. 158 c. 4 of the 2010 text (pp. 140-141): six scatti, A 40,80 to 7 30,47. Match. Hourly divisor 172 for a 40-hour week. Match.<br>Hand oracle (tests/knowledge/ccnl_engine/period/sector, scenarios turismo-year and turismo-june): a 4th level impiegato hired on 1 January 2026 by an employer with 10 employees, across the tranche of May 2026; every payment and the year (gross, contributions, tax, net, TFR, employer cost) match the engine to the cent.<br>apprenticeship_durations_unsourced stays open: no signed or CNEL copy of the accord of 17 April 2012 as amended in 2014 was found in this review. |
| 2026-10-19 | claude-opus-5-5 (ai) | Hourly base of the time supplements and the supplements of ordinary night, holiday, Sunday, rest-day and shift work, read in the cited articles of the national text (text layer, or OCR of the scanned pages). AI review only: the same model extracted and checked the values. | confirmed | hourly_base_method gross_incl_allowances (was gross_incl_allowances), now verified: the engine reads it to derive the hourly rate of an event without one.<br>Supplement bands added: TUR_NOTTURNO, TUR_NOTTURNO_QUALIFICA, TUR_FESTIVO.<br>Bands left out where the rate depends on facts the request does not carry or the text is unconfirmed; listed in the coverage note HOURLY RATE AND SUPPLEMENTS. |
| 2026-10-19 | claude-opus-5-5 (ai) | Leave accrual: the ferie twelfths and month rule, the hours of each permit bucket (ROL, ex festività or the pooled PAR), the new-hire ramps and the basis of the indemnity for the residual leave at termination, read on the text cited by each rule. An AI review: the extractor is also the verifier. | confirmed | The values stated are those of the quoted clauses; what the texts leave open (month fractions, termination divisors, schedules and shift patterns) is not modelled and is recorded in the coverage notes. |
| 2026-10-20 | claude-opus-5-5 (ai) | The treatment of the compulsory maternity leave and of a work injury. | corrected | work_rules.insured_absence added from the articles cited in its provenance; statutory measures in absence/insured/rates.json (D.Lgs. 151/2001 artt. 22-23, D.P.R. 1124/1965 artt. 68, 73, 116-117). |
| 2026-10-20 | claude-opus-5-5 (ai) | The pricing of the seniority increments matured before a change of level (Art. 158 c. 6 - Scatti di anzianità). | corrected | Art. 158 c. 6 - Scatti di anzianità (p. 141): the earlier increments are repriced at the new level when the next one matures: seniority_increments.on_promotion. |
| 2026-10-20 | claude-opus-5-5 (ai) | Whether the individual elements of the worker (superminimi, aumenti di merito, assegni ad personam) enter the hourly base of overtime and supplements (Art. 148 c. 1 - Elementi della retribuzione). | corrected | Art. 148 c. 1 - Elementi della retribuzione: individual elements excluded in the hourly base: work_rules.time_supplements.individual_elements. |
| 2026-10-31 | claude-opus-5-5 (ai) | The basis of the indemnity for the leave not taken at the end of the employment, searched in the signed text of 2010 (Artt. 111, 129, 130, 150, 151), the 2014 version and the OCR of the 2024 ipotesi. | corrected | Art. 150 - Determinazione della retribuzione giornaliera (p. 134): the daily pay is the monthly pay divided by 26 for every contractual purpose: the residual ferie are paid at it, and the ROL at the hourly pay of Art. 151: work_rules.leave_rules.termination. |
| 2026-11-01 | claude-opus-5-5 (ai) | The hourly divisors of the 44 and 45 hour weeks, Art. 151 c.1 (p. 135), checked by a separate session on the rendered page. | confirmed | Art. 151 c.1 (PDF p. 135, sha256 47f71f5f... matched; the page rendered and read, the OCR 't 92' and 'L 90' are 192 and 190): 192 for a normal week of 45 hours, 190 for 44, 172 for 40: work_rules.time_supplements.week_divisors 44/190, 45/192.<br>No later source of the file states another divisor; the notes of the file hold Art. 151 unchanged by the renewals of 2014 and 2024, whose PDFs were not opened. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 13 commi 5-14 of the ipotesi of 5 July 2024 (scanned pp. 10-12), the encoding checked against the page images by a separate model session. | flagged | Confirmed the amounts by level, the November 2027 payment, the eligibility of comma 5 and the part-time of comma 6.<br>Flagged as approximations, kept under the limitation: the trigger of comma 10, the days worked of comma 5, the absorption of comma 8. |
| 2026-11-10 | gpt-6-sol (ai) | Art. 155 c. 3 p. 44: all-inclusive hourly table of the extra workers by level and validity, selected by the stated role. | corrected | CONFIRMED: every hourly amount, level and validity date agrees with the scanned table on p. 44, and the role selection and the test arithmetic are right.<br>The row quotes joined the column header and the row; corrected to the printed row, the header now in the transformation.<br>Holiday and leave settlement of extra workers stays out of scope, with the four-hour minimum and territorial rates, as the limitation says. |
| 2026-11-13 | gpt-6-sol (ai) | Art. 145 of the CCNL Turismo 2010 (PDF p. 133, scanned) and the renewals of 2014 and 5 July 2024, against the absorption of the Quadri allowance, by a separate model session. | flagged | Confirmed: the allowance (A 75, B 70 from January 2009) is absorbable up to its whole amount by company-recognized individual treatments; neither renewal changes art. 145; it applies to the quadri of the alberghi minori too.<br>Flagged and kept as limitation quadri_absorption_extra_months: an individual element paid on 12 months still offsets the allowance in the 13th and 14th; the clause does not settle it. |
| 2026-11-16 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: travel, none.shift_work. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis. | corrected | The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05). |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 145 (Quadri allowance) against the 2010 text, page image, and its absorption in the 13th and 14th. | corrected | An element paid only 12 times absorbed the allowance in the 13th and 14th too, where it is not paid: the extra months now keep it.<br>QUADRI ALLOWANCE (art. 145 of the CCNL of 20 February 2010, http://www.uiltucs.it/pdf/turismo/CCNL_Turismo_Confcommercio_2010.pdf, sha256 47f71f5f3f9eb7975837a888f08f8694ca5b1d9e403c85226446c080b7e0f9e4, PDF p. 133, read on the page image): 'Ai Quadri è riconosciuta una indennità di funzione mensile, assorbibile fino a concorrenza dai trattamenti economici individuali comunque denominati riconosciuti aziendalmente', A 75,00 and B 70,00 from January 2009 (absorbed_by_individual_excess; the caller states the treatments as Employment.individual_elements). Art. 145 does not say whether an element paid only in the twelve ordinary months (IndividualElement.extra_months false) absorbs the allowance in the 13th and 14th, where it is not paid: maintainer decision of 2026-12-07 (general criterion: worker-favourable reading), it absorbs it only in the months it is paid. The extra months pay the allowance net of the elements paid in them; in an ordinary month the twelve-month element gives up the part it absorbs, so the month pays the same total. Example: quadro A with an element of 100 paid 12 times, an ordinary month pays 100 (allowance 75, element 25), each extra month the allowance of 75. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 155 cc. 1 and 3 (extra and surroga) against the 2010 text, page image, and the 2024 table. | corrected | The four-hour minimum per service and the territorial precedence were not applied: each service is paid at least four hours and the stated territorial hourly elements add to the national rate.<br>EXTRA AND SURROGA (art. 155 of the CCNL of 20 February 2010, http://www.uiltucs.it/pdf/turismo/CCNL_Turismo_Confcommercio_2010.pdf, sha256 47f71f5f3f9eb7975837a888f08f8694ca5b1d9e403c85226446c080b7e0f9e4, PDF p. 138, read on the page image; table replaced by the ipotesi of 5 July 2024, https://intranet.federalberghi.it/pubblicazioni/CCNL%20Turismo/CCNL%20Turismo%205%20luglio%202024/ccnl%20turismo%20-%20ipotesi%20di%20accordo%205%20luglio%202024.pdf, sha256 a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b, PDF p. 44): c. 1 'La definizione della retribuzione del personale extra e di surroga è demandata alla contrattazione integrativa territoriale da un minimo ad un massimo per ogni servizio a seconda della durata'; c. 3 'In mancanza della disciplina di cui al comma 1, fatte salve le condizioni di miglior favore in vigore, il compenso orario omnicomprensivo lordo rapportato ad un servizio minimo di quattro ore è fissato nella seguente misura'. The caller selects the role extra and the level (parameters.hourly_pay.rates); the rate is all-inclusive: no extra month, no leave, no paid holiday and no TFR. The four-hour minimum is read as at least four hours paid for each separate service (hourly_pay.minimum_service_hours), maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): the caller states the hours of each service (ContributableHours.services of PeriodFacts.ordinary_hours_worked), and a month with hours but without them is not computed. A territorial agreement or a better condition is a fact of the employer: the caller states the hourly amount it adds to the national rate as PeriodFacts.hourly_pay_elements; not stated, the run pays the national rate with a non-blocking notice (maintainer criterion of 2026-12-07: pay by default with a notice). Example, May 2026, level 5 at 14.85: services of 2 and 5 hours pay (4 + 5) x 14.85 = 133.65. |
| 2026-12-07 | claude-opus-5-5 (ai) | Artt. 160 and 161 as replaced in 2024 against the page images (struck-through text). | corrected | The note dated the tredicesima rule from 1 July 2024, words struck through on the signed page; the parental leave before 1 December 2027 stays open: the text points to a deduction of the quattordicesima.<br>EXTRA MONTHS DURING LEAVE (artt. 160 and 161 as replaced by the ipotesi of 5 July 2024, https://intranet.federalberghi.it/pubblicazioni/CCNL%20Turismo/CCNL%20Turismo%205%20luglio%202024/ccnl%20turismo%20-%20ipotesi%20di%20accordo%205%20luglio%202024.pdf, sha256 a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b, PDF pp. 45-46, read on the page images): art. 160 c. 4 'I periodi di congedo di maternità e paternità ("alternativo" e "obbligatorio") nonché i periodi di congedo parentale saranno computati ai fini dell'integrale maturazione e corresponsione della tredicesima mensilità', with no start date (the words 'A decorrere dal 1° luglio 2024' are struck through on the signed page); art. 161 c. 6 'A decorrere dal 1° luglio 2024, i periodi di congedo di maternità e paternità [...] saranno computati ai fini dell'integrale maturazione e corresponsione della quattordicesima mensilità. A decorrere dal 1° dicembre 2027, i periodi di congedo parentale saranno computati [...]'. The engine accrues every extra month in full during these leaves. Not settled: the quattordicesima during a parental leave before 1 December 2027. Art. 161 c. 5 deducts the ratei of the 'periodi di assenza dal lavoro non retribuiti' of art. 160 c. 3, and c. 6 dates the parental leave from 1 December 2027 in the same sentence that dates maternity and paternity from 1 July 2024 (the old c. 6, struck through, left the employer no obligation): the text points to a deduction before that date, which the engine does not make, so it accrues the quattordicesima in full. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 227 (premio di anzianità) against the 2010 text, page image. | confirmed | The prize is abolished from 31 May 1986 and survives only for the closed cohort then in service, whose Annex G no text prints: the caller states it.<br>LEGACY SENIORITY PRIZE (art. 227 of the CCNL of 20 February 2010, http://www.uiltucs.it/pdf/turismo/CCNL_Turismo_Confcommercio_2010.pdf, sha256 47f71f5f3f9eb7975837a888f08f8694ca5b1d9e403c85226446c080b7e0f9e4, PDF p. 183, read on the page image): '(1) Il premio di anzianità di cui all'articolo 153 del CCNL 8 luglio 1982 con decorrenza dalla data del 31 maggio 1986 viene soppresso. (2) Vengono fatti salvi i diritti acquisiti dai lavoratori in servizio al 31 maggio 1986 per i quali l'istituto continua a produrre i suoi effetti (allegato G).' No new worker accrues it. Annex G, with the amounts of the closed cohort in service on 31 May 1986, is printed in none of the texts at hand (2010, 2014, 2024): a historical cohort whose preserved prize the caller states as an individual element of the worker (Employment.individual_elements) when it is paid monthly, or as a BonusEvent when it is a lump sum, maintainer criterion of 2026-12-07 on rare and historical cases. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 13 cc. 5-14 of the ipotesi of 5 July 2024 against the page images. | corrected | The element was prorated by months, absorbed by every individual element and paid without the welfare alternative or the crisis exemption: it is now prorated by the days worked, settled by the option guarantee_element and absorbed by the stated treatments granted after 1 July 2024.<br>GUARANTEE ELEMENT 2027 (art. 13 of the ipotesi of 5 July 2024, https://intranet.federalberghi.it/pubblicazioni/CCNL%20Turismo/CCNL%20Turismo%205%20luglio%202024/ccnl%20turismo%20-%20ipotesi%20di%20accordo%205%20luglio%202024.pdf, sha256 a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b, PDF pp. 10-12, read on the page images): c. 10 'Qualora, nonostante la presentazione di una piattaforma integrativa [...] non venga definito un accordo integrativo entro il 31 ottobre 2026, il datore di lavoro erogherà, con la retribuzione del mese di novembre 2027' A and B 186, 1-3 158, 4-5 140, 6S-7 112 (parameters.equalisation_element), with cc. 5-8: to the qualified worker in service in October 2027 with six months in the libro unico, 'in proporzione alle giornate di effettiva prestazione lavorativa' of 2026, in proportion to a part time, outside every institute and the TFR, absorbed 'sino a concorrenza' by the individual or collective treatments granted after 1 July 2024. The engine pays it when the employer states no second-level bargaining in 2026 (EmployerProfile.second_level_premium, second_level_elements): a collective treatment granted after 1 July 2024 is such bargaining. The days of 2026 are the days of employment less the unpaid absence days (PriorYearTaxFacts.unpaid_absence_days, a missing fact when not stated) over the 365 days of the year: maintainer decision of 2026-12-07 (general criterion: worker-favourable reading), the paid absences count as days of work. The absorption reads PriorYearTaxFacts.pay_above_ccnl, which the caller states as the 2026 amount of the individual treatments granted after 1 July 2024 (the individual elements of the run when not stated, with a missing fact). How the employer settles it is the option guarantee_element (EmployerProfile.options): cash by default, with a non-blocking notice (maintainer criterion of 2026-12-07: pay by default with a notice), since the presentation of a platform is a fact of the firm; welfare, the 140 of c. 11 'a strumenti di welfare' after a company or territorial agreement, in proportion to a part time; not_due, without a platform or with the crisis exemption the signatories assessed (c. 13). Rare cases the caller states through the existing inputs (maintainer criterion of 2026-12-07 on rare cases): the worker's choice to send the sums to Fon.Te. (c. 12) and the higher amount owed by a firm that does not apply a territorial agreement in force (c. 14), the choice not_due and a BonusEvent with the amount; the fixed elements of collective agreements before 1 July 1993, which absorb nothing (c. 8), left out of pay_above_ccnl. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 160 c. 4 and art. 161 cc. 4-6 of the ipotesi of 5 July 2024 against the page images. | corrected | The quattordicesima accrued in full during a parental leave before 1 December 2027: its days now accrue none of it (parameters.parental_leave_accrual), and the limitation extra_months_during_leave is closed.<br>EXTRA MONTHS DURING LEAVE (artt. 160 and 161 as replaced by the ipotesi of 5 July 2024, https://intranet.federalberghi.it/pubblicazioni/CCNL%20Turismo/CCNL%20Turismo%205%20luglio%202024/ccnl%20turismo%20-%20ipotesi%20di%20accordo%205%20luglio%202024.pdf, sha256 a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b, PDF pp. 45-46, read on the page images): art. 160 c. 4 'I periodi di congedo di maternità e paternità ("alternativo" e "obbligatorio") nonché i periodi di congedo parentale saranno computati ai fini dell'integrale maturazione e corresponsione della tredicesima mensilità'; art. 161 c. 5 'Per quanto riguarda il computo dei ratei relativi ai periodi di assenza dal lavoro non retribuiti, valgono le disposizioni di cui al terzo comma del precedente articolo.' and c. 6 'A decorrere dal 1° luglio 2024 i periodi di congedo di maternità e paternità [...] saranno computati ai fini dell'integrale maturazione e corresponsione della quattordicesima mensilità. A decorrere dal 1° dicembre 2027, i periodi di congedo parentale saranno computati ai fini dell'integrale maturazione e corresponsione della quattordicesima mensilità.' (parameters.parental_leave_accrual). Maintainer decision of 2026-12-07: a parental leave taken before 1 December 2027 is a 'periodo di assenza dal lavoro non retribuito' for the quattordicesima (c. 5, which applies art. 160 c. 3): c. 6 counts maternity and paternity from 1 July 2024 and the parental leave only from 1 December 2027 in the same comma, and the old c. 6, struck through, left the employer no obligation. Its calendar days before that day accrue no quattordicesima, in twenty-sixths of the month like any unpaid absence (art. 161 c. 4); the tredicesima keeps every leave (art. 160 c. 4, with no start date: 'A decorrere dal 1° luglio 2024' is struck through) and so does the quattordicesima for maternity and paternity. An hourly parental leave leaves the day worked, as the ratei count days worked. |
| 2026-12-11 | coding-assistant (ai) | 2012 professionalising apprenticeship maximum durations, Annex 4 profiles and 2014 art. 14 bis redetermination; both hotel sizes | corrected | Verified 2012 PDF page images 2, 7 and 42; art. 14 bis text layer pages 12-13; checked 2017, 2018 and 2024 texts. Ordinary maxima 36/24; artisan 48/42; conditional redetermination 34/22 and 46/40.<br>Closed the unsourced-duration run limitation; named tracks require explicit selection for artisan qualifications and the optional reduction. Individual shorter plans and other apprenticeship programmes have no modelled contractual maximum. |
| 2026-12-18 | claude-opus-5-5 (ai) | The FAST enrolment fee of art. 163 c. 5, ipotesi 5 luglio 2024, p. 47. | corrected | Art. 163 c. 5: 'All'atto dell'iscrizione è dovuta al fondo una quota costitutiva una tantum [...] pari a euro 15,00 per ciascun lavoratore iscritto, a carico del datore di lavoro', from 1 July 2014; the bundle had no fee. |
| 2026-12-18 | claude-opus-5-5 (ai) | The Sunday allowance of art. 126 of the 2010 text, on the paga base conglobata of art. 152 as replaced in 2024. | confirmed | Art. 126 c. 1 (2010 scan pp. 121-122): 10% of the hourly paga base and contingenza for each ordinary hour worked on a Sunday by a worker resting on another day. Art. 152 (agreement of 5 July 2024, p. 42): the paga base nazionale is conglobata, the contingenza merged in it. No later renewal read replaces art. 126. |
| 2026-12-18 | claude-opus-5-5 (ai) | Arts. 70 and 73-76 part-time supplementary, flexible and elastic hours | confirmed | Art. 70 c. 5 (PDF p. 97): flat 30% on the pay of supplementary hours; art. 74 c. 3 (p. 98): 1.5% alone on moved hours; art. 75 c. 2 (pp. 98-99): the hour plus 31.5% on added hours; art. 76 c. 1 keeps the premiums out of every other institute. The renewals of 2014 and 2024 read do not replace arts. 70-76. |
| 2026-12-18 | claude-opus-5-5 (ai) | leave accrual of a partial month | confirmed | Art. 225 c. 1 (p. 183): the days worked of a partial month accrue in 26ths for ferie and permessi as for the 13th and 14th; the month credit was missing, so a partial month accrued nothing. |
| 2026-12-18 | claude-opus-5-5 (ai) | The notice of the open-ended staff of a seasonal business, arts. 205, 210 and 261 | confirmed | Art. 210 (p. 179, aziende alberghiere) and art. 261 (p. 199, complessi turistico-ricettivi dell'aria aperta), read on the page images, set 15 days of notice for the open-ended staff of a seasonal business; art. 205 defines it as a business with a closing period in the year. |
| 2026-12-18 | claude-opus-5-5 (ai) | The notice of a withdrawal at the end of an apprenticeship | confirmed | Accordo apprendistato 2012 art. 1 c. 4 (p. 2) sets 30 days of notice from the end of the training for the party that withdraws. |
| 2026-12-19 | claude-opus-5-5 (ai) | The pay left to the term of a fixed-term contract ended early, arts. 211 and 262 | confirmed | Art. 211 c. 1 (p. 180, aziende alberghiere) and art. 262 c. 1 (p. 199, complessi all'aria aperta), read on the page text, owe a fixed-term worker dismissed without just cause, or by a closure by the employer's fault, the pay from the dismissal to the end of the engagement, less the sums already received; nothing for a closure for just cause (art. 213 leaves force majeure to the local organisations). |
| 2026-12-19 | claude-opus-5-5 (ai) | The compensatory rest of the overtime of a seasonal worker, art. 123 | confirmed | Art. 123 (p. 120), read on the page text: a seasonal worker's overtime may be rested for an equal time at the term in place of the economic treatment of art. 122, the term extended by it; the ratei of the part month go by 26ths, the TFR excluded from that criterion; a written opt-out at hire keeps the pay. |
| 2026-12-19 | claude-opus-5-5 (ai) | The entry pay of a permanent hire without experience past the apprenticeship age, art. 95 | confirmed | Art. 95 c. 1 (p. 107), read on the page image: a permanent hire without specific experience in the comparto, too old for the apprenticeship, is paid for twelve months the pay of the level below the one of classification. The renewals of 18 January 2014 and 5 July 2024 do not replace art. 95. |
| 2026-12-19 | claude-opus-5-5 (ai) | FAST enrolment of apprentices and of fixed terms on request, art. 163 cc. 2-3 of the ipotesi 5 luglio 2024 | corrected | Art. 163 c. 2 (p. 47): 'A decorrere dal 1° luglio 2009, devono essere iscritti al fondo anche i lavoratori dipendenti assunti con contratto di apprendistato': the fund was permanent_only without apprentices, so an apprentice paid no FAST; corrected with apprentices_permanent.<br>Art. 163 c. 3 (p. 47): a fixed term of initial length over three months may join on a written request at the hiring, the worker bearing the whole charge of the months of the year not worked, withheld from the final pay. |
| 2026-12-19 | claude-opus-5-5 (ai) | The yearly allowance agreed in place of the premiums of the flexible and elastic clauses, art. 76 c. 2 | confirmed | Art. 76 c. 2 (p. 99), read on the page image: in place of the 1.5% premiums of arts. 74 and 75 the parties may agree a yearly allowance of at least 120 EUR, not cumulable, paid in monthly quotas. Art. 75 c. 2 (pp. 98-99) prices the elastic hours at 31.5% '(30% + 1,5%)': only the 1.5% is replaced. |
| 2026-12-19 | claude-opus-5-5 (ai) | The apprentice's training outside the shift, accord of 17 April 2012 art. 6 c. 3 and CCNL 2010 art. 59 c. 5 | confirmed | Accord of 17 April 2012 art. 6 c. 3 (p. 4) and CCNL 2010 art. 59 c. 5 (p. 92, page image): training held outside the shift is paid and does not count in the working time. No rate is set: the ordinary hourly pay of the apprentice, no premium. |
| 2026-12-19 | claude-opus-5-5 (ai) | The compensatory rest of a seasonal or fixed-term worker at the term and the extension it brings, art. 114 bis c. 5 of the 2014 renewal | corrected | Art. 114 bis c. 12 (p. 17: 'Il comma 8 dell'articolo 114 nonché gli articoli 115 e 123 del CCNL Turismo 20 febbraio 2010 sono abrogati') abrogated art. 123, on which the rest was sourced: re-sourced on art. 114 bis c. 5 (pp. 15-16).<br>C. 5 makes the extension opt-in by the individual contract (no written opt-out at hire as in art. 123 c. 5) and counts the longer duration 'ai soli fini del calcolo dei ratei di ferie, tredicesima e quattordicesima mensilità, con esclusione del trattamento di fine rapporto e di ogni altro istituto': the TFR no longer accrues on the extension, nor do the permits of art. 111. |
| 2026-12-22 | claude-opus-5-5 (ai) | Art. 177 bis of the renewal of 5 July 2024 (PDF p. 50, OCR checked on the page image), the gender-violence leave, against art. 24 D.Lgs. 80/2015 and INPS circ. 65/2016. | corrected | The extension had no data, so a day past the 90 statutory ones was refused: art. 177 bis cc. 2-6 repeat the 90 statutory days, the indemnity INPS pays through the employer and the hourly half day, and c. 7 adds three more months on request 'con diritto al pagamento di una indennità corrispondente all'ultima retribuzione', with no INPS offset: 90 days paid by the employer at the full fixed pay. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 114, 162, 227, 244-249 and 282-287 and Annex G of the 2010 text, read on the clean Federalberghi copy (PDF pp. 117-118, 145, 184, 191-192, 206-207, 346), against the renewals of 2014 and 2024. | corrected | The Fon.Te. enrolment fee of art. 162 c. 4 was not charged: 11.88 EUR of the firm and 3.62 of the worker in the month of joining.<br>The contributo di assistenza of the Commissione nazionale had no data: 0.10% each of the pay, posted only when the employer names it, since a worker may refuse it in writing.<br>A worker on the flexibility extended to 12 and 24 weeks accrued 104 hours of permits: art. 114 c. 5 raises the pool to 116.<br>The note on the premio di anzianità said Annex G is in none of the texts: it is on p. 346 of the Federalberghi copy. Its last step, the third decade, was reached by 31 May 2016 by every worker it protects. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 82, 146, 205, 209, 210, 260 and 261 of the 2010 text, read on the clean Federalberghi copy (PDF pp. 104, 135, 179-180, 199-200), against the renewals of 2014 and 2024. | corrected | Arts. 209 and 260 owe a seasonal worker a share of the pay set by the territorial agreement, and a run without it gave no issue: the employer now states the rate, and an unstated one is a blocker in a seasonal business.<br>Art. 146 (Quadrifor, 50 and 25 EUR a year for a quadro) had no data: a fund posted only when the employer names it, since the convention that starts it was not found. |
| 2026-12-23 | claude-opus-5-6 (ai) | Every article of the 2010 text on pay and time, with the renewals of 2014 and 2024 and the apprenticeship agreement of 2012, against the scope of 5 July 2024. | corrected | Perimeter: the scope of 5 July 2024 has the ports, the open-air businesses, the alpine huts and the annexed establishments inside; public establishments, beaches and day hotels that stand alone, collective catering and travel agencies left it. The refusal of such a sub-sector now names the CCNL that governs it.<br>Art. 188 c. 4: the notice of a dismissal cannot start in a sickness or in the ferie, and the engine started it. The text does not name the injury: general criterion, read with the sickness.<br>Art. 127 c. 4: a weekday holiday in a sickness or an injury is paid whole; the engine left it at the sickness percentage.<br>Art. 144 c. 3 (2024): the joining fee of the QuAS was missing.<br>Art. 155 c. 4 and art. 111 c. 2: the 20% of the extras of the beaches was missing and the 108 hours were kept; whether they reach a beach annexed to a hotel is not said, general criterion, both amounts in the coverage note.<br>Art. 267: in the open-air businesses the night role has the 25% too; the engine gave the 12% of the hotels.<br>Coverage note on art. 220: it said that the hours of a festività were not posted, and they are.<br>Art. 127 cc. 1 and 4: the patron saint's day is in the list and its fall on the weekly rest day was not paid, with a note that it is not in the national calendar. 4 October is not in the list, which is closed. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and premiums in the TFR base: arts. 70, 74, 75, 76, 196 and 197 of the 2010 text, read on the page images (pp. 97-99, 162-163), against the renewals of 2014 and 2024. | corrected | Every overtime and premium stayed out of the TFR base, while art. 196 leaves the matter to art. 2120 c. 2 c.c., which puts in the pay that is not occasional.<br>The supplementary hours (art. 70 c. 5) and the hours of the flexible and elastic clauses (art. 76 c. 1) stay out by the CCNL itself. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 144 c. 3 of the ipotesi of 5 July 2024 and arts. 127 c. 6, 128 cc. 2 and 5, 138 c. 1 c), 139 c. 2, 172 cc. 3-4, 187 c. 2, 189 c. 2, 211 cc. 2-3, 228 cc. 4-5, 262 cc. 2-3 and 278 cc. 4-5 of the 2010 text, on the page images; no change in the renewals of 2014 and 2024. | corrected | Arts. 228 cc. 4-5 and 278 cc. 4-5: a sickness INPS does not recognise kept the integration and the pay of the first day.<br>Art. 128 c. 5: a sick or injured worker was not brought to the whole day on 4 November.<br>Art. 128 c. 2: the hours worked on 4 November had the 20% of art. 220.<br>Art. 127 c. 6: the holidays in a disciplinary suspension were paid.<br>Arts. 138 c. 1 c) and 139 c. 2: the caps of a fine, three hours and 5% or 10% of the pay an unjustified absence loses, were not modelled.<br>Arts. 211 cc. 2-3 and 262 cc. 2-3: the indemnity the worker owes for an early end was not modelled.<br>Art. 189 c. 2: the days left of a resignation notice the employer ends early were read as a debt of the worker.<br>Art. 187 c. 2: the two hours a day to look for work in the notice of a dismissal are paid by the general criterion; the text is silent and the file did not say so.<br>Art. 144 c. 3 (2024): the joining fee of the QuAS is for the first enrolment of the quadro, and the engine charged it at every hiring. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 178 cc. 9-10 and 179 of the renewal of 5 July 2024 (p. 54) and arts. 228 cc. 1 and 4 and 278 cc. 1 and 4 of the 2010 text, on the page images; every article the file cites from the 2010 text against the articles the renewals of 2014 and 2024 amend. | corrected | Arts. 228 c. 1 a) and 178 c. 10: the INPS indemnity of a seasonal worker was advanced by the employer, while INPS pays it.<br>Arts. 47, 126 and 148: the renewal of 2014 takes the contingenza out of them, and the file said that it does not amend art. 47; no amount moves.<br>Art. 179: the file quoted the text of 2010 and said that the renewal of 2024 does not amend it, while it replaces it, with the same integration.<br>Art. 228 c. 4: the indemnity INPS reduces in hospital for a worker without dependants was not modelled; the employer does not make up the reduction. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 114 bis of the renewal of 18 January 2014 (pp. 15-17), arts. 114, 122, 123 and 219 of the 2010 text and the entry into force of the renewal of 5 July 2024 (p. 57). | corrected | Art. 114 bis has expired since 1 July 2024 (maintainer decision, 2026-12-23): c. 2 (p. 15) adopts it 'in via sperimentale nell'arco della vigenza del presente contratto' and the renewal of 5 July 2024 (p. 57: 'decorre dal 1° luglio 2024') does not take it up. The rest in place of the overtime pay and the extension counted for the ratei alone are removed: this entry takes the place of 2026-12-19-ai-turismo-federalberghi-seasonal-compensatory-rest and 2026-12-19-ai-turismo-federalberghi-rest-extension-114-bis.<br>Ten overtime hours of a level 4 in July 2026 are paid 128.16 (1,695.69 / 172 x 1.30 x 10) where they were paid 0 when stated as rested; the run now refuses them and says they are to be paid. A month from July 2024 with hours stated as rested is to be computed again.<br>Art. 219 c. 1 (page image, p. 181): the quote of the daytime overtime held misread letters and is written again.<br>The INPS base of the indemnity of arts. 211 and 262 is decided (contributions due, maintainer decision of 2026-12-23) and the reading not taken is in the provenance; no amount changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 93, 127 c. 6, 150, 151, 155, 211 c. 1 and 262 c. 1 of the 2010 text against L. 260/1949 art. 5, L. 90/1954 arts. 2-3, L. 151/2025 art. 1 (Normattiva) and INPS circ. 263/1997 on art. 12 c. 4 L. 153/1969. | confirmed | The readings not taken are stated with their amount: a holiday in a disciplinary suspension (65.22 EUR), 4 October in a sickness or an injury (nobody under the rule is paid by the hour).<br>Letter B of INPS circ. 263/1997 lists the sums paid for the end of a fixed term before its date among those out of the base: the provenance of the indemnity now quotes it. The decision and the amounts do not change. |
| 2026-12-23 | claude-opus-5-6 (ai) | Independent recheck of the whole file against the texts of 2010, 2014 and 2024: guarantee element, funds, overtime of a holiday, night premium. | corrected | Art. 11 c. 8 of the renewal of 2024 (page image, p. 9) keeps the premio di risultato from the seasonal businesses: the guarantee element of November 2027 was paid to them and no longer is, unless a local or company agreement is stated. Level 4: 140 before, nothing now.<br>Overtime on a holiday (arts. 219 and 220, page images, pp. 181-182; open air, arts. 270 and 271, p. 201) takes the 20% of the holiday on top of the 30% or 60%, by the general criterion, as FIPE for the same words. Ten hours of a level 4 on 15 August 2026: 128.16 before, 147.88 now. The night of a holiday had no band and stopped the run: 177.46 now. A month of 2026 with overtime on a holiday is to be computed again.<br>The elements in place of the bilateral fee and of FAST start on 1 July 2024, the start of the renewal (art. 199 c. 1, page image, p. 57), and not on the day of its signature. No run reaches that month.<br>The months of the year not worked of art. 163 c. 3 stay those of the calendar year; the fund's own year, July to June, is declared with its amounts and the run of the end gives a notice that does not block.<br>The start of the Quadrifor contribution is declared as the start of the pay table and not a date of the contract; art. 23 c. 5 of 2024 is added to the contribution for the joint commissions. No amount changes.<br>Art. 179 c. 1 (page image, p. 54 of 2024): the five months of the maternity top-up are months of the calendar and not 150 days. A leave from 1 March to 31 July 2026 loses no more the top-up of its last three days: level 4 paid 1,400 before the leave, 199.49 in July and not 180.18. Nothing changes where the INPS indemnity already reaches the net pay.<br>The note on the permits said that a partial month accrues nothing: art. 225 c. 1 counts it in twenty-sixths, as the file does. No amount changes. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A` | Level A | € 2,495.22 | 2027-11-01 |
| `B` | Level B | € 2,310.11 | 2027-11-01 |
| `1` | Level 1 | € 2,152.32 | 2027-11-01 |
| `2` | Level 2 | € 1,967.20 | 2027-11-01 |
| `3` | Level 3 | € 1,855.32 | 2027-11-01 |
| `4` | Level 4 | € 1,750.69 | 2027-11-01 |
| `5` | Level 5 | € 1,641.85 | 2027-11-01 |
| `6s` | Level 6 super | € 1,578.72 | 2027-11-01 |
| `6` | Level 6 | € 1,556.35 | 2027-11-01 |
| `7` | Level 7 | € 1,458.42 | 2027-11-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 40.80 |
| `B` | € 39.25 |
| `1` | € 37.70 |
| `2` | € 36.15 |
| `3` | € 34.86 |
| `4` | € 33.05 |
| `5` | € 32.54 |
| `6s` | € 31.25 |
| `6` | € 30.99 |
| `7` | € 30.47 |

## Apprenticeship

**standard** (type: `percentage`)  
Destination levels: `2`, `3`, `4`, `5`, `6s`  
percentage: 0.95

**standard_livello_6** (type: `percentage`)  
Destination levels: `6`  
percentage: 0.95

**artigiano_2** (type: `percentage`)  
Destination levels: `2`  
percentage: 0.95

**artigiano_3** (type: `percentage`)  
Destination levels: `3`  
percentage: 0.95

**artigiano_4** (type: `percentage`)  
Destination levels: `4`  
percentage: 0.95

**professionalizzante_14bis_2_3** (type: `percentage`)  
Destination levels: `2`, `3`  
percentage: 0.95

**professionalizzante_14bis_4_5_6s** (type: `percentage`)  
Destination levels: `4`, `5`, `6s`  
percentage: 0.95

**professionalizzante_14bis_6** (type: `percentage`)  
Destination levels: `6`  
percentage: 0.95

**professionalizzante_14bis_artigiano_2** (type: `percentage`)  
Destination levels: `2`  
percentage: 0.95

**professionalizzante_14bis_artigiano_3** (type: `percentage`)  
Destination levels: `3`  
percentage: 0.95

**professionalizzante_14bis_artigiano_4** (type: `percentage`)  
Destination levels: `4`  
percentage: 0.95

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "turismo-federalberghi/balneari_reduction_hours · leave · impact yes · resolved"
    LEAVE AND EXTRAS, ANNEXED BEACHES (Art. 111 c. 2, p. 114; Art. 155 c. 4, p. 139): 108 hours of reduction a year instead of 104, and 20% more pay of the extra staff, for an employer whose EmployerProfile.subsector is 'stabilimenti_balneari'. In this CCNL that is a beach annexed to a hotel under the direct management of the hotelier (Art. 1 I b of 2024, p. 4): the beaches that stand alone left it. The two clauses do not say whether they reach an annexed beach. General criterion, the reading more favourable to the worker: they do, 108 hours and 142.56 EUR for eight hours of an extra of level 5 in July 2026. On the other reading 104 hours and 118.80 EUR: such an employer states no sub-sector.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: rol annual_hours tier of 108 hours for the sub-sector stabilimenti_balneari, read on 2026-11-06.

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
| Ipotesi di accordo 5 luglio 2024 (scan, also CNEL id 194291): art. 152 tranches lug 2024 - nov 2027, artt. 48, 160, 161, 199. | altro | 2024-07-05 | [↗](https://intranet.federalberghi.it/pubblicazioni/CCNL%20Turismo/CCNL%20Turismo%205%20luglio%202024/ccnl%20turismo%20-%20ipotesi%20di%20accordo%205%20luglio%202024.pdf) |
| Renewal of 18 January 2014 (also CNEL id 20): art. 152 table in force from 1 April 2016; art. 14 bis of the apprenticeship accord. | altro | 2014-01-18 | [↗](https://intranet.federalberghi.it/pubblicazioni/CCNL%20Turismo/CCNL%20Turismo%2018%20gennaio%202014/ccnl%20turismo%2018%2001%2014%20versione%20guida.pdf) |
| CCNL Turismo 20 febbraio 2010: the articles not replaced in 2014 and 2024 (58, 129, 145, 150, 151, 158, 162, 219, 220, 228). | altro | 2010-02-20 | [↗](http://www.uiltucs.it/pdf/turismo/CCNL_Turismo_Confcommercio_2010.pdf) |

??? note "Coverage notes"
    CNEL code H052 is shared with CCNL Agenzie di Viaggio Fiavet: the engine allows duplicates.
    
    SUB-SECTOR: the lower paga base of Art. 152 c. 2 (renewal of 5 July 2024, p. 43) for the alberghi a una e due stelle and the campeggi up to 1200 presenze-licenza is the sibling turismo-federalberghi-alberghi-minori. PERIMETER: the scope is Art. 1 of the text of 5 July 2024 (pp. 4-5), signed by Federalberghi and Faita (p. 2). Inside: hotels, hostels, residences, holiday villages, room rentals, the restaurants, bars and beaches annexed to a hotel under its direct management, the open-air businesses, the tourist ports and moorings and the alpine huts. Only two of them have rules of their own and state a sub-sector: 'aria_aperta' and 'stabilimenti_balneari' (annexed). The others state none. Outside, since their employers signed another CCNL: the public establishments, the beaches and the day hotels that stand alone (pubblici-esercizi-fipe-angem), the collective catering (pubblici-esercizi-fipe-angem-ristorazione-collettiva) and the travel agencies (agenzie-viaggio-fiavet): a run that states one of them is refused with the CCNL that governs it. A beach that stands alone and states 'stabilimenti_balneari' cannot be told from an annexed one: it belongs to the CCNL of the public establishments.
    
    SENIORITY FROM AGE 18 (Art. 158 c. 2, p. 140): a worker hired from 1 June 1986 accrues the scatti only from the eighteenth birthday (SeniorityFact.birth_date; without it the service counts from the start). The rules of the workers in service on 1 June 1986 are not modelled.
    
    Verbale of 30 November 2016: the lower ramp of the hires from 14 November 2016 ran by calendar date (November 2016, August 2017, January 2018). The renewal of 5 July 2024 (CNEL 194291, p. 42) replaces the tables with one per level from July 2024, with no separate ramp: nothing of it applies to the tax years the engine computes.
    
    HOURLY RATE AND SUPPLEMENTS (artt. 148, 151, 216, 220 of the 2010 text): without a caller value the engine derives the hourly base (the art. 148 retribuzione over 172), the 25% on ordinary night hours from 24 to 6 (art. 216 c.1; 12% for the role qualifica_notturna, c.2: Employment.roles must be stated) and the 20% on the hours worked on a festività (art. 220). The night window of the lavoratori notturni (23:30-6:30, art. 218) only changes which hours the caller declares. The open-air businesses have the 25% for every worker, the night role included (art. 267, EmployerProfile.subsector 'aria_aperta'). On the hours worked on a festività the engine posts the hours themselves, on top of the monthly pay, and the 20% of art. 220: eight hours at Christmas 2026 at level 4 are 78.87 and 15.77 EUR. The overtime of a festività has the 30% of the ordinary overtime (art. 219 sets no other rate). The Sunday allowance of art. 126 (10% of the hourly paga base and contingenza, merged in the base_salary since art. 152 of 2024) is derived on the base_salary over 172. The divisors 190 and 192 of the 44- and 45-hour weeks are derived from Employment.full_time_weekly_hours; another week than 40, 44 or 45 is not derived.
    
    LEAVE AT TERMINATION: no clause of the texts read (2010, 2014 version, 2024 ipotesi) names the indemnity for the ferie and permits not taken; the daily pay of Art. 150 (monthly pay / 26, 'valido a tutti i fini contrattuali', p. 134) prices a residual day of ferie, and the hourly pay of Art. 151 (/ 172) a residual hour of ROL, the measure Art. 111 c.7 uses for the permits left at the deadline.
    
    INSURED ABSENCES: compulsory maternity leave (INPS 80% advanced, top-up to 100% of the net daily pay for five months, Art. 179) and work injury (injury day in full, carenza at 60%, INAIL advanced to permanent workers, no top-up, Artt. 170 and 172) as work_rules.insured_absence.
    
    TRATTAMENTO INTEGRATIVO SPECIALE (L. 199/2025 art. 1 cc. 18-21): for the work of 1 January - 30 September 2026 of a worker who asked for it (PriorYearTaxFacts.special_supplement_requested) with 2025 employment income up to 40,000 EUR, in an employer of food service, tourism or thermal establishments (EmployerProfile.activity), the engine pays 15% of the gross pay of the night hours and of the holiday overtime (AdE circ. 26/E/2023 par. 2: 'calcolata sulla retribuzione lorda'), outside income, as a credit the employer recovers in F24 (capability special_supplement).
    
    EXTENDED FLEXIBILITY (Art. 114 c. 5, 2010 text, Federalberghi copy, PDF pp. 117-118): a worker on a programme of twelve and twenty-four weeks takes 116 hours of permits a year instead of the 104 of Art. 111 (108 in the stabilimenti balneari). State the role flessibilita_estesa in Employment.roles for the months of the year the programme covers: without it, or with the roles not stated, the ordinary pool accrues and no issue says so.
    
    SEASONAL STAFF (Arts. 209 and 260, 2010 text, Federalberghi copy, PDF pp. 180 and 200): the territorial agreement sets a supplement on the pay of the staff hired for the season. State it as EmployerProfile.seasonal_rate, zero when no agreement sets one, and a business that closes to the public in the year with the option seasonal_business 'seasonal'. No provincial rate is in the bundle. An agreement that also counts its own provincial element, or covers every fixed term, as Bolzano does (2 August 2024, art. 15: 8% on paga base, contingenza and elemento provinciale), is not a seasonal_rate: state the provincial element and the amount of the supplement as SecondLevelElement entries (EmployerProfile.second_level_elements), with a seasonal_rate of zero.
    
    INAIL ADVANCE NOT REFUNDED (Art. 172 cc. 3-4, 2010 text, PDF pp. 149-150): 'l'anticipazione sarà detratta dalla retribuzione, ratealmente', and at the end of the employment 'complessivamente, dalle competenze di fine rapporto'. State it as PersonalWithholding of kind employer_advance with whole_at_end true; the amount and the instalment are the employer's, since the text gives neither.
    
    SALARY TABLES: the 1 April 2016 values from art. 152 c.1 of the renewal of 18 January 2014 (p. 17); the five tranches lug 2024, giu 2025, mag 2026, apr 2027 and nov 2027 from art. 152 c.1 of the ipotesi of 5 July 2024 (p. 42).
    
    APPRENTICESHIP: 80%, 85%, 90% and 95% from the fourth year (art. 58 c.1, 2010 text p. 90); the 95% pay band is open-ended. Contractual maximum is separately stated by the selected track; it is not a payroll termination date. Select the named art. 14 bis track only if at least one learning condition in its description holds and the parties apply redetermination. Artisan-like profiles must select the matching named artisan track (ordinary or art. 14 bis); the engine cannot infer a job profile from level alone. Other apprenticeship types and individual shorter or seasonal programmes are not assigned a professionalising maximum.
    
    HOURLY DIVISOR: 172 for the 40-hour week (art. 151 c.1, 2010 text p. 135); 190 and 192 for 44 and 45 hours in work_rules.time_supplements.week_divisors, read from Employment.full_time_weekly_hours.
    
    MONTHLY PAYMENTS: 14, art. 160 (tredicesima) and art. 161 (quattordicesima, paid with the July pay) as replaced by the renewal of 5 July 2024 (pp. 45-46).
    
    SENIORITY: six scatti triennali (art. 158, 2010 text pp. 140-141), fixed amounts per level from 1 May 1990.
    
    SICKNESS (art. 228, 2010 text p. 184): the CCNL integrates up to a share of the net daily pay without saying how the net pay is computed; the engine grosses up the INPS indemnity by the worker's INPS rate, as for the Commercio file. For fixed-term and seasonal workers no integration is due past the end of the contract (c.2). The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).
    
    GUARANTEE ELEMENT 2027 (art. 13 of the ipotesi of 5 July 2024, https://intranet.federalberghi.it/pubblicazioni/CCNL%20Turismo/CCNL%20Turismo%205%20luglio%202024/ccnl%20turismo%20-%20ipotesi%20di%20accordo%205%20luglio%202024.pdf, sha256 a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b, PDF pp. 10-12, read on the page images): c. 10 'Qualora, nonostante la presentazione di una piattaforma integrativa [...] non venga definito un accordo integrativo entro il 31 ottobre 2026, il datore di lavoro erogherà, con la retribuzione del mese di novembre 2027' A and B 186, 1-3 158, 4-5 140, 6S-7 112 (parameters.equalisation_element), with cc. 5-8: to the qualified worker in service in October 2027 with six months in the libro unico, 'in proporzione alle giornate di effettiva prestazione lavorativa' of 2026, in proportion to a part time, outside every institute and the TFR, absorbed 'sino a concorrenza' by the individual or collective treatments granted after 1 July 2024. The engine pays it when the employer states no second-level bargaining in 2026 (EmployerProfile.second_level_premium, second_level_elements): a collective treatment granted after 1 July 2024 is such bargaining. The days of 2026 are the days of employment less the unpaid absence days (PriorYearTaxFacts.unpaid_absence_days, a missing fact when not stated) over the 365 days of the year: maintainer decision of 2026-12-07 (general criterion: worker-favourable reading), the paid absences count as days of work. The absorption reads PriorYearTaxFacts.pay_above_ccnl, which the caller states as the 2026 amount of the individual treatments granted after 1 July 2024 (the individual elements of the run when not stated, with a missing fact). How the employer settles it is the option guarantee_element (EmployerProfile.options): cash by default, with a non-blocking notice (maintainer criterion of 2026-12-07: pay by default with a notice), since the presentation of a platform is a fact of the firm; welfare, the 140 of c. 11 'a strumenti di welfare' after a company or territorial agreement, in proportion to a part time; not_due, without a platform or with the crisis exemption the signatories assessed (c. 13). Rare cases the caller states through the existing inputs (maintainer criterion of 2026-12-07 on rare cases): the worker's choice to send the sums to Fon.Te. (c. 12) and the higher amount owed by a firm that does not apply a territorial agreement in force (c. 14), the choice not_due and a BonusEvent with the amount; the fixed elements of collective agreements before 1 July 1993, which absorb nothing (c. 8), left out of pay_above_ccnl.
    
    EXTRA AND SURROGA (art. 155 of the CCNL of 20 February 2010, http://www.uiltucs.it/pdf/turismo/CCNL_Turismo_Confcommercio_2010.pdf, sha256 47f71f5f3f9eb7975837a888f08f8694ca5b1d9e403c85226446c080b7e0f9e4, PDF p. 138, read on the page image; table replaced by the ipotesi of 5 July 2024, https://intranet.federalberghi.it/pubblicazioni/CCNL%20Turismo/CCNL%20Turismo%205%20luglio%202024/ccnl%20turismo%20-%20ipotesi%20di%20accordo%205%20luglio%202024.pdf, sha256 a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b, PDF p. 44): c. 1 'La definizione della retribuzione del personale extra e di surroga è demandata alla contrattazione integrativa territoriale da un minimo ad un massimo per ogni servizio a seconda della durata'; c. 3 'In mancanza della disciplina di cui al comma 1, fatte salve le condizioni di miglior favore in vigore, il compenso orario omnicomprensivo lordo rapportato ad un servizio minimo di quattro ore è fissato nella seguente misura'. The caller selects the role extra and the level (parameters.hourly_pay.rates); the rate is all-inclusive: no extra month, no leave, no paid holiday and no TFR. The four-hour minimum is read as at least four hours paid for each separate service (hourly_pay.minimum_service_hours), maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): the caller states the hours of each service (ContributableHours.services of PeriodFacts.ordinary_hours_worked), and a month with hours but without them is not computed. A territorial agreement or a better condition is a fact of the employer: the caller states the hourly amount it adds to the national rate as PeriodFacts.hourly_pay_elements; not stated, the run pays the national rate with a non-blocking notice (maintainer criterion of 2026-12-07: pay by default with a notice). Example, May 2026, level 5 at 14.85: services of 2 and 5 hours pay (4 + 5) x 14.85 = 133.65.
    
    EXTRA MONTHS DURING LEAVE (artt. 160 and 161 as replaced by the ipotesi of 5 July 2024, https://intranet.federalberghi.it/pubblicazioni/CCNL%20Turismo/CCNL%20Turismo%205%20luglio%202024/ccnl%20turismo%20-%20ipotesi%20di%20accordo%205%20luglio%202024.pdf, sha256 a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b, PDF pp. 45-46, read on the page images): art. 160 c. 4 'I periodi di congedo di maternità e paternità ("alternativo" e "obbligatorio") nonché i periodi di congedo parentale saranno computati ai fini dell'integrale maturazione e corresponsione della tredicesima mensilità'; art. 161 c. 5 'Per quanto riguarda il computo dei ratei relativi ai periodi di assenza dal lavoro non retribuiti, valgono le disposizioni di cui al terzo comma del precedente articolo.' and c. 6 'A decorrere dal 1° luglio 2024 i periodi di congedo di maternità e paternità [...] saranno computati ai fini dell'integrale maturazione e corresponsione della quattordicesima mensilità. A decorrere dal 1° dicembre 2027, i periodi di congedo parentale saranno computati ai fini dell'integrale maturazione e corresponsione della quattordicesima mensilità.' (parameters.parental_leave_accrual). Maintainer decision of 2026-12-07: a parental leave taken before 1 December 2027 is a 'periodo di assenza dal lavoro non retribuito' for the quattordicesima (c. 5, which applies art. 160 c. 3): c. 6 counts maternity and paternity from 1 July 2024 and the parental leave only from 1 December 2027 in the same comma, and the old c. 6, struck through, left the employer no obligation. Its calendar days before that day accrue no quattordicesima, in twenty-sixths of the month like any unpaid absence (art. 161 c. 4); the tredicesima keeps every leave (art. 160 c. 4, with no start date: 'A decorrere dal 1° luglio 2024' is struck through) and so does the quattordicesima for maternity and paternity. An hourly parental leave leaves the day worked, as the ratei count days worked.
    
    LEGACY SENIORITY PRIZE (art. 227 of the CCNL of 20 February 2010, http://www.uiltucs.it/pdf/turismo/CCNL_Turismo_Confcommercio_2010.pdf, sha256 47f71f5f3f9eb7975837a888f08f8694ca5b1d9e403c85226446c080b7e0f9e4, PDF p. 183, read on the page image): '(1) Il premio di anzianità di cui all'articolo 153 del CCNL 8 luglio 1982 con decorrenza dalla data del 31 maggio 1986 viene soppresso. (2) Vengono fatti salvi i diritti acquisiti dai lavoratori in servizio al 31 maggio 1986 per i quali l'istituto continua a produrre i suoi effetti (allegato G).' No new worker accrues it. Annex G is printed in the Federalberghi copy of the 2010 text (sha256 efa7c43d517ca4be8d13c5ec48cd48cb4106a88262231dbabdd92cc54adfb0a5, PDF p. 346): 'una mensilità di retribuzione dopo un decennio di continuato servizio', 'una mensilità e mezza [...] al compimento del quindicesimo anno', 'due mensilità [...] dopo il secondo decennio', 'tre mensilità [...] dopo il terzo decennio', and after the tenth year, at the end of the employment, 'i ratei ulteriori maturati in frazione di anni'. A worker in service on 31 May 1986 completed the third decade by 31 May 2016, and no step follows it: no run of the bundled years owes the prize or a rateo of it. A service interrupted for years, which would move the third decade, is a rare case the caller states as a BonusEvent (maintainer criterion of 2026-12-07 on rare and historical cases).
    
    QUADRI ALLOWANCE (art. 145 of the CCNL of 20 February 2010, http://www.uiltucs.it/pdf/turismo/CCNL_Turismo_Confcommercio_2010.pdf, sha256 47f71f5f3f9eb7975837a888f08f8694ca5b1d9e403c85226446c080b7e0f9e4, PDF p. 133, read on the page image): 'Ai Quadri è riconosciuta una indennità di funzione mensile, assorbibile fino a concorrenza dai trattamenti economici individuali comunque denominati riconosciuti aziendalmente', A 75,00 and B 70,00 from January 2009 (absorbed_by_individual_excess; the caller states the treatments as Employment.individual_elements). Art. 145 does not say whether an element paid only in the twelve ordinary months (IndividualElement.extra_months false) absorbs the allowance in the 13th and 14th, where it is not paid: maintainer decision of 2026-12-07 (general criterion: worker-favourable reading), it absorbs it only in the months it is paid. The extra months pay the allowance net of the elements paid in them; in an ordinary month the twelve-month element gives up the part it absorbs, so the month pays the same total. Example: quadro A with an element of 100 paid 12 times, an ordinary month pays 100 (allowance 75, element 25), each extra month the allowance of 75.
    
    APPRENTICESHIP DURATIONS: 2012 accordo art. 2 c. 1, PDF p. 2, 'da qualsiasi azienda del settore Turismo, di qualsiasi dimensione'; art. 13 c. 1 PDF p. 7, '2, 3, 4, 5, 6s  36' and '6  24'; annex 4 PDF p. 42, '2° livello – durata massima 48 mesi', '3° livello – durata massima 48 mesi', '4° livello – durata massima 42 mesi'. https://www.lavoro.gov.it/temi-e-priorita/orientamento-e-formazione/focus-on/Apprendistato/Documents/turismo-assoturismo.pdf sha256 9785d1f8ad113da809ed760ddb4339fbfbe61e368c77307c15bc8be18f8db4ac. 2014 renewal art. 14 bis cc. 1-2 PDF p. 12, '2*, 3*  46  60', '4*  40  45', '2, 3  34  60', '4, 5, 6s  34  45', '6  22  30'; 'I valori indicati al comma 1 sono applicabili qualora ricorra almeno una delle seguenti condizioni'. https://www.federalberghi.it/download/download.aspx?file=240a858d-9cdd-492d-b6d0-c88cdc96e524&listId=d04a4141-fcf1-42a7-a41e-a14861df68d4 sha256 c81ff0334a9dbed9ec45136ced81d7e1db51a3d0f082badf511969a1fd049356. Asterisk denotes artisan-like profiles only. The 2017, 2018 and 2024 texts inspected do not replace these tables.
    

## Raw data

The contract file this page is generated from: [`agreement/turismo-federalberghi.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/turismo-federalberghi.json).

## Usage example

```python
--8<-- "docs/examples/agreement/turismo-federalberghi/example.py"
```
