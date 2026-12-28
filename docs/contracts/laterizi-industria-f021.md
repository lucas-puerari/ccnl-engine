# CCNL Laterizi e Manufatti Cementizi - Industria

| | |
|---|---|
| **CNEL code** | `F021` |
| **Sector** | industria |
| **Family** | `materiali-estrattive` |
| **Tax sector** | `industria` |
| **Last renewal** | 2022-05-31 |
| **Workers** | 16,535 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 27 of 116 |

[← Contracts index](index.md)

??? note "Signatories"
    - Confindustria Ceramica Raggruppamento Laterizi
    - Assobeton
    - FENEAL-UIL
    - FILCA-CISL
    - FILLEA-CGIL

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

0 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 62 verified / 62 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2022-05-31 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-07-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 26 - Tredicesima mensilità (p. 42): "Nel caso di inizio o di cessazione del rapporto di lavoro nel corso dell'anno, saranno corrisposti tanti dodicesimi della 13ª mensilità per quanti sono i mesi di servizio prestato presso l'azienda. La frazione di mese superiore ai 15 giorni sarà considerata agli effetti della 13ª mensilità come un mese intero.". Match: more_than 15.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 19 values found verbatim on the cited pages and marked verified; 66 left as they were (derived or not on a text page).

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 32 values read identically by both readings and equal to the file.

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - level_e_first_period_one_below: Art. 9 expressly specifies F pay for E-destination apprentices in the first 6 months and E pay in the next 6 months; the general two-level rule is expressly qualified for E. The existing professionalizzante_12 track uses levels_below=1 then 0, and level_below selects F (order 1)

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Whether and how apprentices accrue seniority increments.

    - Art. 9 - Apprendistato (PDF p. 25): il periodo di apprendistato, per il lavoratore confermato a tempo indeterminato, verrà computato nell’anzianità di servizio, oltre che ai fini previsti dalla legge, ai fini di tutti gli istituti disciplinati dal contratto collettivo nazionale di lavoro.
    - The apprentice_seniority limitation is replaced by the rule the text gives.

??? note "Review 2026-11-29: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[1:night], bands[2:night_early], bands[4:holiday], bands[5:holiday], bands[6:rest_day], bands[7:rest_day], bands[8:sunday], bands[9:sunday], bands[10:night_holiday], bands[11:night_holiday], bands[12:night_shift], bands[13:night_shift], bands[14:day_shift], bands[15:day_shift].
    - Left out: bands[0:night]: more night bands the engine cannot tell apart; bands[3:night]: more night bands the engine cannot tell apart; travel: kind share applied by hand.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Pension fund ARCO and health fund ALTEA, art. 55 (2020) and its renewal of 31 October 2025.

    - The bundle had no ARCO and no ALTEA. Art. 55 sets ARCO at 1.80% employer and 1.50% worker, 1.90% employer from July 2026 and 2% from January 2028; ALTEA 3 euro worker and 6 employer, 7 from January 2025 and 12 from January 2026.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Annual leave, arts. 81 and 88.

    - The bundle gave 20 days to every worker; art. 88 gives the impiegati 21 days beyond 10 years and 25 beyond 16.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Sickness pay and comporto, arts. 77 and 93.

    - The bundle paid 180 days in full per episode with no half-pay band; arts. 77 and 93 pay 6 months in full and 6 at half, the episodes summed over 30 months, the operai on the net pay.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The overtime premiums of arts. 67 (operai) and 87 (impiegati and quadri) of the CCNL of 12 February 2020, unchanged by the renewals of 2022 and 2025.

    - The bundle paid every overtime hour 30% weekday, 50% night, 60% holiday and 80% night holiday for all categories, on an unverified derived source; the text pays 27% up to 48 weekly hours and 30% beyond, with night, holiday and night-holiday rates that differ between operai (37/50, 47/50, 57/60) and impiegati (47/50, 52/55, 72/75).

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Art. 88 of the signed CCNL of 12 February 2020 (p. 79), the ferie of the impiegati by seniority.

    - The bundle gave every worker 20 days; art. 88 gives the impiegati one more day after 10 years and five weeks after 16.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Art. 35 ter of the renewal of 31 May 2022 (p. 10), the maternity top-up.

    - The bundle had no maternity top-up: INPS 80% alone. The 2022 renewal tops it up to 100% of the ordinary pay.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Art. 33 of the renewal of 31 October 2025 (p. 10), the sick pay of the serious illnesses.

    - The bundle paid a serious illness like any other (6 + 6 months); the 2025 renewal gives 8 months at 100% and 6 at 50%.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The minimi of the 2025 renewal (ipotesi, p. 9), every level from October 2025 to July 2028.

    - AS and ASQ were one cent above the sum of the increases from July 2026 (2491.60, 2580.57, 2588.66): corrected to 2491.59, 2580.56, 2588.65. The other levels match. The tranches cited the 2022 text: now the 2025 table of increases.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Arts. 23 and 68 of the CCNL of 12 February 2020 (PDF pp. 40 and 70-71), the pay and the hourly quota of the discontinuous workers.

    - The bundle paid a discontinuous worker the 40-hour pay and divided it by 174. Art. 68 adds an hourly quota for each weekly hour beyond 40, art. 23 divides by 217.5 at 50 hours: the minimo and contingenza are now times hours/40 and the divisor 4.35 x hours, the hourly quota unchanged.
    - Not modelled: the 27% and 30% for the hours beyond 50 and 60 (they need a discontinuous role on the overtime bands) and the 5% of the workers 'collegate col ciclo produttivo' between 40 and 50 hours.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Art. 68 of the CCNL of 12 February 2020 (PDF pp. 70-71): the overtime of the discontinuous operai beyond 50 and 60 weekly hours.

    - The discontinuous operai were paid the 30% of art. 67 from the 49th weekly hour; art. 68 pays 27% to the 60th and 30% beyond.
    - The 5% for the hours from the 41st to the 50th of the workers linked to the production cycle is not modelled: it needs to know which discontinuous workers are so linked.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Art. 68 of the CCNL of 12 February 2020 (PDF p. 71), the 5% of the discontinuous workers tied to the production cycle.

    - The bundle paid the discontinuous long week without the 5% of minimo and contingenza on the hours from 41 to 50 that art. 68 adds for the 'mansioni collegate col ciclo produttivo': now an allowance to the role ciclo_produttivo.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Arco enrolment fee: the fund's scheda 'I costi' in force from 2 November 2026 (p. 1) and its manual for the employers 02/2026 (pp. 4, 11, 21), against art. 55 of the CCNL (pp. 66-67).

    - The enrolment fee of Arco, 10.33 EUR withheld from the worker who pays the ordinary contribution, was not modelled; the employer owes no share.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Arts. 83 and 96 of the CCNL of 12 February 2020 (PDF pp. 76, 81-82) with arts. 6, 7, 9 and 54 (pp. 16-17, 25, 64-65); art. 83 as printed again by the renewal of 31 May 2022 (PDF p. 11, page image); the renewal of 2025, which does not touch either article.

    - The bundle levels B, C, D and E hold impiegati (first declaratoria) and operai (second): the bands of those levels name the category.
    - The renewal of 2022 strikes out the halving of the resignation notice of the operai; the text of 2020 alone would give 3, 4 and 5 days.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Arts. 5 (PDF p. 16), 7 (p. 17) and 9 (pp. 24-25) of the CCNL of 12 February 2020, read on the images of the pages.

    - The apprentice for quadro counted ASQ as a level above AS: the second period paid the whole minimum of the destination.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** How long the maternity top-up lasts: Art. 35 ter - Maternità Obbligatoria, PDF p. 10 (page image).

    - The file counted 150 days of leave, which the clause does not say: The clause sets no length: its title, "Maternità Obbligatoria", is the only words that say which leave it is for, and the part above the sentence is an "Omissis". The whole compulsory leave is our reading. The text of 12 February 2020 (PDF pp. 54-55) has no top-up.
    - The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The table of February 2025 precedes this agreement and is part of the minimo before the renewal.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `ASQ` | Quadri AS — Impiegati inquadrati al livello AS con responsabilita di coordinamento e gestione di settori fondamentali | € 2,588.65 | 2028-07-01 |
| `AS` | AS — Impiegati con funzioni direttive e discrezionalita di poteri | € 2,588.65 | 2028-07-01 |
| `A` | A — Impiegati con funzioni autonome di guida e coordinamento | € 2,176.82 | 2028-07-01 |
| `B` | B — Impiegati e Operai con mansioni di concetto o manutenzione impianti con coordinamento | € 1,776.77 | 2028-07-01 |
| `CS` | CS — Operai specializzati con interventi elettrici/elettronici o coordinamento squadra | € 1,681.04 | 2028-07-01 |
| `C` | C — Impiegati e Operai con autonomia esecutiva e conoscenze professionali specifiche | € 1,599.23 | 2028-07-01 |
| `D` | D — Impiegati con mansioni d'ordine e Operai con capacita tecnico-pratiche | € 1,485.67 | 2028-07-01 |
| `E` | E — Impiegati con mansioni esecutive generiche e Operai con capacita pratica di mestiere | € 1,377.67 | 2028-07-01 |
| `F` | F — Operai con semplici conoscenze conseguibili con breve pratica (incl. superminimo 4.13 EUR) | € 1,178.55 | 2028-07-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `ASQ` | € 14.72 |
| `AS` | € 14.72 |
| `A` | € 11.71 |
| `B` | € 9.60 |
| `CS` | € 8.70 |
| `C` | € 8.32 |
| `D` | € 7.87 |
| `E` | € 7.23 |
| `F` | € 6.79 |

## Apprenticeship

**professionalizzante_36_quadri** (type: `under_classification`)

Destination levels: `ASQ`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | not applicable | 3 |
| 12 | 24 | not applicable | 2 |
| 24 | end of track | not applicable | 0 |

**professionalizzante_36** (type: `under_classification`)

Destination levels: `AS`, `A`, `B`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | not applicable | 2 |
| 12 | 24 | not applicable | 1 |
| 24 | end of track | not applicable | 0 |

**professionalizzante_30** (type: `under_classification`)

Destination levels: `CS`, `C`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 2 |
| 10 | 20 | not applicable | 1 |
| 20 | end of track | not applicable | 0 |

**professionalizzante_24** (type: `under_classification`)

Destination levels: `D`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 8 | not applicable | 2 |
| 8 | 16 | not applicable | 1 |
| 16 | end of track | not applicable | 0 |

**professionalizzante_12** (type: `under_classification`)

Destination levels: `E`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | not applicable | 1 |
| 6 | end of track | not applicable | 0 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.filcacisl.it/sindacato/wp-content/uploads/2022/06/Ccnl-laterizi-manufatti-industria-31-5-2022.pdf | altro | 2022-05-31 | [↗](https://www.filcacisl.it/sindacato/wp-content/uploads/2022/06/Ccnl-laterizi-manufatti-industria-31-5-2022.pdf) |
| https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/LATERIZI/Ipotesi_di_Accordo_Rinnovo_CCNL_Laterizi_e_manufatti_31.10.2025.pdf | altro | 2025-10-31 | [↗](https://www.filleacgil.net/images/ORGANIZZAZIONE/CONTRATTI_E_TABELLE/LATERIZI/Ipotesi_di_Accordo_Rinnovo_CCNL_Laterizi_e_manufatti_31.10.2025.pdf) |
| https://www.filcacisl.it/sindacato/wp-content/uploads/2025/02/Tabella-retributiva-CCNL-Laterizi-INDUSTRIA-DA-FEBBRAIO-2025.pdf | tabella_retributiva | 2022-05-31 | [↗](https://www.filcacisl.it/sindacato/wp-content/uploads/2025/02/Tabella-retributiva-CCNL-Laterizi-INDUSTRIA-DA-FEBBRAIO-2025.pdf) |
| https://lawinsider.com/it/contracts/euRWxUzbye9 | altro | 2020-02-12 | [↗](https://lawinsider.com/it/contracts/euRWxUzbye9) |
| https://www.thaler.it/assets/files/Transparenzdekret/Laterizi_-_Aziende_industriali.pdf | tabella_retributiva | — | [↗](https://www.thaler.it/assets/files/Transparenzdekret/Laterizi_-_Aziende_industriali.pdf) |

??? note "Coverage notes"
    SALARY MODEL: split. base_salary = paga tabellare (TEM), varying by level and tranche. fixed_allowances per level: CONTINGENZA (frozen since 1993 Protocol) + EDR (10.33 EUR, all levels). Level AS also carries Indennita di funzione quadri (51.65 EUR) — applied to ASQ level only. Source: FILCA-CISL tabella retributiva (2022 and 2025 renewals); thaler.it parametri contrattuali.
    
    SALARY TABLE: 2022 contract (decorrenza 01/04/2022, signed 31/05/2022): 3 tranches at 01/07/2022, 01/10/2023, 01/02/2025. 2025 contract (decorrenza 01/10/2025, signed 31/10/2025): 4 tranches at 01/10/2025, 01/07/2026, 01/07/2027, 01/07/2028. Sources: FILCA-CISL salary tables (primary).
    
    HOURLY DIVISOR: 174. Source: thaler.it parametri contrattuali ('Divisori Giornaliero: 174'). Consistent with 40h/week standard (40 x 52 / 12 = 173.33 rounded to 174) and confirmed by filleacgil.it lapidei CCNL text referencing the same divisor.
    
    APPRENTICESHIP: under_classification, Art. 9 Apprendistato professionalizzante from 12/02/2020 CCNL organic text (lawinsider.com/it/contracts/euRWxUzbye9). Checked 2022 renewal (modified articles: 13, 14, 21, 31, 33, 35bis, 35ter, 52 — Art. 9 absent) and 2025 renewal (modified articles: 3, 4, 9bis, 13, 21, 32, 33, 35bis, 35ter, 53, 55, 66 — Art. 9 absent). Art. 9 unchanged in both renewals; 2020 text governs. The levels below are counted on the 8 levels of art. 5 (PDF p. 16): CS is one of them, ASQ is AS with the allowance of the quadri and is not.
    
    ASQ SENIORITY: the art. 22 table (CCNL 12/02/2020, PDF pp. 38-39, https://www.filleacgil.net/images/MORELLO/CCNL12.2.2020laterizi-manufatti-industria.pdf, sha256 d26fb2b0ebd79c0562f7e786d77cc25d97b894369b0a34841163a46acd6e1e0b) lists AS, A, B, CS, C, D, E, F and no quadro row; art. 7 (PDF p. 17) gives the quadro 'le caratteristiche della declaratoria di cui alla categoria AS' and 'Salvo quanto di seguito specificatamente previsto, ai quadri si applicano le norme contrattuali e di leggi relative agli impiegati con funzioni direttive': the ASQ takes the AS scatto, 14.72 EUR a biennio, up to five. Read on 2026-11-29.
    
    LEVEL F SUPERMINIMO: FILCA-CISL table note: 'Nel livello F e compreso l'importo di euro 4,13 a titolo di superminimo.' The 4.13 EUR is already embedded in the base_salary values for level F across all tranches. No separate fixed_allowance added.
    
    ASQ LEVEL: distinct classification from AS. Quadri (ASQ) hold the same paga tabellare as AS but additionally receive the Indennita di funzione quadri (51.65 EUR/month). Source: thaler.it 'Livelli e Qualifiche' table and 'Indennita funzione quadri: 51.65 euro mensili lordi'. FILCA-CISL salary table groups AS+quadri in a single row labelled 'A S' with Supermin.individ.=51.65; lavoro-economia.it c=131 shows separate ASQ and AS totals.
    
    ARCO FUND: employer complementary pension contribution from 01/07/2026 = 1.90%, from 01/01/2028 = 2.00% (2025 renewal Art. 55). The ARCO base is: paga tabellare + contingenza + EDR + indennita funzione quadri (where applicable). Not modelled: parameters.employer_funds holds no ARCO fund, so a PensionFundEnrolment in ARCO is rejected; the schema holds CCNL pension funds on enrolment (employer_funds), as other CCNLs do (review of 2026-10-30)
    
    APPRENTICE SENIORITY (art. 9, PDF p. 25): during the apprenticeship the pay is the minimum of the level of each period (minimo, ex contingenza, EDR), without increments (apprentice_amount 0); for a worker kept on, the whole apprenticeship counts in the seniority for every institute (apprenticeship_credit_share 1).
    
    TAX SECTOR: industria. Brick and tile makers are classified in the industria, class 11 'Lavorazione dei minerali non metalliferi' (category 08 'Produzione di materiali da costruzione in laterizio'; ATECO 23.32.00 'Fabbricazione di mattoni, tegole ed altri prodotti per l'edilizia in terracotta' takes CSC 11108), and concrete products in category 11, not in the class 13 of the edilizia: INPS, Manuale di classificazione dei datori di lavoro ai fini previdenziali e assistenziali, maggio 2021 (https://www.inps.it/content/dam/inps-site/pdf/allegati/3212KEY-manuale_di_classificazione_dei_datori_di_lavoro_maggio_2021.pdf, sha256 ad8704fbb47ccf22b7f3728a2537351294a12b2aa031a7bb2cce88121d884678), pp. 29 and 96. Their CIGO is the 1.70% / 2.00% of the industrial firms (D.Lgs. 148/2015 art. 13 c. 1 (Normattiva, text in force on 2026-10-14, https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-09-14;148~art13!vig=2026-10-14, snapshot sha256 3f7019a244e01d36ac8e7c9e25bcf058c777c8ed758418ba261d83867672c46a), lett. a-b), not the 4.70% of the 'operai delle imprese dell'industria e artigianato edile' (lett. c) the edilizia table carries.
    
    TERMINATION NOTICE: operai (art. 83, as amended on 31 May 2022) 6, 8, 10 working days up to 5, 10, over 10 years, the same for resignation, from any day; impiegati and quadri (art. 96) AS and A 2, 3, 4 months, B and C 1.5, 2, 2.5, D and E 1, 1.5, 2, from the next 1st or 16th. Levels B, C, D and E hold operai and impiegati: Employment.category selects the ladder. The notice may not overlap the ferie (arts. 82, 96), which the engine does not move. A worker who resigns past the comporto owes no notice (art. 33): the withholding is asked by the caller.
    

## Raw data

The contract file this page is generated from: [`agreement/laterizi-industria-f021.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/laterizi-industria-f021.json).

## Usage example

```python
--8<-- "docs/examples/agreement/laterizi-industria-f021/example.py"
```
