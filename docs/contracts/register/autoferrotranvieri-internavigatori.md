# Registro tecnico: CCNL Autoferrotranvieri e Internavigatori (Mobilita/TPL)

| | |
|---|---|
| **Codice CNEL** | `I022` |
| **Settore** | trasporti |
| **Famiglia** | `trasporti-logistica` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2024-12-11 |
| **Lavoratori** | 111.699 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 20 su 167 |

[← Scheda del contratto](../autoferrotranvieri-internavigatori.md)

??? note "Firmatari"
    - AGENS
    - ASSTRA
    - ANAV
    - FILT-CGIL
    - FIT-CISL
    - Uiltrasporti
    - Faisa-Cisal
    - UGL-FNA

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

Semplificazioni documentate: 0. Funzioni mancanti: 1. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 115 verified / 138 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-12-11 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-08-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The EDR 2024 of the renewal of 2024 and the AGENS circular Inf. 002/25 (text layer).

    - 'viene istituito un nuovo Elemento Distinto della Retribuzione (EDR 2024) nella misura di 40 euro lordi mensili al parametro 175 che verrà erogato per 14 mensilità': a permanent element paid 14 times a year, not 14 payments; the file set it to zero from May 2026.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 33 values found verbatim on the cited pages and marked verified; 75 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Fondo Priamo scheda 'I destinatari e i contributi' (PDF p. 2-3), against the research of a separate model session.

    - Added Fondo Priamo: 2% + 2% for members and the 6.80 monthly contractual contribution for every permanent worker.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (Apprendistato — trattamento retributivo, PDF p. 9): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant EDR_2024 = true: L’apprendista è assunto al parametro di accesso; l’EDR 2024 è riparametrato sulla scala parametrale, quindi segue il parametro di accesso e non quello finale; non è parte della retribuzione normale.
    - Clause: L’assunzione dell’apprendista avviene al parametro di accesso del profilo professionale al quale è finalizzata l’attività
formativa.
Agli apprendisti spettano gli istituti previsti dal contratto, in quanto applicabili, nonché, tra l’altro, per quanto concerne
il trattamento economico, la retribuzione tabellare, l’ex indennità di contingenza, il TDR, l’indennità di mensa.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** CCNL 23 luglio 1976, art. 16 (PDF p. 9), holidays falling on a Sunday.

    - The CCNL gives a rest day for a holiday on Sunday; by the maintainer's decision of 2026-11-29 the rest day adds to the statutory quota, it does not replace it: the civil holidays of L. 260/1949 art. 5 (25 April, 1 May, 2 June) on a Sunday stay paid a daily quota (CCNL absence divisor) and the rest day is not pay. Where the rest day cannot be given the CCNL pays a day instead: not modelled.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** The INPS position of the TPL companies: sector, solidarity fund, sickness, public ownership and the c.a. 3G; closes public_operator_inps_scheme.

    - The file read the terziario rates: FIS and CIGS of the terziario, maternity 0.24 and a 2.44 sickness for the impiegati too. The TPL companies are industria (c.s.c. 1.15.01, 1.15.03), outside the CIG, in the Fondo TPL at 0.50% at every headcount: the industria rates with the fund in place of CIGO and CIGS.
    - Sickness follows the industria since 2005 (L. 311/2004 art. 1 c. 148; circ. 102/2005): operai 2.22, impiegati none; D.L. 112/2008 art. 20 c. 1-bis and c. 2 leave no exemption for the employer-paid treatment nor for the public companies.
    - The c.a. 3G rate of circ. 134/2019 is a contribuzione correlata rate: the ordinary rates apply, by maintainer decision of 2026-12-06 (general criterion: closest existing input for a rare case).

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** Hourly base and divisor, overtime, night, holiday, rest-day and shift supplements: art. 15 of 1976, art. 11 of 1980, art. 3 of 2000, art. 14 of 1997, against the national compilation; renewals after 2013 searched.

    - The overtime bands (10, 15, 20%) were unverified and on the minimo tabellare: the text cumulates 10% overtime, 20% festivo and 10/15% night on the retribuzione normale with the ratei; no night, holiday or shift band existed.
    - The hourly base had no verified record: the engine derived no hourly rate and every time supplement was left to the caller.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** The trasferta of art. 20 (Federtrasporti/ASSTRA) and art. 20/B (ANAC/ANAV), with the AN 28 agosto 2001 amounts, against the national compilation; the AMTAB agreement of July 2017 (p. 59) still applies the 90% of the CCNL.

    - The file had no travel allowance: every trasferta was left to the caller.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Night, holiday, holiday-night and rest-day supplement bands, the night overtime bands and the hourly base, against the signed ipotesi 2015, accordo 2022 and intesa 2024 and the union compilations of 1989 and 2018.

    - The night rates were those of art. 11 of 1980 (10% in rotating shifts, 15% outside): the CCNL 17 giugno 1982 raised them from 1 January 1984 to 20% and 30% (Testo unico aggiornato p. 12; testo coordinato 2018 art. 81 c. 7, p. 100); the 2013 compilation cuts that point (p. 30). NOTTURNO 0.175 -> 0.35, NOTTURNO_TURNI 0.1166667 -> 0.2333333, FESTIVO_NOTTURNO 0.4083333 -> 0.5833333; new FESTIVO_NOTTURNO_TURNI 0.4666667 for rotating shift workers.
    - The night overtime bands carried the same error: OT_NOTTURNO_TURNI 0.20 -> 0.30, OT_NOTTURNO 0.25 -> 0.40, OT_FESTIVO_NOTTURNO_TURNI 0.40 -> 0.50, OT_FESTIVO_NOTTURNO 0.45 -> 0.60; status verified -> derived (unsigned compilation).
    - FESTIVO and RIPOSO (20%, rest day paid apart) confirmed against art. 81 c. 2, 6 and 9 of the testo coordinato 2018; still derived, no signed text restates the rate.
    - The hourly base included the EDR 2024 under the worker-favourable criterion; the signed intesa of 11 December 2024, p. 2, states it 'non rientra nella retribuzione normale' and already includes its incidence on every institute: EDR_2024 now in hourly_base_excluded.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Incidence of the EDR 2024 on every institute of the file; sources of the hourly base (art. 3 of 2000) and divisor (art. 15 of 1976); status of the overtime and supplement bands, against the CNEL I022 deposits 728 and 735, the signed intesa of 11 December 2024 and the accordo of 14 December 2004.

    - Intesa 11 December 2024, p. 2 (scanned image read): the EDR 2024 'non rientra nella retribuzione normale, è comprensivo dell'incidenza su tutti gli istituti diretti, indiretti e differiti di legge e di contratto e non è utile ai fini del trattamento di fine rapporto e della contribuzione del Fondo Priamo'. The file counted it in the daily quota of sickness and insured absences, the trasferta shares of the quota giornaliera della retribuzione normale and the quota of a holiday on Sunday: EDR_2024 now absence_relevant false on every level (paid whole through every insured absence, maternity and parental leave included: maintainer decision of 2026-12-06 (general criterion: worker-favourable reading), the text does not say whether the absent days lose their EDR share), bands_excluded on the ASSTRA road, rail and navigation trasferta, excluded on the Sunday holiday. It stays paid in the 13th and 14th months and out of the TFR and Priamo base (now sourced on the signed intesa, not only the AGENS circular).
    - The EDR description said it was paid March 2025 to April 2026 only: it is permanent (14 mensilità a year); description corrected on every level.
    - Residuals not fixed in data: the unused-leave and monetised-permit indemnities and the notice indemnity are measured on the whole monthly pay, so they still count the EDR (0.88 to 2.20 EUR a day on a 26th, par.100-250); an unpaid absence is deducted on the hourly base, which leaves the EDR out, so it is not deducted (same amounts a day).
    - The CNEL archive holds the typed ipotesi of 27 November 2000 (deposit 728, art. 3 c. 1) and the consolidated Testo unico 1976-1989 (deposit 735, art. 15 and art. 17 with the 1984 night raise); both agree with the 2013 compilation. The hourly base, the individual elements, the divisor 195 (new record) and the week divisors now cite them; no signed scan of art. 3 of 2000 or art. 15 of 1976 was found (CNEL, COTRAL, AMTS, FIT-CISL searched).
    - Status rule: #2178 set the night overtime and supplement bands to derived because their only source was an unsigned compilation, while OT_DIURNO and OT_FESTIVO stayed verified on the 2013 compilation. Authority is recorded by the document kind, the status says whether the value was checked against the cited location: the six overtime bands and NOTTURNO, NOTTURNO_TURNI, FESTIVO, FESTIVO_NOTTURNO and FESTIVO_NOTTURNO_TURNI are now verified on the CNEL deposit 735, art. 17. RIPOSO stays derived: paying the rest-day hours apart comes from the AN 25 luglio 1997 art. 14, read only in the 2013 compilation.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Trattamento integrativo of the intesa 11 December 2024 (p. 2 punto 3) and the incidence of the EDR 2024 on the leave and notice indemnities.

    - Intesa 11 December 2024, p. 2 punto 3 (scanned page read as image): 40 EUR a month conditional on the company agreement on the working time, 'erogato per 12 mesi', outside the retribuzione normale, its incidence on every institute included, out of the TFR; without the agreement 50% from 1 January 2026, convertible by the company parties into 2 paid days off. The file did not model it: added as TRATT_INTEGRATIVO (40) and TRATT_INTEGRATIVO_50 (20) on every level, chosen by the new employer option integrative_treatment (default no_agreement, the case the text pays without a stated agreement).
    - AGENS Inf. 003/25 All. 4, Tabella n. 1 (sha256 eb9da875...), cols. I and L: 40 'con accordo aziendale' and 20 'senza accordo aziendale' from gen-26 at every parametro: flat, not riparametrato.
    - 'Erogato per 12 mesi' read as 12 monthly payments a year with no end date: maintainer decision of 2026-12-06 (general criterion: worker-favourable reading); a single run of 12 months is the other reading.
    - EDR 2024 and the trattamento integrativo now leave the monthly pay of the leave settlement and the notice indemnity (indemnity_relevant false), per 'comprensivo dell'incidenza su tutti gli istituti diretti, indiretti e differiti di legge e di contratto'. Caveat for the maintainer: the notice indemnity (art. 2121 c.c.) and the pay of untaken leave (D.Lgs. 66/2003 art. 10) are statutory bases; the literal clause is applied, 22.86 to 57.14 EUR a month of EDR plus 40 or 20 of integrativo out of those bases. The file states no notice band (work_rules.notice) and no leave termination basis (leave_rules.termination): neither indemnity is computed for this CCNL today, so the flag takes effect only once they are sourced.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Priamo enrolment fee: the fund's nota informativa of 29 October 2026, scheda 'I costi' (PDF p. 9).

    - The enrolment fee of Priamo, 5.16 EUR of the employer and 5.16 of the worker, was not modelled.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The incidence clauses of the intesa of 11 December 2024 (p. 2), from what the file stores. Whether each is owed in a month wholly without pay.

    - EDR_2024: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 22.86 to 57.14 by level. The document is a scan: its clause on unpaid leave was not looked for.
    - TRATT_INTEGRATIVO: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 40.00. The document is a scan: its clause on unpaid leave was not looked for.
    - TRATT_INTEGRATIVO_50: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 20.00. The document is a scan: its clause on unpaid leave was not looked for.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 31; All. 3, Accordo 19 September 2005, art. 2 (ASSTRA); All. 4, Accordo 15 November 2005, arts. 2 and 3 and Addendum, arts. 2 and 3 (ANAV), PDF pp. 50, 69, 78-79, 81-82, on the page images: the pay of a work injury.

    - The agreements of 2005 (All. 3 and 4) bring the pay of a work injury to the one of the sickness for the whole absence: it was not in the file, and a work injury was paid the measures of the law alone.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The top-up of the compulsory maternity leave: Art. 8 - Trattamento di maternità, typed text.

    - The file had no maternity rule: the run paid the INPS indemnity alone, with the notice that the treatment of the CCNL was not modelled.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 76: a day is one thirtieth of the normal monthly pay; R.D. 148/1931 annex A art. 21 withholds the pay for the length of an unjustified absence. Charging one thirtieth for each missed working day, and nothing for the rest days around it, is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `250` | Parameter 250 — senior officials / executive managers | € 2,657.09 | 2026-08-01 |
| `230` | Parameter 230 — officials / principal inspectors | € 2,470.97 | 2026-08-01 |
| `210` | Parameter 210 — operations coordinators | € 2,254.23 | 2026-08-01 |
| `205` | Parameter 205 — senior supervisors | € 2,213.96 | 2026-08-01 |
| `202` | Parameter 202 — operations supervisors | € 2,189.81 | 2026-08-01 |
| `193` | Parameter 193 — operations staff / station masters | € 2,113.32 | 2026-08-01 |
| `190` | Parameter 190 — principal coordinators | € 2,089.14 | 2026-08-01 |
| `188` | Parameter 188 — senior coordinators | € 2,071.18 | 2026-08-01 |
| `183` | Parameter 183 — coordinating agents | € 2,030.87 | 2026-08-01 |
| `180` | Parameter 180 — agents with coordination functions | € 2,005.84 | 2026-08-01 |
| `178` | Parameter 178 — senior clerks | € 1,989.72 | 2026-08-01 |
| `175` | Parameter 175 — office clerks / qualified agents | € 1,965.57 | 2026-08-01 |
| `170` | Parameter 170 — advanced driving agents | € 1,925.30 | 2026-08-01 |
| `165` | Parameter 165 — agents with managerial functions | € 1,882.02 | 2026-08-01 |
| `160` | Parameter 160 — principal operations agents | € 1,841.75 | 2026-08-01 |
| `158` | Parameter 158 — senior operations agents | € 1,825.64 | 2026-08-01 |
| `155` | Parameter 155 — qualified driving agents (III) | € 1,798.44 | 2026-08-01 |
| `154` | Parameter 154 — qualified driving agents (II) | € 1,790.40 | 2026-08-01 |
| `153` | Parameter 153 — qualified driving agents (I) | € 1,782.36 | 2026-08-01 |
| `151` | Parameter 151 — driving agents | € 1,766.25 | 2026-08-01 |
| `145` | Parameter 145 — driving agents (entry) | € 1,717.92 | 2026-08-01 |
| `143` | Parameter 143 — senior agents | € 1,701.81 | 2026-08-01 |
| `140` | Parameter 140 — specialist operations agents | € 1,677.65 | 2026-08-01 |
| `139` | Parameter 139 — specialist operators (II) | € 1,669.60 | 2026-08-01 |
| `138` | Parameter 138 — specialist operators (I) | € 1,661.54 | 2026-08-01 |
| `135` | Parameter 135 — operations agents | € 1,633.99 | 2026-08-01 |
| `130` | Parameter 130 — qualified line agents | € 1,593.73 | 2026-08-01 |
| `129` | Parameter 129 — line agents | € 1,585.66 | 2026-08-01 |
| `123` | Parameter 123 — line agents (first year) | € 1,537.35 | 2026-08-01 |
| `121` | Parameter 121 — qualified operators | € 1,518.61 | 2026-08-01 |
| `116` | Parameter 116 — qualified operators (entry) | € 1,478.35 | 2026-08-01 |
| `110` | Parameter 110 — entry-level operators | € 1,430.01 | 2026-08-01 |
| `100` | Parameter 100 — auxiliary staff and entry-level apprentices | € 1,346.11 | 2026-08-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.uiltrasporti.it/wp-content/uploads/2025/03/TABELLA-AUTOFERRO.pdf | tabella_retributiva | 2024-12-11 | [↗](https://www.uiltrasporti.it/wp-content/uploads/2025/03/TABELLA-AUTOFERRO.pdf) |
| https://www.lavoro-economia.it/contratti/autoferrotranvieri | altro | 2024-12-11 | [↗](https://www.lavoro-economia.it/contratti/autoferrotranvieri) |
| https://www.agens.it/wp-content/uploads/2025/03/Inf.-002_25.pdf | inps_circolare | 2024-12-11 | [↗](https://www.agens.it/wp-content/uploads/2025/03/Inf.-002_25.pdf) |
| https://www.thaler.it/assets/files/Transparenzdekret/Autolinien_-_Autoferrotranvieri.pdf | altro | 2024-12-11 | [↗](https://www.thaler.it/assets/files/Transparenzdekret/Autolinien_-_Autoferrotranvieri.pdf) |
| https://www.lexplain.it/contratto-autoferrotranvieri-parametri-livelli-e-mansioni-come-orientarsi/ | altro | 2024-12-11 | [↗](https://www.lexplain.it/contratto-autoferrotranvieri-parametri-livelli-e-mansioni-come-orientarsi/) |

??? note "Note di copertura"
    CNEL CODE: I022 confirmed from CNEL archivio contratti (www.cnel.it/Contratti-Collettivi) for the Autoferrotranvieri e Internavigatori sector.
    
    SIGNATORIES: employer side — AGENS (aziende ex gestione governativa), ASSTRA (aziende di trasporto pubblico locale), ANAV (autolinee e autoservizi). Union side — FILT-CGIL, FIT-CISL, Uiltrasporti, Faisa-Cisal, UGL-FNA. Confirmed from AGENS circular 20/03/2025.
    
    AGREEMENT DATE: 2024-12-11 (intesa preliminare, confirmed in AGENS circular 20/03/2025 as the date that became definitively effective upon scioglimento delle riserve on 20/03/2025). Contract validity: 01/01/2024 to 31/12/2026.
    
    SALARY MODEL: conglobated (TOTALE). base_salary per level = tabellare (Sep 2023) + contingenza (frozen since 1992) + TDR (Trattamento Distinto della Retribuzione, 51.65 EUR at par.175) + mensa (16.53 EUR/month, in retribuzione normale per Art. 43) + indennita di funzione (72.30 EUR for par.250, 51.65 EUR for par.230, 0 for all others). Sources: UilTrasporti official salary table PDF (March 2025); Thaler 2022 CCNL summary (contingenza and TDR tables).
    
    SALARY TRANCHES: 3 periods. Period 1 (2024-12-11 to 2025-03-01): Sep 2023 tabellare values. Period 2 (2025-03-01 to 2026-08-01): +60 EUR at par.175, pro-rated. Period 3 (2026-08-01 to null): +100 EUR at par.175 (cumulative +160 EUR at par.175). Confirmed from UilTrasporti table and AGENS circular 20/03/2025.
    
    HOURLY DIVISOR: 195 = 30 x 39 / 6. Art. 15 of the CCNL 23 luglio 1976 (CNEL deposit 735 of the Testo unico 1976-1989): the monthly amount over 30 for the day, the day over the weekly hours / 6 for the hour; the 39 hours are the signed week of the ipotesi 28 November 2015 (art. 27 c. 1, p. 31). Sources still missing: a signed scan of art. 15 of 1976 and of art. 3 of the accordo 27 November 2000 (the hourly base); the CNEL deposits 735 and 728 are typed texts, the 2013 compilation, the COTRAL copy of 2000 and the AMTS copy of the 2004 accordo agree with them.
    
    ADDITIONAL MONTHS: 14 (tredicesima in December + quattordicesima in June). Confirmed from CCNL Art. 40 (tredicesima) and Art. 41 (quattordicesima). Source: Thaler 2022 CCNL summary.
    
    SENIORITY: biennale (24 months), maximum 6 scatti. Per-level amounts (EUR/scatto) confirmed from Thaler 2022 CCNL summary table, all 33 parametri. Note: two pairs share the same scatto amount (par.158 = par.160 = 24.65; par.138 = par.139 = 21.06) — this is as published.
    
    EDR 2024: fixed_allowances per level, code 'EDR_2024', 40 EUR at par.175 riparametrato, from March 2025 with no end date. Intesa 11 dicembre 2024, p. 2 (signed, sha256 82c85994c2c31e26ba424d4d83ea43feb8d6bee975f6ec8eb3dfc5780c8713c4): 'Tale EDR viene erogato per 14 mensilità, non rientra nella retribuzione normale, è comprensivo dell'incidenza su tutti gli istituti diretti, indiretti e differiti di legge e di contratto e non è utile ai fini del trattamento di fine rapporto e della contribuzione del Fondo Priamo.' Modelled: paid in the 13th and 14th months (14 mensilità); out of the TFR and the Priamo base (tfr_relevant false); out of the hourly base of overtime and supplements (hourly_base_excluded), the travel quota (bands_excluded) and the quota of a holiday on Sunday (excluded); out of the daily quota of sickness, injury and other insured absences (absence_relevant false): neither deducted nor topped up, paid whole like Logistica's EDR 2021, also through maternity, parental leave and sickness past 180 days (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading): 'comprensivo dell'incidenza su tutti gli istituti' could also mean the absent days lose their EDR share without top-up; paying it whole is the more favourable reading). Out of the monthly pay of the indemnity of the leave and permits left at the termination and of the notice indemnity (indemnity_relevant false; the file states neither a notice band nor a leave termination basis yet, so the engine computes neither indemnity for this CCNL today). Residual of the engine: an unpaid absence, deducted on the hourly base, does not deduct it (same amounts a day, to the worker's favour).
    
    TRATTAMENTO INTEGRATIVO: intesa 11 dicembre 2024, p. 2 punto 3 (signed, sha256 82c85994c2c31e26ba424d4d83ea43feb8d6bee975f6ec8eb3dfc5780c8713c4): 'Al raggiungimento dei predetti accordi è condizionata l'erogazione di una quota del trattamento economico complessivo nella misura di Euro 40 mensili lordi. Tale trattamento, erogato per 12 mesi, non fa parte della retribuzione normale, è comprensivo dell'incidenza su tutti gli istituti diretti, indiretti e differiti di legge e di contratto e non è utile ai fini del trattamento di fine rapporto. In caso di mancato raggiungimento dell'accordo, con decorrenza 1° gennaio 2026, sarà riconosciuto il 50% dell'importo indicato al capoverso precedente. Resta facoltà delle parti a livello aziendale di convertire tale importo in 2 giornate di permesso retribuito.' Modelled as two flat fixed allowances chosen by EmployerProfile.options['integrative_treatment']: TRATT_INTEGRATIVO 40 EUR (company_agreement) and TRATT_INTEGRATIVO_50 20 EUR from 1 January 2026 (no_agreement, the default, with a non-blocking notice); paid_leave pays neither. 12 payments a year (not in the 13th and 14th months), with no end date; out of the TFR and of every quota and indemnity like the EDR 2024. Residuals: the 2 paid days off of paid_leave are not accrued by the engine (the caller records them; a termination does not pay them), and the caller states company_agreement from the month the company agreement takes effect.
    
    APPRENTICESHIP: CCNL Art. 36-bis (apprendistato professionalizzante). No wage reduction: the apprentice earns 100% of the destination parametro from day one; the track therefore covers every parametro. Source: Art. 36-bis per AGENS circular 20/03/2025.
    
    LEVELS: 33 parametri from 100 to 250. The CCNL classification assigns one or more job profiles per parametro; this file models one level per parametro as the economic unit. Descriptions are representative summaries; multiple job profiles exist at each parametro.
    
    APPRENTICE SENIORITY (Art. 22 Contratto di apprendistato professionalizzante, cc. 9-10, p. 150 of the CCNL TPL testo integrato published by AMT Genova, https://www.amt.genova.it/amt/accordi_aziendali/CCNL_TPL_integrato.pdf, sha256 288cec0840b850299ce1f5b65ae9b57dd7b338aac2d1bca742f71c71f543ee36): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità di servizio, con esclusione dei primi 24 mesi ai soli fini della maturazione degli aumenti periodici di anzianità. 10. Agli apprendisti spettano il trattamento economico [...] secondo quanto previsto dai singoli CCNL.' Reading: the apprentice matures the aumenti periodici after the first 24 months and is paid them at the amounts of the level (seniority_increments.apprentice_level_amount); the exclusion of the first 24 months is in the months the caller states in Employment.seniority.
    
    INPS: the TPL companies are classified in the industria, c.s.c. 1.15.01 and 1.15.03 (INPS circ. 27/2016 p. 7: the companies 'sia pubbliche che private' of the autofiloferrotranviari and inland navigation services), and read the 2026 and 2027 industria rates with these changes. Outside the cassa integrazione guadagni, they pay the Fondo di solidarietà per il personale delle aziende di trasporto pubblico (art. 26 D.Lgs. 148/2015, circ. 27/2016 p. 3) in place of CIGO, CIGS and FIS (the assegno of the fund covers the ordinary and the extraordinary causes, circ. 38/2024 p. 6): 0.50%, two thirds employer and one third worker, at every headcount, every employee but the dirigenti (circ. 38/2024 p. 4; parameters.solidarity_fund). Sickness: since 1 January 2005 the INPS sickness treatment of the workers of R.D. 148/1931 follows the industria (L. 311/2004 art. 1 c. 148): the operai are covered and pay the 2.22% (at the industria level since L. 488/1999 art. 49 c. 4), the impiegati are not covered and pay no sickness contribution (INPS circ. 102/2005 pp. 2-3), so the run reads the INPS qualifica of the worker (Employment.category, operaio or impiegato: the CCNL levels name none); the employer-paid treatment of the CCNL does not exempt the operai, as D.L. 112/2008 art. 20 c. 1-bis charges the contribution from 1 May 2011 to the employers who pay the treatment themselves. Public ownership: no rate depends on it in 2026; the companies of the State, of public bodies and of local bodies privatised or of mixed capital pay maternity and the operai sickness from 2009 (D.L. 112/2008 art. 20 c. 2); no source read gives them a NASpI, CUAF or maternity rate of their own: they are the industria ones. IVS 33% (23.81 employer, 9.19 worker), the FPLD with the separate account of the autoferrotranvieri (INPS circ. 134/2019 p. 6). The 32.65% of the gestioni governative or regionali with c.a. 3G (same circular, p. 7) is the rate of the contribuzione correlata of their staff hired after 1995, not a rate of the pay, and no current source gives such employers a different rate: they read the ordinary rates (maintainer decision of 2026-12-06 (general criterion: closest existing input for a rare case)).
    
    TIME SUPPLEMENTS: art. 11 of the CCNL 12 marzo 1980 (art. 17 of the Testo unico, CNEL deposit 735): overtime 10%, lavoro festivo (holidays and the missed rest day) 20%, night (22 to 5) 20% in rotating shifts and 30% outside them since 1 January 1984 (10% and 15% before), cumulable, on the hourly quota of the retribuzione normale (art. 3 of 2000, CNEL deposit 728: every element of the level, the seniority and the fixed allowances but the EDR 2024) increased by the ratei of the 13th and 14th months; hourly quota the monthly pay over 30 x the weekly hours / 6 (art. 15 of 1976): 195 for 39 hours, the divisor of a company week in week_divisors. The guardiani di notte take no night maggiorazione (state no night hours for them). The 50% of the hours not worked on a rest day worked short of the normal day and the indemnity for a rest day lost for good are stated by the caller.
    
    WORKER CATEGORY: the INPS rates and sickness cover read the qualifica (operaio or impiegato), and the classification of the CCNL 27 novembre 2000 (art. 2, profiles and parametri, pp. 72-76; derivation tables E.1/1-E.1/4, pp. 83-85) names areas and profiles, not qualifiche. The old qualifiche of the derivation tables, with art. 4/A.2 (personale operaio) and 4/A.3 (impiegati tecnici ed amministrativi) of 1976 (p. 7), settle the category only where a parametro holds the profiles of one area: 155 is only the operatore qualificato di ufficio (parametro 2°) of the area amministrazione e servizi (old segretario, operatore CED): impiegato; 160 is only the operatore qualificato (parametro 2°) of the area manutenzione, impianti e officine (old 'operaio qualificato'): operaio. Every other parametro mixes areas (130: operatore di ufficio and operatore di manutenzione; 140: operatore di esercizio, capo treno, operatore qualificato di ufficio and di manutenzione; 175: operatore di esercizio and collaboratore di ufficio) or holds the esercizio staff, whose qualifica the CCNL and the INPS sources read do not state, or area 1, whose workers the company names quadri (CCNL 27 novembre 2000 art. 2 lett. A punto 8, p. 70): the request states Employment.category for them.
    
    TRASFERTA: art. 20 of the CCNL 23 luglio 1976 (ASSTRA companies, ex Federtrasporti) pays shares of the quota giornaliera of the retribuzione normale (monthly pay over 30): diaria parziale 15% and intera 50% past 7 and 12 hours away in the road services, 4 and 7 in rail (EmployerProfile.subsector 'ferrovie'), 5 and 8 in inland navigation ('navigazione'), plus the pernottazione 40% on a night away. Art. 20/B (ANAV companies, ex ANAC, subsector 'anav') pays 13.27, 26.55 or 39.82 past 7, 14 or 21 hours to the travelling staff, 39.82 a day past 21 hours of mission to the impiegati. An employer stating no sub-sector is priced with the ASSTRA road rule, the general one and the higher, with a notice that does not block the payment (maintainer decision of 2026-12-06 (general criterion: worker-favourable reading)). The diaria ridotta of art. 21, the concorso pasti and the pernottamento indemnity of art. 20/B c. 2 are separate allowances the caller states.
    
    TIME SUPPLEMENTS: the overtime bands and the night, holiday and holiday-night bands are verified on the CNEL deposit 735 (Testo unico 1976-1989, art. 17 with the 1984 raise of the night rates), a typed consolidated text; the signed texts at hand (ipotesi 28 November 2015, accordo 10 May 2022, intesa 11 December 2024 and verbale 20 March 2025) confirm the base and the revaluation of 'lavoro straordinario, festivo e notturno' but do not restate the percentages. RIPOSO stays derived: its rate is the festivo of art. 11, but paying the rest-day hours apart comes from the Accordo nazionale 25 luglio 1997 art. 14, read only in the 2013 compilation. Missing: a signed scan of the CCNL 12 marzo 1980 art. 11, of the CCNL 17 giugno 1982 and of the AN 25 luglio 1997.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/autoferrotranvieri-internavigatori.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/autoferrotranvieri-internavigatori.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/autoferrotranvieri-internavigatori.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/autoferrotranvieri-internavigatori.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/autoferrotranvieri-internavigatori/example.py"
```
