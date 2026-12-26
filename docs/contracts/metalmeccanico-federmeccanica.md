# CCNL Metalmeccanici e Installatori di Impianti (Federmeccanica-Assistal)

| | |
|---|---|
| **CNEL code** | `C011` |
| **Sector** | metalmeccanico |
| **Family** | `metalmeccanica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-11-22 |
| **Workers (est.)** | ~1,7M |
| **Ruleset version** | `2026.3` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Federmeccanica
    - Assistal
    - FIM-CISL
    - FIOM-CGIL
    - UILM-UIL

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

4 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 106 verified / 18 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-11-22 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2028-06-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-10 | claude-opus-5-5 (ai) | Whole file. The values checked were not recorded; no value was marked verified. | confirmed | The review recorded no list of the documents it read. |
| 2026-10-11 | claude-opus-5-5 (ai) | Every payable rule of the file (94 records) read again in the signed texts: the CCNL of 5 February 2021, the renewal of 22 November 2025 and the minutes of June 2023, 2024, 2025 and 2026 on the minimi. | corrected | 91 records match their source and are verified, and the corrected divisor below is verified too. All 72 salary periods match in amount and dates. Pages are physical PDF pages (the printed page of the 2021 CCNL is four lower).<br>Ratified: the workers' referendum of 18-20 February 2026 approved the renewal of 22 November 2025 (93.13% in favour); the minutes of 16 June 2026 call it the Accordo di rinnovo 22 novembre 2025. No consolidated final text is published; the minimi of the signed hypothesis are in force.<br>June 2026: the IPCA share is absorbed in the June 2026 tranche of the renewal, so the minimi already in the file stand; the minutes of 16 June 2026 also set travel and on-call allowances, not modelled.<br>Corrected: the hourly divisor 173 (Art. 5, Sez. Quarta Tit. IV) is undated in the 2021 CCNL, so it applies from 2021-06-01, not from 2024-06-01.<br>Left derived: the Cometa rates (2%, 1.2%, 2.2% under 35, Art. 15) match but start on 1 June 2017 and 1 June 2022, not on 2026-01-01; the leave tiers start 'oltre 10 anni' and 'oltre i 18 anni', which the file reads as 120 and 216 months.<br>Wrong page citations corrected: divisor p. 175, seniority pp. 175-176, daily quota 1/26 p. 164, annual leave p. 165. |
| 2026-10-12 | claude-opus-5-5 (ai) | Cometa contribution dates, leave citation, travel and on-call allowances: follow-ups of the review of 2026-10-11. | corrected | Cometa: rates confirmed (art. 15 not amended in 2025); the periods started on 2026-01-01, now 1 June 2017 (2% and 1.2%) and, for young members, 2% from 6 February 2021 and 2.2% from 1 June 2022.<br>Leave: the clause is on p. 165, not p. 158; the norme transitorie on p. 167.<br>Trasferta and reperibilità (June 2026 amounts) are per event: documented, not paid, as the engine takes no such event. |
| 2026-10-12 | claude-opus-5-5 (ai) | Standby (reperibilità): art. 6 Sez. Quarta Titolo III and the IPCA verbali of June 2025 and June 2026. | corrected | Standby was documented and not paid: the engine now takes a StandbyEvent and the rates of the three bands from 1 June 2025 and 1 June 2026, read on the page images of the two signed verbali.<br>Art. 6 excludes the standby pay from the TFR base and pays 5.00 euro for each call with an intervention. |
| 2026-10-12 | claude-opus-5-5 (ai) | Hospital stays in the sickness treatment (Sez. Quarta Titolo VI art. 2). | corrected | Hospital stays of more than 10 consecutive days are paid in full instead of 80%, up to 61 days: modelled with SicknessEpisode.hospital_stays (hospital_stay of the cumulation). |
| 2026-10-14 | claude-opus-5-5 (ai) | P1 audit: minimi of every level for June 2026, 2027 and 2028; Cometa rates (art. 15); overtime percentages (art. 7) against the renewal of 22 November 2025. | corrected | The 27 minimi of the table (9 levels from 1 June 2026, 2027 and 2028, p. 2 of the signed scan) match the bundle to the cent.<br>Cometa: 2% of the employer and 1.2% of the worker from 1 June 2017, 2.2% from 1 June 2022 for members joining after 5 February 2021 under 35: verified.<br>Overtime: the note cited Art. 14 and 15/20/30% and expected the renewal to change them; the bands follow Art. 7 (25/30/50/55/75%) and the renewal leaves them. Note corrected.<br>Shift column of Art. 7 and multi-week premiums of Art. 5: not modelled, now declared (shift_and_multiweek_premiums). |
| 2026-10-15 | claude-opus-5-5 (ai) | Registry check: CNEL code, name, signatories and term against the 21st CNEL report of CCNLs in force (30 June 2025) and the term clause of the text read in the P1 review. | confirmed | CNEL C011 matches (Federmeccanica, Assistal with FIM, FIOM, UILM; the report also lists the confederations and CISAL Metalmeccanici as depositors).<br>Term: the renewal 'decorre dal 22 novembre 2025 ed avrà vigore fino a tutto il 30 giugno 2028' (renewal text, p. 4); the report, older, still shows 30/06/2024. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'part-time, tempo determinato, apprendistato e periodo di prova': the apprenticeship tracks and the part-time supplementary hours of the file against the text read in the P1 review. | flagged | Part-time supplementary hours at an all-inclusive 10% (p. 58): declared. The apprenticeship tracks of the accordo of 20 April 2021 were not re-read. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'fondi sanitari, previdenza complementare, bilateralità e quote a carico di lavoratore e datore': the pension, health and bilateral contributions of the file against the text read in the P1 review. | flagged | Cometa verified in P1. mètaSalute (156 euro a year plus the 10% solidarity contribution, Ministry of Labour DD 82/2026) is not modelled: declared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'confrontare lordo, netto e costo azienda con esempi indipendenti': a run of the engine against the cost table of the Ministry of Labour for the CCNL (D.Lgs. 36/2023 art. 41 c. 13). | corrected | Impiegato C3 with 3 scatti, June 2026, 51 employees: tabellare 2211.43 and scatti 88.92 a month equal the table (26.537,16 and 1.067,04 a year over 12); the employer INPS rate 29.36% and the tredicesima on tabellare and scatti match; the TFR of the month 158.90 is the table's (tabellare + scatti) / 13.5 less the 0.5% IVS contribution the employer offsets (art. 3 L. 297/1982), which the table does not deduct. Match.<br>Deviations, with cause and decision: INAIL 4.417% and the health fund (171,60 a year) are capabilities the engine does not compute (documented); Cometa at a 40% enrolment is the table's average, the engine pays it on enrolment; the elemento perequativo (485 euro) and the flexible benefits (250 euro) were neither modelled nor declared: declared. The stale INPS note (30.13/30.20/30.50%) is corrected. No independent net pay example: not compared. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'part-time, tempo determinato, apprendistato e periodo di prova', re-read on the full text published by a party. | confirmed | Apprenticeship tracks 36, 30 and 24 months at 85/90/95% (p. 271) and their durations (pp. 267-268) match the three tracks of the file. |
| 2026-10-17 | claude-opus-5-5 (ai) | The rate of the supplementary hours of the part-time workers. | corrected | Lavoro supplementare (Sez. Quarta, Titolo I, PDF p. 58): 10% onnicomprensiva up to 40 weekly hours and 50% of the yearly part-time hours, 20% beyond that yearly limit. The 10% band is added for OvertimeKind.SUPPLEMENTARY; the 20% past the yearly limit needs the yearly count of supplementary hours and is not modelled. |
| 2026-10-19 | claude-opus-5-5 (ai) | Hourly base of the time supplements and the supplements of ordinary night, holiday, Sunday, rest-day and shift work, read in the cited articles of the national text (text layer, or OCR of the scanned pages). AI review only: the same model extracted and checked the values. | corrected | hourly_base_method gross_incl_allowances (was minimo_tabellare), now verified: the engine reads it to derive the hourly rate of an event without one.<br>Supplement bands added: FED_FESTIVO, FED_FESTIVO_RIPOSO.<br>Bands left out where the rate depends on facts the request does not carry or the text is unconfirmed; listed in the coverage note HOURLY RATE AND SUPPLEMENTS.<br>work_rules.absence_rules was verified on the 1/26 of art. 9, which pays a festività falling on a Sunday and sets no absence divisor: now derived, with the reading stated. |
| 2026-10-19 | claude-opus-5-5 (ai) | Leave accrual: the ferie twelfths and month rule, the hours of each permit bucket (ROL, ex festività or the pooled PAR), the new-hire ramps and the basis of the indemnity for the residual leave at termination, read on the text cited by each rule. An AI review: the extractor is also the verifier. | confirmed | The values stated are those of the quoted clauses; what the texts leave open (month fractions, termination divisors, schedules and shift patterns) is not modelled and is recorded in the coverage notes. |
| 2026-10-20 | claude-opus-5-5 (ai) | The pricing of the seniority increments matured before a change of level (Sez. Quarta, Titolo IV, Art. 6 - Aumenti periodici di anzianità). | corrected | Sez. Quarta, Titolo IV, Art. 6 - Aumenti periodici di anzianità (p. 176): the earlier increments take the amounts of the new level from the change: seniority_increments.on_promotion. |
| 2026-10-20 | claude-opus-5-5 (ai) | Whether the individual elements of the worker (superminimi, aumenti di merito, assegni ad personam) enter the hourly base of overtime and supplements (Sez. Quarta, Titolo IV, Art. 3 - Mensilizzazione; Titolo III, Art. 7). | corrected | Sez. Quarta, Titolo IV, Art. 3 - Mensilizzazione; Titolo III, Art. 7: individual elements included in the hourly base: work_rules.time_supplements.individual_elements. |
| 2026-10-31 | claude-opus-5-5 (ai) | The basis of the indemnity for the leave not taken at the end of the employment, searched for a divisor of the daily pay in the CCNL of 5 February 2021 (Sez. IV, Tit. III, Artt. 9, 10; Tit. IV, Art. 3) and in the OCR of the ipotesi of 22 November 2025. | confirmed | Art. 10 pays a day of ferie not taken at the 'retribuzione giornaliera globale di fatto' and no text read divides the monthly pay into it: the 1/26 of Art. 9 is limited to a festività on a Sunday. No termination basis is recorded. |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.maternity.<br>Added work_rules.insured_absence.injury. |
| 2026-11-08 | gpt-6-sol (ai) | The conto ore of the PAR not taken, the hourly pay of Tit. IV art. 3 and the leave settlement code path, by a separate model session in two rounds. | flagged | Round 1 found the payout blocked by the missing termination basis: the deadline now values the hours by the hour (PermitDeadline.permits_hourly), the termination path unchanged.<br>Round 2 confirmed the year offset (December of the second year after), the hourly valuation as the general hourly pay 'ai fini dei vari istituti contrattuali', and the test amounts (C3 131.27, level 5 132.42).<br>Flagged: the hourly pay of Tit. IV art. 3 adds the hourly elements (incentivi, cottimo), which the engine leaves out; kept under par_conto_ore_hourly_elements. |
| 2026-11-08 | gpt-6-sol (ai) | Sez. IV Tit. III art. 9 against the holiday target in sickness, by a separate model session. | flagged | Confirmed: the holidays of letters b and c in a sickness compensated with reduced pay reach 100%; excluded_days leaves exactly the national letter b days (04-25, 05-01, 06-02 and 10-04 out); Easter Monday 2026 adds 16.60.<br>Flagged: 29 June (Rome only) and the patron saint are outside the national calendar; injury and pregnancy holidays not topped up. |
| 2026-11-08 | gpt-6-sol (ai) | Sez. IV Tit. III art. 9 (PDF pp. 164-165) against the holiday target in a work injury, by a separate model session. | flagged | Confirmed: the holidays of letter b in an injury compensated with reduced pay reach the whole daily pay; letter a (25 April, 1 May, 2 June) and 4 October excluded; the extra nets the INAIL share and the employer integration of the day; the waiting days and the injury day are not paid twice.<br>Flagged: 29 June (Rome) and the letter c holidays (patron saint, substitute) are outside the national calendar. |
| 2026-11-08 | gpt-6-sol (ai) | Art. 5 sez. IV tit. III (PDF pp. 164-165), patron saint day of letter c against the sickness and injury holiday target, by a separate model session. | confirmed | Confirmed: letter c (patron of the place of work) is in the absence top-up of p. 165, letter a is not.<br>Confirmed: a stated patron_saint_day adds one weekday holiday; a day coinciding with a national holiday or a Sunday adds nothing.<br>Kept as limitation: the substitute holiday agreed in place of the patron is not modelled. |
| 2026-11-09 | gpt-6-sol (ai) | Part-time supplementary work (Sez. IV Tit. I C, PDF pp. 57-58), by a separate model session. | confirmed | Confirmed: 10% up to 50% of the normal annual part-time hours and 20% beyond, only up to 40 weekly hours, on the overtime-premium pay elements.<br>Confirmed: the engine derives only the 10% band; the 20% excess is a caller-supplied multiplier, and the annual count is outside the engine.<br>Flagged and added to the limitation: the elastic clauses (10% and 15%) and the conditions of supplementary work. |
| 2026-11-10 | gpt-6-sol (ai) | Tit. IV art. 3 hourly pay and the conto ore deadline: expired PAR paid at the monthly pay over 173 plus the stated hourly elements. | confirmed | CONFIRMED: the hourly pay of the clause includes the hourly elements (incentives, hourly allowances, piecework) and the expired PAR are paid at it; divisor 173.<br>CONFIRMED: quotes verbatim; December 2027 example 10 x (2271.01 / 173 + 2.50) = 156.27 and an independent case recomputed.<br>CONFIRMED: payout at termination before the deadline is not regulated by the cited passages and stays a limitation. |
| 2026-11-13 | gpt-6-sol (ai) | PAR of the Federmeccanica renewal of 22 November 2025 (scanned pp. 8-9, 33) against the settore siderurgico tier, by a separate model session. | flagged | Confirmed: 124 hours in place of the 104 for the settore siderurgico ('sono invece previsti [...] 124 ore'), with the same 32 hours of ex festività; the sector is that of the plants of Disciplina generale pp. 8-9.<br>Confirmed: the 8 hours of the turnisti on 15 or more weekly shifts including the night shift, the weekend wording struck out by the renewal; the 2027 and 2028 shift extras do not change the base tiers.<br>Flagged and corrected: the siderurgico turnisti have the 8 hours paid with the 13th, not accrued; the historical sottosettore hour needs service at 31 December 2012. |
| 2026-11-14 | gpt-6-sol (ai) | Art. 7 quote esenti of the ipotesi of 22 November 2025 (PDF p. 35) and art. 2 decorrenza (PDF p. 4), read on the rendered scans by a separate model session. | confirmed | Confirmed: 8% more per overtime hour of the quote esenti past 40 hours a year (shift workers, firms above 200 employees) or 48 (non-shift workers in firms up to 200), absorbing better company terms; no separate decorrenza from the contract's 22 November 2025. |
| 2026-11-14 | gpt-6-sol (ai) | Part-time supplementary work clause, read by a separate model session. | confirmed | Confirmed: 10% up to 50% of the normal annual part-time hours, 20% past it (CCNL 2021 PDF p. 58); the 2025 ipotesi does not change the clause. |
| 2026-11-15 | gpt-6-sol (ai) | Shift column of the overtime table of art. 7, read by a separate model session on the 2021 text and the 2025 ipotesi. | confirmed | Confirmed: night overtime 50% non a turni, 40% for two hours and 45% after a turni; night holiday overtime 75% and 65%; the 2025 ipotesi leaves the table (Omissis). |
| 2026-11-29 | gpt-6-sol (ai) | Sez. Quarta Titolo VI art. 2 of the CCNL of 5 February 2021 (PDF pp. 199-203) and of the ipotesi of 22 November 2025 (p. 40). | confirmed | Confirmed on the signed text (sha256 checked): comporto breve 183/274/365 (PDF p. 200), prolungato 274/411/548 (p. 201), the three triggers (61-day single return, two illnesses of 91 days, a running illness of 91 days with its prognosis, p. 200), the three-year window (p. 201), full pay 122/153/214 days and 80% within the comporto (p. 202). |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The sickness note listed the full pay of hospital stays over 10 days as unmodelled; cumulation.hospital_stay holds it. The disability days and the fixed-term scaling stay unmodelled.<br>A separate session checked the reworded texts against the bundle data and the engine code on the same day: all true; its two precisions (the small-firm first-level rates, the note the net-basis decision points to) applied. |
| 2026-12-22 | claude-opus-5-6 (ai) | Cometa enrolment fee: art. 15 of the CCNL of 5 February 2021 (PDF p. 183) and the month of the fund's vademecum for the employers, October 2026 (pp. 10-12). | corrected | The enrolment fee of art. 15, 5.16 EUR of the employer and 5.16 of the worker, was not modelled; the fund charges it with the first contribution, in the month its vademecum sets. |
| 2026-12-22 | claude-opus-5-6 (ai) | The daily hour threshold of the overtime bands: which hours of the day it counts. | corrected | Art. 7 (p. 161): overtime is the work 'eseguito dopo l'orario giornaliero', so the 'prime due ore' (25%, turnisti at night 40%) and the 'ore successive' (30%, 45%) are those of a day; the engine now places them from the events of the day.<br>Saturday overtime (p. 162) had no band and took the weekday one: past two hours the clause pays 50%, not 30%. OT_SABATO and OT_SABATO_OLTRE_2_ORE added.<br>The renewal of 22 November 2025 rewrites in art. 7 only the hours of the quote esenti: the table and the Saturday clause stay as in 2021. |
| 2026-12-22 | gpt-6-sol (ai) | The enrolment fee of Cometa and the shares of the fund, compared by a separate model with the CCNL of 5 February 2021 (PDF p. 183, art. 15) and with the fund's vademecum of October 2026 (pp. 10, 12 and 13). A second reading of the same model, on 23 December 2026, had pp. 139-141 of the definitive text and not the vademecum. | flagged | MATCH: 5.16 euro of the employer and 5.16 of the worker, once for each new enrolment; 2%, 1.2% and 2.2% of the minimo; what the worker pays above the least share is on the TFR base (vademecum p. 13).<br>Flagged: the reading of 23 December disputes the month. The CCNL says 'all'atto dell'iscrizione', not a quarterly window. The vademecum is kept, because the fund collects the fee and says when: 'contestualmente al primo versamento' (p. 10), and p. 12 gives the month of the first contribution. The reading that had the vademecum confirms the month. The amount is the same.<br>2026-01-01 is the first year of the file, not the day the fee was born: the CCNL of 2021 already has it. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: Sez. Quarta, Titolo III, Art. 9 - Festività, PDF p. 164-165. | corrected | Art. 9 letter c) lists the 'giorno del S. Patrono del luogo ove è ubicata la sede di lavoro' and pays 'una delle festività' on a Sunday a 26th. |
| 2026-12-23 | claude-opus-5-6 (ai) | What the employer adds in a work injury and in sickness, the holidays in an absence, and the notice in an injury and at the end of an apprenticeship: Sez. Quarta, Titolo III, art. 9, Titolo VI, arts. 1 and 2, Titolo VIII, art. 1, and the apprenticeship annex, arts. 10 and 13 (PDF pp. 123-124, 156-161, 192, 227 of the definitive text; pp. 164-165, 198-203, 234, 271-272 of the 2021 text). | corrected | Work injury: the bundle had no top-up of the INAIL indemnity after the waiting days; art. 1 gives the net pay for 122, 153 or 214 days, then 80% to 183, 274 or 365.<br>Sickness: the integration was measured on the gross pay; the clause says 'trattamento economico complessivo netto'. A worker in probation has none.<br>Holidays in an absence: art. 9 does not say net, so the covered holiday reaches the gross pay of the day, in the injury and in the sickness.<br>Notice: the injury suspends the notice of a dismissal, and a withdrawal at the end of the apprenticeship has 15 days from the end of the training, not the notice of the level.<br>The definitive text, dated 29 July 2026 and signed by Federmeccanica, Assistal, Fim, Fiom and Uilm (p. 236), read on the page images, keeps every one of these limits; it adds the comporto of the certified disability (p. 159).<br>Art. 9 letter b) now lists 4 October: the holiday of an absence no longer leaves it out. |
| 2026-12-23 | claude-opus-5-6 (ai) | The normal week of 44 or 48 hours of the discontinuous workers: Sez. Quarta, Titolo II, art. 6, points II and III (p. 75 of the definitive text). | corrected | The bundle paid a week of 44 or 48 hours as one of 40: a C3 with one scatto lost 224.11 or 448.21 a month from June 2026.<br>Two readings of point III, both in the provenance: it reaches every worker of those weeks, or only those already hired at 10 and 9 hours a day. Taken the first. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays that fall on a Sunday: Sez. Quarta, Titolo III, art. 9 (pp. 123-124 of the definitive text). | corrected | 4 October is in the list of letter b) and falls on a Sunday in 2026: 1/26 of the monthly pay was missing. |
| 2026-12-23 | claude-opus-5-6 (ai) | The work of a Sunday with the weekly rest on another day: Sez. Quarta, Titolo III, art. 7, rows d), f), i) and m) (pp. 120-121 of the definitive text, p. 161 of the 2021 text). | corrected | Rows f) and m) had no band: the overtime of such a Sunday was paid as weekday or ordinary night overtime. Row d) had no Sunday kind.<br>Overtime on a holiday of the week with the compensatory rest is the same row f), but no event says it: it is a gap of the census. |
| 2026-12-23 | claude-opus-5-6 (ai) | The permits of who has more than 10 or 18 years of service from 2027, and the 8 hours of the rotations of 15 or more shifts: Sez. Quarta, Titolo III, arts. 5 and 10 (pp. 114 and 124 of the definitive text). | corrected | The extra ferie of 1 and 5 days end on 31 December 2026; from 1 January 2027 there are 8 and 40 hours of permits instead.<br>The 8 hours of the rotations of 15 or more shifts also cover those with Saturday and Sunday: the scan of the ipotesi had been read as striking the words out. |
| 2026-12-23 | claude-opus-5-6 (ai) | Overtime and premiums in the TFR base: Sez. IV Tit. VIII art. 5 - Trattamento di fine rapporto, dichiarazione a verbale (p. 193). | corrected | Every overtime and premium stayed out of the TFR base, with a notice that the clause was not read.<br>The declaration keeps out the work beyond the normal hours with its premiums. It says nothing of the premiums on normal hours (night, shift, Sunday and holiday work, part-time supplementary and elastic hours, multi-week hours), so art. 2120 c. 2 c.c. puts them in when they are not occasional. |
| 2026-12-23 | claude-opus-5-6 (ai) | The elemento perequativo of the weeks of 44 and 48 hours and of the part time: Sez. Quarta, Titolo II, art. 6 c. III (p. 75) and Titolo IV, art. 13 (p. 138) of the definitive text. | corrected | The element was 485 at every week; art. 6 c. III puts it in direct proportion at 44 and 48 hours: 533.50 and 582. |
| 2026-12-23 | claude-opus-5-6 (ai) | The injury of an apprentice in the probation: annex on the professional apprenticeship, arts. 7 and 10 (pp. 226-227 of the definitive text). | corrected | The run gave the apprentice injured in the probation the top-up, the whole waiting days and the advance of the INAIL indemnity, which art. 10 keeps for who is past it. |
| 2026-12-23 | claude-opus-5-6 (ai) | The most of a disciplinary fine: Section four, Title VII, art. 8 c) (p. 188 of the definitive text). | corrected | The run withheld a fine up to the four hours of the law on the whole hourly pay, above the three hours of the minimo of the CCNL. |
| 2026-12-23 | claude-opus-5-6 (ai) | How long the maternity top-up lasts: Sez. Quarta, Titolo VI, Art. 4 – Trattamento in caso di gravidanza e puerperio, PDF p. 162 (page image). | corrected | The file counted 150 days of leave, which the clause does not say: A leave extended by law has "il trattamento più favorevole" of the contract and the law, and the whole pay is above the 80% of the law: general criterion. The reading not taken: the whole pay for five months, then the indemnity of the law.<br>The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone. |
| 2026-12-23 | claude-opus-5-6 (ai) | The overtime of a holiday of the week with a compensatory rest: Section four, Title III, art. 7, rows f) and m) (pp. 120-121 of the definitive text). | corrected | No kind of overtime said that a holiday of the week gives the rest, so it could be paid only at rows e) and l), 55% and 75%, in place of 35% and 55%. |
| 2026-12-23 | claude-opus-5-6 (ai) | The sickness of a fixed-term contract up to 24 months: Section four, Title I, art. 4 A) (p. 47) with Title VI, art. 2 (pp. 158-160). | corrected | The run gave every fixed-term contract the 122 days of whole pay and the 183 of comporto of a permanent one, with a blocker, in place of the days in proportion to its length. |
| 2026-12-23 | claude-opus-5-6 (ai) | The two yearly quotas: MetApprendo (Sez. IV Tit. V art. 7, p. 167) and the extraordinary union quota (Allegato 2, pp. 197-198). | corrected | MetApprendo: 1.50 a year for each employee in force on 31 December before, paid by April from 2026, was not in the cost.<br>Union quota: 30.00 from who is not a member, in June 2026, 2027 and 2028, unless refused; the run neither withheld it nor said so. |
| 2026-12-23 | claude-opus-5-6 (ai) | Three clauses of the definitive text: the days of a certified disability (Title VI art. 2, p. 159), the leave for gender violence (Title VII art. 13, p. 183), the hours bank (Title III art. 7, p. 122). | corrected | The run ended the sick pay of a worker with a certified disability at the ordinary comporto, and refused the fourth month of the leave for gender violence and the overtime put in the hours bank. |
| 2026-12-23 | claude-opus-5-6 (ai) | Definitive text: the pay of the first-level apprentices (pp. 229-230, the table on the page image) and of the third-level ones (p. 234). | corrected | Both apprenticeships were missing: the run refused them. |
| 2026-12-23 | claude-opus-5-6 (ai) | The permits for the sickness of a child of the definitive text (Title VI art. 5, pp. 163-164). | corrected | An absence for the sickness of a child lost the whole pay. |
| 2026-12-23 | claude-opus-5-6 (ai) | The recall to arms of the definitive text (Title VI art. 6, p. 164) with L. 653/1940 art. 1 and the INPS service page. | corrected | A stated recall posted nothing and the month was paid whole by the employer. |
| 2026-12-23 | claude-opus-5-6 (ai) | The ferie and the PAR of the first-level apprentice (first-level annex, art. 7, p. 231). | corrected | The first-level apprentice accrued the 104 hours of the other workers in place of 40. |
| 2026-12-23 | claude-opus-5-6 (ai) | The union dues of the definitive text (Section two art. 7, p. 36). | corrected | The dues of a worker with a delegation were not withheld and the run did not say so. |
| 2026-12-23 | claude-opus-5-6 (ai) | The standby of the definitive text (Title III art. 6, pp. 118-119): the travel after a call and the managers. | corrected | The travel after a call was neither paid nor asked for, and a manager was paid the standby of the level without a notice. |
| 2026-12-23 | claude-opus-5-6 (ai) | The yearly element of the monthly pay of the definitive text (Title IV art. 3, transitional rule, p. 132). | corrected | The 11 hours and 10 minutes of December of the workers in force at the end of 2008 were neither paid nor asked for. |
| 2026-12-23 | claude-opus-5-6 (ai) | The allowance for handling cash of the definitive text (Title IV art. 11, p. 136). | corrected | The allowance was neither paid nor asked for. |
| 2026-12-23 | claude-opus-5-6 (ai) | The marriage leave and the ten hours of L. 106/2025 (Section four, Title VI art. 3 and Title VII art. 12, pp. 161 and 182-183). | corrected | The INPS part of the marriage leave of an operaio and of the ten hours of L. 106/2025 was not offset. |
| 2026-12-23 | claude-opus-5-6 (ai) | The increase in the high mountains and underground, the pay of the travel time and the limit in an illness away (Section four, Title I art. 7, pp. 56-57). | corrected | Hours of travel outside the working hours were paid nothing, with no word on it.<br>The 10% increase and the ten days of illness away were not applied. |
| 2026-12-23 | claude-opus-5-6 (ai) | The piecework (Section four, Title IV art. 2, pp. 128-131) the premiums of a pieceworker (p. 121), the indirect works of the steel crews and the pay of an absent member (Title II arts. 7 and 9, pp. 76-77). | corrected | A piecework profit under the minimum was paid as stated, with no word on it. |
| 2026-12-23 | claude-opus-5-6 (ai) | The passages of level by the months at it (Section four, Title II art. 1 point 1.2, p. 68). | corrected | A worker past the months of a passage was paid at the level before with no word on it. |
| 2026-12-23 | claude-opus-5-6 (ai) | The permits of a month served in part (Section four, Title III art. 5, pp. 113-114, with arts. 11, 14 and 16 of Title VI, pp. 182-184) and the apprenticeship in the scatti (annex, art. 13, p. 227), on the page images. | corrected | A month served in part accrued no permits: 48.01 lost for a C3 hired on 18 June 2026.<br>The 65% of the apprenticeship was in no field, so the first scatto of a worker kept after 36 months came 23 months late: 681.72 for a C3. |
| 2026-12-23 | claude-opus-5-6 (ai) | The judgement of the second reading of the whole text (236 pages, ten parts) against the data: the sources of the ferie, of the hourly parental leave and of the renewal, the labels of the sections, the readings declared with the other amount. | corrected | No value moved: the ferie, the hourly parental leave and the renewal cited texts the definitive one replaces.<br>The readings of the week of 48 hours, of the Saturday and of the Sunday with the rest on another day did not name the amount of the other one. |
| 2026-12-23 | gpt-6-sol (ai) | Two readings of the definitive text on the page images by a separate model. The first answered open questions on seven groups of clauses without the file. The second read 139 pages in ten parts and then compared the values; an eleventh part read the laws on Normattiva. The model that wrote the file judged each difference on the page image. | flagged | MATCH: the 27 minimi of 2026-2028; every row of the overtime, night and holiday table; the 18 amounts of the standby, the 5.00 a call and the 85% of the travel; notice, fine cap, union dues and yearly quotas; the holidays, patron saint and 4 October included, and the 1/26 of a Sunday; the days of the sickness, of the disability and of the fixed term; the shares of the two dual apprenticeships and the 40 hours of the first level; the shares of the piecework; the trasferta; the cash allowance and the yearly element; the months of the passages of level.<br>Flagged, work injury (pp. 156-160): the second reading would keep the whole net pay for all the 183, 274 or 365 days. Its quote leaves out 'secondo quanto previsto dal solo 3° comma del paragrafo Trattamento economico', the comma of the 122, 153 or 214 days and of the 80% after them. The file keeps the 80%; the blind reading of the same day (hours-ferie-injury) follows the reference and has the same bands.<br>Flagged, Sunday with the rest on another day (row d): the reader would pay no premium. The file keeps 10%, better for the worker, and declares the other reading: 1.30 an hour.<br>Flagged, weeks of 44 and 48 hours (p. 75): the proportion is written for who was already in service. The file reads it for every worker hired for those weeks and declares the other reading: 442.29 a month.<br>Flagged, seniority of 'oltre' three, six, ten and eighteen years: the reader starts the day after the anniversary. The file starts with the month in which the years are complete, better for the worker by a month at most.<br>Flagged, gender violence (p. 183): the text says three months and not 90 days at the cost of the employer. 90 days kept and declared.<br>Flagged, permits for a sick child (pp. 163-164): the reader takes three days for each parent. The file keeps three for each child and declares the other reading: 206.88 for a second child.<br>Flagged, managers in the standby (pp. 64-67, 118): the reader leaves B2, B3 and A1 out. The file pays who does not state the role and asks for it: 59.27 for a whole week.<br>The comparison did not settle on the pages given: whether a top-up to a holiday is gross or net, the start dates before 2025, and the premiums of the regular hours in the TFR, for which the reader of the law points to art. 2120 c.c. The file declares its reading of each.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 34 to 30, out go what the packets of this file read in part or not at all and what is no value of a source (levels, work_rules.insured_absence.gender_violence, work_rules.insured_absence.medical_permit, work_rules.insured_absence.military_recall). With them go 4 of the 25 ids of rechecks, whose list the entry no longer covers: 2026-12-23-ai-metalmeccanico-federmeccanica-disability-violence-bank, 2026-12-23-ai-metalmeccanico-federmeccanica-military-recall, 2026-12-23-ai-metalmeccanico-federmeccanica-insured-permits, 2026-12-23-ai-metalmeccanico-federmeccanica-level-passages. |
| 2026-12-23 | gpt-6-sol (ai) | The permits of a year or a month served in part (pp. 113-114), the leaves out of the seniority (pp. 177-184) and the apprenticeship in the scatti (pp. 226-227), read alone on the page images by a separate model, with open questions and without the file. | confirmed | MATCH: 104 hours over the days served give 4.33 hours to who is hired on 16 June and 3.76 on 18 June. The text says 'in misura proporzionalmente ridotta' and names no divisor: a convention, declared.<br>MATCH: the unpaid leaves of arts. 11 and 14 stop the permits; the study permits do not.<br>MATCH: 65% of the whole apprenticeship counts for the scatti: 23.4 months of 36, so the first one comes after one month. No limit by date for an apprenticeship started since October 2017. |
| 2026-12-23 | gpt-6-sol (ai) | Overtime, night and holiday premiums, hours bank, part time and weeks of 44 and 48 hours, ferie and permits, work injury, maternity and hourly parental leave, read by a separate model on 23 page images (pp. 50-51, 75, 111-114, 116, 119-122, 124-125, 132, 134, 138, 156-158, 160, 162-163), with open questions and without the file. Pages 115 and 123 were not given; the reading in ten parts has them. | flagged | MATCH: overtime starts past the hours of the day, and the 'prime due ore' are those of a day; every row of the table in both columns with the three notes; the hour over 173 with the scatti and the monthly allowances; 15, 25, 20 and 30% in the flexible week and 8 points more from the 81st hour; 8 points more past the 40 or 48 exempt hours.<br>MATCH: a Sunday worked with a compensatory rest on another day takes the 10% of row d); the file declares the reading without a premium. Without the rest it takes row c).<br>Flagged, night of twelve hours (note 3, p. 121): the last eight are night work. The file goes by the clock and the caller states the hours.<br>Flagged, top-up of a holiday to 'l'intera retribuzione globale' (p. 124): gross or net is not said. The file takes the gross and declares the net.<br>MATCH: half of the premium at once for the banked hours; 10 and 20% for the supplementary hours, 10 and 15% for the elastic clauses.<br>MATCH: four weeks of ferie, the added days until 2026 and the 8 or 40 hours of permits from 2027, 104 and 124 hours, 24 months of conto ore at the pay then in force. No divisor for the day of ferie left is on these pages: the 21.625 stays a declared convention.<br>MATCH: hourly parental leave by groups of 2 or 4 hours, 1 or 2 up to 20 hours a week, on 1/173.<br>MATCH, work injury: day 130 at 80% and day 190 with the INAIL indemnity alone, for two years of service. The reader rejects the whole pay to day 183, because art. 1 names the third comma.<br>Flagged, elemento perequativo at 44 and 48 hours: the reader would pay 485 whatever the week, as art. 13 has a fixed sum. The file keeps 533.50 and 582, on 'ai fini di tutti gli istituti contrattuali' (p. 75), and declares the other reading.<br>Flagged, hour of the weeks of 44 and 48 hours: the reader would divide the raised pay by 173 and calls the text unresolved. The file keeps 190.3 and 207.6, the same hour as at 40, and now declares the other reading with its amount.<br>Flagged, Saturday past two hours: the reader would raise the first two hours too in the case agreed with the union, and pay 30% in the third for repair and maintenance. Both were declared already.<br>Flagged, compulsory leave longer than five months: the text sends to the better treatment and does not say which one it is. The file keeps the whole pay and declares the other reading. |
| 2026-12-24 | claude-opus-5-6 (ai) | Whether the renewal raised or created an element of the pay outside the minimo, for the 5% of L. 199/2025 art. 1 c. 7, against circ. 2/E/2026 par. 1. | corrected | The increase that the renewal of the minimo brings to MANEGGIO_DENARO, a percentage of it, was left under the ordinary IRPEF; it is taxed at 5% with the minimo. |
| 2026-12-24 | gpt-6-sol (ai) | The circular on the 5% and the clause of the allowance, on the page images alone, without the data nor our reasoning. | flagged | The page confirms the base and the rate: 6% of the 'minimo tabellare del livello di appartenenza' (art. 11).<br>OPEN: the circular does not name an allowance measured on the minimo. For the 5%: the allowance rises with the minimo, it is monthly pay, and it is not on the list of what is excluded. Against: the circular speaks of increases 'previsti dai rinnovi contrattuali interessati', and the renewal does not state this one. The reader calls the 5% on the share of the renewal plausible and not certain. |
| 2026-12-24 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | One hour of absence, until now refused without AbsenceEvent.hourly_rate, deducts 1/173: 12.99 at level C3 in April 2026. The day stays refused: the 1/26 of the file is taken by analogy. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | confirmed | MATCH: the hour is the monthly pay over 173 (Sez. Quarta, Titolo IV, art. 3, p. 132, definitive text of 29 July 2026; art. 5, p. 134): on 1,720.00 it finds 9.94 for one hour, 29.83 for three and 79.54 for eight at the hourly quota.<br>MATCH: the pages print no divisor of the day: the day stays refused.<br>MATCH: the 51 page images of the renewal of 22 November 2025 change no clause on the monthly pay, the hourly divisor, the late arrivals or the deductions.<br>MATCH: no clause it read prices an unpaid absence of some hours, and none stops the hours of a date at the day or says which of the two amounts applies: both are declared in the file as our reading. |
| 2026-12-25 | claude-opus-5-6 (ai) | The conditions of the yearly welfare, on the page images of the signed text (pp. 142-143). | corrected | Due to who is hired, or ends the probation, after the month it is charged in: it was charged in that month alone, 250 a year less for them.<br>Not due to a fixed term with less than three months in the year: it was charged to every contract, 250 a year more.<br>Charged in February 2026 to who was still in probation: it is due once the probation is over.<br>The norma transitoria settles 2026: in service on 1 February, not on 1 June. The three months are read on the contract, a declared reading.<br>Two more declared readings: a probation that ends after the day of the right, and a leave of a part of the period, both read for the worker. |
| 2026-12-25 | gpt-6-sol (ai) | The words of the welfare article alone, as text, on thirteen cases, without the data nor our reasoning. | flagged | Same result: hired in April, whole; a fixed term with less than three months in the year, 0, the months of the year before not counted; leave without indemnity all year, 0; parental leave with the INPS indemnity, whole; part time, whole.<br>OPEN: the words do not say when the probation must be over, nor whether a leave of a part of the period takes the right away, nor whether the months of a fixed term must be worked before the amount is given. The file declares the three readings with the other result.<br>Leaving on 31 March 2026 keeps it, leaving on 30 April 2027 does not. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: metalmeccanico-recheck and its rounds 2 and 3 (19 packets, 188 questions; questions first); federmeccanica clauses (1 packet, 15 questions; blind); federmeccanica June 2025 (2 packets, 6 questions; blind). Blind: the pages and the questions, without our values. Questions first: the answers were written before the values of the file were opened. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. | corrected | work_rules.insured_absence.gender_violence, not settled: the months were read, three of them by law; who pays is not on the pages.<br>work_rules.travel_allowance: the report calls the travel inside the working hours a mismatch, as the clause pays the normal pay and the file has 0. The month already holds that pay: no money moves.<br>parameters.employer_funds, MetApprendo: the reader places it in Title VI, the file said Title V. A label.<br>Names of earlier entries that the file no longer has, listed here under the current one: work_rules.leave_rules.permits (was work_rules.leave_rules.permits[rol].first_level_hours).<br>Notes with a part that no page given to the second model confirms, not listed: 7 (INPS).<br>Note 7: the Ministry prints 29.36% whole; the parts of the INPS rate (23.81% and the 4.65, 5.25 and 5.55%) are on no page the second model had.<br>Note 12 said that the file has no amounts of the trasferta: it has them from June 2021. The rates of the on-call duty from June 2022 to May 2025, missing in the file, are printed in the minutes of 2022, 2023 and 2024.<br>Note 26: the quarter as the window of the piecework average in a sickness and the TFR past the comporto are readings, open; the second model finds them possible and not settled by the words. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A1` | Level 8 — quadro, maximum professional grade | € 3,070.61 | 2028-06-01 |
| `B3` | Level 7 — high technical or managerial expertise | € 2,998.76 | 2028-06-01 |
| `B2` | Level 6 — specialist technician, department head, technical employee | € 2,686.08 | 2028-06-01 |
| `B1` | Level 5 Super — highly specialised worker, technician | € 2,503.72 | 2028-06-01 |
| `C3` | Level 5 — specialist worker 2nd category, senior white-collar employee (CCNL reference level) | € 2,335.88 | 2028-06-01 |
| `C2` | Level 4 — specialist worker 1st category, white-collar employee | € 2,181.09 | 2028-06-01 |
| `C1` | Level 3 — skilled worker, clerical employee | € 2,135.89 | 2028-06-01 |
| `D2` | Level 2 — standardised operations, simple white-collar duties | € 2,090.76 | 2028-06-01 |
| `D1` | Level 1 — auxiliary duties, simple and repetitive operations | € 1,885.37 | 2028-06-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `D1` | € 21.59 |
| `D2` | € 25.05 |
| `C1` | € 25.05 |
| `C2` | € 26.75 |
| `C3` | € 29.64 |
| `B1` | € 32.43 |
| `B2` | € 36.41 |
| `B3` | € 40.96 |
| `A1` | € 40.96 |

## Apprenticeship

**professionalizzante_36** (type: `percentage`)  
Destination levels: `D2`, `C1`, `C2`, `C3`, `B1`, `B2`, `B3`  
percentage: 1.00

**professionalizzante_30** (type: `percentage`)  
Destination levels: `D2`, `C1`, `C2`, `C3`, `B1`, `B2`, `B3`  
percentage: 1.00

**professionalizzante_24** (type: `percentage`)  
Destination levels: `D2`  
percentage: 1.00

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "metalmeccanico-federmeccanica/overtime_exempt_quota_supplement · overtime · impact yes · resolved"
    OVERTIME, QUOTE ESENTI (art. 7, ipotesi of 22 November 2025 p. 35): 8% more per overtime hour of the regime past 40 hours a year (shift workers, firms above 200 employees) or 48 (workers not on shifts in firms up to 200) is added when the event states the hours of the regime worked earlier in the year (OvertimeEvent.exempt_quota_hours_before) and, in a firm up to 200 employees, whether the worker is on shifts (OvertimeEvent.in_periodic_shift). Without those facts the premium is not added and the run carries this limitation.

    **Applies when:** `overtime` applies; the run takes the engine code path.

    **Remediation:** Resolved (2026-11-15): exempt_quota_hours_before stated places the overtime in the regime, absent it is agreed overtime; an event in the regime whose quota needs the turnista status has a missing_fact in_periodic_shift (overtime_exempt_quota_unknown).

!!! note "metalmeccanico-federmeccanica/part_time_supplementary_rate · overtime · impact yes · resolved"
    PART-TIME SUPPLEMENTARY HOURS: work up to 40 weekly hours earns an all-inclusive 10% on the overtime-premium pay elements until supplementary hours exceed 50% of agreed annual part-time hours; the excess earns 20% (CCNL 5 February 2021, PDF p. 58). The rate past the yearly share is paid when the event states the supplementary hours worked earlier in the year and the agreed annual hours (OvertimeEvent.supplementary_hours_before, agreed_annual_hours); without them the base rate is paid and the run carries this limitation. The elastic clauses of the same section (PDF p. 57: 10% for a rearranged placement of hours, 15% for an increase in duration up to 25% of the normal annual part-time hours) and the conditions of supplementary work are not modelled.

    **Applies when:** `overtime` applies; the run takes the engine code path.

    **Remediation:** Resolved (2026-11-15): the supplementary hours without the earlier hours or the agreed annual hours have a missing_fact supplementary_hours_before or agreed_annual_hours (overtime_supplementary_share_unknown).

!!! note "metalmeccanico-federmeccanica/elemento_perequativo · base_salary · impact yes · resolved"
    ELEMENTO PEREQUATIVO (Sez. Quarta Tit. IV Art. 13): 485 euro a year with the June pay to the worker in service on 1 January of a company without second-level bargaining (EmployerProfile.second_level_premium false), for the months of the year before over twelve; the engine pays it (parameters.equalisation_element). It is reduced by the pay above the CCNL of the year before, which the caller states in PriorYearTaxFacts.pay_above_ccnl; not stated, the run reads the individual elements in force on 31 December of the year before, for each month served, on twelve monthly payments, and names the missing fact. A run without the employment period pays none; a second-level element the employer states counts when in force in the year before.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-11-15): PriorYearTaxFacts.pay_above_ccnl states the pay above the CCNL of the year before, which the element is reduced by 'fino a concorrenza'; not stated, the run reads the individual elements and names the missing fact pay_above_ccnl.

!!! note "metalmeccanico-federmeccanica/part_time_elastic_clauses · overtime · impact yes · resolved"
    PART-TIME ELASTIC CLAUSES (CCNL 5 February 2021, PDF p. 57): 10% for a rearranged placement of the hours and 15% for an increase in duration up to 25% of the normal annual part-time hours. The caller states the hours in an OvertimeEvent of kind elastica_collocazione or elastica_aumento.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-11-15): OvertimeEvent kind elastica_collocazione pays the 10% on the moved hours, elastica_aumento the added hours at 15% (bands OT_ELASTICA_*).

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
| https://www.uilmnazionale.it/wp-content/uploads/2025/11/20251122-CCNL-Federmeccanica-Assistal-Fim-Fiom-Uilm_Ipotesi-di-accordo-siglata.pdf | altro | 2025-11-22 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2025/11/20251122-CCNL-Federmeccanica-Assistal-Fim-Fiom-Uilm_Ipotesi-di-accordo-siglata.pdf) |
| https://www.uilmnazionale.it/wp-content/uploads/2026/06/20260616-CCNL-Federmeccanica-Assistal-IPCA-Minimi-giugno-2026-trasferta.pdf | altro | 2026-06-16 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2026/06/20260616-CCNL-Federmeccanica-Assistal-IPCA-Minimi-giugno-2026-trasferta.pdf) |
| https://www.fiom-cgil.it/images/CCNL/INDUSTRIA/2021_02_05-CCNL-federmeccanica.pdf | altro | 2021-02-05 | [↗](https://www.fiom-cgil.it/images/CCNL/INDUSTRIA/2021_02_05-CCNL-federmeccanica.pdf) |
| Ipotesi di accordo di rinnovo del CCNL Federmeccanica-Assistal, 22 novembre 2025 (scansione firmata, UILM) | associazione | 2025-11-22 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2025/11/20251122-CCNL-Federmeccanica-Assistal-Fim-Fiom-Uilm_Ipotesi-di-accordo-siglata.pdf) |
| CCNL 22 novembre 2025 per l’industria metalmeccanica privata e della installazione di impianti, stesura definitiva firmata il 29 luglio 2026 (FIM-CISL) | associazione | 2026-07-29 | [↗](https://www.fim-cisl.it/wp-content/uploads/2026/09/CCNL-FedermeccanicaAssistal-2025_28.pdf) |

??? note "Coverage notes"
    CONSOLIDATED MINIMUMS: the values in base_salary are the 'consolidated table minimums' of the CCNL Federmeccanica-Assistal, which incorporate base pay, contingenza, and EDR into a single figure. For this reason fixed_allowances is empty for all levels.
    
    JUNE 2025 TRANCHE: values read in the signed minutes of 12 June 2025 (Federmeccanica, Assistal, Fim, Fiom, Uilm), all 9 levels.
    
    JUNE 2024 AND JUNE 2026 TRANCHES: June 2024 read in the signed minutes of 11 June 2024; June 2026 in the renewal of 22 November 2025, whose June 2026 tranche absorbs the IPCA share set by the minutes of 16 June 2026.
    
    SENIORITY INCREMENTS: recurring monthly additions under Art. 6, Sez. Quarta Tit. IV, of the CCNL of 5 February 2021 (physical pp. 175-176), where the amounts by level are read.
    
    APPRENTICESHIP: professionalizzante (annex of the CCNL of 5 February 2021, printed pp. 263-267, hires from 1 June 2021). Eligible levels: D2, C1, C2, C3, B1, B2, B3 (D1 and A1 excluded). Pay: 85% (first third), 90% (second third), 95% (third third), then classified at destination. Three duration tracks: 36m (standard), 30m (diploma EQF 4-7 consistent with profession), 24m (D2 serial repetitive production only).
    
    HOURLY DIVISOR: 173 hours/month (Section four, Title IV, art. 3).
    
    MONTHLY PAYMENTS: 13 (thirteenth month). The CCNL has no clause on a fourteenth month. The performance bonus/variable company element is not modelled (layer 3).
    
    INPS: the employer rates of contribution/2026/industria.json for an impiegato are IVS 23.81% plus 4.65% up to 15 employees (28.46%), plus 5.25% from 16 to 50 (29.06%) and plus 5.55% from 51 (29.36%); the cost table of the Ministry of Labour of June 2026 (DD 82 of 5 October 2026) applies 29.36%. INAIL (4.417% in that table) is not computed by the engine.
    
    JUN 2021, JUN 2022, JUN 2023 TRANCHES: read in the CCNL of 5 February 2021 and the signed minutes of 16 June 2023; four annual tranches (June 2021-2024) under the IPCA mechanism of the 2021 CCNL.
    
    OVERTIME/NIGHT/HOLIDAY: Art. 7 Sez. Quarta Titolo III of the CCNL of 5 February 2021 (physical pp. 160-161): for work not in shifts, overtime 25% for the first two hours and 30% after, night overtime 50%, holiday overtime 55%, night holiday overtime 75%, as the overtime bands model. The renewal of 22 November 2025 leaves the percentages of art. 7 ("Omissis", p. 35 of the ipotesi; pp. 120-121 of the definitive text) and adds only the 8% of the quote esenti (note below).
    
    SICKNESS (Sez. Quarta Titolo VI Art. 2): full pay for the first 122/153/214 days of the treatment chain and 80% after, by seniority band (up to 3 years, 3 to 6, over 6); comporto breve of 183/274/365 days over the sickness of the three years that end on the day; the chain restarts after 61 days of work; the first 3 days of the fourth short absence (at most 5 days) of a calendar year are paid 66%, of the fifth and later 50%. The history before the imported episodes, the seniority and the exemption of a short absence are facts: when they could change a sick day the run has a missing_fact blocker. The integration reaches the net pay (net_basis), the covered holidays the gross one (holiday.gross_basis), and nothing is due in the probation (after_probation).
    
    TRAVEL AND ON-CALL ALLOWANCES (Art. 7 Trasferta p. 61, Art. 6 Reperibilità p. 158 of the CCNL 2021; adjusted each June by IPCA per the renewal of 22 November 2025, p. 2): event-driven. From 1 June 2026 (minutes of 16 June 2026): trasferta intera 51.29, pasto 13.13, pernottamento 25.03; reperibilità by level group D1-D2-C1 / C2-C3 / B1+ per 16h worked day, 24h rest day, 24h holiday and per week. A StandbyEvent is paid at the rates of work_rules.standby_rules (from 1 June 2025; the earlier rates are not extracted) plus 5.00 for each call; a TravelAllowanceEvent with no daily_amount pays the quotas of work_rules.travel_allowance (from 1 June 2021), by the meals and the overnight stay the caller states.
    
    MULTI-WEEK SCHEDULE AND SHIFT COLUMN: the premiums of the orario plurisettimanale of Art. 5 as renewed on 22 November 2025 are the bands OT_PLURI (15%), OT_PLURI_SABATO (25%) and, for sudden needs, OT_PLURI_IMPROVVISO (20%) and OT_PLURI_IMPROVVISO_SABATO (30%), premium only; from the 81st hour of the schedule each rises by 8 points (time_supplements.multiweek_excess, on OvertimeEvent.multiweek_hours_before). The night-holiday work of Art. 7 rows h) and i) is paid by the FED_NOTTURNO_FESTIVO* supplement bands, the shift column of the overtime by OT_NOTTURNO_TURNI, OT_NOTTURNO_TURNI_EXTRA and OT_NOTTURNO_FESTIVO_TURNI for an event with in_periodic_shift.
    
    APPRENTICESHIP TRACKS (CCNL 5 February 2021, accordo sull'apprendistato, pp. 267-271): 36 months, reduced by 6 months for a diploma of level 4 QEQ or above (30), 24 for the D2 figures on assembly lines; each third at 85, 90 and 95% of the destination level.
    
    HOURLY RATE AND SUPPLEMENTS (Sez. Quarta Tit. III Art. 7, pp. 119-121 of the definitive text of the CCNL of 22 November 2025, rates untouched by the renewal): without a caller value the engine derives the hourly base (minimi, scatti and fixed allowances over 173) and the supplements on it: holiday 50%, 10% with a compensatory rest, night until 22 20%, after 22 30%, on shifts 25% from 22 to 6, night holiday 60% and 35%, on shifts 65% and 40%. The activities of gestione e manutenzione of the aziende impiantistiche with shifts over the 24 hours are the exception that keeps 20%, 60% and 35% (role impianti_24h). The caller states the hours of each kind: night work starts, for pay, 12 hours after the morning shift, and on shifts the rates of the hours from 22 to 6 go to 'ultime 8 delle 12 ore di lavoro notturno'. Whether the holiday hours are also paid on top of the monthly pay is not settled: a derived holiday supplement is provisional. Individual elements (merito, superminimi, cottimi) enter the hourly base when the caller states them (PeriodFacts.hourly_pay_elements). Absences: no clause sets the divisor of an absence deduction; the 1/26 of art. 9 (festività on a Sunday) is taken by analogy (work_rules.absence_rules, derived): the caller states AbsenceEvent.hourly_rate.
    
    LEAVE, PAR (Sez. Quarta, Titolo III, Art. 5, renewal of 22 November 2025 p. 33): the settore siderurgico (EmployerProfile.subsector steel) accrues 124 hours in place of 104, every other firm (subsector general) 104, and the turnisti on 15 or more weekly shifts including the night shift (Employment.qualifying_shifts) 8 hours more. The further 4 hours from 2027 at 18 or more weekly shifts and 4 more from 2028 at 21 for the non siderurgico workers are permit extra_hours on Employment.weekly_shifts. The hour of the sottosettori of the accordo of 16 July 1979 (8 hours a year) goes to the workers holding the role sottosettore_1979 hired by 31 December 2012. The 8 hours of the siderurgico turnisti are paid with the thirteenth (extra_hours paid_with_thirteenth).
    
    LEAVE AT TERMINATION (Sez. IV, Tit. III, Art. 10, p. 125 of the definitive text): 'L'indennità dovuta al lavoratore per le giornate di ferie non godute è costituita dalla retribuzione giornaliera globale di fatto'. No clause defines that daily pay as a fraction of the monthly pay. The engine pays a day of ferie at 1/21.625 of it (173 hours over 8, on the week of five days of the four weeks) and an hour of PAR at 1/173. The other reading takes the 1/26 of art. 9 (p. 123), the pay of a festività on a Sunday.
    
    APPRENTICE SENIORITY (Disciplina dell'apprendistato professionalizzante, Art. 13, p. 272 of the CCNL 5 February 2021): the apprenticeship counts for the aumenti periodici of the worker kept in service for 65% of its length; no increment during it (seniority_increments.apprentice_amount 0.00). Dual apprentices kept in service: the first level counts for 50% of its length for every institute (definitive text of 22 November 2025, annex of the first level, art. 8, p. 231), the third level whole and for 65% in the aumenti periodici (annex of the third level, art. 7, p. 235). The caller states the seniority so counted.
    
    LEAVE, CONTO ORE (Sez. IV Tit. III Art. 5, p. 156): the PAR not taken in their year are carried 24 more months and the residual is paid with the December pay of the second year after, at the pay of that run (work_rules.leave_rules.permit_deadline, carry_years 2).
    
    LEAVE, CONTO ORE: the hourly elements of Tit. IV art. 3 are included in the PAR payout at expiry when the caller states hourly_pay_elements (zero confirms none; missing blocks payment). The PAR and the ferie left when the employment ends before the expiry are paid at the termination (work_rules.leave_rules.termination).
    
    Art. 9 (Sez. IV Tit. III): the holidays of letters b and c in a sickness, a work injury or the compulsory maternity leave reach 100% (sickness_rules.holiday, insured_absence.injury.holiday, insured_absence.maternity.holiday). Letter c) is the patron saint of the workplace or the festivity agreed locally in its place, and for Rome SS. Pietro e Paolo (29 June, letter b point 4): the request states that date as EmployerProfile.patron_saint_day.
    
    COMPORTO PROLUNGATO (Sez. Quarta Titolo VI art. 2, CCNL 5 febbraio 2021 PDF pp. 200-201, https://www.uilmnazionale.it/wp-content/uploads/2022/11/CCNL-140x206-DEF-Fim-Fiom-Uilm-1.pdf, sha256 620e18590c0ebe3a4cdc36c367a4005b9775eae60b359914e8b6f286a2479147; kept by the ipotesi of 22 November 2025): 'Il lavoratore ha diritto ad un periodo di conservazione del posto, definito comporto prolungato, nei seguenti casi: – evento morboso continuativo con assenza ininterrotta o interrotta da un'unica ripresa del lavoro per un periodo non superiore a 61 giorni di calendario; – quando si siano verificate almeno due malattie comportanti, ciascuna, una assenza continuativa pari o superiore a 91 giorni di calendario; – quando alla scadenza del periodo di comporto breve sia in corso una malattia, compresa la prognosi prevista nell'ultimo certificato medico, pari o superiore a 91 giorni di calendario.' 274/411/548 days by seniority over the absences of the three years before the last episode (sickness_rules.cumulation.prolonged); the 80% runs to the end of the comporto reached. The 30/45/60 days of a certified disability from 2026 stay unmodelled.
    
    PIECEWORK IN THE ABSENCES (definitive text of the CCNL of 22 November 2025, signed on 29 July 2026, p. 236; Section four, Title VI): the sickness (art. 2, p. 160) is topped up to the 'normale trattamento economico complessivo netto che avrebbe percepito se avesse lavorato', the injury (art. 1, p. 156) to what the worker 'avrebbe percepito se avesse lavorato', the maternity (art. 4, p. 162) has 'l'intera retribuzione globale': the piecework profit is part of both. The clauses do not say how the profit is measured. It is an hourly quantity and the text asks for what the worker 'avrebbe percepito se avesse lavorato', so each hour he would have worked in the days away holds the hourly average: 60.00 for five days, Monday to Friday, at 1.50 euro an hour. The other reading takes the days over 26 as the fixed pay does, 259.50 x 5 / 26 = 49.90. A month is of 173 hours whatever its working days, and the hours away are never over it. The average is that of the quarter before, the window of the ferie (Title III art. 10, p. 124: 'l'utile medio di cottimo realizzato nei periodi di paga del trimestre immediatamente precedente la corresponsione delle ferie'); the text of the sickness names none. The holiday of a weekday counts for the hours of the day: art. 9 (p. 124) brings a holiday of points b) and c) in a sickness, an injury or a maternity to 'l'intera retribuzione globale', and L. 260/1949 art. 5 pays it to who is paid by piecework on the 'media oraria'. In a reduced band the average has the rate of the band. The run pays it when PeriodFacts.piecework_hourly_average is stated and gives a notice when a pieceworker is away without it. The compulsory paternity leave and the 90 days of gender-violence leave INPS pays have it in the TFR base alone: the law pays them on another base ('voci fisse e continuative', D.Lgs. 80/2015 art. 24 c. 4); the months the CCNL adds to the second, 'retribuiti' with no base named, have it as pay. TFR PAST THE COMPORTO: the injury (p. 157) and the sickness (p. 161) are useful for the TFR 'nei limiti dei periodi fissati per la conservazione del posto'. The run keeps the pay in the TFR base past the comporto too, while the employment goes on, as art. 2120 c. 3 c.c. sets no end, and the average follows it. The strict reading takes both out: for a C3 with its scatti, hired in January 2020, 2,247.18 a month in March 2026, 166.46 of TFR a month, 19.22 more with the average at 1.50 euro an hour. The marriage leave (Title VI art. 3, p. 161) has the same words, and so do some permits: the run adds no average to them by itself, and the hours are stated as a PieceworkEvent with the guarantee average, as those of the ferie.
    

## Raw data

The contract file this page is generated from: [`agreement/metalmeccanico-federmeccanica.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/metalmeccanico-federmeccanica.json).

## Usage example

```python
--8<-- "docs/examples/agreement/metalmeccanico-federmeccanica/example.py"
```
