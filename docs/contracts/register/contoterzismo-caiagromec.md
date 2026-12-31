# Registro tecnico: CCNL Attivita Agromeccaniche (Contoterzismo) CAI Agromec-FAI-FLAI-UILA

| | |
|---|---|
| **Codice CNEL** | `A051` |
| **Settore** | Agricoltura |
| **Famiglia** | `agricoltura` |
| **Settore fiscale** | `agricoltura` |
| **Ultimo rinnovo** | 2024-06-18 |
| **Lavoratori** | circa 4.000 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 7 su 59 |

[← Scheda del contratto](../contoterzismo-caiagromec.md)

??? note "Firmatari"
    - CAI Agromec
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
| **Calcolo di base** | ⚠️ |
| **Limiti di questo contratto** | base_salary |

Semplificazioni documentate: 1. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 35 verified / 21 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-06-18 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-06-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | gpt-6-sol (ai) | confirmed |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 20 - Mensilità aggiuntive (13ª e 14ª) (p. 22): "dette mensilità aggiuntive sono frazionabili in dodicesimi nell'ipotesi di inizio o di cessazione del rapporto nel corso dell'anno. [...] La frazione di mese superiore a 15 giorni è considerata come un mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-07: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 37 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Values a primary-text verification found different from the printed tables (text layer).

    - 5 values corrected to the amounts printed on the cited pages.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:sunday], bands[3:night_holiday], none.shift_work.
    - Left out: travel: kind bands applied by hand.
    - Hours paid apart set: ordinary night and Sunday with compensatory rest pay the premium only (hours within the schedule); night holiday paid apart like the holiday ('seconda retribuzione'). The trasferta by distance (art. 25: 16, 28, 38, 44 euro by km) is not held by the travel model.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The sickness pay and comporto of operai and impiegati, and the trasferta by distance.

    - Art. 27 (scanned, PDF pp. 27-28): the bundle integrated nothing; operai 90% for the carenza and 100% to the 180th day with a comporto of 180 days in the calendar year; impiegati full salary 3/5/6 months and half 3/5/6 months by seniority, comporto 6/10/12 months, periods summed over 12 months.
    - Art. 25 (scanned, PDF p. 26): a daily allowance by the kilometres of the trip, 16 / 28 / 38 / 44 euro.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of art. 38 and the categories of levels 2 to 5 (art. 8) against the signed CCNL 2024-2027.

    - Art. 38 (p. 37): operai 2 months on dismissal and 1 on resignation; impiegati by level group and service, the same on resignation, from the day of receipt.
    - Corrected: levels 5, 4 and 3 named only operaio and level 2 only impiegato; art. 8 lists both categories in each, so those levels name no category.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 27, conservation of the post and A2) of the impiegati, page images 27 and 28: the seniority of the third band.

    - Corrected: 'compresa fra 5 e 10 anni' and 'superiore a 10 anni', table 'oltre i 10 anni': 121 to 120 months; the band from 5 years was already at 60.
    - The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Arts. 19 (PDF p. 21), 20 and 20 bis (p. 22) of the CCNL 2024-2027, page images: how and when the premium is paid and which institutes count it.

    - The yearly amounts were stored as monthly ones with one payment a year, a value the monthly run does not read: it paid 50, 150 or 180 EUR every month. Now a twelfth of the yearly amount each month.
    - The premium also entered the hourly base of the overtime and the daily quota of the absences; art. 19 measures them on the pay of its first comma, where the premium is not.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 20 bis on the premio di continuità (p. 22), from the quote stored in the file. Whether each is owed in a month wholly without pay.

    - PREMIO_CONTINUITA_5YR: It stays in a month wholly without pay (owed_without_pay): it is a yearly premium for the years with the firm, and the clause reduces it for no absence. On the other reading that month pays none of its 4.17. The document is a scan: its clause on unpaid leave was not looked for.
    - PREMIO_CONTINUITA_10YR: It stays in a month wholly without pay (owed_without_pay): it is a yearly premium for the years with the firm, and the clause reduces it for no absence. On the other reading that month pays none of its 12.50. The document is a scan: its clause on unpaid leave was not looked for.
    - PREMIO_CONTINUITA_15YR: It stays in a month wholly without pay (owed_without_pay): it is a yearly premium for the years with the firm, and the clause reduces it for no absence. On the other reading that month pays none of its 15.00. The document is a scan: its clause on unpaid leave was not looked for.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: arts. 11, 12 and 13, PDF p. 17 (page image).

    - Overtime by day was 20%: 29%.
    - Overtime on a Sunday was that of a working day: 50%, as art. 13 counts every Sunday among the holidays.
    - Overtime on a holiday at night had no rate and was refused: 60%.
    - 40% and 50% match.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The top-up of the compulsory maternity leave: Art. 32 - Tutela della maternità, PDF p. 30 (page image).

    - The file had no maternity rule: the run paid the INPS indemnity alone, with the notice that the treatment of the CCNL was not modelled.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 19: monthly pay divided by 26 for the day and by 169 for the hour.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1` | 1° livello | € 2,392.95 | 2027-06-01 |
| `2` | 2° livello | € 2,241.77 | 2027-06-01 |
| `3` | 3° livello | € 2,054.03 | 2027-06-01 |
| `4` | 4° livello | € 1,862.11 | 2027-06-01 |
| `5` | 5° livello | € 1,751.00 | 2027-06-01 |
| `6` | 6° livello | € 1,489.42 | 2027-06-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

!!! warning "contoterzismo-caiagromec/apprentice_pay_territorial_percentage · base_salary · effetto sugli importi: unknown · open"
    Art. 40 provincial percentage schedules NOT FOUND in the available texts. The payroll uses the national under-classification schedule; 70% is only the first-period floor of the alternative, not a local pay schedule.

    **Quando:** si applica `base_salary`; tipo di rapporto: apprentice.

    **Come si risolve:** Art. 40 provincial percentage schedules NOT FOUND in the available texts. The payroll uses the national under-classification schedule; 70% is only the first-period floor of the alternative, not a local pay schedule.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.redigo.info/2024/07/02/ccnl-contoterzismo-in-agricoltura-rinnovato-il-quadriennio-2024-2027/ | tabella_retributiva | 2024-06-18 | [↗](https://www.redigo.info/2024/07/02/ccnl-contoterzismo-in-agricoltura-rinnovato-il-quadriennio-2024-2027/) |
| https://ilccnl.it/contratto/ccnl/agricoltura---contoterzisti | tabella_retributiva | 2024-06-18 | [↗](https://ilccnl.it/contratto/ccnl/agricoltura---contoterzisti) |
| https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=1 | tabella_retributiva | 2024-06-18 | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=1) |

??? note "Note di copertura"
    Salary model: paga base nazionale conglobata (contingenza absorbed since 2009 in agriculture sector). Single TimeSeries per level, no separate contingenza or EDR. Back-check: L3 Jun2026 2014.03/169=11.92, L4 1827.82/169=10.82, L5 1720.14/169=10.18 — all match redigo.info hourly rates.
    
    Divisore convenzionale 169 h/month (confirmed: lavoro-economia.it c=1 shows hourly column; cross-checked 3 levels). Daily divisor: 26.
    
    Mensilita supplementari: tredicesima (dicembre) e quattordicesima (giugno). additional_months=14. Source: ilccnl.it fetched page.
    
    4 salary tranches effective: 2024-06-01, 2025-06-01, 2026-06-01, 2027-06-01. Source: redigo.info (primary, all 4 tranches verified); ilccnl.it (Jun2026 cross-check).
    
    Salary floors reflect CCNL national minimums only. kitech.it (CodiceCateg=1) shows values ca. EUR 20/month higher — those are in-assenza-di-contratto-integrativo-territoriale top-ups, not CCNL minimums. redigo.info and ilccnl.it agree on the lower CCNL floor used here.
    
    APPRENTICE INPS RATES (contribution/2026/agricoltura.json): employer 10% plus NASpI 1.61% (INPS circ. 108/2018 par. 3.2, applied to the agricultural contribution by circ. 116/2013 par. 1) plus CISOA 1.50% (circ. 1/2023; 'CIS operai agricoli 1,5000' of circ. 43/2026 allegato 1) = 13.11% (4.61% and 6.11% in the first two years up to nine employees); worker 5.84%.
    
    TERMINATION NOTICE: art. 38 for open-ended contracts, operai 2 months on dismissal and 1 on resignation, impiegati 1 to 4 months by level group and service. Levels 2 to 5 hold operai and impiegati: the worker's category (Employment.category) selects the ladder. The notice of fixed-term and seasonal contracts is not encoded.
    
    CONTINUITY PREMIUM (art. 20 bis, p. 22): a yearly 50 EUR from 5 years of seniority, 150 from 10, 180 from 15, the higher replacing the lower. The clause lets it be paid 'mese per mese o in cifra unica nel mese di settembre': the run pays a twelfth every month (4.17, 12.50, 15.00) and does not model the single sum of September, which pays the same year (50.04 against 50 at five years, by the rounding of the month) but the whole amount in the year a threshold is reached. Where a territorial agreement has its own premium only the difference is due: the run does not reduce it.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/contoterzismo-caiagromec.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/contoterzismo-caiagromec.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/contoterzismo-caiagromec.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/contoterzismo-caiagromec.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/contoterzismo-caiagromec/example.py"
```
