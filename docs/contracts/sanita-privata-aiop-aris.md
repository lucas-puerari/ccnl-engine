# CCNL Case di Cura Private - Personale Non Medico (AIOP/ARIS)

| | |
|---|---|
| **CNEL code** | `T011` |
| **Sector** | Sanità privata |
| **Family** | `socio-sanitario` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2020-10-08 |
| **Workers (est.)** | ~150k |
| **Ruleset version** | `2026.2` |
| **Readiness** | 🧪 Exploratory |

[← Contracts index](index.md)

??? note "Signatories"
    - AIOP
    - ARIS
    - FP-CGIL
    - CISL-FPS
    - UIL-FPL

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
| **Rule provenance** | 73 verified / 2 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Ruleset confidence** | 🔴 Unverified | The confidence the ruleset declares as a whole |
| **Readiness** | 🧪 Exploratory | Whether runs of this contract can be paid in `operational` mode ([tiers](../trust/what-is-verified.md#the-three-tiers)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2020-10-08 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2020-07-01 |

## Review history

| Date | Reviewer | Scope | Outcome | Findings |
|---|---|---|---|---|
| 2026-10-14 | claude-opus-5-5 (ai) | P1 audit: Tabella 1 of the CCNL of 8 October 2020 for the 28 positions, the number of monthly payments and the term. | corrected | The 28 monthly tabellari match column D of Tabella 1 (p. 104) to the cent: verified.<br>13 monthly payments: verified ('x 13 mensilità', column C).<br>No renewal after the CCNL of 8 October 2020 was found; the table stays in force (ultrattività). Seniority, overtime, absence and sickness rules are not re-read in this pass. |
| 2026-10-15 | claude-opus-5-5 (ai) | Registry check: CNEL code, name, signatories and term against the 21st CNEL report of CCNLs in force (30 June 2025) and the term clause of the text read in the P1 review. | corrected | CNEL T011 matches. Signatories corrected: the text of 8 October 2020 is signed by AIOP and ARIS with FP-CGIL, CISL-FPS and UIL-FPL only (the report adds UGL Sanità); FILCAMS, FISASCAT, UILTuCS, FIALS and CISAL Sanità were listed by mistake.<br>Term: 'Decorrenza: 1° gennaio 2016 - Scadenza: 31 dicembre 2018' (Art. 4), the same in the report; the CCNL applies in ultrattività. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'straordinario, notturno, festivo, turni e maggiorazioni cumulabili': the overtime bands and the night, holiday and shift premiums of the file against the text read in the P1 review. | corrected | Art. 59 (p. 89): daytime overtime is paid at 20%, not 15%: corrected. Night or holiday overtime 30% and night-holiday overtime 50% match. All four bands verified; the hourly quota is the monthly pay over 26 and 6 (Art. 58), the divisor 156 of the file.<br>Art. 60-61: the night and holiday shift indemnities, the on-call indemnity and the radiation risk indemnity were neither modelled nor declared: declared as an outside-input limitation. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'ferie, permessi, festività, assenze, malattia e comporto': the leave, accrual, absence and sickness rules of the file against the text read in the P1 review. | corrected | Sickness (Art. 43, pp. 58-60): the employer tops up to 100% of the retribuzione globale from the first day up to the 365th day of absence in four years, within a comporto of 540 days in a rolling four years, net of what the worker would have received working. The file paid 50% in the waiting days and 75% after, up to 180 days: corrected and verified.<br>Ferie (Art. 32, p. 42): 30 working days plus 4 days for the festività soppresse, 34 in all (was 30): corrected and verified.<br>Absence divisor 26 (Art. 58, p. 88) and the tredicesima accrual of more than 15 days (Art. 66, p. 96, was assumed): verified. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'part-time, tempo determinato, apprendistato e periodo di prova': the apprenticeship tracks and the part-time supplementary hours of the file against the text read in the P1 review. | corrected | Apprenticeship (p. 31): only the 36-month track (85% then 90%) was modelled; the 18-month and 24-month tracks are added. An apprentice now names the track.<br>Part-time supplementary hours are paid at 15% (Art. 22, p. 25): declared, the request cannot state them.<br>Probation and fixed-term rules carry no amount the engine computes. |
| 2026-10-15 | claude-opus-5-5 (ai) | Checklist item 'fondi sanitari, previdenza complementare, bilateralità e quote a carico di lavoratore e datore': the pension, health and bilateral contributions of the file against the text read in the P1 review. | confirmed | The CCNL of 8 October 2020 sets no contractual pension, health or bilateral contribution: Art. 74 only confirms the will to institute a supplementary pension. None is modelled. |
| 2026-10-17 | claude-opus-5-5 (ai) | Periodic review due 2026-12-31: the minimi of every level against the CCNL of 8 October 2020, the status of the renewal, and the readiness of the file. | confirmed | The 28 minimi of the file are printed in the CCNL of 8 October 2020. Match.<br>No renewal of the CCNL 2016-2018 was signed by 2026-10-17: the unions report a contract in ultrattività and a dispute open in January 2026 (FP CGIL, letter to the Ministry of Health and the Conferenza delle Regioni); the 2020 tables stay in force.<br>Not promoted to reviewed: verification.confidence is unverified, the level records are derived from a CCNL text of 2020 with an aggregator as second source, and shift_on_call_allowances and part_time_supplementary_rate are open. The derived rule stays derived. |
| 2026-11-09 | claude-opus-5-5 (ai) | Frozen RIA, pay base, thirteenth and TFR, Arts. 56, 58, 66, 73. | confirmed | — |
| 2026-11-09 | claude-opus-5-5 (ai) | Arts. 60-61 night hourly allowance and on-call turn pay in the cached signed contract. | confirmed | PDF p. 90 confirms EUR 2.74 per night hour and EUR 21.69 per 12-hour on-call turn; shorter turns of at least four hours pay pro rata plus 10%. Holiday and radiation allowances remain outside the derived calculation. |
| 2026-11-09 | claude-opus-5-5 (ai) | Art. 4 effective start, Art. 73 TFR elements and Arts. 60-61 eligibility limitations for new event rates. | corrected | The signing date is 8 October 2020; Art. 4 makes the night and on-call event rates effective 9 October 2020.<br>Art. 73 lists TFR elements but does not name pronta disponibilità; non-TFR treatment remains an unverified modelling choice.<br>Art. 61(c) daily rotating shift allowances remain unmodelled; Art. 60 enterprise adoption and covered profiles are asserted by callers submitting events. |
| 2026-11-10 | claude-opus-5-5 (ai) | Art. 61(c)(1) and (4), cached PDF page 91, cover page 1 and Art. 4; daily shift rotation allowances. | confirmed | EUR 4.50 for specialized auxiliaries and eligible health/technical category B-DS staff on three shifts; EUR 2.06 for eligible A-DS operators alternating scheduled morning and afternoon shifts. Not cumulative. Actual service days are counted independently of night hours; Art. 4 makes effects start 9 October 2020. |
| 2026-11-16 | claude-opus-5-5 (ai) | Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent). | corrected | Applied: work_rules.sunday_holidays. |
| 2026-11-28 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[2:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:day_shift]: work/role/rate not applicable (ausiliari specializzati e personale sanitario/tecnico destinato esclusivamente a diagnosi, cura e riabilitazione, con rotazione su tre turni); bands[6:day_shift]: work/role/rate not applicable (operatori su almeno due turni antimeridiano e pomeridiano con effettiva rotazione); travel: kind quotas applied by hand. |
| 2026-12-04 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[2:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:day_shift]: work/role/rate not applicable (ausiliari specializzati e personale sanitario/tecnico destinato esclusivamente a diagnosi, cura e riabilitazione, con rotazione su tre turni); bands[6:day_shift]: work/role/rate not applicable (operatori su almeno due turni antimeridiano e pomeridiano con effettiva rotazione); travel: kind quotas applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes. | corrected | Applied: hourly_base.<br>Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[2:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:day_shift]: work/role/rate not applicable (ausiliari specializzati e personale sanitario/tecnico destinato esclusivamente a diagnosi, cura e riabilitazione, con rotazione su tre turni); bands[6:day_shift]: work/role/rate not applicable (operatori su almeno due turni antimeridiano e pomeridiano con effettiva rotazione); travel: kind quotas applied by hand. |
| 2026-12-05 | claude-opus-5-5 (ai) | The trasferta allowance against the signed text. | corrected | The file had no travel allowance. |
| 2026-12-07 | claude-opus-5-5 (ai) | Art. 56 frozen RIA, art. 61 c) rotating-shift roles and art. 60 adoption of the pronta disponibilità: what the caller states. | confirmed | The three amounts are facts of the worker or of the employer's roster the caller states; no CCNL amount is missing.<br>The statutory IPCA adjustment of the coverage note has no official text in four searches: left open and escalated. |
| 2026-12-07 | claude-opus-5-5 (ai) | Arts. 30, 31, 60, 61(a)-(b), 66 and 73: holiday and Sunday turns, radiation risk, on-call TFR; the statutory IPCA note. | corrected | Art. 61(b) pp. 90-91: the indennità festiva of EUR 17.82 (more than half of the turn) or EUR 8.91 (at least two hours, at most half) per turn, one per festività; art. 30 p. 41 pays it on a Sunday worked by a worker resting on another day; art. 31 p. 42 gives a corresponding rest within four months, or the hours paid apart when it cannot be taken. Modelled as per-turn bands by service.<br>Art. 61(a) p. 90: radiation risk EUR 1,239.50 a year, fractioned by actual service, to radiation-protection category A and to the TSRM; art. 66 p. 96 leaves it out of the tredicesima; art. 73 p. 99 'indennità specifiche' puts it in the TFR. Modelled as a role allowance of 103.29 a month on every level.<br>Art. 60 p. 90: the pronta disponibilità enters the TFR base as an indennità specifica (maintainer decision of 2026-12-07, general criterion: worker-favourable reading); the previous non-TFR choice was unverified.<br>The statutory IPCA adjustment note cited a 'Decreto Lavoro 2026' with no official text: deleted by the maintainer's decision of 2026-12-07, to reopen only if a text appears. |
| 2026-12-11 | claude-opus-5-5 (ai) | Art. 72 permanent-employment notice and Art. 73 TFR base, against the 2020 full agreement | confirmed | Thirty calendar days for all permanent employees past probation; Art. 73 expressly lists substitute notice indemnity in the TFR base; fixed-term formula not represented. |
| 2026-12-23 | claude-opus-5-6 (ai) | Art. 43, Infortunio sul lavoro and Trattamento economico b), PDF pp. 59-60, on the page images: the pay of a work injury. | corrected | Art. 43 pays a work injury in full to the 365th day and has 60% of the pay advanced: neither was in the file, and a work injury was paid the measures of the law alone. |
| 2026-12-24 | claude-opus-5-6 (ai) | The working week and the hourly divisor, PDF pages 19, 20 and 88, on the page images. | corrected | The file divided the month by 156 for every level: the levels of 38 hours (D4, DS4, E, E1, E2) divide by 164.58.<br>The INAIL daily base of a run that states no week took 40 hours: 36, or 38 on those levels. |

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `E2` | Categoria E — progressione orizzontale 2 | € 3,554.39 | 2020-07-01 |
| `E1` | Categoria E — progressione orizzontale 1 | € 2,936.33 | 2020-07-01 |
| `DS4` | Categoria DS — progressione orizzontale 4 | € 2,418.05 | 2020-07-01 |
| `E` | Categoria E — quadro / specialista | € 2,410.22 | 2020-07-01 |
| `DS3` | Categoria DS — progressione orizzontale 3 | € 2,345.38 | 2020-07-01 |
| `DS2` | Categoria DS — progressione orizzontale 2 | € 2,261.56 | 2020-07-01 |
| `D4` | Categoria D — progressione orizzontale 4 | € 2,209.98 | 2020-07-01 |
| `DS1` | Categoria DS — progressione orizzontale 1 | € 2,180.26 | 2020-07-01 |
| `D3` | Categoria D — progressione orizzontale 3 | € 2,147.12 | 2020-07-01 |
| `DS` | Categoria DS — coordinatore | € 2,101.08 | 2020-07-01 |
| `D2` | Categoria D — progressione orizzontale 2 | € 2,084.77 | 2020-07-01 |
| `C4` | Categoria C — progressione orizzontale 4 | € 2,076.38 | 2020-07-01 |
| `D1` | Categoria D — progressione orizzontale 1 | € 2,022.94 | 2020-07-01 |
| `C3` | Categoria C — progressione orizzontale 3 | € 1,984.10 | 2020-07-01 |
| `D` | Categoria D — professionista sanitario | € 1,953.87 | 2020-07-01 |
| `C2` | Categoria C — progressione orizzontale 2 | € 1,921.25 | 2020-07-01 |
| `C1` | Categoria C — progressione orizzontale 1 | € 1,857.14 | 2020-07-01 |
| `C` | Categoria C — operatore qualificato | € 1,803.61 | 2020-07-01 |
| `B4` | Categoria B — progressione orizzontale 4 | € 1,733.54 | 2020-07-01 |
| `B3` | Categoria B — progressione orizzontale 3 | € 1,697.76 | 2020-07-01 |
| `B2` | Categoria B — progressione orizzontale 2 | € 1,669.36 | 2020-07-01 |
| `B1` | Categoria B — progressione orizzontale 1 | € 1,624.54 | 2020-07-01 |
| `A4` | Categoria A — progressione orizzontale 4 | € 1,592.19 | 2020-07-01 |
| `B` | Categoria B — operatore tecnico-pratico | € 1,579.86 | 2020-07-01 |
| `A3` | Categoria A — progressione orizzontale 3 | € 1,566.67 | 2020-07-01 |
| `A2` | Categoria A — progressione orizzontale 2 | € 1,544.35 | 2020-07-01 |
| `A1` | Categoria A — progressione orizzontale 1 | € 1,506.44 | 2020-07-01 |
| `A` | Categoria A — ausiliario generico | € 1,467.45 | 2020-07-01 |

## Seniority increments

**Cadence:** every 24 months  
**Maximum:** 0 increments

## Apprenticeship

**Apprendistato professionalizzante 18 mesi** (type: `percentage`)  
Destination levels: `A`, `B`, `C`, `D`  
percentage: 0.90

**Apprendistato professionalizzante 24 mesi** (type: `percentage`)  
Destination levels: `A`, `B`, `C`, `D`  
percentage: 0.90

**Apprendistato professionalizzante 36 mesi** (type: `percentage`)  
Destination levels: `A`, `B`, `C`, `D`  
percentage: 0.90

## Known simplifications

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "sanita-privata-aiop-aris/frozen_individual_seniority · seniority · impact yes · resolved"
    Art. 56 freezes the worker's RIA balance acquired by 31 December 1993; maximum_count=0 stops new accrual but does not provide the balance. Supply the actual preserved monthly balance as IndividualElement(code='frozen_ria', monthly=<worker balance>, absorbable=False, as_of=None, extra_months=True, tfr_relevant=True). It is paid monthly and included in the Art. 58 daily/hourly base and Art. 66 thirteenth; Art. 73 applies the ordinary TFR base. No national amount is specified.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: rare cases through the closest existing input): the RIA frozen at 31 December 1993 (art. 56, AIOP PDF p. 125) is a historical balance of the worker, not a CCNL amount; the caller states it as IndividualElement(code='frozen_ria', absorbable=False, extra_months=True, tfr_relevant=True), which the engine adds to the daily and hourly base (art. 58), the thirteenth (art. 66) and the TFR base (art. 73). Art. 49 names the superminimi and the mansioni superiori as absorbable, not the RIA: the worker-favourable reading keeps it whole.

!!! note "sanita-privata-aiop-aris/shift_on_call_allowances · overtime · impact yes · resolved"
    SHIFT AND RISK ALLOWANCES (Arts. 30, 31, 60-61, pp. 41-42, 90-91): night hours between 22:00 and 06:00 (EUR 2.74 an hour) and on-call turns of 4 to 12 hours (EUR 21.69 for 12 hours, pro rata plus 10% below) are paid from event facts, the on-call pay in the TFR base as an indennità specifica of art. 73. A holiday or Sunday turn is a HolidayWorkEvent with shifts=1 and the service over_half_shift (EUR 17.82) or half_shift_or_less (EUR 8.91, at least two hours), one per festività; with the compensatory rest of art. 31 or on a Sunday of art. 30 the hours are covered by the monthly pay, without the rest they are due apart and the run reports them. Radiation risk (art. 61 a): EUR 1,239.50 a year, 103.29 a month to the role radiation_risk, out of the tredicesima, in the TFR. Calls are separate work events; the compensatory and eleven-hour rests change no pay and the eight on-call days a month are a norm that caps no payment.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07). Art. 61(b) holiday turns: per-turn bands of EUR 17.82 and EUR 8.91 for the holiday with and without the compensatory rest of art. 31 and the Sunday of art. 30, the service stating the share of the scheduled turn worked, one per festività (the higher one: maintainer decision of 2026-12-07, general criterion: worker-favourable reading), night hours apart at EUR 2.74. Art. 61(a) radiation risk: EUR 1,239.50 a year as a monthly allowance of 103.29 to the role radiation_risk, in the TFR, out of the tredicesima. Art. 60 on-call: in the TFR base (worker-favourable reading of 'indennità specifiche'); calls are work events; rests and the eight-day norm change no pay.

!!! note "sanita-privata-aiop-aris/daily_rotating_shift_allowances · overtime · impact yes · resolved"
    DAILY ROTATING SHIFT ALLOWANCES (Art. 61(c), p. 91): EUR 4.50 per counted actual service day for eligible staff stably rotating across three shifts, or EUR 2.06 for eligible staff stably alternating scheduled morning and afternoon shifts; these rates are mutually exclusive. Caller-stated roles assert both the qualifying profile and stable monthly rotation; night-hour facts do not establish either. The PDF cover prints 8 October 2020 and Art. 4 makes effects start the following day, 9 October 2020.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: rare cases through the closest existing input): the stable monthly rotation on three shifts (art. 61 c) 1, EUR 4.50 a day) or on morning and afternoon (art. 61 c) 4, EUR 2.06 a day, not cumulable) is a fact of the employer's roster, stated by the role of the worker; the CCNL sets no numeric threshold of rotation (AIOP PDF pp. 128-129).

!!! note "sanita-privata-aiop-aris/enterprise_on_call_adoption_profiles · standby · impact yes · resolved"
    ENTERPRISE ON-CALL ADOPTION AND COVERED PROFILES (Art. 60, p. 89): enterprise-level evaluation and regulation, after consultation, defines the profiles involved. The caller asserts the enterprise has adopted the service and the worker is covered by submitting on-call events; the engine does not verify the enterprise agreement or profile eligibility.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: rare cases through the closest existing input): the adoption of the pronta disponibilità and the profiles it covers are set by the enterprise after the consultation of art. 8 (a verbale even without agreement, art. 60, AIOP PDF pp. 126-127); the turns the employer states are paid at the art. 60 rates, the reading favourable to the worker who served them.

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

!!! note "inps_minimum_extra_month · inps_employee · impact unknown · resolved"
    A thirteenth or a fourteenth paid by a run of its own is contributed on its pay, and the ordinary run of the same month is still raised to the minimum daily pay of D.L. 463/1983 art. 7 c. 1 when it is below it. No source found says for every employee whether the extra month counts toward the minimum of the month it is paid in. Reading not taken: it counts, as INPS circ. 196/1995 says for the Fondo Volo, so all or part of the raise of the ordinary run is not due and the contributions shown are too high. The same holds for the ratei paid with a month, by consent or at the end of the employment, for the leave left and for the notice indemnity: they are added to the month raised by itself, and the notice of the run states the base of the other reading (full-time workers who leave on 31 March 2026, at every level of every CCNL whose full month is below the minimum: from 0.09 to 38.81 euros for the worker, the most at level I1 of sistemazioni-idraulico-forestali-impiegati, and from 0.30 to 116.88 for the employer, the most at level VI of vigilanza-privata-federdat-gpg; in the files of tier production at most 26.00 and 81.17, at level 1 of autoscuole-unasca). Two texts lean toward the reading not taken for the ratei paid every month and do not settle it: the UniEmens technical document 4.33 of 29 September 2026, pp. 46 and 54, lets RetribTeorica, brought up to the minimum, hold the extra months already in the monthly pay, for the unemployment benefits; INAIL circ. 25/2026, p. 14, counts the extra months in the contractual hourly pay of a part-timer, compared with the hourly minimum, for the INAIL premium. The base of the run of the extra month is the same in both readings. Largest difference measured in 2026 (full time, no apprentices): sistemazioni-idraulico-forestali-impiegati level I1, June and December, 438 euros of base each, 38.72 for the worker and 112.26 for the employer.

    **Applies when:** `inps_employee` applies; the run takes the engine code path.

    **Remediation:** Closed as a declared reading, not by a source: general criterion for a silent text. The run of the extra month and the raised ordinary run carry the notice inps_minimum_base_extra_month, which does not block. An INPS text for every employee that counts the extra month in its month would lower the raise of the ordinary run. A run that adds pay to a month already paid by another run (an adjustment, a settlement after the last month) stays blocked, since there the reading can move the base of the run.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Official CCNL text signed 2020-10-08; salary tables in Tabella 1 effective 2020-07-01 per Art. 51; values conglobated (EADR included per Art. 55) | altro | 2020-10-08 | [↗](https://www.fondazionerimed.eu/wp-content/uploads/2023/12/CCNL-CASE-DI-CURA-PRIVATE-08.10.2020.pdf) |
| CNEL registry entry confirming code T011, 146585 employees, ARIS/AIOP signatories | cnel | — | [↗](https://www.contratticcnl.it/ccnl/t011/) |

??? note "Coverage notes"
    CCNL signed 2020-10-08; nominally covers 2016-2018 (Art. 4). Applied in ultrattività from 2019 onwards. Salary tables (Tabella 1) effective 2020-07-01 per Art. 51. No renewal signed as of 2026-09-09. Confirmed 2026-09-09: preintesa June 2020 is the last event; all 2023-2025 bridge agreements found refer to the separate AIOP RSA contract (different CNEL code). The AIOP-ARIS ospedaliero (T011) T011 remains in pure ultrattività.
    
    Salary values are conglobated: EADR incorporated into tabellare from 2020-07-01 per Art. 55. Back-calculation: A 1467.45×13=19076.85 ✓; C4 2076.38×13=26992.94 ✓; DS4 2418.05×13=31434.65 ✓.
    
    28 levels (A, A1–A4, B, B1–B4, C, C1–C4, D, D1–D4, DS, DS1–DS4, E, E1, E2). Order assigned by 2020-07-01 salary because professional families A/B/C/D/DS/E have overlapping salary ranges — categories are not a single hierarchy. A4 (order 6) is paid above B (order 5) per Tabella 1. Horizontal progressions within each category are modelled as static levels per Art. 48; the engine does not auto-advance a worker's level after the contractual service threshold.
    
    CCNL covers ospedalieri, IRCCS, riabilitazione (AIOP/ARIS members). Does not apply to RSA governed by separate AIOP RSA or Uneba agreements.
    
    hourly_divisor=156 (Art. 58: paga giornaliera=monthly/26, oraria=giornaliera/6 for 36h/week). Levels D4, DS4, E, E1, E2 work 38h/week per Art. 18 (oraria=giornaliera/6.33): their divisor is 164.58.
    
    Apprenticeship (Art. 23 §14, Art. 23 §2): destination levels are the four category entry positions A, B, C, D only. Horizontal-progression steps (A1-A4, B1-B4, C1-C4, D1-D4) are not apprenticeship destinations. DS and E categories excluded per Art. 23 §2. OSS and Albo-registered health professions excluded per Art. 23 §2 but per-qualification restriction not modellable at level granularity.
    
    INPS: terziario sector, 2026-terziario.json: employee 9.36% (up to 5 employees), 9.46% (6-15), 9.76% (above 15); employer 29.31%, 29.51% and 30.11% on the same tiers. Private healthcare (AIOP/ARIS) is classified under terziario standard rates; no healthcare-specific INPS regime applies. INPS Circolare n. 6/2026 confirms the 9.19% IVS employee rate for private sector workers. (review of 2026-10-30)
    
    TERM: the CCNL of 8 October 2020 renews the economic part 2016-2018 and its table applies from 1 July 2020; no later renewal signed by AIOP and ARIS was found on 14 October 2026 (the unions were still asking to open the table), so the 2020 tabellari stay in force under ultrattività.
    
    APPRENTICESHIP (CCNL 8 October 2020, apprendistato professionalizzante, point 14, p. 31): 85% of the pay of the qualifica da conseguire, then 90%, by the length of the contract: months 1-9 and 10-12 for up to 18 months (the text does not state months 13-18, which keep 90%), 1-12 and 13-24 for up to 24 months, 1-18 and 19-36 for up to 36 months. Three tracks: set Apprentice.track. Apprentices accrue no seniority 'a nessun fine'.
    
    PART-TIME SUPPLEMENTARY HOURS: the ore supplementari of a part-time worker take a 15% maggiorazione of the retribuzione oraria globale (Art. 22, CCNL 8 October 2020, p. 25), band OT_SUPPLEMENTARE for OvertimeKind.SUPPLEMENTARY.
    
    CNEL code T011 verified at https://www.contratticcnl.it/ccnl/t011/ (146585 employees, ARIS/AIOP, ATECO 86).
    

## Raw data

The contract file this page is generated from: [`agreement/sanita-privata-aiop-aris.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/sanita-privata-aiop-aris.json).

## Usage example

```python
--8<-- "docs/examples/agreement/sanita-privata-aiop-aris/example.py"
```
