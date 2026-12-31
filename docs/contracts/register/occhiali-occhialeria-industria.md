# Registro tecnico: CCNL Occhiali e Occhialeria — Industria (ANFAO)

| | |
|---|---|
| **Codice CNEL** | `D271` |
| **Settore** | industria occhialeria e ottica |
| **Famiglia** | `tessile-moda` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2026-01-30 |
| **Lavoratori** | 20.640 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 9 su 61 |

[← Scheda del contratto](../occhiali-occhialeria-industria.md)

??? note "Firmatari"
    - ANFAO
    - Filctem-CGIL
    - Femca-CISL
    - UilTEC-UIL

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
| **Provenienza delle regole** | 97 verified / 7 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-01-30 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2028-11-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The Elemento Retributivo Nazionale (conglobated minimo, TEM) of the ten levels against the signed ipotesi of the 2023-2025 renewal (28 April 2023, ERN table for 1.05.2023, 1.03.2024, 1.02.2025) and of the 2026-2028 renewal (30 January 2026, ERN table for March 2026 to November 2028), both published by FILCTEM-CGIL, a signatory.

    - The two FILCTEM-CGIL scans (signed by ANFAO, Filctem, Femca, Uiltec) print the ERN per level for every tranche of the file: 2023 ipotesi PDF p. 22, 2026 ipotesi PDF p. 30 (All. 1). Both are image-only scans read on the page images (tesseract garbles the 2026 table). Level codes map one to one (Q, 6, 5S, 5, 4S, 4, 3S, 3, 2, 1); the 2023 table labels them by area and step professionale (e.g. '4° S Qualificata Consolidato').
    - The ERN is the conglobated tabular minimum and matches the file's base_salary meaning; the Q indennita di funzione is not in the ERN (Q ERN is only a few euro above level 6), consistent with the file's separate allowance.
    - Level 1 MAG.2027: the 2026 table prints 1.661,71, a transposition of 1.661,17 (1.622,04 + 39,13; 1.661,17 + 35,21 = 1.696,38 printed for MAG.28). The file's 1661.17 is kept as a derived value.
    - Level 4S 1.03.2024 and 1.02.2025: the 2023 table prints 2.014,69 and 2.074,05, but its own increments give 2.016,18 and 2.075,54, and the 2026 table (2.126,94 - 51,40) implies 2.075,54. The definitive text of 4 December 2023 reportedly corrected some minimi but is not published by a signatory; both periods are left unbacked.
    - One-cent residuals between the two signed tables remain for levels 6 and 5S (2025 ERN 2.448,66 and 2.323,28 vs 2.448,67 and 2.323,29 implied by the 2026 ERN minus the first 2026 tranche); each period is backed by the table that prints it.
    - Consistency check (base + printed increment) on both tables: 2023 table off by -0,01 for level 6 at 1.03.2024 (2.319,66 + 58,98 = 2.378,64 vs 2.378,63 printed) and by -1,49 for 4S; 2026 table consistent except the level 1 MAG.2027 transposition. Rule applied: a printed value stays a verified row unless a later signed table contradicts it by more than rounding (4S, unbacked); one-cent residuals are kept as printed and reported here.
    - The ruleset names a FILCTEM-CGIL document, a signatory: source_type contracting_party.
    - Corrected to the printed table: Q 2026-10-01: 2546.53 -> 2546.54; Q 2027-05-01: 2604.87 -> 2604.88; Q 2028-05-01: 2657.38 -> 2657.39; Q 2028-11-01: 2680.72 -> 2680.73; 6 2026-10-01: 2539.80 -> 2539.79; 6 2027-05-01: 2596.76 -> 2596.74; 6 2028-05-01: 2648.02 -> 2647.99; 6 2028-11-01: 2670.80 -> 2670.77; 5S 2027-05-01: 2467.76 -> 2467.75; 5S 2028-05-01: 2517.77 -> 2517.76; 5S 2028-11-01: 2540.00 -> 2539.99; 4S 2026-10-01: 2158.67 -> 2157.78; 4S 2027-05-01: 2211.56 -> 2209.18; 4S 2028-05-01: 2259.16 -> 2255.44; 4S 2028-11-01: 2280.32 -> 2276.00; 3S 2028-11-01: 2125.83 -> 2125.84; 2 2028-05-01: 1948.54 -> 1948.53; 2 2028-11-01: 1966.32 -> 1966.31; 1 2028-05-01: 1696.39 -> 1696.38; 1 2028-11-01: 1712.04 -> 1712.03.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Art. 24 apprenticeship of the CCNL of 10 June 2021 (pp. 39-40); the renewal of 30 January 2026 searched for an amendment.

    - The apprentices are under-classified (two levels, one, then the destination), not paid 100%: the 2026 percentages abrogated are those of the PPVA premium per step.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - level_1_entry_rate: The 2021 classification clause (also present in the 2023 definitive-text scan) assigns the single 1°/Operativa-Base classification for six months to first hires without sector experience, and also assigns it to non-production cleaning/manual workers; it does not create an 'L1 ing
    - apprenticeship_full_pay: Art. 24 specifies classification AND corresponding economic treatment: destination 3 through Q: 36 months in 10/10/16 periods at two levels below, one below, then destination; destination 2: 24 months in 6/6/12 periods, at level 1 for the first six months and level 2 from the sta

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of art. 52 (13 months, 18 for serious illnesses, within 30 months).

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256.

    - Sourced: parameters.accrual_rule.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:sunday], bands[3:rest_day], bands[4:night_holiday], bands[5:night_holiday_compensatory_rest], bands[6:day_shift], bands[7:night_shift].

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Arts. 35, 38 and 96 of the testo definitivo of 10 June 2021 (CNEL 152279, text layer) by sha256; the renewal of 28 April 2023 does not amend them.

    - Replaced the unsourced overtime rates (night 50%, night holiday 65%) with art. 35 (45%, 70%) and added Saturday 35%; a Sunday with the rest on another day is not holiday work; added the impiegati trasferta and the holidays on a Sunday.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The termination notice of arts. 82, 89 and 99, from a proposal by gpt-6-sol on the 2023 definitive text and the 2026 renewal.

    - The three tables and the starts match the page images of PDF pp. 94, 98-99 and 103; the 2026 renewal only refers to them for fixed-term contracts.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Artt. 24, 52, 77, 84 and 93 of the definitive text of 10 June 2021 (CNEL 152279, PDF pp. 40, 70, 89, 93, 97), the same in the text of 2023, and art. 52 of the renewal of 28 April 2023 (p. 16): sick pay and comporto.

    - The bundle paid every worker in full for 180 days: the operai and apprentice carenza is 50%, days 4-180 the whole net pay, then 70% to the comporto (artt. 24 and 77).
    - Impiegati: the whole pay for six months, then 70% (art. 93).
    - The single illness reaches the comporto of 13 months, 18 for a serious one.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Previmoda: art. 47 of the renewal of 30 January 2026 (p. 18, page image) and of the 2021 text (PDF pp. 64-66), with the enrolment fee of the fund's nota informativa in force from 1 July 2026 (p. 8).

    - The fund was not modelled: employer 2.24% insurance included, worker 1.70% of the ERN, and the one-off fee of 2.58 EUR of the worker.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** 4 October in the list of the holidays, text signed on 12 October 2026, PDF p. 61.

    - 4 October searched on 23 December 2026: the text signed on 12 October 2026 (PDF p. 61, sha256 96ac5bb6...) has a closed list of holidays without it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The tables of 2024 and February 2025 are tranches of the CCNL of 2023: no 5% tax before March 2026.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - Art. 44: the hour is the month divided by 173, but for the operai art. 75 divides the actual pay by the hours of the month and takes off the hours not worked. For the others charging the hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q` | Quadro — Lavoratori con responsabilita di direzione e coordinamento (Art. 2095 c.c.) | € 2,680.73 | 2028-11-01 |
| `6` | Livello 6 — Lavoratori con autonomia decisionale e competenze trasversali elevate | € 2,670.77 | 2028-11-01 |
| `5S` | Livello 5 Super — Lavoratori con funzioni tecniche o di supervisione avanzata | € 2,539.99 | 2028-11-01 |
| `5` | Livello 5 — Lavoratori con funzioni di controllo o alta specializzazione | € 2,453.48 | 2028-11-01 |
| `4S` | Livello 4 Super — Lavoratori con elevata specializzazione o coordinamento | € 2,276.00 | 2028-11-01 |
| `4` | Livello 4 — Lavoratori polivalenti o con responsabilita tecnica | € 2,187.96 | 2028-11-01 |
| `3S` | Livello 3 Super — Lavoratori specializzati di livello superiore | € 2,125.84 | 2028-11-01 |
| `3` | Livello 3 — Lavoratori specializzati con autonomia operativa | € 2,082.62 | 2028-11-01 |
| `2` | Livello 2 — Lavoratori qualificati con conoscenze specifiche | € 1,966.31 | 2028-11-01 |
| `1` | Livello 1 — Lavoratori addetti a mansioni semplici e ripetitive | € 1,712.03 | 2028-11-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://italpaghe.ilccnl.it/ccnl/occhiali---industria/occhiali---industria/tabelleretributive | altro | 2023-12-04 | [↗](https://italpaghe.ilccnl.it/ccnl/occhiali---industria/occhiali---industria/tabelleretributive) |
| https://www.cisl.it/ccnl-occhiali-sindacati-sottoscritta-ipotesi-accordo-per-rinnovo-contratto-204e-laumento-del-complessivo-triennio-2026-2028/ | altro | 2026-01-30 | [↗](https://www.cisl.it/ccnl-occhiali-sindacati-sottoscritta-ipotesi-accordo-per-rinnovo-contratto-204e-laumento-del-complessivo-triennio-2026-2028/) |

??? note "Note di copertura"
    CCNL signed 04/12/2023 valid 01/01/2023-31/12/2025; renewed 30/01/2026 valid 01/01/2026-31/12/2028 (ANFAO+Filctem-CGIL+Femca-CISL+UilTEC-UIL).
    
    CONGLOBATED (since 01/01/2009): contingenza and EDR are inglobated into the tabular minimum. Single base_salary column per level; no separate contingenza allowance.
    
    Level Q (Quadro): indennita di funzione +82.63 EUR/month on top of the tabular minimum (all tranches). Modelled as INDENNITA_FUNZIONE fixed allowance, months_per_year=13.
    
    SENIORITY: 5 biennali (24-month) scatti. Per-level amounts (EUR): 1=6.84, 2=7.36, 3=3S=7.80, 4=4S=8.26, 5=5S=9.76, 6=Q=11.65.
    
    TRANCHES 01/10/2026 through 01/11/2028: L4 reference increments confirmed from primary source (CISL communique CCNL occhialeria 30/01/2026: +30, +50, +45, +20 EUR at L4). All-level amounts derived via the parametric ratio matrix from confirmed 01/03/2026 per-level deltas. The CCNL occhialeria uses a declared parametric system; parametric derivation is contractually consistent.
    
    APPRENTICE SENIORITY (Art. 24, p. 40 of the CCNL testo definitivo 2023, CNEL deposit 176781, https://azstcnesa0002prodwe001.blob.core.windows.net/archivio-contratti/archivio%2F2023%2Fe5a59528-7634-4026-b087-0c21d247f1c7%2F20175.pdf, sha256 f32ae476b175e22d8b918c7f3e07f5472d91852505dc29e3ab022547f3b139c1, read on the OCR of the scan and on the 2021 text, same page): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità aziendale, anche ai fini degli aumenti periodici di anzianità; tali aumenti saranno corrisposti nelle misure previste dal livello/area-step di appartenenza': seniority_increments.apprentice_level_amount.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 52, rinnovo 28 aprile 2023, PDF p. 16 (scanned), https://www.filctemcgil.it/images/download/CONTRATTI/occhiali/230428_OCCHIALI_RINNOVO%20CCNL%202023%202025.pdf, sha256 dc5d33a21e61b0801df70a2d22363a842fcf5dc7264634daf1ae5cce1e67749c): 'L'obbligo di conservazione del posto per l'azienda cesserà comunque ove nell'arco di 30 mesi si superino i predetti limiti di 13 e 18 mesi, anche con più malattie, con esclusione, per entrambi i limiti, dei periodi di ricovero ospedaliero e di ricovero in day hospital'. Modelled as sickness_rules.comporto_windows: 395 days (13 months x 365/12), 548 for a serious illness, within 30 months, hospital stays left out; the 2-month extension for oncological therapies is not modelled.
    
    TERMINATION NOTICE (arts. 82, 89, 99 of the 2023 text, unchanged in 2026): operai 12 or 18 calendar days (4S, 4) from any day; intermedi (role intermedio) 5: 1, 1.5, 2 months, 4S and 4: 0.5, 1, 1.5, resignation at half; impiegati Quadro and 6 2, 3, 4 months, 5S and 5 1.5, 2, 2.5, the others 1, 1.5, 2, the same for resignation; up to 5, 10, over 10 years; intermedi and impiegati from the next 16th or 1st.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/occhiali-occhialeria-industria.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/occhiali-occhialeria-industria.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/occhiali-occhialeria-industria.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/occhiali-occhialeria-industria.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/occhiali-occhialeria-industria/example.py"
```
