# Registro tecnico: CCNL Esercizi Cinematografici e Cinema-Teatrali (ANEC)

| | |
|---|---|
| **Codice CNEL** | `G211` |
| **Settore** | cinema |
| **Famiglia** | `spettacolo-media` |
| **Settore fiscale** | `spettacolo` |
| **Ultimo rinnovo** | 2025-01-23 |
| **Lavoratori** | 6.427 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 10 su 71 |

[← Scheda del contratto](../esercizi-cinematografici-anec.md)

??? note "Firmatari"
    - ANEC
    - FISTel CISL
    - UILCOM UIL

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
| **Provenienza delle regole** | 75 verified / 5 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-01-23 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-10 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-10 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 20 - Tredicesima mensilita' o gratifica natalizia (p. 27): "La frazione di mese superiore a 15 giorni sarà considerata, a tali effetti, come mese intero.". Match: more_than 15.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Verbale of 12 February 2026: the IPCA adjustment of the minimi from January 2026 (pp. 1-3).

    - The minimi rise 1.7% from January 2026 (26.58 EUR at level IV, reparametrised); the seniority amounts are unchanged.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 60 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Art. 61, cached PDF pp. 46-47, national weekday holidays and sickness paragraph.

    - Art. 61 tops up sickness treatment to full daily pay on national weekday holidays; injury, maternity, Easter Sunday and the patron saint remain unmodelled.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Holiday pay during work injury, including the applicable holiday calendar and the offset against statutory and contractual daily pay.

    - Covered weekday holiday target reaches full daily pay after INAIL and ordinary CCNL integration; employer-specific holidays remain outside the national calendar.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Local patron saint day in sickness and work injury holiday clauses.

    - Art. 61 - Festività, sickness paragraph (p. 47): In caso di assenza dovuta a malattia, infortunio, gravidanza e puerperio, nei giorni festivi innanzi elencati l'azienda integrerà il trattamento economico corrisposto dagli istituti assistenziali ed assicurativi fino a raggiungere l'intera retribuzione giornaliera prevista dal 2° comma del presente articolo. The stated local patron saint day is covered when the target opts in; unstated days leave other holidays unchanged.

??? note "Controllo 2026-11-10: claude-opus-5-5"
    **Ambito:** Art. 61 pregnancy and puerperium holiday daily-pay target against the cached agreement PDF.

    - Art. 61, PDF p. 47: pregnancy and puerperium holiday pay is integrated to the full daily pay. The list includes Easter Sunday and the local patron saint, but the current absence holiday mechanisms skip Sundays.

??? note "Controllo 2026-11-10: claude-opus-5-5"
    **Ambito:** Art. 64 hospital exclusions, printed p. 50 of the cached primary contract.

    - Art. 64 excludes hospital stays including day hospital from both the job-protection and pay counts; therapies and qualifying serious-illness absences are additional exclusions not represented by hospital stays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[6:sunday], none.shift_work.
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[1:night]: more night bands the engine cannot tell apart; bands[2:holiday]: more holiday bands the engine cannot tell apart; bands[3:holiday]: more holiday bands the engine cannot tell apart; bands[4:rest_day]: more rest_day bands the engine cannot tell apart; bands[5:rest_day]: more rest_day bands the engine cannot tell apart; travel: kind delegated applied by hand.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base; night, festività and rest day bands up to 8 hours a day (art. 60 c. 7 lett. c, e, g).
    - The bands past 8 ordinary hours a day (lett. d, f, h) are a declared limitation: the request has no fact for them.
    - Travel: art. 26 leaves the daily allowance to the agreement of the parties (employer_discretion). No shift supplement: art. 17 sets rest shifts, not a shift allowance; the bundle already says so.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis.

    - The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** FPLS fixed terms of cinema exhibition: IDIS, additional NASpI and the sickness and maternity ceiling.

    - The CCNL stays on the terziario approximation: the fixed-term IDIS 1%, the 1.10% additional NASpI and the 120 euro daily ceiling are named in the open limitation fpls_rates_approximated.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Art. 12 c. 6 (FPLS) against the signed text, and the spettacolo sector rates and the fixed-term regime of INPS circ. 56/2024.

    - The CCNL read the terziario rates: it now reads the spettacolo sector, with the IDIS and the 1.10% NASpI of every fixed term.
    - INPS (Art. 12 c. 6 of this CCNL, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 21: 'vengono calcolati anche i contributi e versati dal datore di lavoro al Fondo Pensione Lavoratori dello spettacolo dell'INPS'): the cinema exhibition employees are insured with the FPLS, so the CCNL reads the spettacolo sector (contribution/<year>/spettacolo.json), whose rates are derived item by item from the statutes and the INPS circulars (maintainer criterion of 2026-12-07 on INPS rates): IVS 33% (23.81 employer, 9.19 worker) up to the annual massimale for the workers enrolled after 31 December 1995, the daily massimale of 892 euro in 2026 with the 5% solidarity above it for those enrolled before 1996 (INPS circ. 6/2026 p. 10), sickness 2.22% (circ. 124/2017 p. 6) and the FIS of the employers outside the CIGO (D.Lgs. 148/2015 art. 10 lett. e names only the noleggio, distribution, development and printing of films). FPLS FIXED TERM (D.Lgs. 175/2023 art. 7; INPS circ. 56/2024 pp. 3-8): every fixed term owes the IDIS of 1% and the additional NASpI at 1.10% in place of 1.40% (parameters.fpls_discontinuity: the qualification codes of cinema exhibition staff, 155, 157, 202 and 205, are none of the excluded ones, maintainer decision of 2026-12-06), and its sickness and maternity contributions fall on the daily pay up to 120 euro in 2026 (INPS circ. 6/2026 p. 11).

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Art. 61 (festività in an absence) against the page image.

    - Easter Sunday was not paid and the holidays of a parental leave were not topped up.
    - HOLIDAYS IN AN ABSENCE (art. 61, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF pp. 46-47, read on the page image): the listed holidays, Easter Sunday and the local patron included, are paid 'per intero' also in ferie, permessi, parental leave, congedo matrimoniale, justified absences, reduced hours, suspensions and on a Sunday (lett. a-e); in a sickness, injury or maternity the employer tops the insurer up 'fino a raggiungere l'intera retribuzione giornaliera'. The engine pays: a weekday holiday in a sickness, injury or maternity up to the full daily pay (sickness_rules.holiday, insured_absence.injury.holiday and maternity.holiday), and in a parental leave the same (maternity.parental_holiday); a holiday on a Sunday, Easter Sunday included, by one further daily quota whatever the absence of the day (work_rules.sunday_holidays, maintainer decision of 2026-12-07, general criterion: worker-favourable reading); in an unpaid absence the deduction counts only the working days the caller states (AbsenceEvent.working_days), which a holiday is not, so the holiday stays paid in the monthly pay. Ferie, permessi and the congedo matrimoniale are paid days already.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Art. 64 (sickness) against the page image.

    - From day 181 the engine paid 50% of the pay, not of the integration, and counted the therapy days and the long grave illnesses.
    - SICKNESS (art. 64, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 50, read on the page image): the employer tops the INPS indemnity up to 100% of the normal net pay for 180 days 'ed il 50% della integrazione datoriale per la seconda metà del periodo stesso (da 181 gg. a 360 gg.)', over the absences of the 36 months before each new episode: from day 181 the employer pays half of the gap between the INPS indemnity and the full pay (sickness_rules.rate_of_integration), so a day INPS no longer indemnifies is paid at half the pay. Both counts leave out the hospital stays and day hospital, the life-saving therapies, the recurring treatments in a hospital and the grave illnesses certified by a hospital (SicknessEpisode.excluded_comporto_days), and up to 90 days the continuous absences of more than a month for a grave pathology (SicknessEpisode.serious_illness), cumulation.excluded_from_counts; maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): a long episode is left out from its first day, and the certified grave illness of the second paragraph without the cap.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Art. 60 (supplements beyond 8 hours a day) against the page image.

    - The ordinary hours past the 8th of a day were priced at the rates up to the 8th.
    - ORDINARY HOURS OVER 8 A DAY (art. 60, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 46, read on the page image): night work 20% up to 8 hours a day and 40% beyond, festivo (the weekly rest day) 80% and 100%, the festività of art. 61 55% and 65%, 'non cumulabili, intendendosi che la maggiore assorbe la minore'. The hours up to the 8th of the day are an event without a service, those beyond it an event of service beyond_8 (NightShiftEvent.service, HolidayWorkEvent.service), which takes the bands U_NIGHT_BEYOND_8, U_REST_DAY_BEYOND_8 and U_HOLIDAY_BEYOND_8.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 65 (p. 50) and art. 24 (p. 28) on the parental leave by the hour.

    - Art. 65 allows the leave 'anche per frazioni di giornata': the file applied the half day of the law and refused any other fraction. Corrected; the other reading is in the provenance.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - Tranche 1 (EUR 35.00 at level 4) is 'già corrisposto a decorrere dal 01/01/2023' under the accord of 31 May 2023, signed before the window, and is left out of the increment. The other reading, the whole increase of the 2025 agreement, would tax EUR 35.00 a month more at 5% at level 4.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 60, PDF p. 46 (page image); art. 61, p. 46 and 47 (text layer).

    - The four rates held, 35%, 60%, 70% and 80%, are not in art. 60.
    - Weekday 30%; at night 30%, and 40% past the 8th hour of the day; on a festività 55% and 65%; on the rest day 80% and 100%.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 63: monthly pay divided by 26 for the day.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `QA` | Quadro A — Multiplex/Megaplex (parametro 240) | € 2,143.57 | 2026-01-01 |
| `QB` | Quadro B — Multiplex/Megaplex (parametro 220) | € 2,006.90 | 2026-01-01 |
| `Q` | Quadro — Monosala/Multisala (parametro 220) | € 2,006.90 | 2026-01-01 |
| `F` | Livello F — Multiplex/Megaplex (parametro 185) | € 1,767.40 | 2026-01-01 |
| `5S` | V livello superiore — Monosala/Multisala (parametro 185) | € 1,767.40 | 2026-01-01 |
| `5` | V livello — Monosala/Multisala (parametro 176) | € 1,706.74 | 2026-01-01 |
| `E` | Livello E — Multiplex/Megaplex (parametro 165) | € 1,630.75 | 2026-01-01 |
| `4` | IV livello — Monosala/Multisala (parametro 159) | € 1,590.07 | 2026-01-01 |
| `D` | Livello D — Multiplex/Megaplex (parametro 150) | € 1,528.69 | 2026-01-01 |
| `C` | Livello C — Multiplex/Megaplex (parametro 140) | € 1,460.35 | 2026-01-01 |
| `3` | III livello — Monosala/Multisala (parametro 132) | € 1,405.55 | 2026-01-01 |
| `B` | Livello B — Multiplex/Megaplex (parametro 122) | € 1,337.01 | 2026-01-01 |
| `2` | II livello — Monosala/Multisala (parametro 112) | € 1,268.67 | 2026-01-01 |
| `A` | Livello A — Multiplex/Megaplex (parametro 100) | € 1,186.72 | 2026-01-01 |
| `1` | I livello — Monosala/Multisala (parametro 100) | € 1,186.72 | 2026-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf | altro | 2025-10-16 | [↗](https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf) |
| Verbale di accordo ANEC, FISTel-CISL, UILCOM-UIL del 12 febbraio 2026, rivalutazione dei minimi tabellari (IPCA) | associazione | 2026-02-12 | [↗](https://anec.it/wp-content/uploads/2026/02/VerbaleTabelle-aggiornate-12-.02.2026.pdf) |

??? note "Note di copertura"
    Two parallel level systems in the same contract (one CNEL code G211): Monosala/Multisala (7 levels: 1,2,3,4,5,5S,Q with parametri 100/112/132/159/176/185/220) and Multiplex/Megaplex (8 levels: A,B,C,D,E,F,QB,QA with parametri 100/122/140/150/165/185/220/240). The 15 levels are interleaved by salary for ordering (non-decreasing constraint). Levels 1 and A share identical salaries (parametro 100), as do 5S and F (parametro 185) and Q and QB (parametro 220). Level QA (parametro 240) is Multiplex/Megaplex only. The 'order' field is a global salary rank across both classification scales and is not a promotion ladder.
    
    Level code aliases in the PDF: monosala Q is also written 'VI Qua' in the paga table header and '6' in Tabella B. Code 'Q' (Tabella A label) is used consistently here.
    
    Workers: 6,427 (ADAPT 18th Report, CNEL aggiornamento 31/12/2023).
    
    SICKNESS INPS REGIME: the employees insured with the Fondo pensioni lavoratori dello spettacolo, operai and impiegati alike, have their own INPS sickness indemnity (INPS circ. 132/2021): from the fourth day, 60% up to the 20th day and 80% from the 21st to the 180th (regime 'spettacolo'), with 40 daily contributions from 1 January of the year before (SicknessEpisode.daily_contributions).
    
    APPRENTICE SENIORITY (Art. 16, p. 25 of the CCNL 2023-2026): the seniority for the aumenti periodici runs from the conversion of the apprenticeship; no increment during it (seniority_increments.apprentice_amount 0.00).
    
    Primary source: CCNL Esercizi Cinematografici 2023-2026 (FISTel CISL, signed 16/10/2025). Art. 54: period 01/01/2023-31/12/2026. Three salary tranches: 01/01/2023, 01/11/2024, 01/07/2025 from salary tables (pages 59-65 of the PDF). Baseline (31/12/2022 column) used only for increment verification, not modelled as a separate period.
    
    Hourly divisor 173: Art. 63 Dichiarazione a verbale (explicit formula: 'la retribuzione oraria si ottiene dividendo quella mensile per il coefficiente 173'). Daily divisor 26 also from Art. 63.
    
    Additional months 14: Art. 20 (tredicesima, December) and Art. 21 (quattordicesima, paid 1 luglio each year).
    
    Seniority (Art. 22): biennale (cadence 24 months), maximum 5 scatti. Amounts from Tabella A (appended to CCNL). Cross-verified against Art. 62 (Indennita di Cassa 'Sola P.B.' table): Tabella A formula is 5% of frozen paga base (Art. 62 column) plus a fixed addend (3.62 for monosala L3, confirming 12.72+3.62=16.34). The salary table bottom row shows 16.26 for monosala L3 (IV scatto basis) — this is a typographic error; Tabella A value 16.34 is authoritative.
    
    Apprenticeship (Art. 16): percentage type, 70%/80%/90% for years 1/2/3 of the apprenticeship, calculated on the minimo salariale of the classification level. In vigore dal 01/01/2018. Applicable to all 15 levels (Art. 16 states no level exclusion).
    
    INPS (Art. 12 c. 6 of this CCNL, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 21: 'vengono calcolati anche i contributi e versati dal datore di lavoro al Fondo Pensione Lavoratori dello spettacolo dell'INPS'): the cinema exhibition employees are insured with the FPLS, so the CCNL reads the spettacolo sector (contribution/<year>/spettacolo.json), whose rates are derived item by item from the statutes and the INPS circulars (maintainer criterion of 2026-12-07 on INPS rates): IVS 33% (23.81 employer, 9.19 worker) up to the annual massimale for the workers enrolled after 31 December 1995, the daily massimale of 892 euro in 2026 with the 5% solidarity above it for those enrolled before 1996 (INPS circ. 6/2026 p. 10), sickness 2.22% (circ. 124/2017 p. 6) and the FIS of the employers outside the CIGO (D.Lgs. 148/2015 art. 10 lett. e names only the noleggio, distribution, development and printing of films). FPLS FIXED TERM (D.Lgs. 175/2023 art. 7; INPS circ. 56/2024 pp. 3-8): every fixed term owes the IDIS of 1% and the additional NASpI at 1.10% in place of 1.40% (parameters.fpls_discontinuity: the qualification codes of cinema exhibition staff, 155, 157, 202 and 205, are none of the excluded ones, maintainer decision of 2026-12-06), and its sickness and maternity contributions fall on the daily pay up to 120 euro in 2026 (INPS circ. 6/2026 p. 11).
    
    SICKNESS (Art. 64): the CCNL integrates up to 100% of the normal net pay ('normale retribuzione netta') without saying how the net pay is computed. The engine grosses up the INPS indemnity by the worker's INPS rate (the 'lordizzazione' of payroll practice, Ordine dei Consulenti del Lavoro di Salerno) and tops it up to the measure of the gross daily quota; IRPEF is left out, as it falls on both. Day bands, carenza by event, the yearly comporto and the exclusion of apprentices are modelled. The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).
    
    HOLIDAYS IN AN ABSENCE (art. 61, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF pp. 46-47, read on the page image): the listed holidays, Easter Sunday and the local patron included, are paid 'per intero' also in ferie, permessi, parental leave, congedo matrimoniale, justified absences, reduced hours, suspensions and on a Sunday (lett. a-e); in a sickness, injury or maternity the employer tops the insurer up 'fino a raggiungere l'intera retribuzione giornaliera'. The engine pays: a weekday holiday in a sickness, injury or maternity up to the full daily pay (sickness_rules.holiday, insured_absence.injury.holiday and maternity.holiday), and in a parental leave the same (maternity.parental_holiday); a holiday on a Sunday, Easter Sunday included, by one further daily quota whatever the absence of the day (work_rules.sunday_holidays, maintainer decision of 2026-12-07, general criterion: worker-favourable reading); in an unpaid absence the deduction counts only the working days the caller states (AbsenceEvent.working_days), which a holiday is not, so the holiday stays paid in the monthly pay. Ferie, permessi and the congedo matrimoniale are paid days already.
    
    SICKNESS (art. 64, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 50, read on the page image): the employer tops the INPS indemnity up to 100% of the normal net pay for 180 days 'ed il 50% della integrazione datoriale per la seconda metà del periodo stesso (da 181 gg. a 360 gg.)', over the absences of the 36 months before each new episode: from day 181 the employer pays half of the gap between the INPS indemnity and the full pay (sickness_rules.rate_of_integration), so a day INPS no longer indemnifies is paid at half the pay. Both counts leave out the hospital stays and day hospital, the life-saving therapies, the recurring treatments in a hospital and the grave illnesses certified by a hospital (SicknessEpisode.excluded_comporto_days), and up to 90 days the continuous absences of more than a month for a grave pathology (SicknessEpisode.serious_illness), cumulation.excluded_from_counts; maintainer decision of 2026-12-07 (general criterion: worker-favourable reading): a long episode is left out from its first day, and the certified grave illness of the second paragraph without the cap.
    
    ORDINARY HOURS OVER 8 A DAY (art. 60, https://www.fistelcisl.it/wp-content/uploads/2025/10/CCNL-Esercizi-cinematografici-2023-2026.pdf, sha256 3bf774ddda3db69a37228fb7fb02ae6f451fe89a26ce64de78c771400185c382, PDF p. 46, read on the page image): night work 20% up to 8 hours a day and 40% beyond, festivo (the weekly rest day) 80% and 100%, the festività of art. 61 55% and 65%, 'non cumulabili, intendendosi che la maggiore assorbe la minore'. The hours up to the 8th of the day are an event without a service, those beyond it an event of service beyond_8 (NightShiftEvent.service, HolidayWorkEvent.service), which takes the bands U_NIGHT_BEYOND_8, U_REST_DAY_BEYOND_8 and U_HOLIDAY_BEYOND_8.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/esercizi-cinematografici-anec.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/esercizi-cinematografici-anec.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/esercizi-cinematografici-anec.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/esercizi-cinematografici-anec.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/esercizi-cinematografici-anec/example.py"
```
