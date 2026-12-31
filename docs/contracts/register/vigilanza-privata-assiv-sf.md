# Registro tecnico: CCNL Istituti e Imprese di Vigilanza Privata e Servizi Fiduciari — ASSIV/ANIVP/UNIV (Servizi fiduciari)

| | |
|---|---|
| **Codice CNEL** | `HV17` |
| **Settore** | vigilanza privata — servizi fiduciari (SF) |
| **Famiglia** | `vigilanza` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2023-05-30 |
| **Lavoratori** | 55.327 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 24 su 101 |

[← Scheda del contratto](../vigilanza-privata-assiv-sf.md)

??? note "Firmatari"
    - ASSIV
    - ANIVP
    - UNIV
    - Legacoop Produzione e Servizi
    - AGCI Servizi
    - Confcooperative Lavoro e Servizi
    - FILCAMS-CGIL
    - FISASCAT-CISL
    - UILTUCS-UIL

## Copertura

Dal registro delle capacità del motore. Le funzioni che dipendono da un evento e quelle fuori dai dati di ingresso sono uguali per tutti i contratti: vedi la [matrice](../capability-matrix.md).

| | Calcolo di base di un contratto |
|---|---|
| ✅ | Ogni funzione di base si calcola dalle regole e dai dati della richiesta |
| ⏳ | Completo fino alla data scritta in **Limiti**: da lì serve un importo che le parti o gli enti non hanno ancora pubblicato |
| ⚠️ | I dati del contratto lasciano una funzione a metà già oggi: vedi **Limiti** |

| | |
|---|---|
| **Calcolo di base** | ✅ |
| **Limiti di questo contratto** | — |

Semplificazioni documentate: 1. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 66 verified / 0 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2023-05-30 |
| **Ultimo controllo** | 2026-12-24 |
| **Ultimo aumento noto** | 2026-12-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** CNEL archive of HV17 and HV51; CCNL 8 April 2013 Parte servizi fiduciari Art. 25 (PDF p. 117, page image); ipotesi 30 May 2023 (OCR, 43 pages); UILTUCS tables of 16 February 2024 (no seniority figures).

    - The file holds the HV17 pay tables (A-E 2023-2026 match the accordo of 16 February 2024), not those of FEDERDAT (HV51): renamed vigilanza-privata-assiv-sf, signatories of HV17.
    - Seniority: six triennial increments A 21, B 19, C 17, D 15, E none; the file had 29/26/22/19/17.50 and a maximum of 10 with no HV17 source.
    - The apprenticeship note quoted the FEDERDAT text: recorded as an open limitation.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Paga conglobata of levels A-E against the signed tables of 16 February 2024, page 2, read on the page image.

    - Every level was shifted one column: the amount of 1/01/24 was dated 1/06/23, and so on; the December 2026 tranche was missing. Nine periods rebuilt on the printed dates 01/06/23 ... 01/12/26 (an independent reading and a separate investigation agreed).

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto over the calendar year and paid days, against the research of a separate model session; quotes checked on the source.

    - Comporto of 240 days over the calendar year; pay ends after 180 days.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:sunday].
    - Left out: bands[1:night_holiday]: quote quote_not_in_file; bands[2:night_holiday]: more night_holiday bands the engine cannot tell apart; bands[3:holiday]: quote quote_not_in_file; bands[4:rest_day]: quote skipped; none.shift_work: skipped; none.night: skipped.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.
    - Left out: bands[0:sunday]: quote skipped; bands[1:night_holiday]: quote skipped; bands[2:night_holiday]: quote skipped; bands[3:holiday]: quote skipped; bands[4:rest_day]: quote skipped; none.shift_work: skipped; none.night: skipped.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256.

    - Sourced: parameters.accrual_rule.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Sezione Servizi Fiduciari of the CCNL 2013-2015 (ANIVP copy, PDF pp. 106-114, OCR at 300 dpi checked on the page images) and the agreement of 16 February 2024 (PDF pp. 2-3); the shared texts of 30 May 2023 (40 pages, OCR) change no clause read here.

    - Overtime re-sourced from art. 11: weekday 25% up to the 48th weekly hour and 30% after, night 35%, Sunday and holiday 50%, at night 60%; the old bands (30/35/40) cited a table PDF of no such clause.
    - Sunday work by day and at night with the full timeline of the agreement of 16 February 2024 (40/50% until 2023, then 25/30, 20/25, 15/20); the Sunday night rate needs the new work night_sunday.
    - Holiday work 40% by day and 50% at night, hours paid apart by L. 260/1949 to which art. 17 refers.
    - Night and shift work: no premium for ordinary weekday night or shift hours (artt. 10, 11, 15, 33).
    - Holidays on the weekly rest day: art. 18, the eleven holidays of art. 17, daily quota over 22 or 26 (art. 10).
    - Monthly payments: 13 (art. 26) and 14 from 1 January 2024 (new art. 26).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority.

    - The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** A reading the signed texts leave open, settled by the maintainer decision of 2026-12-05: apprenticeship_rule_unsourced.

    - Art. 33 of the servizi fiduciari section applies the general part of the CCNL to this staff; the apprenticeship of the general part pays 100% of the destination level, as for the vigilanza (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Leave, absences, sickness, apprenticeship and the premiums of the servizi fiduciari section against the CCNL of 8 April 2013 (ADAPT searchable copy, quotes checked with pdftotext; ASSIV scan, OCR of pages 104-120), the renewal of 30 May 2023 and the agreement of 16 February 2024.

    - Leave: art. 19, 22 days on five days and 26 on six; the file had 25 days from a FEDERDAT document.
    - Absences: art. 10, daily quota over 22 or 26 by the week; by_22 added for a five-day week.
    - Sickness: art. 30 applies art. 125, which keeps art. 124: 100% of the net pay from day 1 for 180 days; the file had 75% from a FEDERDAT document.
    - Art. 11: the sixth-day 10% added as SF_SESTO_GIORNO; Titolo III: supplementary hours of part-time at 38% added as OT_SUPPLEMENTARE_PT.
    - Art. 14: the rest-day 10%/15% of the daily quota is not modelled (per day, on a base the bands cannot express): coverage note.
    - Apprenticeship: the HV17 annex of arts. 35-51 was not found; the note now says the 100% rests on the maintainer decision alone.
    - The official UNIV text that includes the agreement of 28 February 2014 (OCR of PDF pp. 80, 101-110) has the same wording of arts. 124-125, SF arts. 10, 11, 19 and the 38% of Titolo III.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Rest-day work and the accrual of ferie of the servizi fiduciari section against the CCNL of 8 April 2013 (ADAPT searchable copy checked with pdftotext, ASSIV scan by OCR) and the agreements of 30 May 2023 and 16 February 2024.

    - Rest-day work, art. 14 (PDF p. 113): 10% of the daily quota of the normale retribuzione, 15% when the rest is recovered after seven consecutive days of work; now two bands paid per day on the daily quota of art. 10 (26, or 22 on a five-day week), chosen by the service of the event.
    - Ferie: the section had no accrual and no termination basis, so no ferie accrued; art. 33 (p. 120) applies the general part, whose art. 87 (p. 61) accrues a twelfth a month with fractions over 15 days as a month; the indemnity takes the daily quota of art. 10.
    - The agreements of 30/5/2023 and 16/2/2024 change neither art. 14 nor art. 87; the 2024 agreement changes only the Sunday rows of art. 11 and introduces the 14th.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 29 of the section Servizi Fiduciari of the CCNL of 8 April 2013 (PDF p. 119, page image of the signed scan and searchable copy).

    - The earlier note quoted art. 139, the table of the guards; the fiduciary services have a notice of their own, by level alone.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** The notice article read a second time by an independent reader, and the clauses outside it that touch the notice (page images).

    - The terms agree with the second reading.
    - The coverage did not name the ferie during a dismissal notice nor the dismissal past the comporto without notice.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The months the quattordicesima accrues over, its pay and its day of payment, Art. 26 della Sezione Servizi Fiduciari, come sostituito dal 1° gennaio 2024, p. 2 (page image).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.
    - The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June.
    - Added the day of payment of the same clause, by 15 July: a year plan paid it in June.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** Blind reading of the clause by a separate model on the OCR text of p. 2 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the clause names the twelve months, 1 July to 30 June.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.
    - Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same.
    - MATCH: paid by 15 July.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `A` | Livello A | € 2,032.24 | 2026-12-01 |
| `B` | Livello B | € 1,849.18 | 2026-12-01 |
| `C` | Livello C | € 1,556.29 | 2026-12-01 |
| `D` | Livello D | € 1,300.00 | 2026-12-01 |
| `E` | Livello E (entry, primi 9 mesi) | € 1,207.14 | 2026-12-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    COMPORTO OF ONE ILLNESS (Art. 125, PDF p. 84): up to 300 days of the same illness in a calendar year when certified before the worker reaches 240 sick days. State the certificate using SicknessEpisode.same_episode_certified_on; without it the limit is 240 days. The days past 180 are unpaid either way.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| Tabelle retributive GPG e SF, 2023-2026. SF: 14a mensilita introdotta dal 01/01/2024 (ipotesi accordo 16/02/2024). 8 tranches: 01/06/2023, 01/01/2024, 01/07/2024, 01/10/2024, 01/01/2025, 01/07/2025, 01/12/2025, 01/04/2026. | tabella_retributiva | 2024-02-16 | [↗](https://uiltucs.it/wp-content/uploads/2024/07/Tabelle-CCNL-16.2.2024_firmato-2023-2026.pdf) |

??? note "Note di copertura"
    CCNL HV17 (ASSIV/ANIVP/UNIV with FILCAMS/FISASCAT/UILTUCS), Servizi Fiduciari section. Conglobated, divisor 173. 5 levels (A-E). 14a mensilita from 01/01/2024; before that 13 months. 8 tranches, last at 01/04/2026 (SF schedule). Level F absent from tables (may be entry/apprenticeship only; verify base CCNL 2013).
    
    SENIORITY (Parte servizi fiduciari Art. 25, CCNL 2013, PDF p. 117): six triennial increments, A 21, B 19, C 17, D 15 EUR from February 2018, none for level E; unchanged by the ipotesi of 30 May 2023. The earlier amounts (29/26/22/19/17.50) and maximum of 10 came from no HV17 text.
    
    ADDITIONAL MONTHS: 13 for Jun 2023-Dec 2023 (pre-quattordicesima); 14 from 01/01/2024 onward (quattordicesima introduced by rinnovo July 2023 renewal, per fiscoetasse.com). Level E: entry-level for first 9 months of tenure per contract text — correct by design.
    
    COMPORTO AND PAID DAYS (Artt. 124-125, CCNL 2013 (unchanged by the renewal of 30 May 2023), PDF p. 83-84, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): 'ha diritto alla normale retribuzione netta mensile [...] per un periodo massimo di 180 giorni'; 'ha diritto alla conservazione del posto di lavoro per i seguenti periodi: - fino a 240 (duecentoquaranta) giorni di malattia riferibile a più episodi morbosi, nell'arco di un anno solare'. Modelled as sickness_rules.comporto_calendar_year with max_duration_days 240; a tier at 0 from the seventh month of 30 days ends the pay on day 180 of the relapse chain.
    
    TERMINATION NOTICE (section Servizi Fiduciari, art. 29 of the CCNL of 8 April 2013): 15 calendar days for levels C, D and E, 30 for B, 40 for A, at any service, the same for resignation; from the next 1st or 16th.
    
    TERMINATION NOTICE, special cases not read: 'le ferie non possono essere concesse durante il periodo di preavviso di licenziamento' (p. 61), which the caller keeps to; past the comporto the employer may dismiss 'senza obbligo di preavviso' (p. 84): the run pays the notice there too, since art. 2110 c. 2 c.c. lets the employer withdraw 'a norma dell'art. 2118', the article of the notice (worker-favourable reading). The two clauses are of the general part, which art. 33 applies to the fiduciary services 'in quanto applicabili'.
    
    APPRENTICESHIP: modelled as 100% of the destination level. The art. 86 quoted before is of the FEDERDAT CCNL (CNEL HV51), not of this one. The CCNL of 8 April 2013 (PDF p. 46, Capo 1 - Apprendistato) leaves arts. 35-51 to an annex 'Riordino della disciplina del rapporto di apprendistato' that no text read holds (CNEL archive, ASSIV, ANIVP, UNIV, UILTUCS copies, the agreements of 2023 and 2024): the 100% rests only on the maintainer decision of 2026-12-05 (art. 33 of the servizi fiduciari section applies the general part, as for the vigilanza). 100% is the ceiling D.Lgs. 81/2015 art. 42 c. 5 b allows, so no apprentice is paid less than a signed clause could set.
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    
    REST-DAY WORK (Sezione Servizi Fiduciari art. 14, PDF p. 113, https://www.bollettinoadapt.it/wp-content/uploads/2019/10/ccnl2013.pdf, sha256 c6b3a6176dee20e6a727e4da153bd3511850275e991e0e344f92e1d1b4c0df79): 10% of the daily quota of the normale retribuzione (paga conglobata and scatti, art. 23) for the rest day worked, 15% instead when the rest is recovered after seven consecutive days of work; the daily quota is the monthly pay over 26, or 22 on a five-day week (art. 10). Bands SF_RIPOSO_SETTIMANALE (service 'recovered') and SF_RIPOSO_SETTIMANALE_OLTRE_7 (service 'recovered_after_seven_days'), paid per day: the HolidayWorkEvent of kind rest_day states the service; without it the event is not derived. A part-time worker's day is not derived either: the caller states the amount.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/vigilanza-privata-assiv-sf.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/vigilanza-privata-assiv-sf.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/vigilanza-privata-assiv-sf.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/vigilanza-privata-assiv-sf.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/vigilanza-privata-assiv-sf/example.py"
```
