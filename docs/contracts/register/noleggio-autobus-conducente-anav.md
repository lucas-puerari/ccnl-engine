# Registro tecnico: CCNL Noleggio Autobus con Conducente (ANAV)

| | |
|---|---|
| **Codice CNEL** | `IC36` |
| **Settore** | Trasporti - Noleggio autobus con conducente |
| **Famiglia** | `trasporti-logistica` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2025-05-23 |
| **Lavoratori** | 2.987 |
| **Versione delle regole** | `1.0.0` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 7 su 87 |

[← Scheda del contratto](../noleggio-autobus-conducente-anav.md)

??? note "Firmatari"
    - ANAV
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

Semplificazioni documentate: 1. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 50 verified / 34 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-05-23 |
| **Ultimo controllo** | 2026-12-24 |
| **Ultimo aumento noto** | 2026-08-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | corrected |
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |

??? note "Controllo 2026-10-17: claude-opus-5-5"
    **Ambito:** The tabellari, contingenza and EDR of the eleven levels against the ANAV tables of the accordo of 6 October 2022, and the tranches and the EDR 2025 of the renewal of 23 May 2025.

    - Allegato n. 2 of the accordo of 6 October 2022, published by ANAV (text layer): the tabellare of October 2023, the contingenza and the EDR of the eleven levels move from assumed to verified (33 values). The signed CCNL scan (Allegato n. 5, p. 83) prints the same table at low resolution.
    - The renewal of 23 May 2025 prints only the increments at C2 (60 EUR from July 2025, 100 EUR from August 2026, EDR 2025 of 40 EUR), to reparametrise on the scale 100-200: the tranches and the EDR 2025 of each level are derived (33 values), with the increment rounded once, as the Allegato n. 2 of 2022 adds the aumento a regime in its last column (C4: 729,09 + 67,16 = 796,25, not the 796,26 of the three rounded tranches).
    - The ruleset names the renewal published by ANAV, the employer signatory: source_type contracting_party; the aggregator sources (redigo.info, kitech.it) are dropped.
    - Corrected: C4 2024-01-01: 796.26 -> 796.25; B2 2024-01-01: 1289.93 -> 1289.92; A1 2024-01-01: 1592.49 -> 1592.50; Q2 2024-01-01: 1592.49 -> 1592.50; Q1 2024-01-01: 1592.49 -> 1592.50.

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Articolo 48 - Tredicesima mensilità, comma 2 (p. 81): "il lavoratore non in prova avrà diritto a tanti dodicesimi dell'ammontare della tredicesima mensilità per quanti sono i mesi di servizio prestato. Le frazioni di mese non superiori ai 14 giorni non saranno calcolate, mentre saranno considerate come mese intero se superiori ai 14 giorni.". Added: more_than 14 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-01: claude-opus-5-5"
    **Ambito:** The una tantum of the renewal of 23 May 2025 (p. 1, OCR).

    - Renewal of 23 May 2025, p. 1: 600 EUR at C2 in two installments (June 2025, January 2026) for 1 January 2024 to 31 May 2025, staff in service on 23 May 2025, months with more than 15 days, part time by hours, outside the TFR: parameters.una_tantum[UT_2025].

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 33 values found verbatim on the cited pages and marked verified; 3 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** Una Tantum of the signed renewal, PDF p. 1.

    - Confirmed the C2 installments, service-on-signing condition, proportional service and part time, and TFR and Priamo exclusions; narrowed the obsolete exclusion note to the unmodelled effective-work-months condition.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 47 (seniority) and Art. 21 c. 9-10 (apprentice pay and credit) of the renewal of 6 October 2022, against the renewal of 23 May 2025.

    - Read Art. 47 and Art. 21 on the page images: the nine amounts match the file; apprentices take no increment and the whole apprenticeship counts on continuation. Re-sourced the amounts, set the apprentice amount to zero with full credit, closed seniority_from_ic35 and apprentice_seniority, and recorded the c. 3 anticipation and c. 5 promotion rules, which the engine does not apply.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Allegato n. 5 (ott-23 column) and Art. 70 b) of the renewal of 6 October 2022, against the table before July 2025.

    - The eleven values from 1 January 2024 were already taken from the ANAV circular, not back-calculated: the limitation was stale and is closed. The signed annex prints C4 796,26 against the circular's 796,25; the file follows the annex.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256, read from the OCR of the page where the PDF is scanned.

    - Applied: work_rules.parental_hourly.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[2:holiday], bands[3:rest_day], bands[4:sunday], bands[5:night_shift].
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: work/role/rate not applicable (guardiano notturno); travel: kind bands applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The una tantum of the renewal of 23 May 2025: months, part time, taxation.

    - Renewal of 23 May 2025 (scanned, PDF p. 1): 600 euro at C2 by the 100-200 scale, two installments in June 2025 and January 2026, in proportion to the months of effective work from January 2024 to May 2025 and to the part-time hours of the individual contract; outside every institute, the TFR and the Fondo Priamo.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The pay of the apprentices: percentage or level.

    - Art. 21 (CCNL 6 October 2022, scanned, PDF p. 32): the apprentice is hired at the access level of the profile with the full retribuzione tabellare, contingenza and EDR; the percentage periods 85/90/95% in the data had no source and are replaced by 100% for the whole apprenticeship. The renewal of 23 May 2025 does not touch art. 21.
    - The fixed allowances (contingenza, EDR, EDR of the renewal, function allowance) state apprenticeship_pct_relevant true: with the 100% track the flag changes no amount; art. 21 lists the contingenza and the EDR in the apprentice pay.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: work/role/rate not applicable (guardiano notturno); bands[2:holiday]: the bundle already has a holiday band; bands[3:rest_day]: the bundle already has a rest_day band; bands[4:sunday]: the bundle already has a sunday band; bands[5:night_shift]: the bundle already has a night_shift band; travel: kind bands applied by hand.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** The indennità di funzione of the quadri against the signed text, page image.

    - The Q1 and Q2 amounts (67, 51) were read from an aggregator: now from the signed text.
    - A decorrere dalla data di attribuzione della qualifica di quadro Q1 e Q2, ai lavoratori interessati viene corrisposta una indennità di funzione rispettivamente nella misura di € 67,00 e € 51 lorde mensili. Tale indennità è utile ai soli fini del computo del trattamento di fine rapporto, della 13° mensilità e della 14° mensilità.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Art. 46 c. 2 and art. 26 against the page images.

    - Every worker was divided by 173: custodians and car drivers take 191 and 182.
    - HOURLY DIVISOR (art. 46 c. 2, https://anav.it/wp-content/uploads/2023/01/contratto.noleggio.anav-FILT-CGIL_06.10.2022.pdf, sha256 d42285732f2b7918d8672b53ac57a50f46887c14c586b44d0f7fbcb97ba2bfa9, PDF p. 62, read on the page image): 'La retribuzione oraria si ottiene dividendo gli elementi mensili della retribuzione per: 191 per il personale di custodia - guardiani notturni; 182 per il personale conducente di auto; 173 per il personale a 40 ore settimanali.' The divisor follows the full-time week of art. 26 (PDF p. 42: 44 hours for custodians and night guards, 40 with promiscuous duties, 42 for car drivers), read from Employment.full_time_weekly_hours (time_supplements.week_divisors): 191 at 44 hours, 182 at 42, 173 otherwise. Maintainer decision of 2026-12-07 (general criteria: worker-favourable reading, ask the caller the least): a custodian with promiscuous duties works 40 hours and takes 173, and an employment that does not state its week takes 173, the divisor that pays more.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Art. 47 against the page image.

    - The increment ran from the month after the biennium and a promotion repriced the matured increments.
    - SENIORITY (art. 47, https://anav.it/wp-content/uploads/2023/01/contratto.noleggio.anav-FILT-CGIL_06.10.2022.pdf, sha256 d42285732f2b7918d8672b53ac57a50f46887c14c586b44d0f7fbcb97ba2bfa9, PDF p. 63, read on the page image): nine biennial increments (c. 1, 4), from the first day of the month after the biennium (c. 2), or of its own month when 'i giorni nel mese in cui si compie il biennio di servizio - oltre il termine di compimento del biennio stesso - siano superiori a 15' (c. 3, seniority_increments.mid_month_days); on a promotion 'il dipendente mantiene l'importo in cifra fissa degli aumenti maturati nel livello di provenienza' and the fraction of biennium in progress counts (c. 5): the engine keeps the matured increments at the amounts of the level of origin (SeniorityFact.promotion) and prices the later ones at the new level (on_promotion.kept_fixed).

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Ordinary INPS-recognised sickness, art. 39, signed PDF pp. 52-54; 2025 renewal checked for changes.

    - Independently OCRed the signed scan and checked the extracted text via pdftotext: twelve months in 36, full net pay for six months then half for six for all employees, INPS deducted. Requested post-comporto unpaid leave is not encodable as ordinary pay.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The termination notice of art. 40, from a proposal by gpt-6-sol on the signed CCNL of 2022 and the renewal of 2025.

    - The four level groups, the halving and the start match the page image of p. 54; the 2025 renewal keeps art. 40.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The pay an unpaid absence divides, apart from the base of the overtime premiums.

    - Art. 46 c. 3 (p. 62, page image) divides "gli elementi mensili della retribuzione" by 26; the quota of an absence took the base of the overtime premiums (art. 28, the retribuzione individuale). The EDR of 1992 and the EDR 2025 are now in; the allowance of the quadri stays out for its own clause (p. 60).
    - C2 with increments, one day in March 2026: 69.51 before, 71.45 now.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The months the quattordicesima accrues over, its pay and its day of payment, Art. 49 c. 2 - Quattordicesima mensilità, p. 64 (page image).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.
    - The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June.
    - Added the day of payment of the same clause, by 15 July: a year plan paid it in June.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** Blind reading of the clause by a separate model on the OCR text of p. 64 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the clause names the twelve months, 1 July to 30 June.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.
    - Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same.
    - MATCH: paid by 15 July.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q1` | Livello Q1 (quadro) | € 1,831.31 | 2026-08-01 |
| `Q2` | Livello Q2 (quadro) | € 1,831.31 | 2026-08-01 |
| `A1` | Livello A1 | € 1,831.31 | 2026-08-01 |
| `A2` | Livello A2 | € 1,721.42 | 2026-08-01 |
| `B1` | Livello B1 | € 1,556.61 | 2026-08-01 |
| `B2` | Livello B2 | € 1,483.35 | 2026-08-01 |
| `B3` | Livello B3 | € 1,419.26 | 2026-08-01 |
| `C1` | Livello C1 | € 1,391.79 | 2026-08-01 |
| `C2` | Livello C2 | € 1,226.97 | 2026-08-01 |
| `C3` | Livello C3 | € 1,144.55 | 2026-08-01 |
| `C4` | Livello C4 | € 915.65 | 2026-08-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "noleggio-autobus-conducente-anav/una_tantum_effective_work_months · una_tantum · effetto sugli importi: yes · chiuso con una fonte"
    UNA TANTUM 2025: the agreement counts months of effective work and re-proportions part time on the individual contract; the caller states the months lost as Employment.una_tantum_reduced_months (UnaTantum.period_reductions). Unstated, the installment is not paid and the decision is incomplete.

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved: UnaTantum.period_reductions with Employment.una_tantum_reduced_months (review of 2026-11-28).

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://anav.it/wp-content/uploads/2025/05/accordo-nazionale-di-rinnovo-del-ccnl-noleggio-autobus-con-conducente-e-le-relativie-attivita-correlate-23-maggio-2025.pdf | altro | 2025-05-23 | [↗](https://anav.it/wp-content/uploads/2025/05/accordo-nazionale-di-rinnovo-del-ccnl-noleggio-autobus-con-conducente-e-le-relativie-attivita-correlate-23-maggio-2025.pdf) |
| https://anav.it/wp-content/uploads/2022/10/aumentoretributivonoleggio-07102022.pdf | tabella_retributiva | 2022-10-06 | [↗](https://anav.it/wp-content/uploads/2022/10/aumentoretributivonoleggio-07102022.pdf) |
| https://www.redigo.info/2025/05/27/ccnl-noleggio-autobus-con-conducente-laccordo-di-rinnovo-2024-2026/ | altro | 2025-05-23 | [↗](https://www.redigo.info/2025/05/27/ccnl-noleggio-autobus-con-conducente-laccordo-di-rinnovo-2024-2026/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=548 | tabella_retributiva | 2025-05-23 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=548) |

??? note "Note di copertura"
    Ordinary INPS-recognised sickness uses 30-day approximations for contractual months. Requested post-comporto unpaid leave of up to four months (eight in listed severe cases) is not modelled; employment protection cannot be extended separately from pay in the sickness schema.
    
    SALARY MODEL: split. base_salary = retribuzione tabellare; fixed_allowances per level: CONTINGENZA (frozen) + EDR (10.33, frozen since Protocollo 1992) + EDR_RINNOVO (new EDR from 2025-07-01, per level, 14 mensilita) + INDENNITA_FUNZIONE (Q1=67.00, Q2=51.00 only).
    
    SALARY TABLE: 2024-2026 contract signed 23/05/2025, validity 01/01/2024-31/12/2026. Two salary tranches: T1 from 01/07/2025 (+60 EUR at C2, riparametrate), T2 from 01/08/2026 (+100 EUR at C2, riparametrate). New EDR (EDR_RINNOVO) introduced from 01/07/2025: 40.00 EUR at C2, riparametrate per level, paid for 14 mensilita.
    
    TABLE BEFORE JULY 2025: the retribuzione tabellare from 1 January 2024 to 30 June 2025 is the ott-23 column of Allegato n. 5 of the signed renewal of 6 October 2022 (p. 83, read on the page image), the last increase of Art. 70 b) (p. 75); the renewal of 23 May 2025 raises the table only from July 2025 and pays January 2024-May 2025 as una tantum. C4 is 796,26 as in the signed annex (the ANAV circular of 7 October 2022 prints 796,25).
    
    SENIORITY (Art. 47 of the signed renewal of 6 October 2022, CNEL 154242, pp. 79-80, kept by the renewal of 23 May 2025): an increment for every two years of service, up to nine, Q1, Q2 and A1 33,10, A2 32,19, B1 30,36, B2 29,57, B3 29,39, C1 29,23, C2 27,17, C3 26,61, C4 25,35; paid from the month after the biennium (c. 2). The amounts were first taken from the IC35 tables, which print the same figures.
    
    HOURLY DIVISOR: 173, consistent with 40h/week x 52/12 = 173.33 convention; ADDITIONAL MONTHS: 14 (tredicesima + quattordicesima).
    
    TAX SECTOR: terziario (same classification as IC35 autorimesse; bus rental companies fall under ATECO division 49 which uses terziario INPS rates).
    
    OVERTIME: art. 28 c. 4 points 1-4 (25%, 50%, 65%, 75%) on the retribuzione individuale of art. 46, OCR of PDF p. 45 (review of 2026-12-04).
    
    SALARY TABLES: the minimums of October 2023 are those of the signed CCNL of 6 October 2022 (allegato 5, PDF p. 83; the same column of ANAV's Allegato n. 2 of 7 October 2022); the renewal of 23 May 2025 (ANAV, signed, pp. 1-2) adds 60 EUR at C2 from July 2025 and 100 EUR from August 2026, re-proportioned by the parameters (100/134 for C4 and so on). The agreement does not state the rounding of the re-proportioned amounts: the file rounds the whole increase once, as the 2022 Allegato n. 2 adds the aumento a regime to the old tabellare (a cent may differ from rounding each tranche, e.g. C4 915,65 against 915,66).
    
    APPRENTICE SENIORITY (Art. 21 c. 9-10, p. 37): the apprentice pay lists 'la retribuzione tabellare, l'ex indennità di contingenza + e.d.r.' and named allowances, no increment; on continuation 'l'intero periodo di apprendistato professionalizzante è utile [...] ai fini degli aumenti periodici di anzianità'. apprentice_amount 0 during the apprenticeship and apprenticeship_credit_share 1 after it.
    
    TERMINATION NOTICE (art. 40 of the CCNL of 6 October 2022, unchanged by the 2025 renewal): Q1, Q2, A1 4 months; A2, B1 3; B2, B3, C1 2; C2, C3, C4 15 days; at any service; resignation at half (7.5 days rounded down to 7); from the day of the communication.
    
    SENIORITY (art. 47, https://anav.it/wp-content/uploads/2023/01/contratto.noleggio.anav-FILT-CGIL_06.10.2022.pdf, sha256 d42285732f2b7918d8672b53ac57a50f46887c14c586b44d0f7fbcb97ba2bfa9, PDF p. 63, read on the page image): nine biennial increments (c. 1, 4), from the first day of the month after the biennium (c. 2), or of its own month when 'i giorni nel mese in cui si compie il biennio di servizio - oltre il termine di compimento del biennio stesso - siano superiori a 15' (c. 3, seniority_increments.step_start.default); on a promotion 'il dipendente mantiene l'importo in cifra fissa degli aumenti maturati nel livello di provenienza' and the fraction of biennium in progress counts (c. 5): the engine keeps the matured increments at the amounts of the level of origin (SeniorityFact.promotion) and prices the later ones at the new level (on_promotion.kept_fixed).
    
    HOURLY DIVISOR (art. 46 c. 2, https://anav.it/wp-content/uploads/2023/01/contratto.noleggio.anav-FILT-CGIL_06.10.2022.pdf, sha256 d42285732f2b7918d8672b53ac57a50f46887c14c586b44d0f7fbcb97ba2bfa9, PDF p. 62, read on the page image): 'La retribuzione oraria si ottiene dividendo gli elementi mensili della retribuzione per: 191 per il personale di custodia - guardiani notturni; 182 per il personale conducente di auto; 173 per il personale a 40 ore settimanali.' The divisor follows the full-time week of art. 26 (PDF p. 42: 44 hours for custodians and night guards, 40 with promiscuous duties, 42 for car drivers), read from Employment.full_time_weekly_hours (time_supplements.week_divisors): 191 at 44 hours, 182 at 42, 173 otherwise. Maintainer decision of 2026-12-07 (general criteria: worker-favourable reading, ask the caller the least): a custodian with promiscuous duties works 40 hours and takes 173, and an employment that does not state its week takes 173, the divisor that pays more.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/noleggio-autobus-conducente-anav.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/noleggio-autobus-conducente-anav.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/noleggio-autobus-conducente-anav.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/noleggio-autobus-conducente-anav.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/noleggio-autobus-conducente-anav/example.py"
```
