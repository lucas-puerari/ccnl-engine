# CCNL Terziario, Distribuzione e Servizi (Confcommercio)

| | |
|---|---|
| **CNEL code** | `H011` |
| **Sector** | terziario |
| **Family** | `commercio` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-03-22 |
| **Workers (est.)** | ~800k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🔍 Reviewed |

[← Contracts index](index.md)

??? note "Signatories"
    - Confcommercio
    - Filcams-CGIL
    - Fisascat-CISL
    - Uiltucs-UIL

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
| **Rule provenance** | 105 verified / 10 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🔍 Reviewed | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-03-22 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-02-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-10 | claude-opus-5-5 (ai) | Whole file. The values checked were not recorded; no value was marked verified. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-11 | claude-opus-5-5 (ai) | Every payable rule of the file (80 records) read again in the signed texts: the Testo Unico of 30 July 2019 and the renewal of 22 March 2024 with the accordo integrativo of 28 March 2024. | confirmed | 64 records match their source and are verified; no amount differs. Pages are PDF page indexes (the printed page of the 2019 text is one higher).<br>Wrong page citations corrected: Artt. 210-211 on p. 197, Art. 159 on p. 157, Artt. 186-187 on pp. 178-180.<br>The 16 contingenza and terzo elemento records match in amount, but no source states their valid_from 1993-11-01: they stay derived. No effect on periods from 2024-04-01.<br>The Fon.Te. rates are read in Art. 107 (and Art. 57 for apprentices) of the 2019 text instead of the fund's information sheet.<br>Not modelled: the two one-off payments of the 2024 renewal (level IV 175 EUR on 1 July 2024 and on 1 July 2025, 2024 text p. 50).<br>Pages 1-62 of the 2024 text are image-only and were read by OCR; the expiry clause of Art. 259 is illegible. |
| 2026-10-14 | claude-opus-5-5 (ai) | P1 audit: the 16 contingenza and terzo elemento records left derived on 2026-10-11, and the tranche tables of pp. 64-65 of the 2024 renewal. | corrected | The six tranche tables (1/4/2023 to 1/2/2027) print the paga base, 'Altri el.' and 'Contingenza + EDR' of the bundle for every level, with the same dates.<br>Contingenza + EDR and terzo elemento: the amounts were already right; their start moves from the unsourced 1993-11-01 to 2023-04-01, the first date a bundled source states them, and they are verified.<br>The renewal of 22 March 2024 (pp. 1-62 read by OCR) does not cite Art. 215. |
| 2026-10-15 | claude-opus-5-5 (ai) | Registry check: CNEL code, name, signatories and term against the 21st CNEL report of CCNLs in force (30 June 2025) and the term clause of the text read in the P1 review. | confirmed | CNEL H011 matches (Confcommercio with Filcams, Fisascat, Uiltucs); the report also lists UGL Terziario as a depositor, not a signatory of the renewal of 22 March 2024.<br>Term: 31/03/2027 from the report; the first tranche of the renewal is 1 April 2023. The first paragraph of Art. 259 is unreadable in the scan, so the dates rest on the report and the tranche table. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'fondi sanitari, previdenza complementare, bilateralità e quote a carico di lavoratore e datore': the pension, health and bilateral contributions of the file against the text read in the P1 review. | flagged | Fon.Te. verified in P1. The EBT (0,10% + 0,05%), Quadrifor (50 + 25 euro a year for the quadri), Fondo Est and Qu.A.S. contributions are not modelled: declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'fondi sanitari, previdenza complementare, bilateralità e quote a carico di lavoratore e datore': the amounts of the declared contributions, read on the full text published by a party. | confirmed | Fondo Est 10 + 2 euro a month (Art. 104, p. 101) and Qu.A.S. 350 + 56 euro a year (Art. 105, p. 103) read: the declared limitation now states every amount. |
| 2026-10-15 | claude-opus-5-5 (ai) | Closure of the difference on the annual deductions of the observed termination payslip p25 (Terziario level 3, August 2026), shared with every CCNL of the terziario tax sector. | corrected | p25 prints 1.621,58 of annual deductions, other_deductions 1.042,62 and 242 days (gg_detrazioni). The art. 13 deduction proportioned to 242 days is 977.62 or 977.63 (1.474,52 x 242 / 365 = 977.6267), the ulteriore detrazione 578.96, and the payroll adds the 65 euro of art. 13 c. 1.1 whole: circolare 4/E/2022, par. 1.2.1, p. 7, 'deve essere corrisposto [...] per intero nel corso dell'anno [...] senza effettuare alcun ragguaglio al periodo di lavoro nell'anno'. The engine proportioned the 65 euro to the days: corrected in irpef.deduction.rules.work_income_deduction.<br>Divergence (engine_bug): Annual deductions of p25: 1.621,58 printed against 1.606,30 computed by the engine before the fix (243 days, 65 euro proportioned). Cause: The engine proportioned the 65 euro of art. 13 c. 1.1 TUIR to the days of work; circolare AdE 4/E/2022 grants it whole.<br>Divergence (accepted_external_variance): Art. 13 deduction of p25 for 242 days: 977.62 printed against 977.63 computed (1.474,52 x 242 / 365 = 977.6267). Cause: No source states how the proportioned deduction is rounded: the payroll of p25 truncates, the engine rounds half-up. One cent. Two payslips printed by other payroll packages, p26 (969.4658 printed 969.47) and p27 (74.9863 printed 74.99), round half-up as the engine does: the rounding varies by package. |
| 2026-10-19 | claude-opus-5-5 (ai) | Checklist 'reviewed -> production': the health and bilateral funds left declared on 2026-10-15, the L2 values, the reference cases and the evidence of every total of the definition of done. | corrected | Funds modelled as rules (parameters.health_funds), the owed limitation health_and_bilateral_funds removed: EBT 0,10% + 0,05% of paga base and contingenza for 14 months, or an element of 0,30% for 14 months (2024 text p. 12, 2019 text p. 49); Fondo Est 13 + 2 EUR a month from 1 April 2025 for the permanent workers of levels 1-7, or 16 EUR for 14 months (p. 17); Qu.A.S. 390 + 56 EUR a year from 2026 for the quadri, or 37 EUR for 14 months (p. 18); Quadrifor 50 + 25 EUR a year (p. 19). The 2015 declaration (10 + 2 EUR, 350 + 56 EUR) was stale for 2025-2026.<br>The fund records stay derived: pages 1-62 of the 2024 text are image-only and their quotes come from OCR, checked against the page image for Fondo Est and Qu.A.S. only. Two observed payslips agree: p17 (January 2026) withholds 0,05% of 'retribuzione ente bilaterale commercio' 1981,84 (paga base 1453,94 + contingenza 527,90) and prints Fondo Est 2,00 and 13,00 c/ditta; p04 and p70 print Fondo Est 2,00.<br>The EBT rate reads the contingenza, which the tables list apart from the paga base: ContractualFund.rate_allowances names the CONTINGENZA_EDR allowance.<br>L2: the INPS rates of the terziario are those the owner accepted on 2026-10-13 (allegato of INPS circ. 117/2022, FIS and CIGS of D.Lgs. 148/2015 arts. 29 and 23); the apprenticeship rules (Artt. 53, 62, 64) and every other payable rule were verified on 2026-10-11 and 2026-10-14; the TFR is statutory (art. 2120 c.c.).<br>Reference case commercio-confcommercio_3_2026_observed.json verified on the observed payslip p06 (sha256 9d1a08fccc56e5d1cf61ec795d7e6f6d0682d2ad997cab7fe69573f0efc45de8): paga base 1453,94 for level 3 in April 2026, a value the engine did not produce.<br>Totals: gross, employee and employer contributions, tax, net pay, TFR and employer cost are compared with the hand oracles commercio-year and commercio-june (tests/knowledge/ccnl_engine/period/sector), level 4, 50 employees, a provincial element in force; base salary and gross with the reference cases. The oracles recompute the pipeline from the same sources: only the base salary has an independent output.<br>Not modelled: the one-off enrolment fees of Fondo Est (30 EUR) and Qu.A.S.; the payment month of the annual Qu.A.S. and Quadrifor amounts, charged a twelfth a month. |
| 2026-10-19 | claude-opus-5-5 (ai) | Hourly base of the time supplements and the supplements of ordinary night, holiday, Sunday, rest-day and shift work, read in the cited articles of the national text (text layer, or OCR of the scanned pages). AI review only: the same model extracted and checked the values. | corrected | hourly_base_method gross_incl_allowances (was minimo_tabellare), now verified: the engine reads it to derive the hourly rate of an event without one.<br>Supplement bands added: TDS_NOTTURNO, TDS_FESTIVO, TDS_DOMENICA, TDS_DOMENICA_AUTOSTRADE, TDS_RIPOSO.<br>Bands left out where the rate depends on facts the request does not carry or the text is unconfirmed; listed in the coverage note HOURLY RATE AND SUPPLEMENTS. |
| 2026-10-19 | claude-opus-5-5 (ai) | Leave accrual: the ferie twelfths and month rule, the hours of each permit bucket (ROL, ex festività or the pooled PAR), the new-hire ramps and the basis of the indemnity for the residual leave at termination, read on the text cited by each rule. An AI review: the extractor is also the verifier. | confirmed | The values stated are those of the quoted clauses; what the texts leave open (month fractions, termination divisors, schedules and shift patterns) is not modelled and is recorded in the coverage notes. |
| 2026-10-20 | claude-opus-5-5 (ai) | The renewal within the window of L. 199/2025 art. 1 c. 7 and the minimo in force before its first tranche. | corrected | Renewal signed on 2024-03-22, first tranche from 2024-04-01: parameters.renewals.<br>Minimo before the renewal = the paga base of the table 'Paga base dal 1/4/2023' (read by OCR on the scan, p. 64); it holds the 30 EUR of April 2023 of the Protocollo of 12 December 2022, signed outside the window. |
| 2026-10-20 | claude-opus-5-5 (ai) | The pricing of the seniority increments matured before a change of level (Art. 205 - Scatti di anzianità). | corrected | Art. 205 - Scatti di anzianità (p. 193): the earlier increments are repriced at the new level when the next one matures: seniority_increments.on_promotion. |
| 2026-10-20 | claude-opus-5-5 (ai) | Whether the individual elements of the worker (superminimi, aumenti di merito, assegni ad personam) enter the hourly base of overtime and supplements (Art. 149 - Maggiorazione lavoro straordinario; Artt. 206 and 208). | corrected | Art. 149 - Maggiorazione lavoro straordinario; Artt. 206 and 208: individual elements hour only in the hourly base: work_rules.time_supplements.individual_elements. |
| 2026-10-31 | claude-opus-5-5 (ai) | The basis of the indemnity for the leave not taken at the end of the employment (work_rules.leave_rules.termination) read again in the cited text. | confirmed | Art. 159 - Chiarimento a verbale (p. 157): the indemnity of the ferie at the end of the employment is the retribuzione mensile di fatto divided by twenty-six, as recorded; the basis is now verified. |
| 2026-11-01 | claude-opus-5-5 (ai) | The indennità di cassa e maneggio denaro of Art. 218 (p. 200), checked by a separate session from the PDF. | confirmed | Art. 218 (PDF p. 200, sha256 76420e3a... matched): 5% of the paga base nazionale conglobata of Art. 212, to the staff normally at the till with full responsibility for it and bound to make good its shortfalls: levels[*].fixed_allowances[IND_CASSA], role cassiere.<br>Art. 206 (p. 195) and Art. 212 (pp. 197-198): the paga base is item a), apart from the contingenza and the terzi elementi; base_salary holds the first column of each quoted row only. 40 values out of 40 recomputed, no difference (round half up; level 2 from 2027-02-01, 90.125, is 90.13).<br>Artt. 208, 220, 221 (pp. 196, 200-201) and Art. 249 (pp. 216-217): no exclusion reaches the allowance, so it is in the retribuzione di fatto, the 13th, the 14th and the TFR.<br>The renewal of 2024 (Ccnl_Tds_Confcommercio_2023-2027_e_accordo_integrativo.pdf) is a scan without a text layer: it was not searched for a change to Art. 218. |
| 2026-11-01 | claude-opus-5-5 (ai) | The hourly divisors of the 42 and 45 hour weeks, Art. 211 (p. 197), checked by a separate session from the PDF. | confirmed | Art. 211 (PDF p. 197, sha256 76420e3a... matched): 168 for a normal week of 40 hours, 182 for 42, 195 for 45, for the quota oraria 'sia normale che di fatto': work_rules.time_supplements.hourly_divisor_weekly_hours 40 and week_divisors 42/182, 45/195.<br>Art. 89 (p. 95): a part-time worker takes the divisor of Art. 211 of the full-time week, so the divisor is chosen by Employment.full_time_weekly_hours. Artt. 130 c. 2 and 147 set the 45-hour normal week of fuel-station and discontinuous workers; Art. 134 keeps the normal week at 40 (state 40, not 38).<br>The renewal of 2024 has a text layer only on its last four pages (accordo integrativo 28 March 2024, no change to Art. 211); the scanned body was not searched. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.injury.<br>Added work_rules.insured_absence.maternity. |
| 2026-11-08 | gpt-6-sol (ai) | Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim. | confirmed | permit_deadline_payout: Art. 158 provides year-end payment at then-current retribuzione di fatto OR later use no later than 30 June of the next year. commercio-confcommercio.json already has permit_deadline carry_until_month=6 for ex_festivita and rol and marks this limitation resolved. leave/services.p |
| 2026-11-08 | gpt-6-sol (ai) | Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image. | corrected | The injury rule had no top-up of the INAIL indemnity; added: {"integration_bands": [{"day_from": 4, "rate": "0.90"}, {"day_from": 20, "rate": "1"}], "net_basis": true} |
| 2026-11-08 | gpt-6-sol (ai) | Art. 69 of the testo unico 30 luglio 2019 and the agreement of 2016 it incorporates. Final encoding (dual_apprenticeship JSON) checked against the PDFs by a separate model session (.private flv2). | confirmed | The percentages, the qualified-worker reference and the halves of the third level match; the year of art. 69 ('primo e secondo anno') is read as the contract year, which the text does not define.<br>Ambiguous in the text, kept as read: the base of the 10% training share ('di quella che gli sarebbe dovuta'). |
| 2026-11-08 | gpt-6-sol (ai) | Art. 187 and art. 191 of the testo unico 2019 against the decision not to encode the holiday target, by a separate model session. | confirmed | Confirmed: a net-basis 100% target alone pays 64.82 where the gross holiday pay of art. 191 is 68.52; this finding preceded the separate gross-basis target. |
| 2026-11-08 | gpt-6-sol (ai) | Holiday target of the sickness and injury absence on the gross daily quota, against the net-basis integration, by a separate model session. | flagged | Confirmed: the holiday target of the encoded days is computed on the gross daily quota, not the net basis of the ordinary integration.<br>Confirmed: holidays of a year-crossing absence are classified by their own year.<br>Flagged: the injury path is confirmed for the tested day only; general claims beyond the tested cases are unsupported. |
| 2026-11-10 | gpt-6-sol (ai) | Art. 154 patron saint holiday and art. 191 holiday top-ups in sickness and injury, stated patron day. | corrected | CONFIRMED: art. 154 lists the local patron saint among the holidays and art. 191 tops up holidays falling in sickness and injury; quotes verbatim.<br>CONFIRMED: test arithmetic and an independent case recomputed.<br>The narrowed note still described the fact as one the request cannot express; with EmployerProfile.patron_saint_day it can, so the limitation is resolved. |
| 2026-11-13 | gpt-6-sol (ai) | Apprentice sickness clause, its encoding and the engine change, against the signed text, by a separate model session. | flagged | Confirmed: source, page and sha256; the 2024 renewal does not list the article among those changed.<br>Confirmed: 60% carenza for six events a year, 60% of the gross pay on hospital-stay days, nothing in the probation, gross basis, 180 days in the calendar year; hand amounts of the Commercio test case recomputed.<br>Flagged and corrected in the same change: quotes made verbatim; a relapse takes the rank of its event; no carenza past the comporto; missing-fact issues raised only when the fact can change the pay; the limitation states the 50-point difference of the alternative reading.<br>Flagged, kept as limitation apprentice_hospital_share: the text does not settle whether the hospital 60% adds to the INPS indemnity or is the total. |
| 2026-11-13 | gpt-6-sol (ai) | Sunday overtime outside the weekly rest day against the overtime, Sunday-work and rest-day articles, by a separate model session. | confirmed | Confirmed: overtime 'nei giorni festivi o la domenica' is paid 30% also when the weekly rest falls on another day; the 'salvo' clause reserves rest-day work, at the same 30% with a compensatory rest.<br>Confirmed: the Sunday-work article sends Sunday overtime to this article, so the two 30% do not add up; night overtime stays at 50%, the premiums are not cumulative.<br>Flagged and corrected: a typo in the transformation and the paragraph label of the unnumbered texts. |
| 2026-11-13 | gpt-6-sol (ai) | Operatori di vendita rows of the accordo integrativo of 28 March 2024 (scan pp. 64-65, page images) and the protocollo aggiuntivo of the TU 2019 (printed pp. 449-469), by a separate model session. | flagged | Confirmed: every paga base and contingenza + EDR of OV1 and OV2 from April 2024 to February 2027; ten three-year increments of 15,50 and 14,46; the terzo elemento nazionale applies as for the other levels (replaced by a provincial one).<br>Flagged and kept as limitation sales_operators_commissions: the commission guarantee of art. 217, the commission average of the 13th and 14th and the art. 27 premium are not modelled. |
| 2026-11-14 | gpt-6-sol (ai) | Art. 149 (printed p. 147, PDF p. 149) of the Testo Unico 2019: the weekly threshold of the 20% overtime band, by a separate model session. | corrected | Confirmed: '15% [...] dalla 41a alla 48a ora settimanale; 20% [...] eccedenti la 48a ora settimanale'. OvertimeEvent.weekly_hours_before counts all the hours worked in the week, so the 20% band starts at 48, not at 8, which paid hours 41-48 at 20% when the caller stated the hours already worked. |
| 2026-11-15 | claude-opus-5-5 (ai) | Travel allowance of Art. 179 cc. 2-5, quote located in the cited file by sha256 and read against the model. | corrected | The diaria is a share (twice) of the daily retribuzione di fatto, a third less without overnight stay, 10% less for long missions or habitual travel. |
| 2026-11-16 | claude-opus-5-5 (ai) | Shift work of the Testo Unico 2019: every mention of turni read in the text (artt. 12, 146, 151). | corrected | No national shift supplement: art. 12 leaves shifts to the company agreement; night hours in shifts take the ordinary night 15% of art. 151. |
| 2026-11-28 | claude-opus-5-5 (ai) | The holiday clauses of sickness, injury and maternity against L. 260/1949 as amended by L. 151/2025: open or closed list of festività. | corrected | 4 October covered from 2026 by 2 holiday clauses that name the festività without a closed list. |
| 2026-11-28 | claude-opus-5-5 (ai) | Art. 217 minimum of the staff paid by commission and its fixed part; the note that held it met by construction. | corrected | Art. 217 cc. 2-3 (PDF pp. 199-200): the minimum is 105% of the paga base of art. 212 and is paid monthly when the fixed part and the commissions fall short; the earlier note counted the contingenza towards it, which art. 206 lists apart. The protocol for the operatori di vendita reads 'paga base' as their fixed monthly.<br>Modelled as work_rules.commission_guarantee with the caller-stated PeriodFacts.commission_fixed_part; the year-end conguaglio is not modelled, the clause states no recovery. |
| 2026-12-04 | claude-opus-5-5 (ai) | Tables, overtime and supplements against the signed 2026 text: 122 of 123 values equal (pi job); the part-time supplementary rate of art. 96 was missing. | corrected | Added: part-time supplementary hours at 35% (art. 96, p. 97). |
| 2026-12-05 | claude-opus-5-5 (ai) | Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis, apprentice_hospital_share. | corrected | The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).<br>The 60% of the gross pay on the days of a hospital stay is paid on top of the INPS indemnity ('oltre a quanto previsto dalla legislazione vigente', maintainer decision of 2026-12-05). |
| 2026-12-05 | claude-opus-5-5 (ai) | The residual ov_company_premium, settled by the maintainer decision of 2026-12-05. | corrected | The premium is not paid: its base, the minimi of art. 38 CCNL 5 March 1975, no longer exists in the texts in force; a firm that pays it states it as an individual element (maintainer decision of 2026-12-05). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The note named the engine limitation dual_apprenticeship_contributions, resolved: it now states the INPS contributions the engine applies to first- and third-level apprentices (INPS circ. 108/2018 par. 3.4).<br>The notice note named the resolved limitation notice_indemnity_day_measure: a calendar day is a thirtieth of the monthly pay (decision of 2026-11-15).<br>The sickness note called sickness_net_basis an open limitation; the decision of 2026-12-05 settled it.<br>The operatori di vendita levels called commission pay unmodelled; it is BonusEvent 'commission' with work_rules.commission_guarantee. The protocol travel reimbursements stay unmodelled (art. 179 excludes the operatori di vendita from the diaria).<br>A separate session checked the reworded texts against the bundle data and the engine code on the same day: all true; its two precisions (the small-firm first-level rates, the note the net-basis decision points to) applied. |
| 2026-12-17 | claude-opus-5-5 (ai) | Injury integration (art. 193 of the signed 2026 text, PDF p. 211) against the file, for the census rows of workplace_injury. | corrected | Added: the apprentice measures of 80% and 90% for points 2) and 3); the file paid an apprentice the 90% and 100% of the other workers. |
| 2026-12-17 | claude-opus-5-5 (ai) | The exclusions from the TFR base of art. 253 of the signed 2026 text (PDF pp. 246-247) against the treatment of each pay item, for the census rows of termination_tfr. | corrected | Corrected: the indemnity for the ferie left entered the TFR base by the general policy; art. 253 excludes it. The other exclusions (overtime, holiday work, notice indemnity, non-continuous travel) already held. |
| 2026-12-17 | claude-opus-5-5 (ai) | The permits of an apprentice (art. 53 of the signed 2026 text, PDF p. 75) against the leave rules, for the census row leave_apprentice. | corrected | Added: an apprentice accrues the further ROL hours at 0 in the first half of the apprenticeship and 50% in the second (art. 53); the file applied the ramp of art. 161 for the hires after 1 March 2011 (0 for 24 months, 50% to 48). |
| 2026-12-17 | claude-opus-5-5 (ai) | The overtime of the quadri (arts. 129 and 149 of the signed 2026 text, PDF pp. 168 and 176) against the overtime bands, for the census row overtime_quadri. | corrected | Corrected: the quadri were paid weekday overtime at the hour and 15% and Sunday overtime at the hour and 30%; art. 149, applied by art. 129, pays them nothing for the hours past the normal ones but the 30% alone on Sunday hours. |
| 2026-12-17 | claude-opus-5-5 (ai) | The Fondo EST of an apprentice (arts. 57 and 106 of the signed 2026 text, PDF pp. 75 and 101) against the health funds, for the census row assistance_contribution_apprentice. | corrected | Corrected: the fund covered permanent workers only and left the apprentices out; art. 57 enrols them, so an apprentice counts as permanent. Checked unchanged: 13 EUR a month of the employer (10 + 3 from 1 April 2025), 2 EUR of the worker, quadri excluded (art. 107), 16 EUR element on 14 months when unpaid. |
| 2026-12-17 | claude-opus-5-5 (ai) | The trasferta of the operatori di vendita and of the agenti immobiliari against art. 183 of the signed 2026 text (PDF p. 202), art. 11 of the operatori di vendita protocol (PDF p. 496) and art. 2 of the FIMAA protocol (PDF p. 525). | corrected | Corrected: levels OV1 and OV2 were paid the art. 183 diaria, twice the daily pay, which excludes the operatori di vendita; their diaria fissa is agreed (protocol art. 11): agreed_levels.<br>Confirmed: art. 183 of the 2026 text keeps the diaria, the third less without overnight stay and the 10% less for long or habitual missions of art. 179 of the 2019 text; the agenti immobiliari take it (FIMAA art. 2 refers to Capo VII). |
| 2026-12-17 | claude-opus-5-5 (ai) | The notice of the operatori di vendita (Protocollo aggiuntivo art. 19 of the signed 2026 text, PDF p. 504) against the notice bands, for the census row termination_notice_operatori_vendita. | corrected | Added: the notice bands had no row for levels OV1 and OV2; art. 19 of the protocol sets 30, 45 and 60 days by 5 and 10 years of service, for dismissal and resignation, from the end or the middle of the month. |
| 2026-12-17 | claude-opus-5-5 (ai) | The sickness of the operatori di vendita (Protocollo aggiuntivo art. 12 of the signed 2026 text, PDF pp. 496-497) against the sickness rules, for the census row sickness_operatori_vendita. | corrected | Added: levels OV1 and OV2 took the general rules of art. 191 (2026 text) (net basis, 75% from the 4th to the 20th day, 180 days in the calendar year); art. 12 of the protocol pays full and half pay by seniority over 12 or 18 consecutive months, as work_rules.sickness_rules_by_level. |
| 2026-12-17 | claude-opus-5-5 (ai) | The overtime of the agenti immobiliari (Protocollo aggiuntivo FIMAA arts. 4-8 of the signed 2026 text, PDF pp. 526-529) against the overtime bands, for the census rows overtime, holiday_work and night_work of agenti_immobiliari. | corrected | Added: an employer of the agenti immobiliari took the general overtime (15% then 20% past 48 hours, night 50%, quadri unpaid on weekdays); FIMAA art. 8 pays 15%, 30% on holidays, 30% at night, 50% at night on a holiday: bands of sub-sector agenti_immobiliari replacing the general ones. |
| 2026-12-17 | claude-opus-5-5 (ai) | The ordinary Sunday work and the levels of the agenzie di scommesse (Protocollo aggiuntivo 2, arts. 1 and 8 of the signed 2026 text, PDF pp. 511-513) against the supplement bands and the levels. | corrected | Added: an employer of the agenzie di scommesse paid ordinary Sunday work 30% (art. 153); protocol art. 8 pays 20%: TDS_DOMENICA_SCOMMESSE of sub-sector agenzie_scommesse.<br>Confirmed: art. 1 places the betting profiles on levels 1 to 5 of the general classification, no level of its own. |
| 2026-12-17 | claude-opus-5-5 (ai) | The cash allowance (art. 222 of the signed 2026 text, PDF pp. 230-231, with arts. 210 and 216) and the sales operators' levels (protocol 1 art. 1, PDF p. 491) against IND_CASSA and levels OV1 and OV2. | confirmed | Confirmed: IND_CASSA is 5% of the paga base nazionale conglobata alone (art. 210 lists the contingenza apart), for the role cassiere; level 4 62.87 from November 2025. Art. 222 of 2026 is art. 218 of 2019, same words.<br>Confirmed: OV1 and OV2 are the operatori di vendita of 1a and 2a categoria. |
| 2026-12-17 | claude-opus-5-5 (ai) | The reperibilità and the levels of the attività ausiliarie della sosta e parcheggi (Protocollo aggiuntivo 3, arts. 1 and 2 of the signed 2026 text, PDF pp. 519-520) and the TFR base of art. 253 (PDF pp. 245-246). | corrected | Added: the CCNL had no reperibilità; protocol 3 art. 2 pays 7.75 a weekday and 10.33 a holiday or rest day to the parking employers' staff: subsector_rules.sosta_parcheggi.standby_rules.<br>Confirmed: art. 1 places the parking profiles on levels 1 to 6 of the general classification.<br>Added: protocol 3 art. 3 pays ordinary Sunday work 20%, as the betting agencies: the band TDS_DOMENICA_20 (formerly TDS_DOMENICA_SCOMMESSE) names sosta_parcheggi too. |
| 2026-12-17 | claude-opus-5-5 (ai) | The paid aspettativa of the serious illnesses (arts. 196-197 of the signed 2026 text, PDF pp. 210-211) against the sickness rules. | corrected | Added: an illness with life-saving therapies stopped at 180 days; art. 197 pays the first 60 days of the art. 196 aspettativa at the art. 191 n. 3 lett. b rate (100%): comporto band of 180 days, 240 for a serious illness, and days 181-240 at 100%. |
| 2026-12-17 | claude-opus-5-5 (ai) | The Sanimpresa quota of the work in Lazio (art. 108 of the 2026 text, Lazio integrativo of 9 December 2024, Fondo Est circular 1/25), from a proposal by gpt-6-sol. | confirmed | The circular's table lists Sanimpresa 14 euro beside the Fondo Est 13 + 2 for H011 from 1 April 2025, 14 from 1 January 2025; the integrativo's 288 euro a year is not the Sanimpresa quota alone and is not used.<br>Art. 108 (PDF p. 105) sets the elemento distinto of an employer that omits it. |
| 2026-12-17 | claude-opus-5-5 (ai) | The work injury of the operatori di vendita, protocol art. 12 of the 2026 text. | confirmed | Art. 12 (PDF pp. 497-498) names 'infortunio o malattia' in its first sentence and the Chiarimento a verbale makes the treatment inclusive of the INAIL indemnity; the bands follow the table of the sickness rules of the same levels. |
| 2026-12-18 | claude-opus-5-5 (ai) | The paid permits of the operatori di vendita, protocol art. 6 of the 2026 text. | confirmed | Art. 6 (PDF pp. 493-494): four days for the abolished holidays and nine more days a year, with no threshold of headcount and no ramp; the week of art. 4 is of five days. |
| 2026-12-18 | claude-opus-5-5 (ai) | The deduction of a late arrival, arts. 215, 239 and 240 of the 2026 text. | confirmed | Art. 240: a late arrival is deducted at the pay of the time lost; art. 215 sets the hourly quota at 1/168 for the 40-hour week; art. 239: an unjustified absence deducts a daily quota (1/26, art. 214) per day. |
| 2026-12-18 | claude-opus-5-5 (ai) | The Sunday allowance of the agenti immobiliari FIMAA, protocol 4 art. 3 of the 2026 text. | confirmed | Protocol 4 art. 3 (PDF p. 527): in localities of tourist interest, sea, lake, mountain and spa resorts, Sunday work takes 10% of the paga base conglobata of art. 216 for every hour worked, the compensatory rest standing; elsewhere the protocol sets no Sunday rule. |
| 2026-12-19 | claude-opus-5-5 (ai) | The workers of the agenzie di scommesse hired before 1 January 2000, protocol 2 arts. 5, 6 and 9 of the 2026 text. | confirmed | Art. 5 (PDF p. 513): 26 working days of ferie on the six-day week, the same as the CCNL; the workers hired before 1 January 2000 'che già usufruivano di un periodo di ferie di trenta giorni lavorativi' keep them: 30 days for the cohort, the worker-favourable reading (no input states the ferie of 1999).<br>Art. 6 (PDF p. 514): the hires from 1 January 2000 take art. 192 of the 2008 text (art. 209 of 2026); the earlier ones keep art. 21 of the CCNL Agenzie Ippiche 1996: six biennial increments, from the first day of the month after the biennium, those matured after 1 October 1998 of 30.99, 33.57, 35.12, 38.73 and 43.90 for levels 1 to 5, not revalued on a promotion. The increments matured before 30 September 1998 (5% of the minimo and contingenza of the time) are the caller's SeniorityFact.earned; a level the table does not price keeps art. 209.<br>Art. 9 (PDF p. 515): the cohort with more than ten years of service (all of it from 2010) keeps the job for ten months (304 days) and the whole pay, the INPS indemnity topped up to 100% of the net daily pay.<br>Art. 6 (PDF p. 514): the table of art. 21 of the CCNL Agenzie Ippiche 1996 replaces art. 209 for the cohort with no clause lowering the cohort below the general CCNL; maintainer decision of 2026-12-19 (general criterion: worker-favourable reading): each month the higher of the two is paid. |
| 2026-12-19 | claude-opus-5-5 (ai) | The sickness of the workers in service on 1 October 1976 in the provinces of Trieste and Gorizia, Allegato 4 of the 2026 text. | confirmed | Allegato 4 point 2 (PDF p. 289): the employer tops the INPS indemnity up to 100% of the pay for the workers in service on 1 October 1976; those hired later have the national rules in full. Read as 100% of the gross pay on every day of the comporto of art. 190, carenza included.<br>Point 3: in the province of Trieste, with more than ten years of service on 1 October 1976 (hired by 30 September 1966), 50% of the pay from the 181st to the 270th day of sickness, the job kept for those days.<br>Point 1 (contributions at the statutory INPS rates) sets no rate of the CCNL: row inps_employer_trieste_gorizia.<br>A documented serious illness keeps the 100% of days 181 to 240 of art. 197 in both cohorts; in Trieste the 50% of point 3 runs on the days after them, to day 270. |
| 2026-12-19 | claude-opus-5-5 (ai) | The flexibility of the working week of the agenti immobiliari FIMAA, protocol 4 art. 5 of the 2026 text. | confirmed | Art. 5 (PDF pp. 528-529): a programme may raise the week to 44 hours (point 1) or 48 (point 2) for up to 24 weeks; each week over the 40 contractual hours adds 45 or 70 minutes to the paid permits of art. 161, the week paid as the contractual one; the hours not taken are paid with the overtime premium (art. 8: 15%) within the sixth month after the end of the programme.<br>The permit follows the regime of the programme, not the hours of the week; no input states the regime, so a week of 41 to 44 hours under a programme of point 2 is credited 45 minutes instead of 70 (recorded in the transformation and in the census row). |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 193 of the 2026 testo unico (PDF p. 211), the accrual after the 180th day of an injury. | corrected | After the 180th day the engine still accrued the 13th and 14th ratei; art. 193 excludes the contractual institutes. The statutory ferie and the TFR keep accruing. |
| 2026-12-19 | claude-opus-5-5 (ai) | Art. 186 of the 2026 testo unico (PDF p. 204), the diaria of a transfer for the worker and the family. | corrected | The bundle paid no diaria for the dependants moving with the worker: art. 186 b) 4 pays one each, three fifths for a child. The transfer diaria is taxed as art. 51 c. 7 TUIR (half exempt up to 1,549.37 a year), not as a trasferta. |
| 2026-12-19 | claude-opus-5-5 (ai) | Protocollo aggiuntivo operatori di vendita art. 10 of the 2026 testo unico (PDF p. 495), the diaria of a transfer. | corrected | A transfer of an operatore di vendita took the diaria of art. 186 for each member of the family. Art. 10 pays the worker's own diaria 'per giorni 10' without dependants living with them and 'per giorni 20 oltre un giorno per ogni figlio a carico' with a family, nothing per member: levels OV1 and OV2, the days replace those of the event. |
| 2026-12-19 | claude-opus-5-5 (ai) | Fon.Te. enrolment fee: the operating instructions of 28 November 2025 (p. 11) against Allegato 10 point 4 of the 2026 text. | corrected | The enrolment fee of Fon.Te., 11.88 EUR of the employer and 3.62 of the worker for every member, explicit or tacit, was not modelled; the fund's current instructions confirm the split of the 1996 protocol in euro. |
| 2026-12-22 | claude-opus-5-5 (ai) | Art. 17 of the 2026 text (PDF pp. 39-40), the gender-violence leave, against art. 24 D.Lgs. 80/2015 and INPS circ. 65/2016. | corrected | The leave had no event: art. 17 repeats the 90 statutory days, the indemnity INPS pays through the employer and the hourly half day, and adds 90 more days on request, paid by the employer at 100% of the current pay. |
| 2026-12-22 | claude-opus-5-5 (ai) | Art. 233 of the 2026 text (PDF p. 237), the value of the board and lodging of a live-in worker, with the TFR exclusion of art. 253 (PDF p. 247). | corrected | The board of a live-in worker had no value: art. 233 sets half, a third, a quarter and a fifth of the retribuzione di fatto of art. 212 where no local rule applies; the series starts on 1 April 2024, the start the bundle gives the renewal the 2026 Testo Unico consolidates. |
| 2026-12-22 | claude-opus-5-6 (ai) | Art. 259 (PDF p. 250), the contributo di assistenza contrattuale, and art. 4 (PDF pp. 26-27), the indennità di vacanza contrattuale. | corrected | Art. 259 leaves the measure of the contribution to separate agreements. The documents of the Confcommercio associations give it: 1.20% of the gross pay at the employer's charge (W020) and 0.10% at the worker's (Covelco, W030); 0.40% each of paga base and contingenza in Bolzano.<br>Maintainer decision of 22 December 2026: posted only when the employer names it, with a notice otherwise.<br>Art. 4: the vacancy allowance cannot arise before 1 October 2027 and needs the 2027 forecast of the IPCA net of imported energy: limitation awaiting publication. |
| 2026-12-22 | claude-opus-5-5 (ai) | Art. 182 of the 2026 text (PDF p. 202), the recall to arms, against L. 653/1940 artt. 1-7 and the INPS service page on the indemnity. | corrected | The recall had no event: art. 182 keeps the post, counts the period for the seniority steps and the notice alone, keeps the normal pay in the TFR base and refers to L. 653/1940, whose indemnity INPS pays the impiegati of the commerce directly and the employer advances to the others. |
| 2026-12-22 | claude-opus-5-6 (ai) | Arts. 169 c. 2, 174 and 95 of the 2026 text (PDF pp. 191, 195, 96), the hours of the study permits; art. 170 c. 2 (PDF p. 191), the days at a polling station, against art. 119 D.P.R. 361/1957 and art. 1 L. 69/1992. | corrected | The study permits had no allowance, so the proportion of art. 95 had nothing to apply to: 40 hours a year for the exams and 150 in three years for the right to study, both reduced for a part-time worker by the hours of art. 88.<br>The days at a polling station on a rest day or a holiday had no input: L. 69/1992 owes a daily quota on top of the monthly pay or a compensatory rest, one 26th by art. 214. |
| 2026-12-22 | claude-opus-5-6 (ai) | FIMAA protocol art. 5 of the 2026 text (PDF pp. 528-529), the permit of a week of flexibility by the programme agreed. | corrected | The permit was read from the hours of the week: a week of 41 to 44 hours in a programme up to 48 hours was credited 45 minutes where point 2 owes 70. |
| 2026-12-22 | claude-opus-5-6 (ai) | Protocol 1 (operatori di vendita) of the 2026 text: arts. 7 a) and 22 point 3 (PDF pp. 495 and 505), the caps of the fines, art. 11 with its norma di interpretazione autentica (PDF pp. 497-498), the diaria fissa, and art. 12 (PDF pp. 498-499), the sickness and injury pay the half of it enters. | corrected | The fines of levels OV1 and OV2 were capped only at the four hours of L. 300/1970: art. 22 caps them at half a day of pay, art. 7 a) at 10% of a day for an unjustified absence.<br>The diaria for the days not travelled (2/5, art. 11 a) had no input, and half of the diaria fissa entered no TFR base, extra month, ferie, sickness or injury pay, residual leave or notice.<br>The note on the agreed diaria cited art. 11 at PDF p. 496: it is printed on p. 496, PDF p. 497.<br>Read, not stated by the text: half of the diaria fissa enters the sickness and injury pay of art. 12, paid on the retribuzione di fatto; no clause of arts. 11 and 12 says the contrary.<br>The sickness and injury rules of levels OV1 and OV2 cited art. 12 at PDF pp. 496-498: it is on PDF pp. 498-499.<br>The band 'Oltre 6 anni' of art. 12 for levels OV1 and OV2 started at 73 completed months, a month late: the seniority passes six years right after the anniversary, 72 completed months. |
| 2026-12-22 | claude-opus-5-6 (ai) | Protocol 1 art. 11 of the 2026 text (PDF p. 497), the half of the diaria fissa in the pay of the absences of arts. 17, 161, 169, 170, 174, 182 and 201 (PDF pp. 40, 187, 191, 195, 202 and 216) with arts. 210 to 215 (PDF pp. 225-227), and arts. 1 to 28 of the protocol read again for sums without a census row. | corrected | Half of the diaria fissa entered no maternity or gender-violence pay, no permit taken and no study permit or electoral duty: the clauses pay these absences the whole pay.<br>An illness INPS does not recognise paid the half of the diaria at the rate left after the INPS share, 50% in place of the 100% of art. 12, though INPS never pays it.<br>Read, not stated by the text: whether INPS refunds the half in the leave of art. 24 D.Lgs. 80/2015; the employer is charged with it.<br>The insured capitals of protocol art. 12 (PDF p. 499), 27,500 for death and 37,500 for a permanent total disability, had no census row.<br>Protocol art. 23 (PDF pp. 507-508) grants paid time without a census row: 4 days a year for the union representatives with one more a quarter, 5 for the executive, 9 for the members of the councils with 7 more, and up to 2 days of assembly 'con decorrenza della retribuzione'. |
| 2026-12-22 | gpt-6-sol (ai) | The hourly base, the overtime bands and the supplements of arts. 96, 149, 152 to 160 and 215 and of protocols 2, 3 and 4, read again in the signed text without the earlier conclusions. | corrected | Corrected: the FIMAA percentages (protocol 4 art. 8, PDF p. 530) are on the quota oraria with the superminimi; the file left them out.<br>Corrected: the 35% of the supplementary hours (art. 96, PDF p. 97) and, on the same words, the 15% of the ordinary night (art. 154, PDF p. 182) are on the retribuzione di fatto, individual elements included.<br>The rates, divisors, thresholds and conditions of every band agree with the text after the corrections. An earlier pass disputed the FIMAA premium on a Sunday, which art. 8 does not name; the last one, with L. 260/1949 read, found it right.<br>Not held by the bands: the overtime premium of the staff paid by commission is on the retribuzione di fatto with the average of the commissions (art. 152). |
| 2026-12-22 | gpt-6-sol (ai) | The flexibility of protocol 4 (FIMAA) art. 5 and the standby of protocol 3 (parking) art. 2, read again in the signed text. | confirmed | Every field agrees with the text: hours, minutes by programme, the payout after six months with the 15%, the sums of the standby, no flat call fee. The weekly sums are those of six days of availability, derived from the daily ones. |
| 2026-12-22 | gpt-6-sol (ai) | The ferie and the paid permits of the operatori di vendita, protocol 1 art. 6 and arts. 161 to 165 and 253, read again in the signed text. | corrected | Corrected: art. 253 (PDF p. 247) leaves out of the TFR base the indennità sostitutiva of the ferie alone; the file left out that of the permits too, for every level.<br>26 days, 32 and 72 hours, whole months, June of the next year and the divisor 26 agree with the text. |
| 2026-12-22 | gpt-6-sol (ai) | The work injury, the fine and the agreed diaria of the operatori di vendita, protocol 1 arts. 11, 12 and 22, read again in the signed text. The sickness is in an entry of its own. | corrected | Corrected: the injury of art. 12 (PDF p. 498) runs by calendar months, 5 and 3 or 8 and 4, from the day after the injury; the file counted 152, 243 and 365 days.<br>The fine caps, the 2/5 of the days not travelled and the half of the diaria agree with the text. |
| 2026-12-22 | gpt-6-sol (ai) | Maternity, gender violence, recall to arms and the ratei after the 180th day of an injury, arts. 17, 182, 193 and 201, with the INPS page on the recall, L. 653/1940 and L. 190/1985. | confirmed | Every field agrees with the text. The 150 days of the maternity are five months of 30 days.<br>INPS pays the recalled impiegati of the commerce directly: its service page (updated 31 January 2025) says so; neither the CCNL nor the laws read do. |
| 2026-12-22 | gpt-6-sol (ai) | The diaria of a transfer, art. 186 and protocol 1 art. 10, read again in the signed text. | confirmed | The share of a dependent child and the 10, 20 and one more day for each child agree with the text. |
| 2026-12-22 | gpt-6-sol (ai) | Board and lodging (art. 233), the study permits (arts. 169 and 174) and the deduction of the unpaid absences (arts. 214 and 215), read again in the signed text. | confirmed | Every field agrees with the text. |
| 2026-12-22 | gpt-6-sol (ai) | The bilateral, health and pension funds, arts. 24, 57, 58, 106 to 111, protocol 1 and the documents of the funds, read again. The contribution of art. 259 is in an entry of its own. | corrected | Corrected: the operatori di vendita are enrolled in Fondo Est and Sanimpresa (art. 106 leaves out the quadri alone; protocol 1, PDF p. 491, applies every article).<br>Corrected: the 10 euro of Fondo Est start in 2014, the part-time quota being 7 before.<br>All the other values agree with the CCNL and the documents of the funds. |
| 2026-12-22 | gpt-6-sol (ai) | The hire cohorts of protocol 2 (agenzie di scommesse) arts. 5, 6 and 9 and of Allegato 4 (Trieste and Gorizia), read again in the signed text without the earlier conclusions. | flagged | OPEN, so no earlier entry is named as rechecked: protocol 2 art. 9 (PDF p. 515) keeps the post 'fino ad un massimo di mesi 10' and prints neither a number of days nor a sum over the calendar year. The 304 days that hold when several illnesses of one year add up are the file's own conversion (10 x 365 / 12), which the reviewer does not accept.<br>Corrected: one illness with no earlier sick day in the year ends the ten months by the calendar (303 to 306 days); the file took 304 for every illness.<br>Corrected: the 30 days of ferie (art. 5, PDF p. 513) are only of the workers 'che già usufruivano' of them; the fixed sums of the scatti start on 2 October 1998 ('maturati dopo il 1° ottobre 1998', PDF p. 514); in Trieste the 50% ends on day 270 (PDF p. 289).<br>The two cohorts of Trieste and Gorizia and every other field of the betting one agree with the text. |
| 2026-12-22 | gpt-6-sol (ai) | The rates and bases of the contributo di assistenza contrattuale (art. 259), and a search for a primary source of them. | flagged | NOT CONFIRMED BY A PRIMARY SOURCE, so no earlier entry is named as rechecked: art. 259 (PDF p. 250) leaves the measure to separate agreements. The values are what documents of the associations and bilateral bodies of Milano, Lazio and Bolzano print.<br>Corrected: in Lazio the base is paga base, contingenza and terzo elemento, not the gross pay (ascom_covelco_lazio).<br>A search of the sites of INPS, CNEL and the parties found no signed agreement, no convention under L. 311/1973 and no INPS circular with the rates. The regulation of the bilateral body of Bolzano prints 0.40% and 0.40%, 'o altra misura eventualmente concordata con le parti sociali', and is not signed. |
| 2026-12-22 | gpt-6-sol (ai) | The sickness of the operatori di vendita, protocol 1 art. 12, read again in the signed text; the reviewer was asked to name every point the text leaves open. | flagged | Confirmed: 8, 5 and 3 months, 12, 8 and 4 over six years, the full and half rates, the windows of 12 and 18 months, one illness by calendar months.<br>OPEN, so no earlier entry is named as rechecked: art. 12 (PDF pp. 498-499) adds up several illnesses and prints months alone. The 152, 243 and 365 days that hold then are the file's own conversion, and the text does not say how the months of full pay are split over several illnesses.<br>OPEN: the text does not say whether a relapse uses the months of the first illness, nor whether the day the sixth year is completed is already 'oltre 6 anni' (the file: yes to both). |
| 2026-12-22 | gpt-6-sol (ai) | The hire cohorts of protocol 2 (agenzie di scommesse) arts. 5, 6 and 9 and of Allegato 4 (Trieste and Gorizia), on the values without the 304 days; the reviewer was asked to name every point the text leaves open. | flagged | Corrected before this reading: the 304 days summed over the calendar year are removed; each illness of the betting cohort has ten calendar months.<br>OPEN, work_rules.hire_cohorts[0], betting agencies: art. 9 (PDF p. 515) says 'fino ad un massimo di mesi 10' and not whether they are of each illness or of all together, nor whether the days back at work before a relapse use them. The file takes each illness and the sick days alone, the reading more favourable to the worker. Every other field agrees with the text.<br>OPEN, work_rules.hire_cohorts[1] and [2], Trieste and Gorizia: Allegato 4 (PDF p. 289) says '100% della retribuzione' and not whether the pay is gross or net, nor how the days of the extended period add up; the file takes the gross pay. Two readings of 22 December, not asked to name the open points, had found the same values right. Every other field agrees with the text.<br>No earlier entry is named as rechecked. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 256 of the signed 2026 text, last paragraph: the employer that ends the notice of a resignation early. | corrected | Added: the employer that ends the notice of a resignation early by its own choice owes the days left with the ratei of the 13th and 14th (PDF p. 249); the days left were read as the worker's debt. |
| 2026-12-23 | claude-opus-5-6 (ai) | The clauses a reading of the whole signed 2026 text found missing or misread in the data: arts. 50, 54, 81, 97, 133, 157, 161, 165, 204, 208, 225 c. 4, art. 6 of the protocol of the operatori di vendita and annex 3 on the apprenticeship. | corrected | Corrected: 4 October and the patron saint day are in the list of art. 157 (PDF p. 185) and their Sunday was not paid, with a note that said 4 October was not in the list; 4 October 2026 was a Sunday.<br>Corrected: art. 208 (PDF p. 222) counts a fraction of month of 15 days or more as a month 'a tutti gli effetti contrattuali'. The ferie of such a month were left out and the permits asked for a month served every day, so two unpaid days lost the month.<br>Corrected: art. 54 (PDF p. 75) pays the apprentice to level VI at VII 'per la prima metà' only; the file paid VII for the whole training.<br>Corrected: a suspension of more than 30 consecutive days moves the end of the training, and the notice at that end is of 30 days (art. 50, PDF p. 72).<br>Corrected: the holidays of the maternity and parental leave reach the whole daily quota (art. 204, PDF p. 221).<br>Added: Fon.Te 1.05% on a contratto di sostegno all'occupazione (art. 81, PDF p. 92); the 14th less an extra month already received (art. 225 c. 4, PDF p. 233); the elastic clauses of the part time and their allowance (art. 97, PDF pp. 98-99); the 24 hours of permits the week of a motorway fuel station absorbs (art. 133, PDF pp. 170-171); the apprentices of the operatori di vendita (annex 3, PDF pp. 445-446), under the sickness rules of their protocol.<br>OPEN: a patron on a Sunday that is another holiday of the list is paid as a second holiday, the reading more favourable to the worker; the text does not name the case.<br>OPEN: the text does not say whether the halfway step of the apprenticeship moves with its end; the file moves the end alone.<br>OPEN, not in the file: the permits of a flexible week under arts. 141 and 142 depend on the programme the second-level agreement set. |
| 2026-12-23 | claude-opus-5-6 (ai) | The commissions in the institutes on the retribuzione di fatto and in the minimum of the staff paid by commission. | corrected | Corrected: an average stated for a worker of levels 1 to 7 was dropped with no message; art. 224 puts it in the tredicesima and art. 225 in the quattordicesima.<br>Corrected: the ratei of the extra months paid at the end to an operatore di vendita left the average out.<br>Added: the average in the ferie (art. 164), the premiums on the hour (art. 152), the notice (art. 252 with art. 2121 c.c.), the sickness, the injury, the maternity, the permits, the holidays on a Sunday and the residual leave (art. 212).<br>Corrected: the minimum of art. 221 did not count the commissions the days off are paid with.<br>OPEN: arts. 157, 161, 165, 194, 195 and 204 name no window for the average; twelve months are taken.<br>OPEN: the quattordicesima holds the fixed part in force, not its average of twelve months (art. 225). |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and premiums in the TFR base: Art. 253 - Trattamento di fine rapporto (p. 245-246). | corrected | Every overtime and premium stayed out of the TFR base, with a notice that the clause was not read.<br>Overtime is out. Of the premiums on ordinary hours the list names the 'lavoro festivo' alone, so the holiday band (art. 158) is out by its own value; night work (art. 154), Sunday work (art. 156) and the weekly rest day (art. 159) are not in the list, and art. 2120 c. 2 c.c. puts them in when regular. |
| 2026-12-23 | claude-opus-5-6 (ai) | Regulation of Fondo Est, arts. 3, 4.1 and 4.2, on the contribution in a month without pay. | corrected | A month of 2026 wholly in an unpaid leave charged the employer 13.0 EUR and the 10% of solidarity, and the worker 2.0 EUR. Nothing is due: the regulation suspends the contribution. |
| 2026-12-23 | claude-opus-5-6 (ai) | Annexed apprenticeship protocols of the revisione legale (PDF pp. 461-463) and of the consulenza specialistica (PDF pp. 469-471), read on the text of the PDF. | corrected | The two-year apprentice, at the third level throughout, had no track: on the general one the run paid the fourth level for the first 18 months.<br>The apprentice of the revisione legale had the sickness pay of the apprentices, not the one of the qualified workers of art. 5. |
| 2026-12-23 | claude-opus-5-6 (ai) | The elemento distinto of a fund the employer omits, in the retribuzione di fatto. | corrected | Corrected: the element of an omitted fund was a line of the month and of the extra months only; arts. 24 and 106 to 108 put it in the retribuzione di fatto, so it now reaches the notice, the leave left, the twelfths, the quotas of a day and of an hour and the sickness. |
| 2026-12-23 | claude-opus-5-6 (ai) | The points the text leaves open in three sickness clauses: protocol 2 art. 9 (PDF p. 515), Allegato 4 (PDF p. 289) and protocol 1 art. 12 (PDF pp. 498-499). | confirmed | Declared in the notes of the provenance: the reading taken and the other one, with its amount, for the betting agencies, for Trieste and Gorizia and for the operatori di vendita. No value changes.<br>Confirmed on the text: for the operatori di vendita the months of full pay add up over several illnesses, because the duties of the whole table cease when the worker reaches 'in complesso' the 'limiti massimi previsti alla lettera a)', 'anche in caso di diverse malattie' (PDF pp. 498-499). This answers the point the review of 22 December left open. |
| 2026-12-23 | claude-opus-5-6 (ai) | Arts. 90, 213, 214 with its Chiarimento a verbale, 239 and 240 of the 2026 text, on the deduction of an unpaid absence past half of the month. | corrected | An unpaid absence of 1 to 20 July 2026 (17 working days) deducted 1,134.56 EUR at the 4th level, one quota less than the days: the clause deducts 17/26, 1,205.47 EUR.<br>Art. 239 counts the days of the unjustified absences only: the extension to the others rests on art. 214 and is declared.<br>The note took the pay of the day worked from the clause: it is our reading, from art. 36 Cost. and art. 2094 c.c., and the note now says so. The clause taken alone deducts 26/26 for 26 days of absence. No amount changes. |
| 2026-12-23 | claude-opus-5-6 (ai) | Paga base of the operatori di vendita before the renewal of 22 March 2024 (accordo integrativo of 28 March 2024, PDF p. 64), read on the page image. | corrected | The table 'Paga base dal 1/4/2023' lists the two categories of operatori di vendita below the levels; the file had copied the levels only, so their increment was not measured and the 5% tax of L. 199/2025 not applied. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 106 of the 2026 text (PDF p. 103) and par. 4.1.1 (p. 5) of the regulation of Fondo Est in force from 26 November 2026: who owes the 30 euro of the enrolment, when, and whether twice. | corrected | The 30 euro were not modelled. They are owed 'esclusivamente dalle aziende che per la prima volta iscrivano i propri lavoratori al Fondo': the run charges them in the month the employer states it joined. Not stated, it charges none, and the run of a hiring has a notice with the amount. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `OV1` | Operatore di vendita di I categoria | € 1,257.80 | 2027-02-01 |
| `OV2` | Operatore di vendita di II categoria | € 1,054.40 | 2027-02-01 |
| `Q` | Quadro | € 2,313.29 | 2027-02-01 |
| `1` | 1st level | € 2,083.84 | 2027-02-01 |
| `2` | 2nd level | € 1,802.50 | 2027-02-01 |
| `3` | 3rd level | € 1,540.66 | 2027-02-01 |
| `4` | 4th level | € 1,332.46 | 2027-02-01 |
| `5` | 5th level | € 1,203.83 | 2027-02-01 |
| `6` | 6th level | € 1,080.77 | 2027-02-01 |
| `7` | 7th level | € 925.31 | 2027-02-01 |

## Seniority increments

**Cadence:** every 36 months  
**Maximum:** 10 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 25.46 |
| `1` | € 24.84 |
| `2` | € 22.83 |
| `3` | € 21.95 |
| `4` | € 20.66 |
| `5` | € 20.30 |
| `6` | € 19.73 |
| `7` | € 19.47 |
| `OV1` | € 15.50 |
| `OV2` | € 14.46 |

## Apprenticeship

**livelli_2_5** (type: `under_classification`)  
Destination levels: `2`, `3`, `4`, `5`  
under-level: `1`

**livello_6** (type: `under_classification`)  
Destination levels: `6`

**tabella_b_48_mesi** (type: `under_classification`)  
Destination levels: `2`, `3`  
under-level: `1`

**tabella_b_42_mesi** (type: `under_classification`)  
Destination levels: `4`  
under-level: `1`

**farmacista_parafarmacia** (type: `under_classification`)  
Destination levels: `2`

**operatori_vendita_1** (type: `under_classification`)  
Destination levels: `OV1`

**operatori_vendita_2** (type: `under_classification`)  
Destination levels: `OV2`

**revisione_legale_24_mesi** (type: `under_classification`)  
Destination levels: `2`  
under-level: `1`

**revisione_legale_36_mesi** (type: `under_classification`)  
Destination levels: `2`  
under-level: `1`

**consulenza_24_mesi** (type: `under_classification`)  
Destination levels: `2`  
under-level: `1`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "commercio-confcommercio/profile_specific_apprenticeship · base_salary · impact yes · resolved"
    Apprenticeship (Art. 53 TU 2019, unchanged in 2024): sottoinquadramento, two levels below the destination for the first half and one level below for the second half; eligible destinations II-VI (Art. 62); durations II-V 36 months, VI 24 months (Art. 64). Track 'livelli_2_5' (18+18 months), track 'livello_6' (VII for the first 12 months; then VI: art. 54 of the 2026 text sets the VII 'per la prima metà della durata' only; read until 23 December 2026 as VII throughout by the general one-level-below rule). The Art. 68 Tabella B profiles (PDF pp. 82-83) are tracks 'tabella_b_48_mesi' (levels 2 and 3, 24+24 months) and 'tabella_b_42_mesi' (level 4, 21+21 months); an apprentice of levels 2, 3 and 4 states Apprentice.track ('livelli_2_5' for the 36 months). The farmacista di parafarmacia hired from 1 November 2024 (accordo 31/10/2024) states the track 'farmacista_parafarmacia': second level for the whole 36 months. A suspension over 30 days moves the end of every track (art. 50, Apprentice.suspension_days). The operatori di vendita follow annex 3 on the apprenticeship: tracks 'operatori_vendita_1' and 'operatori_vendita_2'.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: track 'farmacista_parafarmacia' (second level for the 36 months, accordo 31 October 2024, edizione Confcommercio 2026 p. 368) (review of 2026-11-16).

!!! note "commercio-confcommercio/local_patron_holiday · sickness · impact yes · resolved"
    Art. 191 covers the patron saint holiday of art. 154 during sickness and injury when EmployerProfile.patron_saint_day is stated. Without that workplace-specific date, the local holiday cannot be determined from the national calendar.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: the art. 191 holiday top-ups count the art. 154 local patron saint day the employer states (EmployerProfile.patron_saint_day), read on 2026-11-10.

!!! note "commercio-confcommercio/sales_operators_commissions · base_salary · impact yes · resolved"
    Operatori di vendita paid also by commission (protocollo aggiuntivo, artt. 15-16): the commissions of the month are BonusEvent of kind 'commission', pay of the period in the TFR base. Every institute on the retribuzione di fatto holds their average of twelve months, stated as CommissionFacts.twelve_month_average (protocol art. 15 and nota a verbale, PDF pp. 503 and 491): the extra months, the ferie, the permits, the sickness, the injury, the holidays on a Sunday, the notice and the premiums on the hour. The minimum of art. 221 (105% of the paga base, for an operatore of its fixed monthly) is paid as work_rules.commission_guarantee: a month with commissions states CommissionFacts.fixed_part (the table for an operatore paid the table). The contingenza does not count towards the minimum.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: commissions as BonusEvent kind 'commission'; work_rules.commission_pay with the averages of CommissionFacts (review of 2026-12-23); the art. 221 minimum as work_rules.commission_guarantee with CommissionFacts.fixed_part.

!!! note "commercio-confcommercio/notice_daily_quota · termination_notice · impact yes · resolved"
    NOTICE INDEMNITY BY THE DAY: a notice in calendar days is paid at the monthly pay over 30 for each day, the default of the engine (decision of 2026-11-15). Art. 209 of the Testo Unico 30 July 2019 refers the monthly pay to all the days of the calendar month, but art. 210 sets the daily quota at 1/26 'in tutti i casi': which of them measures a day of notice is not settled, so the indemnity of a notice not worked in full may be understated.

    **Applies when:** `termination_notice` applies.

    **Remediation:** Resolved by the maintainer decision of 2026-11-15: a day of notice is a calendar day of the month, paid at the monthly pay over 30, as art. 209 refers the monthly pay to all the days of the calendar month; the 1/26 daily quota of art. 210 measures the working days of the absences and deductions, not the calendar days of a notice.

!!! note "commercio-confcommercio/commission_fixed_part · base_salary · impact yes · resolved"
    Art. 221 c. 1: the fixed part of the staff paid by commission is set by the employer case by case and communicated in writing. The caller states it as CommissionFacts.fixed_part (full time); it replaces the paga base of the level, and a regular run pays the shortfall to 105% of the paga base between it and the commissions of the month (work_rules.commission_guarantee). The year-end conguaglio is not modelled.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: CommissionFacts.fixed_part and work_rules.commission_guarantee (review of 2026-11-28).

!!! warning "commercio-confcommercio/vacancy_allowance_2027 · base_salary · impact yes · awaiting_publication"
    INDENNITÀ DI VACANZA CONTRATTUALE (art. 4, PDF pp. 26-27): the CCNL expires on 31 March 2027. Without a renewal, 'dopo un periodo di sei mesi dalla data di scadenza', or from the platform when later, the worker is owed for fourteen months 'un elemento provvisorio della retribuzione', 30% of the forecast IPCA net of imported energy of the year on the minimi and the ex contingenza. The forecast of 2027 is not published and the renewal is not known: the runs from 1 October 2027 do not hold it.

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
    A thirteenth or a fourteenth paid by a run of its own is contributed on its pay, and the ordinary run of the same month is still raised to the minimum daily pay of D.L. 463/1983 art. 7 c. 1 when it is below it. No source found says for every employee whether the extra month counts toward the minimum of the month it is paid in. Reading not taken: it counts, as INPS circ. 196/1995 says for the Fondo Volo, so all or part of the raise of the ordinary run is not due and the contributions shown are too high. The base of the run of the extra month is the same in both readings. Largest difference measured in 2026 (full time, no apprentices): sistemazioni-idraulico-forestali-impiegati level I1, June and December, 438 euros of base each, 38.72 for the worker and 112.26 for the employer.

    **Applies when:** `inps_employee` applies; the run takes the engine code path.

    **Remediation:** Closed as a declared reading, not by a source: general criterion for a silent text. The run of the extra month and the raised ordinary run carry the notice inps_minimum_base_extra_month, which does not block. An INPS text for every employee that counts the extra month in its month would lower the raise of the ordinary run. An adjustment and the ratei settled at termination stay blocked, since there the reading can move the base of the run.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL Terziario Distribuzione e Servizi, Ipotesi di accordo 22 marzo 2024 e Accordo integrativo 28 marzo 2024 (scansione firmata) | associazione | 2024-03-28 | [↗](https://uiltucs.it/wp-content/uploads/2024/07/Ccnl_Tds_Confcommercio_2023-2027_e_accordo_integrativo.pdf) |
| CCNL per i dipendenti da aziende del Terziario della Distribuzione e dei Servizi, Testo Unico 30 luglio 2019 | associazione | 2019-07-30 | [↗](https://uiltucs.it/wp-content/uploads/2022/02/testo-unico-CCNL-TDS-Confcommercio-2019.pdf) |
| CCNL Terziario Distribuzione e Servizi, testo 2026 (Confcommercio) | associazione | — | [↗](https://www.confcommercio.it/documents/20126/64376/CCNL_dipendenti-terziario-distribuzione-servizi_2026.pdf/f0e7f8ce-b355-e3bf-fe51-6200636391a8?version=1.0&t=1) |

??? note "Coverage notes"
    'contingenza_edr' is the tables' 'Contingenza + EDR' column (contingenza frozen since November 1993 per L. 438/1992 plus EDR 10,33); 'terzo_elemento_nazionale' is the 2,07 EUR element of Art. 215.
    
    Indennità di funzione Quadri 260,76 EUR (Art. 129, 14 mensilità; the literal sum of the increments is 260,77, the tables carry 260,76); VII livello 'altri elementi' 5,16 EUR.
    
    INPS: see the terziario sector rules (knowledge/sector/2026/terziario.json, knowledge/contribution/2026/terziario.json) (review of 2026-10-30).
    
    CNEL code H011 confirmed by Il Sole 24 Ore / INPS UNIEMENS reference.
    
    TERZO ELEMENTO NAZIONALE (Art. 215): 2.07 EUR a month due only in the provinces where no provincial third element is in force; paid when EmployerProfile.provincial_pay_element is false, left out with a missing_fact blocker when it is not stated.
    
    HOURLY RATE AND SUPPLEMENTS (Testo Unico 30 July 2019, unchanged by the 2024 renewal, artt. 149-157, 206-211): without a caller value the engine derives the hourly base (the normale retribuzione of art. 206 over 168), the 15% on ordinary night hours from 22 to 6 (art. 151), the 30% on festività hours paid as straordinario festivo (art. 155 with art. 149), the 30% on ordinary Sunday hours (art. 153; 10% at the motorway fuel stations of art. 157, role impianto_carburante_autostradale: Employment.roles must be stated) and the 30% on the hours of the weekly rest day (art. 156). Art. 155 also pays the festività hours themselves: the engine posts the 30% only and the run is provisional. Second-level agreements may replace the Sunday and night rules (art. 153). Not derived: the divisors 182 and 195 of the 42- and 45-hour weeks; shift work, left to second-level bargaining.
    
    LEAVE, WEEKLY SCHEDULE: a 39-hour full-time week absorbs 36 hours of ROL and a 38-hour week 16 hours of ex festività and 56 of ROL, read from Employment.full_time_weekly_hours. The grandi magazzini, magazzini a prezzo unico, supermercati alimentari, cash&carry and ipermercati (Art. 134, EmployerProfile.subsector 'grande_distribuzione') on a 38-hour average absorb instead the 56 hours of Art. 158 c. 3 and the 16 of c. 4 and keep the ex festività.
    
    FIRST- AND THIRD-LEVEL APPRENTICES (Art. 69): modelled in dual_apprenticeship (first level 50/50/65/70% of the qualified worker's pay by year of the contract, third level two then one level below the destination by half of the programme; training at the employer 10%, school hours unpaid). The INPS contributions of these apprentices are those of D.Lgs. 81/2015 artt. 43 and 45: a third-level apprentice pays those of the professionalising one, a first-level one the employer rate of INPS circ. 108/2018 par. 3.4 (5%, or the 1.5% and 3% of a firm with up to nine employees in the first two years), without NASpI, the 0.30% and the dismissal contribution.
    
    OPERATORI DI VENDITA (protocollo aggiuntivo, TU 2019 printed p. 460): 'il personale con qualifica di Operatore di Vendita ha diritto a dieci scatti triennali', 15,50 (I categoria) and 14,46 (II categoria) from 1 October 1986, the cadence and count of the other levels; levels OV1 and OV2, ladder operatori_vendita, from the tables of the accordo integrativo of 28 March 2024 (scan pp. 64-65).
    
    COMMISSIONS, WHAT THE CALLER STATES AND WHAT STAYS OUT (arts. 152, 164, 212, 221, 224, 225, protocol art. 15): each average is a field of CommissionFacts; on a worker with a commission in the month, with the object stated or at level OV1 or OV2, a run that pays an institute without its average pays the fixed part and is incomplete (a missing_fact that names the field), zero being none. (1) Art. 225 averages 'gli elementi fissi e variabili' of the twelve months before the quattordicesima: the engine averages the commissions and pays the fixed part in force. After an increase inside the twelve months it pays more than the clause: at level 4 in June 2026, with 35.00 more from 1 November 2025, 4 months of 12, 11.67 more. (2) Art. 152 pays the overtime hour at the 'quota oraria della retribuzione di fatto di cui all’art. 212', which holds the commissions, and for this worker the maggiorazione on the same: both take the average of the last half-year the article names. The other reading, the sales of the hour being paid by their own commission, would leave the hour without it: 800 / 168 = 4.76 an hour less at an average of 800. The half-year is also taken for the supplementary hours (art. 96, hour and 35% on art. 212), the elastic clauses (art. 97) and the premium of the ordinary night hours (art. 154), which name no window (general criterion); the Sunday, holiday and rest-day premiums on the normale retribuzione hold no commissions. (3) UNDERPAYMENT WITH NO WARNING: the year to date does not keep the commissions by kind, so a commission posted only in an earlier month is not seen, and a tredicesima without CommissionFacts is paid on the fixed pay alone. State the object in every run of a worker paid by commission, zero included.
    
    PATRON SAINT DAY ON 4 OCTOBER (art. 157, PDF p. 185): where the patron is celebrated on 4 October, a Sunday in 2026, the day is in the list twice, as San Francesco and as the patron. The engine pays two quotas, 140.23 at level 4 in October 2026; the other reading, one day off lost and one quota, pays 70.12. The text does not name the case and the reading more favourable to the worker is taken (general criterion).
    
    DIARIA FISSA OF THE OPERATORI DI VENDITA ON THE PAID DAYS WITHOUT AN EVENT (protocol 1 art. 11, arts. 213 and 214): half of the diaria is pay, and the weekday holidays, the union permits and assemblies, the working days at a poll and the leaves of arts. 171 and 173 are paid as worked. The engine cannot count these days: a holiday may be spent travelling with the diaria, or fall inside another absence that already holds the half. PeriodFacts.agreed_diaria_days states them, each paid a 26th of half the monthly average; unstated, a regular run with an average pays none and gives the notice agreed_diaria_days_unknown.
    
    ELEMENT OF AN OMITTED FUND (arts. 24, 106, 107 and 108): the elemento distinto the employer owes in place of a contribution 'rientra nella retribuzione di fatto, di cui all'art. 212'. It is an element of the monthly pay for the 14 months: the notice, the leave left, the twelfths, the holidays on a Sunday, the hour of overtime and the pay of a sickness hold it; the maggiorazioni on the normale retribuzione (art. 210) leave it out. It follows the part time as the pay does.
    
    Salary tables: five tranches of the rinnovo 22/03/2024 (paga base dal 1/4/2024, 1/3/2025, 1/11/2025, 1/11/2026, 1/2/2027) taken from the official tabelle retributive as perfected by the Accordo integrativo 28/03/2024 (rounding fixes on Q, I, II, VI vs the 22/03 ipotesi), read in the signed text published by Uiltucs (pp. 63-65 of the 2024 PDF).
    
    Seniority (Art. 205): ten triennial scatti; amounts Q 25,46, I 24,84, II 22,83, III 21,95, IV 20,66, V 20,30, VI 19,73, VII 19,47 (dal 1/1/1990, unchanged by the 2024 renewal).
    
    SICKNESS (Art. 187): the CCNL integrates up to a share of the net daily pay ('retribuzione giornaliera netta') without saying how the net pay is computed. The engine grosses up the INPS indemnity by the worker's INPS rate (the 'lordizzazione' of payroll practice, Ordine dei Consulenti del Lavoro di Salerno) and tops it up to the measure of the gross daily quota; IRPEF is left out, as it falls on both. Day bands, carenza by event, the yearly comporto and the exclusion of apprentices are modelled. The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).
    
    Art. 54 b): the employer pays 60% of the gross pay on the days of a hospital stay, read as added to the INPS indemnity ('oltre a quanto previsto dalla legislazione vigente'); the text does not say whether the 60% is instead the whole treatment the employer tops the INPS share up to, which would pay 50 points of the gross daily pay less on days 4-20 (60% in all against 50% + 60%). The INPS indemnity during the stay is not reduced to 2/5 for a worker without family dependants. The 60% of the gross pay on the days of a hospital stay is paid on top of the INPS indemnity ('oltre a quanto previsto dalla legislazione vigente', maintainer decision of 2026-12-05).
    
    Protocollo operatori di vendita art. 27: in firms with more than seven operatori di vendita a company premium of 10% of the "minimi garantiti previsti dall’art. 38 CCNL 5 marzo 1975" is due. Those minimi are not in the Testo Unico 2019 nor in the accordo integrativo of 28 March 2024, so the premium is not paid. The premium is not paid: its base, the minimi of art. 38 CCNL 5 March 1975, no longer exists in the texts in force; a firm that pays it states it as an individual element (maintainer decision of 2026-12-05).
    
    NOT CONFIRMED BY A PRIMARY SOURCE: the rates of the contributo di assistenza contrattuale (art. 259), the worker's 0.10% (Covelco) first of all, which only documents of the associations of Milano, Lazio and Bolzano print; it is withheld only when the employer names the fund.
    
    INPS pays the recalled impiegati directly (art. 182): its service page on the indemnity (updated 31 January 2025) says so; no clause of the CCNL and no article read of L. 653/1940 or L. 190/1985 does.
    

## Raw data

The contract file this page is generated from: [`agreement/commercio-confcommercio.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/commercio-confcommercio.json).

## Usage example

```python
--8<-- "docs/examples/agreement/commercio-confcommercio/example.py"
```
