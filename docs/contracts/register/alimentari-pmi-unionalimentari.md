# Registro tecnico: CCNL Dipendenti Piccola e Media Industria Alimentare (Unionalimentari-Confapi)

| | |
|---|---|
| **Codice CNEL** | `E018` |
| **Settore** | Alimentare |
| **Famiglia** | `alimentare` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-05-28 |
| **Lavoratori** | 31.744 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 6 su 133 |

[← Scheda del contratto](../alimentari-pmi-unionalimentari.md)

??? note "Firmatari"
    - UNIONALIMENTARI-CONFAPI
    - FAI-CISL
    - FLAI-CGIL
    - UILA-UIL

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
| **Provenienza delle regole** | 274 verified / 42 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-05-28 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2028-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-sonnet-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 48 - Tredicesima mensilità (p. 127): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell’anno, il lavoratore ha diritto a tanti dodicesimi della gratifica natalizia quanti sono i mesi di anzianità di servizio presso l’azienda. La frazione di mese superiore ai 15 giorni viene considerata a questi effetti mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Art. 47 of the verbale of 28 May 2025 (p. 26, page image): the minimi from 1 April 2027 and 1 January 2028.

    - Two tranches of 70 EUR at parametro 137, reparametrised per level; the 2025 and 2026 columns equal the file.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 54 values found verbatim on the cited pages and marked verified; 18 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Art. 36 sickness rules of the CCNL 2024-2028 (alimentare): proposal by one session, field-by-field check of the text by a second independent session.

    - Comporto as a sum over the 17 months (up to 5 years of seniority, 180 days) or 24 months (over 5 years, 365 days) before the day, 'anche in caso di diverse malattie': modelled as cumulation; 180 days at full net pay, then 50%.
    - The second session confirmed 15 fields; the window_years fallback and the band boundaries are schema conventions, not contractual windows.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 47 table of the consolidated text signed on 18 March 2026 (PDF p. 144), read on the page image, against the file and the verbale of 28 May 2025 (p. 26).

    - 21 minimi of 2026-2028 differed by one or two cents from the later signed text and were corrected.
    - Both signed documents set four tranches of EUR 70: the 2027 and 2028 tranches are confirmed.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Panificazione industriale pay of the text signed on 18 March 2026 (PDF p. 145, 147-148, 153-154, 160), read on the page images, against the research of a separate model session on the CCNL 2021.

    - Added the seven panificazione industriale levels with paga base, contingenza, premio di produzione, premio per obiettivi and scatti.
    - The contingenza of the sector (art. 47 bis) is new in the 2026 text; the CCNL 2021 had none for these levels.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 29 tables of the text signed on 18 March 2026 (PDF p. 109-119), read on the page images, against the Federalimentare art. 31 bands.

    - The file had unverified overtime rates of 40%, 45% and 50% for everyone; the signed tables pay 45% for weekday overtime in every sub-sector and differ by sub-sector and category.
    - The sub-sector tables equal those of Federalimentare art. 31; the first also covers the prodotti da forno; the panificazione has its own table.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256.

    - Applied: work_rules.parental_hourly.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Arts. 48-49 (PDF p. 146) and the note of the panificazione table of art. 29 (PDF p. 119), read from the OCR of the pages of the cited file.

    - Sourced: 14 monthly pays.
    - Applied: the cumulation of the panificazione premiums marked *, each further one up to 55 points.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed.

    - Six panificazione transformations called the cumulation of the premiums marked * unmodelled (limitation bakery_premium_cumulation, removed on 2026-11-16); they now name the combined bands that apply it.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** Art. 58 of the signed CCNL of 18 March 2026: notice of quadri, impiegati, intermedi and operai.

    - The notice was not modelled.
    - The coefficient 1.2 of a five-day week divides the days: the text keeps the hours fixed ('fermi restando i valori orari'), so 6 days of 40 hours are 5 days of 8 hours; the research report multiplied them.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 36, points 1) and 2): text of 2020-2024 (PDF pp. 111-112) and page images 126-128 of the text of 2024-2028: the seniority of the 365 days.

    - Corrected: 'fino a 5 anni compiuti' and 'oltre 5 anni': 61 to 60 months. The provenance already named 60; the band said 61.
    - The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 58 (PDF p. 159), art. 14 disciplina generale letters d and e (p. 62) and art. 7 (p. 33) of the CCNL of 18 March 2026, page images.

    - Art. 58 opens the notice to the fixed-term worker who resigns and holds it to the days left to the term.
    - Art. 14 letter e sets 15 days at the end of the training: the run took the days of the level.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Elemento di garanzia retributiva (PDF p. 153) and premio per obiettivi of the panificazione industriale (p. 154) of the text signed on 18 March 2026, page images: which institutes count them.

    - Both were in the notice indemnity, in the pay of the leave left and in the daily quota of an absence or a sickness: the text makes them 'comprensivi dell'incidenza su tutti gli istituti contrattuali e di legge, compreso il T.F.R., in quanto le Parti ne hanno già tenuto conto nella quantificazione degli stessi'. They are now out of all of them, as the EDR 2024 of Autoferrotranvieri.
    - The daily quota of a holiday on a Sunday held them too: now left out.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The holidays paid on a Sunday: Art. 31 and the verbale of 18 March 2026, PDF pp. 1 and 119-120 (page images).

    - Art. 31 lists 'S. Francesco d’Assisi patrono d’Italia (4 ottobre)' at letter b) n. 6 by the verbale of 18 March 2026 and the Santo Patrono at letter c), and pays a 26th for the festività 'di cui ai precedenti punti a), b) e c)' on a Sunday: both were missing.
    - The rule cited the text of 2013; it now cites the signed text of 2026. The exclusion of the EGR and of the premio per obiettivi was not read again.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The clauses of the EGR (p. 153) and of the premio per obiettivi (p. 154), from the quotes stored in the file. Whether each is owed in a month wholly without pay.

    - EGR: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 18.25 to 41.97 by level. The document is a scan: its clause on unpaid leave was not looked for.
    - PREMIO_OBIETTIVI_PANIFICAZIONE: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 12.64 to 25.27 by level. The document is a scan: its clause on unpaid leave was not looked for.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The top-up of the compulsory maternity leave: Art. 12 - Tutela della maternità e paternità, PDF p. 55 (page image).

    - The file had no maternity rule: the run paid the INPS indemnity alone, with the notice that the treatment of the CCNL was not modelled.

??? note "Controllo 2026-12-31: claude-sonnet-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid absence, read on the page text of the signed agreement with the rule of the file beside it.

    - PDF page 142: Art. 45 b. 5-day 40h day = 8/173 = 92.49 on 2,000; 6-day 6h40 = 77.07. by_hourly takes the hours stated by the caller.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `P1` | Panificazione industriale 1° livello: preposti ai servizi commerciale, amministrativo, tecnico e chimico con discrezionalità di poteri | € 2,047.17 | 2028-01-01 |
| `P2` | Panificazione industriale 2° livello: funzioni di concetto con compiti di controllo e di coordinamento | € 1,886.71 | 2028-01-01 |
| `P3A` | Panificazione industriale 3A livello: guidano, controllano, coordinano squadre di altri lavoratori | € 1,737.12 | 2028-01-01 |
| `P3B` | Panificazione industriale 3B livello: impastatore, infornatore con responsabilità diretta, conduttore di forni | € 1,616.40 | 2028-01-01 |
| `P4` | Panificazione industriale 4° livello: attività tecniche qualificate nella produzione, confezione, distribuzione | € 1,364.56 | 2028-01-01 |
| `P5` | Panificazione industriale 5° livello: attività semplici o di esclusivo ausilio | € 1,216.31 | 2028-01-01 |
| `P6` | Panificazione industriale 6° livello: lavori di semplice manovalanza | € 1,024.10 | 2028-01-01 |
| `Q` | Quadri (executive staff) | € 3,105.90 | 2028-01-01 |
| `1` | 1st level — senior specialists and team leaders | € 3,005.90 | 2028-01-01 |
| `2` | 2nd level — skilled specialists | € 2,613.80 | 2028-01-01 |
| `3` | 3rd level — intermediate skilled workers | € 2,156.43 | 2028-01-01 |
| `4` | 4th level — qualified workers | € 1,895.05 | 2028-01-01 |
| `5` | 5th level — semi-skilled workers | € 1,698.98 | 2028-01-01 |
| `6` | 6th level — standard production workers | € 1,568.26 | 2028-01-01 |
| `7` | 7th level — basic production workers | € 1,437.59 | 2028-01-01 |
| `8` | 8th level — entry-level workers, simple repetitive tasks | € 1,306.90 | 2028-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.unionalimentari.com/ | tabella_retributiva | 2025-05-28 | [↗](https://www.unionalimentari.com/) |
| https://www.lavorofacile.it/ | altro | 2021-04-01 | [↗](https://www.lavorofacile.it/) |
| CCNL Alimentari PMI Unionalimentari Confapi, verbale di accordo di rinnovo 28 maggio 2025 (con rettifica 6 giugno 2025) | associazione | 2025-05-28 | [↗](https://www.uila.eu/web/wp-content/uploads/2022/04/CCNL-Unionalimentari-Confapi-Verbale-di-rettifica-28-06-25.pdf) |
| CCNL piccola e media industria alimentare Unionalimentari-Confapi 2024-2028, testo firmato Roma 18 marzo 2026 (scansione, copia UILA) | associazione | 2026-03-18 | [↗](https://www.uila.eu/web/wp-content/uploads/2022/04/CCNL-piccola-e-media-industria-alimentare-28-05-2025q.pdf) |

??? note "Note di copertura"
    Salary model: split. base_salary = paga base (changes each tranche); fixed_allowances = contingenza (per-level, frozen since 1993 Protocol) + EDR 10.33 (all levels, per Protocol 31/07/1992 Art. 1.1).
    
    Hourly divisor 173 confirmed from primary source: Art. 4.3 CCNL text (lavorofacile.it). Cross-check: level 8 Jan 2026 total = 1204.73 + 514.74 + 10.33 = 1729.80; 1729.80 / 173 = 10.00 EUR/h exactly. Art. 4.4 sets the normal workweek at 39h; computing 39 x 52 / 12 = 169h/month, not 173. The CCNL resolves this by stating the coefficient explicitly in Art. 4.3 — the arithmetic cross-check confirms 173 is the operative value.
    
    Additional months: 14 confirmed from Art. 4.1 CCNL text (mensilita: 14). Art. 5.3 = tredicesima, Art. 5.4 = quattordicesima.
    
    Seniority: 5 biennali per Art. 5.5 CCNL text (settore alimentare). Fixed EUR amounts from 2021 CCNL; 2025 Unionalimentari circular (28/05/2025) makes no mention of changes to scatti amounts.
    
    Salary tranches: 01/06/2025, 01/01/2026, 01/04/2027 and 01/01/2028, EUR 70 each at parametro 137 (art. 47 of the verbale of 28 May 2025 and of the consolidated text signed on 18 March 2026).
    
    SIMPLIFICATION: Art. 14 industrial bakery has the printed 36-, 34- and 28-month pay tracks. Name the signed track and state the actual training end if shortened; P5 uses the bakery wage floor P6 when a second lower level does not exist. Outside bakery, Art. 14 sends professional apprenticeship pay to the 22 December 2016 interconfederal agreement, which is not established by the available text.
    
    Headcount: ~34,646 workers (CNEL archive, E018).
    
    PANIFICAZIONE INDUSTRIALE (text signed 18 March 2026): levels P1, P2, P3A, P3B, P4, P5, P6 (1°, 2°, 3A, 3B, 4°, 5°, 6°) only for an employer of the sub-sector panificazione_industriale, on a ladder of their own: paga base (4 tranches of EUR 70 at 3B), contingenza of art. 47 bis, premio di produzione nazionale (14 months, out of the TFR by the exhaustive list of art. 59), premio per obiettivi of the sector in place of art. 53 (12 months) and five biennial scatti frozen at the 1997 amounts. No EDR: the signed text names none for the sector.
    
    TRANCHES 2027-2028 (art. 47): 70.00 EUR at parametro 137 from 1 April 2027 and again from 1 January 2028, as in the verbale signed 28 May 2025 (p. 26) and the consolidated text signed 18 March 2026 (PDF p. 144). The association circular's prose giving 32 EUR for the third tranche is wrong. Where the two signed tables differ by a cent the later text is used: it adds each increment to the previous minimo exactly (e.g. 3rd level 1,987.81 from 1 January 2026, 1,987.80 in the verbale).
    
    OVERTIME AND PREMIUMS (art. 29, text signed 18 March 2026, PDF p. 109-119): the tables by EmployerProfile.subsector (carni, dolciari, alimenti_zootecnici, lattiero_caseari, prodotti_da_forno, vini_liquori, bevande_gassate, acque_minerali, distillatori, birra_malto, conserve_vegetali, alimentari_varie, risiera, molitoria_pastificazione, conserve_ittiche, avicoli, panificazione_industriale), by category (the operai column; the impiegati column for impiegati and quadri), equal to the Federalimentare art. 31 tables. The intermedi column and the rows of overtime of shift workers and festive night overtime beyond 8 hours are not modelled: the caller states those rates. The 90% Sunday of the bread staff takes the role 'addetto_pane'.
    
    BAKERY PREMIUM CUMULATION (art. 29, PANIFICAZIONE, PDF p. 119): the premiums marked * are 'Cumulabile con le altre maggiorazioni in misura non superiore al 55%'. Read as each further premium adding at most 55 points (maintainer, 2026-11-16): night or holiday overtime 45% + 55% = 100%, night holiday overtime 155%, ordinary night holiday work 65% + 55% = 120%. The ** bread Sunday 90% cumulates with nothing. Night is 21.00-4.00 in this table: the caller states the night hours by it.
    
    TERMINATION NOTICE (art. 58 of the CCNL of 18 March 2026): quadri, impiegati and intermedi (role intermedio, levels 3 and 4) in calendar months by level group and service (4 and 10 years), operai 6, 9 or 12 working days of a six-day week (5, 7.5, 10 on five days, the hours unchanged), dismissal and resignation alike, from the day after the act. A fixed-term worker who resigns owes the same notice, never past the term; 15 days at the end of an apprenticeship (p. 62).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/alimentari-pmi-unionalimentari.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/alimentari-pmi-unionalimentari.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/alimentari-pmi-unionalimentari.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/alimentari-pmi-unionalimentari.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/alimentari-pmi-unionalimentari/example.py"
```
