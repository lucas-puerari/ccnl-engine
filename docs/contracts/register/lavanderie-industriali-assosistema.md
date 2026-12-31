# Registro tecnico: CCNL Lavanderie Industriali (Assosistema Confindustria)

| | |
|---|---|
| **Codice CNEL** | `D0L1` |
| **Settore** | lavanderie-industriali |
| **Famiglia** | `pulizia-multiservizi` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2026-05-19 |
| **Lavoratori** | 13.251 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 12 su 179 |

[← Scheda del contratto](../lavanderie-industriali-assosistema.md)

??? note "Firmatari"
    - Assosistema Confindustria
    - Filctem-CGIL
    - Femca-CISL
    - Uiltec-UIL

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
| **Provenienza delle regole** | 49 verified / 52 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-05-19 |
| **Ultimo controllo** | 2026-12-23 |
| **Ultimo aumento noto** | 2028-10-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of art. 84; the 455-day oncological limit stays outside the model.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Increases of October 2027 and 2028 against the table of the signed renewal, from the research of a separate model session.

    - Every level's increase of October 2027 and 2028 matches the signed table.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Arts. 111 (PDF p. 132) and 120 (p. 139) of the testo coordinato of 28 March 2023; renewal of 19 May 2026 checked.

    - Art. 111: operai, a fraction of at least two weeks counts whole; art. 120: impiegati, a fraction over 15 days. Recorded as accrual_rule_by_category[operaio] and accrual_rule.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:sunday], bands[3:rest_day], bands[4:day_shift], bands[5:night_shift], travel.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Overtime and supplements of art. 67 and 69 of the signed CCNL 2023 (CNEL 245795).

    - The derived overtime paid 50% on holidays and 60% at night on holidays; art. 67 pays 55% and 75%, and 40% past the 8th weekly overtime hour.
    - The night shift of the workers in teams adds the 35% on the pay increased by 1.05%.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Holidays falling on a Sunday: the clause located in the cited file by sha256 (or the law where the CCNL is silent).

    - Applied: work_rules.sunday_holidays.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** RCC tables of 2025 of the settore turismo (Tabella B, p. 146) and sanitario (Tabella 2/B, p. 149) of the CCNL 2023 (CNEL 245795).

    - The pay tables started on 1 May 2026; the window needs the 2025 tranches, different for the turismo (May and October 2025) and sanitario (April 2025) sectors.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text.

    - Art. 67 (p. 90): 'Lavoro straordinario diurno (prime 8 ore sett. per i lavoratori a regime normale, prime 10 ore sett., per i discontinui) 30% successive 40%'; art. 62: 'L'orario contrattuale di lavoro è di 40 ore settimanali'. OT_DIURNO_OLTRE_8 had threshold 8 (overtime hours) where the engine reads total weekly hours: now 48. The discontinui and the 36-hour week of the turnisti stay unmodelled as before.

??? note "Controllo 2026-12-11: claude-opus-5-5"
    **Ambito:** Art. 114 and 124 notice, CCNL Lavanderie industriali 28 March 2023 (CNEL testo unico), PDF pp. 135, 141; 2026 renewal OCR checked.

    - Operai and impiegati tables by area, modulo and service; operai from any day, impiegati from the 16th or the 1st; B1 operaio one month, B1 impiegato 1, 1.5 or 2 months.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Artt. 45, 84, 112 and 122 of the CCNL of 28 March 2023 (CNEL text, PDF pp. 63, 115-116, 132-133, 139), unchanged by the renewal of 19 May 2026: sick pay and comporto.

    - The bundle paid every worker in full for 180 days: the operai carenza is 50% (art. 112), the days past 180 are paid at 50%, at 100% for a serious oncological illness.
    - Impiegati: four months of each illness in full, then half (art. 122).
    - Comporto 455 days for a serious oncological illness added.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Previmoda: arts. 71, 102, 104 and Protocollo n. 3 of the 2023 text (PDF pp. 105, 125-127, 277), arts. 102 and 104 of the renewal of 19 May 2026 (pp. 10-11, OCR), with the enrolment fee of the fund's nota informativa in force from 1 July 2026 (p. 8).

    - The fund was not modelled: employer 2.24% insurance included, worker 2.00%, and the one-off fee of 2.58 EUR of the worker.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 73 and 105 of the CCNL of 28 March 2023 (PDF pp. 106 and 127, page image of p. 106), with the articles the renewal of 19 May 2026 amends, on the deduction of an unpaid absence; Arts. 85, 112 and 122 (PDF pp. 116, 132 and 139, page images), on the daily quota of a sick or injured day.

    - The file held 1/26 without a source and no clause of the CCNL states it: an unpaid absence was refused.
    - Art. 73 divides the monthly pay by the working hours of the month, weekday holidays included.
    - The sickness and injury clauses state no daily quota: the sick day keeps 1/26, declared, so the amounts of sickness and injury stay as they were.
    - Art. 85 tops the INAIL indemnity up to the whole net pay from the first day: the file has no injury rule yet.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 85, Infortunio sul lavoro e malattie professionali (PDF pp. 116-117), on the page images: the pay of a work injury.

    - The top-up of the INAIL indemnity to the whole net pay was not in the file: a work injury was paid the measures of the law alone.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 45 of the text of 28 March 2023 (PDF pp. 63-64) with the conversion table (p. 88), and of the renewal of 19 May 2026 (pp. 1, 3, 6-7), read on the images of the pages; art. 54 (p. 79) read on the text layer.

    - The apprentice for A2 passed to A2 after 12 months. The renewal of 2026 sets 20, and 12 only for who is found fit, for who is hired from 1 January 2026; the text of 2023 has no first period for A2, so who was hired before is at A2 from the hire; the note said that the renewal left the rules of 2023 unchanged.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 62 (PDF p. 90): the hours of the full-time day, for an absence of less than a day.

    - The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `D2` | Livello D2 — quadri, executive management (L. 190/1985) | € 3,232.81 | 2028-10-01 |
| `C3` | Livello C3 — senior managers, strategic operational responsibility | € 3,232.81 | 2028-10-01 |
| `C2` | Livello C2 — area managers, planning and operational leadership | € 2,736.13 | 2028-10-01 |
| `C1` | Livello C1 — senior specialists, supervisory and quality-control functions | € 2,416.20 | 2028-10-01 |
| `B3` | Livello B3 — highly qualified workers, team coordination and process oversight | € 2,340.08 | 2028-10-01 |
| `B2` | Livello B2 — specialist workers, multi-task roles with technical responsibility | € 2,131.67 | 2028-10-01 |
| `B1` | Livello B1 — skilled workers, complex laundry and sterilisation operations | € 2,027.54 | 2028-10-01 |
| `A3` | Livello A3 — qualified workers, autonomous standard operations | € 1,989.87 | 2028-10-01 |
| `A2` | Livello A2 — semi-skilled workers, assisted operations | € 1,887.33 | 2028-10-01 |
| `A1` | Livello A1 — entry-level workers, basic laundry operations | € 1,666.62 | 2028-10-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "lavanderie-industriali-assosistema/tranches_2027_2028_rounding · base_salary · effetto sugli importi: unknown · chiuso con una fonte"
    TRANCHES OF OCTOBER 2027 AND 2028: the increases of the table published by the signatory Filctem-CGIL with the renewal of 19 May 2026 (PDF p. 1, https://www.filctemcgil.it/images/download/CONTRATTI/lavanderie_industriali/260519_LAVANDERIE_ACCORDO%20DI_%20RINNOVO_2026_2028_TABELLE.pdf, sha256 473dd3315bc26d500f6e41193fe7559a0dd66bd5ed3c79282f6b7d260cc0d024) match to the cent those of circular 113/26 the data follows (B1: 50.00 in October 2027, 60.00 in October 2028).

    **Ambito registrato:** si applica `base_salary`; dal 2027-10-01.

    **Nota di chiusura:** Resolved: union table of the renewal read on 2026-11-15, no cent differs.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.assosistema.it/11527-2/ | altro | 2026-05-19 | [↗](https://www.assosistema.it/11527-2/) |
| https://ilccnl.it/contratto/ccnl/lavanderie---industria | tabella_retributiva | 2026-05-19 | [↗](https://ilccnl.it/contratto/ccnl/lavanderie---industria) |
| https://www.iqnotizie.it/notizia/IQ47433/ | tabella_retributiva | 2026-05-19 | [↗](https://www.iqnotizie.it/notizia/IQ47433/) |
| https://previdenza-professionisti.it/ | tabella_retributiva | 2026-05-19 | [↗](https://previdenza-professionisti.it/) |
| Assosistema Confindustria, circolare prot. 113/26-FI, rinnovo CCNL Lavanderie industriali e centrali di sterilizzazione 2026-2028 (accordo 19 maggio 2026) | associazione | 2026-05-20 | [↗](https://www.assosistema.it/wp-content/uploads/2026/05/Rinnovo-CCNL-lavanderie-industriali-centrali-di-sterilizzazione-e-servizi-medici-affini.Circ_.n.prot_.113_26.pdf) |

??? note "Note di copertura"
    SECTOR SCOPE: both turismo and sanitario comparti. Pre-2026 the two sectors had distinct tranche dates (sanitario ~9 months behind turismo), but converged to identical minimi by Apr 2025 (sanitario) / Oct 2025 (turismo). The 2026-2028 rinnovo (19 May 2026) applies a single undifferentiated table labelled SANITARIO_TURISMO by Assosistema — confirmed by Assosistema circular title 'Costo medio orario CCNL Lavanderie industriali SANITARIO_TURISMO Aree ABCD tranche 2026'. This contract covers workers in both comparti from 2026-05-01.
    
    SALARY MODEL: split. base_salary = minimo tabellare (contingenza conglobata since 2008, confirmed in CCNL text). fixed_allowances per level = INCENTIVO_DI_MODULO (frozen, level-specific constant). D2 also receives INDENNITA_FUNZIONE 130.00 EUR/month. A1 has no incentivo di modulo (0 EUR). Verified: B1 May 2026 = 1897.54; B1/173 = 10.97 (non-integer, consistent with split). C2 May 2026 = 2535.98; (2535.98+93.44)/173 = 15.20 (matches ilccnl.it hourly for C2).
    
    AGREEMENT DATE: 2026-05-19 is ipotesi di accordo date. Ratification (scioglimento della riserva) was due by 2026-06-19 per Assosistema circular. Definitive signing date not independently confirmed; 2026-05-19 used in sources.
    
    SENIORITY: biennale (cadence_months=24), maximum 5 scatti. Per-level amounts from previdenza-professionisti.it (Assosistema D0L1 table): A1=6.71, A2=6.97, A3=7.23, B1=7.23, B2=8.00, B3=8.26, C1=8.26, C2=9.81, C3=11.88, D2=11.88. Cross-confirmed by lavoro-economia.it (identical amounts). Amounts from previgente CCNL assumed unchanged in 2026 renewal.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Source: ilccnl.it and lavoro-economia.it. No quattordicesima.
    
    INPS: uses 2026-industria.json (industria sector, Assosistema Confindustria). Bilateral funds FASIIL (health) and PREVIMODA (pension) are supplementary to INPS, not substituting. Employer INPS rate unaffected.
    
    APPRENTICESHIP (art. 45 of the text of 28 March 2023, PDF pp. 63-64; renewal of 19 May 2026, PDF pp. 6-7): to A3, B1, B2, B3, C1 and C2 12 months two levels below, 12 one below, 12 at the destination; to C3 and D2 12 months one below, 12 at the destination. To A2 the renewal of 2026 sets, from 1 January 2026, 20 months at A1 and 4 at A2, and the passage at 12 months for who is found fit: stated in Apprentice.valuation_passed; unstated, the 20 months are paid and a notice gives the two amounts from the 13th month. The 20 months are of 'effettivo lavoro': the caller leaves the months of absence out of months_elapsed. Who was hired before 2026 keeps the periods of 2023, which put A2 at its own level from the hire (work_rules.hire_cohorts); without the hire date the run applies the 20 months and says so. Alta formazione and qualifica/diploma apprenticeship not modelled.
    
    DERIVED TRANCHE: Dec 2026 amounts derived from B1+20 using level coefficients (A1=0.7936, A2=0.9126, A3=0.9762, B1=1.0000, B2=1.0794, B3=1.2540, C1=1.2778, C2=1.5396, C3=D2=1.9762). Coefficients verified as identical across all 4 historical tranches of the 2023-2025 agreement, confirming a stable parametric scale. Not independently confirmed from a published Dec 2026 official table (that table has not been released as of 2026-09-09).
    
    INCENTIVO DI MODULO: per-level amounts cross-confirmed from lavoro-economia.it and previdenza-professionisti.it for the previgente CCNL. Assumed unchanged in 2026 renewal: no published 2026 contract text or renewal summary indicates a change to these allowances.
    
    SENIORITY AMOUNTS: previgente CCNL values retained for 2026 renewal. 2026 renewal public summary does not mention changes to scatti amounts — consistent with the standard Italian CCNL practice of not modifying frozen seniority increments in renewals.
    
    APPRENTICESHIP ALLOWANCES: engine draws INCENTIVO_DI_MODULO from the effective pay level, not the destination level. An apprentice at A3 destination (month 6, pay level A1) receives 0.00 allowances because A1 has no incentivo. An apprentice at B1 destination (month 18, pay level A3) receives 57.00 EUR (A3 incentivo). Verified by compute sweep across all five boundary cases (A3/m6, A2/m6, B1/m18, C2/m30, D2/m18).
    
    SOURCE CAVEAT: previdenza-professionisti.it entry uses a domain-level URL; the exact deep-link page was not captured. Data cross-confirmed by lavoro-economia.it for seniority amounts.
    
    APPRENTICE SENIORITY (Art. 45, p. 63 of the CCNL testo definitivo 28 March 2023, CNEL deposit 245795, https://azstcnesa0002prodwe001.blob.core.windows.net/archivio-contratti/archivio%2F2026%2F1785247097907%2FCCNL%20Lavanderie%20industriali%2028%20marzo%202023.pdf, sha256 cdfa2207cd7010a97b45d65123fccd7822632475cc14e7b4eef5b5e6cf705aa7): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità aziendale, anche ai fini degli aumenti periodici di anzianità; tali aumenti saranno corrisposti nelle misure previste dal Modulo/Area professionale di appartenenza': seniority_increments.apprentice_level_amount.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 84, CCNL 28 marzo 2023, PDF pp. 115-116, https://azstcnesa0002prodwe001.blob.core.windows.net/archivio-contratti/archivio%2F2026%2F1785247097907%2FCCNL%20Lavanderie%20industriali%2028%20marzo%202023.pdf, sha256 cdfa2207cd7010a97b45d65123fccd7822632475cc14e7b4eef5b5e6cf705aa7): 'L'obbligo di conservazione del posto per l'azienda cesserà comunque ove nell'arco di 30 mesi si superi il predetto limite di 395 gg. anche con più malattie, con esclusione, per entrambi i limiti, dei periodi di ricovero ospedaliero.' Chiarimento a verbale: 'il periodo di conservazione del posto si considera nell'ambito di un periodo mobile da determinare con riferimento ai 912 giorni di calendario immediatamente precedenti.' Modelled as sickness_rules.comporto_windows (395 days within 912, hospital stays left out); the 455 days of a serious oncological illness are not modelled.
    
    SECTORS: the level table is that of the settore turismo (Tabella B); the settore sanitario (EmployerProfile.subsector settore_sanitario, Tabella 2/B) had its own tranches until April 2025 (1 June 2024, 1 April 2025); from October 2025 the two coincide. The 2026 tranches come from the Assosistema circular of the renewal of 2026.
    
    PARAMETERS FROM 2025: the divisor 173 (art. 73, PDF p. 104 "La retribuzione oraria si ottiene dividendo la retribuzione mensile per 173"), the 13th month (art. 111) and the increments of art. 50 (Base € 6,71 ... Consolidato € 11,88) are in the CCNL 2023 (CNEL 245795) as in the 2026 renewal: their periods start on 1 January 2025. The incentivo di modulo (Tabelle B and 2/B, e.g. 52,68 for A2 and 103,25 for C3 and D2) and the indennità di funzione of 130,00 are the same in the CCNL 2023.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/lavanderie-industriali-assosistema.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/lavanderie-industriali-assosistema.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/lavanderie-industriali-assosistema.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/lavanderie-industriali-assosistema.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/lavanderie-industriali-assosistema/example.py"
```
