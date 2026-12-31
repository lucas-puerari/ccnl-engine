# Registro tecnico: CCNL Agenzie Marittime Raccomandatarie, Agenzie Aeree e Mediatori Marittimi

| | |
|---|---|
| **Codice CNEL** | `I481` |
| **Settore** | Agenzie marittime e aeree |
| **Famiglia** | `trasporti-logistica` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2024-09-13 |
| **Lavoratori** | 5.018 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 8 su 90 |

[← Scheda del contratto](../agenzie-marittime-i481.md)

??? note "Firmatari"
    - FEDERAGENTI
    - FILT-CGIL
    - FIT-CISL
    - UILTRASPORTI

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

Semplificazioni documentate: 2. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 13 verified / 32 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-09-13 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-09-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 24 - Tredicesima mensilita' o gratifica natalizia (p. 27): "Le frazioni di mese non superiori o eguali ai 15 giorni non saranno calcolate, mentre saranno considerate come mese intero se superiori ai 15 giorni.". Match: more_than 15.

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Apprentice seniority: artt. 8, 20 and 23 of the CCNL 2021-2023.

    - Art. 8: 'Il contratto di apprendistato professionalizzante è un contratto di lavoro a tempo indeterminato' with periods of lower classification; art. 20 puts 'eventuali scatti di anzianità maturati ai sensi dell'art. 23' in the retribuzione globale; art. 23 owes an increment each biennio of service: the increments of the level the apprentice is paid at.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 1 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto and sick pay against a second research of a separate model session; quotes checked on the source.

    - Replaced 270 days of one episode with art. 32: 4 months in full and 5 or 8 at half pay, comporto 9 or 12 months, summed over 18 months.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, easter, easter_monday, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, patron; divisor 22

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[1:night_shift], bands[3:sunday], bands[4:night_holiday_compensatory_rest], bands[5:holiday].
    - Left out: bands[0:night]: work/role/rate not applicable (guardiano); bands[2:night]: more night bands the engine cannot tell apart; travel: kind bands applied by hand; none.day_shift: skipped.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The trasferta clause of the research proposal, its quote found in the cited file by sha256.

    - Applied the trasferta rule.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Ordinary night work and the function allowance on the quattordicesima.

    - Art. 18 (PDF p. 23): night work 22-6 not on shifts 25%, by the guardiano 15%, within the normal schedule: night bands with hours not paid apart.
    - Arts. 5, 20, 25: the text does not settle whether the function allowance is in the quattordicesima; two readings of 13 November 2026 disagreed. Declared an unsourced residual.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The residual function_allowance_on_fourteenth, settled by the maintainer decision of 2026-12-05.

    - The indennità di funzione enters the quattordicesima as one of the 'eventuali altri aumenti comunque denominati' of the retribuzione globale of art. 20 (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 40-41 notice, CCNL Agenzie marittime 2021-2023, PDF pp. 39-40.

    - Impiegati by level and service with a pre-April-2004 row over ten years; non-clerical staff six working days from Monday; resignation half of the notice; indemnity out of the TFR.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Holidays on a Sunday, Saturday or another holiday, art. 17.

    - The rule was derived from another copy; checked on the signed text: 1/22 on a Sunday, a Saturday or another holiday, nothing on the compensatory rest day. 4 October, a national holiday from 2026, was missing although art. 17 takes in every variation set by the authority.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 42 bis of the CCNL of 30 July 2021 (p. 42) and the renewal of 13 September 2024 (p. 11), the Cassa Mutua contribution.

    - The bundle had no Cassa Mutua: 21 euro a month from 2014 and 26 from October 2024, with the 10% solidarity contribution. The 2024 welfare (60 a year, 150 in January 2025 and 2026) is paid on a welfare platform or as ticket compliments: not a pay item.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The overtime bands: art. 19 (p. 24, page image) of the CCNL 2021-2023, and the renewal of 13 September 2024 (read by OCR).

    - The four bands cited a secondary site: art. 19 confirms 25%, 50%, 65% and 75%. The renewal of 2024 does not name the article.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The months the quattordicesima accrues over, Art. 25 - Quattordicesima mensilità, p. 27 (text layer).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** Blind reading of the clause by a separate model on the text layer of p. 27 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the clause names the twelve months, 1 July to 30 June.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 20: the daily pay is the monthly pay divided by 22, the hourly pay by 168.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `7` | Livello 7 (Quadro) | € 2,481.46 | 2026-09-01 |
| `6` | Livello 6 | € 2,370.23 | 2026-09-01 |
| `5` | Livello 5 | € 2,305.38 | 2026-09-01 |
| `4` | Livello 4 | € 2,177.70 | 2026-09-01 |
| `3` | Livello 3 | € 1,921.32 | 2026-09-01 |
| `2` | Livello 2 | € 1,841.02 | 2026-09-01 |
| `1` | Livello 1 (operaio comune) | € 1,601.09 | 2026-09-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "agenzie-marittime-i481/level_1_seniority_zero · seniority · effetto sugli importi: unknown · chiuso con una fonte"
    LEVEL 1 SENIORITY (Art. 23, p. 26; Art. 4, p. 11 of the 2021 text): the seniority table has no row for level 1, the 'primo livello di ingresso' of new hires, whose 'passaggio alla qualifica di appartenenza dovrà avvenire non oltre 12 mesi dalla data di assunzione': no worker stays at level 1 for the biennio of an increment. The 0.00 stands.

    **Ambito registrato:** si applica `seniority`; livello: 1.

    **Nota di chiusura:** Resolved: level 1 is an entry level left within 12 months (art. 4), short of the biennio of art. 23; read on 2026-11-06.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: 2021-2023 previgente salary values not modeled (not publicly available). Modeling starts from the 2024 renewal first tranche (01/09/2024).

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.filtcgil.it/images/Contratti/Mobilit%C3%A0/ccnl-agenziemarittime21-23.pdf | altro | 2021-07-30 | [↗](https://www.filtcgil.it/images/Contratti/Mobilit%C3%A0/ccnl-agenziemarittime21-23.pdf) |
| https://www.zhrexpert.it/ccnl/i481-agenzie-marittime.html | altro | 2024-09-13 | [↗](https://www.zhrexpert.it/ccnl/i481-agenzie-marittime.html) |

??? note "Note di copertura"
    Salary model: conglobated (Art. 21: 'paga base, contingenza ed EDR'). Source: 2021 CCNL primary text (FILT-CGIL PDF, signed 30/07/2021).
    
    Hourly divisor 168 confirmed from Art. 20 primary source: 'La paga oraria si ottiene dividendo la retribuzione mensile per 168'. Cross-check: L4 Sep-2026 = 2177.70 / 168 = 12.96 EUR/h (matches lavoro-economia.it hourly rate).
    
    Additional months: 14. Art. 24 (tredicesima) and Art. 25 (quattordicesima) of the 2021 CCNL primary source.
    
    Seniority: 8 biennali (Art. 23, 2021 CCNL primary source). Amounts from Art. 23 table dated 01/04/2004: L7=33.00, L6=32.50, L5=32.00, L4=28.75, L3=27.75, L2=26.50. Level 1 not listed in Art. 23 table: modeled as 0.00.
    
    Apprenticeship: under-classification, Art. 8 of 2021 CCNL (D.Lgs. 81/2015). Destination levels 3-6 only. Three tracks: dest=3 (24 months), dest=4-5 (30 months), dest=6 (36 months). Source: Art. 8, 2021 CCNL primary text.
    
    Indennita' per i Quadri (level 7): 51.65 EUR/month. Source: Art. 5 of the 2021 CCNL primary text (FILT-CGIL PDF): 'A far data dal 1 gennaio 1992, tale indennita' viene elevata a Euro 51,65 lorde mensili.' Modeled as fixed_allowance FUNZIONE, level 7 only.
    
    Salary table (4 tranches): 01/09/2024, 01/09/2025, 01/01/2026, 01/09/2026 from 2024 renewal (signed 13/09/2024). Source: zhrexpert.it (proxy); all cells confirmed consistent with primary-source cross-checks (L4 Sep-2026: 2177.70 / 168 = 12.96 matches hourly rate). Best-attested cell: L4 at 01/01/2026 = 2137.70 (two independent proxy sources agree exactly).
    
    Headcount: approx. 5,000 workers (small sector, CNEL archive I481). Employers: FEDERAGENTI members (maritime agencies, shipping agents, air agencies).
    
    Indennita' per i Quadri amount 51.65 EUR confirmed from Art. 5, 2021 CCNL primary text. Amount unchanged since 01/01/1992 per contract text.
    
    SICKNESS (Art. 32 A), CCNL 2021-2023, PDF p. 32, https://www.fitcisl.org/wp-content/uploads/2023/07/2021_2023_CCNL-Agenzie-marittime.pdf, sha256 19003c8b34277a77700ae77879ef4a3a4540021d78fec6aba568243d722ac32d): 'conservazione del posto di lavoro per mesi nove e corresponsione dell'intera retribuzione globale mensile per quattro mesi e della metà di essa per altri cinque mesi' (twelve, four and eight above seven years); 'L'arco temporale da assumere per il calcolo coincide con i 18 mesi consecutivi immediatamente precedenti qualsiasi momento considerato'. Modelled as sickness_rules.cumulation with an 18-month window; the illnesses the article leaves out of the count (Tbc, tumori, sclerosi multipla, Parkinson, Alzheimer) are counted.
    
    FUNCTION ALLOWANCE ON THE QUATTORDICESIMA: art. 5 (PDF p. 12) pays the quadri an indennità di funzione of 51,65 a month and names no number of payments; art. 25 pays the quattordicesima on the retribuzione globale of art. 20, whose list (paga conglobata, scatti, 'eventuali altri aumenti comunque denominati', mensa, integrative allowances) neither names nor excludes it. Modelled as a fixed allowance paid in the quattordicesima too; if it is out, the year is overstated by 51,65. The indennità di funzione enters the quattordicesima as one of the 'eventuali altri aumenti comunque denominati' of the retribuzione globale of art. 20 (maintainer decision of 2026-12-05).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/agenzie-marittime-i481.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/agenzie-marittime-i481.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/agenzie-marittime-i481.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/agenzie-marittime-i481.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/agenzie-marittime-i481/example.py"
```
