# Registro tecnico: CCNL RSA e Strutture Residenziali Socio-Assistenziali (AIOP)

| | |
|---|---|
| **Codice CNEL** | `T091` |
| **Settore** | residenze sanitarie assistenziali — personale non medico |
| **Famiglia** | `socio-sanitario` |
| **Settore fiscale** | `terziario` |
| **Ultimo rinnovo** | 2012-03-22 |
| **Lavoratori** | 11.594 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 26 su 132 |

[← Scheda del contratto](../rsa-aiop.md)

??? note "Firmatari"
    - AIOP
    - FP-CGIL
    - CISL-FP
    - UIL-FPL
    - UGL Sanità
    - FISMIC-CONFSAL
    - FIALS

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
| **Provenienza delle regole** | 96 verified / 3 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2012-03-22 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2028-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-10 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-11-08: claude-opus-5-5"
    **Ambito:** The monthly values of the levels against the primary tables (text layer).

    - 24 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Controllo 2026-11-10: claude-opus-5-5"
    **Ambito:** AIOP signed agreement: signing, validity, seniority premium, TFR, thirteen payments and ratification; renewal provision inspected.

    - Premium verified on PDF page 11; ratification on page 12, start date on page 8, signing date on page 7. No later replacement verified.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source text.

    - Added the comporto window of the CCNL.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Controllo 2026-11-16: claude-opus-5-5"
    **Ambito:** Apprentice pay (art. 23, PDF p. 12): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant PREMIO_ANZIANITA_2023 = false: Percentuale sul minimo contrattuale della retribuzione base; premio anzianità legato a dieci anni di servizio alla firma 2023 non spettante agli apprendisti di nuova assunzione.
    - Clause: Il trattamento dell'apprendista viene fissato sulla base del minimo contrattuale della retribuzione
base previsto per livello, secondo le percentuali della seguente tabella:

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Whether and how apprentices accrue seniority increments.

    - Articolo 23 - Apprendistato (PDF p. 11): Per quanto non espressamente contemplato dalle disposizioni normative, valgono le norme previste dal presente articolo contrattuale o, in carenza, quelle relative al personale assunto a tempo indeterminato.
    - The apprentice_seniority limitation is replaced by the rule the text gives.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Hourly base and divisor, night, holiday and shift supplements, travel allowance, apprentice pay: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:night], bands[1:holiday], bands[2:sunday], none.shift_work.
    - Hourly divisor 165 corrected to 173 (art. 51, p. 26); the base is the minimo conglobato of art. 52.
    - Sunday: art. 12 and art. 52 conflict; the file follows the 15% of art. 52.
    - Travel: art. 45 c. 3 leaves the forfait to the employer (employer_discretion).
    - Apprentice pay: art. 23 percentages (80% then 90%) replace the 100% passthrough; 'Dal 13° mese' read as month 19.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Readings the signed text leaves open, settled by the maintainer decisions of 2026-12-05: seniority_premium_2023.

    - The service in the Azienda or Gruppo is a fact of the employer: the caller states it as the start of service (maintainer decision of 2026-12-05).

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The termination notice of art. 66 and the TFR base of art. 67, from a proposal by gpt-6-sol on the signed text of 10 December 2026, against art. 60 of the CCNL of 2012.

    - The quotes match the text layer of the signed PDF (sha256 recorded), p. 40 and p. 5. The proposal applied the new start to every act and listed level D4: the start now applies from 11 December 2026 (starts_from), and D4 is left out because the bundle has no such level and art. 54 gives it no pay.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** Arts. 4, 54 and 56 of the signed CCNL of 10 December 2026: the pay tables of 1 January 2027 and 2028 and the hourly divisor.

    - The bundle stopped at the 2023 bridge tables, open-ended: art. 54 sets the minimo totale of every level from 1 January 2027 and 1 January 2028 (pp. 36-37); no table applies before 2027.
    - The hourly divisor was 173 of the 2012 CCNL: art. 56 sets 165, in force from 11 December 2026 (art. 4: effects from the day after the signature).

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** Arts. 43, 57 and 60 of the signed CCNL of 10 December 2026: sickness top-up, weekday overtime and holiday allowance.

    - Sickness top-up 90% for days 1-17 and 100% for days 18-180 from 11 December 2026 (art. 43, p. 30); the 2012 rules stay for the earlier months.
    - Weekday daytime overtime at 20% (art. 57, p. 38), was 15%.
    - Holiday allowance of 17.82 or 8.91 EUR per turn (art. 60, p. 39) replaces the 15% hourly supplement.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** Art. 48 of the CCNL RSA AIOP 2012 and art. 53 of the CCNL of 10 December 2026: the position allowance by years in the same company and level.

    - Art. 48 of 2012 (p. 25): 40.00 euro at 5 years in the same company and level, for 13 months and TFR-relevant, levels A to E3; it was not encoded.
    - Art. 53 of 2026 (p. 36): the same 40.00 at 5 years, 20.00 more at 10 and at 20, from 11 December 2026; not for D4, F, G, H.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The pronta disponibilità of art. 53 of 2012, the agreement of 22 October 2013 as AIOP's integrated text records it, and art. 58 of the CCNL of 10 December 2026.

    - The pronta disponibilità was not encoded: 12.00 euro per 12 hours from 2012 (p. 26), 15.00 from the agreement of 22 October 2013 (AIOP integrated text, p. 63, note 11), 17.00 from 11 December 2026 with a shorter turn paid pro rata plus 10% (p. 38).
    - The agreement of 22 October 2013 itself was not found; its amount rests on AIOP's integrated text.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The residential standby of art. 55 of the CCNL of 2012 and art. 60 of the CCNL of 10 December 2026.

    - Art. 55 of 2012 (p. 27) and art. 60 of 2026 (p. 39): the residential standby was not encoded; 79.47 a month, 6.16 a day up to 10 days a month.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The sickness and injury treatment of art. 39 of the CCNL of 2012 and art. 43 of the CCNL of 10 December 2026.

    - Art. 39 a of 2012: 100% of the net pay up to the 180th day, where the bundle had 50% and 75% from an unverified record.
    - Art. 43 of 2026: the net cap makes days 18-180 100% of the net pay; the 90% bands stay gross.
    - Arts. 39 b and 43: the injury top-up to 100% of the net pay up to the 180th day was not encoded.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Overtime: art. 52 of the CCNL of 2012, PDF p. 26, and art. 57 of that of 10 December 2026, p. 38 (page images).

    - 15%, then 20% from 11 December 2026, 30% and 50% match the texts; the source had no page.

??? note "Controllo 2026-12-24: claude-opus-5-6"
    **Ambito:** The working week and the hourly divisor, PDF pages 8 and 37, on the page images.

    - The INAIL daily base of a run that states no week took 40 hours over the divisor of a shorter week: 38 hours.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - art. 56: one twenty-sixth for a day and one hundred and sixty-fifth for an hour, also for unpaid absences.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `H` | Livello H | € 3,624.15 | 2028-01-01 |
| `G` | Livello G | € 3,024.44 | 2028-01-01 |
| `F` | Livello F | € 2,305.05 | 2028-01-01 |
| `E3` | Livello E3 | € 1,986.60 | 2028-01-01 |
| `E2` | Livello E2 | € 1,920.60 | 2028-01-01 |
| `E1` | Livello E1 | € 1,705.62 | 2028-01-01 |
| `D3` | Livello D3 | € 1,645.67 | 2028-01-01 |
| `D2` | Livello D2 | € 1,609.66 | 2028-01-01 |
| `D1` | Livello D1 | € 1,561.78 | 2028-01-01 |
| `C` | Livello C | € 1,561.78 | 2028-01-01 |
| `B` | Livello B | € 1,442.85 | 2028-01-01 |
| `A` | Livello A | € 1,345.93 | 2028-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

Nessun limite ancora valido registrato per questo contratto.

### Voci chiuse

Solo per memoria, non sono più limiti.

!!! note "rsa-aiop/apprenticeship_under_classification · base_salary · effetto sugli importi: yes · chiuso con una fonte"
    Apprenticeship: art. 23 pays the apprentice a share of the minimo of the destination level, 80% then 90% (A-D: 18 + 18 months; E-F: 21 + 21 months); the earlier note read it as sotto-inquadramento. (review of 2026-12-04)

    **Ambito registrato:** si applica `base_salary`.

    **Nota di chiusura:** Resolved: percentage tracks of art. 23 (review of 2026-12-04).

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| Original CCNL signed 22/03/2012, effective 01/04/2012. Art. 49 salary table, Art. 51 hourly divisor, Art. 54 tredicesima. | altro | 2012-03-22 | [↗](https://acopnazionale.it/wp-content/uploads/2022/03/ccnl-rsa-aiop-2012.pdf) |
| Accordo ponte 03/10/2023, effective 01/10/2023, valid to 30/06/2024. Full salary table confirmed. | altro | 2023-10-03 | [↗](https://www.frgeditore.it/images/cop/pdf/titolo-6/ccnl/rsa/63_accordo_3-10-2023_aiop.pdf) |
| AIOP RSA bridge agreement signed 3 October 2023, ratified 24 October 2023 | associazione | 2023-10-03 | [↗](https://www.aiop.it/Portals/0/documenti/CCNL/Accordo%20ponte%20RSA%202021-2023.pdf) |

??? note "Note di copertura"
    CCNL T091 — AIOP RSA. Conglobated. 12 levels: A-B-C-D1-D2-D3-E1-E2-E3-F-G-H. Divisor 173 (art. 51 of 2012) until 10 December 2026, 165 from 11 December 2026 (art. 56 of the CCNL of 10 December 2026), 13 months. Original 2012 contract, updated by the accordo ponte of October 2023 and renewed on 10 December 2026.
    
    Accordo ponte (Oct 2023) table in force until 31 December 2026: the CCNL of 10 December 2026 (effects from 11 December, art. 4) gives no 2026 table; its art. 54 sets the minimo totale from 1 January 2027 and 1 January 2028. Not modelled from the 2026 CCNL yet: level D4 (assistente infermiere, classification of p. 33, no minimum in art. 54); the collective superminimo of art. 54 (individual, for holders of the 2012 one); the further comporto of a disabled worker (art. 43); meal, lodging and split-shift amounts. Modelled from 11 December 2026: the sickness top-up at 90% of the gross pay then 100% of the net pay (art. 43), weekday overtime at 20% (art. 57), the holiday allowance of 17.82 or 8.91 EUR per turn (art. 60, HolidayWorkEvent.service over_half_shift or half_shift, asked when not stated), the indennità di posizione of art. 53 (40 EUR after 5 years in the same company and level, already in art. 48 of 2012, 20 more after 10 and after 20, levels A-E3; Employment.level_started_on), the pronta disponibilità of art. 58 (17.00 EUR per 12 hours, a shorter turn pro rata plus 10%) and the residential reperibilità of art. 60, already in art. 55 of 2012 (StandbyEvent residential_month at 79.47 EUR, residential_day at 6.16 for up to 10 occasional days a month; beyond 10 days report the month). (review of 2026-12-16)
    
    APPRENTICE SENIORITY (art. 23, PDF p. 11): what the apprenticeship article does not rule follows the rules of the staff hired without a term, so an apprentice accrues the seniority award of art. 48 of the level (40 euro after five years in the same firm and level), which a 36- or 42-month apprenticeship does not reach on its own.
    
    COMPORTO OF SEVERAL ILLNESSES (Malattia - conservazione del posto, PDF p. 39, https://www.aiop.it/Portals/0/documenti/CCNL/ccnl_AiopRSA_v1_0.pdf, sha256 278e7c71b2b22f866dedd0aa4b89357df908966b3ce80d7c39fa58dc39744e4e): 'Il datore di lavoro può recedere dal rapporto allorquando il lavoratore si assenti oltre il limite dei dodici mesi complessivi (sommando tutti gli eventi) nell'arco di un quadriennio mobile.' Modelled as sickness_rules.comporto_windows: 365 days within the 48 months before the day; 12 months as 365 days; the 2 more months of a relapse with a long hospital stay are not modelled.
    
    TERMINATION NOTICE (art. 66 of the CCNL of 10 December 2026, same lengths as art. 60 of 2012): 15 days of actual work for levels A, B and C, 30 calendar days for the others, dismissal and resignation alike; from the next 16th or 1st for an act received from 11 December 2026, the day after before; the indemnity is in the TFR base (art. 67). Level D4 (assistente infermiere) of art. 45 is not in the bundle: the signed text sets no pay for it.
    
    SICKNESS AND INJURY (art. 39 of 2012, art. 43 of 2026): before 11 December 2026 sickness is topped up to 100% of the net pay up to the 180th day, counted per episode, not over the two years the clause names (repeated episodes are paid more); from 11 December 2026 90% of the gross pay to day 17 and 100% of the net pay from day 18 to day 180, the net cap of the clause. A work injury: full pay up to the INAIL indemnity, then 100% of the net pay up to the 180th day.
    
    Seniority: CCNL RSA-AIOP provides a flat EUR 40/month after 5 years of service (levels A-E3 only; F/G/H excluded). Modelled as cadence_months=60, maximum_count=1 — correct for new hires (single increment at month 60). The separate October 2023 seniority premium is modelled for employees with ten years at the same employer or group at signing (3 October 2023), using the caller-supplied employment start date as the start of group service. Earlier service at another group company must be reflected in that date; without a known start date the premium is not paid. Ratification is confirmed by the signed AIOP copy. The premium clause does not separately state a start date; 1 October 2023 is inferred from the agreement's effective date. No later replacement agreement has been verified; the 2023 agreement provides for continuation or annual renewal pending replacement, so the allowance remains open-ended pending evidence of a later change or absorption. The service in the Azienda or Gruppo is a fact of the employer: the caller states it as the start of service (maintainer decision of 2026-12-05).
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/rsa-aiop.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/rsa-aiop.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/rsa-aiop.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/rsa-aiop.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/rsa-aiop/example.py"
```
