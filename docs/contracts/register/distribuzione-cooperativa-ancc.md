# Registro tecnico: CCNL Distribuzione Cooperativa (ANCC-Coop / Confcooperative Consumo)

| | |
|---|---|
| **Codice CNEL** | `H016` |
| **Settore** | distribuzione-cooperativa |
| **Famiglia** | `commercio` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2024-03-29 |
| **Lavoratori** | 72.740 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 100 su 102 |

[← Scheda del contratto](../distribuzione-cooperativa-ancc.md)

??? note "Firmatari"
    - ANCC-Coop
    - Confcooperative Consumo e Utenza
    - AGCI Agrital
    - Filcams-CGIL
    - Fisascat-CISL
    - Uiltucs-UIL

## Copertura

Dal registro delle capacità del motore. Le funzioni che dipendono da un evento e quelle fuori dai dati di ingresso sono uguali per tutti i contratti: vedi la [matrice](../capability-matrix.md).

| | Calcolo di base di un contratto |
|---|---|
| ✅ | Ogni funzione di base si calcola dalle regole e dai dati della richiesta |
| ⏳ | Completo fino alla data scritta in **Limiti**: da lì serve un importo che le parti o gli enti non hanno ancora pubblicato |
| ⚠️ | I dati del contratto lasciano una funzione a metà già oggi: vedi **Limiti** |

| | |
|---|---|
| **Calcolo di base** | ⏳ |
| **Limiti di questo contratto** | base_salary (dal 01/10/2027) |

Semplificazioni documentate: 1. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 27 verified / 61 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-03-29 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-03-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-07 | gpt-6-sol (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-13 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | gpt-6-sol (ai) | flagged |
| 2026-12-31 | claude-sonnet-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 190 - Mensilita' supplementari (13a e 14a) (p. 202): "il lavoratore avrà diritto a tanti dodicesimi dell'ammontare della 13a mensilità, per quanti sono i mesi interi di servizio prestati nella cooperativa intendendosi per tali le frazioni di mese superiori ai 15 giorni.". Match: more_than 15.

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The paga base nazionale of the 9 levels on the four modelled tranches of the renewal of 29 March 2024 (1/05/2025, 1/12/2025, 1/11/2026, 1/03/2027), derived from the paga base printed by the economic renewal of 19 February 2019 plus the Art. 185 increments printed by the 2024 renewal; all texts as deposited at CNEL.

    - Ipotesi 29 marzo 2024 (CNEL 183889, 73-page scan read on the page image of PDF p. 70): Art. 185 prints only the per-level increments (01/04/2023, 01/04/2024, 01/05/2025, 01/12/2025, 01/11/2026, 01/03/2027; IV livello 30, 70, 30, 35, 35, 40 = 240), not the resulting minimi. The level labels (quadro, 1, 2, 3S, 3, 4S, 4, 5, 6) are the file codes; each row's increments sum to the printed TOTALE (within one or two cents of rounding, e.g. quadro 425,01 against 425,00).
    - The base is the 'Paga Base Nazionale dal 01.07.2019' table of the economic renewal of 19 February 2019 (CNEL 100291, p. 3; 'III° Liv.Super' = 3S, 'IV° Liv. Super' = 4S). No minimi increase applied between 1.7.2019 and 31.3.2023: the 2019 accord ran to 31.12.2019 in ultrattività, and the Protocollo straordinario of 12 December 2022 (CNEL 161824) granted una tantum amounts plus the 30-euro acconto from 1/4/2023 that Art. 185 lists as its first tranche.
    - 35 of the 36 file values equal paga base 1.7.2019 + cumulated Art. 185 increments to the cent; 4S on 1/03/2027 is 1411.61 in the file against 1153.29 + 32.29 + 75.35 + 32.29 + 37.67 + 37.67 + 43.06 = 1411.62 and is corrected. The file's base_salary is the paga base nazionale (conglobata) only, with contingenza and terzo elemento as fixed allowances; this matches the item both tables print.
    - The file's coverage note calls the 2026-11-01 and 2027-03-01 tranches 'derived' by per-level ratios; they are printed increments in Art. 185 and the note can be updated.
    - The ruleset now names the CNEL deposit of the text signed by ANCC-Coop, Confcooperative Consumo e Utenza, AGCI Agrital, Filcams-CGIL, Fisascat-CISL and Uiltucs: source_type contracting_party.
    - Corrected to the printed table: 4S 2027-03-01: 1411.61 -> 1411.62.

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** The hourly divisors of art. 187 (PDF p. 201) and the normal week of art. 113 (PDF pp. 151-152) of the 2011 official text, read by a separate research session and checked again on the text layer.

    - Art. 187 c. 2: 165 for 38 hours, 167 for 38.5, 168 for 40 and 39, 182 for 42, 184 from 42.5 to 44: work_rules.time_supplements.week_divisors, hourly_divisor_weekly_hours 38.
    - The coverage note cited art. 198 and a 195 divisor for 45 hours: art. 198 is the resignation for marriage and art. 187 sets no 45-hour divisor.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 10 values found verbatim on the cited pages and marked verified; 36 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-07: gpt-6-sol"
    **Ambito:** Terzo elemento against art. 186 of the signed text and the later renewals.

    - The file paid 3.07 from a secondary table; art. 186 c. 4 prints 3,10 and no later renewal amends it. Corrected on all levels.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 19 values found verbatim on the cited pages and marked verified; 36 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Art. 187 c. 2 of the 2011 official text (PDF p. 201, text layer).

    - The divisors of the half-hour weeks (167 for 38.5, 184 from 42.5) are now expressible: added 38.5, 42.5 and 43.5 to time_supplements.week_divisors.

??? note "Controllo 2026-11-13: claude-opus-5-5"
    **Ambito:** Art. 75 of the signed ipotesi di accordo of 29 March 2024 deposited at the CNEL (accordo 183889, PDF p. 43, OCR of the page image).

    - The 2024 renewal keeps two levels below for the first 24 months and one below after for destinations 4 to 1, one below throughout for level 5: the encoded tracks hold; limitation apprenticeship_2024_text_unread removed.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 182 of the testo ufficiale 2011 (seniority), against the renewals 2019 and 2024.

    - Read Art. 182 in the text PDF (pp. 195-196): the seven amounts of the file match the table; the service counts from the 21st year of age, which the file did not apply. Upgraded the provenance from the aggregator to the signed text, added counted_from_age 21, and narrowed the proxy limitation to the 3S and 4S amounts, which the table does not print.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Artt. 61 C, 113, 115 and Allegato 13 of the testo ufficiale 2011; Art. 147 of the renewal of 29 March 2024.

    - The file had the ferie but no permit. Added the 104-hour pool with the 38-hour absorption that leaves 24 hours, the ramp of the hires after 22 December 2011 and the fixed 30 June deadline; recorded the imprese minori hours of Art. 147 (2024) as a limitation, the file having no input for them.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 147 of the renewal of 29 March 2024 (imprese minori).

    - Added the hours of the small imprese minori (60, +6 from April 2025, +6 from April 2026) under the sub-sector piccola_impresa_minore and closed imprese_minori_permits; the other imprese minori work 40 hours and keep the 104. Recorded that the Art. 61 C ramp still applies to their new hires.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 147 of the renewal of 29 March 2024 against the ramp of Art. 61 C.

    - The 60 hours of the small imprese minori are 'per tutti i lavoratori dipendenti': the ramp now excludes the sub-sector piccola_impresa_minore; closed small_cooperative_new_hire_ramp.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Ferie at termination and Art. 187 of the testo ufficiale 2011.

    - The file had no basis for the leave left at termination: added the twelfths (more than 15 days a month), the 1/26 indemnity and the hourly quota of the permits.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 132 c. 2-3 - Lavoro festivo (holiday on a Sunday).

    - The file had no clause for a holiday falling on a Sunday, so its further daily quota was not paid: added the clause with the holidays the text lists and 4 November.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Artt. 121, 126, 128, 129 and 132 of the testo ufficiale 2011.

    - The overtime bands came from an aggregator (15/30/30/50%, premiums on the minimo): set the rates of Art. 126 (20/25/35/55%, highest when concurring) on the de facto hourly quota, the 48th-hour threshold, and the ordinary night, rest-day and holiday premiums.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 16 of the renewal of 29 March 2024; Art. 58 and the pension fund clause of the testo ufficiale 2011.

    - The file had no fund: added Coopersalute (14 EUR a month from 2025), the quadri health cover (1,000 + 100 EUR a year) and Previcooper (1,55% employer, 0,55% worker minimum on the TFR base).

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Shift work and travel allowance: whether the national CCNL pays them.

    - Art. 116 (PDF pp. 153-154): shifts organise the hours, with no allowance: shift_work none_in_ccnl.
    - Art. 151 c. 2 (PDF p. 176): any travel allowance is set by the company agreement: travel_allowance delegated_to_second_level.
    - The renewal of 29 March 2024 does not touch arts. 116 and 151.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The window the paid sick days are counted over, and the number of monthly payments.

    - Art. 162 c. 1 III: the 180 paid days are per calendar year; the renewal of 2024 (scanned, p. 61) restates the article and adds a further month for oncological illness past the comporto (c. 3, not modelled here).
    - Art. 190 cc. 1 and 4 (PDF pp. 202-203): a 13th at Christmas and a 14th by 30 June: additional_months 14 verified.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority.

    - The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The residual seniority_super_levels, settled by the maintainer decision of 2026-12-05.

    - Levels 3S and 4S are sub-levels of III and IV and take the increments of their row of art. 182 (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The termination notice of art. 200, from a proposal by gpt-6-sol on the 2011 text and the renewals of 2019 and 2024.

    - The table, the calendar days and the 1st or 16th start match the text layer of PDF pp. 207-208; art. 202 c. 3 IV excludes the indemnity from the TFR base. The OCR of the 2024 renewal holds no replacement of arts. 197-202 (its new 30-day notice is the end of the apprenticeship).

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Artt. 162 and 164 of the CCNL (2011 text, PDF pp. 182-184; art. 162 in the renewal of 29 March 2024, CNEL p. 61): carenza and sick pay.

    - The carenza was paid at 50% (a note of a web summary, '50% gg 1-3, 75% gg 4-21'): art. 164 c. 5 keeps the normal pay for the first three days.
    - The 100% to 180 days in the calendar year is confirmed.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The month served in part of the ferie and of the permits: Art. 181 c. 1, PDF p. 195, and the clause of the permits, PDF p. 153 (page images).

    - Art. 181 c. 1 counts as a whole month a fraction of more than 15 days 'a tutti gli effetti contrattuali': the file left it open or asked for a month served whole.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 44 note 1 (PDF p. 34) and arts. 75 (p. 43), 80 (pp. 44-45) and 185 (p. 70) of the agreement of 29 March 2024, read on the images of the pages.

    - No amount changes. The text gives two ways to count the levels below the destination: the one in use pays the apprentice more, and the other one is now declared.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** The 13th, the 14th and the paid permits in the periods without pay: arts. 115 and 190 (text of 2011, PDF pp. 153 and 202-203).

    - April 2026 without pay, level 4: 14th from 1,236.43 to 1,133.39, 13th from 1,271.43 to 1,165.48; a leave to the 15th costs the same, because fifteen days are not more than fifteen.
    - The permits do not change: the clause is for a year cut short by the start or the end of the employment.

??? note "Controllo 2026-12-25: gpt-6-sol"
    **Ambito:** Arts. 115 and 190 (text of 2011, PDF pp. 153 and 202-203), on the text of the pages, without this file nor its answers.

    - Confirmed: eleven twelfths of the 13th and of the 14th for a month without pay, if the absence is one of the causes of the agreement.
    - Confirmed for the permits: twelve months, because the clause opens with the start and the end of the employment; the reader gives eleven as the other reading.
    - OPEN: 'per una delle cause previste dal presente contratto': the pages do not say whether an unpaid leave or a strike is one. The file takes every absence without pay.
    - OPEN: the reader sees a second measure for the 13th and the 14th, less supported where a rule on the month is written: a share of the days, 1,150 of 1,200 for a leave from the 1st to the 15th of April and 1,196.67 for a day. The file counts by month, as the clauses of these texts on the fractions of the month say.

??? note "Controllo 2026-12-31: claude-sonnet-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid absence, read on the page text of the signed agreement with the rule of the file beside it.

    - PDF page 201, 210: Art. 187 p.201: daily quota = monthly/26. Art. 207 covers unjustified absence only. Minor coops (Title XV) separate.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q` | Quadro — middle managers with coordination and responsibility (L. 190/1985) | € 2,322.33 | 2027-03-01 |
| `1` | Livello 1 — senior specialists and team coordinators | € 2,112.86 | 2027-03-01 |
| `2` | Livello 2 — highly qualified workers, responsible for complex processes | € 1,839.64 | 2027-03-01 |
| `3S` | Livello 3S — senior skilled workers, multi-competency roles | € 1,639.29 | 2027-03-01 |
| `3` | Livello 3 — skilled workers, complex tasks requiring specific competencies | € 1,520.91 | 2027-03-01 |
| `4S` | Livello 4S — intermediate between 4 and 3, specialised operations | € 1,411.62 | 2027-03-01 |
| `4` | Livello 4 — qualified workers with autonomous task execution | € 1,311.43 | 2027-03-01 |
| `5` | Livello 5 — semi-skilled workers, routine operations with basic training | € 1,183.91 | 2027-03-01 |
| `6` | Livello 6 — entry-level workers, basic operations | € 910.71 | 2027-03-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

!!! warning "distribuzione-cooperativa-ancc/vacancy_allowance_2027 · base_salary · effetto sugli importi: yes · awaiting_publication"
    INDENNITÀ DI VACANZA CONTRATTUALE (art. 9 A c. 5, renewal of 2024, CNEL 183889 p. 3): the CCNL expires on 31 March 2027. Without an agreement, 'dopo un periodo di 6 mesi dalla data di scadenza del CCNL', or from the platform when later, the worker is owed 'un elemento provvisorio della retribuzione (c.d indennità di vacanza contrattuale) per quattordici mensilità', 30% of the forecast IPCA net of imported energy of the year on the minimi and the ex contingenza. The forecast of 2027 is not published and the renewal is not known: the runs from 1 October 2027 do not hold it.

    **Quando:** si applica `base_salary`; dal 2027-10-01.

    **Come si risolve:** Renewed by 30 September 2027: resolve it on the new text. Otherwise add the element of art. 9 from 1 October 2027 at 30% of the 2027 forecast.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=H016 | tabella_retributiva | 2024-03-29 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=H016) |
| https://olympus.uniurb.it/index.php?option=com_content&view=article&id=31717:coop29324&catid=262&Itemid=139 | altro | 2024-03-29 | [↗](https://olympus.uniurb.it/index.php?option=com_content&view=article&id=31717:coop29324&catid=262&Itemid=139) |
| https://ilccnl.it/contratto/ccnl/cooperative-di-consumo | tabella_retributiva | 2024-03-29 | [↗](https://ilccnl.it/contratto/ccnl/cooperative-di-consumo) |
| Ipotesi di accordo di rinnovo del CCNL per i dipendenti da imprese della distribuzione cooperativa, Roma 29 marzo 2024 (deposito CNEL, accordo 183889, scansione firmata) | cnel | 2024-03-29 | [↗](https://archiviocontrattiapi.cnel.it/cne/cne-sa-0002/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/183889) |
| CCNL per i dipendenti da imprese della distribuzione cooperativa, testo definitivo 22 dicembre 2011 (CNEL H016, deposito 92765) | cnel | 2011-12-22 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/92765) |

??? note "Note di copertura"
    SALARY MODEL: split. base_salary = minimo tabellare only. fixed_allowances per level: (1) CONTINGENZA frozen since January 1993, level-specific constant; (2) TERZO_ELEMENTO 3.07 EUR all levels, constant; (3) INDENNITA_FUNZIONE 250.76 EUR, Q only, constant since 2008. Total monthly = base_salary + CONTINGENZA + TERZO_ELEMENTO (+ INDENNITA_FUNZIONE for Q). Verified against kitech.it Dec 2025 table: Q=2985.20 (expected 2985.23), L1=2533.93 (expected 2533.96), L4=1763.99 (expected 1764.02). 3-cent gap = TERZO_ELEMENTO rounding (3.07 filcams vs 3.10 kitech); filcams used.
    
    MODELLED TRANCHES: 2025-05-01 (third tranche, source-confirmed from filcams.cgil.it and kitech.it), 2025-12-01 (fourth tranche, confirmed), 2026-11-01 (fifth, derived), 2027-03-01 (sixth and final, derived). April 2023 and April 2024 tranches not modelled — pre-signing period. Derivation method: per-level ratios from confirmed Dec 2025 L4 increments (35 EUR/tranche); validated by independent check pre-2023 Q minimo = 1,897.32 EUR matching search snippet.
    
    ADDITIONAL MONTHS: 14 (tredicesima December + quattordicesima June). Source: CCNL text (olympus.uniurb.it summary, kitech.it).
    
    SENIORITY (Art. 182 of the testo ufficiale 2011, PDF pp. 195-196): ten triennial scatti of the service 'a decorrere dal 21° anno di età' (counted_from_age 21, from SeniorityFact.birth_date; without it the service counts from the start; c. 2 is the transition of 1 July 1975, kept as the first hire the rule covers), fixed amounts 'Dal 1° aprile 1987': Q 27,82, I 26,64, II 24,52, III 21,79, IV 19,93, V 18,84, VI 16,51, paid from the month after the triennium (c. 5). The economic renewal 2019 (CNEL 100291) replaces only art. 185 and the 2024 renewal (CNEL 183889) does not amend art. 182.
    
    INPS: uses 2026-terziario.json (terziario sector). No bilateral fund substituting INPS contributions. CNEL code: H016.
    
    APPRENTICESHIP (2024 RENEWAL): art. 75 of the signed ipotesi of 29 March 2024 (CNEL 183889, p. 43, read on the image of the page) keeps the under-classification of the 2020 text: 'di due livelli inferiori [...] per i primi 24 mesi dal 4° livello al 1° livello e di un livello inferiore [...] per la restante durata dello stesso'; 'di un livello inferiore [...] per l'intera durata del percorso di apprendistato per il 5° livello'. Tracks livelli_1_a_4 (1, 2, 3S, 3, 4S, 4) and livello_5 unchanged. The text does not settle whether 4S and 3S are levels of the count: they are counted, the reading more favourable to the worker, and the other one is declared with its amounts in the provenance of the track.
    
    HOURLY DIVISOR: Art. 187 c. 2 (2011 official text, p. 201): 165 for the normal week of 38 hours (art. 113 c. 1), 167 for 38.5, 168 for 39 and 40, 182 for 42, 184 from 42.5 to 44. The engine keeps 165 and reads the others from Employment.full_time_weekly_hours (38.5, 39, 40, 42, 42.5, 43, 43.5, 44); for the life of that contract, the staff hired after its signature work 40 hours (art. 113 c. 5) and state it. The cooperative minori of title XV keep their own 40-hour week and divisor (art. 187 c. 3, art. 147): not told apart.
    
    MODELLED TRANCHES (Nov 2026 / Mar 2027): confirmed by studioagostini.org (secondary source, June 2024 commentary on the Mar 2024 renewal). L4 increments: +35.00 EUR (01/11/2026), +40.00 EUR (01/03/2027). L1 increments: +56.39 EUR (01/11/2026), +64.44 EUR (01/03/2027). All per-level values match the reparametrized ratio from confirmed prior tranches. Source: studioagostini.org/ccnl-distribuzione-cooperativa-aumenti-fino-a-240-euro/
    
    INDENNITA_FUNZIONE (Q): 250.76 EUR constant throughout 2023-2027 contract. Confirmed at Dec 2025 by kitech.it, unchanged since at least 2008. The 2024 renewal (IPSOA analysis, lavorofacile.it) modified Arts. 75 and 80-82 but did not alter the Q function allowance. Modelled with valid_from at the earliest salary period.
    
    UNA TANTUM: 350 EUR gross at L4 level (proportionally reparametrized per other levels), paid April 2024 and April 2025 to workers in service at 2024-03-29 signing date. One-off payment with no engine representation; deliberately excluded.
    
    PRE-SIGNING TRANCHES: April 2023 (retroactive) and April 2024 tranches not modelled. Coverage starts at 2025-05-01 (first source-confirmed post-signing tranche).
    
    TERZO ELEMENTO (art. 186 c. 4): 3,10 EUR a month in provinces without collective surpluses, as the signed text prints; the renewal of 29 March 2024 does not amend art. 186. A Filcams pay table 2025-2027 prints 3,07: a summary table, not a signed text, so the signed amount is used. Where collective surpluses are in force, the frozen provincial amounts apply instead (not modelled: they depend on local bargaining).
    
    PERMITS, LARGE COOPERATIVES (Allegato 13, Art. 113, Art. 115, Art. 61 C of the testo ufficiale 2011, signed 22 December 2011): a pool of 104 hours a year, 32 for the abolished holidays and 72 of reduction; the 38-hour week of Art. 113 c. 1 absorbs 96 of them and leaves 24 (8 plus 16 not absorbable, Art. 115 c. 1), the 40-hour week of the hires after the signing (Art. 113 c. 5) absorbs none (EmployerProfile/Employment full_time_weekly_hours); the hires after 22 December 2011 take the 72 hours at 50% after two years and 100% after four (Art. 61 C); a twelfth per whole month of service; not taken by 30 June of the next year, paid with the pay of that date, with no choice of the employer (Art. 115 c. 4). The 2019 and 2024 renewals do not amend these articles.
    
    PERMITS, IMPRESE MINORI (Title XV, Art. 147 as renewed on 29 March 2024, CNEL 183889 pp. 59-60): a 40-hour week for every worker (Employment full_time_weekly_hours 40: the 104 hours, not absorbed); in the small firms of one unit or up to 20 full-time staff a unit (EmployerProfile.subsector 'piccola_impresa_minore') 60 hours a year, read as the 32 of ex festività and 28 of reduction, plus 6 from 1 April 2025 and 6 from 1 April 2026 (72, aim 88). Their new hires take the hours in full: the ROL ramp of Art. 61 C does not reach this sub-sector.
    
    LEAVE AT TERMINATION (testo ufficiale 2011, p. 166 and Art. 187): ferie in twelfths, a fraction above fifteen days counting as a month, the indemnity 'dividendo per ventisei la retribuzione mensile di fatto'; the permit hours left at the hourly quota of Art. 187 (168 at 40 hours, 165 at 38).
    
    HOLIDAY ON A SUNDAY (Art. 132 c. 2-3 - Lavoro festivo, p. 164 (printed 162-163)): a listed holiday falling on a Sunday pays a further daily quota (1/26 of the monthly pay); 4 November, celebrated on the first Sunday of November, takes the same treatment.
    
    OVERTIME AND ORDINARY PREMIUMS (testo ufficiale 2011): overtime at the hourly quota of the retribuzione di fatto with 20% up to the 48th weekly hour, 25% beyond, 35% on holidays, 55% at night, the highest when several concur (Art. 126); ordinary night work 25% (Art. 121); work on the weekly rest day the premium of 35% alone (Art. 129); work on a holiday paid as holiday overtime (Art. 132 c. 1); ordinary Sunday work in an authorised opening takes no premium (Art. 128 c. 3). The bands previously came from an aggregator at 15/30/30/50%.
    
    FUNDS: Coopersalute (renewal 2024, art. 16): 14 EUR a month paid by the employer from January 2025 for the permanent workers, full or part time, and the apprentices, quadri excluded, with the 10% INPS solidarity contribution (the 30 EUR one-off enrolment fee is not modelled as a monthly charge); quadri (art. 58): 1,000 EUR a year by the employer and 100 EUR by the quadro; Previcooper: employer 1,55% and worker at least 0,55% of the TFR base for the enrolled worker (Employment.pension_fund). The employer names the health funds it pays (EmployerProfile.contractual_funds); none has an element in its place (Coopersalute is compulsory).
    
    SICKNESS WINDOW (art. 162 c. 1 III, CCNL 2011 PDF p. 182, confirmed by the renewal of 29 March 2024, CNEL 183889 p. 61): 'il periodo eccedente i 180 giorni, per anno solare, sia considerato di aspettativa senza retribuzione'. The 180 paid days are counted over the calendar year across episodes (sickness_rules.comporto_calendar_year); beyond them the job is kept unpaid until recovery.
    
    TERMINATION NOTICE (art. 200 of the 2011 text, unchanged by the renewals of 2019 and 2024): calendar days, the same for resignation; Quadri and I 60, 90, 120; II and III 30, 45, 60; IV and V 20, 30, 45; VI 15, 20, 20; up to 5, up to 10, over 10 years; from the next 1st or 16th; indemnity out of the TFR base (art. 202).
    
    SENIORITY OF LEVELS 3S AND 4S: the Art. 182 table has rows III and IV only, while the minimum table of the 2024 renewal (art. 185, p. 70) prints 3S and 4S apart; the file pays 3S the III amount (21,79) and 4S the IV amount (19,93), a reading the text does not state. Levels 3S and 4S are sub-levels of III and IV and take the increments of their row of art. 182 (maintainer decision of 2026-12-05).
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/distribuzione-cooperativa-ancc.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/distribuzione-cooperativa-ancc.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/distribuzione-cooperativa-ancc.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/distribuzione-cooperativa-ancc.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/distribuzione-cooperativa-ancc/example.py"
```
