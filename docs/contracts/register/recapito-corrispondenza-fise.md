# Registro tecnico: CCNL Recapito Corrispondenza (FISE-ARE)

| | |
|---|---|
| **Codice CNEL** | `K711` |
| **Settore** | Recapito corrispondenza e spedizioni |
| **Famiglia** | `servizi-postali` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2023-11-14 |
| **Lavoratori** | 3.105 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 1 su 1 |

[← Scheda del contratto](../recapito-corrispondenza-fise.md)

??? note "Firmatari"
    - FISE-ARE
    - SLC-CGIL
    - SLP-CISL
    - UILPOSTE-UIL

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
| **Limiti di questo contratto** | termination_notice |

Semplificazioni documentate: 1. Funzioni mancanti: 1. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 44 verified / 12 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2023-11-14 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-06-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-07 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-11-07: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 32 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of art. 46 (12 months within the 36 before the last day).

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, easter, easter_monday, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, patron

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night_shift], bands[2:holiday], bands[3:holiday_compensatory_rest], bands[4:sunday], bands[5:rest_day].
    - Left out: travel: kind expenses_only applied by hand.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Arts. 40 and 41 of the CCNL 2010-2012 (PDF p. 41), read in the cited file by sha256; the renewals of 2015 and 2023 do not amend them.

    - Sourced: parameters.accrual_rule, with the quattordicesima apart.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 46 c. 11, Infortunio, points 1 and 2 (PDF p. 45, page image), on the pay of a work injury.

    - The file had no injury rule: the run paid the waiting days at the 60% of the law and no top-up.
    - Art. 46 gives impiegati and operai the whole pay from the first day to the recovery, out of the probation; the advance is due to the operai who ask for it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 18, PDF p. 29 (page image); artt. 20 and 21, p. 31 (text layer); the renewal of 2023 by OCR.

    - Weekday overtime was 30%: 25%.
    - Overtime on a holiday or a rest day was 50%: 65%.
    - Overtime on a holiday at night was 70%: 75%.
    - 50% at night matches.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The months the quattordicesima accrues over, its pay and its day of payment, Art. 41 c. 2 - Quattordicesima mensilità, p. 41 (text layer).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.
    - The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June.
    - Added the day of payment of the same clause, by 10 July: a year plan paid it in June.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** Blind reading of the clause by a separate model on the text layer of p. 41 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the clause names the twelve months, 1 July to 30 June.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.
    - Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same.
    - MATCH: paid by 10 July.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - arts. 38 and 39: the hours not worked and not paid are withheld from the global monthly pay at one hundred and seventy-third each. Art. 39 names the operai; art. 38 gives the same amount for everybody.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1` | Livello 1 | € 2,224.51 | 2026-06-01 |
| `2` | Livello 2 | € 2,006.77 | 2026-06-01 |
| `3S` | Livello 3 Super | € 1,791.30 | 2026-06-01 |
| `3` | Livello 3 | € 1,687.29 | 2026-06-01 |
| `4` | Livello 4 | € 1,600.99 | 2026-06-01 |
| `5S` | Livello 5 Super | € 1,489.70 | 2026-06-01 |
| `5` | Livello 5 | € 1,446.71 | 2026-06-01 |
| `6` | Livello 6 | € 1,359.91 | 2026-06-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    Art. 10: professional levels 4 and 5 regular pay and apprentice sickness waiting days are modelled. The 70% hospital benefit for a stay longer than 15 days and the legacy durations for levels 1 through 3 are not modelled. State actual training progression and completion when prior service counts.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.redigo.info/2023/11/20/ccnl-recapito-corrispondenza-fise-nuove-tabelle-dal-rinnovo-di-novembre-2023/ | tabella_retributiva | 2023-11-14 | [↗](https://www.redigo.info/2023/11/20/ccnl-recapito-corrispondenza-fise-nuove-tabelle-dal-rinnovo-di-novembre-2023/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=26 | tabella_retributiva | 2023-11-14 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=26) |

??? note "Note di copertura"
    CCNL Recapito Corrispondenza (FISE-ARE) signed 14/11/2023 by FISE-ARE, SLC-CGIL, SLP-CISL, UILPOSTE-UIL.
    
    Salary model: split — base_salary = paga tabellare + contingenza combined (rolled); EDR=10.33 as fixed_allowance. GOAL.md CCNL research confirms this structure from ilccnl.it cross-check.
    
    8 levels (1 highest, 6 lowest): 1, 2, 3S, 3, 4, 5S, 5, 6. 4 tranches: 01/02/2024, 01/09/2024, 01/07/2025, 01/06/2026. Values from redigo.info (14/11/2023 renewal article).
    
    Hourly divisor 173 confirmed from ilccnl.it cross-check (4 levels). Back-calc: 2224.51+10.33=2234.84 / 173 = 12.92 EUR/h for level 1 at Jun 2026.
    
    Additional months: 14 (tredicesima + quattordicesima) confirmed from GOAL.md research.
    
    Seniority: biennale (cadence=24), maximum 8 scatti. Per-level amounts from lavoro-economia.it (c=26), confirmed against kitech at Jun 2026 (L1=36.15, L2=33.05, L3S=32.54, L3=31.50, L4=30.47, L5S=29.70, L5=29.44, L6=28.41).
    
    Levels 1Q (Quadri), Operatore A (1650), Operatore B (1540) exist from Jun 2026 only — no prior tranche history. Not modelled to avoid open-ended periods with single-tranche data.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 46, Norme comuni c. 1, CCNL 8 febbraio 2011 (CNEL archive, PDF in base64), PDF p. 46, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/43, sha256 aaec9fe6e382a0a0c1ae7988384c34e66d6696bf2d79d21d157dbb133d8a70d5; the 2023 renewal leaves the article unchanged): 'Il diritto alla conservazione del posto viene a cessare qualora il lavoratore anche con più periodi di infermità superi in complesso i 12 mesi di assenza nell'arco di 36 mesi consecutivi. A tal fine si procede al cumulo dei periodi di assenza per malattie verificatesi nell'arco temporale degli ultimi 36 mesi che precedono l'ultimo giorno d'assenza per malattia.' Modelled as sickness_rules.comporto_windows (365 days within 36 months).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/recapito-corrispondenza-fise.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/recapito-corrispondenza-fise.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/recapito-corrispondenza-fise.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/recapito-corrispondenza-fise.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/recapito-corrispondenza-fise/example.py"
```
