# CCNL Attività Ferroviarie — AGENS

| | |
|---|---|
| **CNEL code** | `I320` |
| **Sector** | trasporto |
| **Family** | `trasporti-logistica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-05-22 |
| **Workers** | 71,518 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 12 of 150 |

[← Contracts index](index.md)

??? note "Signatories"
    - AGENS — Aziende Aderenti alla Sezione Ferroviaria di Conftrasporto
    - FILT-CGIL — Federazione Italiana Lavoratori Trasporti
    - FIT-CISL — Federazione Italiana Trasporti
    - Uiltrasporti
    - FAST-Confsal — Federazione Autonoma Sindacati Trasporti
    - UGL Ferrovieri
    - ORSA Ferrovie

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ✅ |
| **Limits of this contract** | — |

1 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 59 verified / 28 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-05-22 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-06-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-10 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 70 - Tredicesima e quattordicesima mensilità (p. 119): "il lavoratore ha diritto a tanti dodicesimi dell'ammontare della tredicesima e/o della quattordicesima mensilità, quanti sono i mesi interi di servizio prestati presso l’azienda nei 12 mesi antecedenti quello di erogazione. La frazione di mese superiore a quindici giorni va considerata a questi effetti come mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The base salaries (minimi contrattuali mensili) of all 16 posizioni retributive for the tranches from 1.6.2025, 1.11.2025 and 1.6.2026 against the pay table of the CCNL text of 22 May 2025 published by ORSA Ferrovie, a signatory union.

    - Art. 68 punto 3 (PDF p. 117, printed p. 116) prints the minimi contrattuali mensili of the 16 posizioni retributive Q1-F2 in three columns (dal 1°.6.2025, dal 1°.11.2025, dal 1°.6.2026); all 48 file values match the printed table.
    - Art. 68 punto 3.1: "Gli importi dei minimi contrattuali di cui sopra sono comprensivi dell'ex indennità di contingenza (...) nonché dell'E.D.R. di cui al Protocollo Interconfederale del 31 luglio 1992 e dell'E.D.R. di cui all'accordo nazionale del 24.1.2008." This confirms the conglobated base_salary model of the file.
    - The indennità di funzione Quadri (art. 71) is a separate element of pay (art. 68 punto 1.2 c), so the file's Q1/Q2 base_salary correctly excludes it.

??? note "Review 2026-10-31: claude-opus-5-5"
    **Scope:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Art. 31 (pp. 81-82): comporto of 12 months summed over 36 consecutive months, the net pay integrated to 100% for 9 months (days 1-3 included) and 80% for 3. The file kept 100% for 540 days of one illness: corrected to a cumulation over three years (274 days at 100% of the net pay, 80% up to 365).

??? note "Review 2026-11-01: claude-opus-5-5"
    **Scope:** The notice clause (Art. 54, tabella Livelli professionali / Durata, p. 107).

    - Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Review 2026-11-10: claude-opus-5-5"
    **Scope:** FS fund ordinary contribution, covered employer and worker eligibility against the decrees and INPS circulars.

    - Art. 2(2) of the 2017 decree requires covered employers, not merely the Agens agreement; art. 6(1)(a) gives 0.20% split two-thirds and one-third for permanent non-executives including professional apprentices. INPS 208/2015 confirms March 2015 start; INPS 107/2018 confirms changed employer coverage from August 2017; INPS 70/2020 discusses broader benefit eligibility, not the contribution base.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Art. 69 scatti table of the CCNL of 22 May 2025 (PDF p. 118), every level checked.

    - E3 scatto 22.66 -> 22.26; the other levels match the table.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Seniority table of art. 69 against the research of a separate model session; values checked on the source.

    - The 16 amounts of art. 69 match the data; the article has one table for every tranche.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[5:holiday].
    - Left out: bands[1:sunday]: more sunday bands the engine cannot tell apart; bands[2:sunday]: more sunday bands the engine cannot tell apart; bands[3:sunday]: more sunday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[6:day_shift]: more day_shift bands the engine cannot tell apart; bands[7:day_shift]: more day_shift bands the engine cannot tell apart; bands[8:day_shift]: more day_shift bands the engine cannot tell apart; travel: kind bands applied by hand.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Art. 68 c. 3 of the agreement of 22 March 2022 (PDF p. 9), the 16 minimi of the column 'dal 1.8.2023', read from the OCR of the scanned page.

    - Applied: the minimi from 1 August 2023 to 31 May 2025.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Arts. 77 and 81 of the renewal of 22 May 2025 (PDF pp. 124-125, 131-132), read from the OCR of the scanned signed text by sha256.

    - Applied: the shift allowances by rotation and the travel allowance by hours away.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 54 c. 2 (PDF p. 107), art. 68 (p. 116) and art. 84 (p. 135): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause leaves the 13th and the 14th out by its references: the ratei the run pays rest on the civil code against the clause. The amount does not change.
    - tfr_base was unset, as if the text were silent: the CCNL lists the TFR pay without the indemnity. It stays out of the base.

??? note "Review 2026-12-23: gpt-6-sol"
    **Scope:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - The clause (art. 54 c. 2) closes the pay on items of art. 68 that leave out the 13th and the 14th: the ratei the run adds are not in the contract, they rest on art. 2121 c.c. alone. Conflict between clause and law left open, as the file records.
    - Confirmed: the TFR list of art. 84 c. 2 does not name the indemnity.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime: art. 74, PDF p. 122 (page image); artt. 28, 29 and 76, p. 74 to 77 and 123 (text layer of the same text published by ORSA).

    - Weekday overtime was 20%: art. 74 has 18%.
    - Overtime at night, on a holiday and on a rest day had no rate and was refused: 35%.
    - 50% on a holiday at night matches the text.
    - Not modelled: the monthly count of art. 28 punto 3 and the first six hours a month of the quadri of 2012 (punto 4).

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 54 c. 2 (PDF p. 107) and art. 68 point 1 (PDF p. 116), both on the page image: the ratei of the 13th and the 14th in the indemnity in lieu of notice.

    - The conflict between the clause and art. 2121 c.c. was left open. It is decided (the ratei stay, maintainer decision of 2026-12-23) and the reading not taken is in the provenance with its amount. No amount changes: the run paid the ratei already.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q1` | Level Q1 — railway quadri (senior management), with IND_FUN function allowance | € 2,826.07 | 2026-06-01 |
| `Q2` | Level Q2 — railway quadri (middle management), with IND_FUN function allowance | € 2,483.02 | 2026-06-01 |
| `A` | Level A — senior railway managers, strategic operational leadership | € 2,401.34 | 2026-06-01 |
| `B1` | Level B1 — railway department managers, senior management roles | € 2,286.99 | 2026-06-01 |
| `B2` | Level B2 — railway section managers, intermediate management roles | € 2,188.97 | 2026-06-01 |
| `B3` | Level B3 — railway supervisors, operational management duties | € 2,156.31 | 2026-06-01 |
| `C1` | Level C1 — senior railway professionals, team coordination roles | € 2,107.30 | 2026-06-01 |
| `C2` | Level C2 — railway professionals, specialist operational coordination | € 2,074.62 | 2026-06-01 |
| `D1` | Level D1 — senior railway technicians, advanced professional duties | € 2,041.95 | 2026-06-01 |
| `D2` | Level D2 — experienced railway technicians, intermediate professional roles | € 1,976.62 | 2026-06-01 |
| `D3` | Level D3 — qualified railway technicians, standard professional duties | € 1,943.94 | 2026-06-01 |
| `E1` | Level E1 — specialised railway workers, technical operational duties | € 1,911.26 | 2026-06-01 |
| `E2` | Level E2 — skilled railway workers, certified operational roles | € 1,829.60 | 2026-06-01 |
| `E3` | Level E3 — semi-skilled railway workers, qualified operational tasks | € 1,796.91 | 2026-06-01 |
| `F1` | Level F1 — basic railway workers, standard operational tasks | € 1,666.23 | 2026-06-01 |
| `F2` | Level F2 — entry-level railway workers, unskilled support tasks | € 1,633.56 | 2026-06-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 7 increments

| Level | Increment (monthly) |
|---|---:|
| `Q1` | € 47.19 |
| `Q2` | € 38.27 |
| `A` | € 35.95 |
| `B1` | € 33.62 |
| `B2` | € 31.77 |
| `B3` | € 31.30 |
| `C1` | € 29.91 |
| `C2` | € 29.45 |
| `D1` | € 28.42 |
| `D2` | € 25.64 |
| `D3` | € 25.22 |
| `E1` | € 24.34 |
| `E2` | € 22.66 |
| `E3` | € 22.26 |
| `F1` | € 18.58 |
| `F2` | € 18.22 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "trasporto-ferroviario-agens/seniority_amounts_before_june_2026 · seniority · impact unknown · resolved"
    SENIORITY AMOUNTS: art. 69 of the CCNL signed on 22 May 2025 (PDF p. 118) has one table of biennial increments, with no date of its own; the same amounts apply from 1 June 2025, 1 November 2025 and 1 June 2026.

    **Applies when:** `seniority` applies; before 2026-06-01.

    **Remediation:** Resolved: art. 69 read on 2026-11-15, one table for every tranche.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Tabelle retributive I320. Three tranches: 01/06/2025, 01/11/2025, 01/06/2026. Hourly divisor 160. Contingenza=0.00, terzo elemento=0.00 for all levels confirming conglobated model. | altro | 2025-05-22 | [↗](https://ilccnl.it/ccnl/ferrovie/ferrovie-attivita-ferroviarie/tabelleretributive) |
| Seniority increments confirmed: 7 scatti biennali (24 months cadence), per-level EUR amounts from current table. Additional months 14 (tredicesima + quattordicesima) confirmed. | altro | 2025-05-22 | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=299) |
| Cross-confirmation of function allowances Q1=250.00, Q2=130.00 additive to base tabellare. Seniority per-level amounts cross-confirmed with lavoro-economia.it. | altro | 2025-05-22 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx) |
| Una tantum for Jan 2024-May 2025 gap explicitly stated as non-reflective on any contractual institute. Three salary tranches Jun 2025 / Nov 2025 / Jun 2026 confirmed. Additional months 14 cross-confirmed. | altro | 2025-05-22 | [↗](https://www.redigo.info/2025/05/ccnl-ferrovie-rinnovo-2025) |
| Apprenticeship: apprendistato professionalizzante max 36 months. Pay rates are defined in the Piano Formativo Individuale (PFI) per worker, not as a contract-level table. Source of MISSING coverage determination. | altro | 2025-05-22 | [↗](https://www.leggeinchiaro.it/ccnl-ferrovie) |

??? note "Coverage notes"
    SALARY MODEL: conglobated. ilccnl.it salary table shows contingenza=0.00 and terzo elemento=0.00 for all 16 levels. kitech.it confirms additive structure: Q1 base tabellare=2826.07 + IND_FUN=250.00 total, Q2 base=2483.02 + IND_FUN=130.00 total. Two aggregator sources (ilccnl.it, kitech.it) agree on the decomposition, establishing the function allowances are additive to the conglobated base. Primary CCNL text (AGENS/FILT-CGIL) was not directly retrieved; all parameters derive from aggregator tables.
    
    SIGNATORIES: AGENS (employer association, Conftrasporto affiliate) + FILT-CGIL/FIT-CISL/Uiltrasporti/FAST-Confsal/UGL Ferrovieri/ORSA Ferrovie (workers). CNEL code I320. The operating companies (FS Italiane, Trenitalia, RFI) are AGENS members; AGENS is the formal signatory.
    
    HOURLY DIVISOR: 160, verbatim from ilccnl.it salary table. Standard for 40h/week contractual regime (160 = 40 × 4).
    
    ADDITIONAL MONTHS: 14 — tredicesima + quattordicesima, confirmed from lavoro-economia.it and redigo.info (rinnovo May 2025).
    
    SENIORITY: biennial (cadence 24 months), maximum 7 scatti. Amounts of art. 69 of the CCNL of 22 May 2025 (FIT-CISL copy, PDF p. 118, https://www.fitcisl.org/wp-content/uploads/2025/10/CCNL-Mobilita-Attivita-Ferroviarie.pdf, sha256 270d82eb62f1e00c4bb8521e6ca06ae7fb4221fca2d985b6237426216e1e571f): every level as in the file, E2 22.66 and E3 22.26 ('E2 22,66 ... E3 22,26'); the aggregators' 22.66 for E3 was wrong.
    
    FUNCTION ALLOWANCES (IND_FUN): Q1 receives +250.00/month, Q2 receives +130.00/month. Modelled as fixed_allowances with code IND_FUN effective from first salary tranche (01/06/2025). Two aggregator sources (ilccnl.it, kitech.it) agree the allowances are additive to the base tabellare.
    
    APPRENTICESHIP. I320 specifies apprendistato professionalizzante (max 36 months per Art. 29 Parte Generale). Per leggeinchiaro.it, retributive percentages are defined in the Piano Formativo Individuale (PFI) on a per-worker basis and are not published as a contract-level table. No fixed percentage or under-classification track exists in the CCNL text; the apprenticeship array is therefore empty by contract structure, not by modelling omission. Analogous to public-sector contracts where apprendistato is excluded from scope.
    
    SALARY BEFORE JUNE 2025: from 1 August 2023 to 31 May 2025 the minimum is the last tranche of the agreement of 22 March 2022 (art. 68 c. 3, column 'dal 1.8.2023', PDF p. 9 of the signed text, sha256 5b333f0c…); the 2025 renewal starts on 1 June 2025, and its una tantum of August 2025 for January 2024 - May 2025 'non avranno riflessi su alcun istituto contrattuale'.
    
    The ordinary FS solidarity fund contribution is modelled only when EmployerProfile.solidarity_fund_covered is true. The 2017 decree limits coverage to FS-controlled rail transport employers and undertakings already covered by the predecessor fund under art. 59(6) L. 449/1997. An unknown employer fact withholds the contribution and blocks inps_employer; false owes none. Only permanent non-executive employees, including professional apprentices, contribute. The separate additional contribution on benefits and other funds potentially applicable to uncovered employers are not determined here (D.I. 99296/2017 art. 2 and art. 6; INPS circ. 107/2018 sections 4.1-4.2).
    

## Raw data

The contract file this page is generated from: [`agreement/trasporto-ferroviario-agens.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/trasporto-ferroviario-agens.json).

## Usage example

```python
--8<-- "docs/examples/agreement/trasporto-ferroviario-agens/example.py"
```
