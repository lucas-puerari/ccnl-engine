# Registro tecnico: CCNL Materiali da Costruzione PMI — Lapidei (CONFAPI ANIEM)

| | |
|---|---|
| **Codice CNEL** | `F020` |
| **Settore** | Industria materiali da costruzione — Lapidei piccola industria |
| **Famiglia** | `materiali-estrattive` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2026-11-25 |
| **Lavoratori** | 12.342 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 17 su 133 |

[← Scheda del contratto](../materiali-costruzione-lapidei-confapi.md)

??? note "Firmatari"
    - CONFAPI ANIEM
    - FILLEA-CGIL
    - FENEAL-UIL
    - FILCA-CISL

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
| **Provenienza delle regole** | 101 verified / 9 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-11-25 |
| **Ultimo controllo** | 2026-12-29 |
| **Ultimo aumento noto** | 2027-10-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-09 | claude-opus-5-5 (ai) | corrected |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-29 | claude-opus-5-6 (ai) | corrected |

??? note "Controllo 2026-10-17: claude-opus-5-5"
    **Ambito:** The minimi of the eight Lapidei levels against the testo definitivo of 9 September 2025.

    - 40 minimi (eight levels, April 2019, September 2020, February 2021, January 2022 and January 2025) are printed in Art. 25 (PDF p. 96) and in the tables of Allegato V (PDF pp. 219-220): verified.
    - 8 minimi of 1 January 2024 are not printed: the verbale of 25 January 2024 (Allegato V, PDF p. 219) prints the totals at 31 December 2023 and the increments; the minimo is the total plus the increment less the EDR (and the superminimo collettivo of level 8). Derived; every one matches the file.
    - The table of the verbale prints level 6 'a regime' at 1.935,75, the Art. 25 table at 1.935,76 (1.925,43 + 10,33): a one-cent misprint of the verbale; the file follows Art. 25.
    - The ruleset now names its source, the testo definitivo published by FENEAL-UIL, a signatory: source_type contracting_party instead of estimated.

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 28 - Tredicesima mensilità (o gratifica natalizia) (p. 103): "Nel caso di inizio o cessazione del rapporto durante il corso dell'anno, l'impiegato avrà diritto a tanti dodicesimi dell'ammontare della tredicesima mensilità per quanti sono i mesi interi di servizio prestato presso l'azienda. La frazione di mese superiore ai 15 giorni va considerata a questi effetti come mese intero.". Match: more_than 15.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Parental indemnity supplement, Art. 52 - Genitorialità, PDF p. 151.

    - Added work_rules.insured_absence.parental: 0.5 up to 90 eligible days.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** The parental leave clause against the CCNL top-up encoding, by a separate model session.

    - Confirmed the rate and the cap of the clause.
    - Corrected: the counter of the days already topped up holds only the earlier leave events (documented and tested); the hourly leave, the pay base and the three months read as 90 days are recorded as limitation parental_top_up_scope.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** INPS circular 76/2022 p. 7 CIGO activity rates and apprentices.

    - Stone-working operai owe 3.30% CIGO rather than the general industry share.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** Art. 52 hourly parental leave and supplement, PDF pp. 150–151.

    - Art. 52 permits hourly parental leave on p. 150 and supplements the 30% indemnity to 50% from 1 July 2025 on p. 151; it does not print an hourly quota.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:holiday_compensatory_rest], bands[3:night_shift], bands[4:day_shift].
    - Left out: travel: kind share applied by hand.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Fondapi contractual contribution, Fondapi rates, EDR and collective superminimo by level, seniority increments: quotes located in the cited file by sha256 and page, values read against the quotes.

    - 39 values checked against the CCNL text of 9 September 2025: all equal to the bundle.
    - The contractual Fondapi contribution runs from 1 January 2022 (art. 39 c. 1); the bundle periods start in 2026, inside the window.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:holiday]: the bundle already has a holiday band; bands[2:holiday_compensatory_rest]: the bundle already has a holiday_compensatory_rest band; bands[3:night_shift]: the bundle already has a night_shift band; bands[4:day_shift]: the bundle already has a day_shift band; travel: kind share applied by hand.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Whether the hours of the supplements are paid on top of the monthly pay, against the signed text.

    - 4 bands had no hours_paid_apart.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** Art. 39 (Fondapi contractual contribution) and art. 52 (parental top-up) of the testo definitivo of 9 September 2025, with art. 24 (hourly quota), the nota a verbale on the Sunday holidays and art. 51, and the Fondapi circolari of 31 January 2022 and 2026, for the limitations contractual_fund_partial and parental_top_up_scope.

    - Art. 39 sets a 'contributo mensile': no amount on the extra months, as modelled. No source rules a partial month or part time: closed by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading), the full monthly amount; limitation contractual_fund_partial removed.
    - Art. 52: the pay base ('retribuzione stessa', the INPS base of the 30%), the hourly leave (regulated, priced over 174), the absorption of company treatments and the caller's count of earlier topped-up days are settled by the text and recorded as a source note; the coverage note said the hourly leave took the half-day criterion, while parental_hourly.regulated already excludes it.
    - 'Tre mesi' as 90 days of leave: kept, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading).
    - Open: no daily quota of an absence in the CCNL, so the handler posts nothing; parental_top_up_scope narrowed to it.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** Art. 17 (flexibility), art. 19 (overtime, festivo and night, Lapidei table), art. 24 (hourly quota), art. 36 (trasferte, Disciplina Lapidei), art. 51 (sickness), art. 39 (Fondapi cohort) and art. 52 of the testo definitivo of 9 September 2025.

    - The file held no overtime band: added the art. 19 Lapidei rates (30%, 40% sixth day, 50% festivo, 50% night, 50% night festivo by absorption) and the art. 17 flexibility premium (10%, 15% from 1 July 2026).
    - No trasferta was modelled: added art. 36, 20% of the daily pay a day for a mission over 24 hours, out of the TFR; daily pay over 25 by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading).
    - No daily quota of an absence in the CCNL: monthly over 26 by maintainer decision of 2026-12-06, following the decision of 2026-12-05 for Legno-lapidei artigianato (the daily pay is the monthly pay over 26); the parental leave handler now posts, limitation parental_top_up_scope removed.
    - Art. 39 cohort 'in forza alla data dell'1.1.2022': every worker paid, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading).
    - No sickness rule was modelled: added art. 51 (100% net for 180 days, 50% to the 360th, 180 + 180 over 18 months, restart after 5 months, comporto 426 days over 30 months, serious illnesses +50%); the further half-pay days of a serious illness past day 360 are stated by the caller (rare case).

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of art. 69, Disciplina Lapidei, of the CCNL text signed on 9 September 2025.

    - Art. 69: the notice was not encoded; operai, intermedi and impiegati share the levels, so the bands name the category or the intermedio role.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: art. 19 (PDF pp. 81-82) and art. 21 (PDF p. 86), page images.

    - The overtime on the Sunday of who rests on another day was paid as festive overtime, 50%. Art. 21 says that for that worker 'la domenica viene considerata giorno lavorativo': 30% as on a weekday; at night the amount does not change.
    - The ordinary hours of that Sunday and of the day of rest had no rate and stopped the run: 12% and 50%.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The renewal of 25 November 2026 (22 pages, read on the page images) and its economic part of 23 October 2026 (4 pages): minimi of the lapidei, holidays, scatti, funds, parental leave, duration.

    - The minimi stopped at January 2025: October 2026, March 2027 and October 2027 are added. Level 5 was paid 120.00 a month too little from October 2026.
    - No step between January 2025 and September 2026 is missing: the printed 1,631.22 of level 8 holds EDR and superminimo.
    - The text of 23 October heads the March column '1/03/2027' for the increase and '1/3/2026' for the minimo; the text of 25 November prints 1/3/2027 for both.
    - Level 8 in March 2027 is printed 1,785.63, one cent less than the sum: kept as printed.
    - 4 October joins the holidays of art. 21.
    - The increases since January 2024 are measured for the 5% tax of L. 199/2025 art. 1 c. 7.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 16 and 24, Disciplina Lapidei, and the ferie of the text signed on 9 September 2025 (PDF pp. 75, 88 and 91, page images), on the quota of an absence.

    - A day of absence was 1/26 of the month, which no clause gives: it is 8/174, the hourly quota of art. 24 and the day of ferie of PDF p. 88.
    - Art. 51 is silent on the quota of a sick or injured day: it stays at 1/26, our reading. The other one is 8/174.
    - Art. 24 holds for the Disciplina Lapidei only: the Laterizi divide by the hours of the month, the operai of the Cemento by the same with 174/175 (PDF pp. 92 and 95), and this file does not hold them.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The pay an unpaid absence divides, apart from the base of the overtime premiums.

    - Art. 24 (PDF p. 91, page image) divides "gli elementi mensilizzati della retribuzione" by 174. The quota of an absence took the base of the overtime premiums (art. 19, PDF p. 82), which lists its elements and has no EDR. It now holds every monthly element.
    - Level 5 with five increments, one day in March 2026: 94.70 before, 95.18 now.

??? note "Controllo 2026-12-29: claude-opus-5-6"
    **Ambito:** The parental leave clause of the renewal of 25 November 2026 in force from 1 January 2027.

    - Art. 52 (PDF p. 12, page image): from 1 January 2027 the indemnity of the law is topped up to 100% for up to six months, the months at 80% included. The file kept the 50% for three months, on the 30% only.
    - Ten days at 30% on a daily base of 86.67 in January 2027: top-up 173.33 before, 606.67 now.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1` | Livello 1 — Lavoratori con funzioni direttive apicali e autonomia decisionale (quadri, dirigenti) | € 3,166.05 | 2027-10-01 |
| `2` | Livello 2 — Lavoratori con responsabilità di unità organizzativa (responsabili amministrazione/produzione) | € 2,921.07 | 2027-10-01 |
| `3` | Livello 3 — Lavoratori di concetto e coordinamento (responsabili uffici, capi reparto/impianto) | € 2,474.16 | 2027-10-01 |
| `4` | Livello 4 — Lavoratori con rilevante preparazione tecnico-pratica (capi linea, tecnici specializzati) | € 2,353.90 | 2027-10-01 |
| `5` | Livello 5 — Lavoratori specializzati (caposquadra, escavatoristi, scalpellini artistici) | € 2,254.85 | 2027-10-01 |
| `6` | Livello 6 — Lavoratori qualificati con capacità tecnico-pratiche (minatori, scalpellini, gruisti) | € 2,151.31 | 2027-10-01 |
| `7` | Livello 7 — Lavoratori con normali capacità (cavatori, operai di cantiere, addetti linee produzione) | € 2,021.65 | 2027-10-01 |
| `8` | Livello 8 — Lavoratori addetti a mansioni semplici (pulizie, manovalanza, prima assunzione) | € 1,789.61 | 2027-10-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: Art. 8 professional apprenticeship models the Lapidei pay level; it does not retain the separate classification when pay is already at destination. The contribution-net ceiling is modeled at destination pay and after conversion, not against a separate lower classification. Include recognized prior apprenticeship in months_elapsed and state the actual shortened training_ends_on, if applicable. Dual apprenticeship is not modeled.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.fenealuil.it/wp-content/uploads/2026/02/CCNL_MaterialiCostruzione_testo-completo.pdf | associazione | 2025-09-09 | [↗](https://www.fenealuil.it/wp-content/uploads/2026/02/CCNL_MaterialiCostruzione_testo-completo.pdf) |
| Ipotesi di accordo sulla parte economica del CCNL Materiali da costruzione PMI, 23 ottobre 2026 (CONFAPI ANIEM, FENEALUIL, FILCA, FILLEA) | associazione | 2026-10-23 | [↗](https://www.fenealuil.it/wp-content/uploads/2026/10/VERBALE-DI-ACCORDO-rinnovo-ccnl-Materiali-14.10.26.pdf) |
| Ipotesi di accordo per il rinnovo del CCNL Materiali da costruzione PMI (lapidei, laterizi, cemento), 25 novembre 2026 (CONFAPI ANIEM, FENEALUIL, FILCA, FILLEA), scansione firmata | associazione | 2026-11-25 | [↗](https://www.filleacgil.net/images/DAL-2024/MATERIALI_dipartimento/MATERIALI/ALL.1_DEF_ACCORDO_rinnovo_ccnl_Materiali_25nov2026.pdf) |

??? note "Note di copertura"
    SCOPE: Lapidei subsector only. Laterizi and Cemento subsectors have different level codes and salary structures; not modelled in this file.
    
    SALARY MODEL: split. Art. 25 Lapidei: contingenza congelata e conglobata nei minimi (Minimo = paga base + contingenza frozen). fixed_allowances: EDR 10.33 EUR (tutti i livelli) and supermin.coll 7.75 EUR (livello 8 only).
    
    SALARY HISTORY: Allegato V (accordo 25.1.2024) and art. 25 Lapidei: 1.4.2019, 1.9.2020, 1.2.2021, 1.1.2022, 1.1.2024, 1.1.2025. Renewal of 23 October and 25 November 2026: 1.10.2026, 1.3.2027, 1.10.2027. Its tables print the minimo with contingenza, EDR and (level 8) the superminimo collettivo: 1,631.22 on 30 September 2026 is the 1,613.14 of January 2025 plus 10.33 plus 7.75, no other increase.
    
    HOURLY DIVISOR: 174. Art. 24 Disciplina Lapidei: 'Le quote orarie degli elementi mensilizzati della retribuzione si ottengono dividendo gli elementi stessi per 174'.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Art. 73 Disciplina Lapidei: gratifica natalizia annuale pari a una mensilita'.
    
    SENIORITY: 5 scatti biennali (cadence 24 months). Art. 26 Lapidei: importi fissi calcolati al 5% dei minimi 1980 e trasformati in cifra fissa. Amounts: L1=12.76, L2=11.83, L3=10.14, L4=9.60, L5=8.99, L6=8.31, L7=7.57, L8=6.76.
    
    SIGNATORIES: CONFAPI ANIEM + FILLEA-CGIL + FENEAL-UIL + FILCA-CISL. Testo definitivo of 9 September 2025 (1.7.2022-30.6.2025); renewal of 25 November 2026, 1.7.2025-30.6.2028 (art. 89), which contains the economic part of 23 October 2026. Both texts are titled 'ipotesi di accordo'; no ratification is asked for in them.
    
    Art. 32 of the cached materials-construction PDF (pp. 112–114) awards cemento workers a non-recurring seniority payment: operai one listed monthly pay at 15 years, intermedi five-sixths at 15 and 23 years, and clerical staff/managers one month at 15 and 23 years. This agreement file covers lapidei only; these cemento terms must not be applied to its levels.
    
    TERMINATION NOTICE: art. 69, Disciplina Lapidei. Operai one week (40 hours at the hourly quota with extra-month ratei), prorated by the unworked calendar days for partial notice; intermedi (Employment.roles intermedio, asked at levels 3 to 6) by level and service, from the middle or the end of the month, halved on resignation; impiegati and quadri by level and service, for either cause. The levels hold every category, so Employment.category is asked. Service before the intermedio qualification counts 50%: state the seniority start that weighting gives. The impiegato may ask to halve a resignation notice: the engine keeps the full term.
    
    OVERTIME AND TRASFERTA (https://www.fenealuil.it/wp-content/uploads/2026/02/CCNL_MaterialiCostruzione_testo-completo.pdf, sha256 8b7e20601ddae6799292bc6bee96054cdbf136682357837200e823bfac8b983f): art. 19 (PDF pp. 81-82) pays the lapidei 30% on the hours beyond 40 a week, 40% on the sixth day, 50% on a festivo (Sunday, compensatory rest day, holidays; not the Sunday of who rests on another day, a working day for art. 21, PDF p. 86), 50% at night (22-6) and, the higher absorbing the lower, 50% at night on a festivo, on the hourly quota of art. 24 (174); art. 17 (p. 80) pays the hours of a flexible schedule beyond the normal week 10%, 15% from 1 July 2026. Art. 36 and its Disciplina Lapidei (pp. 116-117) pay a mission of more than 24 hours 20% of the daily pay a day, out of the pay to every effect. Ordinary travel hours are paid up to eight per day with all pay elements, including the EDR (p. 116). Laterizi clerical supplements and Cemento expense and overnight terms do not apply to the Lapidei levels; the daily pay is the monthly over 25 by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading). The daily quota of an absence is the monthly pay over 26, by maintainer decision of 2026-12-06, following the decision of 2026-12-05 for Legno-lapidei artigianato (the daily pay is the monthly pay over 26).
    
    SICKNESS (art. 51, PDF pp. 145-147): modelled as sickness_rules, 100% of the net pay for 180 days and 50% for 180 more, within 180 + 180 days over 18 months for several illnesses, anew after 5 months of work; comporto 14 months over 30; serious illnesses +50% (comporto 639 days, full pay 270). The half-pay days a serious illness adds past the 360th day of the chain (the text raises the treatment periods by 50%: 270 at half pay) are a rare case the engine does not count: by the maintainer decision of 2026-12-06 (general criterion: rare cases stated by the caller), the caller states them as an individual element.
    
    The Fondapi contractual contribution of art. 39 c. 1 (PDF p. 123: 'a carico del datore di lavoro un contributo mensile di euro 5 (riparametrati su base 100) da versare al Fondo Fondapi per ogni lavoratore in forza alla data dell'1.1.2022') is a monthly amount: it is owed for each month, not for each monthly payment, so an extra-month run pays none. Neither art. 39, nor the Fondapi circolare for the materiali da costruzione (31 January 2022, pp. 1-4), nor the circolare operativa 2026 (PDF p. 33) states a rule for a partly employed month or a part-time worker. By maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): a partly employed month and a part-time worker owe the full monthly amount of the level, the reading that does not cut the contractual adhesion of the worker; the engine pays it on every run that pays the month (at level 1, 10,50 a month against a share by days or hours). Art. 39 names the workers 'in forza alla data dell'1.1.2022': by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading), the engine pays the contribution for every worker, hired before or after that date, as the Fondapi circolari apply it.
    
    PARENTAL TOP-UP, WHAT ART. 52 SETTLES (PDF pp. 150-151, https://www.fenealuil.it/wp-content/uploads/2026/02/CCNL_MaterialiCostruzione_testo-completo.pdf, sha256 8b7e20601ddae6799292bc6bee96054cdbf136682357837200e823bfac8b983f): the 50% is of 'la retribuzione stessa', the retribuzione of the 30% indemnity, so the top-up is taken on the INPS daily base of art. 23 D.Lgs. 151/2001 that the 30% is paid on; only the leave of art. 32 c. 1 a) and b) at the 30% rate qualifies ('esclusi i periodi in cui è prevista dalla legge un'indennità superiore al 30%'), from 1 July 2025. The leave by the hour is regulated by the CCNL ('può essere frazionata anche in unità orarie'): a day of leave is the average daily hours, without the half-day criterion of art. 32 c. 1-ter, and the hours are priced at the hourly quota, the monthly elements over 174 (art. 24, p. 91). 'Le aziende non sono tenute al cumulo delle eventuali previdenze aziendali con quelle previste dal presente articolo e pertanto è in loro facoltà di assorbire fino a concorrenza il trattamento aziendale' (p. 150) lets the employer absorb its own treatment into the CCNL one, which the engine pays in full: a company treatment is not an input. The days topped up by earlier leave events are a caller fact (ParentalLeaveEvent.topped_up_days_before), like the INPS counters of the leave (ParentalLeaveEvent.taken). 'Per un periodo non superiore a tre mesi nell'arco del periodo di assenza' is read, by maintainer decision of 2026-12-06 (general criterion: worker-favourable reading), as 90 days of leave, thirty a month as INPS counts the months of the parental leave: a leave taken in fractions keeps the whole cap, which three calendar months from the first topped-up day would cut.
    
    PARENTAL TOP-UP, DAILY QUOTA: art. 52 (PDF p. 151) tops up the 30% indemnity to 50%; the days of the leave are deducted and paid with the daily quota of the absences, the monthly pay over 26, by maintainer decision of 2026-12-06, following the decision of 2026-12-05 for Legno-lapidei artigianato (the daily pay is the monthly pay over 26).
    
    RENEWAL OF 2026, PARENTAL TOP-UP (art. 52, p. 12): from 1 January 2027 the indemnity of the law is topped up to 100% 'per un periodo non superiore a sei mesi', 'esclusi i periodi in cui è prevista dalla legge un'indennità pari al 100%': the 80% months qualify, a month the law pays nothing does not, and a single parent (art. 32 c. 1 c) stays out, the clause naming letters a) and b) only. The text does not say whether the days topped up at 50% before 2027 use up the six months: the run counts them, which can leave out only a parent under the income limit who takes more than six months. The 8 hours a month of permits to make up within the next month (same page, trial from 1 January 2027) do not change the pay and are not an input.
    
    RENEWAL OF 2026, NOT MODELLED (sha256 fd12fd85...): welfare of 100.00 in April 2027 and April 2028 for who is in force that month, whole for part-timers, no sum of the payslip (p. 21); 100.00 of the employer to Fondapi for a first hiring or a first enrolment in 2027 (p. 22); from 1 January 2028 the new amounts of the scatti, for those matured from then, and Fondapi at 2.50% (pp. 6-7, 10); the hours of flexibility not compensated within 12 months of the end of the year, paid with the overtime premium less the one already paid (art. 17, p. 4); the meeting of May 2027 on the IPCA-NEI (p. 22). The minimo of October 2026 may be paid with the pay of November 'in caso di difficoltà operative', with every item it moves (p. 21): the engine pays it in October.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/materiali-costruzione-lapidei-confapi.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/materiali-costruzione-lapidei-confapi.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/materiali-costruzione-lapidei-confapi.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/materiali-costruzione-lapidei-confapi.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/materiali-costruzione-lapidei-confapi/example.py"
```
