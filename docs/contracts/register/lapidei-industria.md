# Registro tecnico: CCNL Lapidei — Industria (Confindustria Marmomacchine/ANEPLA)

| | |
|---|---|
| **Codice CNEL** | `F041` |
| **Settore** | industria lapidea e delle cave |
| **Famiglia** | `materiali-estrattive` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2025-07-10 |
| **Lavoratori** | 22.667 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 22 su 150 |

[← Scheda del contratto](../lapidei-industria.md)

??? note "Firmatari"
    - Confindustria Marmomacchine
    - ANEPLA
    - FENEAL-UIL
    - FILCA-CISL
    - FILLEA-CGIL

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

Semplificazioni documentate: 2. Funzioni mancanti: 1. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 65 verified / 25 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2025-07-10 |
| **Ultimo controllo** | 2026-12-23 |
| **Ultimo aumento noto** | 2027-07-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** The seniority increments of the apprentices, Apprendistato professionalizzante (accordo 15 marzo 2006), inquadramento e retribuzione (PDF p. 61), found by a separate research session and checked again on the page.

    - No increment during the apprenticeship: seniority_increments.apprentice_amount 0.

??? note "Controllo 2026-11-05: claude-opus-5-5"
    **Ambito:** Art. 18 (PDF p. 26) and art. 10 (PDF p. 21) of the 2008 complete text, text layer.

    - Art. 18: a holiday of b), c) or d) on a Sunday or the compensatory rest day pays 1/25 of the monthly pay on top: work_rules.sunday_holidays with divisor 25 and on_rest_day.
    - Art. 10: the hourly divisor is 174; no general daily divisor of the absences.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Values a primary-text verification found different from the printed tables (text layer).

    - 4 values corrected to the amounts printed on the cited pages (text layer, or the page image for the scanned tables).

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 43 values found verbatim on the cited pages and marked verified; 28 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 19 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** INPS circular 76/2022 p. 7 CIGO activity rates and apprentices.

    - Stone-working operai owe 3.30% CIGO rather than the general industry share.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of the CCNL; the pay bands across episodes stay under the engine limitation sickness_cumulation_window.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Arts. 77, 88 and 94 of the testo completo of 17 May 2008; renewals 2022 and 2025-2028 and the accordo interconfederale of 27 October 1946 checked.

    - Art. 94: impiegati, a fraction over 15 days counts whole; recorded as accrual_rule_by_category[impiegato].
    - Art. 77: operai, no fraction rule; declared residual accrual_fraction_silent.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night_shift], bands[2:holiday], bands[4:rest_day], bands[5:holiday_compensatory_rest].
    - Left out: travel: kind share applied by hand.
    - Sunday band left out: art. 17 counts as festivo the Sunday or the compensatory rest day, and pays the festivo with compensatory rest at 12%; a Sunday worked by a worker whose rest falls on another day is not priced at 50% without a reading of the parties.
    - hours_paid_apart set from art. 17 ('retribuzione oraria di fatto maggiorata'): night, night shift and festivo with compensatory rest only the maggiorazione; festività and rest day paid apart.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Sickness pay across episodes (artt. 72, 84, 95): quotes located in the 2008 full text by sha256 and page.

    - The file paid 100% for 180 days of each episode and the comporto alone; arts. 72, 84 and 95 cap the pay at 180 + 180 days over 18 months with a 5-month restart.
    - Comporto kept: [{'seniority_months_from': 0, 'window_months': 30, 'comporto_days': 426}].

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: accrual_fraction_silent.

    - A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[3:sunday].
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:night_shift]: the bundle already has a night_shift band; bands[2:holiday]: the bundle already has a holiday band; bands[4:rest_day]: the bundle already has a rest_day band; bands[5:holiday_compensatory_rest]: the bundle already has a holiday_compensatory_rest band; travel: kind share applied by hand.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The trasferta diaria against the signed text.

    - The file had no travel allowance.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Artt. 10, 12, 18, 77, 88, 94 of the CCNL 2008 and the apprenticeship of the renewal of 3 May 2013 (page images), against the verbale of 24 November 2022 and the renewal 2025-2028.

    - The apprenticeship is the under-classification of 2013 (18 months to D one level below; 36 months to C-AS two levels, one, then the destination for the last six months), not a 1.00 percentage; the apprentice net cap and the increments at the entry level.
    - A day of absence is 8 hours at the hourly quota of 174, not 1/26.
    - The tredicesima (artt. 77, 88, 94) is the only additional month.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed.

    - Coverage note 11 called the cap across episodes unmodelled (limitation sickness_pay_cap_across_episodes), resolved on 2026-12-04 with SicknessCumulation.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The overtime maggiorazioni against art. 17 of the signed 2008 text (p. 26) and the renewals of 2013, 2022 and 2025, which do not amend it.

    - The overtime bands held 35%, 50%, 60% and 70% from an unverified payroll-consultant page. Art. 17 c. 8: overtime 30%, holiday overtime 50%, night overtime 50%, and the rates are not cumulative. The bands now hold 30%, 50%, 50% and 50%. The 40% of overtime on the sixth day (n. 2) is not modelled. The 2016 and 2019 renewals were not read; secondary consolidated texts print the same 30/40/50/50.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** The ferie of the impiegati, art. 93 of the signed 2008 text (p. 56).

    - Every worker had 20 days. Art. 93 grants the impiegati four weeks up to 5 years of service, four weeks and 1 day to 15, four weeks and 4 days to 18, five weeks beyond. The impiegati and quadri now take 20, 21, 24 and 25 days. The intermedi tiers of art. 83 are not modelled: the engine has no intermedio category.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The holidays paid on a Sunday or on the weekly rest day: Art. 18 - Giorni festivi, PDF p. 26.

    - Art. 18 pays a 25th for 'una delle festività indicate alle lettere b), c) e d)' on a Sunday or on the compensatory rest day; letter d) is the S. Patrono.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The signed scan prints no date. The union letter closing the consultation, published by ilccnl.it with the consolidated text, says the agreement was signed on 10 July 2025 and completed on 14 July 2025; the same page dates a first accord 10 June 2025. Every one of them is inside the window, so the tax does not change.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: arts. 17 and 18 (PDF pp. 25-26), page images.

    - The ordinary hours on the Sunday of who rests on another day were paid 50%, the rate of the festive work without a rest: row 7 pays 'Lavoro festivo con riposo compensativo: 12%'.
    - The overtime of that Sunday was paid as on a weekday, 30%. Art. 17 counts the Sundays among the festive days and its row 3 pays 'lavoro straordinario festivi: 50%', with no lower row for a rest on another day: 50% by the general criterion, 30% declared as the other reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `AS` | Livello AS — A Super: lavoratori con responsabilita direttive di alto livello | € 2,562.43 | 2027-07-01 |
| `A` | Livello A — Lavoratori con elevata autonomia e responsabilita gestionale | € 2,357.34 | 2027-07-01 |
| `B` | Livello B — Lavoratori altamente specializzati con coordinamento operativo | € 1,921.76 | 2027-07-01 |
| `CS` | Livello CS — C Super: lavoratori specializzati con responsabilita di processo | € 1,845.14 | 2027-07-01 |
| `C` | Livello C — Livello di riferimento parametrico (lavoratori con qualifiche tecniche) | € 1,742.64 | 2027-07-01 |
| `D` | Livello D — Lavoratori specializzati con autonomia operativa | € 1,642.89 | 2027-07-01 |
| `E` | Livello E — Lavoratori qualificati con mansioni esecutive | € 1,514.52 | 2027-07-01 |
| `F` | Livello F — Lavoratori addetti a mansioni semplici (+ superminimum collettivo 7.75 EUR) | € 1,290.23 | 2027-07-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "lapidei-industria/sickness_pay_cap_across_episodes · sickness · effetto sugli importi: yes · chiuso con una nostra scelta"
    SICKNESS PAY ACROSS EPISODES (artt. 72, 84, 95, text 2008 pp. 48, 53, 57): 100% for 180 days and 50% for 180 more, within 180 + 180 days over 18 months for several episodes, the count starting again after five months of work; modelled with SicknessCumulation (review of 2026-12-04).

    **Ambito registrato:** voce informativa, non associata ai calcoli.

    **Nota di chiusura:** Resolved: SicknessCumulation with an 18-month pay window and a 152-day restart (review of 2026-12-04).

### Senza effetto sugli importi

!!! note ""
    PRE-31/12/2022 HISTORY: the 2022-2025 CCNL is retroactively valid from 01/04/2022. Values for April 2022 through November 2022 are not modelled (data not retrieved from public sources). Engine history starts at 31/12/2022.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.consulenza.it/Contenuti/Scadenziario/Scadenza/19851/lapidei-industria | altro | 2022-11-24 | [↗](https://www.consulenza.it/Contenuti/Scadenziario/Scadenza/19851/lapidei-industria) |
| https://www.cdltorino.it/ccnl-lapidei-industria-con-ladeguamento-ipca-in-arrivo-nuovi-minimi/ | altro | 2025-07-15 | [↗](https://www.cdltorino.it/ccnl-lapidei-industria-con-ladeguamento-ipca-in-arrivo-nuovi-minimi/) |

??? note "Note di copertura"
    CCNL 2022-2025 signed 24/11/2022 (valid 01/04/2022-31/03/2025). CCNL 2025-2028 signed 15/07/2025 (valid 01/04/2025-31/03/2028). Signatories: Confindustria Marmomacchine+ANEPLA+FENEAL-UIL+FILCA-CISL+FILLEA-CGIL.
    
    SPLIT model: paga base + contingenza frozen Nov 1991 + EDR 10.33 EUR. Paga base changes at each tranche; contingenza and EDR modelled as fixed_allowances.
    
    2022-2025 paga base tranches: 31/12/2022 (base), 01/01/2023 (+40 EUR at C), 01/01/2024 (+39 EUR at C), 01/01/2025 (+44 EUR at C). Confirmed from consulenza.it per-level tables.
    
    2025-2028 totals confirmed from cdltorino.it: 01/07/2025, 01/07/2026, 01/07/2027 (+80 EUR per tranche at C reference). Paga base derived by subtracting frozen contingenza and EDR from confirmed totals.
    
    LEVEL F superminimum: +7.75 EUR/month collective superminimum treated as paga base for contractual purposes. Added to paga base values in this file.
    
    ADDITIONAL MONTHS: 13 (tredicesima only).
    
    SENIORITY: 5 biennali (24-month) scatti. Per-level EUR amounts: F=6.65, E=7.69, D=8.31, C=8.82, CS=9.45, B=9.80, A=11.97, AS=13.01. Confirmed from ilccnl.it.
    
    APPRENTICE SENIORITY (renewal of 3 May 2013, PDF pp. 34-35): the struck rule of 2006 paid the apprentice 'esclusi gli scatti di anzianità'; the 2013 text pays 'quello previsto dal vigente CCNL per il livello di ingresso' and drops the exclusion: the apprentice accrues the increments at the amounts of the level he is classified at (seniority_increments.apprentice_level_amount; maintainer decision of 2026-12-07, general criterion: worker-favourable reading). 'Al lavoratore che venga mantenuto in servizio, il periodo di apprendistato verrà computato nell'anzianità di servizio'.
    
    COMPORTO OF SEVERAL ILLNESSES (Artt. 72, 84, 95 - Malattia, PDF p. 10-12, https://www.filleacgil.net/images/cannata/LAPIDEI/CcnlLapideiIndustria_novembre2022.pdf, sha256 424d40daa56eb0a83a2fccac72d31a82afa3bf5bc2285d8edc57ccf3e0b9716f): 'In caso di più eventi morbosi, il periodo massimo di conservazione del posto viene fissato in complessivi 14 mesi e si intende riferito a un arco temporale pari a 30 mesi immediatamente precedenti l'evento.' Modelled as sickness_rules.comporto_windows: 426 days within 30 months before the day. The pay bands count within a cap across episodes (180 + 180 days in 18 months, reset after five months of work), modelled with SicknessCumulation (note SICKNESS PAY ACROSS EPISODES).
    
    DIVISORS (CCNL 2008, https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/LAPIDEI/CCNL_LAPIDEI_INDUSTRIA_2008_TESTO_COMPLETO.pdf, sha256 6f52943b02b4a1e2e6a487789f08da8b7a6d2f9dea5c94ef9dbe705a2dd49f67): hourly 174 (art. 10 c. 1, p. 21). The 1/25 is the quota of a holiday on a Sunday or the compensatory rest day (art. 18, p. 26), in work_rules.sunday_holidays. The CCNL states no general daily divisor of the absences: a day is its 8 hours ('40 ore settimanali', 'normalmente distribuito su cinque giornate', art. 12, p. 21) at the hourly quota (work_rules.absence_rules by_hourly).
    
    APPRENTICESHIP (renewal of 3 May 2013, https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/LAPIDEI/CCNL-LAPIDEI-INDUSTRIA_2013_ACCORDO_DI_RINNOVO.pdf, sha256 c40652381e4aaeec05f96bccb01f76b8667d55ed4dca7da0dc5ec95d3e06dcb1, PDF pp. 33-35, scanned and read on the page images): 'La durata dell'apprendistato è pari a: 18 mesi per il conseguimento di qualifiche inquadrate al livello D; 36 mesi per il conseguimento di qualifiche inquadrate nei livelli superiori.' Entry one level below D, two below C to AS; 'punto b) del comma precedente: nella prima metà del periodo di apprendistato quello previsto dal vigente CCNL per il livello di ingresso; nella seconda metà, quello previsto per il livello inferiore rispetto a quello di destinazione a esclusione degli ultimi sei mesi in cui la retribuzione sarà quella della categoria di uscita.' (work.apprenticeship, two under-classification tracks). The renewal struck the rule of 15 March 2006 (two levels below for the first half, one for the second, 'esclusi gli scatti di anzianità'). The percentage table of an 'art. 3d' of 2022 is in neither the verbale of 24 November 2022 (19 pages) nor the renewal 2025-2028 (12 pages): the 2013 rule is the last signed one. 'Nel caso di erogazione del premio di risultato [...] il 90%': a company premium, which the caller states. The net cap of the same page is parameters.apprentice_net_cap.
    
    Fraction of a month of the extra-month ratei: art. 77 (PDF p. 50) of the operai gives 'tanti dodicesimi [...] per quanti sono i mesi di servizio prestati' without saying when a fraction of a month counts, and the accordo interconfederale of 27 October 1946 it descends from (art. 17) is silent too; the intermedi have a clause (art. 88, more than 15 days) but the engine has no intermedio category. For the operai, the intermedi and an undeclared category the engine default (at least 15 days) applies with a missing source, so a run with a partial month is not payable. A fraction of a month of more than 15 days counts as a whole month for the extra-month ratei, the rule of the CCNLs that state one, where the texts read are silent (maintainer decision of 2026-12-05, parameters.accrual_rule).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/lapidei-industria.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/lapidei-industria.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/lapidei-industria.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/lapidei-industria.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/lapidei-industria/example.py"
```
