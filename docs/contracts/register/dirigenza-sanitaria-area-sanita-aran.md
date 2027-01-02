# Registro tecnico: CCNL Area Sanità 2022-2024 — ARAN (Dirigenti Sanitari: psicologi, farmacisti, biologi, fisici, chimici)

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
| **Clausole con risposta** | 90 su 101 |

[← Scheda del contratto](../dirigenza-sanitaria-area-sanita-aran.md)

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

Semplificazioni documentate: 1. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 4 verified / 63 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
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
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-28 | gpt-6-sol (ai) | corrected |

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** Art. 66 of the CCNL of 23 January 2024 and art. 15 of the CCNL of 27 February 2026, against the research of a separate model session.

    - The pre-2025 amount was an estimate of 104.34; the text gives 1,381.49 a year on 13 payments, 106.27 a month, from 1 January 2022; the 2025 amount starts on 1 January 2025.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly divisor of art. 59 against the research of a separate model session; quote checked on the source.

    - The hourly divisor is 156 (art. 59 c. 4), not the approximation 165.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.
    - Left out: bands[0:night]: quote skipped; bands[1:holiday]: quote skipped; none.shift_work: skipped.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], none.shift_work.
    - Left out: travel: kind expenses_only applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Retribuzione di posizione (art. 14 and 17 CCNL 27.2.2026) and its TFS/TFR relevance; overtime rates of art. 31 CCNL 23.1.2024 and art. 8 CCNL 27.2.2026; TFR relevance of the indennità di direzione di struttura complessa.

    - The overtime rate of 34.73 (notturno o festivo) was bound to night_holiday only: night and holiday overtime had no band and the notturno-festivo rate of 40.07 was missing. Three bands now, as art. 8 c. 3.
    - The overtime rates started on 2026-03-01 without provenance: the rates of art. 31 c. 3 CCNL 23.1.2024 (28.72, 32.33, 37.14) apply from 1 February 2024, the month after its signature.
    - The retribuzione di posizione is graded by the Azienda within the ranges of art. 14: the caller states the amount in godimento as a non-absorbable individual element on 13 months in the TFR base (INPDAP nota operativa n. 32/2008).
    - The indennità di direzione di struttura complessa was out of the TFR base; INPDAP nota operativa n. 32/2008 lists it as utile ai fini IPS and TFR.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 20 cc. 4 and 9 (PDF pp. 27-28), with arts. 41 and 59 of the CCNL of 23 January 2024: the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause reaches the pay by reference to a list without the 13th: the rateo rests on the civil code, and the opposite reading is written next to it. The amount does not change.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Open, with the two readings the file records: art. 20 c. 9 sends to letter c) of the pay definitions, which leaves out the rateo of the 13th that letter d) adds, while art. 20 c. 4 speaks of the 'retribuzione spettante per il periodo di mancato preavviso'.
    - Silent on the indemnity in the TFR base: out of it, as the file has it by default.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The advance of the 2025-2027 renewal: the RGS table of 2025, L. 207/2024 art. 1 c. 128 on Normattiva and the clause of the CCNL that keeps it.

    - The advance of the 2025-2027 renewal, 0.6% of the tabellare from April 2025 and 1% from July 2025, was not in the file.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Leaves the administration pays itself: CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 41 c. 2 (congedi dei genitori); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 41 c. 2 (congedi dei genitori); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 41 c. 3 (congedi dei genitori); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 41 c. 4 (congedi dei genitori); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 36 c. 3 (congedi per le donne vittime di violenza); CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 35 c. 1 (assenze previste da particolari disposizioni di legge).

    - The leaves had the INPS indemnity of the private sector, free of contributions, in place of the pay of the administration; the sickness of a child was deducted.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The pay of a day and of an hour without pay: CCNL Area Sanità 23.1.2024 arts. 27 and 59.

    - The day was 7.6 hours at 1/156 of the monthly pay (4.87%), from the working time of art. 27: art. 59 c. 3 prints 1/26 (3.85%).

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: CCNL Area Sanità 2019-2021, sottoscritto il 23 gennaio 2024 (ARAN), Art. 33 cc. 2 and 4 (assenze giornaliere retribuite); L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

??? note "Controllo 2026-12-25: claude-opus-5-6"
    **Ambito:** Whether the hours of an unpaid absence on one date stop at the day: art. 59 cc. 3-5 (PDF p. 96) and art. 27 c. 15 (p. 50) of the CCNL of 23 January 2024, and a search for the strike in the texts of 2019, 2024 and 2026.

    - The hours of one date had no limit: 7 hours and 36 minutes took off 195.32 where the day is 154.20. They stop at the day, our reading.
    - The strike is named only for the staff exempted from it and for the fixed-term contracts: no clause prices its hours.

??? note "Controllo 2026-12-28: gpt-6-sol"
    **Ambito:** The quoted festive rates against the overtime bands of a Sunday worked with the weekly rest on another day.

    - The festive band also covers a Sunday worked with the weekly rest on another day. From March 2026: 4.01 euro an hour more by day, 5.34 at night.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `DIRIGENTE` | Dirigente sanitario SSN (psicologo, farmacista, biologo, fisico, chimico, dirigente professioni sanitarie) | € 3,846.60 | 2024-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "dirigenza-sanitaria-area-sanita-aran/approximate_hourly_divisor · workplace_injury · effetto sugli importi: unknown · chiuso con una fonte"
    Hourly divisor 156 (Art. 59 c. 4 of the CCNL Area Sanità of 23 January 2024, PDF p. 96, confirmed by the CCNL of 27 February 2026): 'La retribuzione oraria si ottiene dividendo le corrispondenti retribuzioni mensili di cui al comma 2 per 156'. The divisor 40 of art. 27 c. 3 counts the further hours of the retribuzione di risultato, not the hourly pay.

    **Ambito registrato:** si applica `workplace_injury`.

    **Nota di chiusura:** Resolved: art. 59 c. 4 read on 2026-11-15, divisor 156.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| CCNL Area Sanità 2022-2024 (27.02.2026). Art. 11 (tabellare: +230€/mese da 1/1/2024, valore 50.005,77€/anno per 13 mensilità). Art. 15 comma 3 (indennità specificità sanitaria rideterminata in 1.614,46€/anno per 13 mensilità dal 31/12/2024). Campo di applicazione: dirigenti sanitari non medici (psicologi, farmacisti, biologi, fisici, chimici, dirigenti professioni sanitarie). | altro | 2026-02-27 | [↗](https://www.aranagenzia.it/wp-content/uploads/2026/02/2026.02.27-CCNL-Area-sanita-2022-2024-3.pdf) |
| Riepilogo economico del CCNL Area Sanità 2022-2024. | altro | 2026-02-28 | [↗](https://openssn.marcopingitore.it/ccnl-dirigenza-sanitaria-2022-2024/2026/02/28/9222/) |
| SIMPLIFICATION: codice CNEL S225 da fonte secondaria (ilccnl.it). Non riportato nel testo ufficiale ARAN. | altro | — | [↗](https://ilccnl.it/ccnl/dirigenti---dirigenza-medica-e-veterinaria/dirigenti---sanita-medici-e-veterinari-dal-010195) |

??? note "Note di copertura"
    RETRIBUZIONE DI POSIZIONE (CCNL Area Sanità 2022-2024 of 27 February 2026, art. 14, PDF p. 19-22, https://www.aranagenzia.it/wp-content/uploads/2026/02/2026.02.27-CCNL-Area-sanita-2022-2024-3.pdf, sha256 78f817dd3665df879f652b9778aeb634037664143ae195c2278d608efce4513a): 'Ad ogni dirigente è riconosciuta una retribuzione di posizione correlata a ciascuna delle tipologie d’incarico di cui all’art. 22 (Tipologie d’incarico) del CCNL 23.1.2024. Essa è fissa e ricorrente ed è corrisposta, con oneri a carico del fondo di cui all’art. 18, comma 1 (Fondi aziendali) per tredici mensilità.' It is a parte fissa by type of incarico (c. 3, from 1.1.2024, a year for 13 months: direzione di struttura complessa of the dirigenza sanitaria and of the professioni sanitarie 20.312,00; struttura semplice dipartimentale 14.935,00; struttura semplice 13.143,00; altissima professionalità 14.935,00 or 13.143,00; alta specializzazione 8.034,00; consulenza, studio, ricerca 6.798,00; incarico professionale iniziale 2.511,00) plus a parte variabile the Azienda grades within the maxima of c. 4 (c. 6-8); a dirigente with a non-exclusive relationship gets 65% of the parte fissa only (c. 9); art. 17 guarantees a minimum complessiva by seniority (6.798,00, 7.600,00, 9.100,00). Pass the signed appointment as an incarico role for the national fixed rate; do not also submit that fixed portion as an individual element. Submit only the employer-set variable portion as posizione_variabile, with extra_months selected as applicable. The guarantee, when due, absorbs this portion before paying the residual. TFS and TFR (INPDAP nota operativa n. 32 of 5 November 2008, Allegato n. 3 to the INPS messaggio n. 1281 of 29 March 2019, PDF p. 3, https://servizi2.inps.it/MessaggiZIP/Messaggio%20numero%201281%20del%2029-03-2019_Allegato%20n%203.pdf, sha256 0f11d9163bf57f2f618d4623a5df29ab99c4bb88be103cd15080ebcc7784c172): 'Si rammenta che sono utili ai fini IPS i seguenti elementi retributivi: [...] - retribuzione di posizione nelle componenti minima unificata e variabile in godimento (per 13 mensilità)' and 'Ai fini TFR sono utili le stesse voci valutabili ai fini IPS'. The reading followed on the variable part is in the note TFR BASE.
    
    Layer 2 implemented. Part-time: engine scales by part_time_pct. Fixed-term: PA is excluded from NASpI addizionale (lavoratori delle pubbliche amministrazioni in statutory exclusion list per INPS guidance); fixed_term_additional_rate=0.000 in tax file. Apprenticeship: no ARAN CCNL defines percentage or under-classification tracks; narrow high-qualification form under D.Lgs. 81/2015 Art. 47 exists for research profiles but is not operationalized in any examined CCNL.
    
    Nessuno scatto automatico di anzianità. maximum_count=0.
    
    Pre-2024 tabellare 3.616,60€/mese = back-calculation dal valore 2024 (3.846,60) sottraendo +230€ (Art. 11 CCNL 27.02.2026). L'incremento +230€ è riportato esplicitamente nel testo ufficiale ARAN; la back-calculation è quindi aritmeticamente esatta rispetto alla fonte primaria.
    
    CNEL S225 confermato: identico al CNEL del file gemello 'dirigenza-sanitaria-medico-veterinaria-aran.json' (stesso CCNL Area Sanità 27.02.2026). La fonte secondaria ilccnl.it riporta S225 consistente con la nomenclatura ARAN.
    
    Questo file e 'dirigenza-sanitaria-medico-veterinaria-aran.json' derivano dallo stesso CCNL Area Sanità 27.02.2026 (unico testo). La distinzione in due file è una scelta strutturale: le diverse indennità di specificità (Art. 15 c.1 per medici/veterinari vs Art. 15 c.3 per sanitari non medici) giustificano contratti separati nel motore.
    
    Malattia: 100% mesi 1-9, 90% mesi 10-12, 50% mesi 13-18, comporto max 18 mesi (540 gg) — Art. 38 CCNL 23.01.2024 Area Sanità. Modellato con SicknessTier; ogni giorno di malattia riceve il tasso del mese dell'episodio in cui cade, anche in un periodo di paga a cavallo di una soglia.
    
    PENSION FUND. Perseo Sirio (1% + 1% of the retribuzione utile ai fini del TFR). Enrolment is a fact: the silenzio-assenso of the hires from 2 January 2019 (accordo ARAN 16/09/2021) is not inferred, nor the three months a fixed term needs to enrol. The TFR conferred stays a notional INPS accrual.
    
    Art. 16 CCNL 27.2.2026 (art. 80 CCNL 23.1.2024): the indennità di direzione di struttura complessa, 11,157 EUR a year on 13 payments from 2024 (10,525 from 2022), is paid with the role 'direttore_sc' at 858.23 a month (809.62 before 2024); the yearly amount differs from 13 payments by 1 cent of rounding.
    
    SPECIFICITA SANITARIA: EUR 1,381.49 a year including the 13th (106.27 a month) from 1 January 2022 (CCNL 23.1.2024 art. 66, PDF p. 101), EUR 1,614.46 (124.19) from 1 January 2025 (CCNL 27.2.2026 art. 15 c. 3, PDF p. 23).
    
    State only authorised turns. ShiftWorkEvent.service ordinary_guard or emergency_guard prices guards within working hours; do not enter Art. 77 ordinary supplements for the same turn. additional_guard is a distinct authorised night turn. additional_service takes actual hours, not the guard count; a locally authorised total can be entered instead of the national hourly rate. State appropriate radiology or judicial-police role eligibility; the worker does not receive two radiology allowances.
    
    For vertical reduced hours, state the actual WorkPattern and the full-time rota so only the scheduled-day share of the leave accrues. For the entry entitlement state recognised service across public employers. Exit cashout requires affirmative eligibility; the stored exit rate is not a reconstruction of a different vintage of unused leave.
    
    For a specializzando covered by Art. 86(4) and (7), agreement signed 23 January 2024, PDF p. 124, state 32 weekly hours and a 38-hour full-time reference: EUR 3,846.60 x 32/38 gives EUR 3,239.24 of monthly tabellare. The training contract stipend is not added. State the role specializzando: the exclusivity is then reduced in the same proportion (Art. 86 c. 7), while a part-time dirigente keeps it whole (Art. 87 c. 10).
    
    TFR BASE. CCNL integrativo of 10 February 2004, art. 34 c. 1 (Area III, sha256 19dbd6c659a1d9b3116762a140aa47b36159d801234d742e68a56b2731e9f514, PDF p. 23), still recalled by CCNL 23.1.2024 art. 18 c. 5 (PDF p. 30): 'la retribuzione annua da prendersi a base per la liquidazione del trattamento di fine rapporto di lavoro ricomprende le seguenti voci: a) stipendio tabellare [...] c) tredicesima mensilità; d) retribuzione individuale di anzianità [...] f) retribuzione di posizione, nella misura prevista dall'ultimo periodo dell'art. 7, comma 3 del CCNL II biennio economico 2000-2001; g) indennità di esclusività di rapporto per i dirigenti sanitari; h) indennità di struttura complessa, ove spettante'. So the tabellare, the national fixed position pay, the exclusivity, the specificity and the direction allowance are in the TFR base. INPDAP nota operativa n. 32 of 5 November 2008 (Allegato n. 3 to the INPS messaggio n. 1281 of 29 March 2019, PDF p. 3, https://servizi2.inps.it/MessaggiZIP/Messaggio%20numero%201281%20del%2029-03-2019_Allegato%20n%203.pdf, sha256 0f11d9163bf57f2f618d4623a5df29ab99c4bb88be103cd15080ebcc7784c172) lists the same elements: 'Ai fini TFR sono utili le stesse voci valutabili ai fini IPS'. DECLARED READING: the indennità di specificità sanitaria, created in 2024, counts too, since CCNL 23.1.2024 art. 66 c. 1 (PDF p. 101) gives it 'la medesima natura dell’indennità di specificità medico-veterinaria', which the same art. 34 counts for the medici. DECLARED READING: the variable position pay set by the Azienda is not counted, because lett. f) takes the position pay only at the national minimum; the INPDAP note conflicts with it and counts the position pay 'nelle componenti minima unificata e variabile in godimento'. State posizione_variabile with tfr_relevant=False, since an individual element enters the TFR base by default. DECLARED READING: the guaranteed top-up (GARANZIA_*) is in the base. The last sentence of c. 3 counts 'la retribuzione di posizione minima contrattuale – parte fissa e variabile' (art. 7 c. 3, CCNL of 8 June 2000, II biennio 2000-2001, sha256 aeb135f29ad5af362a10f3da38f1f054d2341bb73aac7eb8e6b2fc942e44ece5, PDF p. 9), and the guarantee of CCNL 23.1.2024 art. 71 (PDF pp. 107-108), now CCNL 27.2.2026 art. 17 (PDF p. 24), is today's contractual minimum: 'è garantito un valore minimo di retribuzione di posizione complessiva'. That c. 4 calls the top-up 'parte variabile della retribuzione di posizione' does not take it out, since the minimum counted has a variable part too. Only what the Azienda pays above the guarantee stays out: when the variable pay of the Azienda absorbs the top-up, state its part up to the guarantee as posizione_variabile_garantita, which enters the base, and the rest as posizione_variabile with tfr_relevant=False.
    
    EXCLUSIVITY AND THE HEALTH PROFESSIONS. The dirigenti delle professioni sanitarie (infermieristiche, tecniche, della riabilitazione, della prevenzione e ostetrica) have no indennità di esclusività: state the role professioni_sanitarie, otherwise the engine pays it as to the other dirigenti sanitari. CCNL 23.1.2024 art. 19 c. 1 (PDF p. 30): the rapporto 'può essere esclusivo o non esclusivo, ad eccezione: - dei dirigenti delle professioni sanitarie'; art. 64 c. 1 (PDF p. 99) keeps the allowance for the Area III 'con riferimento alla sola dirigenza sanitaria' and c. 3, after L. 178/2020 art. 1 c. 407, sets it for the 'dirigenti medici, veterinari e sanitari'. They keep the tabellare, the specificità sanitaria (art. 66 c. 2 names them) and the whole fixed position pay (CCNL 27.2.2026 art. 14 c. 3 lists the 'Dirigenza professioni sanitarie'). DECLARED READING: the guaranteed minimum of art. 17, for the 'dirigenti con rapporto esclusivo', stays due to them, since the option for a non-exclusive rapporto is not open to them.
    
    Stipendio tabellare da Art. 11 CCNL 27.02.2026: incremento +230€/mese da 1/1/2024, valore a regime 50.005,77€/anno per 13 mensilità = 3.846,60€/mese.
    
    Indennità specificità sanitaria dal 31/12/2024: Art. 15 comma 3 CCNL 27.02.2026, rideterminata in 1.614,46€/anno per 13 mensilità = 124,19€/mese. Applicazione: dirigenti sanitari non medici.
    
    Tredicesima mensilità: Art. 11 comma 1 ('per 13 mensilità').
    
    Campo di applicazione: Art. 1 CCNL 27.02.2026. Questo file modella la componente non medico-veterinaria (psicologi, farmacisti, biologi, fisici, chimici, dirigenti professioni sanitarie).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/dirigenza-sanitaria-area-sanita-aran.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/dirigenza-sanitaria-area-sanita-aran.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/dirigenza-sanitaria-area-sanita-aran.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/dirigenza-sanitaria-area-sanita-aran.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/dirigenza-sanitaria-area-sanita-aran/example.py"
```
