# Registro tecnico: CCNL Gas e Acqua — Utilitalia/Proxigas/Anfida/Assogas

| | |
|---|---|
| **Codice CNEL** | `K321` |
| **Settore** | gas e acqua |
| **Famiglia** | `energia-utilities` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-05-08 |
| **Lavoratori** | 55.914 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 10 su 109 |

[← Scheda del contratto](../gas-acqua-utilitalia.md)

??? note "Firmatari"
    - Utilitalia
    - Proxigas
    - Anfida
    - Assogas
    - FILCTEM-CGIL
    - FEMCA-CISL
    - UILTEC-UIL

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
| **Provenienza delle regole** | 60 verified / 15 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-05-08 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-07-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Values a primary-text verification found different from the printed tables (text layer).

    - 10 values corrected to the amounts printed on the cited pages.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 28 values found verbatim on the cited pages and marked verified; 18 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 8 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source text.

    - Added the comporto window of the CCNL.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:day_shift], bands[1:night_shift], bands[3:night_holiday_shift].
    - Left out: travel: kind delegated applied by hand.
    - Left out: the 31% of the holiday shift ("Esclusivamente turno ordinario festivo diurno"), a shift rule the holiday work of a worker not in shifts does not take.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (art. 13, A, inquadramento e trattamento retributivo, PDF p. 35–36): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant EDR = true: La base comprende espressamente minimo tabellare integrato ed EDR; indennità di funzione quadri separata.
    - apprenticeship_pct_relevant IND_FUN = false: La base comprende espressamente minimo tabellare integrato ed EDR; indennità di funzione quadri separata.
    - Clause: (minimo tabellare integrato ed EDR) prevista dal CCNL per il livello di inqua-
       dramento assegnato;
    b) secondo periodo di apprendistato: 85% della retribuzione contrattuale minima
       prevista dal CCNL per il livello di inquadramento assegnato;
    c) terzo periodo di apprendistato: 90% della retribuzione contrattuale minima
       prevista dal CCNL per il livello di inquadramento ass

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[2:holiday].
    - Left out: bands[0:day_shift]: the bundle already has a day_shift band; bands[1:night_shift]: the bundle already has a night_shift band; bands[3:night_holiday_shift]: the bundle already has a night_holiday_shift band; travel: kind delegated applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The trasferta clause of the research proposal, its quote found in the cited file by sha256.

    - Applied the trasferta rule.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Ordinary night work of the staff not on shifts (art. 26 c. 4).

    - Art. 26 c. 4 (PDF pp. 102-103): 25% on the hourly quota of the individual monthly pay for the ordinary night hours, 22 to 6, of the staff not on shifts; the renewal of 8 May 2025 marks art. 26 'invariato'.
    - Not changed here: the holiday band of 31% is the shift compensation of art. 25; the staff not on shifts has 35% on holiday (art. 26, lavoro festivo c. 1), and the bands carry no shift column for holiday work.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The INPS sector of the gas and water firms, and the holidays falling on a Sunday.

    - L. 88/1989 art. 49 c. 1 lett. a: the industria sector by activity; D.Lgs. 148/2015 art. 10 c. 1 lett. a names the production and distribution of energy, water and gas for the CIGO: the industria rates are the law's, not a proxy. The firms of public bodies with wholly public capital (art. 10 lett. l) are outside.
    - Art. 29 c. 4-5 (PDF p. 108) and art. 35 c. 5 (p. 117): a daily quota of the retribuzione globale for a holiday on a Sunday or the fixed rest day, the same for 4 November; daily quota = monthly / 167 x weekly hours / working days.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Ordinary holiday work of the staff on shifts and not on shifts (art. 24 c. 10, art. 26 lavoro festivo c. 1).

    - Art. 24 c. 10 (p. 97): 31% for each hour worked on a holiday outside the night hours, only for the worker on shifts; U_HOLIDAY_2 now carries the role turnista.
    - Art. 26, lavoro festivo c. 1 (p. 103): the worker not on shifts is paid only the 35% on the hourly quota of the individual monthly pay for the holiday hours within the normal daily work; new band GA_FESTIVO_ORDINARIO without role. Before this the 31% applied to everyone.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The termination notice of art. 43, from a proposal by gpt-6-sol on the integral text of 8 May 2025 and the signed renewal.

    - The bands, the Quadro term, the 8-day term of the pension-eligible worker, the halving and the start match the text layer of PDF p. 123; art. 44 c. 2 n. 8 puts the indemnity in the TFR base.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 32 of the CCNL of 8 May 2025 (integral text, PDF pp. 112-114): comporto and pay during sickness.

    - One illness ended at day 180 (max_duration_days): art. 32 keeps the job and the whole pay for 12 continuous months, 18 for a serious illness.
    - The 36-month window gains the 24 months of a serious illness (c. 5).

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The holidays paid on a Sunday or on the weekly rest day: Art. 29 c. 4-5, PDF p. 107-108, 118.

    - Art. 29 c. 1 lists 4 ottobre (S. Francesco), 'in vigore dal 1° gennaio 2026', and the Santo Patrono; c. 4 pays 'uno dei giorni festivi sopra indicati' on a Sunday or on the fixed rest day.
    - Art. 35, daily pay: the hourly pay times the weekly hours over the working days of the week, as the divisors in force.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The table of September 2024 is a tranche of the CCNL of 30 September 2022 and is part of the minimo before the renewal.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 27, PDF p. 104 and 105 (p. 105 as a page image); art. 29, p. 107 and 108 (page images).

    - Levels 7, 8 and Q were paid every hour of overtime: art. 27 c. 16 leaves out the levels above the 6th.
    - Overtime of a worker on shifts on a holiday of the turn was 38%: it is feriale, 30%, and the rest day is festivo.
    - Overtime on a Sunday with the rest on another day keeps the weekday rate, 30% and 35% at night: art. 29 c. 2 makes it a working day.
    - 30%, 35%, 38% and 45% match the text; the source was a company summary.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - Art. 35: the hour is the month divided by 167; the day is that hour times the weekly hours over the weekly days.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q` | Level Q (Quadri) — par. 200.74 — managerial, highest responsibility | € 3,577.50 | 2026-07-01 |
| `8` | Level 8 — par. 181.29 — senior expert, broad managerial-technical responsibility | € 3,230.75 | 2026-07-01 |
| `7` | Level 7 — par. 167.50 — expert, advanced coordination | € 2,985.02 | 2026-07-01 |
| `6` | Level 6 — par. 153.69 — senior specialist, technical-organisational roles | € 2,738.99 | 2026-07-01 |
| `5` | Level 5 — par. 139.96 — highly skilled, broad autonomy | € 2,494.19 | 2026-07-01 |
| `4` | Level 4 — par. 131.42 — specialist, complex tasks requiring expertise | € 2,342.01 | 2026-07-01 |
| `3` | Level 3 — par. 122.95 — skilled operative, autonomous in standard tasks | € 2,191.09 | 2026-07-01 |
| `2` | Level 2 — par. 111.15 — semi-skilled, partial autonomy | € 1,980.76 | 2026-07-01 |
| `1` | Level 1 — par. 100 — unskilled, non-autonomous, routine operations | € 1,782.14 | 2026-07-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "gas-acqua-utilitalia/industria_rates_proxy · inps_employer · effetto sugli importi: unknown · chiuso con una fonte"
    INPS: employer rates of contribution/2026/industria.json. INPS classifies an employer by its activity, the production and distribution of gas and water in the industria sector (L. 88/1989 art. 49 c. 1 lett. a), whatever the CCNL or a municipal origin; the CIGO covers the firms producing and distributing energy, water and gas (D.Lgs. 148/2015 art. 10 c. 1 lett. a), and the CIGS those above 15 employees (art. 20). Outside this file: the industrial firms of public bodies with wholly public capital (art. 10 lett. l), whose position the caller checks.

    **Ambito registrato:** si applica `inps_employer`.

    **Nota di chiusura:** Resolved on 2026-11-28: L. 88/1989 art. 49 (normattiva, sha256 085dc633f326ca01dd65909aef9dbfab34cbb63b14174ee747e2e083993746ea) and D.Lgs. 148/2015 art. 10 (sha256 d3e317cebf7dc4fa8a683b3b1182ca0dc9616d546e518e1991744be89a668f1b): the industria rates apply.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://sosvavsrl.it/media/attachments/2024/05/24/ccnl.pdf | altro | 2022-09-30 | [↗](https://sosvavsrl.it/media/attachments/2024/05/24/ccnl.pdf) |
| https://ilccnl.it/contratto/ccnl/gas-e-acqua---aziende-private-dal-010102 | altro | 2025-05-08 | [↗](https://ilccnl.it/contratto/ccnl/gas-e-acqua---aziende-private-dal-010102) |
| https://www.filctemcgil.it/index.php/notiziario/news/gas-acqua | altro | 2025-05-08 | [↗](https://www.filctemcgil.it/index.php/notiziario/news/gas-acqua) |

??? note "Note di copertura"
    SALARY MODEL: conglobated contingenza ('minimi tabellari integrati') with EDR 10.33 shown separately. Confirmed from scheda riassuntiva PDF (CCNL 30/09/2022, sosvavsrl.it), section heading 'Minimi tabellari integrati'. EDR is a fixed statutory element (frozen since 1997, Accordo interconfederale) shown as a distinct line in all salary tables; modelled as fixed_allowance for each level.
    
    HOURLY DIVISOR: 167. Stated explicitly in §4.3 of the PDF scheda riassuntiva: 'Coefficiente orario: 167'. Corresponds to 38h 30min contractual week (§4.4). Back-calculation: L1(2024-09-01)=1677.64/167=10.05 EUR/h.
    
    ADDITIONAL MONTHS: 14 (tredicesima + quattordicesima). Stated in §4.1: 'Mensilità: 14'. Tredicesima confirmed §5.3, quattordicesima confirmed §5.4.
    
    SENIORITY: abolished from 31/12/2015 (§5.5 CCNL K321). Frozen as 'elemento ad personam non riassorbibile' at the individual amount accrued as at 31/12/2015 — individual per-worker, not derivable from level. Workers hired after 2015 earn no seniority. Modelled as maximum_count=0 (all amounts 0.00), which is the correct model for new hires. The frozen elemento for pre-2016 hires is a structural engine limitation: it requires per-worker historical data not available from the CCNL alone.
    
    LEVEL Q ALLOWANCE: Indennità di funzione 51.65 EUR/month (12 mensilità) per §2.1 of the CCNL PDF. Shown separately from minimo and EDR in all salary tables.
    
    COVERAGE: CCNL covers approximately 50,000 workers in about 600 private gas and water distribution companies (source: filctemcgil.it, 2025 renewal announcement). CNEL code K321.
    
    APPRENTICE SENIORITY: the aumenti di anzianità are abolished from 31.12.2015 for every worker (§ 5.5), so an apprentice matures none (seniority_increments.apprentice_amount 0.00).
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 32 c. 3 (text from 8 May 2025), https://www.smatorino.it/wp-content/uploads/2026/08/CCNL-GAS-ACQUA-2025.pdf, sha256 a9bfe082f2d84f22b016c2423c6c041179ca9494b8f5d8dd57449d04b01c3292): 'Cesseranno per l'azienda gli obblighi di cui sopra qualora il lavoratore raggiunga, in complesso, anche in caso di una pluralità di eventi morbosi ed indipendentemente dalla durata dei singoli intervalli, il limite massimo di 18 mesi di assenza, durante l'arco temporale massimo dei 36 mesi consecutivi precedenti l'ultimo evento morboso. I periodi di assenza dovuti a ricovero ospedaliero debitamente certificato non vengono computati nel calcolo del periodo massimo di conservazione del posto.' Modelled as sickness_rules.comporto_windows; 18 months as 548 days, hospital stays left out; the 12 continuous months and the extensions for disability are not modelled.
    
    HOLIDAY WORK (art. 24 c. 10, art. 26 lavoro festivo c. 1): the day holiday hours of a worker on shifts are paid 31% (band U_HOLIDAY_2, role 'turnista'), those of a worker not on shifts 35% within the normal daily work (GA_FESTIVO_ORDINARIO). State Employment.roles: 'turnista' for a shift worker, an empty set otherwise; without roles the holiday hours are blocked as a missing fact.
    
    TERMINATION NOTICE (art. 43 of the CCNL of 8 May 2025): levels 1-8 1, 2, 3, 4 months up to 2, 5, 15, over 15 years; Quadro 4 months; resignation at half; 8 calendar days (4 on resignation) for a worker meeting the old-age pension requirements (role old_age_pension_eligible); from the next 16th or 1st; indemnity in the TFR base.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/gas-acqua-utilitalia.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/gas-acqua-utilitalia.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/gas-acqua-utilitalia.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/gas-acqua-utilitalia.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/gas-acqua-utilitalia/example.py"
```
