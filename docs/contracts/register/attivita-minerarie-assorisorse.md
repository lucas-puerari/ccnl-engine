# Registro tecnico: CCNL Attivita Minerarie (ASSORISORSE)

| | |
|---|---|
| **Codice CNEL** | `B282` |
| **Settore** | Industria estrattiva - Miniere, cave, saline, metallurgia estrattiva |
| **Famiglia** | `materiali-estrattive` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-07-11 |
| **Lavoratori** | 1.670 |
| **Versione delle regole** | `2026.1` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 10 su 162 |

[← Scheda del contratto](../attivita-minerarie-assorisorse.md)

??? note "Firmatari"
    - ASSORISORSE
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

Semplificazioni documentate: 3. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 93 verified / 2 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-07-11 |
| **Ultimo controllo** | 2026-12-23 |
| **Ultimo aumento noto** | 2028-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Controllo 2026-10-17: claude-opus-5-5"
    **Ambito:** The minimi of the nine levels against Art. 17 of the renewal of 13 July 2022.

    - Art. 17 (p. 9 of the scan, read by OCR and on the page image): the 36 minimi of the nine levels at 1-1-2022, 1-1-2023, 1-12-2023 and 1-1-2025 move from assumed to verified.
    - Corrected: level 8 at 1-1-2022 is printed 1.557,23, and 1.557,23 + 33,33 (the first tranche at parameter 100) gives the 1.590,56 printed for 1-1-2023; the file held 1.557,28.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - seniority_not_modelled: The 2017 renewal abolishes new scatti from 1 April 2017. The agreement sets maximum_count=0 and amount_by_level={}, so no new increments accrue. For a worker with a documented post-absorption residual, SeniorityFact.earned.monthly is returned unchanged by earned_seniority (zero r

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Arts. 8 (impiegati) and 11 (operai) and n. 10 (apprentices) of the testo integrale of 20 December 2000; renewals 2008-2025 and the accordo interconfederale of 27 October 1946 checked.

    - Art. 8: impiegati, a fraction over 15 days counts whole; recorded as accrual_rule_by_category[impiegato].
    - Art. 11: operai, no fraction rule; declared residual accrual_fraction_silent.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** The scatti di anzianità across the texts of 2000 and 2004 and the renewals of 2002-2025.

    - Renewal of 15 February 2017, p. 16: the scatti are abolished from 1 April 2017; no later renewal restores them. seniority_increments (none) is now sourced.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Art. 24 (parte comune), artt. 10 and 14 (operai), artt. 6 and 10 (impiegati) of the testo coordinato of 6 July 2004; the 2017 renewal checked.

    - Hourly divisor 173.33 (not 173); overtime, night, holiday and shift premiums of art. 24; trasferta 15% of the daily pay over 25; absences over 25.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: accrual_fraction_silent.

    - A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** The daily quota of 1/25 and the partial month of the operai (art. 9 c. 3-5, art. 10), impiegati (art. 6) and intermedi (art. 8) on the CNEL 605 text.

    - The engine had no 25-day rule: a partly employed month, the sick days and an unpaid absence were refused. The text counts daily quotas of presences and absences (art. 9 c. 5) at a 25th (art. 10 c. 2, art. 6 c. 2): now derived on the Mondays to Saturdays, capped at the monthly pay.
    - Operai: past half the month the absent days are deducted (half_month_categories operaio); impiegati and intermedi (art. 8 refers to art. 6 of the impiegati) are paid the days present.
    - The unpaid-absence deduction at a 25th per stated day is supported by art. 9 c. 5 and art. 10 c. 2: a fix, not a side effect.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 40 sickness, CCNL Attività minerarie 2004 coordinated text (CNEL 605); renewals 2008-2025 checked for changes.

    - Full net pay then half, 8/10/12 months over 36 by service; pay restarts after 5 months without sickness, at day 21 of a hospital stay, 12 months after full pay ended.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The termination notice of parte operai art. 20, parte intermedi art. 6 and parte impiegati art. 14, from a proposal by gpt-6-sol on the CNEL text and the renewals to 2025.

    - The quotes and the two tables match the decoded CNEL text (sha256 of the original recorded); the level mapping follows parte comune art. 12.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 40 c. 13 of the coordinated text of 6 July 2004 (CNEL 605): the seniority of the three treatments.

    - Corrected: 'fino a 3 anni', 'fino a 6 anni' and 'oltre 6 anni': 37 and 73 to 36 and 72 months.
    - The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The whole ipotesi of renewal of 11 July 2025 (8 pages, read on the page images): minimi, quadri, pension and health funds, classification, duration.

    - The tables stopped at 1 January 2025: the four tranches of the renewal (December 2025, March 2026, January 2027, January 2028) are added. Level 5 was paid EUR 80.00 a month too little from March 2026.
    - The indennità di funzione of level 1S was missing: 70.00 from 2020, 90.00 with the renewal.
    - Fondenergia is added: employer 4%, worker 1.20%.
    - The base of the first tranche differs by one to five cents from the table of 2025 stored for levels 1S, 3, 4 and 6 (2022 text, p. 9): both are kept as printed.
    - The commission on the classification was to end by April 2026 (p. 5): no result was found, the levels stay as they are. No una tantum in the text.
    - The increases of the minimi are measured against the table of January 2025, for the 5% tax of L. 199/2025 art. 1 c. 7. The 20.00 of the quadri stay under ordinary tax: the engine measures the minimo alone.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1S` | Livello 1 Super - Quadri direttivi e tecnici di alta specializzazione | € 3,412.16 | 2028-01-01 |
| `1` | Livello 1 - Impiegati direttivi e tecnici specializzati | € 3,345.32 | 2028-01-01 |
| `2` | Livello 2 - Impiegati di concetto e operai altamente specializzati | € 3,093.22 | 2028-01-01 |
| `3` | Livello 3 - Impiegati d ordine e operai specializzati | € 2,742.56 | 2028-01-01 |
| `4` | Livello 4 - Operai qualificati e addetti a mansioni specifiche | € 2,476.27 | 2028-01-01 |
| `5` | Livello 5 - Operai comuni con autonomia operativa | € 2,334.19 | 2028-01-01 |
| `6` | Livello 6 - Operai comuni | € 2,195.59 | 2028-01-01 |
| `7` | Livello 7 - Operai generici con mansioni semplici | € 2,053.35 | 2028-01-01 |
| `8` | Livello 8 - Operai ausiliari e addetti a cernita | € 1,876.49 | 2028-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "attivita-minerarie-assorisorse/additional_months_unconfirmed · base_salary · effetto sugli importi: unknown · resolved"
    ADDITIONAL MONTHS: 13. The CCNL text of 20 December 2000 (CNEL 4575) pays one gratifica natalizia to the operai ('La gratifica natalizia è corrisposta nella misura di 1 mensilità', art. 11) and a 13a mensilità to the impiegati (art. 8); the renewals of 2017, 2022 and 2025 add no national fourteenth (the 2017 one mentions 'aziende che erogano la XIV' only as a company practice).

    **Ambito registrato:** si applica `base_salary`.

    **Nota di chiusura:** Resolved: 13 months, art. 11 (operai) and art. 8 (impiegati) of the 2000 text, no national fourteenth in the renewals; read on 2026-11-06.

!!! note "attivita-minerarie-assorisorse/ocr_salary_values · base_salary · effetto sugli importi: unknown · resolved"
    SIMPLIFICATION: Source PDF is scanned (image-based, CCITT compression). Salary values extracted via OCR (Ghostscript + Tesseract). Amounts verified by cross-checking parametrale ratios and incremental consistency.

    **Ambito registrato:** si applica `base_salary`.

    **Nota di chiusura:** Resolved: the 36 minimi were checked on the page image of Art. 17 (review 2026-10-17-ai-minimi); level 8 at 1-1-2022 was corrected to 1.557,23.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: Work rules (overtime rates, leave, sickness) not modeled — source document is a renewal protocol covering salary increases and HSE provisions, not the full CCNL text.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.filctemcgil.it/images/download/CONTRATTI/miniere/220713_ATTIVITA%20MINERARIE_RINNOVO%20CCNL%202022-2025.pdf | associazione | 2022-07-13 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/miniere/220713_ATTIVITA%20MINERARIE_RINNOVO%20CCNL%202022-2025.pdf) |
| Ipotesi di rinnovo CCNL Attività Minerarie 2025-2028, 11 luglio 2025 (ASSORISORSE, FILCTEM, FEMCA, UILTEC), scansione firmata, copia FILCTEM-CGIL | associazione | 2025-07-11 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/miniere/250711_ATTIVITA%20MINERARIE_RINNOVO%20CCNL%202025-2028.pdf) |

??? note "Note di copertura"
    SALARY MODEL: conglobated. Art. 17 shows Minimi di Retribuzione as a single total amount per level with no separate contingenza column. base_salary = total monthly minimum; the only fixed allowance is the indennità di funzione of level 1S.
    
    SALARY PERIODS: renewal of 13 July 2022, 2022-04-01 (before the increases), 2023-01-01, 2023-12-01, 2025-01-01; renewal of 11 July 2025, 2025-12-01, 2026-03-01, 2027-01-01, 2028-01-01.
    
    SIGNATORIES: ASSORISORSE (Risorse Naturali ed Energie Sostenibili) + FILCTEM-CGIL + FEMCA-CISL + UILTEC-UIL. Renewal signed Roma, 11 luglio 2025, for 1 April 2025 to 31 March 2028; renews the CCNL of 13 July 2022.
    
    HOURLY DIVISOR: 173 assumed (40h/week x 52/12 = 173.33 standard industria convention). Not explicitly confirmed from scanned PDF — verify against Art. orario.
    
    COVERAGE: ~3,000 workers, ~70 enterprises (miniere, cave, saline, metallurgia estrattiva non-ferrosa). INPS code B282 active.
    
    Underground daytime overtime is 30% (art. 24 c. 9 f), not modelled apart: the worker underground states the hours as overtime and the 3 points are paid outside. Rotating shifts on a 7 day cycle take the role turni_7_su_7 (Employment.roles).
    
    TERMINATION NOTICE (coordinated text of 2004, unchanged to the renewal of 11 July 2025): operai six working days; intermedi 4B and 6B (levels 4 and 6, role intermedio) 1-2 months and half a month to 1 and a half; quadri and impiegati 1-4 months by level group and service up to 5, 10, over 10 years; resignation at half (half days rounded down); intermedi and impiegati from the next 16th or 1st.
    
    Fraction of a month of the extra-month ratei: art. 11 c. 4 of the operai gives 'tanti 12simi della gratifica natalizia quanto sono i mesi di servizio prestato' without saying when a fraction of a month counts, and the accordo interconfederale of 27 October 1946 (art. 17) is silent too; the apprentices have a clause (n. 10, more than 15 days) the engine does not tell apart. For the operai and an undeclared category the engine default (at least 15 days) applies with a missing source, so a run with a partial month is not payable. A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).
    
    DAILY QUOTA (CNEL 605, operai art. 9 c. 5 and art. 10 c. 2, impiegati art. 6 c. 2, intermedi art. 8): a day is the monthly pay over 25, counted on the Mondays to Saturdays as the twenty-sixth is, never more than one monthly pay. The engine used to refuse a partly employed month, the sick days and an unpaid absence under this quota; they are now derived from the text: a hire or termination mid-month is paid in daily quotas, the operai deducting the absent days once the days present reach half the month; an unpaid absence of whole days is deducted at a 25th a day ('detrazione ... delle quote giornaliere corrispondenti alle assenze'), a fix of the earlier refusal; the sick days take the same quota.
    
    RATIFICATION: the signed text of 11 July 2025 is an ipotesi whose reservation was to be lifted by 31 July 2025 (art. 53). No document of the parties lifting it was found on 23 December 2026. The tables are in force here on this evidence: Fondenergia applies the new employer rate of the CCNL Attività Minerarie (scheda in force from 24 September 2026), and the pay tables published for the sector are those of the ipotesi.
    
    HEALTH FUND: from 11 July 2025 the employer pays the whole contribution of the BASE option for the worker alone; a higher option or the family is on the worker (p. 5). The yearly amount is not in the signed text, and the Piano sanitario 2026 of FASIE prints none for this sector (p. 12): the employer cost is not modelled and the worker owes nothing for the BASE option.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/attivita-minerarie-assorisorse.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/attivita-minerarie-assorisorse.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/attivita-minerarie-assorisorse.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/attivita-minerarie-assorisorse.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/attivita-minerarie-assorisorse/example.py"
```
