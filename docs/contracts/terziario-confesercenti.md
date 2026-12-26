# CCNL Terziario Distribuzione e Servizi — Confesercenti

| | |
|---|---|
| **CNEL code** | `H012` |
| **Sector** | Terziario distribuzione e servizi |
| **Family** | `commercio` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-03-22 |
| **Workers (est.)** | ~230k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Confesercenti
    - Filcams-CGIL
    - Fisascat-CISL
    - UILTuCS-UIL

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | base_salary |

6 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 129 verified / 7 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-03-22 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2027-02-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-13 | claude-opus-5-5 (ai) | Every payable rule of the file read again in the signed texts, for the production tier: the Testo Unico of 12 December 2019, the renewal of 22 March 2024, its accordo integrativo of 28 March 2024 and the Protocollo of 12 December 2022. | corrected | 86 records verified against the Testo Unico of 12 December 2019 (text layer) and the Accordo integrativo of 28 March 2024 (CNEL 20279, scan read on the page image; quotes are the OCR-verbatim fragments).<br>Corrected 17 base_salary periods (Q 6, I 4, II 6, VI 1) by 1-5 cents: the file carried the ipotesi increases of 22 March 2024, the accordo integrativo of 28 March 2024 fixed their rounding and printed the official tables.<br>Sickness: 75% for days 4-20 and 100% from day 21 of the net daily pay, carenza by event, comporto in the calendar year, apprentices excluded (Artt. 186-187), not a flat 75%.<br>Added the terzo elemento nazionale of EUR 2.07, gated by the provincial element (Art. 215), the payment days of the tredicesima and quattordicesima (Artt. 220-221) and Fon.Te. (Art. 107, 1.55% and 0.55%, apprentices 1.05% by Art. 57).<br>Overtime premiums are on the normale retribuzione of Art. 206 (hourly_base_method gross_incl_allowances, was minimo_tabellare).<br>Apprenticeship: the second period closes at 36 months (II-V) and 24 months (VI), as Art. 53 pays the destination level at the end.<br>The una tantum of 2024-2025 is owed at every level, not only at level IV: limitation lump_sum_2024_2025 rescoped to July 2024 and July 2025.<br>The source documents had three ids and a tabella_retributiva kind for the same Testo Unico URL: unified. The 22 March 2024 ipotesi and the twin UGL texts (CNEL 20270, 19968) agree with the tables.<br>No renewal after the accordo integrativo of 28 March 2024 changes pay through October 2026 (CNEL H012 deposits through 20522 of 4 November 2024, training profiles only). |
| 2026-10-13 | claude-opus-5-5 (ai) | Scope of the declared limitations. | corrected | sickness_net_basis is recorded on every run with a sickness event (trigger run), not only documented. |
| 2026-10-19 | claude-opus-5-5 (ai) | Hourly base of the time supplements and the supplements of ordinary night, holiday, Sunday, rest-day and shift work, read in the cited articles of the national text (text layer, or OCR of the scanned pages). AI review only: the same model extracted and checked the values. | confirmed | hourly_base_method gross_incl_allowances (was gross_incl_allowances), now verified: the engine reads it to derive the hourly rate of an event without one.<br>Supplement bands added: CONF_NOTTURNO, CONF_FESTIVO, CONF_DOMENICA, CONF_DOMENICA_AUTOSTRADE, CONF_RIPOSO.<br>Bands left out where the rate depends on facts the request does not carry or the text is unconfirmed; listed in the coverage note HOURLY RATE AND SUPPLEMENTS. |
| 2026-10-19 | claude-opus-5-5 (ai) | Leave accrual: the ferie twelfths and month rule, the hours of each permit bucket (ROL, ex festività or the pooled PAR), the new-hire ramps and the basis of the indemnity for the residual leave at termination, read on the text cited by each rule. An AI review: the extractor is also the verifier. | confirmed | The values stated are those of the quoted clauses; what the texts leave open (month fractions, termination divisors, schedules and shift patterns) is not modelled and is recorded in the coverage notes. |
| 2026-10-20 | claude-opus-5-5 (ai) | The pricing of the seniority increments matured before a change of level (Art. 205 - Scatti di anzianità). | corrected | Art. 205 - Scatti di anzianità (p. 153): the earlier increments are repriced at the new level when the next one matures: seniority_increments.on_promotion. |
| 2026-10-20 | claude-opus-5-5 (ai) | Whether the individual elements of the worker (superminimi, aumenti di merito, assegni ad personam) enter the hourly base of overtime and supplements (Art. 149 - Maggiorazione lavoro straordinario; Artt. 206 and 208). | corrected | Art. 149 - Maggiorazione lavoro straordinario; Artt. 206 and 208: individual elements hour only in the hourly base: work_rules.time_supplements.individual_elements. |
| 2026-10-31 | claude-opus-5-5 (ai) | The basis of the indemnity for the leave not taken at the end of the employment (work_rules.leave_rules.termination) read again in the cited text. | confirmed | Art. 159 - Chiarimento a verbale (p. 127): the indemnity of the ferie at the end of the employment is the retribuzione mensile di fatto divided by twenty-six, as recorded; the basis is now verified. |
| 2026-11-01 | claude-opus-5-5 (ai) | The indennità di cassa e maneggio denaro of Art. 218 (p. 158). | corrected | Art. 218 (p. 158): 5% of the paga base nazionale conglobata to the staff normally at the till with full responsibility for it: levels[*].fixed_allowances[IND_CASSA], role cassiere, one value per period of the base_salary. |
| 2026-11-01 | claude-opus-5-5 (ai) | The hourly divisors of the 42 and 45 hour weeks, Art. 211 - Quota oraria (p. 156). | corrected | Art. 211 - Quota oraria (p. 156): 168 for a normal week of 40 hours, 182 for 42, 195 for 45: work_rules.time_supplements.hourly_divisor_weekly_hours 40 and week_divisors 42/182, 45/195. |
| 2026-11-06 | claude-opus-5-5 (ai) | Apprentice seniority: artt. 53, 203 and 205 of the testo unico of 12 December 2019 (pp. 64, 152-153). | corrected | The apprentice is classified two then one level below with 'il conseguente trattamento economico'; 'il personale ha diritto a dieci scatti triennali' of fixed amounts per level, counting seniority 'dal giorno in cui il lavoratore è entrato a far parte dell'azienda, quali che siano le mansioni': the increments of the level the apprentice is paid at. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 69 of the testo unico 12 dicembre 2019 and the agreement of 2016 it incorporates. Final encoding (dual_apprenticeship JSON) checked against the PDFs by a separate model session (.private flv2). | confirmed | The percentages and the halves of the third level match; the year is read as the contract year and the 10% training share on the qualified-worker pay, which art. 69 and the 2016 agreement do not define.<br>Ambiguous in the text, kept as read: the base of the 10% training share ('di quella che gli sarebbe dovuta'). |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 191 (PDF p. 145, text layer). | confirmed | Art. 191: the festività in a sickness or injury are topped up to 100% of the pay, net of the INPS and INAIL indemnity: sickness_rules.holiday rate 1; the injury part stays a limitation. |
| 2026-11-08 | claude-opus-5-5 (ai) | Holiday pay during work injury, including the applicable holiday calendar and the offset against statutory and contractual daily pay. | confirmed | Covered weekday holiday target reaches full daily pay after INAIL and ordinary CCNL integration; employer-specific holidays remain outside the national calendar. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 189 - Injury pay, ordinary injury integration and waiting days against the cached PDF. | corrected | The first three days following the injury are paid at 60%; the ordinary non-apprentice net-pay target is 90% on calendar days 5–20 (offsets 4–19) and 100% from day 21 (offset 20). Apprentices have different targets and are not distinguished by the injury model. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 189 against the injury integration bands, by a separate model session. | flagged | Confirmed the waiting days at 60%, the bands from the INAIL indemnity and the day mapping from the injury day.<br>Flagged, kept as limitations: the apprentice rates of 80% and 90% are not selected; the general bands apply to them. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 189 - Injury pay, PDF pp. 144-145: the integration targets of apprentices. | confirmed | The clause sets the targets of points 2) and 3) at 80% and 90% for apprentices; point 1) (60% for the waiting days) is unchanged.<br>Encoded as apprentice_bands at offsets 4 and 20, selected when the contract is an apprenticeship. |
| 2026-11-08 | claude-opus-5-5 (ai) | Local patron saint day in sickness and work injury holiday clauses. | confirmed | Art. 191 - Festività nel periodo di malattia o infortunio (p. 145): Ai sensi della Legge 31 marzo 1954, n. 90, per le festività cadenti nel periodo di malattia o infortunio, il lavoratore ha diritto ad un’indennità integrativa di quella a carico rispettivamente dell’INPS e dell’INAIL, da corrispondersi a carico del datore di lavoro, in modo da raggiungere complessivamente il 100% (cento per cento) della retribuzione di fatto di cui all’art. 208. The stated local patron saint day is covered when the target opts in; unstated days leave other holidays unchanged. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 191 and the patron saint holiday list, cached 2019 PDF p. 145. | confirmed | Sickness and injury holiday targets already include the stated patron saint day; the local holiday limitation is stale. |
| 2026-11-13 | claude-opus-5-5 (ai) | Art. 54 of the testo unico 2019 (printed and PDF p. 64), text layer; the renewal of 2024 (OCR of the signed scan) does not change it. | corrected | Added work_rules.apprentice_sickness_rules: carenza at 60% for six events a year, 60% of the gross pay on the days of a hospital stay, after the probation; the apprentices were paid no employer treatment before. |
| 2026-11-13 | gpt-6-sol (ai) | Apprentice sickness clause, its encoding and the engine change, against the signed text, by a separate model session. | flagged | Confirmed: source, page and sha256; the 2024 renewal does not list the article among those changed.<br>Confirmed: 60% carenza for six events a year, 60% of the gross pay on hospital-stay days, nothing in the probation, gross basis, 180 days in the calendar year; hand amounts of the Commercio test case recomputed.<br>Flagged and corrected in the same change: quotes made verbatim; a relapse takes the rank of its event; no carenza past the comporto; missing-fact issues raised only when the fact can change the pay; the limitation states the 50-point difference of the alternative reading.<br>Flagged, kept as limitation apprentice_hospital_share: the text does not settle whether the hospital 60% adds to the INPS indemnity or is the total. |
| 2026-11-13 | gpt-6-sol (ai) | Sunday overtime outside the weekly rest day against the overtime, Sunday-work and rest-day articles, by a separate model session. | confirmed | Confirmed: overtime 'nei giorni festivi o la domenica' is paid 30% also when the weekly rest falls on another day; the 'salvo' clause reserves rest-day work, at the same 30% with a compensatory rest.<br>Confirmed: the Sunday-work article sends Sunday overtime to this article, so the two 30% do not add up; night overtime stays at 50%, the premiums are not cumulative.<br>Flagged and corrected: a typo in the transformation and the paragraph label of the unnumbered texts. |
| 2026-11-13 | claude-opus-5-5 (ai) | Tables of the accordo integrativo 28/03/2024 (CNEL 20279, pp. 2-3) and protocollo aggiuntivo artt. 1, 14 of the TU 2019 (pp. 351-352, 358) | corrected | Added levels OV1 and OV2 of the operatori di vendita on their own ladder, six tables 2023-2027, and their seniority increments. |
| 2026-11-14 | claude-opus-5-5 (ai) | Artt. 206, 208, 214 and 215 of the Testo Unico 2019, PDF pp. 154-157. | confirmed | The provincial terzi elementi are frozen local amounts the national text does not print; the existing territorial second-level input carries them with the incidences of the normal pay, and provincial_pay_element removes the 2,07 national element. Closed the limitation, which asked for an input that exists. |
| 2026-11-14 | claude-opus-5-5 (ai) | Weekly threshold of the overtime band beyond the 48th hour. | corrected | OvertimeEvent.weekly_hours_before counts all the hours worked in the week: the 20% band 'eccedenti la 48a ora settimanale' starts at 48, not at 8 (which paid the 41st-48th hours at 20% instead of 15% when the caller stated the hours before). |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: none.shift_work. |
| 2026-11-28 | claude-opus-5-5 (ai) | The holiday clauses of sickness, injury and maternity against L. 260/1949 as amended by L. 151/2025: open or closed list of festività. | corrected | 4 October covered from 2026 by 2 holiday clauses that name the festività without a closed list. |
| 2026-11-28 | claude-opus-5-5 (ai) | The una tantum 2024-2025 of the renewal of 22 March 2024 (amounts, operatori di vendita, apprentices, readings of the months, the part time and the taxation) and the diaria of art. 179 of the Testo Unico. | corrected | The una tantum table read on the page image of p. 50 (300 dpi): the per-level amounts confirmed, the rows of the operatori di vendita (I categoria 165.20, II categoria 138.69) added for OV1 and OV2.<br>The apprentices take the amount 'riproporzionata in base al trattamento economico' of the CCNL of 12 December 2019: the amount of the level art. 53 pays them, read in the run of the installment.<br>The clause reduces the una tantum for the unpaid absences, the part time and the agreed reductions of the covered period: the engine took off none and reduced by the hours of the run; it now takes the full-time months lost from the caller and pays none while they are not stated.<br>The una tantum was derived and unverified: verified, with the readings of art. 204 (15 days make a month) and of p. 50.<br>Travel: art. 179 sets twice the daily quota of the retribuzione di fatto (art. 210: over 26), a third less without the overnight stay, 10% less over a month or for habitual travel; not amended by the 2024 texts.<br>Left as stated in the provenance: the absorption of the advances paid from 1 January 2022 'a titolo di futuri aumenti contrattuali', an amount of the employer the engine has no input for. |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis, apprentice_hospital_share. | corrected | The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).<br>The 60% of the gross pay on the days of a hospital stay is paid on top of the INPS indemnity ('oltre a quanto previsto dalla legislazione vigente', maintainer decision of 2026-12-05). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The note named the engine limitation dual_apprenticeship_contributions, resolved: it now states the INPS contributions the engine applies to first- and third-level apprentices (INPS circ. 108/2018 par. 3.4).<br>The notice note named the resolved limitation notice_indemnity_day_measure.<br>The sickness transformation called the exempt events of c. 3 unmodelled; they are an input (SicknessEpisode.short_absence_exempt).<br>Source 1 called the 2024 una tantum unmodelled; it is parameters.una_tantum UT_2024_2025. The 2022 protocol una tantum (source 3) is still not modelled. |
| 2026-12-13 | gpt-6-sol (ai) | Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked. | corrected | - R1 — MATCH: 5% base-pay cash allowances; OV absence not proof of disqualification. - R2 — MATCH: 42h/182 and 45h/195. - R3 — UNVERIFIABLE in part: apprentice-level payment and promotion interpretation not explicit; other seniority values MATCH. - R4 — MATCH for 100% less INPS; weekday/Sunday and comporto restrictions UNVERIFIABLE. - R5 — MATCH for 100% less INAIL/ordinary payment; weekday/Sunday and 4 October extension UNVERIFIABLE. - R6 — MATCH for 60/90/100 and day offsets; injury-day pay and INAIL condition not encoded in checked fields. - R7 — MATCH: apprentice 80% from day 5, 90% from day 21. - R8 — MATCH: workplace patron is an art. 154 holiday under art. 191. - R9 — MATCH for patron; 4 October statutory and Sunday restrictions UNVERIFIABLE here. - R10 — MATCH for express apprentice sickness amounts, duration/probation; INPS stacking, year interpretation, holiday exclusion UNVERIFIABLE. - R11 — MATCH: both operator pay series and €15.50/€14.46 increments; model start not original effective date. - R12 — MATCH for provincial/national third-element rules; actual provincial figures UNVERIFIABLE. - R13 — MATCH: beyond weekly hour 48 → 20%, hours 41–48 → 15%. - R14 — MATCH for renewal's table/installments, contractual reductions and diaria; apprentice timing and separate-taxation legal claim UNVERIFIABLE. - R15 — MATCH for corrected provenance of renewal and sickness; INPS-l<br>Corrected: note 18 said the 182 and 195 divisors were not derived; they are (week_divisors). Unverifiable items concern statute details outside the CCNL, not its values.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 19 to 14, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes, coverage.notes.21.text, meta.sources.1.title, work_rules.notice.provenance.note, work_rules.sickness_rules.provenance.transformation). With them go 4 of the 15 ids of rechecks, whose list the entry no longer covers: 2026-11-08-ai-terziario-confesercenti-injury-integration, 2026-11-14-ai-provincial-elements, 2026-11-28-ai-confesercenti-close, 2026-12-10-ai-terziario-confesercenti-stale-notes. |
| 2026-12-22 | claude-opus-5-6 (ai) | Fon.Te. enrolment fee: the fund's operating instructions of 28 November 2025 (p. 11) against Allegato 10 point 4 of the Testo Unico of 12 December 2019 (PDF p. 226). | corrected | The enrolment fee of Fon.Te., 11.88 EUR of the employer and 3.62 of the worker, was not modelled; the fund's current instructions confirm the split of the 1997 protocol in euro. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: Art. 154 - Festività; Art. 210 - Quota giornaliera, PDF p. 124, 155. | corrected | Art. 154 lists 'la solennità del Patrono del luogo ove si svolge il lavoro' among the festività infrasettimanali and pays 'una delle festività sopra elencate' on a Sunday a daily quota; art. 210, divisor 26. The list does not name 4 October. |
| 2026-12-23 | claude-opus-5-6 (ai) | The month served in part of the ferie and of the permits: Art. 204, PDF p. 152, and the clause of the permits, PDF p. 126 (page images). | corrected | Art. 204 counts as a whole month a fraction of 15 days or more 'a tutti gli effetti contrattuali': the file left it open or asked for a month served whole. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holiday falling in a sickness: Art. 191 (p. 145). | corrected | The holiday was measured on the net pay as the ordinary days of art. 187; Art. 191 says 'retribuzione di fatto', without 'netta'. |
| 2026-12-23 | claude-opus-5-6 (ai) | 4 October among the holidays: art. 157 of the definitive text of 27 February 2026, PDF pp. 119-120 (page images). | corrected | Art. 157 lists 4 October among the national holidays: its Sunday was missing.<br>OPEN: the rest of the text of 2026, with its articles renumbered, was not read. |
| 2026-12-23 | claude-opus-5-6 (ai) | The definitive text of 27 February 2026 read whole on the page images (423 pages, no text layer), and every rule of the file read again in it: arts. 1-261 (pp. 1-172), the tables (pp. 333-336), protocols 1 to 4 (pp. 337-360) and the agreement of 31 October 2024 on the parafarmacie (p. 255). Pages 173-328 and 353-423, the annexes and the training profiles, were read at a low resolution (45 dpi), but for p. 255. | corrected | The articles are renumbered: every citation of the text of 12 December 2019 now names the article and the page of the text of 2026. No amount already in the file changes.<br>Missing: the 90 days more of the leave for the victims of gender violence (art. 17, in force from the renewal of 22 March 2024 as art. 16 bis).<br>Missing: the 35% of the supplementary hours (art. 96), the 1.5% and 36.5% of the elastic clauses and their yearly allowance (art. 97).<br>Missing: the apprentice farmacista di parafarmacia, paid at the second level for the 36 months (agreement of 31 October 2024, p. 255).<br>Missing: the holidays in the maternity and parental leave at 100% of the daily quota (art. 204) and the top-up of art. 201.<br>OPEN: pages 173-328 and 353-423 were read at a low resolution: an independent recheck should take them first.<br>OPEN: the parental leave counts for the ferie and the 13th from 13 August 2022 by law (art. 34 c. 5 D.Lgs. 151/2001), 'salvo quanto diversamente previsto dalla contrattazione collettiva', while art. 198 of the text of 12 December 2019 still left them out: the file reads the months whole (general criterion); on the other reading a month of parental leave before 27 February 2026 would lose its share of ferie, 13th and 14th. Art. 202 of this text counts them, and the permessi from 1 March 2026. The first year the engine computes is 2026, so only January and February 2026 are open to the other reading. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 210 with its Chiarimento a verbale and 235 of the 2019 text, arts. 214 and 239 of the text of 27 February 2026 (OCR of the scan), on the deduction of an unpaid absence past half of the month. | corrected | An unpaid absence of 1 to 20 July 2026 (17 working days) deducted 1,134.56 EUR at the 4th level, one quota less than the days: the clause deducts 17/26, 1,205.47 EUR.<br>The text of 2026 repeats the two clauses with other numbers. That art. 235 holds for the justified absences too rests on art. 210 and is declared.<br>The note took the pay of the day worked from the clause: it is our reading, from art. 36 Cost. and art. 2094 c.c., and the note now says so. The clause taken alone deducts 26/26 for 26 days of absence. No amount changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 113 and 115 (pp. 73-82) of the definitive text of 27 February 2026, read on the page images: the category each level admits. | corrected | Levels III to VII were reserved to the impiegati: an operaio was refused, and one whose category was not stated was taken for an impiegato, with the INPS sickness base and the recall to arms of an impiegato. |
| 2026-12-23 | claude-opus-5-6 (ai) | Protocol 1 for the operatori di vendita (arts. 1-22, pp. 337-346), arts. 24, 46, 50, 53, 57, 106-108, 129, 149, 161-162 and 253 of the definitive text of 27 February 2026, read on the page images. | corrected | Wrong: the indemnity of the ferie not taken entered the TFR base, against art. 253.<br>Wrong: a quadro was paid the weekday overtime and the hour of the Sunday overtime, against arts. 129 and 149.<br>Missing: the sickness, injury, notice, permits and fines of the operatori di vendita, who had the general rules or none.<br>Wrong: an apprentice to level VI was paid at VII for all the 24 months, not for the first half (art. 54).<br>Missing: the ROL of an apprentice followed the ramp of a new hire, not the halves of art. 53, and a suspension over 30 days did not move the end of the training (art. 50).<br>Missing: the apprentices and the operatori di vendita in the ASTER fund, and the element of an omitted fund in the retribuzione di fatto.<br>OPEN: the rate of the employer for the CO.RE.SI. (art. 46) is blank in the text. |
| 2026-12-23 | claude-opus-5-6 (ai) | The pay table of every level split into the paga base conglobata, the contingenza, the indennità di funzione of the quadri and the altri elementi of level VII; arts. 210, 211 and 216 of the text of 2026 and the signed tables of 28 March 2024. | corrected | The base salary held the contingenza and the other elements of the row, which art. 210 lists apart: the totals do not change.<br>Wrong: the EBT rates of a quadro and of level VII counted the indennità di funzione and the 5.16, which are neither paga base nor contingenza (art. 24).<br>The paga base of each level and month from 1 April 2023 is the one of Commercio Confcommercio, whose tables print the same amounts. |
| 2026-12-23 | claude-opus-5-6 (ai) | Protocols 2 (agenzie di scommessa, pp. 349-352), 3 (sosta e parcheggi, pp. 353-355) and 4 (agenti immobiliari ANAMA, pp. 355-360) and art. 133 (p. 109) of the definitive text of 27 February 2026, read clearly on the page images. | corrected | Missing: the sub-sectors agenzie_scommesse, sosta_parcheggi, agenti_immobiliari and distribuzione_carburanti_autostradale; an employer naming one was refused.<br>Missing: the scatti, the sickness and the thirty days of ferie of the betting workers hired before 2000.<br>Out of the engine: the two ad personam amounts of protocol 2 (arts. 4 and 7), which the caller states as an individual element. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 152 (p. 117), 154 (pp. 117-118), 164 (p. 123), 221 (p. 152), 224 and 225 (p. 153) and protocol 1, nota a verbale and arts. 15 and 16 (pp. 337, 344-345) of the definitive text of 27 February 2026, read clearly on the page images. | corrected | Missing: the monthly minimum of 105% of the staff paid by commission; a stated fixed part was refused.<br>The night 15% of art. 154 left out the individual elements: the clause is on the retribuzione di fatto of art. 212.<br>Missing: the average commissions in the tredicesima, the quattordicesima, the ferie, the permits, the overtime, the notice and the paid absences. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 130 (p. 107), 146 (p. 114), 183 to 187 (pp. 132-134) and protocol 1 arts. 10 and 11 (pp. 340-341) of the definitive text of 27 February 2026, read clearly on the page images. | corrected | The staff of the goods and furniture transport was paid the diaria of art. 183 in place of the flat share of arts. 184 and 185.<br>The operatori di vendita were paid the diaria of art. 183, which leaves them out, when the event states no amount.<br>Missing: half of the diaria fissa in the pay, two fifths of it for a day not travelled, the days of a transfer and the family of art. 186. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 50, 81, 88, 89, 95, 169, 174, 182, 190 to 198, 214, 215, 225, 233, 239, 240, 253, 256 and 261 of the definitive text of 27 February 2026, read clearly on the page images. | corrected | The top-up of an injury and the ratei of the extra months went on past day 180, against art. 193.<br>Missing: the sixty paid days of a serious illness, the comporto of a vertical part time, the hours of absence at the hourly quota, the hours of study, the recall to arms, the board of a live-in worker, the notice of an apprentice and the early end of a notice, Fon.Te. of the support contract, the offset of the 14th. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 55, 90 to 94, 99, 100, 106 to 108, 111, 133, 136 to 138, 160, 161, 162, 171, 173, 193, 202, 203, 215 and 242 of the definitive text of 27 February 2026, read clearly on the page images (pp. 52, 65, 67-71, 73, 109-111, 120-122, 124-126, 138, 142-143, 149, 159-160). | corrected | The weeks of 38 and 39 hours had no hourly divisor: the overtime, the night work and the hours of absence of those workers were refused.<br>The 10% of a Sunday at a motorway fuel station asked for a role of the worker: an employer that stated the sub-sector paid the 30%. |
| 2026-12-23 | claude-opus-5-6 (ai) | The overtime of the managers below quadro: arts. 115 and 149 (p. 74-75, 115). | corrected | The gerenti, capi ufficio and capi reparto of levels I and II had the weekday overtime and the Sunday hour the clause does not owe them. |
| 2026-12-23 | claude-opus-5-6 (ai) | The union dues: Art. 35 - Trattenuta contributi sindacali (p. 39). | corrected | A signed delegation withheld nothing and the run did not say so. |
| 2026-12-23 | claude-opus-5-6 (ai) | The interest of a TFR paid late and the conventional seniority of the notice. | corrected | Added: the interest of art. 255 on a TFR paid after 45 days, at the official rate the caller states plus two points.<br>Added: the conventional seniority of Allegato 6 (p. 206), at most 36 months, in the notice of a dismissal.<br>OPEN: the text names the 'tasso ufficiale di sconto', abolished; D.Lgs. 213/1998 art. 2 covers five years from 1999 and the act after it was not read. |
| 2026-12-23 | claude-opus-5-6 (ai) | Allegato 4 (p. 203), sickness in the provinces of Trieste and Gorizia for the workers in service on 1 October 1976, read on the page image at 110 dpi. | corrected | The two cohorts were not in the file: these workers had the general rule of arts. 190 and 191, 75% of the net pay on days 4 to 20 and nothing past the 180th day. |
| 2026-12-23 | claude-opus-5-6 (ai) | Annexed apprenticeship protocols of the text of 2026: operatori di vendita (pp. 310-311), revisione legale (pp. 313-316), consulenza specialistica (pp. 321-322, 330) and art. 70 (pp. 57-58), read on the page images at 80 dpi. | corrected | The apprentice of the operatori di vendita had no track, so the run was refused: added for the two categories.<br>The two-year apprentice of consulenza specialistica, at the third level throughout, had only the 36 and 48-month tracks: added.<br>Art. 5 of the protocol on the revisione legale gives its apprentices the sickness pay of the qualified workers: the two tracks were missing and are added with it. |
| 2026-12-23 | claude-opus-5-6 (ai) | Whether the cash allowance belongs to a common job of the level. | corrected | Art. 222 (p. 152): who is 'normalmente adibito ad operazioni di cassa con carattere di continuità'. The job lists name the cassiere principale at level II (p. 75), sellers who take the payments at level III (pp. 76-77), the cassiere comune at level IV (p. 78) and the 'funzioni di incasso' at level V (p. 81). The block stays there, and at level VI: it has the pompista 'senza responsabilità di cassa' (p. 82), and the sister text of Confcommercio a 'portapacchi con o senza facoltà di esazione', not looked for here.<br>At the levels Q, I, VII a run without the roles has a notice in place of a block. No amount changes. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 89, 157, 190 to 192, 196, 197 and 201 of the text of 27 February 2026 (pp. 64, 119-120, 136-141), read on the page images, each compared with the words of the same article of the CCNL of Confcommercio, whose rules they now share; Cass. 20 February 2023 n. 5288, point 29. | corrected | The clauses are word for word those of Confcommercio; the ruling is on that CCNL and is applied here because the words of art. 190 are the same.<br>Wrong: the 180 days started again on 1 January. Level IV, ill without a break from 1 September 2025: the top-up is paid to 27 February 2026 and no longer to 29 June, 1,925.86 less.<br>Wrong: an illness INPS denies kept the top-up from the fourth day, 140.23 at level IV from 2 to 13 March 2026. Art. 191 does not owe it.<br>Wrong: a holiday on a Sunday was paid in a disciplinary suspension, in an unjustified absence or in another absence imputable to the worker, 142.92 at level IV for 1 November 2026. Art. 157 owes nothing.<br>Missing: the sixty paid days of a serious illness (art. 197) and the comporto of a vertical part time (art. 89).<br>Wrong: the top-up of the maternity stopped at 150 days, and the clause covers five calendar months: 0.26 more in June 2026 for a leave from 10 January.<br>Missing: the runs from October 2027 did not say that the indennità di vacanza contrattuale of art. 4 may be due. |
| 2026-12-24 | claude-opus-5-6 (ai) | Arts. 106 (p. 70) and 140 to 143 (pp. 111-113), and arts. 15 and 17 of the protocol of the operatori di vendita (pp. 344-345), on the page images against the same articles of the Commercio text; the comporto of the workers of Trieste and Gorizia. | corrected | The words are those of the Commercio text: the readings are the same.<br>Missing: the permits of the weeks of flexibility, 45 or 70 minutes a week, outside the property agencies.<br>Missing: the 30 euro of a firm that first joins ASTER.<br>Wrong: the 13th and the 14th of an operatore ran on past the comporto; art. 17 of the protocol stops them.<br>Wrong: the fine caps of an operatore left the commissions out. OV1 with 1,000.00 of average commissions: a tenth of a day is 10.45 and not 6.60.<br>Wrong: the 180 and 270 days of Trieste and Gorizia started again on 1 January; they are those of the last 365, as in art. 190 (Cass. 5288/2023, applied because the clause is word for word that of Commercio).<br>Wrong: a month of 2026 wholly in an unpaid leave charged the firm 13.00 for ASTER and 1.30 of solidarity. The FAQ of the fund says its Regolamento suspends the contribution: nothing is due. |
| 2026-12-24 | gpt-6-sol (ai) | Recheck by a separate model. First reading, 23 December, in eight parts over the 412 pages of the body: every clause with an amount, a date or a scope listed from the page images before the file was opened; only that first list is counted here, with the table of apprenticeship durations, the protocols of the revisione legale and of the consulenza, the relocation and the gender violence it covers. Second reading, 24 December, in four parts on 94 page images with names, signatures and initials masked, open questions, without the file or our answers: 1. arts. 54 to 55, 88 to 89, 157, 190 to 204, 214, 239 to 242 and Allegato 4 (Trieste and Gorizia); 2. arts. 24, 35, 46, 50 to 58, 70, 81, 106 to 111, 217 to 225, 233, 252 to 256; 3. arts. 115, 129, 136 to 171, 174, 182 to 186, 209 to 215; 4. the pay tables of 28 March 2024 and of 2017, arts. 113 and 115, the protocols of the estate agents, of the parking, of the betting agencies and of the operatori di vendita. A fifth part read the joining fee of Fon.Te. in the instructions of the fund. Each answer was compared with the file, and read again on the page where it differed, by the process that keeps this file. | corrected | No value differs. The 60 rows of the six pay tables, compared by program, agree to the cent.<br>Corrected, no amount moves: two notes of the coverage still said that the base salary is the 'Totale mensile' column and that the second half of an apprenticeship to level VI is paid at level VII; the data already had the 'Paga base' column and level VI.<br>A quote of the first reading, art. 106 'o con contratto a tempo determinato', is not on the page (p. 69, image): the enrolment in ASTER is of the permanent workers.<br>The text is silent or ambiguous where the file declares its reading: the 180 days of 'un anno solare' (art. 190), the top-up when INPS pays nothing in the carenza (art. 191), the workers of Trieste and Gorizia hired again (Allegato 4), the use of the value of the board and lodging (art. 233), the commissions in the day of pay of a fine (protocol 1 arts. 7, 15 and 22), the overtime of an estate agent on a Sunday, which art. 8 of protocol 4 does not name (30% as a festivo, L. 260/1949).<br>Not in the text: the amount of the contribution of the quadri due once at the enrolment (art. 108 only raises it by 38 euro), the rate of the employer for CO.RE.SI. (art. 46).<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 39 to 36, out go what the packets of this file read in part or not at all and what is no value of a source (coverage.notes, dual_apprenticeship, parameters.health_funds). With them go 6 of the 22 ids of rechecks, whose list the entry no longer covers: 2026-12-23-ai-terziario-confesercenti-2026-text, 2026-12-23-ai-terziario-confesercenti-operators-tfr, 2026-12-23-ai-terziario-confesercenti-paga-base, 2026-12-23-ai-terziario-confesercenti-frequent-events, 2026-12-24-ai-terziario-confesercenti-sickness-year, 2026-12-24-ai-terziario-confesercenti-whole-text. |
| 2026-12-24 | claude-opus-5-6 (ai) | Art. 92, Ferie (tempo parziale), PDF page 78: the pay of the ferie of a part-time worker whose hours have changed. | corrected | The ferie matured at one working time and taken or paid at another took the pay in force. They now take the hours of the months they matured in.<br>The sales operators follow the same clause: art. 8 of their protocol, PDF p. 354. |
| 2026-12-24 | gpt-6-sol (ai) | How the ferie of a part-time worker are paid when the hours have changed, on the text of the clause alone, without the data nor our reading. | confirmed | MATCH: the pay follows the ordinary hours of the period the leave accrued in, not those of the day it is taken; ten days accrued at 20 hours and taken at 30 of 40 are paid at 20.<br>The text sets no limit to the current year and does not speak of permits nor of the indemnity at the end.<br>AMBIGUOUS in the text: whether a worker who was, or is now, at full time is covered. The file keeps the reading that pays more in both cases, declared in the rule.<br>MATCH, asked apart on art. 8 of the protocol: the rule holds for a part-time sales operator, and nothing in their weekly work is against it. |
| 2026-12-24 | claude-opus-5-6 (ai) | The months the quattordicesima accrues over, Art. 225 - Quattordicesima mensilità, p. 153 (page image). | corrected | Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the clause by a separate model on the OCR text of p. 153 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading. | confirmed | MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.<br>MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.<br>A second reading it gives: 'suddetta data' may be the 30 June of the pay instead of the 1 July of the payment, and the twelve months are July to June on both.<br>Difference on the count, outside the months checked: from this page alone ('mesi interi di servizio prestato') it leaves March out and gives 3/12 to the worker hired on 17 March 2026; the file counts March, 4/12, on the rule of the fractions of 15 days (p. 146, 153), which it was not shown. |
| 2026-12-24 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | An absence of eight hours of one date without AbsenceEvent.working_days stops at the 1/26: 70.12 at level IV in April 2026, not 86.81.<br>Declared as our reading: no clause stops the hours of a date at the day; the other reading and its amount are in the note of the rule. |
| 2026-12-25 | claude-opus-5-6 (ai) | The 13th, the 14th and the paid permits in the periods without pay: arts. 161, 193, 208, 224 and 225 and art. 6 of the protocol (text of 27 February 2026, PDF pp. 121, 138, 146, 153 and 339). | corrected | April 2026 without pay, level IV, the minimum: 14th from 1,257.46 to 1,152.67, 13th from 1,292.46 to 1,184.76; the operatori di vendita from 1,187.00 to 1,088.08 and from 1,220.04 to 1,118.37; fifteen days paid keep the twelfth.<br>The same month gives no permit in place of 2.67 hours, and of 6.00 more for the operatori di vendita.<br>Art. 193: injured on 1 January 2026, July gives no permit in place of 6.00 and 2.67 hours, June the whole; the ferie of the law and the TFR go on (maintainer criterion). |
| 2026-12-25 | gpt-6-sol (ai) | Arts. 161, 193, 208, 224 and 225 and art. 6 of the protocol (text of 27 February 2026, PDF pp. 121, 138, 146, 153 and 339), on the text of the pages, without this file nor its answers. | flagged | Confirmed: eleven twelfths of the 13th and of the 14th and eleven months of permits for a month without pay; nothing lost for a day; no permit, 13th or 14th matures after day 180 of an injury; the words decide, not a choice of the parties.<br>OPEN: a leave to the 15th of April. The pages given to the reader do not hold art. 208 (PDF p. 146), and by their words alone the reader prefers a month lost; the file keeps the month with fifteen days, by art. 208, which the notes to arts. 224 and 225 name.<br>OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay.<br>OPEN: the reader sees a second measure for the 13th and the 14th, less supported where a rule on the month is written: a share of the days, 1,150 of 1,200 for a leave from the 1st to the 15th of April and 1,196.67 for a day. The file counts by month, as the clauses of these texts on the fractions of the month say. |
| 2026-12-26 | claude-opus-5-6 (ai) | The clauses where the agreement differs from Commercio Confcommercio with no difference in the text, read on the page images before the agreement goes to production. | corrected | The cash allowance is 5% of the paga base (art. 222, p. 152), so the renewal raises it with the minimo: its share joins the increment taxed at 5% (Agenzia delle Entrate circ. 2/E of 24 February 2026, p. 5). Level IV, cashier, prior-year income of 25,000 EUR: net of January 2026 from 1,604.35 to 1,606.29, of November from 1,726.36 to 1,728.77, of the thirteenth from 1,337.89 to 1,339.42.<br>Declared, with no change of the pay: in a vertical part time by the week a waiting day of sickness or injury without work due is neither taken off nor paid.<br>Overtime at night on a holiday was refused. Art. 152 (p. 117): the 30% and the 50% 'non sono cumulabili tra loro'; the higher is taken, 16.28 an hour at level IV with two increments, a declared reading. At night on a Sunday the file already paid the 50%: the amount is the same, and now has the band it cites.<br>The holiday in an injury is on the gross pay as in a sickness (art. 195, p. 139): the file now says it, the amounts were already so. |
| 2026-12-26 | gpt-6-sol (ai) | Blind reading by a separate model of the clauses changed since the last recheck (cash allowance and increases, hours and days of absence, holidays in a sickness or an injury, sickness, injury, TFR base), on the page images alone, initials cut away. It saw neither our data nor our reading. | confirmed | MATCH: the cash allowance, 5% of the paga base alone, without contingenza, third element and increments; 1.75 more at level IV with each increase of 35.00, 8.50 from before 1 April 2024 to 1 November 2026; no exclusion from the thirteenth and the fourteenth is printed. High confidence.<br>MATCH: an hour late is 1/168 of the month, a day of absence 1/26: 10.24 and 66.15 on 1,720.00. That three or eight hours of absence follow the hour is our reading (medium), and that they stop at the price of the day too: no clause caps them, eight hours are 81.90 or 66.15. Both are declared in the file.<br>MATCH: a holiday in a sickness or in an injury reaches 100% of the retribuzione di fatto, the same words for the two causes and no 'netta', which the integration of the injury has instead. High confidence.<br>MATCH: sickness at 100%, 66% and 50% by the event for the first three days, 75% to the 20th, 100% from the 21st, of the net daily pay, the apprentices left out. High confidence. NOT STATED for the reader: the waiting days with no work due of a vertical part-timer. It leaves open 66% of a day for each, which it calls the reading for the worker; nothing for a day with no work due; a share by the schedule. The file keeps the monthly pay whole and pays nothing more: at the 66% on top a third illness of a level V, Thursday to Sunday, would have three days more.<br>MATCH: injury at 60%, 90% from the 5th to the 20th day, 100% from the 21st, 80% and 90% for the apprentices, nothing matured after the 180th. OPEN for the reader: the 60% of the apprentices in the first three days, which the file pays (art. 73 D.P.R. 1124/1965 owes it to every worker), and which of the three days count for who works some days of the week, declared in the file.<br>MATCH: the sums out of the TFR base, and the pay of the normal work in place of the indemnities of INPS and INAIL. OPEN for the reader (medium): that the commissions of the days away are in it; the file takes them in, the reading for the worker, since they are part of the pay the worker 'avrebbe avuto diritto' to.<br>OPEN for the reader (moderate): which premium is due at night on a holiday, the two not being cumulable; 13.15 or 15.18 an hour on 1,700.00. The file takes the 50%, the reading for the worker. It was asked about a holiday that is not a Sunday; the clause names the two together ('nei giorni festivi o la domenica').<br>The payslip of March 2026 at level VI was computed by another payroll program on its Commercio Confcommercio table, equal to this agreement at that level and date: base salary, gross and TFR are the same to the cent, the other differences are in the validation packet. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: confesercenti parts 1 to 5 (5 packets, 59 questions; blind); confesercenti-recheck, 23 December (8 packets, 48 questions; the pages first and the clauses written down, then our values in view, to compare); confesercenti with dmo (overtime, sickness) (3 packets, 10 questions; blind); sickness of the tourism firms (5 packets, 32 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. Added at 11:29: a blind reading on the parental leave by the hour. | corrected | parameters.health_funds, CO.RE.SI., not settled in one part: the 0.10% of the worker was read; the rate of the employer is not printed and is 0 in the file, declared.<br>parameters.health_funds, CO.RE.SI.: one report leaves the paid overtime out of the base of the 0.10% (0.12 a month in its example). OPEN.<br>work_rules.time_supplements: the reader defines the managers without overtime by their duties and not by levels I and II: at another level an hour of overtime is due for each hour. The rule of the file says so.<br>Readings that the second model contradicts and the file keeps, declared; open: note 7: apprentices' one-off 'riproporzionata in base al trattamento economico': the file takes the amount of the level paid at the instalment; note 19: the text says permits 'potranno essere fruiti' by 30 June; that the rest is paid in June is a reading.<br>The second model contradicts these notes; read again on the page, the file is right: note 13: art. 212 counts the provincial third elements in the pay; note 24: premium_on_actual_pay is true in the file: both bases are there.<br>Words corrected on 26 December 2026, no value changed: note 0: Table I is in force from August 2017; January 2020 changes the totals by cents; meta.sources.1.title: as S1.<br>Names of earlier entries that the file no longer has, listed here under the current one: work_rules.leave_rules.permits (was work_rules.leave_rules.permits.ex_festivita.month_credit, work_rules.leave_rules.permits.rol.month_credit).<br>Every note was read: a reading of ours counts as read when the second model had the clause and said whether its words allow it.<br>Note 21: the 60% of a hospital stay on top of the INPS indemnity is a reading; the words do not say whether 60% is the whole. OPEN: 50 points of the gross daily pay on days 4 to 20.<br>meta.sources[1].title: the page has the base salaries under the date of 1 August 2017 and gives new totals alone from 1 January 2020; January 2020 as their first day is a choice of the file.<br>'parameters' and 'work_rules' are listed whole: on 23 December the reader compared every encoded clause with its page, part by part, and later packets read the rest.<br>work_rules.parental_hourly: art. 202 has no rule by the hour, and INPS circular 152/2015 gives then half of the average day, the same as the file. That circular calls the rule experimental for 2015 alone; that it is in force today is on none of the pages read. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `OV1` | Operatore di vendita di I categoria | € 1,257.80 | 2027-02-01 |
| `OV2` | Operatore di vendita di II categoria | € 1,054.40 | 2027-02-01 |
| `Q` | Senior Manager (Quadro) | € 2,313.29 | 2027-02-01 |
| `I` | First Level | € 2,083.84 | 2027-02-01 |
| `II` | Second Level | € 1,802.50 | 2027-02-01 |
| `III` | Third Level | € 1,540.66 | 2027-02-01 |
| `IV` | Fourth Level | € 1,332.46 | 2027-02-01 |
| `V` | Fifth Level | € 1,203.83 | 2027-02-01 |
| `VI` | Sixth Level | € 1,080.77 | 2027-02-01 |
| `VII` | Seventh Level | € 925.31 | 2027-02-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 10 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 25.46 |
| `I` | € 24.84 |
| `II` | € 22.83 |
| `III` | € 21.95 |
| `IV` | € 20.66 |
| `V` | € 20.30 |
| `VI` | € 19.73 |
| `VII` | € 19.47 |
| `OV1` | € 15.50 |
| `OV2` | € 14.46 |

## Apprenticeship

**standard** (type: `under_classification`)  
Destination levels: `II`, `III`, `IV`, `V`  
under-level: `1`

**sesto-livello** (type: `under_classification`)  
Destination levels: `VI`

**tabella_b_48_mesi** (type: `under_classification`)  
Destination levels: `II`, `III`  
under-level: `1`

**tabella_b_42_mesi** (type: `under_classification`)  
Destination levels: `IV`  
under-level: `1`

**farmacista_parafarmacia** (type: `under_classification`)  
Destination levels: `II`

**operatori_vendita_1** (type: `under_classification`)  
Destination levels: `OV1`

**operatori_vendita_2** (type: `under_classification`)  
Destination levels: `OV2`

**revisione_legale_24_mesi** (type: `under_classification`)  
Destination levels: `II`  
under-level: `1`

**revisione_legale_36_mesi** (type: `under_classification`)  
Destination levels: `II`  
under-level: `1`

**consulenza_24_mesi** (type: `under_classification`)  
Destination levels: `II`  
under-level: `1`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "terziario-confesercenti/cashier_allowance · base_salary · impact yes · resolved"
    Art. 222: the indennità di cassa e maneggio denaro of 5%.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: every level carries IND_CASSA, 5% of its paga base nazionale conglobata, for the role cassiere of Employment.roles.

!!! note "terziario-confesercenti/long_week_divisors · base_salary · impact yes · resolved"
    Art. 215: the hourly divisors 182 and 195 of the 42 and 45 hour weeks.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: work_rules.time_supplements.week_divisors holds 182 and 195, read for an employment whose full_time_weekly_hours is 42 or 45.

!!! note "terziario-confesercenti/permit_deadline_payout · leave · impact yes · resolved"
    LEAVE, DEADLINE (Art. 161): the permits not taken within the year of accrual are paid with the December pay, or carried and paid with the June pay of the next year for what is left, as the employer states in EmployerProfile.permit_carryover.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: leave_rules.permit_deadline with the employer fact permit_carryover, read on 2026-11-06.

!!! warning "terziario-confesercenti/vacancy_allowance_2027 · base_salary · impact yes · awaiting_publication"
    INDENNITÀ DI VACANZA CONTRATTUALE (art. 4, pp. 17-18): the economic part of the CCNL expires on 31 March 2027 (art. 261), and the contract renews itself 'se non disdetto' six months before. Without a renewal, 'dopo un periodo di sei mesi dalla data di scadenza del CCNL', or from the platform when later, the worker is owed 'un elemento provvisorio della retribuzione (c.d. indennità di vacanza contrattuale), per quattordici mensilità', 30% of the forecast IPCA net of imported energy of the year on the minimi and the ex contingenza. The file holds neither a forecast for 2027 nor a renewal: the runs from 1 October 2027 do not have this element.

    **Applies when:** `base_salary` applies; from 2027-10-01.

    **Remediation:** Renewed by 30 September 2027: resolve it on the new text. Otherwise add the element of art. 4 from 1 October 2027 at 30% of the 2027 forecast.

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

!!! note "inps_minimum_extra_month · inps_employee · impact unknown · resolved"
    A thirteenth or a fourteenth paid by a run of its own is contributed on its pay, and the ordinary run of the same month is still raised to the minimum daily pay of D.L. 463/1983 art. 7 c. 1 when it is below it. No source found says for every employee whether the extra month counts toward the minimum of the month it is paid in. Reading not taken: it counts, as INPS circ. 196/1995 says for the Fondo Volo, so all or part of the raise of the ordinary run is not due and the contributions shown are too high. The same holds for the ratei paid with a month, by consent or at the end of the employment, for the leave left and for the notice indemnity: they are added to the month raised by itself, and the notice of the run states the base of the other reading (full-time workers who leave on 31 March 2026, at every level of every CCNL whose full month is below the minimum: from 0.09 to 38.81 euros for the worker, the most at level I1 of sistemazioni-idraulico-forestali-impiegati, and from 0.30 to 116.88 for the employer, the most at level VI of vigilanza-privata-federdat-gpg; in the files of tier production at most 26.00 and 81.17, at level 1 of autoscuole-unasca). Two texts lean toward the reading not taken for the ratei paid every month and do not settle it: the UniEmens technical document 4.33 of 29 September 2026, pp. 46 and 54, lets RetribTeorica, brought up to the minimum, hold the extra months already in the monthly pay, for the unemployment benefits; INAIL circ. 25/2026, p. 14, counts the extra months in the contractual hourly pay of a part-timer, compared with the hourly minimum, for the INAIL premium. The base of the run of the extra month is the same in both readings. Largest difference measured in 2026 (full time, no apprentices): sistemazioni-idraulico-forestali-impiegati level I1, June and December, 438 euros of base each, 38.72 for the worker and 112.26 for the employer.

    **Applies when:** `inps_employee` applies; the run takes the engine code path.

    **Remediation:** Closed as a declared reading, not by a source: general criterion for a silent text. The run of the extra month and the raised ordinary run carry the notice inps_minimum_base_extra_month, which does not block. An INPS text for every employee that counts the extra month in its month would lower the raise of the ordinary run. A run that adds pay to a month already paid by another run (an adjustment, a settlement after the last month) stays blocked, since there the reading can move the base of the run.

### Without monetary impact

!!! note ""
    Grade I and the quadri are not apprenticeship destinations: Art. 63 admits the professionalizzante for levels II-VI only.

!!! note ""
    Track sesto-livello: Art. 54 (last paragraph) sets level VII 'per la prima metà della durata' of a level VI apprenticeship and names no level for the second half: from month 13 the pay is that of level VI, the reading more favourable to the worker.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Testo Unico 27 febbraio 2026 (CNEL H012, 246163, sha256 e5d819cc...; scan without a text layer), the text every rule cites but the base salaries: its articles are renumbered from the Testo Unico of 12 December 2019. Its Tabelle (pp. 333-336) print the base salaries of this file. | cnel | 2026-10-19 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/246163) |
| Testo Unico 12 dicembre 2019 (sha256 18a2f10c...), the text before the one of 27 February 2026: Tabella I (p. 347), the base salaries in force from 1 August 2017, here from 1 January 2020. | altro | 2019-12-12 | [↗](https://www.confesercenti.it/wp-content/uploads/2023/01/CCNL_contratto-collettivo-nazionale.pdf) |
| Ipotesi di accordo 22 marzo 2024 (CNEL 20260, scansione firmata), validità 2023-04-01/2027-03-31. Art. 213 aumenti in 6 tranche (01/04/2023, 01/04/2024, 01/03/2025, 01/11/2025, 01/11/2026, 01/02/2027). Una tantum EUR 350 at level IV, reparametrised for every level, paid 175+175 with the July 2024 and July 2025 pay: parameters.una_tantum UT_2024_2025. | altro | 2024-03-22 | [↗](https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2024//20260.pdf) |
| Accordo integrativo 28 marzo 2024 (CNEL 20279, scansione firmata): Art. 213 increases with the rounding fixed and the official tabelle retributive 2023-2027 (pp. 2-3), the source of every 2023-2027 base_salary period. | altro | 2024-03-28 | [↗](https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2024//20279.pdf) |
| Protocollo straordinario 12 dicembre 2022 (CNEL 19967): acconto EUR 30 at level IV from 1 April 2023 (first 2023-2027 tranche) and una tantum EUR 350 at level IV (January and March 2023), not modelled. | altro | 2022-12-12 | [↗](https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2022//19967.pdf) |

??? note "Coverage notes"
    UNA TANTUM 2024-2025 (renewal of 22/03/2024, CNEL 20260, pp. 49-50): EUR 350 at level IV, two installments with the July 2024 and July 2025 pay (per installment Q 303.81 to VII 121.53, operatori di vendita 165.20 and 138.69), to the workers in force on 22/03/2024, in proportion to the months served from 1/1/2022 to 31/3/2023 less those lost to unpaid absences, part time and agreed reductions, outside the TFR: una tantum UT_2024_2025.
    
    UNA TANTUM 2024-2025, apprentices and operatori di vendita (renewal of 22/03/2024, p. 50): the operatori di vendita of the I and II categoria are owed their rows, 165.20 and 138.69 per installment (OV1, OV2); an apprentice the amount of the level the apprenticeship pays in the run of the installment (UnaTantum.apprentice_pay_level). The unpaid absences, part time and agreed reductions of hours of 1/1/2022-31/3/2023 come off the months served (Employment.una_tantum_reduced_months).
    
    Apprenticeship type b (professionalizzante). Durations (Art. 65): II-V 36 months, VI 24 months; half-period 18 and 12 months. The 42 and 48 month profiles of Art. 69 Tabella B are in the unmodelled note.
    
    TERZO ELEMENTO NAZIONALE (Art. 219, p. 151): EUR 2.07 a month due only in the provinces where no provincial third element is in force (Art. 218); paid when EmployerProfile.provincial_pay_element is false, left out with a missing_fact blocker when it is not stated.
    
    PROVINCIAL TERZI ELEMENTI (Art. 218 (p. 151)): the provincial elements 'in atto alla data del 30 giugno 1973 [...] rimangono ancora congelati' and are paid 'in aggiunta ai nuovi livelli retributivi', also to the workers hired after 31 January 1983. The national text prints no province and no amount: they are the frozen figures of each provincial agreement. The caller states them as a territorial second-level element (EmployerProfile.second_level_elements, agreement 'territorial', monthly amount, levels, dates), which enters the extra months and the TFR by default, as the normal and de facto pay of Artt. 210 and 212 (pp. 148-149) include the 'terzi elementi nazionali o provinciali ove esistenti'; with EmployerProfile.provincial_pay_element true the 2,07 national element of Art. 219 is left out.
    
    APPRENTICESHIP PROFILES OF TABELLA B (Art. 69): 48 months for the listed profiles ending at levels II and III (track tabella_b_48_mesi), 42 months for those ending at level IV (tabella_b_42_mesi), two levels below for the first half and one below for the second. An apprentice of levels II, III and IV states Apprentice.track: standard for the 36 months of the other profiles.
    
    The una tantum of the Protocollo 12/12/2022 (CNEL 19967, p. 2: EUR 200 + 150 at level IV with the January and March 2023 pay) is not in the file: both dates are past.
    
    LEAVE, WEEKLY SCHEDULE: a 39-hour full-time week absorbs 36 hours of ROL and a 38-hour week 16 hours of ex festività and 56 of ROL, read from Employment.full_time_weekly_hours. The grandi magazzini, magazzini a prezzo unico, supermercati alimentari, cash&carry and ipermercati (Art. 137, EmployerProfile.subsector 'grande_distribuzione') on a 38-hour average absorb instead the 56 hours of Art. 161 c. 3 and the 16 of c. 4 and keep the ex festività.
    
    FIRST- AND THIRD-LEVEL APPRENTICES (Art. 70): modelled in dual_apprenticeship (first level 50/50/65/70% of the qualified worker's pay by year of the contract, on the hours at the employer beyond those of the training plan, third level two then one level below the destination by half of the programme; training at the employer 10%, school hours unpaid). The INPS contributions of these apprentices are those of D.Lgs. 81/2015 artt. 43 and 45: a third-level apprentice pays those of the professionalising one, a first-level one the employer rate of INPS circ. 108/2018 par. 3.4 (5%, or the 1.5% and 3% of a firm with up to nine employees in the first two years), without NASpI, the 0.30% and the dismissal contribution.
    
    OPERATORI DI VENDITA (protocollo aggiuntivo art. 14, p. 342): ten three-year increments of 15,50 (I categoria) and 14,46 (II categoria) from 1 October 1986, the cadence and count of the other levels; levels OV1 and OV2, ladder operatori_vendita.
    
    HOURLY RATE AND SUPPLEMENTS (text of 2026, pp. 115-120 and 148-149, artt. 152-160, 210-215): without a caller value the engine derives the hourly base (the normale retribuzione of art. 210 over 168), the 15% on ordinary night hours from 22 to 6 (art. 154), the 30% on festività hours paid as straordinario festivo (art. 158 with art. 152), the 30% on ordinary Sunday hours (art. 156; 10% at the motorway fuel stations of art. 160, sub-sector distribuzione_carburanti_autostradale: EmployerProfile.subsector must be stated, without it the run pays the 30% with no notice) and the 30% on the hours of the weekly rest day (art. 159). Art. 158 also pays the festività hours themselves: the engine posts the hour and the 30%. Second-level agreements may replace the Sunday and night rules (art. 156). The divisor follows Employment.full_time_weekly_hours (week_divisors): 182 and 195 for 42 and 45 hours, 168 for 38 and 39 (arts. 136 to 138). Not derived: shift work, left to second-level bargaining.
    
    CONVENTIONAL SENIORITY (Allegato 6, art. 108 of the CCNL of 1994, p. 206): 'agli effetti del preavviso o della relativa indennità sostitutiva', one year for the war disabled, six months for each decoration or wound of war, six months for each year of campaign (three for a part 'superiori ad almeno sei mesi'), together up to thirty-six months. The caller states the sum as NoticeIndemnityEvent.conventional_seniority_months: the titles, declared at the hire on pain of loss, and their use once in a career are facts of the worker. DECLARED READING: they lengthen the notice the employer owes; the text does not say whether they lengthen that of a resignation too, which stays as it is (the reading more favourable to the worker).
    
    TFR PAID LATE (art. 255, p. 164): past 45 days from the end of the employment a run that pays the TFR has a notice that does not block, tfr_late_interest_rate_unstated, and posts the interest when the caller states TerminationTFREvent.official_rate; the caller leaves it out for a delay of the worker. The text leaves open the rate that stands for the tasso ufficiale di sconto today and the year of the count (365 days are taken).
    
    Base salary: Tabella I of the CCNL of 12 December 2019 (p. 347), printed as 'vigente dal 1° agosto 2017'. The file starts on 1 January 2020.
    
    Salary tables 2023-2027: the official tabelle retributive of the Accordo integrativo 28/03/2024 (CNEL 20279, pp. 2-3), which perfected the Art. 213 increases of the ipotesi 22/03/2024 (CNEL 20260) 'con la sistemazione degli arrotondamenti' (p. 1). Tranches 01/04/2023 (the acconto of the Protocollo 12/12/2022, CNEL 19967), 01/04/2024, 01/03/2025, 01/11/2025, 01/11/2026, 01/02/2027. base_salary is the 'Paga base' column; 'Contingenza + EDR' and 'Altri el.' (Q 260.76 indennità di funzione, VII 5.16) are fixed allowances.
    
    Seniority increment amounts from Art. 209 of the text of 2026, whose amounts are those in force from 1 January 1990: ten at most, one every three years, paid from the first day of the month after.
    
    Hourly divisor 168 from Art. 215 of the text of 2026 (40h/week).
    
    14 monthly payments from Art. 224 (thirteenth) and Art. 225 (fourteenth) of the text of 2026.
    
    Apprenticeship from Art. 54 (under-classification) and Art. 65 (durations: II-V 36 months, VI 24 months) of the text of 2026: at the end of the apprenticeship the worker is paid at the destination level (Art. 54).
    
    SICKNESS (Art. 191): the CCNL integrates up to a share of the net daily pay ('retribuzione giornaliera netta') without saying how the net pay is computed. The engine grosses up the INPS indemnity by the worker's INPS rate and tops it up to the measure of the gross daily quota, as for the Commercio file. The events exempt from the carenza reduction are an input (SicknessEpisode.short_absence_exempt, read with carenza_by_event) (review of 2026-10-30). The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).
    
    Art. 55 b): the employer pays 60% of the gross pay on the days of a hospital stay, read as added to the INPS indemnity ('oltre a quanto previsto dalla legislazione vigente'); the text does not say whether the 60% is instead the whole treatment the employer tops the INPS share up to, which would pay 50 points of the gross daily pay less on days 4-20 (60% in all against 50% + 60%). INPS pays its indemnity at 2/5 during the stay, but for the day of the discharge, to a worker without dependants: the caller states has_dependants. The 60% of the gross pay on the days of a hospital stay is paid on top of the INPS indemnity ('oltre a quanto previsto dalla legislazione vigente', maintainer decision of 2026-12-05).
    

## Raw data

The contract file this page is generated from: [`agreement/terziario-confesercenti.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/terziario-confesercenti.json).

## Usage example

```python
--8<-- "docs/examples/agreement/terziario-confesercenti/example.py"
```
