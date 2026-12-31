# Registro tecnico: CCNL Scuole Private Laiche (ANINSEI-Assoscuola)

| | |
|---|---|
| **Codice CNEL** | `T231` |
| **Settore** | istruzione privata laica |
| **Famiglia** | `istruzione-formazione` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2024-06-15 |
| **Lavoratori** | 63.999 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 26 su 131 |

[← Scheda del contratto](../scuole-private-laiche-aninsei.md)

??? note "Firmatari"
    - ANINSEI
    - Assoscuola
    - UIL Scuola RUA
    - CONFSAL-SNALS
    - ANIEF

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
| **Provenienza delle regole** | 46 verified / 66 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2024-06-15 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-09 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | corrected |
| 2026-12-02 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-sonnet-5-6 (ai) | confirmed |

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 90 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-09: claude-opus-5-5"
    **Ambito:** Historic scatti, thirteenth and TFR, pp. 51, 53, 82.

    Nessuna osservazione.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Travel allowance: the clause located in the cited file by sha256.

    - Applied: travel delegated to second-level bargaining.

??? note "Controllo 2026-11-29: claude-opus-5-5"
    **Ambito:** Art. 38 (PDF p. 68), holidays falling on a Sunday.

    - The clause lists no holiday: by the maintainer's decision of 2026-11-29 'tutte le festività civili e religiose' are the national holidays and the patron (art. 39 declares it festivo), without Easter Sunday, with 4 November and without 4 October; a 26th of the retribuzione globale each.

??? note "Controllo 2026-12-02: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:sunday], none.shift_work.
    - Left out: travel: kind delegated applied by hand.

??? note "Controllo 2026-12-02: claude-opus-5-5"
    **Ambito:** Art. 38 c. 8 (overtime coefficients, PDF p. 68) art. 21 (tredicesima, PDF p. 51) and art. 24 (salario di anzianità, pp. 58-59) of the CCNL ANINSEI 2024-2027, located in the cited file by sha256.

    - Corrected: the overtime is 25% weekday, 45% night, 50% holiday, 65% night holiday (coefficients 1,25, 1,45, 1,50, 1,65), not 35/40/50/60.
    - The preserved salario di anzianità of earlier contracts is stated as an individual element.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority.

    - The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Art. 57 (PDF p. 78) and art. 66 (p. 82): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause takes the computation of art. 2121 c.c., which holds the rateo. The amount does not change.

??? note "Controllo 2026-12-23: gpt-6-sol"
    **Ambito:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - The clause computes the pay 'ai sensi dell'Art. 2121 CC' and does not name the 13th: its rateo rests on that article, which the model was not given.
    - Silent on the indemnity in the TFR base: out of it, as the file has it by default.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Parte seconda, arts. 2, 5, 19, 27, 33 and 38 (PDF pp. 26, 32, 50, 54-55, 58-64 and 68): the hourly quota of each week; the pages of arts. 27 and 33 a) on the image.

    - The weeks shorter than the one of the general divisor took that divisor with no warning: the hours of overtime, night and holiday work of those workers were underpaid.
    - The contract runs from 1 September 2024 (art. 2), not from 1 January 2024 as the coverage note said.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Parte seconda, arts. 5 and 33 (PDF pp. 28-33 and 58-59): the levels whose staff has a week shorter than 38 hours.

    - Added: the levels of each week, for the notice of a week not stated.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: art. 38 (PDF pp. 67-68), page images.

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 50%, at night 65%.

??? note "Controllo 2026-12-31: claude-sonnet-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid absence, read on the page text of the signed agreement with the rule of the file beside it.

    - PDF page 54-55: Art. 27 (odd wording "oraria giornaliera", clearly the day). No explicit absence clause found.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `VIII_B` | Livello VIII B — quadro superiore con massima responsabilita gestionale | € 1,819.62 | 2027-01-01 |
| `VIII_A` | Livello VIII A — quadro superiore, direttore o responsabile di sede | € 1,725.56 | 2027-01-01 |
| `VII` | Livello VII — quadro intermedio, responsabile di plesso o coordinatore | € 1,646.17 | 2027-01-01 |
| `VI` | Livello VI — docente coordinatore o tecnico senior con responsabilita | € 1,619.64 | 2027-01-01 |
| `V` | Livello V — docente o impiegato di concetto con autonomia operativa | € 1,619.64 | 2027-01-01 |
| `IV` | Livello IV — impiegato o tecnico di concetto | € 1,519.52 | 2027-01-01 |
| `III` | Livello III — operatore specializzato, mansioni tecnico-pratiche | € 1,446.24 | 2027-01-01 |
| `II` | Livello II — operatore qualificato, mansioni esecutive di supporto | € 1,379.61 | 2027-01-01 |
| `I` | Livello I — personale ausiliario e operatore generico | € 1,347.46 | 2027-01-01 |

## Semplificazioni note

### Di questo contratto

Ogni voce è un limite noto del modello. Un limite aperto che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento di ogni risultato a cui si applica (`open_limitation`); il risultato elenca quelli che lo riguardano in `assurance.limitations`.

Nessuna semplificazione registrata.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://foe.it/files/2024/07/CCNL-ANINSEI_2024-2027cd.pdf | altro | 2024-06-15 | [↗](https://foe.it/files/2024/07/CCNL-ANINSEI_2024-2027cd.pdf) |

??? note "Note di copertura"
    RENEWAL: CCNL signed 2024-06-15 by ANINSEI and Assoscuola with UIL Scuola RUA, CONFSAL-SNALS and ANIEF. Validity 01/09/2024-31/12/2027 (parte seconda, art. 2, PDF p. 26), normative part included. Economic effects from 01/01/2025.
    
    CONGLOBATED MINIMUMS (Art. 23): contingenza maturata al 30/11/1991 comprensiva dell'EDR e' inglobata nella retribuzione tabellare (Art. 22). Values are fully conglobated — no separate contingenza or EDR column.
    
    SALARY TABLE (Art. 22): four tranches. Carry-over base from old CCNL 2021-2023 dal 01/09/2023 applies from 2024-06-15 to 2024-12-31. All four tranches read directly from Art. 22 table in PDF (pdftotext -layout, pages 51-53).
    
    HOURLY DIVISOR (Art. 27, PDF pp. 54-55): 165 for the week of 38 hours, 156 for 36, 147 for 34, 139 for 32, 104 for 24, 78 for 18, by Employment.full_time_weekly_hours; 99.67 and 90.91 for the 23 and 21 conventional hours of the teachers on annual hours (Art. 33 b). Level VI takes 78 and level VII 90.91 without a week stated; for the other levels the run takes 38 hours, with a notice on levels II to V: state the week of the teachers of levels IV and V and of the educators. Their pay is the whole one of the level (Art. 19 proportions it to the week of Art. 33), so 24 or 18 hours are a full time, not a part time. Another week has no divisor and its hour is refused.
    
    ADDITIONAL MONTHS (Art. 21): 13 (tredicesima only, paid by 16 December).
    
    SALARIO DI ANZIANITA' (art. 24, PDF pp. 58-59): the hire-date cohort amounts are modelled. A worker who already had a salario di anzianità of earlier contracts adds it ('tale importo va ad incrementare quanto già percepito'): the caller states the preserved monthly balance of the scatti of 1997 as IndividualElement(code='pre_1998_scatti', absorbable=False, extra_months=True, tfr_relevant=True); it is not rebuilt from the 5% rate.
    
    APPRENTICESHIP (Art. 9.7): percentages 85/90/100% over 36 months confirmed from Art. 9.7 of ANINSEI CCNL 2024-2027 PDF. Destination level list not specified in available pages; all nine levels modelled as destinations (conservative assumption — no restriction applied). This may overstate eligible levels but never understates payroll cost.
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/scuole-private-laiche-aninsei.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/scuole-private-laiche-aninsei.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/scuole-private-laiche-aninsei.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/scuole-private-laiche-aninsei.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/scuole-private-laiche-aninsei/example.py"
```
