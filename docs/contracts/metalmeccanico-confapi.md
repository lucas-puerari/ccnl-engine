# CCNL Metalmeccanici Piccola Industria (Unionmeccanica-Confapi)

| | |
|---|---|
| **CNEL code** | `C018` |
| **Sector** | metalmeccanico |
| **Family** | `metalmeccanica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2017-07-03 |
| **Workers (est.)** | ~350k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🏁 Production |

[← Contracts index](index.md)

??? note "Signatories"
    - Unionmeccanica-Confapi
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
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | base_salary |

14 documented simplification(s) and 0 missing feature(s): see [Known simplifications](#known-simplifications).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Extraction review** | 🔴 Unverified | Whether a person checked the extracted file against its sources |
| **Rule provenance** | 106 verified / 15 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🟢 Verified | The confidence the ruleset declares as a whole |
| **Readiness** | 🏁 Production | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2017-07-03 |
| **Last review** | 2026-12-26 |
| **Latest salary tranche** | 2028-06-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-13 | claude-opus-5-5 (ai) | Every payable rule read in the signed texts: the CCNL of 3 July 2017, the verbali on the minimi of 11 June 2024, 19 June 2025 and 17 June 2026, the accordo of 24 July 2025 and the renewal of 4 June 2026, for the production tier. | corrected | 70 records verified, 8 derived; the salary tables and the work rules cited aggregator pages and now cite the signatories' texts. The scans have no text layer: their quotes are OCR.<br>September 2025 minimi: the file re-parametrised the tranche; the signed accordo of 24 July 2025 prints 1603.45, 1770.79, 1964.74, 2195.87, 2354.36, 3054.74 for levels 1, 2, 3, 5, 6, 9 (one to five cents above).<br>Added the June 2027 and June 2028 tranches of the renewal of 4 June 2026 (ratified 23 July 2026); June 2026 closed at 2027-06-01.<br>Left derived: level 1 June 2024 and levels 1, 2, 4, 5, 9 June 2025, where the verbale that set the tranche and the later restated tables differ by one to five cents; the daily divisor 1/26 (no clause on absences); the leave tiers, whose 'oltre 10 anni' and 'oltre i 18 anni' are read as 120 and 216 completed months.<br>Overtime per Art. 29 column 'non a turni': 20% day, 50% night, 55% holiday and rest day, 75% night holiday (were 15/40/50/60); the base is the retribuzione globale di fatto (gross_incl_allowances).<br>Leave per Art. 33: 20 days, 21 over 10 years, 25 over 18 years (was 22 flat); left derived for the reading of the seniority thresholds.<br>Sickness per Art. 55: full pay for 2/3/4 months and half for 4/6/8 more over a 3-year window, comporto 6/9/12 months, net basis (was 60%/75%/180 days).<br>Fondapi 2.0%/1.2% from 2021-06-01 (Art. 50), not 2026-01-01; hourly divisor 173 from 2021-06-01 (Art. 40).<br>Apprenticeship: the 30- and 24-month tracks of Art. 10 added (limitation apprenticeship_36_months_assumed closed); no seniority during the apprenticeship (Art. 10 p. 49, limitation apprentice_seniority closed).<br>Not modelled pay clauses gathered in the limitation confapi_unmodelled_pay_elements; fondapi_base_elements narrowed to the indennità di funzione of the quadri. |
| 2026-10-17 | claude-opus-5-5 (ai) | The minimi of 2025 and 2026 against the accordo of 24 July 2025 and the verbale of 17 June 2026, the derived minimi of 2024 and 2025, and a year and a termination of a 5th level impiegato against a hand oracle. | confirmed | 5th level (scans read by OCR): 2.195,87 from 1 September 2025 and 2.245,87 from 1 June 2026 in both documents. Match.<br>The 6 derived minimi of June 2024 and June 2025 stay derived: for each the verbale that set the tranche and the later accordo and renewal print amounts one to five cents apart (for example 1.752,96 against 1.752,97 at the 2nd level); the file keeps the verbale in force for the months it covers and records both. The derived absence and leave rules state their transformation of a cited text. No primary states any of them directly.<br>Hand oracle (tests/knowledge/ccnl_engine/period/sector, scenarios confapi-year and confapi-june): a 5th level impiegato hired on 1 January 2026 by an employer with 50 employees, across the tranche of June 2026; every payment and the year (gross, contributions, tax, net, TFR, employer cost) match the engine to the cent. The CCNL now covers every total of the definition of done. |
| 2026-10-19 | claude-opus-5-5 (ai) | Hourly base of the time supplements and the supplements of ordinary night, holiday, Sunday, rest-day and shift work, read in the cited articles of the national text (text layer, or OCR of the scanned pages). AI review only: the same model extracted and checked the values. | confirmed | hourly_base_method gross_incl_allowances (was gross_incl_allowances), now verified: the engine reads it to derive the hourly rate of an event without one.<br>Supplement bands added: CONFAPI_FESTIVO, CONFAPI_FESTIVO_RIPOSO.<br>Bands left out where the rate depends on facts the request does not carry or the text is unconfirmed; listed in the coverage note HOURLY RATE AND SUPPLEMENTS. |
| 2026-10-19 | claude-opus-5-5 (ai) | Leave accrual: the ferie twelfths and month rule, the hours of each permit bucket (ROL, ex festività or the pooled PAR), the new-hire ramps and the basis of the indemnity for the residual leave at termination, read on the text cited by each rule. An AI review: the extractor is also the verifier. | confirmed | The values stated are those of the quoted clauses; what the texts leave open (month fractions, termination divisors, schedules and shift patterns) is not modelled and is recorded in the coverage notes. |
| 2026-10-20 | claude-opus-5-5 (ai) | The pricing of the seniority increments matured before a change of level (Art. 41 - Aumenti periodici di anzianità). | corrected | Art. 41 - Aumenti periodici di anzianità (p. 116): the earlier increments take the amounts of the new level from the change: seniority_increments.on_promotion. |
| 2026-10-20 | claude-opus-5-5 (ai) | Whether the individual elements of the worker (superminimi, aumenti di merito, assegni ad personam) enter the hourly base of overtime and supplements (Art. 38 - Mensilizzazione). | corrected | Art. 38 - Mensilizzazione: individual elements included in the hourly base: work_rules.time_supplements.individual_elements. |
| 2026-10-31 | claude-opus-5-5 (ai) | The basis of the indemnity for the leave not taken at the end of the employment, searched for a divisor of the daily pay in the CCNL of 3 July 2017 (Artt. 15, 29, 32, 33, 40) and in the OCR of the 2025-2028 renewal. | confirmed | Art. 33 pays a day of ferie at the 'retribuzione giornaliera globale di fatto' and no text read divides the monthly pay into it for the generality of workers. No termination basis is recorded.<br>Names of 26 December 2026, the file no longer has the old ones: 'work_rules.leave_rules.termination absent' is work_rules.leave_rules; 'coverage.notes[LEAVE AT TERMINATION]' is coverage.notes.22.text. The value itself changed since: a later entry recorded the basis this one did not find. |
| 2026-11-02 | claude-opus-5-5 (ai) | Art. 29 row h (PDF p. 101). | corrected | Art. 29 row h: notturno e festivo 60%, 55% for shift workers (role turnista). |
| 2026-11-02 | claude-opus-5-5 (ai) | Art. 29 row b (PDF p. 101). | corrected | Art. 29 row b: ordinary night 25% until 22 (NightShiftEvent.before_22) and 35% after for the workers not on shifts, 25% for shift workers (role turnista). |
| 2026-11-07 | claude-opus-5-5 (ai) | Art. 48 (PDF p. 122) and the renewals of 26 May 2021 and 4 June 2026 for amendments to it. | confirmed | Art. 48: 485 EUR a year with the June pay, to the workers in service on 1 January in firms without second-level bargaining with economic content, prorated by the months of the year before (a fraction above 15 days a month), reduced up to its amount by the pay above the CCNL, out of the TFR base, paid at the settlement on an earlier termination, of the competence of the year of payment.<br>The ipotesi of 26 May 2021 and the renewal of 4 June 2026 do not mention the element (OCR of their 23 and 41 pages). |
| 2026-11-08 | gpt-6-sol (ai) | CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer. | confirmed | Added work_rules.insured_absence.maternity.<br>Added work_rules.insured_absence.injury. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 98 (printed p. 182), Premesse p. 12 and the renewals of 26 May 2021, 24 July 2025 and 4 June 2026 for amendments to it. | corrected | Art. 98 sets 69.72 (quadri A) and 49.06 (quadri B) from 1 January 1991 and 32.75 for the quadri B of the oreficeria sector, without a date.<br>No renewal of 2021, 2025 or 2026 amends Art. 98 (an independent reading of the three signed texts found none).<br>Art. 50 p. 123 counts the indennità di funzione quadri in the 'retribuzione FONDAPI': added to the base of the fund.<br>An independent reading flagged that the 9th category also holds workers outside the declaratoria of the quadri A: the 69.72 is paid with the role 'quadro' on level 9 too; it confirmed Art. 50 (both contributions on the retribuzione FONDAPI) and found no absorption or 13th-month clause on Art. 98.<br>Names of 26 December 2026, the file no longer has the old ones: 'levels[9].fixed_allowances' is levels[8].fixed_allowances. |
| 2026-11-08 | gpt-6-sol (ai) | The conto ore of the PAR not taken, the hourly pay of art. 38 and the leave settlement code path, by a separate model session in two rounds. | flagged | Round 1 found the payout blocked by the missing termination basis: the deadline now values the hours by the hour (PermitDeadline.permits_hourly), the termination path unchanged.<br>Round 2 confirmed the year offset (December of the second year after), the hourly valuation as the general hourly pay 'ai fini dei vari istituti contrattuali', and the test amounts (C3 131.27, level 5 132.42).<br>Flagged: the hourly pay of art. 38 adds the hourly elements (incentivi, cottimo), which the engine leaves out; kept under par_conto_ore_hourly_elements. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 32(a,b,c) and holiday-in-absence paragraph, cached PDF pp. 104-105. | confirmed | Art. 32 excludes letter a) (25 April, 1 May and 2 June); the national calendar includes these, so a blanket sickness holiday rule would overpay. Injury and patron saint also remain unmodelled.<br>Names of 26 December 2026, the file no longer has the old ones: 'coverage.notes.holiday_during_injury' is coverage.notes.26.text. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 32 and Art. 38 of the 2017 CCNL, physical PDF pages 104 and 112, former-worker holiday hours and December pay. | confirmed | The Sunday daily quota already exists. Former legal operai receive 80 minutes for weekday holidays and January weekend Epiphany, subject to company offset; former Part One workers in service on 2008-12-31 receive a non-absorbable 11h10 December annual payment. |
| 2026-11-08 | claude-opus-5-5 (ai) | Art. 32 p. 104 and Art. 38 p. 112: local patron, 2009 effective date and termination settlement. | confirmed | Local patron is letter c of Art. 32; the 80-minute entitlement starts in 2009. Art. 38 pays the annual amount with December wages, without an express earlier termination advance. Hourly cottimo and other hourly elements remain outside the computed base. |
| 2026-11-09 | claude-opus-5-5 (ai) | PAR supplements of Arts. 21, 22 and 24 of the 2017 PDF and Art. 22 of the 2026 renewal, checked against cached PDFs. | confirmed | General 104 hours; entire-workforce sectors and eligible rotations add eight hours each; all employers add four hours from 2029. Unit headcount, restricted production areas, steel monetisation and company offsets remain limitations. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 32 pp. 104-105, letter b and c holidays during reduced sickness, maternity and injury pay. | confirmed | Letter a is excluded; 4 October is absent; letter c includes the stated local patron day. Maternity local patron and substitute days remain outside its holiday calendar. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 23 and Art. 29 paragraph 2 of the cached 2017 CCNL, physical PDF pages 94 and 102; immediate banked overtime premium only. | confirmed | The bank election covers every overtime hour worked in a month; banked hours pay 50% of the applicable premium immediately, with rest and any residual payout deferred. Flexible hours are not overtime and need a separate schedule model.<br>Names of 26 December 2026, the file no longer has the old ones: 'coverage.notes.flexibility_and_hours_bank' is coverage.notes.24.text. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 10 p. 49 apprenticeship credit towards seniority increments. | corrected | Art. 10 counts the apprenticeship at 65% towards the increments of the worker kept on from 1 November 2018; added apprenticeship_credit_share 0.65 and resolved the limitation. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 38 hourly elements and Art. 22 expiry of PAR, cached PDF pp. 93-94 and 112; expiry valuation only. | corrected | Hourly remuneration is added to monthly pay / 173 at expiry when supplied by the caller; no termination payout basis appears in the cited clause. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 32(b,c), physical PDF pp. 104-105, maternity holiday and local holiday selection. | confirmed | The maternity holiday target exists; letters b and c cover reduced-pay pregnancy and puerperium holidays. The employer-stated patron date can denote the locally agreed substitute or 29 June in Rome; neither is inferred without the local fact.<br>Names of 26 December 2026, the file no longer has the old ones: 'coverage.notes.holiday_outside_calendar' is coverage.notes.26.text. |
| 2026-11-15 | claude-opus-5-5 (ai) | Comporto breve and pay of art. 55 against the research of a separate model session; quotes checked on the text layer of the source. | corrected | Replaced 100% for 180 days of one episode with the bands of art. 55: 2+4, 3+6, 4+8 months at full and half pay, comporto 6/9/12 months over three years. |
| 2026-11-15 | gpt-6-sol (ai) | Comporto breve and pay bands of art. 55, read by a separate model session on the 2017 text and the 2026 renewal. | confirmed | Confirmed: comporto breve 6/9/12 months over the three years before the last episode, full and half pay 2+4, 3+6, 4+8 months over the same three years; the 2026 renewal keeps them and adds the disability extension. |
| 2026-11-15 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: bands[0:night_shift]. |
| 2026-11-16 | claude-opus-5-5 (ai) | Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256. | corrected | Applied: work_rules.parental_hourly. |
| 2026-12-04 | claude-opus-5-5 (ai) | Minimi from 1 June 2025 against the signed tables of 19 June 2025, 24 July 2025 and the renewal of 4 June 2026 (pi job). | corrected | Corrected by one to five cents: 1: 1587.26 -> 1587.31; 2: 1752.96 -> 1752.97; 4: 2029.28 -> 2029.27; 5: 2173.76 -> 2173.77; 9: 3023.98 -> 3023.99<br>PAR 2027-2028 for units of at least 50 employees declared as a limitation. |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta allowance against the signed text. | corrected | The file had no travel allowance. |
| 2026-12-07 | claude-opus-5-5 (ai) | The open items of the completeness report: sickness art. 55, child sickness and oncological permits, PAR, conto ore, flexibility and hours bank, art. 29 shift column, holidays, six-day ferie, standby, IPCA top-up. | corrected | The renewal of 4 June 2026 lists 4 October in letter b) of art. 32: the holiday top-ups of sickness, maternity and injury no longer exclude it.<br>Art. 55: comporto prolungato with its full pay when the illness passes the comporto breve, pay count exclusions and doubled short absences, disability extension of a comporto passed from 4 June 2026.<br>Art. 28 reperibilità of 2024-2026 read on the signed verbali; art. 29 shift column and row i; art. 23 flexibility; art. 29 banked hours to the PAR account.<br>Art. 21 a) PAR on the production areas, art. 24 steel shift hours paid with the tredicesima, renewal 2027-2028 unit hours; art. 33 six-day ferie; art. 58 bis child sickness days. |
| 2026-12-10 | claude-opus-5-5 (ai) | Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed. | corrected | The sickness note opened with a list of unmodelled items (confapi_unmodelled_pay_elements, removed) that the cumulation now holds (prolonged, pay_count, disability); removed.<br>The FONDAPI note said the quadri function allowance was not held (fondapi_base_elements, removed); minimum_allowances holds it. |
| 2026-12-11 | coding-agent (ai) | Correct the coverage note on EDR against art. 50(2) of the 2017 CCNL; no monetary value changed. | corrected | PDF p. 123, art. 50(2): 'un’aliquota ragguagliata al valore cumulato dei minimi conglobati, EDR, indennità di funzione quadri ed elemento retributivo per la 8a e la 9a categoria'. This distinguishes EDR from the minimi for the FONDAPI base; it does not source EDR amount or eligibility. |
| 2026-12-11 | coding-agent (ai) | Add the EDR of the Protocollo 31 luglio 1992 to every level. | corrected | Protocollo 31/7/1992 (CONFAPI among the signatories): 'Elemento Distinto dalla Retribuzione, di lire 20.000 mensili per 13 mensilità', no hire-date condition: EUR 10.33.<br>Consolidated CCNL after the 2021 renewal, PDF p. 182, art. 50(2): 'minimi conglobati, EDR, indennità di funzione quadri' as separate items. |
| 2026-12-13 | gpt-6-sol (ai) | Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked. | corrected | R1 — **MISMATCH**: claimed absent termination rule actually includes unsourced 21.625 divisor; coverage note falsely says no payout. R2 — **MATCH**: night/holiday 60% non-shift, 55% shift. R3 — **MATCH**: before 22 25% both; after 22 35%/25%. R4 — **MATCH**: €485, June, >15-day fractional month. R5 — **MISMATCH**: category-9 is index 8, not 9; Fondapi base omits EDR €10.33/month (up to €0.2066 employer contribution). R6 — **MATCH**: Art. 32(b,c) injury top-up, including 2026 holiday addition. R7 — **UNVERIFIABLE overall (MATCH entitlement)**: 80-minute holiday and December 11h10m confirmed, exit treatment not specified. R8 — **UNVERIFIABLE overall (MATCH date/local holiday)**: 2009, patron/substitute and January Epiphany supported; no explicit pre-December exit disposition. R9 — **MATCH**: 104h plus conditional 8h and 2027–29 4h; steel shift hours monetized. R10 — **MATCH**: reduced-pay sickness/maternity/injury Art. 32(b,c) top-ups only. R11 — **MATCH**: bank pays 50% of overtime premium now; flexibility 15%/20%. R12 — **MATCH**: retained apprentice gets 65% seniority credit from November 2018. R13 — **MATCH expiry / stale provenance**: 24-month expiry hourly valuation; termination claim in provenance contradicts current JSON. R14 — **MATCH**: maternity letter b/c, local substit<br>Corrected: the EDR enters the Fondapi base (Art. 50 c. 2), as the coverage note already said; the notes on the leave and the PAR at termination describe what the engine pays; the Fondapi page hash refreshed (rate and base unchanged). Kept as engine conventions: the 30-day month of the comporto counts and the daily ferie pay of 8 hours at the Art. 38 hourly.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 32 to 22, out go what the packets of this file read in part or not at all and what is no value of a source (work_rules.leave_rules.termination absent, coverage.notes[LEAVE AT TERMINATION], levels[9].fixed_allowances, coverage.notes.holiday_during_injury, coverage.notes.flexibility_and_hours_bank, coverage.notes, coverage.notes.holiday_outside_calendar, parameters.employer_funds.0.provenance.note, work_rules.sickness_rules.provenance.note, coverage.notes.0.text). With them go 9 of the 18 ids of rechecks, whose list the entry no longer covers: 2026-10-31-ai-leave-termination, 2026-11-08-ai-confapi-quadri-allowance, 2026-11-08-ai-confapi-holiday-scope, 2026-11-09-confapi-bank-premium, 2026-11-09-ai-confapi-apprentice-credit, 2026-11-10-confapi-maternity-local-holiday, 2026-11-15-ai-metalmeccanico-confapi-sickness-cumulation, 2026-12-10-ai-metalmeccanico-confapi-stale-notes, 2026-12-11-ai-confapi-edr-note. |
| 2026-12-22 | claude-opus-5-6 (ai) | The daily hour threshold of the overtime bands: which hours of the day it counts. | confirmed | Row g) (p. 101) pays the turnisti 40% for the 'prime 2 ore' of night overtime and 45% for the 'ore successive'; overtime is the work past the weekly or the agreed daily schedule and is kept within two hours a day: the two hours are read per day and the engine now places them from the events of the day. Daytime overtime is a flat 20%, with no daily tier. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holidays paid on a Sunday: Capitolo V, Art. 32 - Festività, PDF p. 104. | corrected | Art. 32 letter c) lists the 'giorno del S. Patrono del luogo ove è ubicata la sede di lavoro' and pays 'una delle festività' on a Sunday a 26th; the 4 October of the ipotesi of 4 June 2026 was not read again. |
| 2026-12-23 | claude-opus-5-6 (ai) | How long the maternity top-up lasts: Art. 57 - Trattamento in caso di gravidanza e puerperio, PDF p. 140 (page image). | corrected | The file counted 150 days of leave, which the clause does not say: The clause counts the months around the birth, so the leave of a late birth is inside them. A leave extended by law has "il trattamento complessivamente più favorevole" of the contract and the law, and the whole pay is above the 80% of the law: general criterion. The reading not taken: the whole pay for the two and three months of the clause, then the indemnity of the law.<br>The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone. |
| 2026-12-23 | claude-opus-5-6 (ai) | The passages from the second to the third category by the months at it (art. 11 C, points III and IV, p. 83), and the renewals of 2021 and 2026 for a change of them. | corrected | A worker past the months of a passage was paid at the level before with no word on it. |
| 2026-12-23 | claude-opus-5-6 (ai) | The holiday falling in a sickness: Art. 32 (pp. 104-105) of the 2017 text; the 2026 renewal was not read again in full. | corrected | The holiday was measured on the net pay as the ordinary days of art. 55; art. 32 says 'retribuzione globale', without 'netta'. |
| 2026-12-23 | claude-opus-5-6 (ai) | The Sunday of a worker who rests on another day: Art. 29, rows d), f) and m), PDF pp. 101, and art. 32, PDF p. 104 (page images). | corrected | The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days, and the table has rows of its own for the festive overtime with a compensatory rest: 35% by day, 55% at night, 50% at night in shifts.<br>The ordinary hours of that Sunday had no rate and stopped the run: row d) pays them 10%. |
| 2026-12-24 | claude-opus-5-6 (ai) | The function allowance of the quadri, art. 98, read on the image of p. 182 of the CCNL of 3 July 2017. | corrected | Art. 98: 69.72 for livello A, 49.06 for livello B, and 'Ai Quadri livello B inquadrati nel punto d) parte IV delle Premesse (settore oreficeria) verrà riconosciuta la somma di euro 32,75'. The amounts are those of the file.<br>The stated category quadro now holds the role 'quadro': without the exclusion a quadro B of the oreficeria would be paid both, 81.81 and not 32.75. |
| 2026-12-24 | claude-opus-5-6 (ai) | Work injury, sickness in the probation, weeks of the discontinuous workers, notice, permits of a month in part, trasferta, standby, cash handling, union dues and first category: arts. 7, 10, 15, 21, 22, 28, 32, 46, 54, 55, 75 and 86 of the CCNL of 3 July 2017 and art. 11 of the renewal of 26 May 2021, with the renewals of 26 May 2021 and 4 June 2026 read for a change of them. | corrected | The work injury had the INAIL indemnity alone, with no top-up.<br>A discontinuous worker of 44 or 48 hours was paid the month of 40.<br>A sickness or an injury within the notice of a dismissal did not suspend it, and an apprentice let go at the end of the training was owed the notice of the level, not 15 days.<br>A sickness in the probation was topped up, and a month served in part accrued no permits.<br>The hours of travel, the 10% of the harsh sites and the ten days of illness of the trasferta were missing.<br>The standby entered the TFR base, which art. 28 excludes.<br>The cash handling allowance, the union dues and the closure of the first category were in no field. |
| 2026-12-24 | claude-opus-5-6 (ai) | Disciplinary fine, overtime and premiums in the TFR, supplementary and elastic hours, piecework, marriage leave, medical permits, gender-violence leave and recall to arms: arts. 4, 37, 56, 59, 74 and 77 of the CCNL of 3 July 2017, art. 65 bis of the renewal of 26 May 2021 and art. 55 bis of that of 4 June 2026. | corrected | The cap of a fine was the four hours of the law, not the three of the minimo.<br>The premiums on regular night, shift and holiday hours were out of the TFR base, with a notice.<br>The supplementary and elastic hours of a part time and the piecework stopped the run for want of a rate.<br>The marriage leave of an operaio left the seven days of INPS to the employer, and the medical permits had no top-up.<br>The leave for gender violence ended with the 90 days of INPS, and a recall to arms had no pay of the law. |
| 2026-12-24 | claude-opus-5-6 (ai) | First- and third-level apprentices, their ferie and permits, the welfare, the extraordinary union quota, the permits of the steel sector, the missed medical check and the parental leave: arts. 10 bis, 10 ter, 21, 24, 52, 54 and 58 of the CCNL of 3 July 2017, art. 52 of the renewals of 26 May 2021 and 4 June 2026 and the declaration of the unions in the latter. | corrected | The apprentices of the first and of the third level had no pay rule.<br>The welfare of 200 euro a year was missing.<br>The extraordinary quota of December was missing.<br>The six groups of 8 hours of the steel sector were missing.<br>A missed medical check did not take the employer's sick pay away.<br>The silence on the pay of the parental leave was not recorded.<br>The staff in service on 17 July 1979 had the five increments of the table and no question. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading, between 15:55 and 16:01 UTC, of the clauses on pay, paid time, absences and the end of the employment of the CCNL of 3 July 2017 (pp. 24-228 and 238-243: the pages that are images, 221-222, 229-237 and 244-260, had no text for it), of the renewals of 26 May 2021 and 4 June 2026, of the accord of 24 July 2025 and of the minutes of June 2024, 2025 and 2026. It listed the rules and amounts from the texts alone; the list was then compared with the census, to find the clauses without a row. | corrected | The welfare of art. 52 had no census row and no data: added.<br>Census rows added for the extension of the apprenticeship, the exit permits, the moved day of rest, the end for a late payment or a death, the notice of who is suspended, the job search, the precautionary suspension, the awards of 1994, the continuous training and the TFR of 1998 and 1999.<br>The minimo of level 3 of June 2026 was read as 2,009.18 on the OCR of the minutes of 17 June 2026: the image prints 2,009.48, as the accord of 2025 and the renewal of 2026 do and as the data has. |
| 2026-12-24 | claude-opus-5-6 (ai) | Pay of the workers hired only for a lot of line works, and the welfare of 2025: art. 7 XI a) of the CCNL of 3 July 2017 and the table of the former contingenza annexed to the ipotesi of 25 January 2008, read on the page image. | corrected | The 30% of the line workers was a notice alone, for want of the former contingenza: 517.51 a month at level 5.<br>The 200 of welfare for 2025 is in the common declaration of 17 January 2025, printed by a union flyer. |
| 2026-12-24 | claude-opus-5-6 (ai) | The sick pay while a cassa integrazione or a contratto di solidarietà reduces the hours: art. 25 of the CCNL of 3 July 2017, on the image of p. 96, with D.Lgs. 148/2015 art. 3 c. 7 and the INPS message 1822 of 30 April 2020. Recorded at 2026-12-24T18:27:06Z. | corrected | The clause was in no field: an illness in a period of reduced hours had the whole sick pay of art. 55, above the net pay of the colleagues in the cassa integrazione.<br>The engine cannot know of a cassa integrazione: the net pay of the days is an optional input, and without it the ordinary sick pay stands. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading, from 18:10:59 UTC, of the image of the table of the former contingenza annexed to the ipotesi of 25 January 2008, cropped to the table, without the data. | confirmed | The nine monthly amounts are those of the file: 511.10, 513.84, 515.86, 517.61, 520.83, 523.18, 526.69, 530.58 and 535.38, 'conglobati nei minimi contrattuali dal 1° luglio 1999'. |
| 2026-12-24 | gpt-6-sol (ai) | 42 blind questions, from 18:18 UTC, on the text layer of the CCNL of 3 July 2017 (pp. 24-260, but the pages that are images), of the renewals of 26 May 2021 and 4 June 2026 and of the accords on the minimi, without the data nor our answers. | corrected | The same: the minimi of the four dates, the increments, the divisors 26 and 173, every rate of overtime, shift, night and holiday work with and without a rest, the flexible hours, the part time, the holidays on a Sunday with the patron saint and 4 October, the function allowances, the passages, the 6% of the cash handling, the standby with the 85% of the travel and the 5.00 of the call, and the trasferta of June 2026, the piecework, the fine, the union dues and the quota of December, the welfare of 2022-2024 and of 2028, the health fund, the sickness with the stays of more than ten days and the illnesses of more than 21 out of the count, and its missed check, the injury, the maternity, the six months for gender violence, the marriage leave, the ten hours of 2026, the ferie, the permits, the notice, the apprentices of the three kinds, the perequativo and the pension fund.<br>The illness in a cassa integrazione: 615.55 and 173.61 gross for a net of 1,700 and of 1,300 with 1,142.87 of INPS, and nothing for 1,100, as the engine. It finds two readings of 'fermi restando i limiti di trattamento economico', the amount of the sick pay or its months: the file took the amount as a ceiling and now takes the months, the reading more favourable to the worker.<br>The function allowance of a quadro B of the oreficeria: it reads 32.75 on top of 49.06, 81.81 a month, where the file pays 32.75 in its place. Art. 98 (p. 182) gives the amount of the quadri B and then 'la somma di euro 32,75' to those of the oreficeria, without 'in aggiunta': the file stays, a declared reading that pays 49.06 a month less.<br>Silent or ambiguous for it, and declared readings of the file: the welfare of 2025-2027, the regular premiums, the EDR and the cash handling in the TFR, the 48 hours of the steel sector on top of the other permits, the full or half pay of an injury past the first months, the days of a late birth.<br>The table of the former contingenza, which these pages do not hold, was read blind apart (2026-12-24-gpt-metalmeccanico-confapi-contingenza-table).<br>The minimo of level 3 of June 2026 is again 2,009.18 on its OCR of the minutes of 17 June 2026: the image prints 2,009.48.<br>The checked list of this entry had been copied from the earlier entries it rechecks and was corrected on 26 December 2026: cut from 31 to 28, out go what the packets of this file read in part or not at all and what is no value of a source (work_rules.travel_allowance, work_rules.standby_rules, parameters.health_funds). With them go 3 of the 12 ids of rechecks, whose list the entry no longer covers: 2026-12-24-ai-metalmeccanico-confapi-absence-week-notice-travel, 2026-12-24-ai-metalmeccanico-confapi-dual-apprentices-welfare-steel, 2026-12-24-ai-metalmeccanico-confapi-line-workers. |
| 2026-12-24 | claude-opus-5-6 (ai) | What an unpaid absence of some hours deducts, read on the page of the signed text: the price of the hour, and whether a clause stops the hours of a date at the day. | corrected | One hour of absence, until now refused without AbsenceEvent.hourly_rate, deducts 1/173: 13.27 at level 5 in April 2026. The day stays refused: the 1/26 of the file is taken by analogy. |
| 2026-12-24 | gpt-6-sol (ai) | Blind reading of the price of an hour and of a day of unpaid absence by a separate model, on the page images alone, with open questions. It saw neither our data nor our reading. | confirmed | MATCH: the hour is the monthly pay over 173 (art. 38, p. 112): on 1,720.00 it finds 9.94 for one hour, 29.83 for three and 79.54 for eight at the hourly quota.<br>MATCH: the 1/26 is printed only for a holiday on a Sunday and is not called the deduction of a day of absence: the day stays refused.<br>It adds art. 19 (p. 89), 'L’assenza non consente la decorrenza della retribuzione', now cited in the file.<br>MATCH: no clause it read prices an unpaid absence of some hours, and none stops the hours of a date at the day or says which of the two amounts applies: both are declared in the file as our reading. |
| 2026-12-25 | claude-opus-5-6 (ai) | The conditions of the yearly welfare in art. 52, on the texts of 2017 and 2026. | corrected | Due to who is hired, or ends the probation, after February: the caller had to state it as an event, else 200 a year less.<br>Not due to a fixed term with less than three months in the year: it was charged to every contract, 200 a year more.<br>The three months are read on the contract, a declared reading. Who leaves in January is due it and no run charges it: stated in the note.<br>Two more declared readings: a probation that ends after the day of the right, and a leave of a part of the period, both read for the worker. |
| 2026-12-25 | gpt-6-sol (ai) | The words of the welfare article alone, as text, on thirteen cases, without the data nor our reasoning. | flagged | Same result: hired in April, whole; a fixed term with less than three months in the year, 0, the months of the year before not counted; leave without indemnity all year, 0; parental leave with the INPS indemnity, whole; part time, whole.<br>OPEN: the words do not say when the probation must be over, nor whether a leave of a part of the period takes the right away, nor whether the months of a fixed term must be worked before the amount is given. The file declares the three readings with the other result.<br>A worker who leaves on 15 January is due it: no run charges it, and the note says what to state. |
| 2026-12-25 | claude-opus-5-6 (ai) | The element a firm outside the E.B.M. owes: CCNL of 3 July 2017, p. 131, point 2. | corrected | The 25.00 a month was paid as a sum apart: the overtime, the notice and the sickness did not hold it. It is now pay of the month, once in the 13th and out of the TFR. |
| 2026-12-25 | gpt-6-sol (ai) | The same clauses, on the text of the pages with open questions, without this file nor its answers. | confirmed | Confirmed, p. 131 point 2: 25.00 for 13 months, pay of the month in every institute, out of the TFR; 150.21 for ten hours of overtime, 12.50 at half time, 18.75 for an apprentice at 75%, 6.25 in three twelfths of the 13th. |
| 2026-12-26 | gpt-6-sol (ai) | What a second model compared with the sources, by the packets kept and an audit of them on 26 December 2026. Packets: confapi-blind (absence, pay, time, work) and eight questions (5 packets; blind); confapi second round (2 packets, 42 questions; blind); confapi parts a to d (4 packets; blind); confapi June 2025 (1 packet, 2 questions; blind). Blind: the pages and the questions, without our values. On 26 December, blind, the single questions the audit had left; then the notes of this file one by one, as statements, with our words in view. Entry written on 26 December 2026 at 11:17. The list is of what was read, not of the lists of earlier entries. | corrected | levels[*].fixed_allowances: the nine amounts of the former contingenza that the 30% leaves out (511.10 to 535.38) were read blind on 26 December; the name of the ninth category is not legible in the machine text and follows from the order.<br>levels[*].base_salary, June 2025: the reader had the minutes of 19 June 2025, which differ by 1 to 5 cents at levels 1, 2, 4, 5 and 9; the file has the signed agreement of 24 July 2025.<br>parameters.seniority_bands of the sickness: a worker at exactly the third or the sixth anniversary is in the lower band by the words; the file gives the higher one, in favour of the worker.<br>Readings that the second model contradicts and the file keeps, declared; open: note 21: the text makes the conto ore start after a check with INPS; the file applies it at once. It moves the date of payment, not the amount.<br>Not listed, read in part or not at all or a name that says nothing of the file today: levels[9].fixed_allowances, work_rules.leave_rules.termination absent.<br>Every note was read: a reading of ours counts as read when the second model had the clause and said whether its words allow it.<br>Note 0, the EDR: the protocol of 1992 gives 20,000 lire a month for 13 months and art. 50 names the EDR beside the minimi; that every level has it at 10.33 euro is on no page of this contract: a conversion and a reading of ours.<br>Names of notes and values that earlier entries use and the file no longer has, with what they stand for today, all listed here: coverage.notes.holiday_during_injury and coverage.notes.holiday_outside_calendar are note 26; coverage.notes.flexibility_and_hours_bank is note 24; coverage.notes[LEAVE AT TERMINATION] is note 22; levels[9].fixed_allowances, by the code of the category, is levels[8].fixed_allowances. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `9` | Level 9 — highly qualified quadro | € 3,263.42 | 2028-06-01 |
| `8` | Level 8 — highly specialised technician, quadro | € 2,934.46 | 2028-06-01 |
| `7` | Level 7 — high technical or managerial expertise | € 2,698.38 | 2028-06-01 |
| `6` | Level 6 — specialist technician, department head, senior technical employee | € 2,515.19 | 2028-06-01 |
| `5` | Level 5 — specialist worker 2nd category, senior white-collar employee (CCNL reference level) | € 2,345.87 | 2028-06-01 |
| `4` | Level 4 — specialist worker 1st category, white-collar employee | € 2,189.93 | 2028-06-01 |
| `3` | Level 3 — skilled worker, clerical employee | € 2,098.96 | 2028-06-01 |
| `2` | Level 2 — standardised operations, simple executive duties | € 1,891.75 | 2028-06-01 |
| `1` | Level 1 — auxiliary duties, simple and repetitive operations | € 1,712.98 | 2028-06-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 18.49 |
| `2` | € 21.59 |
| `3` | € 25.05 |
| `4` | € 26.75 |
| `5` | € 29.64 |
| `6` | € 32.43 |
| `7` | € 36.41 |
| `8` | € 40.95 |
| `9` | € 45.96 |

## Apprenticeship

**professionalizzante_36** (type: `under_classification`)  
Destination levels: `3`, `4`, `5`, `6`, `7`, `8`, `9`

**professionalizzante_30** (type: `under_classification`)  
Destination levels: `3`, `4`, `5`, `6`, `7`, `8`, `9`

**professionalizzante_24** (type: `under_classification`)  
Destination levels: `3`

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "metalmeccanico-confapi/elemento_perequativo · base_salary · impact yes · resolved"
    Art. 48 (p. 122): the elemento perequativo of 485 EUR a year with the June pay to the worker in service on 1 January of a firm without second-level bargaining with economic content (EmployerProfile.second_level_premium false), for the months of the year before over twelve; the engine pays it (parameters.equalisation_element). Left open: the pay above the CCNL the worker received in the year before (superminimi, premi annui, other pay subject to contributions) has no field in the request; the engine reads it from the individual elements of the run, each amount on 31 December of the year before at the part-time fraction, for each month served, on twelve monthly payments, so an element agreed since, the share of the extra months or a yearly premium of the year before is not seen. A run without the employment period pays none; a second-level element the employer states counts when in force in the year before.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-11-15): PriorYearTaxFacts.pay_above_ccnl states the pay above the CCNL of the year before, which the element is reduced by 'fino a concorrenza'; not stated, the run reads the individual elements and names the missing fact pay_above_ccnl.

!!! note "metalmeccanico-confapi/standby_and_travel · base_salary · impact yes · resolved"
    Art. 28 reperibilità: work_rules.standby_rules, bands 1-3, 4-5 and above the 5th, from the verbali of 11 June 2024, 19 June 2025 and 17 June 2026; the trasferta of art. 7 is work_rules.travel_allowance.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): standby_rules (StandbyEvent) and travel_allowance.

!!! note "metalmeccanico-confapi/ordinary_hours_premiums · overtime · impact yes · resolved"
    Art. 29 (p. 101): night overtime of a turnista 40% for the first two hours and 45% after (row g), night holiday overtime 65% (row l), night holiday work with a compensatory rest 35% and 30% (row i); the overtime columns follow OvertimeEvent.in_periodic_shift, the work columns Employment.roles turnista. Rows f) and m), holiday overtime past 8 hours with a compensatory rest (35%; 55% and 50% at night), have no overtime kind of their own: the caller states their multiplier (OvertimeEvent.multiplier 1.35, 1.55 or 1.50), else the hours take the holiday overtime band of 55%.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): bands OT_NOTTURNO_TURNI(_EXTRA), OT_NOTTURNO_FESTIVO_TURNI and CONFAPI_NOTTURNO_FESTIVO_RIPOSO(_TURNI); rows f) and m) through OvertimeEvent.multiplier.

!!! note "metalmeccanico-confapi/sunday_holiday_and_ex_operai · base_salary · impact yes · resolved"
    The Sunday holiday quota is modelled. Art. 32 former legal operai (renewal of 4 June 2026, p. 20: workers in service on 31 December 2008, or hired later where a company practice grants it, both stated by the role former_legal_operaio): 1 hour 20 minutes for each weekday national and stated patron holiday from 2009, and the weekend Epiphany in January; Art. 38 December annual payment of 11 hours 10 minutes. The hour is the monthly pay over 173 plus the stated PeriodFacts.hourly_pay_elements; an unstated company arrangement for the holidays pays the hours in full with a non-blocking notice (general criterion 4).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): the hourly elements are PeriodFacts.hourly_pay_elements, the local holiday EmployerProfile.patron_saint_day, the company arrangement Employment.holiday_company_offset, paid in full with a notice when unstated.

!!! note "metalmeccanico-confapi/six_day_leave · base_salary · impact yes · resolved"
    Art. 33 (p. 105): a week of ferie is 5 or 6 working days as the normal week is distributed; on six days 24 days, 25 past 10 years and 30 past 18 (leave_rules.week_days_annual_days on Employment.full_time_week_days). The transitional day of the Disciplina speciale Parte prima cohort of 2007 is stated by the caller.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): week_days_annual_days of six days (24, 25, 30); the 2007 cohort's extra day and seniority from 2008 are caller facts (general criterion 2).

!!! note "metalmeccanico-confapi/sickness_rules · sickness · impact yes · resolved"
    Art. 55: comporto prolungato of 9, 13.5 and 18 months with full pay for 3, 4.5 and 6 months when the illness passes the comporto breve (sickness_rules.cumulation.prolonged); the eighth and later short absences of the window counted twice and the long hospital stays and illnesses left out of the pay count up to 60/75/90 days and 120 in all (cumulation.pay_count); from 4 June 2026 the comporto of a worker with a certified disability extended by 1, 1.5 or 2 months at 50% (cumulation.disability, Employment.roles certified_disability).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): cumulation.prolonged with its full pay, cumulation.pay_count and cumulation.disability; hospital stays are SicknessEpisode.hospital_stays.

!!! note "metalmeccanico-confapi/child_sickness_and_oncological_permits · sickness · impact yes · resolved"
    Art. 58 bis: the child sickness leave of up to 3 days a year for a child up to 4 years is paid 50% from 2027 and 80% from 2028 (AbsenceEvent.reason child_sickness, absence_rules.reasons). Art. 55 bis: the ten hours of oncological permits keep the normal pay (no absence is recorded).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): absence_rules.reasons child_sickness on AbsenceEvent.reason; the oncological permit hours are paid as worked hours.

!!! note "metalmeccanico-confapi/apprentice_seniority_credit · base_salary · impact yes · resolved"
    Art. 10 p. 49: 65% of the apprenticeship counts towards the seniority increments of the worker kept on (from 1 November 2018), modelled by apprenticeship_credit_share with the stated SeniorityFact.apprenticeship_months. The text does not say how a fractional credited month is rounded; the engine compares the exact credit with the increment threshold.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: apprenticeship_credit_share 0.65 on the stated apprenticeship months, read on 2026-11-09.

!!! warning "metalmeccanico-confapi/ipca_top_up · base_salary · impact yes · awaiting_publication"
    Renewal of 4 June 2026, art. 40 (PDF p. 5): 'Per gli anni 2027 e 2028 i minimi contrattuali per livello, di cui alla tabella sopra riportata, saranno adeguati sulla base della dinamica inflativa consuntivata e misurata con l'IPCA al netto degli energetici importati limitatamente alla parte eccedente la percentuale IPCA superiore a 2,653% per l'anno 2027 e a 2,729% per l'anno 2028.' The tabled minimi of June 2027 and June 2028 are modelled; the top-up above those rates waits for the IPCA-NEI of 2026 (ISTAT, June 2027) and the verbale that sets it, as the verbali of 19 June 2025 and 17 June 2026 did.

    **Applies when:** `base_salary` applies; from 2027-06-01.

    **Remediation:** Add to the minimi from 1 June 2027 (and 2028) the share of the IPCA-NEI of 2026 (2027) above 2.653% (2.729%) the parties set in their verbale, with its source.

!!! note "metalmeccanico-confapi/par_sector_shift_and_renewal_hours · leave · impact yes · resolved"
    LEAVE, PAR (Artt. 21-22, 24 and renewal of 4 June 2026, p. 18): 104 hours; 8 more for the whole workforce of the sectors of art. 21 b), and for the production and maintenance areas of the sectors of art. 21 a) (Employment.roles production_maintenance_area); 8 for qualifying rotating shifts outside steel, paid with the tredicesima for the steel turnisti (art. 24); 4 in 2027-2028 in production units of at least 50 employees and for all from 2029. The absorption of the shift hours by company reductions ('Tale permesso è assorbito dalle eventuali riduzioni definite negli accordi aziendali') is an employer option without a default: the hours are accrued (general criterion 4); a firm whose agreement absorbs them states the leave taken against them.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): art. 21 a) hours on the role production_maintenance_area, steel shift hours paid with the tredicesima, the 2027-2028 hours on the role production_unit_50; company absorption left to the employer (general criterion 4).

!!! note "metalmeccanico-confapi/par_conto_ore_payout · leave · impact yes · resolved"
    LEAVE, CONTO ORE (Art. 22, pp. 93-94): the residual PAR of a year, and the banked overtime hours of art. 29, are paid with the December pay two years later at the pay in force (work_rules.leave_rules.permit_deadline). 'L’attivazione del Conto ore individuale avverrà previo accertamento presso gli Enti previdenziali competenti': the conto ore is the regime the text sets and the engine applies it; the INPS assessment concerns the contributions on the hours set aside, which the engine charges when they are paid.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): maintainer decision (general criterion 4): the conto ore of art. 22 applies as written; contributions are charged on the payout.

!!! note "metalmeccanico-confapi/flexibility_and_hours_bank · overtime · impact yes · resolved"
    Art. 23: hours of a flexible week past 40 take only the all-inclusive premium of 15% (Monday to Friday) or 20% (Saturday) on the minimi conglobati (OvertimeEvent kind plurisettimanale, plurisettimanale_sabato). Art. 29: banked overtime pays half the premium now and its hours accrue to the PAR account of the year (leave_rules.banked_overtime), used and paid at the end of the conto ore like the PAR; the election covers all the overtime of the month and is stated on each event (OvertimeEvent.banked).

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): OT_FLESSIBILITA(_SABATO) bands and banked hours in the rol account (LeaveRules.banked_overtime).

!!! note "metalmeccanico-confapi/holiday_outside_calendar · sickness · impact yes · resolved"
    Art. 32(b,c) holiday top-ups are modelled for sickness, compulsory maternity and injury, excluding letter a); 4 October is in letter b) from the renewal of 4 June 2026 (PDF p. 20). The local holiday of letter c) is the stated EmployerProfile.patron_saint_day: the patron day, its locally agreed substitute, or 29 June in Rome.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): EmployerProfile.patron_saint_day states the letter c) date of the workplace, the agreed substitute or Rome's 29 June included (general criteria 2 and 5); 4 October is topped up as a letter b) holiday from 2026.

!!! note "metalmeccanico-confapi/par_2027_large_units · leave · impact yes · resolved"
    PAR 2027-2028 (renewal of 4 June 2026, art. 22, PDF p. 18): 4 more hours in the production units of at least 50 employees, stated by Employment.roles production_unit_50; from 2029 for every worker.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (2026-12-07): extra_hours of 4 in 2027-2028 on the role production_unit_50 (general criteria 1 and 2).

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
| https://www.fim-cisl.it/wp-content/uploads/2021/03/CCNL-Unionmeccanica.pdf | altro | 2017-07-03 | [↗](https://www.fim-cisl.it/wp-content/uploads/2021/03/CCNL-Unionmeccanica.pdf) |
| https://www.fim-cisl.it/wp-content/uploads/2021/03/Ipotesi-CCNL-TESTO-firme-accordo-26-maggio-2021.pdf | altro | 2021-05-26 | [↗](https://www.fim-cisl.it/wp-content/uploads/2021/03/Ipotesi-CCNL-TESTO-firme-accordo-26-maggio-2021.pdf) |
| https://www.uilmnazionale.it/wp-content/uploads/2024/06/20240611-UNIONMECCANICA-Verbale-accordo-minimi-2024.pdf | tabella_retributiva | 2024-06-11 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2024/06/20240611-UNIONMECCANICA-Verbale-accordo-minimi-2024.pdf) |
| https://www.uilmnazionale.it/wp-content/uploads/2025/06/20250619-Unionmeccanica-Confapi-Verbale-di-accordo-adeguamento-IPCA-2024.pdf | tabella_retributiva | 2025-06-19 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2025/06/20250619-Unionmeccanica-Confapi-Verbale-di-accordo-adeguamento-IPCA-2024.pdf) |
| https://www.uilmnazionale.it/wp-content/uploads/2025/07/2025-07-24-CCNL-Unionmeccanica-accordo-aumenti-minini-2025-26.pdf | altro | 2025-07-24 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2025/07/2025-07-24-CCNL-Unionmeccanica-accordo-aumenti-minini-2025-26.pdf) |
| https://www.uilmnazionale.it/wp-content/uploads/2026/06/20260604-CCNL-Unionmeccanica-Confapi-2025-2028.pdf | altro | 2026-06-04 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2026/06/20260604-CCNL-Unionmeccanica-Confapi-2025-2028.pdf) |
| https://www.uilmnazionale.it/wp-content/uploads/2026/06/20260617-Unionmeccanica-Confapi-Verbale-accordo-minimi-1-giugno-2026-IPCA-signed.pdf | tabella_retributiva | 2026-06-17 | [↗](https://www.uilmnazionale.it/wp-content/uploads/2026/06/20260617-Unionmeccanica-Confapi-Verbale-accordo-minimi-1-giugno-2026-IPCA-signed.pdf) |

??? note "Coverage notes"
    CONSOLIDATED MINIMUMS: base_salary holds the 'minimi tabellari conglobati della classificazione unica' (Art. 38 p. 112 and Art. 40 p. 113 of the CCNL of 3 July 2017). Art. 50(2), PDF p. 123, separately lists 'minimi conglobati, EDR' in the FONDAPI base: EDR is not established as absorbed into the minimi. The EDR of EUR 10.33 (Protocollo 31 luglio 1992, 20,000 lire for 13 months) is a fixed allowance of every level; the existing quadri function allowances remain separate.
    
    TRANCHES: June 2024 from the signed verbale of 11 June 2024; June 2025 from the verbale of 19 June 2025; September 2025 from the printed minimi of the accordo of 24 July 2025; June 2026 from the verbale of 17 June 2026 (IPCA 2025 absorbed); June 2027 and June 2028 from the renewal of 4 June 2026 (p. 5, ratified 23 July 2026), raised in those Junes only for the IPCA above 2.653% and 2.729%. The accordo of 24 July 2025 and the renewal restate the minimo at 31 December 2024 of level 1 as 1566.94: the 1566.89 of the verbale stands for its own year. For June 2025 they restate levels 1, 2, 4, 5 and 9 one to five cents apart from the verbale of 19 June 2025: the accordo, the later text, is taken.
    
    PRE-JUNE 2024 TRANCHES (CCNL in force since 26 May 2021) are outside the modelled window.
    
    SENIORITY INCREMENTS: Art. 41 (pp. 115-116 of the CCNL of 3 July 2017): five biennial increments, amounts in force from 1 January 2001 (1a=18.49 2a=21.59 3a=25.05 4a=26.75 5a=29.64 6a=32.43 7a=36.41 8a=40.95 9a=45.96), from the month after the biennio. None during the apprenticeship (Art. 10 p. 49).
    
    APPRENTICESHIP: Art. 10 (pp. 45-48). Destinations 3rd to 9th category (8th and 9th for high specialisation). Pay two levels below, then one below, then of the destination in three equal periods: 36 months (12/12/12), 30 months for holders of a relevant diploma (10/10/10), 24 months for assembly-line figures of the 3rd category (8/8/8). Choose the track by name.
    
    HOURLY DIVISOR: 173 (Art. 40 p. 113, Art. 38 p. 112; Art. 10 p. 48 for apprentices).
    
    MONTHLY PAYMENTS: 13 (Art. 42 p. 119). The CCNL provides no fourteenth month.
    
    INPS: the rates of the industria (contribution/2026/industria.json), the sector of the manufacturing and installation activities (art. 49 c. 1 a L. 88/1989). A firm INPS classifies elsewhere is outside this file.
    
    SICKNESS (Art. 55 pp. 136-139): integration up to the normal net pay, full for 2/3/4 months and half for 4/6/8 more by seniority, over the sickness of the three years before each episode; comporto breve 6/9/12 months. The INPS share is grossed up by the worker's INPS rate (net_basis), a payroll practice the CCNL does not spell out.
    
    The Fondapi base ('retribuzione FONDAPI', Art. 50 p. 123) counts, besides the minimi conglobati, the EDR, the indennità di funzione of the quadri and the elemento retributivo of the 8th and 9th categories. The CCNL text sets no EDR amount (it comes from the Protocollo 31 luglio 1992: EUR 10.33, a fixed allowance of every level) and no elemento retributivo; the indennità di funzione (Art. 98 p. 182: 69.72 quadri A, 49.06 quadri B, 32.75 quadri B oreficeria) is paid on levels 8 and 9 and counted in the Fondapi base (minimum_allowances).
    
    HOURLY RATE AND SUPPLEMENTS (Art. 29 of the CCNL of 3 July 2017, rates untouched by the renewals of 2021 and 2026): without a caller value the engine derives the hourly base (minimi, scatti and fixed allowances over 173) and the supplements on it: holiday 55%, 10% with a compensatory rest, night until 22 25%, after 22 35%, on shifts 25%, night holiday 60% and 35%, on shifts 55% and 30%. The caller states the hours of each kind: night work starts, for pay, 12 hours after the start of the morning shift. The hours of a public holiday are paid on top of the monthly pay (L. 260/1949 art. 5 c. 3), the premiums of the other ordinary hours are paid alone. Individual elements (merito, superminimi, cottimi) enter the hourly base when the caller states them (PeriodFacts.hourly_pay_elements). Absences: no clause sets the divisor of an absence deduction (work_rules.absence_rules is derived from the 1/26 of art. 32): the caller states AbsenceEvent.hourly_rate.
    
    LEAVE AT TERMINATION (Art. 33, p. 106 of the CCNL of 3 July 2017): 'Per ogni giornata di ferie la retribuzione dovuta al lavoratore è costituita dalla retribuzione giornaliera globale di fatto'. No clause defines that daily pay as a fraction of the monthly pay (the 1/26 of Art. 32 is the festività on a Sunday, the 1/6 of Art. 15 the discontinuous workers); the engine pays a day at the hourly pay of Art. 38 (monthly over 173) times 8 hours, monthly over 21.625 (leave_rules.termination, derived), and the residual PAR by the hour.
    
    Art. 98: the indennità di funzione of the quadri is paid as a fixed allowance with the role 'quadro': 69.72 on the 9th category (quadri A), 49.06 on the 8th category (quadri B); 32.75 with the role 'quadro_oreficeria' on the 8th category. The 32.75 has no starting date in Art. 98: the series starts at the CCNL of 3 July 2017 that prints it. Art. 98 does not say whether superminimi absorb it: the caller states a superminimo net of any part an individual agreement absorbs.
    
    LEAVE, CONTO ORE: the hourly elements of art. 38 are included in the PAR payout at expiry when the caller states hourly_pay_elements (zero confirms none; missing blocks payment). The PAR and the ferie left when the employment ends before the expiry are paid at the termination (work_rules.leave_rules.termination).
    
    SICKNESS (Art. 55 points 2-3, CCNL 3 luglio 2017, PDF pp. 136-138, https://www.fim-cisl.it/wp-content/uploads/2021/03/CCNL-Unionmeccanica.pdf, sha256 c3e694dc561879c0b5ef510d0e931a16e3562f073a88e8a06a210fbf00451fad; the renewal of 4 June 2026, PDF pp. 25-28, https://www.uilmnazionale.it/wp-content/uploads/2026/06/20260604-CCNL-Unionmeccanica-Confapi-2025-2028.pdf, sha256 ae59a64f408072c1438892143e2146eea350d7e2c3e5883fb8538f86ffc47f53, keeps them): comporto breve of 6, 9 or 12 months up to 3 years of seniority, over 3 to 6, over 6, over 'le assenze complessivamente verificatesi nei tre anni precedenti ogni nuovo ultimo episodio morboso'; 'intera retribuzione globale per i primi 2 mesi e metà retribuzione globale per i 4 mesi successivi' (3 and 6, 4 and 8 above). Modelled as sickness_rules.cumulation over three years, months of 30 days, net basis as before.
    
    ONCOLOGICAL PERMITS (art. 55 bis, ipotesi of 4 June 2026, PDF p. 29; L. 106/2025 art. 2, from 1 January 2026): ten more hours a year for visits and treatments of a worker, or of the parent of a minor child, with an oncological or invalidating illness (74%): 'Per tali permessi sarà riconosciuta un’integrazione a carico azienda fino al raggiungimento della normale retribuzione che avrebbe percepito se avesse lavorato.' The worker keeps the normal pay of the hours: the run records no absence for them. The indemnity of art. 2 c. 2 the employer advances and recovers from the contributions (c. 3) is part of that pay; the 24-month congedo is unpaid (AbsenceEvent, suspends_accrual).
    
    FIRST-LEVEL APPRENTICE KEPT ON (art. 10 bis, p. 52): 'il periodo di apprendistato verrà computato ai fini dell’anzianità di servizio, nella misura del 50% per tutti gli istituti contrattuali'. Half of the months are service: the caller puts them in SeniorityFact.months, with apprenticeship_months 0, which is for the 65% of the other two apprenticeships and for the scatti alone.
    
    PIECEWORK IN THE ABSENCES (CCNL of 3 July 2017, arts. 54, 55 and 57): the sickness (p. 138) is topped up to the 'normale trattamento economico complessivo netto che il lavoratore avrebbe globalmente percepito se avesse lavorato', the injury (p. 133) to the 'normale trattamento economico complessivo netto che il lavoratore, se avesse lavorato', the verb being left out in print, the maternity (p. 140) has 'l'intera retribuzione globale': the piecework profit is part of them. The clauses do not say how the profit is measured. It is an hourly quantity and the text asks for what the worker 'avrebbe percepito se avesse lavorato', so each hour he would have worked in the days away holds the hourly average: 60.00 for five days, Monday to Friday, at 1.50 euro an hour. The other reading takes the days over 26 as the fixed pay does, 259.50 x 5 / 26 = 49.90. A month is of 173 hours whatever its working days, and the hours away are never over it. The average is that of the quarter before, the window of the ferie (art. 33, p. 106: 'utile medio di cottimo realizzato nei periodi di paga del trimestre immediatamente precedente'); the text of the sickness names none. The holiday of a weekday counts for the hours of the day: art. 32 (p. 104) brings a holiday of points b) and c) in a sickness, an injury or a maternity to 'l'intera retribuzione globale', and L. 260/1949 art. 5 pays it to who is paid by piecework on the 'media oraria'. In a reduced band the average has the rate of the band. The run pays it when PeriodFacts.piecework_hourly_average is stated and gives a notice when a pieceworker is away without it. The compulsory paternity leave and the 90 days of gender-violence leave INPS pays have it in the TFR base alone: the law pays them on another base ('voci fisse e continuative', D.Lgs. 80/2015 art. 24 c. 4); the months the CCNL adds to the second, 'retribuiti' with no base named, have it as pay. TFR PAST THE COMPORTO: the injury (p. 133) and the sickness (p. 138) do not interrupt the service for the TFR 'nei limiti dei periodi fissati dal presente articolo per la conservazione del posto' and 'nei limiti della conservazione del posto'. The run keeps the pay in the TFR base past the comporto too, while the employment goes on, as art. 2120 c. 3 c.c. sets no end, and the average follows it. The strict reading takes both out: for a level 5 with its scatti, hired in January 2020, 2,295.12 a month in March 2026, 170.01 of TFR a month, 19.22 more with the average at 1.50 euro an hour. Half pay under the INPS indemnity leaves nothing to pay, with the average or without. The marriage leave (art. 56, p. 140) has the same words, and so do some permits: the run adds no average to them by itself, and the hours are stated as a PieceworkEvent with the guarantee average, as those of the ferie.
    

## Raw data

The contract file this page is generated from: [`agreement/metalmeccanico-confapi.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/metalmeccanico-confapi.json).

## Usage example

```python
--8<-- "docs/examples/agreement/metalmeccanico-confapi/example.py"
```
