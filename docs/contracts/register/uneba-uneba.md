# Registro tecnico: CCNL Istituzioni Socio-Assistenziali — UNEBA

| | |
|---|---|
| **Codice CNEL** | `T141` |
| **Settore** | servizi socio-assistenziali |
| **Famiglia** | `socio-sanitario` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2025-01-24 |
| **Lavoratori** | 134.985 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 🤖 AI |
| **Clausole con risposta** | 192 su 192 |

[← Scheda del contratto](../uneba-uneba.md)

??? note "Firmatari"
    - UNEBA
    - FP-CGIL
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

Semplificazioni documentate: 0. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 71 verified / 1 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 🤖 AI | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-01-24 |
| **Ultimo controllo** | 2026-12-27 |
| **Ultimo aumento noto** | 2026-03-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-27 | claude-opus-5-6 (ai) | corrected |
| 2026-12-27 | claude-opus-5-6 (ai) | corrected |
| 2026-12-27 | claude-opus-5-6 (ai) | corrected |
| 2026-12-27 | claude-sonnet-5-6 (ai) | corrected |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 44 - Tredicesima mensilità (p. 44): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell’anno la lavoratrice ed il lavoratore avranno diritto a tanti dodicesimi dell’ammontare della 13° mensilità per quanti sono i mesi di servizio prestato. Le frazioni di mese pari o superiori ai 15 giorni saranno considerate come mese intero.". Match: at_least 15.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 34 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Art. 22 apprenticeship pay of the CCNL UNEBA 2023-2025 (PDF p. 32), text layer; the 2025 accordo (OCR, 30 pages) does not touch it.

    - The apprentice bands are 85% and 90% split at half of the duration, not 90/95/100% in three thirds: apprentices were overpaid.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night_shift], bands[1:night], bands[2:sunday], bands[3:holiday_compensatory_rest], bands[5:night_holiday_compensatory_rest].
    - Left out: bands[4:holiday]: quote quote_not_in_file; travel: kind share applied by hand.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 73 notice, the dismissal supplement for levels 4–6 and first-or-sixteenth start; checked the later signed renewal for changes.

    - The later signed 2025 renewal cited in the agreement does not replace art. 73. The older source includes the former seventh level although it is not present in the current agreement level list; the notice table retains the source's row without inventing pay for that level.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 52, PDF p. 59 and 60 (page images).

    - The four rates match the text; they were cited without a page or a quote.
    - Not modelled: the overtime put in the Banca ore, whose premiums are those of art. 53, and the hours of a worked holiday without the rest (art. 54).

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 69, PDF pp. 75-76, on the page images: the sickness pay.

    - The file paid 100% from the first day; the text gives 90% to the 17th day and 100% from the 18th.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 69, Malattia ed infortunio (printed pp. 74-75), PDF pp. 75-76, on the page images: the pay of a work injury.

    - Art. 69 pays a work injury 90% and then 100% of the pay to the 180th day and has 80% of the INAIL indemnity advanced: neither was in the file, and a work injury was paid the measures of the law alone.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The working week and the hourly divisor, PDF pages 52 and 57, on the page images.

    - The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 38 hours.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The months the quattordicesima accrues over, Art. 46 - Quattordicesima mensilità, p. 55-56 (text layer).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** Blind reading of the clause by a separate model on the text layer of p. 55-56 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.

??? note "Controllo 2026-12-27: claude-opus-5-6"
    **Ambito:** Pay clauses on the text layer of the signed text: art. 22 (pp. 34-39) and All. 4 (pp. 102-118), art. 23 (p. 41), art. 37 (pp. 47-49), arts. 42 and 43 (pp. 52-54), art. 45 (p. 56), art. 48 (p. 57), art. 80 (p. 85), with the CCNL 2017-2019 for the table before the renewal, the suspension of the increments and the day it was signed.

    - The file had no suspension of the increments from 1 June 2020 to 31 December 2022: a worker of level 4S hired on 1 January 2017 was paid the third increment, 28.41 a month, 31 months early.
    - The coordination allowance (50.00 on fourteen months), the home care allowance (0.50 a day) and the minimo before the renewal were not in the file.
    - The OSS apprentice of level 4 has the 18 months of the profile, not 24.
    - Table B of the CCNL 2017-2019 plus the increases gives the Tabella A of every level: 70.00 at 4S.
    - The quattordicesima was run in June: art. 46 pays it by July, on the pay of 30 June. A worker of level 4S leaving on 30 June 2026 lacked 1,542.86 in the last payslip.

??? note "Controllo 2026-12-27: claude-opus-5-6"
    **Ambito:** Working time and leave on the text layer of the signed text: art. 21 G and H (PDF pp. 32-33), art. 35 (p. 44), art. 42 (p. 52), arts. 50 to 57 (pp. 57-63), art. 66 (pp. 72-73), art. 71 (p. 77), art. 76 (pp. 81-82). Art. 52 compared with the text of 2017-2019 and with that of 2010-2012.

    - The file had none of the part-time premiums, no pay for a worked holiday without rest, no ROL, no payment of the leave left at the end and no bank of hours: a run asked for them stopped or paid nothing.
    - A holiday on a Sunday pays its day to who rests on a weekday too; one on a weekday of rest gives a banked day of rest and no pay.
    - The premium of a banked overtime hour is read as that of art. 52, against a reference of the text to art. 53.

??? note "Controllo 2026-12-27: claude-opus-5-6"
    **Ambito:** Arts. 12, 22 (sickness of apprentices), 49, 58, 59, 61, 62, 69, 72, 73, 78, 79 and Allegato 7

    - The top-up of a sickness follows the indemnity of INPS: it stopped with the 180th day of an illness over two years and went on when INPS denied the days.
    - The file had no top-up of the maternity to the whole pay, no health fund and no element in its place, no cap of the fine, no union dues and no price of the meals and the lodging.
    - A transfer of residence pays the diaria for the family too, three fifths for a child. The bands of the notice, the hourly parental leave and the diaria of a mission keep their values.
    - Art. 79 (PDF pp. 83-84) names no national pension fund. Laborfonds takes these workers in Trentino-Alto Adige at the 1.05% of the clause.

??? note "Controllo 2026-12-27: claude-sonnet-5-6"
    **Ambito:** What another model compared with the texts on 27 December 2026, with our values in view as statements to be tried: the text in force of 24 January 2025, the CCNL 2017-2019 and the pages of the Laborfonds note that name UNEBA. The list is of the names of the statements, fixed before each reading. Entry written at 10:09.

    - No amount of the pay tables was contradicted.
    - CORRECTED on its reading: a holiday on a weekly rest day other than the Sunday was paid at once (59.34 at level 4S) while the clause banks a day of rest; the home care allowance left out who was hired on 14 February 2020; notes and census rows on level 7, the probation, the marriage leave, the 30% of the parental leave, the pension fund, the notice, the hours taken back, the plan of the hours. The corrected statements were read once more.
    - CHOICE, declared in the notes with their size: the 2.00 euro of the health fund from 2026 added to the 6.00 (14.00 a year); the home care allowance from the hires of 2020; the first three days of an illness INPS denies (160.22) and the illness in the probation; the longer notice in the indemnity (900.00) and its day as a 30th of the month; the ratei withheld from who resigns (214.28); level 4S among the levels 'dal 4 al 6'; the premium of a banked overtime hour; the nights of a Sunday and of a holiday; the pay of July for the fourteenth; the divisor of the hourly parental leave; the premiums and the on-call pay in the TFR; the recall to arms; the lodging at 23.00.
    - WRITTEN after the last reading, on its words, with no amount moved: the page of art. 23 in the CCNL 2017-2019, the parent who resigns, the whole TFR to Laborfonds, the eight days of the earlier text, the part time planned in shifts and the holidays of a plan on the year.
    - HELD INCOMPLETE and left so: the father on leave in the place of the mother has up to three months, or four (PDF p. 121), and the caller states the days; the ten workers of the assembly can be counted over several institutes of one body.
    - NOT ON THE PAGES it had: the CCNL 2010-2012, the rates of INPS and INAIL, hashes and addresses of the sources, and the 5% tax base of the increases.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q` | Senior Manager (Quadro) — executive / top-level manager (with function allowance) | € 2,057.15 | 2026-03-01 |
| `1` | Level 1 — director / facility manager | € 1,934.70 | 2026-03-01 |
| `2` | Level 2 — service manager / coordinator | € 1,824.49 | 2026-03-01 |
| `3S` | Level 3 Super — professional educator / qualified technician | € 1,689.78 | 2026-03-01 |
| `3` | Level 3 — specialist technical worker / educator | € 1,628.56 | 2026-03-01 |
| `4S` | Level 4 Super — social health care worker (OSS) | € 1,542.86 | 2026-03-01 |
| `4` | Level 4 — social care worker | € 1,493.89 | 2026-03-01 |
| `5S` | Level 5 Super — qualified care worker | € 1,469.42 | 2026-03-01 |
| `5` | Level 5 — basic care worker | € 1,432.66 | 2026-03-01 |
| `6S` | Level 6 Super — qualified auxiliary worker | € 1,395.94 | 2026-03-01 |
| `6` | Level 6 — generic auxiliary worker | € 1,359.20 | 2026-03-01 |

## Semplificazioni note

### Di questo contratto

Ogni voce è un limite noto del modello. Un limite aperto che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento di ogni risultato a cui si applica (`open_limitation`); il risultato elenca quelli che lo riguardano in `assurance.limitations`.

Nessuna semplificazione registrata.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.uneba.org/wp-content/uploads/2025/01/contratto-uneba-2025-testo-firmato.pdf | altro | 2025-01-24 | [↗](https://www.uneba.org/wp-content/uploads/2025/01/contratto-uneba-2025-testo-firmato.pdf) |
| https://olympus.uniurb.it/index.php?Itemid=139&catid=242&id=21943%3A2020uneba&option=com_content&view=article | altro | 2020-01-20 | [↗](https://olympus.uniurb.it/index.php?Itemid=139&catid=242&id=21943%3A2020uneba&option=com_content&view=article) |

??? note "Note di copertura"
    SALARY MODEL: conglobated (minimi retributivi mensili conglobati per Art. 43 CCNL Jan 2025). All base_salary values are the conglobated tabular minimums; contingenza and EDR are fully absorbed. Back-calculation: Oct 2024 level 4S = 1467.86 / 164 = 8.95 EUR/h; level 2 = 1735.81 / 164 = 10.58 EUR/h; level Q = 1957.15 / 164 = 11.93 EUR/h — consistent across all levels, confirming divisor 164 and conglobated model.
    
    TRANCHE DATES: three tranches — Oct 2024, Jul 2025, Mar 2026. Renewal signed 24 Jan 2025 (CCNL 2023-2025). Level 7 was suppressed on 1 February 2025 (art. 43, PDF p. 53) and its staff placed at level 6 (art. 37); not modelled.
    
    HOURLY DIVISOR: 164, derived from Art. 50 (38-hour week). Formula: 38 h/week × 52/12 = 164.67, rounded to 164 per contract usage.
    
    ADDITIONAL MONTHS: 14 (tredicesima + quattordicesima). Quattordicesima confirmed by Art. 46 CCNL 2025 (erogata in luglio). Applies to all levels.
    
    SENIORITY: every 36 months, at most ten increments, amounts of art. 48 (PDF p. 57). The seniority is suspended from 1 June 2020 to 31 December 2022 for who was hired by 14 February 2020, the day the CCNL 2017-2019 was signed; the later hires, of the TEP of its art. 80, are out of the suspension, and from 1 February 2025 their hire date counts (art. 80, p. 85).
    
    LEVEL Q — IND_FUN: fixed allowance EUR 100.00/month (Art. 43, 'indennità di funzioni pari a EUR 100,00 mensili lorde'). Paid over 14 mensilità, non-absorbable. Applied to all Q-level workers.
    
    APPRENTICESHIP OF THE OSS (art. 22, PDF p. 37; All. 4 profile 10, p. 107): 18 months, 85% for nine and 90% for nine, at level 4S and at level 4. Select it with Apprentice(track='oss'): the two levels are covered by the 24-month track of the other profiles too.
    
    APPRENTICESHIP (art. 22, text 2023-2025, PDF p. 32): two bands, 85% and 90% of the minimo conglobato of the destination level, split at half of the duration: 36 months for 2, 3S, 3 (18 + 18), 24 months for 4S and 4 (12 + 12), 18 months for 5S, 5, 6 and the OSS 4S (9 + 9). The earlier 90/95/100% in three bands was wrong.
    
    TEP REPEALED: the Trattamento Economico Progressivo of the CCNL 2017-2019 (20%, 45% and 70% of the quattordicesima, no ROL and then half of it, first increment counted from the 37th month) ended with the renewal: from 1 February 2025 all of it is whole (art. 80, PDF p. 85). No run of 2026 has it.
    
    ERMT (art. 43, PDF p. 54): 'È fatto salvo il trattamento già riconosciuto da ciascun ente o istituzione ai sensi delle disposizioni di cui all’art. 42 paragrafo 4 (elemento retributivo mensile territoriale ERMT) di cui al CCNL 2010-2012 nonché all’art. 43 del CCNL 2017-2019'. The amount is the one each ente already pays, not a national table: the caller states it as a territorial second-level element (EmployerProfile.second_level_elements, agreement 'territorial'), on the extra months and in the TFR by default.
    
    INPS: reuses 2026-terziario.json (TERZIARIO sector). No separate INPS circular rate published for UNEBA; rate is consistent with general terziario sector (same as Commercio and Cooperative Sociali).
    
    APPRENTICE SENIORITY (art. 22, PDF p. 36): the apprenticeship does not count for the increments of art. 48; none during it (seniority_increments.apprentice_amount 0.00). The months of an unpaid leave of art. 68 do not count for anyone: the caller states the months of service without them.
    
    GRADUALITY (art. 43 bis, PDF pp. 54-55): a company agreement signed with the unions may spread the increases after the first tranche, never past 31 December 2026. Without one the tables hold; a pay below them is not computed.
    
    TABLE B (art. 43, PDF p. 53): in the regions with a second-level agreement on the elemento di garanzia the increases are counted from the Tabella B of the CCNL 2017-2019 (level 4S 1397.86), the same table that held everywhere else from 1 January 2022: 1397.86 + 70.00 = 1467.86. The minimi of Tabella A 2024-2026 are therefore those of every region. Before the renewal a region with an agreement paid part of the same sum as an element of its own: the 5% tax is on 70.00, 120.00 and 145.00 at level 4S everywhere.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/uneba-uneba.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/uneba-uneba.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): [annual_conguaglio](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/uneba-uneba_annual_conguaglio.json), [employer_cost](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/uneba-uneba_employer_cost.json), [extra_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/uneba-uneba_extra_month.json), [ordinary_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/uneba-uneba_ordinary_month.json), [partial_month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/uneba-uneba_partial_month.json), [termination](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/uneba-uneba_termination.json), [variable](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/validation_packet/uneba-uneba_variable.json).
- Casi di riferimento: [4S_2026_generated](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/reference_case/uneba-uneba_4S_2026_generated.json).
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/uneba-uneba.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/uneba-uneba.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/uneba-uneba/example.py"
```
