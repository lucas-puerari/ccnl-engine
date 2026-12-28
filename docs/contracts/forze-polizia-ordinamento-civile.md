# DPR 24 marzo 2025, n. 53 — Forze di Polizia ad ordinamento civile (Triennio 2022-2024)

| | |
|---|---|
| **CNEL code** | `N/A` |
| **Sector** | Pubblica Sicurezza — Forze di Polizia ad ordinamento civile |
| **Family** | `forze-polizia` |
| **Tax sector** | `pubblica-amministrazione` |
| **Last renewal** | 2025-03-24 |
| **Workers** | 133,775 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 16 of 64 |

[← Contracts index](index.md)

??? note "Signatories"
    - Presidenza del Consiglio dei Ministri
    - SIULP
    - SAP
    - SIAP
    - FSP Polizia di Stato
    - Federazione COISP-MOSAP
    - SILP CGIL
    - SAPPE
    - SINAPPE
    - OSAPP
    - UILPA PP
    - USPP
    - CISL FNS

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ✅ |
| **Limits of this contract** | termination_notice |

5 documented simplification(s) and 1 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 73 verified / 130 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-03-24 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-10 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-10: claude-opus-5-5"
    **Scope:** Functional seniority allowance annual tables, targeted amendment and stipend conversion convention.

    - The allowance is paid on the thirteenth; the source does not print the installment divisor. Disciplinary and special-rank eligibility remains limited.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:night], bands[1:holiday], bands[2:rest_day].
    - Left out: hourly_base: no method; bands[3:day_shift]: work/role/rate not applicable (Polizia di Stato: servizi di controllo del territorio indicati nell'articolo 16); bands[4:night_shift]: work/role/rate not applicable (Polizia di Stato: servizi di controllo del territorio indicati nell'articolo 16); travel: kind bands applied by hand.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** The indennità di missione against DPR 57/2022 art. 9.

    - The file had no travel allowance.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Whether the hours of the supplements are paid on top of the monthly pay, against the signed text.

    - 2 bands had no hours_paid_apart.

??? note "Review 2026-12-07: claude-opus-5-5"
    **Scope:** Renewal 2025-2027 stipends and overtime (D.P.R. 226/2026), the 2024 overtime (D.P.R. 53/2025 art. 6), the thirteenth monthly payment, the functional allowance of the intermediate and coordinator ranks, the art. 16 territory-control shift allowance and the aspettativa per infermità.

    - The 2025-2027 stipend periods were missing; the overtime bands were percentages with no source, the decrees fix an hourly amount by qualifica.
    - Seven ranks had no functional allowance; the sickness rule (270 days at full pay) had no source: D.P.R. 3/1957 art. 68 gives 12 months full and 6 at half pay.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Leaves the administration pays itself: D.P.R. 15 marzo 2018 n. 39, art. 8 (Normattiva, testo vigente al 24/12/2026), Art. 8 c. 7 (congedo parentale); D.P.R. 15 marzo 2018 n. 39, art. 8 (Normattiva, testo vigente al 24/12/2026), Art. 8 c. 7 (congedo parentale); D.P.R. 20 aprile 2022 n. 57 (GU S.O. 21 del 31/05/2022), Art. 25 c. 3 (congedo straordinario per donne vittime di violenza di genere); L. 5 febbraio 1992 n. 104, art. 33 (Normattiva, testo vigente al 24/12/2026), Art. 33 c. 3 L. 104/1992.

    - The leaves had the INPS indemnity of the private sector, free of contributions, in place of the pay of the administration; the sickness of a child was deducted.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** What a day without pay takes off: the decrees of the police searched for a daily pay, then the rules of the State on the parts of a monthly pay.

    - The divisor was 26 with no clause behind it; both rules of the State count thirtieths. No text names a day of absence: the record stays derived.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Marriage leave and the ten hours a year of L. 106/2025 art. 2 the administration pays itself: D.P.R. 10 gennaio 1957 n. 3, art. 40 (Normattiva, testo vigente al 24/12/2026), Art. 40 c. 1 D.P.R. 3/1957; L. 18 luglio 2025 n. 106, art. 2 (Normattiva), Art. 2 cc. 1-2 L. 106/2025.

    - Both had no clause, so a run with one of them was blocked. The marriage leave is paid whole by the text; the ten hours are whole by our reading.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `COMM_CAPO` | Commissario Capo (param 150,50) | € 2,602.52 | 2027-01-01 |
| `SOST_COMM_COORD` | Sostituto Commissario Coordinatore (param 148,00) | € 2,559.29 | 2027-01-01 |
| `COMMISSARIO` | Commissario (param 148,00) | € 2,559.29 | 2027-01-01 |
| `SOST_COMM` | Sostituto Commissario (param 143,50) | € 2,481.47 | 2027-01-01 |
| `ISP_SUP_8A` | Ispettore Superiore con 8 anni di qualifica (param 140,00) | € 2,420.95 | 2027-01-01 |
| `ISP_SUPERIORE` | Ispettore Superiore (param 137,50) | € 2,377.72 | 2027-01-01 |
| `VICE_COMM` | Vice Commissario (param 136,75) | € 2,364.75 | 2027-01-01 |
| `ISP_CAPO` | Ispettore Capo (param 133,50) | € 2,308.55 | 2027-01-01 |
| `SOV_CAPO_COORD` | Sovrintendente Capo Coordinatore (param 131,00) | € 2,265.32 | 2027-01-01 |
| `ISPETTORE` | Ispettore (param 131,00) | € 2,265.32 | 2027-01-01 |
| `SOV_CAPO_4A` | Sovrintendente Capo con 4 anni di qualifica (param 125,75) | € 2,174.53 | 2027-01-01 |
| `VICE_ISP` | Vice Ispettore (param 124,75) | € 2,157.24 | 2027-01-01 |
| `SOV_CAPO` | Sovrintendente Capo (param 124,25) | € 2,148.59 | 2027-01-01 |
| `ASSISTENTE_CAPO_COORD` | Assistente Capo Coordinatore (param 121,50) | € 2,101.04 | 2027-01-01 |
| `SOVRINTENDENTE` | Sovrintendente (param 121,50) | € 2,101.04 | 2027-01-01 |
| `ASSISTENTE_CAPO_5A` | Assistente Capo con 5 anni di qualifica (param 117,00) | € 2,023.22 | 2027-01-01 |
| `VICE_SOV` | Vice Sovrintendente (param 116,75) | € 2,018.90 | 2027-01-01 |
| `ASSISTENTE_CAPO` | Assistente Capo (param 116,50) | € 2,014.58 | 2027-01-01 |
| `ASSISTENTE` | Assistente (param 112,00) | € 1,936.76 | 2027-01-01 |
| `AGENTE_SCELTO` | Agente Scelto (param 108,50) | € 1,876.24 | 2027-01-01 |
| `AGENTE` | Agente (param 105,25) | € 1,820.04 | 2027-01-01 |

## Seniority increments

**Cadence:** every 1 months

**Maximum:** 0 increments

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "forze-polizia-ordinamento-civile/assegno_funzionale_conditions_and_special_ranks · seniority · impact yes · resolved"
    Functional seniority allowance at 17, 27 and 32 years (D.P.R. 51/2009 art. 8): the annual measure / 12, also paid in the thirteenth. Every rank holds the row of its ruolo; commissioners only with the promoted_from_lower_rank role (art. 8 c. 3); the 'coordinatore' increment of D.P.R. 57/2022 art. 5 from four years after the denomination (level_started_on).

    **Applies when:** `seniority` applies.

    **Remediation:** Resolved (review of 2026-12-07). Maintainer decision of 2026-12-07 (general criterion: rare cases through the closest existing input): the service that counts is the service without demerit (D.P.R. 51/2009 art. 8 c. 4) less the years D.P.R. 254/1999 art. 5 c. 3 excludes (a sanction above the deplorazione, a judgement below buono in the two years before the threshold); the caller states it as the recognised seniority (Employment.seniority). The intermediate ranks take the row of their ruolo (worker-favourable reading); the commissioner origin is the promoted_from_lower_rank role.

!!! note "forze-polizia-ordinamento-civile/ctps_rates_proxy · inps_employer · impact unknown · resolved"
    aliquote INPS/CTPS — dipendente 8,80%, datore 24,20% — proxy dal file 2026-pubblica-amministrazione.json già presente; verificare circolare INPS annuale per valori esatti (regime CTPS ex-INPDAP, identico a PA ordinaria).

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved (review of 2026-10-30): the CTPS rates of the bundle (employer 24.20%, employee 8.80%) are read from the INPS page 'I contributi dei dipendenti pubblici' (contribution/2026/pubblica-amministrazione.json, inps.provenance, verified, checked on 2026-10-09 and 2026-10-17), as for funzioni-centrali-aran/ctps_rates_proxy.

!!! note "forze-polizia-ordinamento-civile/renewal_2025_2027_pending_dpr · base_salary · impact yes · resolved"
    Triennio 2025-2027: D.P.R. 13 ottobre 2026 n. 226 (GU 4 dicembre 2026, SO 44/L) fixes the punto parametrale at EUR 200.90 from 2025-01-01, 205.40 from 2026-01-01 and 207.51 from 2027-01-01 (art. 2) and the hourly overtime measures (art. 6). The stipend values include the indennità di vacanza contrattuale already paid (art. 2 c. 5); the arrears are the difference from earlier payslips, a fact of the payroll.

    **Applies when:** `base_salary` applies; from 2025-01-01.

    **Remediation:** Resolved (review of 2026-12-07): the 2025, 2026 and 2027 stipend periods of every level are read from the D.P.R. 226/2026 art. 2 tables (sha256 30b0b583...), each annual value checked against parametro x punto.

### Without monetary impact

!!! note ""
    cnel_code = 'N/A' — il CNEL non assegna codici agli accordi DPR-based (questo comparto è escluso dalla contrattazione collettiva ordinaria ex D.Lgs. 195/1995 e resta in regime di diritto pubblico). Il CNEL medesimo non include questo comparto nel proprio archivio contratti.

!!! note ""
    valori mensili arrotondati col metodo a due passi (annual = round(param × punto, 2); monthly = round(annual / 12, 2)) per allineamento con le tavole dell'ipotesi di accordo 18/12/2024. Differenza massima da calcolo diretto: 1 centesimo.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| DPR 24 marzo 2025 n. 53, GU n. 91 del 18/04/2025 SO n. 12. Recepimento accordi sindacali triennio 2022-2024 per personale Forze di polizia ad ordinamento civile e militare. In vigore dal 03/05/2025. Testo normativo di riferimento; tavole retributive Art. 6 non direttamente estratte da questo atto — verificare allegati DPR per conferma. I valori sono stati estratti dall'ipotesi di accordo 18/12/2024 (seconda fonte). | altro | 2025-03-24 | [↗](https://www.normattiva.it/atto/caricaDettaglioAtto?atto.dataPubblicazioneGazzetta=2025-04-18&atto.codiceRedazionale=25G00046&atto.articolo.numero=0&atto.articolo.sottoArticolo=1&atto.articolo.sottoArticolo1=0&qId=1ede7c71-4666-4c74-b496-2391fce88e7f) |
| Ipotesi di accordo sindacale Forze di Polizia ad ordinamento civile triennio 2022/2024 sottoscritta il 18/12/2024 (fonte Autonomi di Polizia). Tavole retributive Art. 6 usate per estrazione dei parametri e valori mensili. | altro | 2024-12-18 | [↗](https://nazionale.autonomidipolizia.it/wp-content/uploads/2024/12/ipotesi-accordo-18-12-2024.pdf) |
| D.P.R. 13 ottobre 2026 n. 226, GU n. 283 del 4 dicembre 2026, supplemento ordinario 44/L (recepimento accordi sindacali triennio 2025-2027) | legge | 2026-12-04 | [↗](https://www.gazzettaufficiale.it/eli/gu/2026/12/04/283/so/44/sg/pdf) |

??? note "Coverage notes"
    Primo accordo DPR-based nel repository. Il Comparto Sicurezza-Difesa è disciplinato dal D.Lgs. 195/1995 — non da ARAN né da CCNL. Gli accordi sindacali sono recepiti con DPR (non con CCNL). DPR 53/2025 copre Polizia di Stato (97.931 effettivi, fonte poliziadistato.it 2024) e Corpo di Polizia Penitenziaria (~31.000 effettivi, fonte Rapporto Antigone 2025 / DAP): totale ~129.000 dipendenti.
    
    Perimetro DPR 53/2025 — Art. 1: personale non dirigente delle Forze di polizia ad ordinamento civile (Polizia di Stato) e militare (Polizia Penitenziaria). Forze Armate (Esercito, Marina, Aeronautica), Carabinieri e Guardia di Finanza non rientrano.
    
    Modello parametrico. Stipendio mensile = param × punto_parametrale_annuo / 12. Punto parametrale: T1 183,6993 €/anno (1/4/2022), T2 184,0659 €/anno (1/7/2022–31/12/2023), T3 195,50 €/anno (1/1/2024–). Fonte: Art. 6 DPR 53/2025 e ipotesi di accordo 18/12/2024.
    
    Confirmed consolidated base salary: IIS was incorporated from 1 January 2005 (D.Lgs. 193/2003). The functional seniority allowance is separate from the consolidated base salary and is recorded in fixed_allowances for the sourced standard ranks.
    
    `order` assegnato per parametro crescente, non per gerarchia di carriera. Tre inversioni strutturali: Vice Sovrintendente (116,75) > Assistente Capo (116,50); Vice Ispettore (124,75) > Sovrintendente Capo (124,25); Vice Commissario (136,75) < Sostituto Commissario (143,50). Tre parità: SOVRINTENDENTE/ASSISTENTE_CAPO_COORD (121,50), ISPETTORE/SOV_CAPO_COORD (131,00), COMMISSARIO/SOST_COMM_COORD (148,00).
    
    divisore orario 156 (36h/settimana) — DPR 18 giugno 2002 n. 164 (orario di lavoro Polizia di Stato), 36h × 52 / 12 = 156. Stessa derivazione degli altri contratti PA.
    
    Tredicesima mensilità prevista — additional_months = 13.
    
    Apprendistato assente — il reclutamento avviene per concorso pubblico (D.Lgs. 195/1995 art. 6). apprenticeship: [].
    
    validity.valid_from = 2022-01-01 (inizio periodo normativo ex Art. 1 DPR 53/2025). Gli effetti retributivi iniziano il 2022-04-01 (prima tranche stipendiale), che coincide con la data valid_from del primo periodo base_salary.
    
    Firmatari Polizia di Stato: SIULP, SAP, SIAP, FSP Polizia di Stato (ES-LS-CONSAP-M.P.), Federazione COISP-MOSAP, SILP CGIL. Firmatari Polizia Penitenziaria: SAPPE, SINAPPE, OSAPP, UILPA PP, USPP, CISL FNS. Fonte: testo DPR 53/2025.
    
    ASSICURAZIONE SOCIALE VITA. The employers of this CCNL are Amministrazioni dello Stato (the State schools; the forze di polizia), which INPS circ. 104/2014 leaves out of the Assicurazione Sociale Vita (ex ENPDEP): meta.public_life_insurance is false.
    
    Sickness (aspettativa per infermità, D.P.R. 395/1995 art. 16 and D.P.R. 3/1957 artt. 68 and 70): the 30 months of aspettativa for health and family reasons in a quinquennio (art. 70 c. 3) and the service-related wounds left out of the maximum (art. 16 cc. 2-3) are not applied by the engine: it does not stop at the 30 months, and it counts the service-wound days in the 18 months unless the caller leaves them out of the episodes. Maintainer decision of 2026-12-07 (general criterion: rare cases through the closest existing input): the cap binds only after two separate 18-month chains or with family aspettativa, which the administration records by provvedimento; the caller states the episodes the administration counts.
    

## Raw data

The contract file this page is generated from: [`agreement/forze-polizia-ordinamento-civile.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/forze-polizia-ordinamento-civile.json).

## Usage example

```python
--8<-- "docs/examples/agreement/forze-polizia-ordinamento-civile/example.py"
```
