# Registro tecnico: CCNL Trasporto Aereo — Gestori Aeroportuali

| | |
|---|---|
| **Codice CNEL** | `I810` |
| **Settore** | trasporto aereo |
| **Famiglia** | `trasporti-logistica` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-06-04 |
| **Lavoratori** | 46.026 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 15 su 104 |

[← Scheda del contratto](../trasporto-aereo-assaeroporti.md)

??? note "Firmatari"
    - Assaeroporti — Associazione Italiana Gestori Aeroporti
    - FILT-CGIL — Federazione Italiana Lavoratori Trasporti
    - FIT-CISL — Federazione Italiana Trasporti
    - Uiltrasporti
    - UGL Trasporto Aereo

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
| **Provenienza delle regole** | 67 verified / 39 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-06-04 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-07-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-05 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. G29 - Tredicesima mensilità (p. 43): "Le frazioni di mese pari o superiori a 15 giorni saranno considerate come mese intero.". Match: at_least 15.

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** Artt. G6 and G23 of the 2025-2027 text (PDF pp. 40-41, 71, 82) and G6 of the 2025 text (p. 20), text layer.

    - Level 9 has no amount in G23 and no worker stays there two years: 6 months under the 2025 G6, no classification at level 9 from 1 March 2026. The 0.00 of the file is the text.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the Parte specifica Gestori aeroportuali of 4 June 2025 (text layer).

    - 66 printed monthly values found verbatim in the text and marked verified; 55 allowance values computed from a clause (maneggio denaro, contributo DPI) are not printed and keep their provenance.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Artt. G24-G26 daily presence allowances, 2025 and 2026 PDF pp. 41-42, text layers and SHA256 checks.

    - G24: 2.73 and 3.97 per actual day, both increased by 3.00 from 1 July 2025; excluded from TFR, included in holiday pay from that date.
    - G25: 0.26 per shift-presence day, absorbed by the existing company allowance at the two named employers. G26: 0.21 up to 20 km and 0.26 beyond 20 km per airport-presence day.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** Art. G34 points 6, 9 and 10, 2025 cached PDF pages 45-46; hospital exclusion and qualifying illnesses.

    - Point 6 excludes hospital days from both counts and certified continuous convalescence up to 120 days overall.
    - Point 9 triples the overall limit for documented oncological illness, multiple sclerosis or muscular dystrophy.
    - Point 10 requires previously attested disability for the 30% increase. Convalescence and disability remain limited.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (Art. G14, comma 16, PDF p. 32): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant CONTINGENZA = true: Indennità di contingenza inclusa espressamente tra gli istituti percentualmente ridotti.
    - apprenticeship_pct_relevant CONTRIBUTO_DPI = false: Contributo condizionato al mancato servizio aziendale di lavaggio, non nella base percentuale: dovuto intero se spettante.
    - apprenticeship_pct_relevant IND_MANEGGIO_DENARO = true: Indennità del 10% calcolata anche su minimo e contingenza del livello effettivo: la base dell’apprendista è ridotta.
    - Clause: 16. Agli apprendisti si riconoscono gli istituti previsti dal presente CCNL, in quanto applicabili e, per
quanto concerne la retribuzione mensile, la stessa viene determinata applicando le percentuali di cui
alla tabella sotto riportata ai seguenti istituti: minimi tabellari in vigore, indennità di contingenza e
livello inquadramentale tempo per tempo previsto sulla base della legge e degli iter p

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night_shift], bands[1:night], bands[2:night_holiday_shift], bands[3:sunday], bands[4:holiday], bands[5:rest_day], bands[6:day_shift].
    - Left out: travel: kind share applied by hand.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Art. G34 points 6, 9, 10 and 12, Artt. G18, G24 and G25 of the Parte specifica of 4 June 2025, and the verbale of 23 March 2026 with the new Art. G6 and the G20 table of the 2025-2027 text, text layer.

    - G34 point 9 triples the limits 'aventi effetti sia sulla conservazione del posto di lavoro che sul relativo trattamento economico': the full pay of a qualifying illness is 549 days, not 183.
    - G34 point 6 leaves the certified continuous convalescence after a stay out of both counts up to 120 days: modelled per convalescence, the days past 120 counted (worker-favourable reading of 2026-12-07).
    - G34 point 10 raises both limits by 30% for absences attributable to a disability attested beforehand: 238 and 475 days, rounded up.
    - G24 c. 4 adds the daily allowance to the pay of each day of ferie taken from 1 July 2025 and to each residual day paid at the end of the employment; G25 is absorbed at SEA and Aeroporto FVG by a company allowance the caller states.
    - The verbale of 23 March 2026 renames the profiles and shortens the attestazione paths; levels and the G20 amounts are unchanged.
    - G31 c. 4 pays 10% of the hourly quota of minimo and contingenza for each hour of travel outside the working hours; no diaria, the costs refunded by company rules; not in the TFR (G19 c. 4).

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of art. G38 (days per year of service, minimum, maximum, halves on resignation, start) against the 2025-2027 Parte specifica of March 2026.

    - Art. G38 (p. 48): "giorni 20 per ogni anno di anzianità, con un minimo di 2 mesi ed un massimo di 8 mesi per i livelli 1S, 1, 2A e 2B" and "un minimo di 1 mese ed un massimo di 7 mesi per gli altri livelli"; the part year in twelfths, a part month of 15 days a whole month; resignation halved; terms from the middle or the end of the month.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Arts. G22 (PDF p. 39) and G37 ter (pp. 47-48): on how many months the EDR and the contribution for the washing of the DPI are paid, and which institutes count them.

    - The contribution was in the notice indemnity, in the pay of the leave left and in the daily quota of an absence or a sickness: it 'non inciderà in alcun modo sul calcolo di tutti gli istituti indiretti e differiti, contrattuali e legali'. It is now out of all of them.
    - The EDR was paid on 14 months and counted in the leave and notice indemnities and in the daily quota of an absence or a sickness: art. G22 c. 1 pays it 'per 12 mensilità annue e senza effetti sugli altri istituti/elementi retributivi contrattuali o di legge, fatta eccezione per il TFR'. It is now on 12 months and in the TFR alone.
    - The daily quota of a holiday on a Sunday held them too: now left out.
    - The hourly base held them too: now left out.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. G15 c. 10, G17, G19, G27, G28, G29, G30 and G38 (PDF pp. 34-48), read whole: which institutes count the cash handling allowance.

    - The allowance was paid on 14 months and counted in the hourly base and in the quota of a holiday on a Sunday. Art. G19 c. 3 (p. 37) closes the 'retribuzione mensile di fatto': 'è costituita dallo stipendio di fatto (minimo tabellare più aumenti periodici di anzianità più eventuali aumenti di merito o altre eccedenze sul minimo tabellare) e dalla contingenza'. The monthly pay of c. 1, which art. G28 divides by 26 and by 173, has the same elements. The article puts the 'eventuali ulteriori indennità' apart (c. 2 c). It is now on 12 months and out of the two quotas.
    - Level 5: 14th of June 2026 1753.58 and no longer 1928.94; 13th of December 2026 1810.17 and no longer 1991.19; hourly base from January to June 2026 10.14 and no longer 11.15; Sunday quota of November 2026 69.62 and no longer 76.58; monthly pay of the notice indemnity in March 2026 2221.20 and no longer 2250.43; TFR of that last month 296.21 and no longer 308.32.
    - It stays in the TFR base and, without ratei, in the leave and notice indemnities. The daily quota of a sickness is left as it was, 370.95 for five days in March 2026 where the text gives 337.23: see the provenance.
    - Notice: the opposite reading of art. G38 c. 9 on the TFR is now in the provenance; the value is unchanged.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text alone: on how many months the EDR, the contribution for the washing of the DPI and the cash handling allowance are paid and which institutes count them. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - EDR, art. G22: confirmed. 12 months, in the TFR, out of the 13th, the 14th, the daily and hourly quotas, the Sunday quota, the leave, the sickness and the notice indemnity.
    - Cash handling allowance: out of the hourly and daily quotas by arts. G28 and G19 (the run still counts it in the daily quota of a sickness) and out of the Sunday quota. For the 13th and the 14th the model leaves open that the allowance be paid in them as an indemnity of its own (art. G19 c. 2 c): no clause does so. It also leaves open the TFR (a fixed amount, paid while the duty lasts), the notice indemnity, the leave and the sickness.
    - Contribution for the DPI: the text gives a monthly amount and not the number of months; its exclusion from the TFR is read in 'istituti indiretti e differiti'.
    - Open: art. G38 c. 9 counts the notice paid in lieu 'nell'anzianità agli effetti del TFR', which speaks of the service and not of the pay: the file reads the indemnity in the TFR base.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. G22 on the EDR (p. 39) and art. G37 ter on the contribution for the DPI (p. 47). Whether each is owed in a month wholly without pay.

    - EDR: It stays in a month wholly without pay (owed_without_pay): the clause owes it 'non legati alla presenza, per 12 mensilità annue'. On the other reading, that presence is one thing and a suspended contract another, that month pays none of its 27.23 to 59.93 by level.
    - CONTRIBUTO_DPI: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 10.00.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. G15, PDF p. 34 (page image); artt. G17 and G19, p. 35 and 38 (text layer).

    - Overtime on a holiday or a rest day was 30%, the rate of the feriale day not worked: 45%.
    - Overtime at night had no rate and was refused: 45%.
    - Overtime on the feriale day not worked was 25%: 30%.
    - No rule said that the aumenti di merito enter the hour, and a worker with one was refused.
    - 25% and the 45% of a holiday night match.
    - Not modelled: the four hours paid for a call after the end of the day (c. 9).

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Whether the cash allowance belongs to a common job of the level.

    - Art. G27 (p. 42): the worker 'la cui normale mansione consista nel maneggio di denaro'. The cassiere is at levels 6, 5 and 4 and the cassiere operativo at 7 and 6 (pp. 16-17, notes 8 and 13 of p. 19); the addetti di scalo of level 3 do 'operazioni di cassa' (p. 15). The block stays there.
    - At the levels 9, 8, 2B, 2A, 1, 1S a run without the roles has a notice in place of a block. No amount changes.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - Art. G28: the day is the monthly pay of art. G19 point 1 divided by 26.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1S` | Livello 1S — Quadri | € 2,174.53 | 2027-07-01 |
| `1` | Livello 1 | € 1,973.18 | 2027-07-01 |
| `2A` | Livello 2A | € 1,804.05 | 2027-07-01 |
| `2B` | Livello 2B | € 1,691.30 | 2027-07-01 |
| `3` | Livello 3 | € 1,570.49 | 2027-07-01 |
| `4` | Livello 4 | € 1,417.47 | 2027-07-01 |
| `5` | Livello 5 | € 1,336.93 | 2027-07-01 |
| `6` | Livello 6 | € 1,256.39 | 2027-07-01 |
| `7` | Livello 7 | € 1,127.53 | 2027-07-01 |
| `8` | Livello 8 | € 1,014.78 | 2027-07-01 |
| `9` | Livello 9 | € 805.38 | 2027-07-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "trasporto-aereo-assaeroporti/level_9_seniority_zero · seniority · effetto sugli importi: unknown · chiuso con una fonte"
    LEVEL 9 SENIORITY (G23 c. 4, pp. 40-41 of the 2025-2027 text of March 2026): the table of the increments stops at level 8, and none accrues at level 9: the G6 of 4 June 2025 kept a worker at level 9 for 6 months before level 8 (p. 20 of the 2025 text: 'inizialmente assegnato al livello 9 e, dopo 6 mesi di servizio, al livello 8'), short of the biennio of G23 c. 1; the G6 in force from 1 March 2026 (verbale 23 marzo 2026, p. 71) makes level 9 'non utilizzabile ai fini inquadramentali' (p. 82). The amount 0.00 stands.

    **Ambito registrato:** si applica `seniority`; livello: 9.

    **Nota di chiusura:** Resolved: level 9 accrues no increment (6 months at level 9 under the 2025 G6, no classification at level 9 from 1 March 2026), read on 2026-11-05.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| CCNL Trasporto Aereo — Parte Specifica Gestori Aeroportuali. Salary tables Art. G20–G22, seniority Art. G23, hourly divisor Art. G28, additional months Art. G29–G30, apprenticeship Art. G14. | altro | 2025-06-04 | [↗](https://assaeroporti.com/wp-content/uploads/2025/06/CCNL-Parte-Specifica-versione-accessibile.pdf) |
| Assaeroporti CCNL landing page confirming CNEL code I810 and contract scope (Quadri, Impiegati, Operai delle Aziende di Gestione Aeroportuale). | altro | 2025-06-04 | [↗](https://assaeroporti.com/ccnl-del-trasporto-aereo/) |
| CCNL Trasporto Aereo, Parte Specifica Gestori Aeroportuali 2025-2027 (March 2026 text): verbale di accordo of 23 March 2026 and the new Art. G6, G20 tables, G34 sickness. | altro | 2026-03-23 | [↗](https://assaeroporti.com/wp-content/uploads/2026/03/CCNL-2025-2027-accessibile.pdf) |

??? note "Note di copertura"
    APPRENTICESHIP TRACKS. Art. G14 §16 defines three professionalising tracks (18m, 24m, 36m) with percentage tables by semester. All three are implemented. Art. G14 does not restrict which track applies per destination level; employers and workers choose the duration per PFI. When calling compute() with Apprentice for any covered level, set Apprentice.track to 'professionalizzante_18m', 'professionalizzante_24m', or 'professionalizzante_36m'. Source: CCNL Parte Specifica Gestori Aeroportuali (assaeroporti.com, 04/06/2025), Art. G14 §16 table.
    
    EDR APPRENTICESHIP EXEMPTION. Art. G14 §16 limits the apprenticeship percentage to 'minimi tabellari in vigore, indennità di contingenza'. EDR (Art. G22) is not listed and is therefore paid at full value for apprentices. Modelled via apprenticeship_pct_relevant=false on all EDR allowances.
    
    SENIORITY CAP: maximum_count=8, as per 2025 rinnovo (signed 04/06/2025, FILT-CGIL comunicato) which recognized the 8th scatto from 01/01/2026 for all workers with ≥16 years seniority. Pre-1993 employees with 16+ years already captured under this rule. The engine ages the recognised seniority of the worker (Employment.seniority, a SeniorityFact as of a date), so the 8th biennial scatto matures after 16 years like the others. (review of 2026-10-30)
    
    APPRENTICE SENIORITY (Art. G14 c. 7, p. 31 of the Parte specifica): half of the apprenticeship counts for the aumenti periodici of the confirmed apprentice; no increment during it (seniority_increments.apprentice_amount 0.00).
    
    TERMINATION NOTICE: art. G38 is twenty days for each year of service within a minimum and a maximum in months, counted as 30 days each; a part of a day is rounded up on a dismissal and down on a resignation, an assumption the text does not settle.
    
    CASH HANDLING ALLOWANCE AND SICKNESS (arts. G27, G28 and G34): the daily quota of a sickness still counts the allowance, 370.95 at level 5 for five days of March 2026 where the pay of art. G19 c. 1 gives 337.23; at full sick pay the deduction and the top-up offset each other.
    
    DAILY PRESENCE ALLOWANCES (Artt. G24-G26, Parte specifica of 4 June 2025, https://assaeroporti.com/wp-content/uploads/2025/06/CCNL-Parte-Specifica-versione-accessibile.pdf, sha256 a9ea5e4a0d7c90bd3566c2858e2bdec2561f31824fa1710aadb996dd219465de, PDF pp. 41-42): the sourced rates are paid per stated presence day in regular runs, selected by shift, airport-distance and company-absorption role facts. G24 c. 4: 'A decorrere dal 1° luglio 2025 le indennità di cui ai commi 1 e 2 concorrono alla determinazione della retribuzione dei giorni di ferie': from that date the G24 rate of the worker is also paid on each working day of ferie taken in the month (LeaveTakenEvent of the ferie bucket, counted on the worker's own week as G18 counts the ferie: 20 days on five, coefficient 1.2 on six), never on a day already counted as presence; excluded from the TFR (c. 3). The indemnity of the ferie not taken at the end of the employment takes it too, the rate added to each residual day (SettlementTerms.ferie_day_extra): c. 3 makes the allowance 'omnicomprensiva' of the indirect institutes and c. 4 lifts that for 'la retribuzione dei giorni di ferie' 'nel rispetto dei principi europei e nazionali di riferimento', under which the indemnity in lieu equals the pay of the ferie (maintainer decision of 2026-12-07, general criterion: worker-favourable reading). The indemnity enters the TFR base whole, as the CCNL treats it; its G24 share, at most 23 x 6.97 = 160.31, is not taken out of it. G25 Nota a verbale: 'Per le Società SEA e Aeroporto Friuli Venezia Giulia S.p.A., l'indennità di cui al presente articolo si intende assorbita nella corrispondente indennità aziendale già in atto': the national 0.26 is not paid there (role shift_allowance_absorbed) and the company allowance, set by the company agreement and not by this CCNL, is stated by the caller as an individual element (Employment.individual_elements), the closest existing input (maintainer criterion of 2026-12-07 on rare cases). The G20 one-off of July 2025 precedes the engine window; G27 cash handling and G37 ter DPI are role allowances.
    
    ART. G6 RECLASSIFICATION (verbale di accordo of 23 March 2026 and the new Art. G6, CCNL 2025-2027 text of March 2026, https://assaeroporti.com/wp-content/uploads/2026/03/CCNL-2025-2027-accessibile.pdf, sha256 350fe520f50eda3ac9cf61b4c4ae0d820b0e483332bdc354f8c9944646048c7b): point 1, 'A partire dal 1° marzo 2026 l’art. G6 allegato al presente verbale sostituisce la versione dell’art. G6 sottoscritta il 4 giugno 2025' (PDF p. 71); point 3, the new system 'non comporta una modificazione delle mansioni già assegnate al personale né introduce modifiche di inquadramento per le figure professionali già presenti nel sistema di inquadramento, trattandosi di una mera variazione delle relative denominazioni (naming)' (p. 71). The levels stay 1S, 1, 2A, 2B and 3 to 9 (p. 73), level 9 'non utilizzabile ai fini inquadramentali ma esclusivamente per l’applicazione dei parametri di cui all’articolo G20' (p. 82), and the G20 table of the 2026 text (p. 38) prints the same amounts as the 2025 one: no level code or salary value changes. The shorter attestazione paths of point 5 (p. 82, from 1 March 2026, earlier months counted, effects never before that day, p. 72) depend on the job title and the months already served in it: the caller states the level reached and the date of the change (Employment.level_code, EmploymentChange.level_code and effective_on), the closest existing input (maintainer criterion of 2026-12-07 on rare cases and minimal caller input). Hourly divisor 173 from Art. G28 (p. 42); the text prints no hourly column.
    
    SICKNESS (Art. G34 points 6, 9 and 10, Parte specifica of 4 June 2025, https://assaeroporti.com/wp-content/uploads/2025/06/CCNL-Parte-Specifica-versione-accessibile.pdf, sha256 a9ea5e4a0d7c90bd3566c2858e2bdec2561f31824fa1710aadb996dd219465de, PDF pp. 45-46): hospital days are left out of both counts; 'il periodo di convalescenza continuativa successiva al ricovero ospedaliero, anche se trascorso senza ricovero, parimenti non viene preso in considerazione per il periodo di comporto e per gli aspetti retributivi, purché debitamente certificato dal proprio medico di base e a condizione che non superi complessivamente la durata di 120 giorni' (point 6): the caller states the certified convalescence (SicknessEpisode.convalescence) and its first 120 days are left out, the days past them counted (maintainer decision of 2026-12-07, general criterion: worker-favourable reading). Point 9 triples both limits for documented oncological illness, multiple sclerosis and muscular dystrophy (1095 days of comporto, 549 at full pay). Point 10: 'Ove, invece, le assenze siano riconducibili a condizioni qualificabili come disabilità ai sensi della normativa europea e nazionale di riferimento, i limiti complessivi di assenza di cui ai punti 6 e 8 sono aumentati del 30%, a condizione che la disabilità sia preventivamente attestata': an episode of SeriousIllnessKind.attested_disability has 238 days of full pay and 475 of comporto (183 and 365 plus 30%, rounded up). The 12-month unpaid aspettativa of point 12 pays nothing.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/trasporto-aereo-assaeroporti.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/trasporto-aereo-assaeroporti.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/trasporto-aereo-assaeroporti.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/trasporto-aereo-assaeroporti.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/trasporto-aereo-assaeroporti/example.py"
```
