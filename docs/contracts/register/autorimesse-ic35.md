# Registro tecnico: CCNL Autorimesse, Noleggio Automezzi e Parcheggi (ANIASA)

| | |
|---|---|
| **Codice CNEL** | `IC35` |
| **Settore** | Autorimesse e noleggio automezzi |
| **Famiglia** | `servizi-automobilistici` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2025-12-09 |
| **Lavoratori** | 33.077 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 16 su 100 |

[← Scheda del contratto](../autorimesse-ic35.md)

??? note "Firmatari"
    - ANIASA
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

Semplificazioni documentate: 4. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 71 verified / 36 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-12-09 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-11-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | ai (ai) | corrected |
| 2026-12-13 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-31 | claude-sonnet-5-6 (ai) | confirmed |

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** The hourly divisors of the 42- and 44-hour weeks, Art. 40 (PDF p. 86) and the weeks of Art. 19 (PDF p. 43) of the 2022 stesura, text layer.

    - Art. 40: 191 for the custodians and night watchmen (44 hours, art. 19 a), 182 for the drivers (42 hours, art. 19 b), 173 for the 40-hour week: work_rules.time_supplements.week_divisors 42/182 and 44/191, hourly_divisor_weekly_hours 40.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Allegato 1 of the verbale of 9 December 2025 (p. 20, page image): the dates of the new minimi.

    - The third tranche runs 'dal mese di mar-27', not May 2027: the file missed March and April 2027 for every level; the amounts match.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 88 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - long_week_divisors: Art. 19 assigns 42 hours to car drivers and 44 to custodians/night watchmen (mixed duties: 40); art. 40 sets hourly divisors 182, 191, and 173 respectively. autorimesse-ic35.json already has 40/173 and week_divisors 42/182 and 44/191. load_contract calls with_week_divisor using r

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Parental indemnity supplement, Art. 68, PDF p. 113.

    - Added work_rules.insured_absence.parental: 0.8 up to 30 eligible days.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** The parental leave clause against the CCNL top-up encoding, by a separate model session.

    - Confirmed the rate and the cap of the clause.
    - Corrected: the counter of the days already topped up holds only the earlier leave events (documented and tested); the hourly leave, the pay base and adoption and foster care are recorded as limitation parental_top_up_scope.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** Parental hourly supplement, Art. 68 and Art. 79, PDF pp. 113–114, 124–125.

    - Art. 79(b): gli importi orari del trattamento economico si determinano dividendo la retribuzione giornaliera per la durata dell’orario giornaliero come determinato dalla lettera a);
    - Art. 68 grants 80% for the first 30 days and equates adoption and foster care; the current hourly event models half-days only.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto and sick pay against a second research of a separate model session; quotes checked on the source.

    - Added the comporto window of art. 60 (12 months within 36); the sick pay of the operai stays as it was, its two clauses being contradictory.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Ticket restaurant of art. 45 against the research of a separate model session; quotes checked on the text layer.

    - Added the daily meal benefit of 8.00 from 2023 and 10.00 from April 2027.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, easter_monday, 04-25, 05-01, 06-02, 06-29, 08-15, 10-04, 11-01, 11-04, 12-08, 12-25, 12-26, patron; divisor 26

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:night], bands[2:holiday], bands[3:rest_day], bands[4:sunday].
    - Left out: bands[1:night_early]: quote skipped; bands[5:day_shift]: quote skipped; bands[6:night_shift]: quote skipped; travel: kind quotas applied by hand.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (Art. 32, Trattamento economico/normativo, PDF p. 66): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant CONTINGENZA = true: Inclusa nella retribuzione base e quindi nella globale ridotta.
    - apprenticeship_pct_relevant EAR = true: Incluso nella retribuzione base e quindi nella globale ridotta.
    - apprenticeship_pct_relevant EDR = true: Incluso nella retribuzione base e quindi nella globale ridotta.
    - Clause: Agli apprendisti spettano gli istituti previsti dal vigente CCNL, in quanto applicabili, e, per quanto
concerne la retribuzione, la stessa è determinata come segue:
• nel primo anno: 85% della retribuzione globale;
• nel secondo anno: 90% della retribuzione globale.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256.

    - Sourced: parameters.accrual_rule.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[1:night_early], bands[5:day_shift], bands[6:night_shift].
    - Left out: bands[0:night]: the bundle already has a night band; bands[2:holiday]: the bundle already has a holiday band; bands[3:rest_day]: the bundle already has a rest_day band; bands[4:sunday]: the bundle already has a sunday band; travel: kind quotas applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Trasferta of art. 22 and the parental top-up of art. 68 and 79: quotes located in the cited file by sha256 with pdftotext, values read against the quotes.

    - Corrected: the research proposal put the abroad amounts 8.50 and 11.00 on the Italian bands of 12-18 and 18-24 hours; the text has 6.50 and 8.50 in Italy, 8.50 and 11.00 abroad.
    - Applied: work_rules.travel_allowance for the personale viaggiante (meal and overnight quotas in Italy and abroad, no trasferta up to 6 hours, bands of hours away with board and lodging in kind); the altro personale is refunded its costs; no TFR rule.
    - Applied: the parental top-up re-sourced to art. 68 of the 2025-2027 text; adoption and foster care counted from the entry into the family; the administrative hours of art. 79 are shares of the daily hours, deducted at the daily pay by 26 over the daily hours (work_rules.parental_hourly.daily_quota_hours); limitation parental_top_up_scope resolved.

??? note "Controllo 2026-12-11: ai"
    **Ambito:** CCNL 2025-2027, PDF p. 25, Indennità di funzione, checked with pdftotext against the full signed text.

    - Q1 receives EUR 67 and Q2 EUR 51 gross monthly from qualification; included in TFR and the 13th and 14th only, not the hourly overtime base or other contractual institutes; ordinary INPS/IRPEF applies.

??? note "Controllo 2026-12-13: claude-opus-5-5"
    **Ambito:** The notice, proposed by a separate model from the signed text in force in 2026 and checked on its pages.

    - Notice article read on PDF p. 99: every band of the table and the resignation rule checked against the proposal; 8 bands encoded.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The overtime bands and the hourly base: art. 21 (PDF p. 47, page image) and art. 40 (PDF p. 87) of the text of 2025-2027.

    - The hourly base left out contingenza, E.D.R. and E.A.R.: the retribuzione individuale of art. 40 holds them.
    - The four bands cited a secondary site: art. 21 confirms 25%, 50%, 65% and 75%.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The indennità di funzione (p. 25), 'utile ai soli fini del computo' of the TFR, the 13th and the 14th. Whether each is owed in a month wholly without pay.

    - IND_FUNZIONE: In a month wholly without pay it is not owed either (the general rule of the engine: nothing is due in a month that has no pay at all), while a month with one day paid keeps it whole. The clause does not say so for an unpaid leave: on the other reading that month still pays 51.00 or 67.00 by level.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The months the quattordicesima accrues over, its pay and its day of payment, Art. 44 - Quattordicesima mensilità, p. 91 (text layer).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.
    - The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June.
    - Added the day of payment of the same clause, by 15 July: a year plan paid it in June.

??? note "Controllo 2026-12-24: gpt-6-sol"
    **Ambito:** Blind reading of the clause by a separate model on the text layer of p. 91 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the clause names the twelve months, 1 July to 30 June.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.
    - Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same.
    - MATCH: paid by 15 July.

??? note "Controllo 2026-12-31: claude-sonnet-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid absence, read on the page text of the signed agreement with the rule of the file beside it.

    - PDF page 115: Art. 69 (title: assenza non retribuita) also covers "giorni lavorativi non prestati per qualsiasi causa". Art. 63 permessi also 1/26.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `Q1` | Livello Q1 (Quadro di primo livello) | € 2,319.11 | 2027-11-01 |
| `Q2` | Livello Q2 (Quadro di secondo livello) | € 2,319.11 | 2027-11-01 |
| `A1` | Livello A1 | € 2,319.11 | 2027-11-01 |
| `A2` | Livello A2 | € 2,183.36 | 2027-11-01 |
| `B1` | Livello B1 | € 1,991.05 | 2027-11-01 |
| `B2` | Livello B2 | € 1,900.55 | 2027-11-01 |
| `B3` | Livello B3 | € 1,821.35 | 2027-11-01 |
| `C1` | Livello C1 | € 1,753.48 | 2027-11-01 |
| `C2` | Livello C2 | € 1,561.16 | 2027-11-01 |
| `C3` | Livello C3 | € 1,448.04 | 2027-11-01 |
| `C4` | Livello C4 | € 1,131.27 | 2027-11-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "autorimesse-ic35/meal_voucher · welfare · effetto sugli importi: yes · chiuso con una fonte"
    TICKET RESTAURANT (Art. 45, PDF pp. 93-94, https://www.filtcgil.it/images/Contratti/Contratto_Aniasa_a_stampa_2025-2027.pdf, sha256 af0c6b2555f502ab52fcedb82b5d138093ef49499cac97ac19ec241e696f686d): 8.00 a day from 1 January 2023, 10.00 from 1 April 2027, 'per ogni giornata di effettivo lavoro', a day of at least 5 hours, paid hourly leave up to four hours counting as work. The caller states the qualifying days (meal_benefit_days); the engine posts them at parameters.meal_benefit_daily. The Sezione appalti (art. 85) leaves the buono pasto to company agreements and is outside this rate.

    **Ambito registrato:** voce informativa, non associata ai calcoli; dal 2023-01-01.

    **Nota di chiusura:** Resolved: art. 45 read on 2026-11-15; the qualifying days are a caller fact (meal_benefit_days).

!!! note "autorimesse-ic35/apprenticeship_percentages_2019 · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    APPRENTICESHIP (Art. 32, p. 65 of the text of 15 December 2022): at most 24 months; pay 'nel primo anno: 85% della retribuzione globale; nel secondo anno: 90%'. The renewal of 9 December 2025 does not amend art. 32; after 24 months the full pay of the level.

    **Ambito registrato:** si applica `base_salary`; tipo di rapporto: apprentice.

    **Nota di chiusura:** Resolved: 85% and 90% over 24 months, art. 32 of the 2022 text, read on 2026-11-06.

!!! note "autorimesse-ic35/parental_top_up_scope · parental_leave · effetto sugli importi: yes · chiuso con una fonte"
    PARENTAL TOP-UP (Art. 68 and 79, CCNL 2025-2027, PDF pp. 115 and 126, https://www.filtcgil.it/images/Contratti/Contratto_Aniasa_a_stampa_2025-2027.pdf, sha256 af0c6b2555f502ab52fcedb82b5d138093ef49499cac97ac19ec241e696f686d): 'Il congedo parentale dà diritto ad un’indennità del 30% fino a al compimento del 12° anno di età cosi come previsto dalla legge, elevato al 80% per i primi 30 giorni a carico aziendale, anche frazionato.' The 80% raises the INPS indemnity of 30%, so it is taken on the same base, the daily base of art. 23 D.Lgs. 151/2001. 'L’adozione e l’affido sono equiparati agli effetti del presente articolo alla maternità e paternità': the event states entered_family_on and the leave, its six years at 80% and its cohort are counted from it (art. 36 c. 2 D.Lgs. 151/2001, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2001-03-26;151~art36!vig=2026-11-28, sha256 2fb52855f90e71c30c30558182b4cc32ea94ac276f3725c98199317c7854f939: 'Il congedo parentale può essere fruito dai genitori adottivi e affidatari, qualunque sia l'età del minore, entro ((quattordici)) anni dall'ingresso del minore in famiglia, e comunque non oltre il raggiungimento della maggiore età.'; INPS circ. 95 of 26 May 2025, https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2025/05/Circolare_14931/Allegati/16094_Circolare-numero-95-del-26-05-2025.pdf, sha256 e322ce3c4a98ae904376f2db124f22f3dddd4e720ff813f3e4eed1832afbd7e2, p. 2: 'Per accedere all’indennità maggiorata, i periodi di congedo parentale devono essere fruiti entro il sesto anno di vita del figlio (o entro 6 anni dall’ingresso in famiglia del minore in caso di adozione o di affidamento e, comunque, non oltre il compimento della maggiore età).'; p. 5: 'Se, invece, il minore è nato o adottato, affidato/collocato dal 1° gennaio 2025, il diritto all’80% dell’indennità di congedo parentale spetta per massimo tre mesi a prescindere dalla fruizione del congedo di maternità o di paternità'). Art. 79 lets the administrative staff take the leave 'per multipli di un’ora, e comunque non inferiore a 2 (due) ore' and the others half the daily hours; 'gli importi orari del trattamento economico si determinano dividendo la retribuzione giornaliera per la durata dell’orario giornaliero': hours of leave are a share of the average daily hours, paid, topped up and deducted as that share of a day (the daily pay by 26 of art. 21, not the hourly divisor 173). The engine does not check the two-hour minimum or which staff takes which unit. The days topped up by earlier events are a caller fact (topped_up_days_before), like the INPS counters of the leave.

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved: art. 68 and 79 read on 2026-11-28; the pay base is the INPS one the 80% raises, adoption and foster care are counted from entered_family_on, the administrative hours are shares of the daily hours, and the earlier topped-up days are a caller fact.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: Sezione Appalti (Art. 81-89) excluded. The appalto sub-section defines a separate A1-SA to C4-SA level ladder with different tranche dates and amounts, for companies doing washing/shuttling/car prep on behalf of rental firms. Not modeled: out of scope for the main contract coverage.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.filtcgil.it/images/Contratti/Mobilita/ic35-verbale-accordo-09122025.pdf | altro | 2025-12-09 | [↗](https://www.filtcgil.it/images/Contratti/Mobilita/ic35-verbale-accordo-09122025.pdf) |
| https://www.comuneportofinomare.it/wp-content/uploads/CCNL-Autorimesse.pdf | altro | 2019-10-23 | [↗](https://www.comuneportofinomare.it/wp-content/uploads/CCNL-Autorimesse.pdf) |

??? note "Note di copertura"
    Salary model: split. base_salary = retribuzione tabellare (Allegato 1 of 2025-12-09 verbale); fixed_allowances = CONTINGENZA (per-level, frozen) + EDR (10.33 all levels, frozen since Protocollo Intesa 1992) + EAR (per-level, frozen; Art. 41 vigente CCNL; labeled 'E.A.S. CCNL 23/10/2019' in Allegato 1) + IND_FUNZIONE for Q1 (67) and Q2 (51). The function allowance is paid monthly from qualification, including the 13th and 14th and TFR, but excluded from other contractual institutes; it remains subject to INPS and IRPEF. The hourly base is minimo_e_anzianita and therefore does not include it.
    
    Hourly divisor 173 confirmed from 2019 CCNL primary source. Cross-check: 40h/week x 52 / 12 = 173.33, consistent with 173.
    
    Additional months: 14. The 2025-12-09 verbale page 5 explicitly states 'tredicesima, la quattordicesima mensilita' for fixed-term workers, confirming both for all workers.
    
    Q1, Q2, A1 share parametro 205 and identical paga base and contingenza per Allegato 1. Allegato 1 gives no salary basis for ordering among the three; order Q1 > Q2 > A1 is conventional.
    
    Seniority: biennial (cadence_months=24), max 9 tranches from 2019 CCNL primary source. No seniority modifications found in the 2025 renewal text reviewed; amounts treated as unchanged (absence of evidence, not positive confirmation).
    
    Apprenticeship: percentage type, 85/90/95 percent by year of contract. Source: 2019 CCNL primary source. The 2025 renewal does not address apprenticeship provisions (absence of evidence, not positive confirmation).
    
    Source status: the 2025-12-09 document is a signed 'ipotesi di accordo' (conditional agreement). OO.SS. were to dissolve the reserve by 31/01/2026. As of 2026-09-05 the January 2026 tranches are in effect per public reporting; formal scioglimento not independently verified. Source is a signatory union PDF and sufficient as primary source.
    
    Headcount: 41,438 workers (contratticcnl.it, CNEL/INPS archive, IC35, 2025).
    
    APPRENTICE SENIORITY (Art. 32, p. 65 of the CCNL Autonoleggio-Autorimesse 2022-2024, https://www.filtcgil.it/images/Contratti/Mobilit%C3%A0/CCNL-AUTONOLEGGIO-ANIASA_2022-2024.pdf, sha256 fafa013d5843ab750bb1f6e0ccad3b3c60e560ada3a07e576793f68e4d40196e): 'L'intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell'anzianità di servizio, nonché ai fini degli aumenti periodici di anzianità.' Reading: the apprentice matures the art. 42 increments, paid at the amounts of the level (seniority_increments.apprentice_level_amount).
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 60, CCNL 2025-2027, PDF p. 108, https://www.filtcgil.it/images/Contratti/Contratto_Aniasa_a_stampa_2025-2027.pdf, sha256 af0c6b2555f502ab52fcedb82b5d138093ef49499cac97ac19ec241e696f686d): 'Il diritto alla conservazione del posto in caso di malattia viene a cessare qualora il lavoratore con più periodi di malattia raggiunga in complesso dodici mesi di assenza nell'arco di 36 mesi consecutivi.' Modelled as sickness_rules.comporto_windows (365 days within 36 months). The sick pay is unchanged: for the operai art. 60 has both 100% to the 180th day of the calendar year and 100% for 6 months then 50% for 6, without saying which prevails.
    
    TRASFERTA (Art. 22, CCNL 2025-2027, PDF p. 49, https://www.filtcgil.it/images/Contratti/Contratto_Aniasa_a_stampa_2025-2027.pdf, sha256 af0c6b2555f502ab52fcedb82b5d138093ef49499cac97ac19ec241e696f686d): 'Gli importi di cui al precedente comma sono assorbiti dagli eventuali trattamenti aziendali più favorevoli in atto.' The engine pays the CCNL amounts; a more favourable company treatment is a daily_amount the event states. 'Nei casi in cui il personale venga comandato a prestare servizio fuori sede ai sensi del presente articolo, il ticket restaurant di cui all’articolo 45 non è dovuto.' The caller leaves those days out of meal_benefit_days. 'L’importo dell’indennità di trasferta di cui sopra viene aggiornato in base all’indice di inflazione programmata previsto, per l’anno di riferimento, indicato dal documento di programmazione economica finanziaria (d.p.e.f).' The text of 2025 restates the amounts of 1 January 2020 and no updated amount is published; the engine pays those. Art. 30 (PDF p. 60): 'Il lavoratore a tempo parziale ha diritto all’indennità di trasferta nella stessa misura dei lavoratori a tempo pieno.'
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/autorimesse-ic35.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/autorimesse-ic35.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/autorimesse-ic35.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/autorimesse-ic35.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/autorimesse-ic35/example.py"
```
