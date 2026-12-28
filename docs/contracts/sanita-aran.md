# CCNL Comparto Sanità 2022-2024 — ARAN

| | |
|---|---|
| **CNEL code** | `S205` |
| **Sector** | Pubblica Amministrazione |
| **Family** | `pubblico-impiego` |
| **Tax sector** | `pubblica-amministrazione` |
| **Last renewal** | 2025-10-27 |
| **Workers** | 537,450 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 115 of 132 |

[← Contracts index](index.md)

??? note "Signatories"
    - ARAN
    - CISL FP
    - FIALS
    - NURSIND
    - NURSING UP
    - CISL
    - CONFSAL
    - CGS
    - CSE

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | base_salary |

1 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 78 verified / 26 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-10-27 |
| **Last review** | 2026-12-28 |
| **Latest salary tranche** | 2024-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-09-18 | maintainer (human) | confirmed |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-10-17 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-26 | claude-opus-5-6 (ai) | corrected |
| 2026-12-28 | gpt-6-sol (ai) | corrected |

??? note "Review 2026-09-18: maintainer"
    **Scope:** Whole file. The values checked were not recorded.

    - The review recorded no list of the documents it read.

??? note "Review 2026-10-12: claude-opus-5-5"
    **Scope:** Salary tables, additional months, hourly and daily divisors, overtime, leave, sickness and seniority, against the CCNL of 2 November 2022 and the definitive CCNL of 27 October 2025.

    - Salary amounts confirmed (annual table over 12; elevata qualificazione 2023: 35,000 / 13).
    - The first period started on 2022-11-02, the signing date; the new classification applies from 1 January 2023 (art. 99 c. 3).
    - Overtime is art. 47 c. 8 of the CCNL 2.11.2022, in force from 2022, not from 2024.
    - Citations moved from the ipotesi of January 2025 (other article numbers) to the definitive text of 27 October 2025.
    - Sickness: comporto of 18 months with 9 months at 100%, 3 at 90% and 6 at 50% (art. 40), not 270 days at 100%.
    - Leave: 26 days for the first three years of a first public employment (art. 35 c. 4).
    - Signatories: FP CGIL and UIL FPL did not sign; CONFSAL, CGS, CSE and CISL signed.
    - The 2025-2027 renewal is an ipotesi of 29 July 2026, not in force.

??? note "Review 2026-10-17: claude-opus-5-5"
    **Scope:** Periodic review due 2026-12-31: the tabellare of 2024 against Tabella 2a of the CCNL of 27 October 2025, and the status of the 2025-2027 renewal.

    - Tabella 2a (p. 107): the five annual amounts from 1 January 2024 over 12 give the monthly amounts of the file (21.545,34 / 12 = 1.795,445, 1.795,45 half up). Match.
    - The 2025-2027 renewal is still the ipotesi of 29 July 2026 on 2026-10-17; renewal_2025_2027_not_modelled stays open with the status recorded. The next review is moved to 2027-01-31.
    - No independent example (an ARAN worked example or a real payslip of the comparto) was found in this review.

??? note "Review 2026-11-01: claude-opus-5-5"
    **Scope:** The notice clause (Art. 53, commi 1–4 e 9, p. 80–81).

    - Notice bands by level, category and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:holiday_compensatory_rest], bands[3:day_shift], bands[4:night_shift], travel.
    - Left out: none.sunday: skipped; none.rest_day: skipped.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 53 cc. 4 and 9 (PDF pp. 80-81): the pay of the indemnity in lieu of notice, against arts. 2118 and 2121 c.c. and art. 2 c. 2 D.Lgs. 165/2001 (Normattiva).

    - The provenance did not say why the run pays the rateo of the 13th, which c. 9 does not name. The amount stays and the reason is written; the reading is worker-favourable and open to the opposite one, that 'retribuzione fissa' is the monthly pay alone.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Fixed monthly pay the file left out: CCNL 2.11.2022 arts. 24, 26-27, 31-33, 38, 92-93, 99, 106, 108-109, 111 and Tabelle H-K; CCNL 27.10.2025 arts. 2 c. 6, 22-23, 59-61; the RGS table of the advance of 2025; L. 207/2024 art. 1 c. 128 on Normattiva.

    - The professionisti had no base assignment allowance (1,000 a year), assistenti, operatori and supporto no qualification allowance (71.53 and 9.55 a month), no profile its specific allowance (Tabella J), the elevata qualificazione no position allowance (10,000 a year) and nobody the statutory advance (1% from July 2025).
    - The shift allowance of 2.07 started on 27 October 2025 instead of 1 January 2023.
    - The role infermiere of OPERATORI and ASSISTENTI held the puericultrice too, whose specific allowance is another.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Clauses of the census read against the two signed texts: CCNL 27.10.2025 arts. 12, 25, 27, 31, 35, 40-45, 51, 53, 57, 59-60, 67-68; CCNL 2.11.2022 arts. 19, 26, 47-48, 50-55, 62, 75, 84, 91-92 and Tabella E.

    - A day of parental leave by the hour was 6 hours for every worker: on a five-day week it is 7 hours and 12 minutes (art. 45 c. 4).
    - A work injury had the statutory pay alone (the 60% of the waiting days, nothing after them) in place of the whole pay (art. 42 c. 1).
    - The file held no notice for a resignation, no standby pay, no supplementary hours, no ferie accrual, and refused the overtime and the strike of a worker with a differenziale.
    - The overtime was paid to the elevata qualificazione too, whose position allowance absorbs it (art. 26 c. 9). It was paid to the holders of an incarico di elevata complessità as well, over the 5,000 a year that absorb it (CCNL 27.10.2025 art. 23 c. 6).

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Leaves the ente pays itself: CCNL 27.10.2025 arts. 39 c. 1, 44, 45, 51 c. 1, 59, 60 and CCNL 2.11.2022 art. 53, with D.Lgs. 151/2001 arts. 2, 22, 27-bis, 32, 34, 35, 42, 47, 57.

    - The maternity, the paternity, the first thirty days of parental leave, the violence leave and the permits of L. 104/1992 had the INPS indemnity of the private sector, free of contributions, in place of the ordinary pay of the ente: a nurse on leave for March 2026 had 2,070.18 in place of 2,298.21.
    - Thirty days a year of the sickness of a child were deducted as an unpaid absence: 399.34 a week.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The pay an unpaid absence divides, apart from that of a strike: CCNL 27.10.2025 arts. 57 and 59.

    - An unpaid day took off the tabellare alone, the base art. 57 names for the strike: a nurse lost 79.87 in place of 88.39 a day.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: CCNL Comparto Sanità 2019-2021, 2 novembre 2022, Art. 50 cc. 2 and 4 (permessi giornalieri retribuiti); L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

??? note "Review 2026-12-25: claude-opus-5-6"
    **Scope:** Whether the hours of an unpaid absence on one date stop at the day, and the hours of a strike: the articles on the hour, the day and the strike shorter than the day.

    - The hours of one date had no limit: 7 hours and 12 minutes took off 106.07 where the day is 88.39. They stop at the day, our reading.
    - The strike shorter than the day keeps the price of each hour, as its clause says.

??? note "Review 2026-12-26: claude-opus-5-6"
    **Scope:** The pay and the counts of the days of life-saving therapies (art. 41), read in the signed text.

    - The days were counted as ordinary sickness: past the ninth month a nurse had 229.82 a month less, past the twelfth 1,149.10 less, and the run was blocked. They are now out of the counts and paid in full.

??? note "Review 2026-12-28: gpt-6-sol"
    **Scope:** The quoted festive rates against the overtime bands of a Sunday worked with the weekly rest on another day.

    - The festive band also covers a Sunday worked with the weekly rest on another day. On a base of 13.288 euro an hour: about 1.99 more by day, 2.66 at night.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `ELEVATA_QUALIFICAZIONE` | Elevata qualificazione (ex area DS dirigenza) | € 2,886.21 | 2024-01-01 |
| `PROFESSIONISTI` | Professionisti della salute e funzionari (ex area D/DS) | € 2,076.58 | 2024-01-01 |
| `ASSISTENTI` | Assistenti (ex area C/C1) | € 1,913.48 | 2024-01-01 |
| `OPERATORI` | Operatori (ex area B/B1) | € 1,795.45 | 2024-01-01 |
| `SUPPORTO` | Personale di supporto (ex area A/A1) | € 1,701.59 | 2024-01-01 |

## Seniority increments

**Cadence:** every 1 months

**Maximum:** 0 increments

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! warning "sanita-aran/renewal_2025_2027_not_modelled · base_salary · impact unknown · awaiting_publication"
    2025-2027 RENEWAL NOT YET MODELLED. An ipotesi di CCNL 2025-2027 was signed by ARAN on 29 July 2026 with retroactive effect from 1 January 2025. Increases (monthly, 13 mensilità) from Jan 2024 base: support +41.40 (Jan 2025)/+82.80 (Jan 2026)/+106.70 (Jan 2027); operatori +43.70/+87.40/+112.60; assistenti +46.60/+93.20/+120.00; funzionari +50.50/+101.10/+130.20; elevata qualificazione +70.20/+140.50/+181.00. Not yet modelled — ipotesi pending comitato di settore, Governo, and Corte dei conti certification. STATUS CHECKED 2026-11-16: still an ipotesi; signed text of 29 July 2026 read in the lentepubblica.it copy (https://lentepubblica.it/wp-content/uploads/2026/07/2026.07.29-Ipotesi-CCNL-Comparto-2025-2027-Testo-firmato.pdf, sha256 a01df62c0521845307d76b324296c8cd97fd723daf8a7f2ffc589d498ec9af25, p. 1: 'Al termine della riunione le parti sottoscrivono l’allegata Ipotesi'). The definitive CCNL follows the controls of art. 47 D.Lgs. 165/2001.

    **Applies when:** `base_salary` applies; from 2025-01-01.

    **Remediation:** Model the 2025-2027 increases once the ipotesi is certified and signed.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL Comparto Sanità 2022-2024 signed definitively on 27 October 2025 (FP CGIL and UIL FPL did not sign). Tabella 2a (p. 107), art. 59 (divisors), art. 60 (tredicesima), art. 35 (ferie), art. 40 (malattia). | altro | 2025-10-27 | [↗](https://www.aranagenzia.it/wp-content/uploads/2025/10/2025_10_27_COMP-SANITA_2022-2024.pdf) |
| CCNL 2019-2021. Tabella D (p. 167), art. 99 (classification from 1.1.2023), art. 100 (elevata qualificazione), art. 47 (straordinario). | altro | 2022-11-02 | [↗](https://www.aranagenzia.it/wp-content/uploads/2022/11/2022_11_02_COMP-SANITA_2019-2021.pdf) |

??? note "Coverage notes"
    Layer 2 implemented. Part-time: engine scales by part_time_pct. Fixed-term: PA is excluded from NASpI addizionale (lavoratori delle pubbliche amministrazioni in statutory exclusion list per INPS guidance); fixed_term_additional_rate=0.000 in tax file. Apprenticeship: no ARAN CCNL defines percentage or under-classification tracks; narrow high-qualification form under D.Lgs. 81/2015 Art. 47 exists for research profiles but is not operationalized in any examined CCNL.
    
    Seniority via DEP (Differenziali Economici di Professionalità) per Art. 60 Fondo incarichi: selective procedure, not automatic — maximum_count=0.
    
    PROFILE ALLOWANCES. The caller states the profile with the roles; the engine does not verify the qualification. State exactly one profile role. SUPPORTO: coadiutore_amministrativo, operatore_tecnico, operatore_tecnico_addetto_assistenza, ausiliario_specializzato. OPERATORI: infermiere (generico or psichiatrico), puericultrice, oss, massaggiatore (with the massofisioterapista). ASSISTENTI: infermiere, puericultrice, oss_senior, massaggiatore_senior, assistente_infermiere (from 2024), operatore_tecnico_coordinatore. PROFESSIONISTI and ELEVATA_QUALIFICAZIONE: infermiere, ostetrica, fisioterapista, tecnico_radiologia, assistente_sanitario, and professionista_tutela_malato for the other profiles of note (1) of Tabella 4. A role covers the senior profile too. Specificità infermieristica (Art. 65, Tabella 3 p. 108), tutela del malato (Art. 66, Tabella 4 p. 108) and professionale specifica (Art. 108 CCNL 2.11.2022, Tabella J p. 171) are of 12 payments, out of the tredicesima (Art. 60 c. 2). ASSIGNMENTS: incarico_base, incarico_medio, incarico_elevato in ASSISTENTI and OPERATORI; in PROFESSIONISTI the base one is paid to who holds neither incarico_medio nor incarico_elevato; in ELEVATA_QUALIFICAZIONE the fixed part of the position is paid unless senza_incarico_di_posizione. The variable part is local: an individual element.
    
    CNEL code S205 confirmed via multiple secondary sources: lavoro-economia.it lists 'CCNL Comparto Sanità [Cnel: S205]', kitech.it and ilccnl.it concur. Not stated in the official ipotesi PDF text; CNEL archive not separately verified.
    
    PENSION FUND. Perseo Sirio (1% + 1% of the retribuzione utile ai fini del TFR). Enrolment is a fact: the silenzio-assenso of the hires from 2 January 2019 (accordo ARAN 16/09/2021) is not inferred, nor the three months a fixed term needs to enrol. The TFR conferred stays a notional INPS accrual.
    
    SALARY TABLES: 1.1.2023-31.12.2023 CCNL 2.11.2022 Tabella D (new classification from 1.1.2023; elevata qualificazione art. 100: 35,000 a year with the tredicesima); from 1.1.2024 CCNL 27.10.2025 Tabella 2a. Monthly = annual / 12, the tredicesima paid apart. The old categories of November and December 2022 and the anticipation increments are not modelled. Overtime hourly base: the retribuzione base (tabellare and differenziali) with the rateo of tredicesima over 156 (art. 47 c. 7).
    

## Raw data

The contract file this page is generated from: [`agreement/sanita-aran.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/sanita-aran.json).

## Usage example

```python
--8<-- "docs/examples/agreement/sanita-aran/example.py"
```
