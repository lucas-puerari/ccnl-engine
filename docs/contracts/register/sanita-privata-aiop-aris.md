# Registro tecnico: CCNL Case di Cura Private - Personale Non Medico (AIOP/ARIS)

| | |
|---|---|
| **Codice CNEL** | `T011` |
| **Settore** | Sanità privata |
| **Famiglia** | `socio-sanitario` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2020-10-08 |
| **Lavoratori** | 146.397 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 🤖 AI |
| **Clausole con risposta** | 217 su 217 |

[← Scheda del contratto](../sanita-privata-aiop-aris.md)

??? note "Firmatari"
    - AIOP
    - ARIS
    - FP-CGIL
    - CISL-FPS
    - UIL-FPL

## Copertura

Dal registro delle capacità del motore. Le funzioni che dipendono da un evento e quelle fuori dai dati di ingresso sono uguali per tutti i contratti: vedi la [matrice](../capability-matrix.md).

| | Calcolo di base di un contratto |
|---|---|
| ✅ | Ogni funzione di base si calcola dalle regole e dai dati della richiesta |
| ⏳ | Completo fino alla data scritta in **Limiti**: da lì serve un importo che le parti o gli enti non hanno ancora pubblicato |
| ⚠️ | I dati del contratto lasciano una funzione a metà già oggi: vedi **Limiti** |

| | |
|---|---|
| **Calcolo di base** | ⚠️ |
| **Limiti di questo contratto** | base_salary |

Semplificazioni documentate: 5. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 45 verified / 88 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 🤖 AI | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2020-10-08 |
| **Ultimo controllo** | 2027-01-02 |
| **Ultimo aumento noto** | 2020-07-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-14 | claude-opus-5-5 (ai) | corrected |
| 2026-10-15 | claude-opus-5-5 (ai) | corrected |
| 2026-10-15 | claude-opus-5-5 (ai) | corrected |
| 2026-10-15 | claude-opus-5-5 (ai) | corrected |
| 2026-10-15 | claude-opus-5-5 (ai) | corrected |
| 2026-10-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-17 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-10 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2027-01-02 | gpt-6.2-sol (ai) | corrected |
| 2027-01-02 | gpt-6.2-sol (ai) | corrected |

??? note "Controllo 2026-10-14: claude-opus-5-5"
    **Ambito:** P1 audit: Tabella 1 of the CCNL of 8 October 2020 for the 28 positions, the number of monthly payments and the term.

    - The 28 monthly tabellari match column D of Tabella 1 (p. 104) to the cent: verified.
    - 13 monthly payments: verified ('x 13 mensilità', column C).
    - No renewal after the CCNL of 8 October 2020 was found; the table stays in force (ultrattività). Seniority, overtime, absence and sickness rules are not re-read in this pass.

??? note "Controllo 2026-10-15: claude-opus-5-5"
    **Ambito:** Registry check: CNEL code, name, signatories and term against the 21st CNEL report of CCNLs in force (30 June 2025) and the term clause of the text read in the P1 review.

    - CNEL T011 matches. Signatories corrected: the text of 8 October 2020 is signed by AIOP and ARIS with FP-CGIL, CISL-FPS and UIL-FPL only (the report adds UGL Sanità); FILCAMS, FISASCAT, UILTuCS, FIALS and CISAL Sanità were listed by mistake.
    - Term: 'Decorrenza: 1° gennaio 2016 - Scadenza: 31 dicembre 2018' (Art. 4), the same in the report; the CCNL applies in ultrattività.

??? note "Controllo 2026-10-15: claude-opus-5-5"
    **Ambito:** Checklist item 'straordinario, notturno, festivo, turni e maggiorazioni cumulabili': the overtime bands and the night, holiday and shift premiums of the file against the text read in the P1 review.

    - Art. 59 (p. 89): daytime overtime is paid at 20%, not 15%: corrected. Night or holiday overtime 30% and night-holiday overtime 50% match. All four bands verified; the hourly quota is the monthly pay over 26 and 6 (Art. 58), the divisor 156 of the file.
    - Art. 60-61: the night and holiday shift indemnities, the on-call indemnity and the radiation risk indemnity were neither modelled nor declared: declared as an outside-input limitation.

??? note "Controllo 2026-10-15: claude-opus-5-5"
    **Ambito:** Checklist item 'ferie, permessi, festività, assenze, malattia e comporto': the leave, accrual, absence and sickness rules of the file against the text read in the P1 review.

    - Sickness (Art. 43, pp. 58-60): the employer tops up to 100% of the retribuzione globale from the first day up to the 365th day of absence in four years, within a comporto of 540 days in a rolling four years, net of what the worker would have received working. The file paid 50% in the waiting days and 75% after, up to 180 days: corrected and verified.
    - Ferie (Art. 32, p. 42): 30 working days plus 4 days for the festività soppresse, 34 in all (was 30): corrected and verified.
    - Absence divisor 26 (Art. 58, p. 88) and the tredicesima accrual of more than 15 days (Art. 66, p. 96, was assumed): verified.

??? note "Controllo 2026-10-15: claude-opus-5-5"
    **Ambito:** Checklist item 'part-time, tempo determinato, apprendistato e periodo di prova': the apprenticeship tracks and the part-time supplementary hours of the file against the text read in the P1 review.

    - Apprenticeship (p. 31): only the 36-month track (85% then 90%) was modelled; the 18-month and 24-month tracks are added. An apprentice now names the track.
    - Part-time supplementary hours are paid at 15% (Art. 22, p. 25): declared, the request cannot state them.
    - Probation and fixed-term rules carry no amount the engine computes.

??? note "Controllo 2026-10-15: claude-opus-5-5"
    **Ambito:** Checklist item 'fondi sanitari, previdenza complementare, bilateralità e quote a carico di lavoratore e datore': the pension, health and bilateral contributions of the file against the text read in the P1 review.

    - The CCNL of 8 October 2020 sets no contractual pension, health or bilateral contribution: Art. 74 only confirms the will to institute a supplementary pension. None is modelled.

??? note "Controllo 2026-10-17: claude-opus-5-5"
    **Ambito:** Periodic review due 2026-12-31: the minimi of every level against the CCNL of 8 October 2020, the status of the renewal, and the readiness of the file.

    - The 28 minimi of the file are printed in the CCNL of 8 October 2020. Match.
    - No renewal of the CCNL 2016-2018 was signed by 2026-10-17: the unions report a contract in ultrattività and a dispute open in January 2026 (FP CGIL, letter to the Ministry of Health and the Conferenza delle Regioni); the 2020 tables stay in force.
    - Not promoted to reviewed: verification.confidence is unverified, the level records are derived from a CCNL text of 2020 with an aggregator as second source, and shift_on_call_allowances and part_time_supplementary_rate are open. The derived rule stays derived.

??? note "Controllo 2026-11-10: claude-opus-5-5"
    **Ambito:** Art. 61(c)(1) and (4), cached PDF page 91, cover page 1 and Art. 4; daily shift rotation allowances.

    - EUR 4.50 for specialized auxiliaries and eligible health/technical category B-DS staff on three shifts; EUR 2.06 for eligible A-DS operators alternating scheduled morning and afternoon shifts. Not cumulative. Actual service days are counted independently of night hours; Art. 4 makes effects start 9 October 2020.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[2:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:day_shift]: work/role/rate not applicable (ausiliari specializzati e personale sanitario/tecnico destinato esclusivamente a diagnosi, cura e riabilitazione, con rotazione su tre turni); bands[6:day_shift]: work/role/rate not applicable (operatori su almeno due turni antimeridiano e pomeridiano con effettiva rotazione); travel: kind quotas applied by hand.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[2:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:day_shift]: work/role/rate not applicable (ausiliari specializzati e personale sanitario/tecnico destinato esclusivamente a diagnosi, cura e riabilitazione, con rotazione su tre turni); bands[6:day_shift]: work/role/rate not applicable (operatori su almeno due turni antimeridiano e pomeridiano con effettiva rotazione); travel: kind quotas applied by hand.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[2:holiday_compensatory_rest]: more holiday_compensatory_rest bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:day_shift]: work/role/rate not applicable (ausiliari specializzati e personale sanitario/tecnico destinato esclusivamente a diagnosi, cura e riabilitazione, con rotazione su tre turni); bands[6:day_shift]: work/role/rate not applicable (operatori su almeno due turni antimeridiano e pomeridiano con effettiva rotazione); travel: kind quotas applied by hand.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The trasferta allowance against the signed text.

    - The file had no travel allowance.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Art. 56 frozen RIA, art. 61 c) rotating-shift roles and art. 60 adoption of the pronta disponibilità: what the caller states.

    - The three amounts are facts of the worker or of the employer's roster the caller states; no CCNL amount is missing.
    - The statutory IPCA adjustment of the coverage note has no official text in four searches: left open and escalated.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Arts. 30, 31, 60, 61(a)-(b), 66 and 73: holiday and Sunday turns, radiation risk, on-call TFR; the statutory IPCA note.

    - Art. 61(b) pp. 90-91: the indennità festiva of EUR 17.82 (more than half of the turn) or EUR 8.91 (at least two hours, at most half) per turn, one per festività; art. 30 p. 41 pays it on a Sunday worked by a worker resting on another day; art. 31 p. 42 gives a corresponding rest within four months, or the hours paid apart when it cannot be taken. Modelled as per-turn bands by service.
    - Art. 61(a) p. 90: radiation risk EUR 1,239.50 a year, fractioned by actual service, to radiation-protection category A and to the TSRM; art. 66 p. 96 leaves it out of the tredicesima; art. 73 p. 99 'indennità specifiche' puts it in the TFR. Modelled as a role allowance of 103.29 a month on every level.
    - Art. 60 p. 90: the pronta disponibilità enters the TFR base as an indennità specifica (maintainer decision of 2026-12-07, general criterion: worker-favourable reading); the previous non-TFR choice was unverified.
    - The statutory IPCA adjustment note cited a 'Decreto Lavoro 2026' with no official text: deleted by the maintainer's decision of 2026-12-07, to reopen only if a text appears.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 72 permanent-employment notice and Art. 73 TFR base, against the 2020 full agreement

    - Thirty calendar days for all permanent employees past probation; Art. 73 expressly lists substitute notice indemnity in the TFR base; fixed-term formula not represented.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 43, Infortunio sul lavoro and Trattamento economico b), PDF pp. 59-60, on the page images: the pay of a work injury.

    - Art. 43 pays a work injury in full to the 365th day and has 60% of the pay advanced: neither was in the file, and a work injury was paid the measures of the law alone.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The working week and the hourly divisor, PDF pages 19, 20 and 88, on the page images.

    - The file divided the month by 156 for every level: the levels of 38 hours (D4, DS4, E, E1, E2) divide by 164.58.
    - The INAIL daily base of a run that states no week took 40 hours: 36, or 38 on those levels.

??? note "Controllo 2027-01-02: gpt-6.2-sol"
    **Ambito:** The whole agreement file, without its review records, against the text layer of the CCNL of 8 October 2020, in 79 rows by clause; the list of 61 statements was fixed before the text was opened. Checked holds only what was compared in full. The other rules were compared in part: their amounts agree with the text, but some conditions rest on the law, which was not given, or on a declared reading. The overtime regime of the nurses (parameters.nurse_overtime, parameters.nurse_overtime_levels) comes from the law alone and was not compared.

    - Corrected: the apprenticeship of 24 months opened category D and the one of 36 months opened categories B and C; art. 23 n. 9 gives 24 months to B and C and 36 to D.
    - Disagreement kept as it is: the reader counts the 365th day of a work injury as unpaid, because the band at zero starts from day 365. The days of the band count from the day after the injury, so that band starts with the 366th day of absence.
    - Declared readings the text neither states nor excludes: the attendance award paid at the exit (art. 65), the home care allowance in the TFR base (arts. 61 and 73), the average of the variable pay in the notice (arts. 50 and 72).

??? note "Controllo 2027-01-02: gpt-6.2-sol"
    **Ambito:** The rules the reading of the whole text of the same day had compared in part: allowances by day of presence, notice, work injury, working week and divisors, pay base, frozen seniority, thirteenth, night, holiday and Sunday bands, on-call turns and what enters the TFR. Read against the CCNL of 8 October 2020 (arts. 4, 18, 23, 30, 31, 43, 56, 58, 60, 61, 66, 72, 73), D.P.R. 1124/1965 arts. 68 and 73 and arts. 2118, 2120 and 2121 c.c. as published by Normattiva, with the meaning of each field given by the docstrings of the engine. 767 values listed before the texts were opened: every value of the rules was compared, save the gap the allowances by day of presence record before 9 October 2020; the records about the sources (document, address, hash, model, status and dates of the extraction) were not. It replaces three entries of 9 November 2026 (ai-personal-aiop, ai-shift-standby, ai-sanita-effective-eligibility), which did not say which values they had read, removed by decision of the maintainer of 2 January 2027.

    - Corrected: the holiday and Sunday bands quote art. 4 and did not name its page, 2.
    - Disagreement kept as it is: the reader measures the advance of a work injury (art. 43, 60% of the pay) on the retribuzione globale, the file on the INAIL base (the whole indemnity to the 90th day, 0.80 of it after). Who advances a part of the sum can change, what the worker receives does not: declared in the rule.
    - Disagreement kept as it is: the working week and the divisors start on 1 July 2020 in the file and on 9 October 2020 in art. 4; the terms of the agreement before were not read, and no amount was shown to change.
    - The individual elements of the hourly base are those the caller states: one that art. 58 does not name must not be entered there, as the rule says.
    - Declared readings: 47 values the text neither states nor excludes, each marked in the rule it belongs to.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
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

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

!!! warning "sanita-privata-aiop-aris/legacy_personal_award_unlisted_grade · base_salary · effetto sugli importi: unknown · unsourced"
    Art. 51 and Table 2 (pp. 72–73, 105): no personal award amount is published for D4 or DS. The table stops at D3. Do not infer either forfeiture of an individual undertaking or a contractual rate for either grade.

    **Quando:** si applica `base_salary`; livello: D4, DS; ruolo: legacy_health_profession.

    **Come si risolve:** Check the documented individual carry-over. State it separately as an IndividualElement if it exists; no contractual rate is inferred.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "sanita-privata-aiop-aris/frozen_individual_seniority · seniority · effetto sugli importi: yes · chiuso con una nostra scelta"
    Art. 56 freezes the worker's RIA balance acquired by 31 December 1993; maximum_count=0 stops new accrual but does not provide the balance. Supply the actual preserved monthly balance as IndividualElement(code='frozen_ria', monthly=<worker balance>, absorbable=False, as_of=None, extra_months=True, tfr_relevant=True). It is paid monthly and included in the Art. 58 daily/hourly base and Art. 66 thirteenth; Art. 73 applies the ordinary TFR base. No national amount is specified.

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: rare cases through the closest existing input): the RIA frozen at 31 December 1993 (art. 56, AIOP PDF p. 125) is a historical balance of the worker, not a CCNL amount; the caller states it as IndividualElement(code='frozen_ria', absorbable=False, extra_months=True, tfr_relevant=True), which the engine adds to the daily and hourly base (art. 58), the thirteenth (art. 66) and the TFR base (art. 73). Art. 49 names the superminimi and the mansioni superiori as absorbable, not the RIA: the worker-favourable reading keeps it whole.

!!! note "sanita-privata-aiop-aris/shift_on_call_allowances · overtime · effetto sugli importi: yes · chiuso con una nostra scelta"
    SHIFT AND RISK ALLOWANCES (Arts. 30, 31, 60-61, pp. 41-42, 90-91): night hours between 22:00 and 06:00 (EUR 2.74 an hour) and on-call turns of 4 to 12 hours (EUR 21.69 for 12 hours, pro rata plus 10% below) are paid from event facts, both out of the TFR base, as art. 73 does not name them. A holiday or Sunday turn is a HolidayWorkEvent with shifts=1 and the service over_half_shift (EUR 17.82) or half_shift_or_less (EUR 8.91, at least two hours), one per festività; with the compensatory rest of art. 31 or on a Sunday of art. 30 the hours are covered by the monthly pay, without the rest they are due apart and the run reports them. Radiation risk (art. 61 a): EUR 1,239.50 a year, 103.29 a month to the role radiation_risk, out of the tredicesima and of the TFR. Calls are separate work events; the compensatory and eleven-hour rests change no pay and the eight on-call days a month are a norm that caps no payment. Under Art. 22 (p. 24), holiday/Sunday and on-call turn amounts use the same hours share per attended day as daily presence allowances; full vertical days keep the turn amounts whole. Night pay remains EUR 2.74 per actual hour.

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved (review of 2026-12-07). Art. 61(b) holiday turns: per-turn bands of EUR 17.82 and EUR 8.91 for the holiday with and without the compensatory rest of art. 31 and the Sunday of art. 30, the service stating the share of the scheduled turn worked, one per festività (the higher one: maintainer decision of 2026-12-07, general criterion: worker-favourable reading), night hours apart at EUR 2.74. Art. 61(a) radiation risk: EUR 1,239.50 a year as a monthly allowance of 103.29 to the role radiation_risk, out of the tredicesima. Art. 60 on-call: calls are work events; rests and the eight-day norm change no pay. Declared reading of 2027-01-02, which replaces the one of 2026-12-07: on-call pay is out of the TFR base, as 'indennità specifiche' and 'indennità professionali' in art. 73 p. 99 are the titles of arts. 63 and 64 and on-call is art. 60, 'Pronta disponibilità'. The allowances of art. 61 are out for the same reason, except the home care of letter c) point 5, which p. 92 makes part of the 'nozione di retribuzione'.

!!! note "sanita-privata-aiop-aris/daily_rotating_shift_allowances · overtime · effetto sugli importi: yes · chiuso con una nostra scelta"
    DAILY ROTATING SHIFT ALLOWANCES (Art. 61(c), p. 91): EUR 4.50 per counted actual service day for eligible staff stably rotating across three shifts, or EUR 2.06 for eligible staff stably alternating scheduled morning and afternoon shifts; these rates are mutually exclusive. Caller-stated roles assert both the qualifying profile and stable monthly rotation; night-hour facts do not establish either. The PDF cover prints 8 October 2020 and Art. 4 makes effects start the following day, 9 October 2020.

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: rare cases through the closest existing input): the stable monthly rotation on three shifts (art. 61 c) 1, EUR 4.50 a day) or on morning and afternoon (art. 61 c) 4, EUR 2.06 a day, not cumulable) is a fact of the employer's roster, stated by the role of the worker; the CCNL sets no numeric threshold of rotation (AIOP PDF pp. 128-129).

!!! note "sanita-privata-aiop-aris/enterprise_on_call_adoption_profiles · standby · effetto sugli importi: yes · chiuso con una nostra scelta"
    ENTERPRISE ON-CALL ADOPTION AND COVERED PROFILES (Art. 60, p. 89): enterprise-level evaluation and regulation, after consultation, defines the profiles involved. The caller asserts the enterprise has adopted the service and the worker is covered by submitting on-call events; the engine does not verify the enterprise agreement or profile eligibility.

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: rare cases through the closest existing input): the adoption of the pronta disponibilità and the profiles it covers are set by the enterprise after the consultation of art. 8 (a verbale even without agreement, art. 60, AIOP PDF pp. 126-127); the turns the employer states are paid at the art. 60 rates, the reading favourable to the worker who served them.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| Official CCNL text signed 2020-10-08; salary tables in Tabella 1 effective 2020-07-01 per Art. 51; values conglobated (EADR included per Art. 55) | altro | 2020-10-08 | [↗](https://www.fondazionerimed.eu/wp-content/uploads/2023/12/CCNL-CASE-DI-CURA-PRIVATE-08.10.2020.pdf) |
| CNEL registry entry confirming code T011, 146585 employees, ARIS/AIOP signatories | cnel | — | [↗](https://www.contratticcnl.it/ccnl/t011/) |

??? note "Note di copertura"
    CCNL signed 2020-10-08; nominally covers 2016-2018 (Art. 4). Applied in ultrattività from 2019 onwards. Salary tables (Tabella 1) effective 2020-07-01 per Art. 51. No renewal signed as of 2026-09-09. Confirmed 2026-09-09: preintesa June 2020 is the last event; all 2023-2025 bridge agreements found refer to the separate AIOP RSA contract (different CNEL code). The AIOP-ARIS ospedaliero (T011) T011 remains in pure ultrattività.
    
    Salary values are conglobated: EADR incorporated into tabellare from 2020-07-01 per Art. 55. Back-calculation: A 1467.45×13=19076.85 ✓; C4 2076.38×13=26992.94 ✓; DS4 2418.05×13=31434.65 ✓.
    
    28 levels (A, A1–A4, B, B1–B4, C, C1–C4, D, D1–D4, DS, DS1–DS4, E, E1, E2). Order assigned by 2020-07-01 salary because professional families A/B/C/D/DS/E have overlapping salary ranges — categories are not a single hierarchy. A4 (order 6) is paid above B (order 5) per Tabella 1. Art. 48(A) suspends other horizontal progressions; the mandatory passages retained by Arts. 48(B) and 52 advance pay when the qualifying role and credited service are declared. For A and A1 state career_category_a_same_qualification with the qualifying service from hire, not from A1.
    
    CCNL covers ospedalieri, IRCCS, riabilitazione (AIOP/ARIS members). Does not apply to RSA governed by separate AIOP RSA or Uneba agreements.
    
    hourly_divisor=156 (Art. 58: paga giornaliera=monthly/26, oraria=giornaliera/6 for 36h/week). Levels D4, DS4, E, E1, E2 work 38h/week per Art. 18 (oraria=giornaliera/6.33): their divisor is 164.58.
    
    Art. 23(2) admits qualifications in A, B, C and D, not DS and E. Art. 52 places initial qualifications also at A2, B2, B3, C1, D2 and D4, which are selectable on their category’s track. Eligibility is by qualification, not grade: the caller must exclude OSS, Albo-registered nursing professions, midwives, radiographers, and technical health, rehabilitation and prevention professions under Art. 23(2).
    
    INPS: terziario sector, 2026-terziario.json: employee 9.36% (up to 5 employees), 9.46% (6-15), 9.76% (above 15); employer 29.31%, 29.51% and 30.11% on the same tiers. Private healthcare (AIOP/ARIS) is classified under terziario standard rates; no healthcare-specific INPS regime applies. INPS Circolare n. 6/2026 confirms the 9.19% IVS employee rate for private sector workers. (review of 2026-10-30)
    
    TERM: the CCNL of 8 October 2020 renews the economic part 2016-2018 and its table applies from 1 July 2020; no later renewal signed by AIOP and ARIS was found on 14 October 2026 (the unions were still asking to open the table), so the 2020 tabellari stay in force under ultrattività.
    
    APPRENTICESHIP (Art. 23 points 9, 13 and 14, pp. 29–31): category A lasts 12 months. Pay 85% in months 1–9, 90% in months 10–12, and full pay once the training ends. The legacy track identifier “Apprendistato professionalizzante 18 mesi” is retained for A and A2; it does not set the duration. State Apprentice.training_ends_on for a declared extension for qualifying sickness, injury or involuntary suspension over thirty days. The other tracks keep the 85%/90% steps at 12 and 18 elapsed months. Apprentices accrue no seniority during training.
    
    Art. 63 (pp. 93–94), declared reading: apply the specific allowance table by the positions it names. The EUR 428.66 annual nursing allowance names D only, not D1–D4; the heads' rows name DS, DS1 and DS2, not DS3. The same table lists C through C4 and the older midwives' D1–D4 individually when it covers all those positions. A D nurse with the stated Art. 62 coordination assignment retains EUR 428.66 annually on passage to DS, DS1 or DS2 without declaring a second nursing role.
    
    Declared worker-favourable Art. 64 reading (p. 94): “di Ospedale Classificato, IRCCS e Presidi” qualifies only the collaborating pharmacist. The other scientific assistants receive EUR 4,018.03 annually, or EUR 4,901.17 from five years, regardless of facility.
    
    PART-TIME SUPPLEMENTARY HOURS: the ore supplementari of a part-time worker take a 15% maggiorazione of the retribuzione oraria globale (Art. 22, CCNL 8 October 2020, p. 25), band OT_SUPPLEMENTARE for OvertimeKind.SUPPLEMENTARY. The hour of art. 58 is in the TFR base, the 15% is out (art. 73 p. 99, declared reading). Banked hours paid in June stay out of it, a declared limit.
    
    At withdrawal on training completion, 15 calendar days from the end of training; not the ordinary 30-day band.
    
    Declared Arts. 22 and 65 reading: keep day thresholds at full-time counts for horizontal part time, scaling EUR 450 and EUR 15 by hours. For vertical full days scale both day thresholds and the target award by contracted days; keep the full EUR 15 per day. Round thresholds separately to the nearest whole day, halves up (258/267 at 50% become 129/134). For a mixed pattern also apply the average hours fraction per attended day. Art. 22 explicitly pays shift and presence allowances in full for a full vertical day. Declared reading: daily rotation, qualifying ward and home-care allowances follow hours per attended day; count only qualifying days, without a second reduction for fewer days.
    
    SICKNESS, NET CEILING (Art. 43 p. 60): the top-up may leave the net of a month a few cents above that of a month worked (EUR 0.03 in the case of level C, ten days in March 2026). The cause is an INPS rule: contributions are due on a base rounded to the whole euro, up to 49 cents down and from 50 cents up (INPS circ. 208/2001, resolution of the Board no. 1123 of 17 November 1998), and the two months round differently. Before that rounding the two nets are equal, as the ceiling asks.
    
    CNEL code T011 verified at https://www.contratticcnl.it/ccnl/t011/ (146585 employees, ARIS/AIOP, ATECO 86).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/sanita-privata-aiop-aris.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/sanita-privata-aiop-aris.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): [annual_conguaglio](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/sanita-privata-aiop-aris_annual_conguaglio.json), [employer_cost](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/sanita-privata-aiop-aris_employer_cost.json), [extra_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/sanita-privata-aiop-aris_extra_month.json), [ordinary_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/sanita-privata-aiop-aris_ordinary_month.json), [ordinary_month_hand_oracle](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/sanita-privata-aiop-aris_ordinary_month_hand_oracle.json), [ordinary_month_typed_pay](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/sanita-privata-aiop-aris_ordinary_month_typed_pay.json), [partial_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/sanita-privata-aiop-aris_partial_month.json), [termination](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/sanita-privata-aiop-aris_termination.json), [variable](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/sanita-privata-aiop-aris_variable.json).
- Casi di riferimento: [C_2026](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/reference_case/sanita-privata-aiop-aris_C_2026.json), [D_2026_generated](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/reference_case/sanita-privata-aiop-aris_D_2026_generated.json).
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/sanita-privata-aiop-aris.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/sanita-privata-aiop-aris.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/sanita-privata-aiop-aris/example.py"
```
