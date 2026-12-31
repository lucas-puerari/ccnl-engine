# Registro tecnico: CCNL Organizzazioni Allevatori, Consorzi ed Enti Zootecnici (AIA-FLAI-FAI-UILA)

| | |
|---|---|
| **Codice CNEL** | `A221` |
| **Settore** | Agricoltura |
| **Famiglia** | `agricoltura` |
| **Settore fiscale** | `agricoltura` |
| **Ultimo rinnovo** | 2024-12-12 |
| **Lavoratori** | circa 1.822 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 14 su 79 |

[← Scheda del contratto](../organizzazioni-allevatori-aia.md)

??? note "Firmatari"
    - AIA
    - FLAI-CGIL
    - FAI-CISL
    - UILA-UIL
    - Confederdia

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
| **Provenienza delle regole** | 53 verified / 7 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-12-12 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2026-09-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-10 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-13 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Articolo 17 - Tredicesima e quattordicesima mensilità (p. html (no PDF; text inline on the web page)): "il dipendente ha diritto a tanti dodicesimi dell'ammontare della tredicesima e della quattordicesima mensilità quanti sono i mesi di servizio prestati nel periodo di riferimento. Le frazioni di mese superiori a 15 giorni si calcoleranno come mese intero; quelle uguali o inferiori a 15 giorni non saranno conteggiate.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Controllo 2026-11-06: claude-opus-5-5"
    **Ambito:** Accordo economico of 12 December 2024, table of p. 23 (stipendi 1/1/2025, 1/7/2025, 1/9/2026).

    - The file held the 1 July 2025 stipendi dated from 1 September 2025; the January 2025 and September 2026 columns were missing.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - third_tranche_sep_2026: All 13 levels in the agreement JSON have the exact 1/9/2026 stipendio from the signed renewal, effective 2026-09-01 with no end date; the previous period ends exclusively on that day. The engine reads base_salary.value_at(as_of), so this third tranche is paid on and after that da

??? note "Controllo 2026-11-10: claude-opus-5-5"
    **Ambito:** Area 1 Quadri minimum function allowance and its monthly, extra-month and TFR bases against the cached signed agreement.

    - Article 19 (p. 25) sets a 13% minimum of monthly remuneration for 14 monthly payments, with employer discretion above the floor; Article 16 (p. 22) includes seniority and function allowance in monthly remuneration; Article 17 (p. 24) includes it in extra months; Article 39 (p. 41) refers TFR to statute.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:holiday], bands[1:holiday_compensatory_rest], bands[2:sunday], none.shift_work, none.night_work.
    - Left out: travel: kind bands applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** The trasferta clause of the research proposal, its quote found in the cited file by sha256.

    - Applied the trasferta rule.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The INPS rates of the agricultural apprentices against the INPS circulars 140/2012, 116/2013, 108/2018, 1/2023 and 43/2026.

    - The apprentice rates are sourced: employer 10% (L. 296/2006 art. 1 c. 773; INPS circ. 108/2018 p. 11), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978), CISOA 1.50% (circ. 1/2023 p. 3), the general apprentice regime applying to the agricultural contribution too (circ. 116/2013 p. 2). The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 43/2026 p. 3) not used by this CCNL.

??? note "Controllo 2026-12-10: claude-opus-5-5"
    **Ambito:** The INPS sector of the employers of the CCNL and the CISOA of its operai and apprentices, against the INPS classification manual of May 2021, circ. 1/2023, circ. 104/2023 and allegato 1 to circ. 43/2026.

    - Confirmed: tax_sector agricoltura with the CISOA 1.50% in the operaio and the apprentice rates; the associazioni allevatori are aggregated to the agricoltura with the CISOA (manual PDF p. 38) and circ. 1/2023 (pp. 3, 5) makes the CISOA due on the apprentices of the imprese agricole.
    - Corrected: the apprentice note no longer says both that no source settles the CISOA and that the CISOA is sourced.

??? note "Controllo 2026-12-13: claude-opus-5-5"
    **Ambito:** The notice of art. 36 and 37, proposed by a separate model from the signed text and checked on its pages.

    - Art. 36 table, the cohort reduction, the halving for a resignation and the start from the middle or end of a month read on PDF pp. 39-40; the renewal of 12 December 2024 (Annex 2, pp. 62-63) changes pay only. Encoded: 48 bands over 13 levels.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 15 of the signed CCNL of 14 November 2023 (p. 21), the four overtime rates.

    - The night holiday overtime was 65%; the signed text says 'festivo notturno – 70%'. The day, holiday and night rates (30%, 50%, 50%) match and now cite the signed text instead of a press note.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 21 of the signed CCNL of 14 November 2023 (pp. 25-26), the ferie of the six- and five-day week and their accrual in twelfths.

    - The bundle held 26 days for every worker; art. 21 gives 30 with the six-day week. The five-day 26 stays the default.
    - The ferie had no accrual: the engine kept no balance. Art. 21 (p. 26) accrues them in twelfths, a month over 15 days counting whole.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 26 of the signed CCNL of 14 November 2023 (p. 30), the injury treatment.

    - The bundle had no injury treatment: INAIL alone. Art. 26 gives six months of full pay and six of half pay for sickness and injury alike; added as top-up bands. The sum of sickness and injury within twelve months is not modelled.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Art. 55 of the signed CCNL of 14 November 2023 (pp. 55-56), the AGRIFONDO contributions.

    - The bundle had no contractual pension fund. Art. 55 sets AGRIFONDO at 1.2% from each side on the TFR base, and no employer share for another fund.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** 4 October in the list of the holidays, print of July 2025, PDF p. 29.

    - 4 October searched on 23 December 2026: the print of July 2025 (PDF p. 29, sha256 97354718...) has a closed list of holidays without it.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Arts. 6 (PDF p. 7), 14, 15 (p. 20 to 22) and 19 (p. 25), page images: overtime and function allowance of the quadri, overtime on Sundays.

    - Art. 15 gives the quadri no pay past the normal hours: the levels 1/2 and 1/3 took the 30% and 50% with the hour. On Sundays and holidays the last paragraph leaves them the premium alone and the rest day.
    - Overtime on a Sunday took the weekday 30%: lett. c) counts Sundays as festive, 50%, and 70% at night.
    - The last paragraph does not take the hour out of festive overtime with no rest: art. 14 pays the hours worked on a holiday with the premium. The premium alone is paid for the ordinary hours whose event states the rest; the weekly rest moved to another day does not repay overtime hours.
    - The 13% of art. 19 waited for the caller to state the role quadro, and could be stated at 1/4 and 1/5: art. 6 has quadri at 1/2 and 1/3 only, so those levels take it always and the others never.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The working week and the hourly divisor, PDF pages 25 and 31, on the page images.

    - The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 38 hours.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause used to withhold an unpaid day, read on the page text.

    - Art. 15: hourly pay is the monthly pay over the average hours due in a month, written for overtime. The divisor 26 appears only for Sunday holidays and leave left at the end. The text sets no separate amount for a missed day: charging its hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `1/2` | Area 1 Livello 2 (Quadri) | € 2,399.31 | 2026-09-01 |
| `1/3` | Area 1 Livello 3 | € 2,294.85 | 2026-09-01 |
| `1/4` | Area 1 Livello 4 | € 2,189.92 | 2026-09-01 |
| `1/5` | Area 1 Livello 5 | € 2,111.95 | 2026-09-01 |
| `2/1` | Area 2 Livello 1 | € 2,034.03 | 2026-09-01 |
| `2/2` | Area 2 Livello 2 | € 1,979.85 | 2026-09-01 |
| `2/3` | Area 2 Livello 3 | € 1,901.06 | 2026-09-01 |
| `2/4A` | Area 2 Livello 4A | € 1,796.81 | 2026-09-01 |
| `2/4B` | Area 2 Livello 4B | € 1,762.61 | 2026-09-01 |
| `2/5` | Area 2 Livello 5 | € 1,742.62 | 2026-09-01 |
| `2/6` | Area 2 Livello 6 | € 1,663.92 | 2026-09-01 |
| `3/1` | Area 3 Livello 1 | € 1,504.48 | 2026-09-01 |
| `3/2` | Area 3 Livello 2 | € 1,375.90 | 2026-09-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Senza effetto sugli importi

!!! note ""
    SIMPLIFICATION: First tranche (Jan 2025) from Dec 2024 renewal not modeled; no per-level table confirmed for that date. Engine returns no result for as_of before 2025-09-01.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.wolterskluwer.it/ | tabella_retributiva | 2024-12-12 | [↗](https://www.wolterskluwer.it/) |
| https://www.kitech.it/ | tabella_retributiva | 2024-12-12 | [↗](https://www.kitech.it/) |
| https://www.confederdia.it/2023/11/30/ipotesi-di-accordo-rinnovo-ccnl-dipendenti-dalle-organizzazioni-degli-allevatori-consorzi-ed-enti-zootecnici/ | altro | 2023-11-14 | [↗](https://www.confederdia.it/2023/11/30/ipotesi-di-accordo-rinnovo-ccnl-dipendenti-dalle-organizzazioni-degli-allevatori-consorzi-ed-enti-zootecnici/) |
| https://www.lavoro-economia.it/ | altro | 2024-12-12 | [↗](https://www.lavoro-economia.it/) |

??? note "Note di copertura"
    Salary model: conglobated. Wolters Kluwer tables show Minimo = Totale with no separate contingenza column. fixed_allowances = [] for all levels.
    
    Hourly divisor 164.67 = 38h/week x 52 / 12, confirmed from Art. 11 CCNL (FLAI PDF). Tredicesima + quattordicesima = 14 additional months (Art. 17 CCNL).
    
    Seniority: 10 biennial scatti per Art. 18 CCNL (FLAI PDF + Confederdia confirmed). Cadence biennale (24 months). Amounts effective 2025-01-01 per Dec 2024 economic renewal.
    
    SIMPLIFICATION: Art. 9 defines national professional apprenticeship pay for Area 2 levels 3, 4A, 4B and 5. Annex 4 describes training profiles. The ordinary notice bands are withheld for an active apprentice; Art. 9 does not give a replacement duration. State the actual training end where shortened.
    
    Headcount: ~1,822 workers (AIA, CNEL archive 2023).
    
    APPRENTICE INPS RATES: the associazioni allevatori are agricultural employers by aggregation (see the INPS CLASSIFICATION note), so the CISOA of the 'imprese agricole' of INPS circ. 1/2023 (https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2023/01/Circolare_14038/Allegati/14955_Circolare-numero-1-del-04-01-2023.pdf, sha256 722fdf7ee788960fcd542555958f1ce347e3e06b202f36260af8b89f46d54201) p. 3: the CISOA covers 'i lavoratori agricoli operai, impiegati, quadri e apprendisti professionalizzanti dipendenti da imprese agricole con contratto di lavoro a tempo indeterminato' (circ. 77/2017) and, from 1 January 2022, the first- and third-level apprentices; the employer pays a contribution 'pari all’1,50% dell’imponibile contributivo' on their pay too (pp. 3 and 5). The operai OTI rate of the agricoltura holds it: 'CIS operai agricoli 1,5000' within the 'Totale a carico azienda 33,9530' of allegato 1 to INPS circ. 43/2026 (https://www.fiscoetasse.com/files/21591/circolare-n43-del-07-04-2026-allegato1.pdf, sha256 39a526358cec2ec2bd75e468c07a5cd72dc2bade525aeb80ee4e605ba4f16194, p. 1). An apprentice of the CCNL owes the agricultural apprentice rates, employer 13.11%: 10% of L. 296/2006 art. 1 c. 773 (INPS circ. 108/2018 p. 11; 1.5% and 3% in the first two years up to nine employees), NASpI 1.31% 'dovuto per gli apprendisti, artigiani e non artigiani' (circ. 140/2012 p. 6) plus 0.30% (art. 25 L. 845/1978) and CISOA 1.50%; worker 5.84%. The disoccupazione agricola of 2.75% is not due: the apprentices are insured by the NASpI since 2013 (circ. 116/2013 p. 2; maintainer decision of 2026-12-05). The cooperatives of L. 240/1984 follow another regime (circ. 1/2023 p. 3) not used by this CCNL.
    
    INPS CLASSIFICATION: 'Con decreto del Ministero del lavoro 11.2.1952 è stata disposta l’aggregazione dell’Associazione provinciale allevatori al settore Agricoltura [...] L’aggregazione trova applicazione anche per le Associazioni regionali e nazionale. Alle associazioni suddette viene esteso quindi il regime contributivo previsto per le aziende agricole, compresa la CISOA (Messaggio n. 1591 del 11.4.2016)' (INPS Manuale di classificazione dei datori di lavoro, May 2021 (https://www.inps.it/content/dam/inps-site/pdf/allegati/3212KEY-manuale_di_classificazione_dei_datori_di_lavoro_maggio_2021.pdf, sha256 ad8704fbb47ccf22b7f3728a2537351294a12b2aa031a7bb2cce88121d884678), PDF p. 38). tax_sector agricoltura: an operaio a tempo indeterminato costs the employer 25.453% with the CISOA 1.50%, an apprentice 13.11% with it. The manual gives no CSC or CA of its own to A.P.A., A.R.A. and A.I.A., and message 1591/2016 was not read in its own text: the quote is the manual's.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/organizzazioni-allevatori-aia.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/organizzazioni-allevatori-aia.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/organizzazioni-allevatori-aia.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/organizzazioni-allevatori-aia.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/organizzazioni-allevatori-aia/example.py"
```
