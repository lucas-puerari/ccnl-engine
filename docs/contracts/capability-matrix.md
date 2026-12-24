<!-- auto-generated; run: uv run python scripts/documentation/capability_matrix/generate.py -->

<!-- generated: 2026-12-24 -->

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
| `base_salary` | Paga base contrattuale | core | gross | native | always | pipeline | — | — | implemented | 6663 / 2221 / 0 / 0 |
| `seniority` | Scatti di anzianità | core | gross | native | decided | decision | `employment.seniority` | — | implemented | 50 / 87 / 0 / 0 |
| `worker_category` | Categoria lavoratore (dichiarata o fissata dal livello) | core | gross | native | decided | decision | `employment.category` | — | implemented | none bundled |
| `inps_employee` | Contributi INPS a carico dipendente | core | net | native | always | pipeline | — | — | simplified | 51 / 24 / 59 / 0 |
| `inps_employer` | Contributi INPS a carico azienda | core | net | native | always | pipeline | — | — | simplified | 61 / 24 / 69 / 0 |
| `inail` | Premio INAIL a carico azienda (imponibile del mese per il tasso applicato alla posizione, per mille) | core | net | native | decided | decision | `employer.inail_rate` | — | implemented | none bundled |
| `contribution_exemption` | Esonero contributivo del datore (DL 60/2024 artt. 22-24, L. 199/2025 cc. 210-213; L. 381/1991 art. 4 c. 3) | core | net | native | decided | decision | `employment.contribution_exemption`, `employment.mothers_exemption`, `employment.type_b_disadvantaged`, `employment.type_b_detainee` | young, women, zes, mothers, worker_mothers | implemented | none bundled |
| `fiscal_adjustment` | Conguaglio da assistenza fiscale (730-4): rimborsi, saldi e acconti in busta con rate, interessi e incapienza (DM 164/1999 art. 19) | core | net | native | decided | decision | `employment.tax_returns` | — | implemented | none bundled |
| `maternity_leave` | Congedo di maternità: indennità INPS anticipata e integrazione CCNL | scenario | work_rules | native | event | event | — | inps_indemnity, ccnl_top_up | verified | 1 / 0 / 0 / 0 |
| `paternity_leave` | Congedo di paternità obbligatorio: indennità INPS al 100% anticipata dal datore | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | 0 / 1 / 0 / 0 |
| `gender_violence_leave` | Congedo delle donne vittime di violenza di genere (art. 24 D.Lgs. 80/2015): indennità INPS al 100% anticipata dal datore, giornaliera o oraria, e giorni aggiunti dal CCNL a carico del datore | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | 0 / 1 / 0 / 0 |
| `military_recall` | Richiamo alle armi (L. 653/1940; CCNL): giorni trattenuti e tenuti nella base del TFR, ferie e mensilità aggiuntive sospese, indennità INPS anticipata dal datore alle categorie che l'INPS non paga direttamente | scenario | work_rules | native | event | event | — | inps_indemnity | implemented | 0 / 1 / 0 / 0 |
| `weather_stop` | Sosta per cause meteorologiche in cantiere: integrazione salariale ordinaria anticipata dal datore (D.Lgs. 148/2015) e differenza a carico dell'impresa per le ore di permanenza in cantiere (CCNL edilizia artt. 8-9) | scenario | work_rules | native | event | event | — | inps_indemnity, ccnl_top_up | implemented | 0 / 1 / 0 / 0 |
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
| `termination_residual_leave` | Indennità sostitutiva di ferie e permessi residui alla cessazione, sulla base del CCNL | scenario | gross | native | termination_run | decision | `employment.employment_period`, `opening_balances.leave_balances` | — | implemented | 27 / 7 / 0 / 0 |
| `naspi_dismissal` | Contributo NASpI per le interruzioni dei rapporti a tempo indeterminato e di apprendistato (L. 92/2012 art. 2 cc. 31-32): 41% del massimale mensile NASpI per ogni dodici mesi di anzianità negli ultimi tre anni | scenario | net | native | termination_run | decision | `employment.employment_period` | — | verified | 2 / 0 / 0 / 0 |
| `termination_tfr` | Liquidazione TFR a tassazione separata (artt. 17 e 19 TUIR): fondo, quote dell'anno e aliquota media calcolati, importo e aliquota del chiamante come override; anticipazioni pagate in corso di rapporto da un datore che non è sostituto d'imposta, tolte dal fondo e dalla liquidazione dell'anno | scenario | net | native | event | event | — | — | implemented | 2 / 1 / 0 / 0 |
| `contract_renewal_arrears` | Arretrati rinnovo contratto: tassazione separata se di anni precedenti (aliquota dal chiamante), ordinaria se dell'anno | scenario | gross | caller_supplied | event | event | — | — | caller-supplied | none bundled |
| `una_tantum` | Una tantum contrattuale (rate per livello del CCNL, in proporzione al servizio) | core | gross | native | decided | decision | — | — | implemented | none bundled |
| `board_price` | Prezzo del vitto e dell'alloggio forniti dal datore e trattenuto sul netto (CCNL Turismo Allegato 1 lett. d, FIPE Allegato C): non valutabile ai fini contrattuali ed assicurativi; vitto e alloggio del convivente (Commercio art. 233) valutati in quota della retribuzione di fatto, trattenuti se a carico del lavoratore, altrimenti nella base del TFR | scenario | net | caller_supplied | event | event | — | — | caller-supplied | none bundled |
| `disciplinary_fine` | Multa disciplinare trattenuta sul netto, entro quattro ore di retribuzione base (art. 7 c. 4 L. 300/1970; Commercio art. 242) o il limite minore del CCNL (Commercio, operatori di vendita, artt. 7 e 22): non riduce l'imponibile IRPEF né la base INPS | scenario | net | native | event | event | — | — | implemented | none bundled |
| `union_dues` | Contributo sindacale su delega: quota della paga base trattenuta dal netto (FIPE art. 53, Turismo art. 47, Sanità privata art. 80, Gas acqua art. 8) | core | net | native | decided | decision | — | — | implemented | none bundled |
| `personal_withholdings` | Pignoramenti presso il datore di lavoro, cessioni del quinto e delegazioni sul netto (art. 545 c.p.c., artt. 5 e 68-70 DPR 180/1950, art. 72-ter DPR 602/1973) | core | net | native | decided | decision | — | — | implemented | none bundled |
| `additional_irpef_base` | Redditi di altri sostituti nel conguaglio (art. 23 c. 4 DPR 600/1973): IRPEF, trattamento integrativo, addizionali e somma esente sul totale, ritenute e crediti dei precedenti sostituti come già trattenuti o erogati | core | net | native | decided | decision | `current_year.prior_employers` | — | implemented | none bundled |
| `territorial_supplement` | Integrazione da contratto territoriale (EmployerProfile.second_level_elements) | scenario | gross | caller_supplied | decided | decision | — | — | caller-supplied | 147 / 0 / 0 / 0 |
| `company_supplement` | Integrazione da contratto aziendale (EmployerProfile.second_level_elements) | scenario | gross | caller_supplied | decided | decision | — | — | caller-supplied | none bundled |
| `tfr` | Trattamento di Fine Rapporto | core | net | native | always | pipeline | `employment.tfr_treasury_fund` | — | simplified | 24 / 0 / 24 / 0 |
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
| `overtime` | Lavoro straordinario e supplementare | scenario | work_rules | caller_supplied | event | event | — | ccnl_band_multiplier, caller_multiplier | caller-supplied | 978 / 125 / 0 / 0 |
| `night_work` | Lavoro notturno | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | 350 / 3 / 0 / 0 |
| `holiday_work` | Lavoro festivo | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | 762 / 29 / 0 / 0 |
| `shift_work` | Lavoro a turni | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | 381 / 10 / 0 / 0 |
| `standby` | Reperibilità (importi del CCNL per livello) | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `absence` | Assenze ingiustificate | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | 131 / 0 / 0 / 0 |
| `leave` | Ferie, ROL ed ex festività godute e permessi di studio: retribuiti nella paga del mese; le prime scalano il saldo maturato, i secondi si verificano sul monte ore del CCNL | scenario | work_rules | native | event | event | — | — | implemented | 82 / 15 / 0 / 0 |
| `sickness` | Malattia: episodi su più periodi, carenza, fasce INPS e integrazione CCNL | scenario | work_rules | native | event | event | — | multi_period_episode, inps_bands_and_carenza, ccnl_tiers | implemented | 137 / 154 / 0 / 0 |
| `fringe_benefit` | Fringe benefit (informativo) | scenario | work_rules | native | event | event | — | — | simplified | 0 / 1 / 1 / 0 |
| `travel_allowance` | Indennità di trasferta (importo giornaliero dal chiamante, quota esente art. 51 c. 5 TUIR) | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | none bundled |
| `welfare` | Welfare aziendale (informativo) | scenario | work_rules | native | event | event | — | — | implemented | none bundled |
| `bonus_pdr` | Premio di risultato PDR (informativo) | core | net | native | decided | decision | — | — | simplified | 0 / 1 / 1 / 0 |
| `rinnovo_substitute_tax` | Imposta sostitutiva aumenti da rinnovo L. 199/2025 art. 1 c. 7 | core | net | native | decided | decision | `prior_year` | — | simplified | 0 / 1 / 1 / 0 |
| `notte_festivi_turni_substitute_tax` | Imposta sostitutiva notturno, festivo e turni L. 199/2025 art. 1 cc. 10-11 | core | net | native | decided | decision | `prior_year` | — | simplified | 0 / 1 / 1 / 0 |
| `bilateral_funds` | Fondi bilaterali (importi dal chiamante) | scenario | work_rules | caller_supplied | event | event | — | — | caller-supplied | none bundled |
| `contractual_funds` | Fondi sanitari e bilaterali del CCNL, o l'elemento distinto dovuto al lavoratore in loro vece | core | net | native | decided | decision | `employer.contractual_funds` | — | verified | 128 / 0 / 0 / 0 |
| `pension_fund_contribution` | Previdenza complementare CCNL su adesione e contributo contrattuale | core | net | native | decided | decision | `employment.pension_fund` | ccnl_fund_on_enrolment, ccnl_contractual_contribution | simplified | 200 / 133 / 10 / 0 |
| `assistance_contribution` | Contributi di assistenza contrattuale per ora retribuita (Cas.Sa.Colf, lavoro domestico) | core | net | native | decided | decision | `facts.contributable_hours` | — | verified | 3 / 0 / 0 / 0 |

## CCNL coverage

The same cells as the [CCNL Coverage index](index.md). **Limits** names the
capabilities a `missing` note or a model limitation with a monetary impact
of the contract file lowers to partial. **Rules** counts the payable rules
of the contract file by provenance status: verified / derived / assumed /
missing. The `assumed` and `missing` ones are listed in the shrink-only
evidence baseline (`scripts/provenance/baseline.json`), so these counts
never grow.

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |


| # | CCNL | Core | Limits | Rules (v / d / a / m) |
|---|---|:---:|---|---|
| 1 | [CCNL Acconciatura ed Estetica — Confartigianato/CNA](acconciatura-estetica-confartigianato.md) | ✅ | — | 29 / 7 / 0 / 0 |
| 2 | [CCNL Agenzie Marittime Raccomandatarie, Agenzie Aeree e Mediatori Marittimi](agenzie-marittime-i481.md) | ✅ | — | 13 / 32 / 0 / 0 |
| 3 | [CCNL Agenzie di Viaggio e Turismo — Fiavet/Confcommercio](agenzie-viaggio-fiavet.md) | ✅ | — | 64 / 9 / 0 / 0 |
| 4 | [CCNL Alimentaristi Cooperative (Fedagripesca/Legacoop Agroalimentare/AGCI-Agrital)](alimentaristi-cooperative-e016.md) | ✅ | — | 63 / 28 / 0 / 0 |
| 5 | [CCNL Area Alimentazione e Panificazione — Artigianato (Confartigianato/CNA)](panificazione-artigianato-confartigianato.md) | ✅ | — | 11 / 51 / 0 / 0 |
| 6 | [CCNL Area Comunicazione — Artigianato](comunicazione-artigianato-confartigianato.md) | ✅ | — | 46 / 10 / 0 / 0 |
| 7 | [CCNL Area Dirigenza Funzioni Centrali 2022-2024 — ARAN](dirigenza-funzioni-centrali-aran.md) | ✅ | termination_notice | 6 / 16 / 0 / 0 |
| 8 | [CCNL Area Dirigenza Funzioni Locali 2022-2024 — ARAN](dirigenza-funzioni-locali-aran.md) | ✅ | termination_notice | 2 / 11 / 0 / 0 |
| 9 | [CCNL Area Dirigenza Istruzione e Ricerca 2022-2024 — ARAN](dirigenza-istruzione-ricerca-aran.md) | ✅ | termination_notice | 0 / 17 / 0 / 0 |
| 10 | [CCNL Area Legno-Lapidei — Artigianato](legno-lapidei-artigianato-confartigianato.md) | ✅ | — | 75 / 3 / 0 / 0 |
| 11 | [CCNL Area Sanità 2022-2024 — ARAN (Dirigenti Medici e Veterinari SSN)](dirigenza-sanitaria-medico-veterinaria-aran.md) | ✅ | — | 38 / 8 / 0 / 0 |
| 12 | [CCNL Area Sanità 2022-2024 — ARAN (Dirigenti Sanitari: psicologi, farmacisti, biologi, fisici, chimici)](dirigenza-sanitaria-area-sanita-aran.md) | ✅ | — | 4 / 11 / 0 / 0 |
| 13 | [CCNL Area Tessile-Moda e Chimica-Ceramica — Artigianato](tessile-moda-artigianato-confartigianato.md) | ✅ | — | 89 / 8 / 0 / 0 |
| 14 | [CCNL Attivita Agromeccaniche (Contoterzismo) CAI Agromec-FAI-FLAI-UILA](contoterzismo-caiagromec.md) | ✅ | — | 34 / 22 / 0 / 0 |
| 15 | [CCNL Attivita Minerarie (ASSORISORSE)](attivita-minerarie-assorisorse.md) | ✅ | — | 93 / 2 / 0 / 0 |
| 16 | [CCNL Attività Ferroviarie — AGENS](trasporto-ferroviario-agens.md) | ✅ | — | 59 / 28 / 0 / 0 |
| 17 | [CCNL Autoferrotranvieri e Internavigatori (Mobilita/TPL)](autoferrotranvieri-internavigatori.md) | ✅ | termination_notice | 115 / 138 / 0 / 0 |
| 18 | [CCNL Autorimesse, Noleggio Automezzi e Parcheggi (ANIASA)](autorimesse-ic35.md) | ✅ | — | 70 / 37 / 0 / 0 |
| 19 | [CCNL Autostrade e Trafori Concessionari](autostrade-trafori.md) | ⚠️ | base_salary | 66 / 93 / 0 / 0 |
| 20 | [CCNL CED, ICT, Professioni Digitali e STP (Assoced-UGL)](ced-assoced.md) | ✅ | — | 66 / 4 / 0 / 0 |
| 21 | [CCNL Carta e Cartone — Aziende Industriali (Assocarta)](carta-cartone-assocarta.md) | ✅ | — | 26 / 59 / 0 / 0 |
| 22 | [CCNL Case di Cura Private - Personale Non Medico (AIOP/ARIS)](sanita-privata-aiop-aris.md) | ✅ | — | 73 / 2 / 0 / 0 |
| 23 | [CCNL Cemento, Calce e Gesso — Industria (Federbeton)](cemento-calce-gesso-industria.md) | ✅ | — | 68 / 31 / 0 / 0 |
| 24 | [CCNL Ceramica Industria (Confindustria) - Ceramica sanitaria e stoviglieria](ceramica-sanitaria-stoviglieria-confindustria.md) | ✅ | — | 73 / 14 / 0 / 0 |
| 25 | [CCNL Ceramica Industria (Confindustria-Assopiastrelle)](ceramica-industria-confindustria.md) | ✅ | — | 64 / 9 / 0 / 0 |
| 26 | [CCNL Chimica e Affini PMI — Unionchimica Confapi](chimica-affini-pmi-unionchimica.md) | ✅ | termination_notice | 56 / 8 / 0 / 0 |
| 27 | [CCNL Comparto Funzioni Centrali — Triennio 2022-2024](funzioni-centrali-aran.md) | ✅ | — | 52 / 5 / 0 / 0 |
| 28 | [CCNL Comparto Funzioni Locali 2022-2024 — ARAN](funzioni-locali-aran.md) | ✅ | — | 22 / 21 / 0 / 0 |
| 29 | [CCNL Comparto Istruzione e Ricerca 2022-2024 e 2025-2027 (trattamento economico) - ARAN](istruzione-ricerca-aran.md) | ✅ | termination_notice | 60 / 45 / 0 / 0 |
| 30 | [CCNL Comparto Istruzione e Ricerca 2022-2024 e 2025-2027 (trattamento economico) - ARAN, AFAM (Alta formazione artistica, musicale e coreutica)](afam-aran.md) | ✅ | — | 26 / 15 / 0 / 0 |
| 31 | [CCNL Comparto Istruzione e Ricerca 2022-2024 e 2025-2027 (trattamento economico) - ARAN, Enti pubblici di ricerca (ASI compresa)](enti-ricerca-aran.md) | ✅ | — | 34 / 8 / 0 / 0 |
| 32 | [CCNL Comparto Istruzione e Ricerca 2022-2024 e 2025-2027 (trattamento economico) - ARAN, Università (personale tecnico-amministrativo e CEL)](universita-aran.md) | ✅ | — | 22 / 9 / 0 / 0 |
| 33 | [CCNL Comparto Istruzione e Ricerca 2025-2027 (trattamento economico) - ARAN, Università, tecnologi a tempo indeterminato](universita-tecnologi-aran.md) | ✅ | — | 4 / 6 / 0 / 0 |
| 34 | [CCNL Comparto Sanità 2022-2024 — ARAN](sanita-aran.md) | ⚠️ | absence, base_salary, disability_permits, gender_violence_leave, maternity_leave, parental_leave, paternity_leave, sickness | 78 / 26 / 0 / 0 |
| 35 | [CCNL Comunicazione, Informatica e Servizi Innovativi PMI — Settore Informatico](informatica-pmi-unimatica.md) | ✅ | termination_notice | 13 / 36 / 0 / 0 |
| 36 | [CCNL Consorzi Agrari (ASSOCAP-FLAI-FAI-UILA)](consorzi-agrari-assocap.md) | ✅ | — | 48 / 18 / 0 / 0 |
| 37 | [CCNL Consorzi di Bonifica (SNEBI-FLAI-FAI-FILBI)](consorzi-di-bonifica-snebi.md) | ✅ | — | 61 / 9 / 0 / 0 |
| 38 | [CCNL Cooperative Sociali (Confcooperative/Legacoop/AGCI)](cooperative-sociali.md) | ✅ | — | 80 / 59 / 0 / 0 |
| 39 | [CCNL Cooperative e Consorzi Agricoli](cooperative-consorzi-agricoli.md) | ✅ | — | 52 / 5 / 0 / 0 |
| 40 | [CCNL Dipendenti Aziende Enti Pubblici Economici Federcasa](federcasa.md) | ✅ | — | 6 / 36 / 0 / 0 |
| 41 | [CCNL Dipendenti Piccola e Media Industria Alimentare (Unionalimentari-Confapi)](alimentari-pmi-unionalimentari.md) | ✅ | — | 273 / 43 / 0 / 0 |
| 42 | [CCNL Dipendenti da Proprietari di Fabbricati (Confedilizia)](portieri-fabbricati-confedilizia.md) | ✅ | — | 104 / 5 / 0 / 0 |
| 43 | [CCNL Dipendenti delle Farmacie Municipalizzate (ASSOFARM)](farmacie-municipalizzate-assofarm.md) | ✅ | — | 86 / 13 / 0 / 0 |
| 44 | [CCNL Dipendenti delle Farmacie Private](farmacie-private-h121.md) | ✅ | — | 18 / 39 / 0 / 0 |
| 45 | [CCNL Dipendenti delle Farmacie Private - Farmacie rurali sussidiate](farmacie-rurali-sussidiate-h121.md) | ✅ | — | 18 / 39 / 0 / 0 |
| 46 | [CCNL Distribuzione Cooperativa (ANCC-Coop / Confcooperative Consumo)](distribuzione-cooperativa-ancc.md) | ✅ | — | 27 / 48 / 0 / 0 |
| 47 | [CCNL Edilizia PMI CONFAPI ANIEM](edilizia-pmi-confapi-aniem.md) | ✅ | — | 40 / 28 / 0 / 0 |
| 48 | [CCNL Edilizia e Affini Artigianato](edilizia-artigianato-cna.md) | ✅ | — | 53 / 40 / 0 / 0 |
| 49 | [CCNL Edilizia — Cooperative (ANCPL/Legacoop/Confcooperative/AGCI)](edilizia-cooperative-ancpl.md) | ✅ | — | 73 / 5 / 0 / 0 |
| 50 | [CCNL Edilizia — Industria (ANCE), impiegati e quadri](edilizia-ance-impiegati.md) | ✅ | — | 103 / 22 / 0 / 0 |
| 51 | [CCNL Edilizia — Industria (ANCE), operai](edilizia-ance.md) | ⚠️ | inps_employer | 60 / 10 / 0 / 0 |
| 52 | [CCNL Energia e Petrolio (Confindustria Energia)](energia-petrolio-confindustria.md) | ✅ | — | 154 / 34 / 0 / 0 |
| 53 | [CCNL Esercizi Cinematografici e Cinema-Teatrali (ANEC)](esercizi-cinematografici-anec.md) | ✅ | — | 74 / 6 / 0 / 0 |
| 54 | [CCNL Fiori Freschi Recisi, Verde e Piante Ornamentali (ANCEF)](fiori-recisi-ancef.md) | ✅ | — | 42 / 6 / 0 / 0 |
| 55 | [CCNL Formazione Professionale (CNOS-FAP/CIOFS-FP/FORMA/CNF)](formazione-professionale.md) | ✅ | — | 7 / 33 / 0 / 0 |
| 56 | [CCNL Gas e Acqua — Utilitalia/Proxigas/Anfida/Assogas](gas-acqua-utilitalia.md) | ✅ | — | 60 / 15 / 0 / 0 |
| 57 | [CCNL Gomma e Plastica Industria (Federazione Gomma Plastica)](gomma-plastica-federazione-gomma-plastica.md) | ✅ | — | 105 / 3 / 0 / 0 |
| 58 | [CCNL Grafici editoriali e affini industria (Assografici, AIE, ANES)](grafica-editoria-aieg.md) | ✅ | termination_notice | 11 / 113 / 0 / 0 |
| 59 | [CCNL Gruppo ANAS](anas.md) | ✅ | — | 41 / 18 / 0 / 0 |
| 60 | [CCNL Igiene Ambientale — Servizi Ambientali e di Igiene Urbana](igiene-ambientale-utilitalia.md) | ✅ | — | 140 / 41 / 0 / 0 |
| 61 | [CCNL Impianti e Attività Sportive Profit e No-profit](impianti-sportivi-sport.md) | ✅ | — | 52 / 5 / 0 / 0 |
| 62 | [CCNL Impiegati e Tecnici Agricoli — Confagricoltura/CIA/Coldiretti](impiegati-tecnici-agricoli.md) | ✅ | — | 31 / 6 / 0 / 0 |
| 63 | [CCNL Industria Chimica e Farmaceutica (Federchimica-Farmindustria-Assistal)](chimica-farmaceutica-federchimica.md) | ✅ | — | 273 / 3 / 0 / 0 |
| 64 | [CCNL Industria Turistica (Federturismo Confindustria)](industria-turistica-federturismo.md) | ✅ | — | 55 / 8 / 0 / 0 |
| 65 | [CCNL Industrie Cineaudiovisive (ANICA)](cinema-audiovisivi-industria.md) | ✅ | — | 87 / 3 / 0 / 0 |
| 66 | [CCNL Istituti e Imprese di Vigilanza Privata e Servizi Fiduciari — ASSIV/ANIVP/UNIV (GPG)](vigilanza-privata-assiv.md) | ✅ | — | 57 / 2 / 0 / 0 |
| 67 | [CCNL Istituti e Imprese di Vigilanza Privata e Servizi Fiduciari — ASSIV/ANIVP/UNIV (Servizi fiduciari)](vigilanza-privata-assiv-sf.md) | ✅ | — | 66 / 0 / 0 / 0 |
| 68 | [CCNL Istituzioni Formative Private (Scuole Private Religiose) — AGIDAE](scuole-private-agidae.md) | ✅ | — | 22 / 28 / 0 / 0 |
| 69 | [CCNL Istituzioni Socio-Assistenziali — UNEBA](uneba-uneba.md) | ✅ | — | 45 / 4 / 0 / 0 |
| 70 | [CCNL Istituzioni e Servizi Socio-Assistenziali (ANASTE)](istituzioni-servizi-socio-assistenziali-anaste.md) | ✅ | — | 69 / 9 / 0 / 0 |
| 71 | [CCNL Lapidei — Industria (Confindustria Marmomacchine/ANEPLA)](lapidei-industria.md) | ✅ | termination_notice | 65 / 25 / 0 / 0 |
| 72 | [CCNL Laterizi e Manufatti Cementizi - Industria](laterizi-industria-f021.md) | ✅ | — | 62 / 62 / 0 / 0 |
| 73 | [CCNL Lavanderie Industriali (Assosistema Confindustria)](lavanderie-industriali-assosistema.md) | ✅ | — | 49 / 52 / 0 / 0 |
| 74 | [CCNL Lavoratori Dipendenti Organizzazioni Sindacali (UNSIC/CONFSAL)](ooss-unsic-confsal.md) | ✅ | — | 24 / 13 / 0 / 0 |
| 75 | [CCNL Lavoro Domestico — DOMINA/FIDALDO/ASSINDATCOLF (conviventi a orario ridotto, art. 14 c. 2)](lavoro-domestico-convivente-orario-ridotto.md) | ⚠️ | base_salary | 24 / 5 / 0 / 0 |
| 76 | [CCNL Lavoro Domestico — DOMINA/FIDALDO/ASSINDATCOLF (conviventi)](lavoro-domestico-convivente.md) | ⚠️ | base_salary | 47 / 16 / 0 / 0 |
| 77 | [CCNL Lavoro Domestico — DOMINA/FIDALDO/ASSINDATCOLF (non conviventi)](lavoro-domestico-non-convivente.md) | ⚠️ | base_salary | 48 / 2 / 0 / 0 |
| 78 | [CCNL Logistica, Trasporto Merci e Spedizione (Confetra)](logistica-trasporto-confetra.md) | ✅ | — | 200 / 3 / 0 / 0 |
| 79 | [CCNL Logistica, Trasporto Merci e Spedizione (Confetra) - Personale viaggiante](logistica-trasporto-confetra-viaggiante.md) | ✅ | — | 182 / 29 / 0 / 0 |
| 80 | [CCNL Marittimi — Industria Armatoriale (CONFITARMA)](marittimi-industria-armatoriale.md) | ⚠️ | una_tantum | 42 / 11 / 0 / 0 |
| 81 | [CCNL Materiali da Costruzione PMI — Lapidei (CONFAPI ANIEM)](materiali-costruzione-lapidei-confapi.md) | ✅ | — | 101 / 9 / 0 / 0 |
| 82 | [CCNL Metalmeccanica - Cooperative](metalmeccanica-cooperative.md) | ✅ | — | 67 / 6 / 0 / 0 |
| 83 | [CCNL Metalmeccanica e Installazione di Impianti — Artigianato](metalmeccanico-artigianato.md) | ✅ | — | 76 / 21 / 0 / 0 |
| 84 | [CCNL Metalmeccanici Piccola Industria (CONFIMI IMPRESA MECCANICA)](metalmeccanico-confimi-pmi.md) | ✅ | — | 49 / 22 / 0 / 0 |
| 85 | [CCNL Metalmeccanici Piccola Industria (Unionmeccanica-Confapi)](metalmeccanico-confapi.md) | ⚠️ | base_salary | 106 / 15 / 0 / 0 |
| 86 | [CCNL Metalmeccanici e Installatori di Impianti (Federmeccanica-Assistal)](metalmeccanico-federmeccanica.md) | ✅ | — | 106 / 18 / 0 / 0 |
| 87 | [CCNL Noleggio Autobus con Conducente (ANAV)](noleggio-autobus-conducente-anav.md) | ✅ | — | 50 / 34 / 0 / 0 |
| 88 | [CCNL Occhiali e Occhialeria — Industria (ANFAO)](occhiali-occhialeria-industria.md) | ✅ | — | 97 / 7 / 0 / 0 |
| 89 | [CCNL Operai Agricoli e Florovivaisti — Coldiretti/Confagricoltura/CIA](operai-agricoli-florovivaisti.md) | ✅ | — | 27 / 8 / 0 / 0 |
| 90 | [CCNL Organizzazioni Allevatori, Consorzi ed Enti Zootecnici (AIA-FLAI-FAI-UILA)](organizzazioni-allevatori-aia.md) | ✅ | — | 53 / 7 / 0 / 0 |
| 91 | [CCNL Ortofrutticoli ed Agrumari (Import-Export)](ortofrutticoli-agrumari.md) | ✅ | — | 66 / 0 / 0 / 0 |
| 92 | [CCNL Panificazione e Settori Affini — Industria (Assipan/Fiesa)](panificazione-assipan.md) | ✅ | — | 39 / 16 / 0 / 0 |
| 93 | [CCNL Poste Italiane S.p.A. (personale non dirigente)](poste-italiane-k700.md) | ✅ | — | 21 / 50 / 0 / 0 |
| 94 | [CCNL RSA e Strutture Residenziali Socio-Assistenziali (AIOP)](rsa-aiop.md) | ✅ | — | 95 / 4 / 0 / 0 |
| 95 | [CCNL Radiotelevisivo — Settore Radiofonico](radiotelevisive-radiofonico.md) | ✅ | — | 35 / 0 / 0 / 0 |
| 96 | [CCNL Radiotelevisivo — Settore Televisivo Multimediale](radiotelevisive-televisivo.md) | ✅ | — | 52 / 1 / 0 / 0 |
| 97 | [CCNL Recapito Corrispondenza (FISE-ARE)](recapito-corrispondenza-fise.md) | ✅ | termination_notice | 44 / 12 / 0 / 0 |
| 98 | [CCNL Scuole Materne — FISM](scuole-materne-fism.md) | ✅ | — | 65 / 4 / 0 / 0 |
| 99 | [CCNL Scuole Private Laiche (ANINSEI-Assoscuola)](scuole-private-laiche-aninsei.md) | ✅ | — | 45 / 67 / 0 / 0 |
| 100 | [CCNL Servizi Postali in Appalto (ASSOPOSTE)](servizi-postali-appalto-fise.md) | ✅ | — | 37 / 26 / 0 / 0 |
| 101 | [CCNL Servizi di Pulizia e Servizi Integrati/Multiservizi (ANIP-Confindustria)](multiservizi-anip.md) | ⚠️ | base_salary | 142 / 16 / 0 / 0 |
| 102 | [CCNL Servizi di Pulizia e Servizi Integrati/Multiservizi (Legacoop, Confcooperative, AGCI, Unionservizi Confapi)](multiservizi-cooperative-confapi.md) | ✅ | — | 172 / 24 / 0 / 0 |
| 103 | [CCNL Sistemazioni Idraulico-Forestali e Idraulico-Agraria (Impiegati)](sistemazioni-idraulico-forestali-impiegati.md) | ✅ | termination_notice | 33 / 2 / 0 / 0 |
| 104 | [CCNL Sistemazioni Idraulico-Forestali e Idraulico-Agraria (Operai OTI)](sistemazioni-idraulico-forestali-operai.md) | ✅ | — | 30 / 2 / 0 / 0 |
| 105 | [CCNL Telecomunicazioni — Assotelecomunicazioni (Asstel)](telecomunicazioni-asstel.md) | ✅ | — | 29 / 36 / 0 / 0 |
| 106 | [CCNL Terziario Distribuzione e Servizi — Confesercenti](terziario-confesercenti.md) | ⚠️ | base_salary | 129 / 6 / 0 / 0 |
| 107 | [CCNL Terziario, Distribuzione e Servizi (Confcommercio)](commercio-confcommercio.md) | ⚠️ | base_salary | 105 / 12 / 0 / 0 |
| 108 | [CCNL Tessile-Abbigliamento-Moda PMI (Uniontessile-Confapi)](tessile-pmi-uniontessile.md) | ✅ | — | 62 / 0 / 0 / 0 |
| 109 | [CCNL Trasporto Aereo — Gestori Aeroportuali](trasporto-aereo-assaeroporti.md) | ✅ | — | 67 / 39 / 0 / 0 |
| 110 | [CCNL Trasporto a Fune (Funivie Terrestri ed Aeree) - ANEF](funivie-anef.md) | ✅ | — | 43 / 12 / 0 / 0 |
| 111 | [CCNL Turismo (Assoturismo-Confesercenti)](turismo-confesercenti.md) | ✅ | — | 63 / 7 / 0 / 0 |
| 112 | [CCNL Turismo — Federalberghi/Faita](turismo-federalberghi.md) | ✅ | — | 85 / 2 / 0 / 0 |
| 113 | [CCNL Turismo — Federalberghi/Faita - Alberghi a una e due stelle e campeggi minori](turismo-federalberghi-alberghi-minori.md) | ⚠️ | base_salary | 75 / 2 / 0 / 0 |
| 114 | [CCNL Vetro (Industrie) — Settori Meccanizzati (Prime Lavorazioni)](vetro-meccanizzato-assovetro.md) | ✅ | termination_notice | 411 / 1 / 0 / 0 |
| 115 | [CCNL Vigilanza Privata e Servizi Fiduciari FEDERDAT — GPG](vigilanza-privata-federdat-gpg.md) | ✅ | — | 34 / 3 / 0 / 0 |
| 116 | [CCNL Vigilanza Privata e Servizi Fiduciari FEDERDAT — SF](vigilanza-privata-federdat-sf.md) | ✅ | — | 31 / 0 / 0 / 0 |
| 117 | [CCNL per i dipendenti da agenti immobiliari professionali e mandatari a titolo oneroso](agenti-immobiliari-fiaip.md) | ✅ | — | 45 / 2 / 0 / 0 |
| 118 | [CCNL per i dipendenti da autoscuole, scuole nautiche e studi di consulenza automobilistica](autoscuole-unasca.md) | ✅ | — | 69 / 9 / 0 / 0 |
| 119 | [CCNL per i dipendenti da aziende dei settori Pubblici Esercizi, Ristorazione Collettiva e Commerciale e Turismo](pubblici-esercizi-fipe-angem.md) | ✅ | — | 80 / 0 / 0 / 0 |
| 120 | [CCNL per i dipendenti da aziende dei settori Pubblici Esercizi, Ristorazione Collettiva e Commerciale e Turismo - Ristorazione collettiva (aziende dell'art. 1 c. 1 par. II)](pubblici-esercizi-fipe-angem-ristorazione-collettiva.md) | ✅ | — | 72 / 5 / 0 / 0 |
| 121 | [CCNL per i dipendenti dalle aziende di lavorazione della foglia di tabacco secco allo stato sciolto](tabacco-apti.md) | ✅ | — | 48 / 25 / 0 / 0 |
| 122 | [CCNL per i dipendenti degli studi e delle attività professionali (Confprofessioni)](studi-professionali-confprofessioni.md) | ✅ | — | 55 / 3 / 0 / 0 |
| 123 | [CCNL per i dipendenti delle imprese artigiane esercenti servizi di pulizia, disinfezione, disinfestazione, derattizzazione e sanificazione](pulizia-artigianato-confartigianato.md) | ✅ | — | 93 / 33 / 0 / 0 |
| 124 | [CCNL per i lavoratori addetti all'industria delle calzature](calzaturiero-assocalzaturifici.md) | ✅ | termination_notice | 53 / 2 / 0 / 0 |
| 125 | [CCNL per i lavoratori addetti all'industria orafa, argentiera e della gioielleria (Federorafi)](orafi-argentieri-industria-federorafi.md) | ✅ | — | 46 / 31 / 0 / 0 |
| 126 | [CCNL per i lavoratori addetti alle industrie delle pelli e dei succedanei della pelle (Assopellettieri)](pelli-cuoio-industria-assopellettieri.md) | ⚠️ | base_salary | 50 / 2 / 0 / 0 |
| 127 | [CCNL per i lavoratori dell'industria alimentare (Federalimentare)](alimentari-federalimentare.md) | ✅ | — | 290 / 10 / 0 / 0 |
| 128 | [CCNL per i lavoratori dell'industria conciaria (UNIC)](concia-unic.md) | ✅ | — | 70 / 1 / 0 / 0 |
| 129 | [CCNL per i lavoratori dell'industria del legno, del sughero, del mobile, dell'arredamento e delle industrie affini (Federlegno-Arredo)](legno-arredamento-federlegno.md) | ⚠️ | base_salary | 36 / 98 / 0 / 0 |
| 130 | [CCNL per i lavoratori dell'industria tessile, abbigliamento, moda (SMI)](tessile-smi.md) | ✅ | — | 59 / 3 / 0 / 0 |
| 131 | [CCNL per i lavoratori delle Banche di Credito Cooperativo, Casse Rurali ed Artigiane](bcc-credito-cooperativo.md) | ✅ | — | 43 / 9 / 0 / 0 |
| 132 | [CCNL per i lavoratori delle imprese produttrici, distributrici di energia elettrica (Elettricita Futura)](elettrico-elettricita-futura.md) | ✅ | — | 85 / 1 / 0 / 0 |
| 133 | [CCNL per i lavoratori dipendenti dalle aziende di credito (ABI)](bancari-abi.md) | ✅ | — | 52 / 7 / 0 / 0 |
| 134 | [CCNL per i lavoratori dipendenti delle aziende termali](aziende-termali-federterme.md) | ✅ | — | 106 / 0 / 0 / 0 |
| 135 | [CCNL per il personale dipendente non dirigente delle imprese di assicurazione (ANIA)](assicurazioni-ania.md) | ✅ | — | 64 / 9 / 0 / 0 |
| 136 | [DPR 24 marzo 2025, n. 53 — Forze di Polizia ad ordinamento civile (Triennio 2022-2024)](forze-polizia-ordinamento-civile.md) | ✅ | termination_notice | 73 / 130 / 0 / 0 |
| 137 | [Distribuzione Moderna Organizzata — Federdistribuzione](dmo-federdistribuzione.md) | ⚠️ | base_salary | 110 / 11 / 0 / 0 |
