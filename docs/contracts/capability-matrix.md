<!-- auto-generated; run: uv run python scripts/documentation/capability_matrix/generate.py -->

<!-- generated: 2026-12-29 -->

# Capability Matrix

What the engine computes for fiscal year 2027, and how far the bundled
data behind it is backed by sources. Generated from the capability registry
(`knowledge/capability/registry/2027.json`), the provenance records of the
payable rules, the `missing` notes and the model limitations of the 137
bundled CCNLs. The
runtime capability report of every run, the [CCNL Coverage
index](index.md) and this page all derive from the same registry.

→ [Provenance statuses](../trust/what-is-verified.md) ·
[Assurance of a result](../trust/index.md)

## Capabilities

To check a feature, find its row below. To check a specific contract, open
its page from [CCNL coverage](register/index.md#tabella). A capability's presence
does not make an individual result payable; check `result.blockers`.

Each capability has a **scope** on these pages: `core` (computed or decided
on every run: the path the contracts index rates), `scenario` (an event, a
termination, or a decided capability the engine covers only in part) or
`outside_input`. Each also declares:

- **Implementation:** `native` (bundled rules and request facts),
  `caller_supplied` (a caller rate or amount stands in for a rule),
  `partial` (only the listed variants) or `unsupported`.
- **Applies when:** `always`; `decided` by its decision owner; `event`
  (the request declares an event of the capability); `termination_run`
  (the run closes the employment); `outside_input` (the request has no
  field for the fact that makes it apply: a case with that fact is outside
  the engine input).
- **Handler:** the code that decides and traces it (`pipeline`, `event`,
  `decision`); an unsupported capability has none.
- **Facts:** the request facts it reads; for an `outside_input` capability,
  the fact the request lacks.

A run reports every capability as `applicable`, `not_applicable` or
`outside_input`. Only an applicable capability can leave a gap: an
unsupported one blocks payment, a partial one that executed makes the
coverage partial and blocks payment too.

| Label | Meaning |
|---|---|
| verified | Implemented; a named person checked every bundled rule it reads |
| caller-supplied | Computed from caller rates or amounts that stand in for a rule |
| implemented | Computed; the bundled rules it reads, if any, cite a source |
| simplified | Partial, or reads an `assumed` or `missing` rule |
| unavailable | Not computed by the engine |

Rules counts the payable rules of the bundle each capability reads, by
provenance status: verified / derived / assumed / missing. "none bundled"
means the capability reads no bundled table: it computes from engine
formulas or caller-declared amounts.

| Scope | native | caller_supplied | partial | unsupported |
|---|---:|---:|---:|---:|
| core | 33 | 0 | 0 | 0 |
| scenario | 28 | 11 | 0 | 0 |
| outside_input | 0 | 0 | 0 | 0 |

| Capability | Description | Scope | Layer | Implementation | Applies when | Handler | Facts | Variants | Label | Rules (v / d / a / m) |
|---|---|---|---|---|---|---|---|---|---|---|
| `base_salary` | Paga base contrattuale | core | gross | native | always | pipeline | — | — | implemented | 7653 / 2147 / 0 / 0 |
| `seniority` | Scatti di anzianità | core | gross | native | decided | decision | `employment.seniority` | — | implemented | 64 / 73 / 0 / 0 |
| `worker_category` | Categoria lavoratore (dichiarata o fissata dal livello) | core | gross | native | decided | decision | `employment.category` | — | implemented | none bundled |
| `inps_employee` | Contributi INPS a carico dipendente | core | net | native | always | pipeline | — | — | simplified | 57 / 29 / 61 / 0 |
| `inps_employer` | Contributi INPS a carico azienda | core | net | native | always | pipeline | — | — | simplified | 67 / 29 / 71 / 0 |
| `inail` | Premio INAIL a carico azienda (imponibile del mese per il tasso applicato alla posizione, per mille) | core | net | native | decided | decision | `employer.inail_rate` | — | implemented | none bundled |
| `contribution_exemption` | Esonero contributivo del datore (DL 60/2024 artt. 22-24, L. 199/2025 cc. 210-213; L. 381/1991 art. 4 c. 3) | core | net | native | decided | decision | `employment.contribution_exemption`, `employment.mothers_exemption`, `employment.type_b_disadvantaged`, `employment.type_b_detainee` | young, women, zes, mothers, worker_mothers | implemented | none bundled |
| `fiscal_adjustment` | Conguaglio da assistenza fiscale (730-4): rimborsi, saldi e acconti in busta con rate, interessi e incapienza (DM 164/1999 art. 19) | core | net | native | decided | decision | `employment.tax_returns` | — | implemented | none bundled |
| `maternity_leave` | Congedo di maternità: indennità INPS anticipata e integrazione CCNL | scenario | work_rules | native | event | event | — | inps_indemnity, ccnl_top_up | verified | 1 / 0 / 0 / 0 |
| `paternity_leave` | Congedo di paternità obbligatorio: indennità INPS al 100% anticipata dal datore | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | 0 / 1 / 0 / 0 |
| `gender_violence_leave` | Congedo delle donne vittime di violenza di genere (art. 24 D.Lgs. 80/2015): indennità INPS al 100% anticipata dal datore, giornaliera o oraria, e giorni aggiunti dal CCNL a carico del datore | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | 0 / 1 / 0 / 0 |
| `military_recall` | Richiamo alle armi (L. 653/1940; CCNL): giorni trattenuti e tenuti nella base del TFR, ferie e mensilità aggiuntive sospese, indennità INPS anticipata dal datore alle categorie che l'INPS non paga direttamente | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | 0 / 1 / 0 / 0 |
| `weather_stop` | Sosta per cause meteorologiche in cantiere: integrazione salariale ordinaria anticipata dal datore (D.Lgs. 148/2015) e differenza a carico dell'impresa per le ore di permanenza in cantiere (CCNL edilizia artt. 8-9) | scenario | work_rules | native | event | event | — | inps_indemnity, ccnl_top_up | implemented | 0 / 2 / 0 / 0 |
| `parental_leave` | Congedo parentale: indennità INPS al 30% o all'80% anticipata dal datore | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | 0 / 1 / 0 / 0 |
| `disability_permits` | Permessi L. 104/1992: indennità INPS pari all'intera retribuzione dei giorni, anticipata dal datore | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | 0 / 1 / 0 / 0 |
| `nursing_rests` | Riposi giornalieri D.Lgs. 151/2001 artt. 39-41: indennità INPS pari all'intera retribuzione delle ore, anticipata dal datore | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | none bundled |
| `board_lodging` | Indennità sostitutiva di vitto e alloggio del lavoratore domestico convivente per i giorni in cui non ne usufruisce (CCNL lavoro domestico artt. 17, 18, 24, 27, 29, 36): valore mensile in natura / 30 x giorni | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `meal_indennity` | Indennità sostitutiva del pasto del lavoratore domestico con orario di almeno 6 ore e presenza continuativa, per i giorni in cui il pasto non è erogato (CCNL lavoro domestico art. 14 c. 8, Tabella F): valore convenzionale x giorni | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `hardship_allowance` | Indennità per lavori speciali disagiati degli operai edili (CCNL edilizia industria art. 20): ore dichiarate x elementi orari dell'art. 24 punto 3 x la percentuale maggiore delle condizioni concomitanti, più pioggia o neve | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `paid_training` | Ore di formazione fuori dal turno retribuite e non computate nell'orario di lavoro (apprendistato Turismo e Pubblici esercizi) | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `presence_work` | Prestazioni diverse dalla presenza richieste in una notte di presenza (lavoro domestico, art. 11 c. 2) | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `polling_duty` | Giorni festivi o non lavorativi al seggio elettorale (art. 119 D.P.R. 361/1957, art. 1 L. 69/1992): una quota giornaliera ciascuno in aggiunta alla retribuzione mensile, o riposo compensativo | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `absent_teammate` | Sostituzione di un assente nella squadra: la retribuzione del giorno dell'assente divisa tra chi ne ha fatto il lavoro, nei sotto-settori dove il CCNL lo prevede (work_rules.crew_cover) | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `piecework` | Lavoro a cottimo: l'utile delle ore a cottimo in aggiunta alla retribuzione mensile, integrato fino al minimo del CCNL (work_rules.piecework) | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `termination_notice` | Preavviso: indennità sostitutiva del preavviso non lavorato (art. 2118 c.c.), dovuta dal datore, sulla tabella CCNL; tassazione separata con l'aliquota del TFR (art. 19 c. 2 TUIR) | scenario | work_rules | native | event | event | — | notice_indemnity | implemented | none bundled |
| `extraordinary_leave` | Congedo straordinario art. 42 c. 5 D.Lgs. 151/2001: indennità INPS sull'ultima retribuzione entro il massimale annuo, anticipata dal datore | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | 0 / 1 / 0 / 0 |
| `workplace_injury` | Infortunio sul lavoro: giorno dell'evento, carenza, indennità INAIL e integrazione CCNL | scenario | work_rules | native | event | event | — | injury_day_and_carenza, inail_indemnity, ccnl_top_up | verified | 1 / 0 / 0 / 0 |
| `termination_residual_leave` | Indennità sostitutiva di ferie e permessi residui alla cessazione, sulla base del CCNL | scenario | gross | native | termination_run | decision | `employment.employment_period`, `opening_balances.leave_balances` | — | implemented | 49 / 6 / 0 / 0 |
| `naspi_dismissal` | Contributo NASpI per le interruzioni dei rapporti a tempo indeterminato e di apprendistato (L. 92/2012 art. 2 cc. 31-32): 41% del massimale mensile NASpI per ogni dodici mesi di anzianità negli ultimi tre anni | scenario | net | native | termination_run | decision | `employment.employment_period` | — | verified | 2 / 0 / 0 / 0 |
| `termination_tfr` | Liquidazione TFR a tassazione separata (artt. 17 e 19 TUIR): fondo, quote dell'anno e aliquota media calcolati, importo e aliquota del chiamante come override; anticipazioni pagate in corso di rapporto da un datore che non è sostituto d'imposta, tolte dal fondo e dalla liquidazione dell'anno | scenario | net | native | event | event | — | — | implemented | 2 / 1 / 0 / 0 |
| `contract_renewal_arrears` | Arretrati rinnovo contratto: tassazione separata se di anni precedenti (aliquota dal chiamante), ordinaria se dell'anno | scenario | gross | caller_supplied | event | event | — | — | caller-supplied | none bundled |
| `una_tantum` | Una tantum contrattuale (rate per livello del CCNL, in proporzione al servizio) | core | gross | native | decided | decision | — | — | implemented | none bundled |
| `board_price` | Prezzo del vitto e dell'alloggio forniti dal datore e trattenuto sul netto (CCNL Turismo Allegato 1 lett. d, FIPE Allegato C): non valutabile ai fini contrattuali ed assicurativi; vitto e alloggio del convivente (Commercio art. 233) valutati in quota della retribuzione di fatto, trattenuti se a carico del lavoratore, altrimenti nella base del TFR | scenario | net | caller_supplied | event | event | — | — | caller-supplied | none bundled |
| `disciplinary_fine` | Multa disciplinare trattenuta sul netto, entro quattro ore di retribuzione base (art. 7 c. 4 L. 300/1970; Commercio art. 242) o il limite minore del CCNL (Commercio, operatori di vendita, artt. 7 e 22): non riduce l'imponibile IRPEF né la base INPS | scenario | net | native | event | event | — | — | implemented | none bundled |
| `union_dues` | Contributo sindacale su delega: quota della paga base trattenuta dal netto (FIPE art. 53, Turismo art. 47, Sanità privata art. 80, Gas acqua art. 8) | core | net | native | decided | decision | — | — | implemented | none bundled |
| `personal_withholdings` | Pignoramenti presso il datore di lavoro, cessioni del quinto e delegazioni sul netto (art. 545 c.p.c., artt. 5 e 68-70 DPR 180/1950, art. 72-ter DPR 602/1973) | core | net | native | decided | decision | — | — | implemented | none bundled |
| `additional_irpef_base` | Redditi di altri sostituti nel conguaglio (art. 23 c. 4 DPR 600/1973): IRPEF, trattamento integrativo, addizionali e somma esente sul totale, ritenute e crediti dei precedenti sostituti come già trattenuti o erogati | core | net | native | decided | decision | `current_year.prior_employers` | — | implemented | none bundled |
| `territorial_supplement` | Integrazione da contratto territoriale (EmployerProfile.second_level_elements) | scenario | gross | caller_supplied | decided | decision | — | — | caller-supplied | 181 / 0 / 0 / 0 |
| `company_supplement` | Integrazione da contratto aziendale (EmployerProfile.second_level_elements) | scenario | gross | caller_supplied | decided | decision | — | — | caller-supplied | none bundled |
| `tfr` | Trattamento di Fine Rapporto | core | net | native | always | pipeline | `employment.tfr_treasury_fund` | — | simplified | 25 / 0 / 25 / 0 |
| `tfr_revaluation` | Rivalutazione del fondo TFR al 31 dicembre e imposta sostitutiva (art. 2120 c. 4 c.c.) | core | net | native | decided | decision | `employment.tfr_fund` | — | implemented | 1 / 2 / 0 / 0 |
| `irpef` | IRPEF (sostituto d'imposta) | core | net | native | always | pipeline | — | — | simplified | 12 / 0 / 12 / 0 |
| `trattamento_integrativo` | Trattamento integrativo (ex bonus 80€) | core | net | native | decided | decision | — | — | simplified | 10 / 0 / 10 / 0 |
| `ulteriore_detrazione_lavoro` | Ulteriore detrazione lavoro dipendente | core | net | native | decided | decision | — | — | simplified | 10 / 0 / 10 / 0 |
| `somma_esente` | Somma esente L. 207/2024 art. 1 c. 4 | core | net | native | decided | decision | — | — | simplified | 1 / 0 / 1 / 0 |
| `special_supplement` | Trattamento integrativo speciale del turismo e della somministrazione L. 199/2025 art. 1 cc. 18-21: 15% della retribuzione lorda del lavoro notturno e dello straordinario festivo, 1 gennaio - 30 settembre 2026 | core | net | native | decided | decision | — | — | implemented | none bundled |
| `sunday_holiday` | Festività cadente di domenica (L. 260/1949 art. 5 per le festività civili; la clausola del CCNL per le altre): un'ulteriore quota giornaliera della retribuzione | core | gross | native | decided | decision | — | — | implemented | none bundled |
| `withholding_shortfall` | Ritenute non capienti riportate ai cedolini successivi | core | net | native | decided | decision | — | — | implemented | none bundled |
| `shortfall_deferral` | Differimento scritto dell'IRPEF incapiente del conguaglio con interessi 0,50% mensile (art. 23 c. 3 DPR 600/1973) | core | net | native | decided | decision | — | — | implemented | none bundled |
| `foreign_tax_credit` | Credito imposte estere art. 165 TUIR al conguaglio, anche per redditi esteri di anni precedenti (c. 7) | core | net | native | decided | decision | — | — | implemented | none bundled |
| `addizionale_regionale` | Addizionale regionale IRPEF | core | net | native | decided | decision | `facts.regione` | — | simplified | 1 / 0 / 1 / 0 |
| `addizionale_comunale` | Addizionale comunale IRPEF | core | net | native | decided | decision | `facts.comune_belfiore` | — | simplified | 0 / 1 / 1 / 0 |
| `family_deductions` | Detrazioni familiari a carico (Art. 12 TUIR) | core | net | native | decided | decision | `facts.family_composition`, `current_year` | children, other_dependants, sole_parent_first_child, spouse, spouse_increase_bands | simplified | 4 / 0 / 4 / 0 |
| `art15_deductions` | Detrazioni art. 15 TUIR al conguaglio per gli oneri trattenuti o erogati dal datore (art. 23 c. 3 DPR 600/1973): spese sanitarie e premi assicurativi | core | net | native | decided | decision | `current_year.art15_expenses` | — | implemented | none bundled |
| `overtime` | Lavoro straordinario e supplementare | scenario | work_rules | caller_supplied | event | event | — | ccnl_band_multiplier, caller_multiplier | caller-supplied | 1133 / 151 / 0 / 0 |
| `night_work` | Lavoro notturno | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | 381 / 3 / 0 / 0 |
| `holiday_work` | Lavoro festivo | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | 846 / 29 / 0 / 0 |
| `shift_work` | Lavoro a turni | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | 413 / 10 / 0 / 0 |
| `standby` | Reperibilità (importi del CCNL per livello) | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `absence` | Assenze ingiustificate | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | 137 / 0 / 0 / 0 |
| `leave` | Ferie, ROL ed ex festività godute e permessi di studio: retribuiti nella paga del mese; le prime scalano il saldo maturato, i secondi si verificano sul monte ore del CCNL | scenario | work_rules | native | event | event | — | — | implemented | 136 / 15 / 0 / 0 |
| `sickness` | Malattia: episodi su più periodi, carenza, fasce INPS e integrazione CCNL | scenario | work_rules | native | event | event | — | multi_period_episode, inps_bands_and_carenza, ccnl_tiers | implemented | 153 / 138 / 0 / 0 |
| `fringe_benefit` | Fringe benefit (informativo) | scenario | work_rules | native | event | event | — | — | simplified | 0 / 1 / 1 / 0 |
| `travel_allowance` | Indennità di trasferta (importo giornaliero dal chiamante, quota esente art. 51 c. 5 TUIR) | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | none bundled |
| `welfare` | Welfare aziendale (informativo) | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `bonus_pdr` | Premio di risultato PDR (informativo) | core | net | native | decided | decision | — | — | simplified | 0 / 1 / 1 / 0 |
| `rinnovo_substitute_tax` | Imposta sostitutiva aumenti da rinnovo L. 199/2025 art. 1 c. 7 | core | net | native | decided | decision | `prior_year` | — | simplified | 0 / 1 / 1 / 0 |
| `notte_festivi_turni_substitute_tax` | Imposta sostitutiva notturno, festivo e turni L. 199/2025 art. 1 cc. 10-11 | core | net | native | decided | decision | `prior_year` | — | simplified | 0 / 1 / 1 / 0 |
| `bilateral_funds` | Fondi bilaterali (importi dal chiamante) | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | none bundled |
| `contractual_funds` | Fondi sanitari e bilaterali del CCNL, o l'elemento distinto dovuto al lavoratore in loro vece | core | net | native | decided | decision | `employer.contractual_funds` | — | verified | 175 / 0 / 0 / 0 |
| `pension_fund_contribution` | Previdenza complementare CCNL su adesione e contributo contrattuale | core | net | native | decided | decision | `employment.pension_fund` | ccnl_fund_on_enrolment, ccnl_contractual_contribution | simplified | 252 / 120 / 10 / 0 |
| `assistance_contribution` | Contributi di assistenza contrattuale per ora retribuita (Cas.Sa.Colf, lavoro domestico) | core | net | native | decided | decision | `facts.contributable_hours` | — | verified | 3 / 0 / 0 / 0 |

For contract-by-contract rows, see the [contracts index](register/index.md#tabella).
