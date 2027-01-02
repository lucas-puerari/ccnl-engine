# Registro tecnico: CCNL Area Sanità 2022-2024 — ARAN (Dirigenti Medici e Veterinari SSN)

| | |
|---|---|
| **Codice CNEL** | `S225` |
| **Settore** | Pubblica Amministrazione |
| **Famiglia** | `dirigenza-pubblica` |
| **Settore fiscale** | `pubblica-amministrazione` |
| **Ultimo rinnovo** | 2026-02-27 |
| **Lavoratori** | 133.021 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 105 su 117 |

[← Scheda del contratto](../dirigenza-sanitaria-medico-veterinaria-aran.md)

??? note "Firmatari"
    - ARAN
    - ANAAO ASSOMED
    - FEDERAZIONE CIMO-FESMED
    - AAROI EMAC
    - FASSID
    - FVM
    - UIL FPL
    - FEDERAZIONE CISL MEDICI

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
| **Provenienza delle regole** | 6 verified / 85 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-02-27 |
| **Ultimo controllo** | 2026-12-28 |
| **Ultimo aumento noto** | 2024-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-28 | gpt-6-sol (ai) | corrected |

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - single_rate_across_tier_threshold: Verified source PDF SHA-256. Art. 38(10) sets successive nine-, three- and six-month sickness bands. The agreement JSON already declares [1,10) at 1, [10,13) at 0.9, and [13,infinity) at 0.5. SickPayRules.target_rate(index) selects the tier for each sick-day index; classify_days

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** Art. 16 CCNL Area Sanità 27.2.2026 (PDF p. 23) and art. 80 CCNL 23.1.2024 (PDF p. 114), read on the text layer.

    - The indennità di direzione di struttura complessa is 10,525 EUR a year from 2022 and 11,157 EUR from 1 January 2024, on 13 payments, owed to the dirigente with an incarico di direzione di struttura complessa: added with the role 'direttore_sc'.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 61 c. 3 of the CCNL Area Sanità of 23 January 2024 (PDF p. 97), against the research of a separate model session.

    - The tabellare of 3,616.60 is the regime value of art. 61 c. 3 (47,015.77 a year from 2021), not an estimate; the anticipazione of 2022-2023 remains open.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly divisor of art. 59 against the research of a separate model session; quote checked on the source.

    - The hourly divisor is 156 (art. 59 c. 4), not the approximation 165.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Specificità of art. 65 against the research of a separate model session; quote checked on the source.

    - 704.88 replaced by 704.79 (9,162.22 / 13) for 2022-2024; the months before 2022 stay estimated.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:night], travel, none.shift_work.
    - Left out: bands[1:holiday]: quote quote_not_in_file.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Art. 67 (PDF p. 101) of the ipotesi of 28 September 2023; CCNL 2022-2024 checked for amendments.

    - Art. 67 cc. 3-4: the tredicesima accrues a 365th per day served; recorded as accrual_rule service_days_365.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Specificità before 2022 and the anticipazione 2022-2023: quotes located in the signed CCNL 19.12.2019 and the RGS IVC 2022 table by sha256 and page.

    - Art. 90 bis c. 1: 8,476.34 a year with the tredicesima from 2019, 652.03 a month; the bundle estimated 704.88.
    - Anticipazione 2022-2023 (CCNL 27.2.2026 art. 11 c. 1): 10.44 from April 2022, 17.41 from July 2022, 13 monthly pays, absorbed from 2024.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Holiday service allowance of art. 77 c. 2 of the CCNL Area Sanità 2019-2021, checked against the CCNL 2022-2024.

    - The file had no holiday band; art. 77 c. 2 pays 2,55 euro an hour of service on a holiday.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Posizione parte fissa (art. 14), specificità (art. 15) of the CCNL 27.2.2026 and esclusività (art. 64) of the CCNL 23.1.2024, from the signed ARAN texts.

    - The file paid no indennità di esclusività (3.199,37 to 23.461,08 a year) and no parte fissa of the posizione; the specificità of the ex II livello was missing.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The tariffa oraria of overtime of the dirigenza (art. 30 CCNL 19.12.2019, art. 31 CCNL 23.1.2024, art. 8 CCNL 27.2.2026) against the signed texts.

    - The rate of 34,73 for 'straordinario notturno o festivo' was applied to night holiday overtime only; it now prices night or holiday overtime.
    - The rate of 40,07 for 'straordinario notturno-festivo' was missing.
    - The rates started on 1.3.2026: the rates of 1.1.2020 and 1.2.2024 are added, and the days before 1.1.2020 are a declared gap.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The clausola di garanzia of the retribuzione di posizione (art. 92 CCNL 19.12.2019, art. 71 CCNL 23.1.2024, art. 17 CCNL 27.2.2026) against the signed texts.

    - The guaranteed minimum was an outside-input limitation: it is now a top-up by incarico and years of service as dirigente, absorbed by the stated parte variabile.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 20 cc. 4 and 9 (PDF pp. 27-28), with arts. 41 and 59 of the CCNL of 23 January 2024: the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause reaches the pay by reference to a list without the 13th: the rateo rests on the civil code, and the opposite reading is written next to it. The amount does not change.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Open, with the two readings the file records: art. 20 c. 9 sends to letter c) of the pay definitions, which leaves out the rateo of the 13th that letter d) adds, while art. 20 c. 4 speaks of the 'retribuzione spettante per il periodo di mancato preavviso'.
    - Silent on the indemnity in the TFR base: out of it, as the file has it by default.
    - No clause on the notice, its pay or the TFR differs between medici, veterinari and the other executives.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The advance of the 2025-2027 renewal: the RGS table of 2025, L. 207/2024 art. 1 c. 128 on Normattiva and the clause of the CCNL that keeps it.

    - The advance of the 2025-2027 renewal, 0.6% of the tabellare from April 2025 and 1% from July 2025, was not in the file.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Leaves the administration pays itself: CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 41 c. 2 (congedi dei genitori); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 41 c. 2 (congedi dei genitori); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 41 c. 3 (congedi dei genitori); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 41 c. 4 (congedi dei genitori); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 36 c. 3 (congedi per le donne vittime di violenza); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 35 c. 1 (assenze previste da particolari disposizioni di legge).

    - The leaves had the INPS indemnity of the private sector, free of contributions, in place of the pay of the administration; the sickness of a child was deducted.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The pay of a day and of an hour without pay: CCNL Area Sanità 23.1.2024 arts. 27 and 59.

    - The day was 7.6 hours at 1/156 of the monthly pay (4.87%), from the working time of art. 27: art. 59 c. 3 prints 1/26 (3.85%).
    - The hourly base was minimo_tabellare without a source: art. 59 cc. 4-5 divide the monthly pay by 156, as the file of the other managers of the same agreement records.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 33 cc. 2 and 4 (assenze giornaliere retribuite); L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** Whether the hours of an unpaid absence on one date stop at the day: art. 59 cc. 3-5 (PDF p. 96) and art. 27 c. 15 (p. 50) of the CCNL of 23 January 2024, and a search for the strike in the texts of 2019, 2024 and 2026.

    - The hours of one date had no limit: 7 hours and 36 minutes took off 273.14 where the day is 215.64. They stop at the day, our reading.
    - The strike is named only for the staff exempted from it and for the fixed-term contracts: no clause prices its hours.

??? note "Controllo 2026-12-28: gpt-6-sol"
    **Ambito:** The quoted festive rates against the overtime bands of a Sunday worked with the weekly rest on another day.

    - The festive band also covers a Sunday worked with the weekly rest on another day. From March 2026: 4.01 euro an hour more by day, 5.34 at night.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `VETERINARIO_AD_ESAURIMENTO` | Closed non-exclusive veterinary classification | € 2,803.58 | 2024-01-01 |
| `MEDICO_AD_ESAURIMENTO` | Closed non-exclusive medical classification | € 2,195.85 | 2024-01-01 |
| `EX_MEDICO_CONDOTTO` | Former non-exclusive municipal physician (all-in pay) | € 683.83 | 2024-01-01 |
| `DIRIGENTE` | Dirigente medico o veterinario SSN (rapporto esclusivo o non esclusivo) | € 3,846.60 | 2024-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "dirigenza-sanitaria-medico-veterinaria-aran/approximate_hourly_divisor · workplace_injury · effetto sugli importi: unknown · chiuso con una fonte"
    Hourly divisor 156 (Art. 59 c. 4 of the CCNL Area Sanità of 23 January 2024, PDF p. 96, confirmed by the CCNL of 27 February 2026): 'La retribuzione oraria si ottiene dividendo le corrispondenti retribuzioni mensili di cui al comma 2 per 156'. The divisor 40 of art. 27 c. 3 counts the further hours of the retribuzione di risultato, not the hourly pay.

    **Ambito registrato:** si applica `workplace_injury`.

    **Nota di chiusura:** Resolved: art. 59 c. 4 read on 2026-11-15, divisor 156.

!!! note "dirigenza-sanitaria-medico-veterinaria-aran/specificita_pre_2025_estimated · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    Specificità medico-veterinaria: 8,476.34 a year with the tredicesima from 2019 (CCNL 19.12.2019 art. 90 bis c. 1, PDF p. 109) = 652.03 a month; 9,162.22 = 704.79 from 2022 (CCNL 23.1.2024 art. 65 c. 1); 9,466.00 = 728.15 from 2025 (CCNL 27.2.2026 art. 15 c. 1). The 704.88 estimated before 2022 is replaced.

    **Ambito registrato:** si applica `base_salary`; prima del 2022-01-01.

    **Nota di chiusura:** Resolved: art. 90 bis of the CCNL 19.12.2019 read (review of 2026-12-04).

!!! note "dirigenza-sanitaria-medico-veterinaria-aran/tabellare_pre_2024_estimated · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    TABELLARE 2022-2023: 3,616.60 a month (CCNL 23.1.2024 art. 61 c. 3) plus the anticipazione of L. 234/2021 c. 609 that the CCNL 27.2.2026 art. 11 c. 1 confirms: 10.44 from April 2022 and 17.41 from July 2022 to December 2023 (RGS IVC 2022 table), allowance ANTICIPAZIONE_2022_2023, absorbed by the 230 euro of 2024.

    **Ambito registrato:** si applica `base_salary`; prima del 2024-01-01.

    **Nota di chiusura:** Resolved: RGS IVC 2022 table (review of 2026-12-04).

### Senza effetto sugli importi

!!! note ""
    Questo file modella solo la componente medico-veterinaria del CCNL Area Sanità 27.02.2026. Il medesimo CCNL copre anche altri dirigenti sanitari (psicologi, farmacisti, biologi, fisici, chimici), modellati in 'dirigenza-sanitaria-area-sanita-aran.json'. Entrambi i file condividono codice CNEL S225.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| CCNL Area Sanità 2022-2024 (27.02.2026). Art. 11 (incrementi stipendio tabellare: +230€/mese da 1/1/2024, valore a regime 50.005,77€/anno per 13 mensilità). Art. 15 (indennità specificità medico-veterinaria rideterminata in 9.466,00€/anno per 13 mensilità dal 31/12/2024). Art. 14 (retribuzione di posizione). Campo di applicazione: dirigenti medici, sanitari, veterinari e professioni sanitarie SSN. | altro | 2026-02-27 | [↗](https://www.aranagenzia.it/wp-content/uploads/2026/02/2026.02.27-CCNL-Area-sanita-2022-2024-3.pdf) |
| Riepilogo economico del CCNL Area Sanità 2022-2024. Conferma importi tabellari e indennità. | altro | 2026-02-28 | [↗](https://openssn.marcopingitore.it/ccnl-dirigenza-sanitaria-2022-2024/2026/02/28/9222/) |
| SIMPLIFICATION: codice CNEL S225 da fonte secondaria (ilccnl.it). Non riportato nel testo ufficiale ARAN. | altro | — | [↗](https://ilccnl.it/ccnl/dirigenti---dirigenza-medica-e-veterinaria/dirigenti---sanita-medici-e-veterinari-dal-010195) |

??? note "Note di copertura"
    Clausola di garanzia della retribuzione di posizione (Art. 17): the allowances GARANZIA_POSIZIONE_* pay the guaranteed minimum by years of service less the parte fissa; the parte variabile stated by the caller absorbs them.
    
    Layer 2 implemented. Part-time: engine scales by part_time_pct. Fixed-term: PA is excluded from NASpI addizionale (lavoratori delle pubbliche amministrazioni in statutory exclusion list per INPS guidance); fixed_term_additional_rate=0.000 in tax file. Apprenticeship: no ARAN CCNL defines percentage or under-classification tracks; narrow high-qualification form under D.Lgs. 81/2015 Art. 47 exists for research profiles but is not operationalized in any examined CCNL.
    
    Nessuno scatto automatico di anzianità per i dirigenti. Cadence=1 e maximum_count=0 riflettono l'assenza di progression automatica.
    
    CNEL S225 confermato da contratticcnl.it (/ccnl/s225/: "CCNL dell'Area Sanità (dirigenti)", deposito 19/12/2019, ARAN). Verificato 2026-09-09.
    
    Rinnovo 2025-2027: ARAN ha convocato primo tavolo il 22/07/2026 presentando quantificazione economica con risorse ordinarie pari al 5,40%. Trattativa in corso al 2026-09-09; nessun accordo firmato. Fonte: consulentidellavoro.vi.it, vet33.it.
    
    PENSION FUND. Perseo Sirio (1% + 1% of the retribuzione utile ai fini del TFR). Enrolment is a fact: the silenzio-assenso of the hires from 2 January 2019 (accordo ARAN 16/09/2021) is not inferred, nor the three months a fixed term needs to enrol. The TFR conferred stays a notional INPS accrual.
    
    Art. 16 CCNL 27.2.2026 (art. 80 CCNL 23.1.2024): the indennità di direzione di struttura complessa, 11,157 EUR a year on 13 payments from 2024 (10,525 from 2022), is paid with the role 'direttore_sc' at 858.23 a month (809.62 before 2024); the yearly amount differs from 13 payments by 1 cent of rounding.
    
    State only authorised turns. ShiftWorkEvent.service ordinary_guard or emergency_guard prices guards within working hours; do not enter Art. 77 ordinary supplements for the same turn. additional_guard is a distinct authorised night turn. additional_service takes actual hours, not the guard count; a locally authorised total can be entered instead of the national hourly rate. State appropriate radiology or judicial-police role eligibility; the worker does not receive two radiology allowances.
    
    For vertical reduced hours, state the actual WorkPattern and the full-time rota so only the scheduled-day share of the leave accrues. For the entry entitlement state recognised service across public employers. Exit cashout requires affirmative eligibility; the stored exit rate is not a reconstruction of a different vintage of unused leave.
    
    For a retained non-exclusive classification under Art. 12, use MEDICO_AD_ESAURIMENTO, VETERINARIO_AD_ESAURIMENTO or EX_MEDICO_CONDOTTO instead of DIRIGENTE. These levels price the legacy salary line, or the all-inclusive amount for the former municipal physician; other retained entitlements, if any, need their specifically established individual amounts. The advance for 2025-2027 is paid on each of them (1% of its own tabellare from July 2025). The advances of 2022 and 2023 are not computed: art. 12 gives no amount and the RGS table does not list these levels.
    
    For a specializzando covered by Art. 86(4) and (7), agreement signed 23 January 2024, PDF p. 124, state 32 weekly hours and a 38-hour full-time reference: EUR 3,846.60 x 32/38 gives EUR 3,239.24 of monthly tabellare. The training contract stipend is not added. State the role specializzando: the exclusivity is then reduced in the same proportion (Art. 86 c. 7), while a part-time dirigente keeps it whole (Art. 87 c. 10).
    
    TFR BASE. CCNL integrativo of 10 February 2004, art. 34 c. 1 (Area IV, sha256 b4ee0264ffa735f8e01255a57730c790e11c0de2728bc88b691d27f1503d9601, PDF p. 25), still recalled by CCNL 23.1.2024 art. 18 c. 5 (PDF p. 30): 'la retribuzione annua da prendersi a base per la liquidazione del trattamento di fine rapporto di lavoro ricomprende le seguenti voci: a) stipendio tabellare [...] c) tredicesima mensilità; d) retribuzione individuale di anzianità [...] f) retribuzione di posizione nella misura prevista dall’ultimo periodo dell’art. 8, comma 3 del CCNL 8 giugno 2000, II biennio economico 2000-2001; g) indennità di specificità medica, nella misura in godimento; h) indennità di esclusività, nella misura in godimento; i) indennità di struttura complessa, ove spettante'. So the tabellare, the national fixed position pay, the exclusivity, the specificity and the direction allowance are in the TFR base. INPDAP nota operativa n. 31 of 5 November 2008 (Allegato n. 2 to the INPS messaggio n. 1281 of 29 March 2019, PDF p. 3, https://servizi2.inps.it/MessaggiZIP/Messaggio%20numero%201281%20del%2029-03-2019_Allegato%20n%202.pdf, sha256 423b08a4bc294bc68b36ea250a24c52613ee364a3b5a2be9316fe7d8cd7dd83e) lists the same elements: 'Ai fini TFR sono utili le stesse voci valutabili ai fini IPS'. DECLARED READING: the variable position pay set by the Azienda is not counted, because lett. f) takes the position pay only at the national minimum; the INPDAP note conflicts with it and counts the position pay 'nelle componenti minima unificata e variabile in godimento'. State posizione_variabile with tfr_relevant=False, since an individual element enters the TFR base by default. DECLARED READING: the guaranteed top-up (GARANZIA_*) is in the base. The last sentence of c. 3 counts 'la retribuzione di posizione minima contrattuale – parte fissa e variabile' (read in CCNL of 8 June 2000, I biennio, Area IV, art. 49 c. 3, sha256 b790ac2c4959138cdbb87a061430d3bc2506ddbc8be7d26b96010fd4a413469a, PDF p. 63, and with the same words in the II biennio of the other Area, art. 7 c. 3; the text of art. 8 c. 3 itself was not found), and the guarantee of CCNL 23.1.2024 art. 71 (PDF pp. 107-108), now CCNL 27.2.2026 art. 17 (PDF p. 24), is today's contractual minimum: 'è garantito un valore minimo di retribuzione di posizione complessiva'. That c. 4 calls the top-up 'parte variabile della retribuzione di posizione' does not take it out, since the minimum counted has a variable part too. Only what the Azienda pays above the guarantee stays out: when the variable pay of the Azienda absorbs the top-up, state its part up to the guarantee as posizione_variabile_garantita, which enters the base, and the rest as posizione_variabile with tfr_relevant=False.
    
    Stipendio tabellare da Art. 11 CCNL 27.02.2026: incremento +230€/mese da 1/1/2024, valore a regime 50.005,77€/anno per 13 mensilità = 3.846,60€/mese. Art. 11 riferisce Art. 61 comma 3 CCNL 23.1.2024 come base preesistente.
    
    Indennità specificità medico-veterinaria dal 31/12/2024: Art. 15 comma 1 CCNL 27.02.2026, rideterminata in 9.466,00€/anno per 13 mensilità = 728,15€/mese. Applicazione: dirigenti medici e veterinari.
    
    Tredicesima mensilità: Art. 11 comma 1 ('per 13 mensilità'), confermato per tabellare e specificità.
    
    Campo di applicazione: Art. 1 CCNL 27.02.2026 — dirigenti medici, sanitari, veterinari e professioni sanitarie SSN. Questo file modella la sola componente medico-veterinaria.
    
    Signatari: frontespizio CCNL 27.02.2026. CGIL FP non ha firmato.
    
    RETRIBUZIONE DI POSIZIONE (art. 14 CCNL 27.2.2026): the parte fissa of each incarico is modelled by role; the parte variabile is graded by the azienda (c. 6) and the caller states it as IndividualElement code posizione_variabile (not as any other code, or the guarantee would not see it). The guaranteed minimum of art. 17 (6.798, 7.600, 9.100 from 2024; art. 71 CCNL 23.1.2024 5.665, 6.600, 7.900 from 2022) is the GARANZIA_POSIZIONE_* allowances: the minimum less the parte fissa, by years of service as dirigente (SeniorityFact.career_months), absorbed by the parte variabile, not paid with the rapporto non esclusivo or when the caller states the role valutazione_non_positiva.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/dirigenza-sanitaria-medico-veterinaria-aran.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/dirigenza-sanitaria-medico-veterinaria-aran.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/dirigenza-sanitaria-medico-veterinaria-aran.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/dirigenza-sanitaria-medico-veterinaria-aran.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/dirigenza-sanitaria-medico-veterinaria-aran/example.py"
```
