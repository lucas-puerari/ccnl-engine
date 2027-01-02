# Registro tecnico: CCNL Area Alimentazione e Panificazione — Artigianato (Confartigianato/CNA)

| | |
|---|---|
| **Codice CNEL** | `E015` |
| **Settore** | panificazione e alimentazione artigianato |
| **Famiglia** | `alimentare` |
| **Settore fiscale** | `artigianato` |
| **Ultimo rinnovo** | 2024-06-06 |
| **Lavoratori** | 116.360 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 48 su 67 |

[← Scheda del contratto](../panificazione-artigianato-confartigianato.md)

??? note "Firmatari"
    - Confartigianato Alimentazione
    - CNA Alimentare
    - Casartigiani
    - CLAAI
    - FAI-CISL
    - FLAI-CGIL
    - UILA-UIL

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
| **Provenienza delle regole** | 11 verified / 144 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-06-06 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-04-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | gpt-6-sol (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-15: claude-opus-5-5"
    **Ambito:** Second review of the artigianato group: retribuzione tabellare and indennità speciale of the ten panificazione levels in the four tranches, monthly payments and scatti, against the signed CCNL of 6 June 2024.

    - 39 of the 40 base_salary values equal the tabellare of Art. 32 (pp. 45-47, a scan read from the images) plus the indennità speciale of Art. 33 (p. 48) plus 0.44. A1s from 1 April 2026 was 2248.73: it added the indennità di funzione of 36.15, which Art. 65 (p. 79) grants from 1994 to the quadri of the settore alimentare, not to a panificazione level from 2026. Corrected to 2212.58.
    - The ERR of 0.44 is not in the signed text and no party source states it: the base_salary records stay derived.
    - 13 monthly payments: verified (Art. 36, tredicesima; Art. 33, the ex 14a ceased from August 1995).
    - Scatti of Art. 34-bis (p. 49): the ten amounts and the 5 bienni match; the record stays derived because it also holds the apprentice amount, not checked here.

??? note "Controllo 2026-11-07: gpt-6-sol"
    **Ambito:** Composition of base_salary against arts. 32-33 of the 2024 text, and search of the signed texts for an ERR of 0,44 EUR.

    - Every base_salary was printed tabellare + art. 33 indennità speciale + 0.44 EUR.
    - No signed text establishes an ERR of 0,44 (art. 32 conglobates paga base, ex contingenza and EDR); the 0.44 was dropped from all 40 values.

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** FSBA ordinary contribution, art. 3 of the 2024 regulation, read on the text layer (analysis by a separate model session).

    - Added parameters.solidarity_fund FSBA: 0.45%+0.15% up to 15 employees, 0.75%+0.25% above, on the INPS base, fixed terms included.

??? note "Controllo 2026-11-14: claude-opus-5-5"
    **Ambito:** INPS circ. 140/2012 par. 3.3 on the apprentice contribution, against the research of a separate model session.

    - The cuneo reductions (0.91) do not apply to apprentices: the artigianato apprentice rates of the bundle are confirmed.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the OCR of the source.

    - Added the comporto window of the CCNL.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[4:day_shift], travel.
    - Left out: bands[2:sunday]: more sunday bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart.

??? note "Controllo 2026-12-02: claude-opus-5-5"
    **Ambito:** Art. 33 (indennità speciale, PDF p. 34) and art. 36 (tredicesima, PDF p. 36) of the stesura 2010-2012, located in the cited file by sha256.

    - The indennità speciale folded into base_salary enters the TFR, the tredicesima and the apprenticeship percentage as the text states.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: sickness_net_basis.

    - The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The INPS rates of the artigianato employees against the INPS tables of 2007 and 2013 and circ. 70/2023.

    - The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json).

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** A reading the texts leave open, settled by the maintainer decision of 2026-12-05: ert_veneto.

    - The ERT is an element of the Veneto territorial agreement: a fact of the employer the caller states as a second-level element (EmployerProfile.second_level_elements), as every territorial supplement (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** The ERT and E.R.R. of the CCRL Veneto panificazione as a bundled territorial table, by the maintainer decisions of 2026-12-05 (provincial and regional elements in the bundle) and 2026-12-06 (apprentices, E.R.R.).

    - The ERT amounts of the ten levels, read on the signed pages (CCRL 2022 p. 19, CCRL 2026 p. 22), are the same in 2022-2025 and from 2026; the verbale of 17/12/2024 (point 2, p. 2) extends the 2022 amounts to 31/12/2025.
    - The ERT is omnicomprensivo, out of the TFR base, paid per hour worked and to professionalizzante apprentices at their percentage; the E.R.R. of 0.44 a month (CCRL 2022 art. 36 p. 22, CCRL 2026 art. 32 B p. 23) is a separate element, apprentices at 100%.
    - The reading of 2026-12-05 (the ERT a second-level element the caller states) is replaced by the table territorial/panificazione-artigianato/veneto.json; the per-hour payment is the open limitation territorial_worked_hours.

??? note "Controllo 2026-12-06: claude-opus-5-5"
    **Ambito:** A reading the texts leave open, settled by the maintainer decision of 2026-12-06: the ERT paid on the hours worked (territorial_worked_hours).

    - The ERT 'per le ore effettivamente lavorate' is the monthly amount less 1/26 per day of absence not counted as worked, floored at zero, computed from the absence and leave events of the run (maintainer decision of 2026-12-06); the open limitation territorial_worked_hours is closed and removed.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of arts. 55 and 56 of the CCNL of 6 June 2024, Panificazione.

    - Arts. 55 and 56: the notice was not encoded; on a closure the longer of the ordinary term and the four weeks of art. 55 applies, since the ground does not tell a voluntary closure from a bankruptcy.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Art. 46, Trattamento in caso di infortunio sul lavoro e malattia professionale (PDF p. 60, page image), on the pay of a work injury.

    - The file had no injury rule: the run paid the waiting days at the 60% of the law and no top-up.
    - Art. 46 tops the INAIL indemnity up to the whole net pay to the recovery and names no advance.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime and Sunday work of the bakeries: art. 24 bis, PDF p. 38 (page image).

    - Overtime was 25%, cited to art. 33, which is the indennità speciale: art. 24 bis has 30%.
    - Night overtime was 50%: the 30% and the 50% add up to the ceiling of 55%.
    - Overtime on a Sunday took the weekday rate: 75% for the bread staff, 55% for the others.
    - Night overtime on a holiday had no rate and was refused: 55%.
    - 50% on a holiday matches: 30% and 20%.
    - The ordinary hours of a Sunday had no premium and were refused: 75% for the bread staff, 30% for the others, 55% at night.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 31: monthly pay divided by 173 for the hour. The text states no separate rule for a missed day: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1S` | Level 1 Super: food crafts, quadri and managers | € 2,506.56 | 2026-04-01 |
| `1` | Level 1: food crafts, executive staff | € 2,250.48 | 2026-04-01 |
| `2` | Level 2: food crafts, staff with autonomy and initiative | € 2,060.22 | 2026-04-01 |
| `3A` | Level 3A: food crafts, highly specialised workers | € 1,919.85 | 2026-04-01 |
| `3` | Level 3: food crafts, specialised workers | € 1,815.90 | 2026-04-01 |
| `4` | Level 4: food crafts, skilled workers | € 1,741.84 | 2026-04-01 |
| `5` | Level 5: food crafts, ordinary tasks after a short training | € 1,661.41 | 2026-04-01 |
| `6` | Level 6: food crafts, simple tasks | € 1,554.41 | 2026-04-01 |
| `A1S` | Level A1 Super — senior executive quadro / top-level manager | € 2,212.14 | 2026-04-01 |
| `B1` | Level B1 — senior operations manager | € 2,165.23 | 2026-04-01 |
| `A1` | Level A1 — production technical manager | € 2,056.49 | 2026-04-01 |
| `A2` | Level A2 — specialist technician / department head | € 1,926.17 | 2026-04-01 |
| `B2` | Level B2 — highly specialised operator | € 1,779.52 | 2026-04-01 |
| `A3` | Level A3 — qualified production technician | € 1,764.01 | 2026-04-01 |
| `B3S` | Level B3 Super — specialist operator with extended duties | € 1,732.35 | 2026-04-01 |
| `B3` | Level B3 — specialist production operator | € 1,675.99 | 2026-04-01 |
| `A4` | Level A4 — qualified support worker | € 1,671.42 | 2026-04-01 |
| `B4` | Level B4 — general worker and first-time hire | € 1,589.36 | 2026-04-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    IND.FUNZIONE: the indennità di funzione of 36.15 EUR a month is owed from 1 April 1994 to the quadri of the settore alimentare (Art. 65, p. 79 of the signed text of 6 June 2024), levels 1S and 1, not to a panificazione level: it is not in the base_salary of A1S.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.uila.eu/web/wp-content/uploads/2022/04/2024-06-06-CCNL-AREA-ALIMENTAZIONE-ARTIGIANATO-PANIFICAZIONE-2023-2026.pdf | altro | 2024-06-06 | [↗](https://www.uila.eu/web/wp-content/uploads/2022/04/2024-06-06-CCNL-AREA-ALIMENTAZIONE-ARTIGIANATO-PANIFICAZIONE-2023-2026.pdf) |
| https://www.artser.it/approfondimenti/accordo-di-rinnovo-del-ccnl-area-alimentazione-e-panificazione.html | tabella_retributiva | — | [↗](https://www.artser.it/approfondimenti/accordo-di-rinnovo-del-ccnl-area-alimentazione-e-panificazione.html) |

??? note "Note di copertura"
    SALARY MODEL: base_salary = retribuzione tabellare of Art. 32 (paga base, ex contingenza and EDR conglobated) + Indennità speciale per panificazione of Art. 33, fixed per level: A1S=94.77, A1=88.06, A2=82.63, A3=75.92, A4=72.05, B1=92.19, B2=76.44, B3S=74.87, B3=72.56, B4=68.69. fixed_allowances=[] for all levels. The 0.44 EUR 'ERR' some pay tables add is the E.R.R. of the Veneto interconfederal agreement of 23/8/1989, paid in Veneto by the territorial table (see ERT (VENETO)), not a national element. Art. 31 confirms hourly divisor 173.
    
    ADDITIONAL MONTHS: 13. Art. 33 (Ind.Speciale) replaced the quattordicesima from August 1995 ('viene a cessare, per tutti i lavoratori, la maturazione dei ratei relativi alla ex 14a mensilita'). Art. 36 (Gratifica natalizia) confirms only tredicesima remains. Source: UILA CCNL PDF Art. 33 and Art. 36.
    
    TRANCHE DATES: four tranches — 2024-04-01 (April 2024, first 2024 renewal tranche), 2025-01-01 (January 2025), 2025-11-01 (November 2025), 2026-04-01 (April 2026). Source: ilccnl.it panificazione tables + lavoro-economia.it renewal PDF (CCNL 6 June 2024).
    
    HOURLY DIVISOR: 173, derived from 40-hour work week. Formula: 40 h/week x 52/12 = 173.33, rounded to 173 per contract practice. Verified: A2 Apr 2024 = 1788.17 / 173 = 10.34 EUR/h; A1 Apr 2024 = 1909.58 / 173 = 11.04 EUR/h; B1 Apr 2024 = 2010.49 / 173 = 11.62 EUR/h — consistent divisor 173 across 3 levels, confirming TOTALE model.
    
    SENIORITY: biennale (every 24 months), maximum 5 scatti. Governed by Art. 34-bis (Aumenti periodici di anzianita per il settore della Panificazione). In force since 1 January 1996 per Art. 34-bis text ('A decorrere dal 1 gennaio 1996, i lavoratori, esclusi gli apprendisti, hanno diritto a maturare aumenti periodici di anzianita per ogni biennio [...] fino ad un massimo di 5 bienni'). The June 2024 renewal (Art. 58 amendment) separately added seniority for APPRENTICES (10 EUR flat from 2025-01-01) — that is a distinct provision. Per-level amounts confirmed from Art. 34-bis table in UILA CCNL PDF: A1S=21.69, A1=19.11, A2=17.56, A3=16.01, A4=14.46, B1=21.69, B2=19.11, B3S=17.64, B3=16.01, B4=14.46 EUR/scatto. valid_from set to 1996-01-01. The apprentice scatto (10 EUR flat from 2025-01-01, Art. 58 as amended by the June 2024 renewal) is modelled as seniority_increments.apprentice_amount.
    
    APPRENTICESHIP (art. 58, PDF p. 113 of the FLAI print, settore Panificazione): shares of the pay of the destination level by semester. Gruppo A: 1° (A1S and A1) 70 70 75 75 84 84 90 90 100 100; 2° (A2) 70 70 75 75 88 88 93 100 100; 3° (A3) 70 70 75 95 95 95 100 100. Gruppo B: 1° (B1) 70 70 75 75 84 84; 2° (B2) 70 70 75 75 88 88; 3° (B3S) 70 70 75 75 88 88 93 95 100; 4° (B3) 70 70 75 95 95 100. Each track is named after its destination; the one that ends in B3 was called gruppo_b4_addetti. Corrected on 2 January 2027: A2, A3, B3S and B3 had steps the table does not print, and A1S had no track. The pay is held at the net of a worker of the same level (p. 112).
    
    IND.SPECIALE: the indennità speciale of art. 33 (stesura 2010-2012, PDF p. 34, sha256 e7a4ef0879ef23272208256012f37b8fa7e2186df807da93602927e9772e7aec; the renewals of 2017, 2021 and 2024 leave it unchanged) is 'un importo mensile, differenziato per ciascun livello retributivo', 'utile ai fine del calcolo del t.f.r.' and 'utile ai fini dell'applicazione delle percentuali per il calcolo della retribuzione degli apprendisti'; the tredicesima is 'pari alla retribuzione mensile di fatto' (art. 36, PDF p. 36). It is folded into base_salary, which gives the same treatment: in the TFR, in the tredicesima, under the apprenticeship percentage. Its absorbability is not stated.
    
    PRE-APRIL-2024: periods before 2024-04-01 are outside the modelled window (2018-2022 CCNL values not included).
    
    INPS: reuses 2026-artigianato.json (ARTIGIANATO sector, existing file).
    
    APPRENTICE INPS RATES (artigianato): 10% of L. 296/2006 art. 1 c. 773 plus the 1.61% NASpI and integrativo, 11.61% for the employer (3.11% and 4.61% in the first two years of a firm up to 9 employees) and 5.84% for the worker. The 0.91 reduction of the artisan employers does not apply to apprentices: 'sul contributo per gli apprendisti non trovano applicazione le riduzioni del cuneo contributivo di cui alle leggi n. 388/2000 e n. 266/2005' (INPS circ. 140/2012 par. 3.3, https://servizi2.inps.it/servizi/Bussola/VisualizzaDoc.aspx?sVirtualURL=/Circolari/Circolare%20numero%20140%20del%2014-12-2012.htm, sha256 67d04317e66825fdb2cf6aa0b3106e644d76461e3e6ec17cd456b307948701a7). The wage-integration contribution of the sector is the FSBA, paid outside INPS (F24, code EBNA), not part of the INPS employer rate.
    
    COMPORTO OF SEVERAL ILLNESSES (Parte I, art. 46, PDF p. 59, https://www.uila.eu/web/wp-content/uploads/2022/04/2024-06-06-CCNL-AREA-ALIMENTAZIONE-ARTIGIANATO-PANIFICAZIONE-2023-2026.pdf, sha256 8a29e01b3f000b1d1896f8303c015cdd3301538a99ea30e2397ce56da8b2724e): 'il lavoratore non in prova ha diritto alla conservazione del posto per un periodo pari a 12 mesi. In caso di più assenze i periodi di conservazione del posto su indicati si intendono riferiti ad un arco temporale pari a 24 mesi.' Modelled as sickness_rules.comporto_windows; 12 months as 365 days; the 'arco temporale' read as the 24 months before the day.
    
    TERMINATION NOTICE: art. 56, Panificazione table, for either cause; the impiegati from the middle or the end of the month, so the levels other than A1S ask Employment.category. Art. 55: a dismissal for closure takes the longer of the ordinary term and four weeks, since the closure ground does not tell a voluntary closure (four weeks) from a bankruptcy or compulsory liquidation (the ordinary term): a voluntary closure of an A level or of B1, B2, B3S pays up to 17 days above the four weeks.
    
    OVERTIME (art. 24 bis, PDF p. 38): the premiums of the overtime (30%), the night (50%), the holiday (20%) and the Sunday (30%) add up to 55% at most. The 75% of the Sunday of the staff that makes, packs, delivers or sells bread is paid alone and takes the role 'addetto_pane'. SUNDAY: the ordinary hours take 75% (bread) or 30%, 55% at night. A Sunday night shift is stated as HolidayWorkEvent night_sunday, not as a night shift. Sunday work and overtime on the rest day need Employment.roles, an empty set for the others.
    
    FOOD CRAFTS: levels 1S to 6 are of the settore alimentare (EmployerProfile.subsector alimentazione), with their tables (pp. 73-75), scatti (art. 34, p. 80), maggiorazioni (art. 24, p. 63), notice (art. 56, p. 106), apprentices (art. 58, pp. 112-113) and indennità di funzione (art. 65, p. 130). Levels A1S to B4 are of the bakeries, the main sector: a run that states no sub-sector is a bakery. The overtime bank of art. 24 (p. 64) is not computed. The restaurants of Part II (arts. 1-43, pp. 245-273) are not in this file: do not compute them with the rules of Part I. Nor are the food firms that are not artisan, up to 15 employees (Part II, pp. 244-248): their levels 1 to 6 have the same codes as the food crafts and another pay. Until the hourly-base review is recorded, state the hourly rate for overtime and the premium amount for ordinary supplements. For Art. 25 flex hours the caller must also state the multiplier (0.10 on the stated tabellare hour); Sunday is excluded. For Art. 37 p. 87 one-day exceptions state the multiplier (0.03 for moves, 1.03 for added hours). For Art. 37 pp. 84-85 the stored 85% threshold uses the standard 40-hour week (34 hours); the engine does not read the 36-hour third-shift week (Art. 22 p. 62), so calculate the 30.6-hour threshold outside the band. In Veneto they are paid the ERT of the CCRL (art. 24 of 26 January 2026).
    
    RELIEF BAKERS (art. 21 quinquies, p. 61): the role 'turnista_panettiere' on levels A1 to A4 (the operai bakers) is paid the hours worked at the retribuzione tabellare plus 37%, which stands for the thirteenth, the indennità speciale, the holidays, the leave and the TFR. DECLARED READING: the 37% is on the tabellare alone, since the indennità speciale is among the sums it stands for; and it is on the hour of the nights, the overtime and the holidays too.
    
    SICKNESS IN THE PROBATION (art. 20, p. 49): the integrazione is not due; the INPS allowance of the operai stays. DECLARED READING: a clerk keeps the whole pay, because INPS insures no impiegato of an artisan firm and art. 6 of R.D.L. 1825/1924 puts the sickness pay on the employer; the clause takes away an integrazione, not that pay.
    
    ERT (VENETO): the Elemento Retributivo Territoriale of the CCRL Veneto panificazione and the E.R.R. of 0.44 a month are the bundled table territorial/panificazione-artigianato/veneto.json, paid to a worker whose PeriodFacts.work_province is a Veneto province (IT-BL, IT-PD, IT-RO, IT-TV, IT-VE, IT-VI, IT-VR); a province of another region owes neither and raises no issue, an unstated province leaves the run provisional with the non-blocking notice work_province_unknown, paid without them (meta.territorial_coverage listed_provinces). ERT: CCRL 25/7/2022 art. 29 p. 19 from 1/7/2022, extended to 31/12/2025 at the same amounts by the verbale of 17/12/2024 point 2 (p. 2), consolidated from January 2026 by the CCRL 26/1/2026 art. 32 A p. 22 with the same amounts and an open end (the CCRL keeps its effects until the renewal, art. 2); the level names of the CCRL tables are the level codes of this file. Omnicomprensivo: out of the TFR base and paid on no extra month (it includes the incidence on ferie and tredicesima). Professionalizzante apprentices get the ERT at their percentage in every period: the 2022 text excludes the apprentices in its first sentence and grants them the ERT at their percentage progression in the next; the specific grant prevails, as in the 2026 text (maintainer decision of 2026-12-06). E.R.R.: interconfederal agreement of 23/8/1989, CCRL 2022 art. 36 p. 22 from 1/1/2021 and CCRL 2026 art. 32 B p. 23; every employee, apprentices at a fixed 100%; out of the TFR base and on no extra month like the ERT (maintainer decision of 2026-12-06). This replaces the reading of 2026-12-05 that the ERT is a second-level element the caller states (maintainer decision of 2026-12-05: provincial and regional elements are modelled in the bundle). Paid 'per le ore effettivamente lavorate' (CCRL 2022 art. 29 p. 19, CCRL 2026 art. 32 A p. 22): by the maintainer decision of 2026-12-06 the monthly ERT loses 1/26 for each day (Monday to Saturday) of absence of the month the clause does not count as worked, floored at zero, before the part-time proration: ferie (the days of the event), sickness, an unpaid absence, a parental, paternity or extraordinary leave and any other absence; a permit in hours (ROL, ex festività, an unpaid absence of hours, hourly parental leave, nursing rest) counts its share of the worker's day, hours / (weekly hours / 6) with the stated part time or full time, else hours / (hourly divisor 173 / 26), at most one day per date. Each date counts once across all the events, and a permit on a date absent in full adds nothing (maintainer decision of 2026-12-06). Not deducted: an INAIL injury, the first 5 months of a maternity leave (from the start the event carries) and the L. 104/1992 permits; the assemblee, cariche sindacali and terapie salvavita have no input and are never deducted. The festività are not absences. The ERT is left out of the daily quota of an absence, which would deduct it again. The E.R.R. is paid flat: 'con le medesime modalità' of art. 32 B extends it to the dual apprentices. The table holds the bakeries (levels A1S to B4) and the food crafts (levels 1S to 6: 61.05 a month at level 4).
    
    INPS RATES: the employer and worker INPS rates of the sector (artigianato) are totals no 2026 INPS or association table confirms: the only component split found is the INPS guide of 2012 and the 2026 totals come from a software house page that does not prove its year. The contributions of every run rest on them. The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json).
    
    SICKNESS (Art. 46): the CCNL integrates up to 100% of the normal pay net of the worker's deductions without saying how the net pay is computed. The engine grosses up the INPS indemnity by the worker's INPS rate (the 'lordizzazione' of payroll practice, Ordine dei Consulenti del Lavoro di Salerno) and tops it up to the measure of the gross daily quota; IRPEF is left out, as it falls on both. Day bands, carenza by event, the yearly comporto are modelled; the apprentices have the same treatment (art. 58, PDF p. 116 of the FLAI print). The net pay the sickness integration refers to is read as the gross daily quota with the INPS indemnity grossed up by the worker's INPS rate, IRPEF left out (maintainer decision of 2026-12-05).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/panificazione-artigianato-confartigianato.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/panificazione-artigianato-confartigianato.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/panificazione-artigianato-confartigianato.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/panificazione-artigianato-confartigianato.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/panificazione-artigianato-confartigianato/example.py"
```
