# Registro tecnico: CCNL Poste Italiane S.p.A. (personale non dirigente)

| | |
|---|---|
| **Codice CNEL** | `K700` |
| **Settore** | Servizi postali |
| **Famiglia** | `servizi-postali` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2024-07-23 |
| **Lavoratori** | 109.180 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 139 su 157 |

[← Scheda del contratto](../poste-italiane-k700.md)

??? note "Firmatari"
    - POSTE ITALIANE S.p.A.
    - SLP-CISL
    - SLC-CGIL
    - UIL Poste
    - CONFSAL Comunicazioni
    - FAILP-CISAL
    - FNC UGL Comunicazioni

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
| **Provenienza delle regole** | 15 verified / 130 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-07-23 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-12-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 67 - Tredicesima mensilità (p. 141): "quanti sono i mesi di servizio prestati presso la Società, computando come mese intero la frazione di mese pari o superiore a 15 giorni.". Match: at_least 15.

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The notice clause (Art. 83 - Preavviso, p. 151).

    - Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Controllo 2026-11-07: gpt-6-sol"
    **Ambito:** Annual minimi tabellari of Allegato 9 read from the page image by an independent session of another model without being told the expected value; divisor from art. 65 read by a separate session.

    - 35 monthly minimums equal one twelfth of the printed annual amount (art. 65 I: monthly base pay is one twelfth of the minimum; 13th and 14th are separate payments, arts. 67-68).

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Annex 10 first-semester 2024 vacancy arrears, page 178, against the cached PDF.

    - Annex 10: A1 397.79, A2 361.14, B 319.11, C 300.00, D 289.69, E 265.57, F 244.92; one twelfth per first-semester month or fraction exceeding 15 days, permanent staff in service at signing, paid September 2024.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Art. 41 II special comporto eligibility, rolling 48-month count and full fixed pay, PDF pp. 111–113.

    - A documented listed grave pathology, certified L. 68/99 disability or certified related life-saving therapy changes the limit and full-pay days to 730; ordinary days still count in the 48-month window.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** RIA and promotion-only absorption, Arts. 63, 67, 68 and 78, pp. 140-142 and 148.

    Nessuna osservazione.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[2:night], bands[3:sunday], bands[6:night], bands[7:sunday], bands[10:night], bands[11:sunday], bands[14:night], bands[15:sunday], bands[18:night], bands[19:sunday], bands[22:night], bands[23:sunday], bands[26:night], bands[27:sunday], none.shift_work.
    - Left out: bands[0:holiday]: more holiday bands the engine cannot tell apart; bands[1:holiday]: more holiday bands the engine cannot tell apart; bands[4:holiday]: more holiday bands the engine cannot tell apart; bands[5:holiday]: more holiday bands the engine cannot tell apart; bands[8:holiday]: more holiday bands the engine cannot tell apart; bands[9:holiday]: more holiday bands the engine cannot tell apart; bands[12:holiday]: more holiday bands the engine cannot tell apart; bands[13:holiday]: more holiday bands the engine cannot tell apart; bands[16:holiday]: more holiday bands the engine cannot tell apart; bands[17:holiday]: more holiday bands the engine cannot tell apart; bands[20:holiday]: more holiday bands the engine cannot tell apart; bands[21:holiday]: more holiday bands the engine cannot tell apart; bands[24:holiday]: more holiday bands the engine cannot tell apart; bands[25:holiday]: more holiday bands the engine cannot tell apart; travel: kind bands applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The readings (months, part-time, taxation) of the una tantum of the CCNL 2024-2027.

    - Allegato 10 (PDF pp. 177-178): the anticipo is accrued per month of service over 15 days from July 2024 to August 2025, the vacanza at 1/12 per such month of the first half of 2024; both paid in September 2024, the year they belong to.
    - Art. 23 sets no part-time rule for them: the law's re-proportioning applies (d.lgs. 81/2015 art. 7 c. 2).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:holiday]: more holiday bands the engine cannot tell apart; bands[1:holiday]: more holiday bands the engine cannot tell apart; bands[4:holiday]: more holiday bands the engine cannot tell apart; bands[5:holiday]: more holiday bands the engine cannot tell apart; bands[8:holiday]: more holiday bands the engine cannot tell apart; bands[9:holiday]: more holiday bands the engine cannot tell apart; bands[12:holiday]: more holiday bands the engine cannot tell apart; bands[13:holiday]: more holiday bands the engine cannot tell apart; bands[16:holiday]: more holiday bands the engine cannot tell apart; bands[17:holiday]: more holiday bands the engine cannot tell apart; bands[20:holiday]: more holiday bands the engine cannot tell apart; bands[21:holiday]: more holiday bands the engine cannot tell apart; bands[24:holiday]: more holiday bands the engine cannot tell apart; bands[25:holiday]: more holiday bands the engine cannot tell apart; travel: kind bands applied by hand; none.shift_work: skipped.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The trasferta allowance against the signed text.

    - The file had no travel allowance.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Whether the hours of the supplements are paid on top of the monthly pay, against the signed text.

    - 14 bands had no hours_paid_apart.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** The INPS position of the Poste staff: Fondo di quiescenza ex IPOST, its base, credit and assistance, the CUAF and the Fondo di solidarietà of the Gruppo Poste; closes fondo_quiescenza_poste_rates.

    - The file read the industria rates: IVS 23.81/9.19 of the FPLD, CUAF 0.68, CIGO and CIGS. The staff is in the Fondo di quiescenza ex IPOST at 23.80/8.85 (circ. 35/2011 p. 3, circ. 72/2012 p. 5), on the State base with the 18% uplift of the fixed pay (p. 2, p. 4), plus credit 0.35% and assistance 0.40% of the worker (p. 3).
    - Poste Italiane S.p.A. is outside the CUAF (msg. 3193/2020 p. 2); the group fund of D.I. 78642/2014 replaces CIGO and CIGS at 0.50%, permanent staff only (circ. 95/2015 p. 10).
    - No INPS table for 2026 restates the rates: statutory derivation, maintainer decision of 2026-12-06 (general criterion); the TFR deduction of L. 297/1982 art. 3 c. 16 is not owed on an exclusive fund whose rate L. 662/1996 c. 240 sets.
    - The 18% uplift leaves out the contingenza, read as the IIS that L. 724/1994 art. 15 c. 1 excludes (maintainer decision of 2026-12-06), until a real payslip or UniEmens sample settles whether Poste declares it as IIS.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** EDR, RIA and the differentiated positions of arts. 63, 65, 67, 68, 74 and 78 as individual elements; closes edr_pre_privatization and legacy_individual_seniority.

    - No amount or cohort of the EDR and the RIA in the signed text: worker-specific balances, stated as non-absorbable individual elements in the 13th, 14th and TFR (maintainer decision of 2026-12-06, general criterion on rare or historical cases).
    - Art. 74 (p. 145): maggiorazioni on minimo and contingenza only; the overtime hour also on the differentiated positions. Individual elements in the hour only, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading).

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Maternity (art. 43 c. IX, p. 119) and workplace injury (art. 50 c. V, pp. 127-128).

    - Both clauses read with pdftotext on the signed edition; the variable pay the maternity clause includes is left out of the integration base.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Variable pay in maternity integration, Art. 43 c. IX, p. 119.

    - Unit productivity is included in normally earned variable pay; activity-dependent and group or individual target pay is excluded. Reviewed in the same process, not independently.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 83 (PDF p. 151) and art. 78 (pp. 147-148): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause does not name the extra months: the ratei rest on the civil code. The amount does not change.
    - tfr_base was unset, as if the text were silent: the CCNL lists the TFR pay without the indemnity. It stays out of the base.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Not confirmed by the text, nor denied: the clause does not say whether the ratei of the extra months enter. The run counts them by art. 2121 c.c., which the model was not given. Art. 63 A (PDF p. 140) lists the 13th and the 14th in the fixed pay, the monthly base of art. 65 (p. 141) leaves them out.
    - Confirmed: the TFR list of art. 78 does not name the indemnity.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** How long the maternity top-up lasts: Art. 43 c. IX, PDF p. 119 (page image).

    - The file counted 150 days of leave, which the clause does not say: "Durante il periodo di congedo di maternità": the leave of the law, with no length of its own.
    - The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 74, PDF p. 145 and 146, art. 31, p. 86, and art. 21 c. VII, p. 54; hour of parental leave: art. 43, p. 119, and art. 65, p. 141 (page images).

    - The overtime hour left out the rateo of the 13th and 14th, which art. 74 c. I d) lists.
    - The hour of the quadri held the indennità di funzione, which art. 74 does not list for the overtime, the festivo or the notturno.
    - The premium on an individual element that art. 74 c. I c) lists was not paid.
    - The four rates, 15%, 30%, 30% and 50%, match.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The working week and the hourly divisor, PDF pages 80 and 141, on the page images.

    - The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 36 hours.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 65 II: monthly base pay divided by 26 for the day.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `A1` | Livello A — posizione retributiva A1 | € 2,169.37 | 2027-12-01 |
| `A2` | Livello A — posizione retributiva A2 | € 1,926.89 | 2027-12-01 |
| `B` | Livello B | € 1,652.98 | 2027-12-01 |
| `C` | Livello C | € 1,522.56 | 2027-12-01 |
| `D` | Livello D | € 1,452.20 | 2027-12-01 |
| `E` | Livello E | € 1,287.61 | 2027-12-01 |
| `F` | Livello F | € 1,154.49 | 2027-12-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.uilposte.it/wp-content/uploads/2025/01/CCNL-Posteitaliane-Uilposte2024.pdf | altro | 2024-07-23 | [↗](https://www.uilposte.it/wp-content/uploads/2025/01/CCNL-Posteitaliane-Uilposte2024.pdf) |

??? note "Note di copertura"
    Salary model: split. base_salary = minimo tabellare (Allegato 9, changes each tranche); fixed_allowances = contingenza (per-level, frozen) + indennità di funzione for A1/A2 (months_per_year=12).
    
    Hourly divisor 156 from Art. 65 III: retribuzione base oraria = mensile / 156. Cross-check: 36h/week × 52/12 = 156 h/month (Art. 29 II: normal workweek of 36 hours).
    
    Additional months: 14. Art. 67 tredicesima: base = posizione retributiva + contingenza + EDR — funzione excluded. Art. 68 quattordicesima: same explicit enumeration. Both articles confirm funzione not in mensilità aggiuntive.
    
    Seniority: no traditional scatti di anzianità for new hires. Retribuzione individuale di anzianità (D.P.R. 335/1990) is a legacy element for pre-privatization workers only (Art. 63). Model: cadence_months=24, maximum_count=0.
    
    A1/A2 levels: paga base and contingenza are identical for staff and produzione; funzione differs (Art. 21 CCNL). Modeled as two-tier allowances: base rate (staff, unconditional) + produzione delta via role="produzione". Pass Employee(roles=frozenset(["produzione"])) to add the differential.
    
    Apprenticeship: Art. 24 CCNL — under_classification, inquadrato al livello immediatamente inferiore per l'intera durata (max 36 mesi). Destinations B, C, D, E. Level A excluded (Quadri e coordinamento/controllo). Level F excluded (lowest, no level below).
    
    Headcount: 109,180 workers (CNEL/INPS archive, K700; meta.workers_estimate).
    
    INDENNITA DI FUNZIONE — PRODUZIONE DIFFERENTIAL: Staff rate (A1: 333.33/mo, A2: 187.50/mo) is unconditional. Produzione workers receive an additional delta (A1: +58.34, A2: +45.83) via IND_FUNZIONE_A*_PROD_DELTA with role="produzione". Total produzione: A1=391.67, A2=233.33 (Art. 21 CCNL K700). Callers: pass Employee(roles=frozenset(['produzione'])) for the higher rate.
    
    ANTICIPO 2024 (Allegato 10, p. 178): the 'anticipo sui futuri miglioramenti economici' (A1 928.18 to F 571.47) for July 2024 to August 2025 is the una tantum ANTICIPO_2024, paid with the September 2024 pay to the permanent workers in service on 23 July 2024; the paga base keeps the pre-renewal amount for that window. The 'competenze contrattuali arretrate' for the first half of 2024 are separately paid as six twelfths at most under VACANZA_2024. DECLARED READING for the TFR: art. 78 (pp. 147-148) lists the minimo tabellare and not the one-off sums, and Allegato 10 calls this sum an advance on the future increases of the minimi, so it belongs in the TFR base of 2024 (A1 68.75, C 51.85, F 42.33 of TFR, once); the arrears of VACANZA_2024 do not. The engine keeps every una tantum out of the TFR and has no tax tables of 2024: the caller who states the TFR accrued before 2026 includes it.
    
    VACANZA CONTRATTUALE 2024 (Allegato 10, p. 178): the first-semester arrears are paid in September 2024 to eligible permanent employees at one twelfth of the table amount for each qualifying month, at most six twelfths.
    
    Art. 41 II: 730 days of retention and full fixed pay over 48 months when a qualifying condition is documented (listed serious illness with current certification, L. 68/99 certified disability, or certified related life-saving therapy). Ordinary and special episodes both count toward the same window. Without eligibility, ordinary 609/502 applies. The Art. 22 XIII fixed-term contract-length limits remain outside this band.
    
    Quattordicesima (art. 68, p. 142): it accrues from January to December and is paid by 25 March of the next year. Its run is PayrollRun.fourteenth(year, 12); in a yearly plan the payment day must be stated in CompetenceYearPlan.payment_dates (25 March of the next year), since the engine pays an extra month without a stated day in the month its accrual ends. A worker who leaves in January or February is also owed the whole quattordicesima of the year before, as that run.
    
    Category: levels A1 and A2 are quadri (art. 21). The agreement never says operai or impiegati: for levels F to B the caller states the category, and without it the engine takes its usual rate and gives a notice.
    
    Later agreements: taken in are the public, signed ones that change a pay amount of the national text. Left out are the yearly commercial plans (art. 70, confidential) and the agreements on the delivery network of 16 July 2024, 3 December 2024 and 20 March 2025, which add allowances of their own and a 39-hour week for couriers.
    
    Pension fund, limits: the agreement also covers companies of the group (p. 8), and some of their workers are in the ordinary INPS fund, not in the ex IPOST one (INPS msg. 3635/2019, note 2). The rates of this file are those of Poste Italiane S.p.A.: for a worker in the ordinary fund they can be wrong. The 0.40% of assistance counts the contingenza in the fixed pay: INPS circ. 35/2011 par. 3 does not name it, so at level C it may be 1.53 euro a month too much.
    
    EDR (elemento distintivo della retribuzione): art. 65 I puts it in the monthly base pay 'ove spettante', art. 63 keeps it 'in godimento' and not absorbed on a promotion, arts. 67-68 put it in the 13th and 14th and art. 78 in the TFR; no clause sets an amount or the cohort, which is that of the workers in service before the privatisation. The worker who holds it states it as IndividualElement(code='edr', monthly=<amount in godimento>, absorbable=False, as_of=None, extra_months=True, tfr_relevant=True); a worker without one has none. Maintainer decision of 2026-12-06 (general criterion: a rare or historical case is stated through the closest existing input).
    
    INPS: the industria rates (Poste Italiane S.p.A., universal postal service) with the Fondo di quiescenza ex IPOST in place of the FPLD and the Fondo di solidarietà of the Gruppo Poste in place of the CIGO and CIGS. IVS 23.80 employer and 8.85 worker on the pay with the 18% uplift of the fixed pay without the contingenza (read as the IIS L. 724/1994 excludes, maintainer decision of 2026-12-06, open until a real payslip or UniEmens flow settles it), credit 0.35% and assistance 0.40% on 80% of the net fixed pay of the worker, no CUAF for the capogruppo, no TFR deduction of L. 297/1982 (parameters.special_pension_fund, INPS circ. 35/2011, msg. 3193/2020); fund 0.333 employer and 0.167 worker, permanent workers and apprentices only (parameters.solidarity_fund, INPS circ. 95/2015). Maintainer decision of 2026-12-06 (general criterion: statutory derivation of INPS rates without an item-by-item official source).
    
    RIA (retribuzione individuale di anzianità, art. 63): the balance in godimento of the workers in service before the privatisation, frozen, no new seniority accruing (no scatti for the others). The worker states it as IndividualElement(code='legacy_ria', monthly=<balance>, absorbable=False, as_of=None, extra_months=True, tfr_relevant=True): arts. 67-68 put it in the 13th and 14th, art. 78 in the TFR, and art. 63 does not absorb it on a promotion. The differentiated economic positions of the ex categorie (CCNL 26/11/1994) are stated the same way, absorbable=False: art. 63 absorbs them only on a promotion to a higher level or pay position, which the caller states by restating the balance with the new level, not on the increases of the minimo. Maintainer decision of 2026-12-06 (general criterion: a rare or historical case is stated through the closest existing input; non-absorbable is the worker-favourable reading of the promotion-only absorption).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/poste-italiane-k700.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/poste-italiane-k700.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/poste-italiane-k700.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/poste-italiane-k700.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/poste-italiane-k700/example.py"
```
