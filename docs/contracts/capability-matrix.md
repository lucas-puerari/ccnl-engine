<!-- auto-generated; run: uv run python scripts/documentation/capability_matrix/generate.py -->

<!-- generated: 2027-01-02 -->

# Matrice delle funzioni { #capability-matrix }

Cosa calcola il motore per l'anno fiscale 2027 e quali fonti sostengono i dati
inclusi. Questa pagina deriva dal registro delle funzioni
(`knowledge/capability/registry/2027.json`), dalle fonti delle regole che
incidono sul pagamento, dalle note `missing` e dai limiti del modello dei
137 CCNL inclusi. Il rapporto delle funzioni di ogni calcolo, l'[indice
dei CCNL](index.md) e questa pagina usano lo stesso registro.

→ [Stati delle fonti](../trust/what-is-verified.md) ·
[Affidabilità del risultato](../trust/index.md)

## Funzioni { #capabilities }

Per controllare una funzione, cerca la sua riga. Per un contratto, apri la
pagina dalla [copertura dei CCNL](register/index.md#tabella). La presenza
di una funzione non rende pagabile ogni risultato: controlla `result.blockers`.

Ogni funzione ha un **ambito**: `core` (calcolata o decisa a ogni esecuzione,
il percorso valutato nell'indice dei contratti), `scenario` (un evento, una
cessazione o una funzione decisa che il motore copre solo in parte) oppure
`outside_input`. Ogni funzione dichiara anche:

- **Attuazione:** `native` (regole incluse e dati della richiesta),
  `caller_supplied` (un'aliquota o un importo dato da chi chiama sostituisce
  una regola), `partial` (solo le varianti elencate) oppure `unsupported`.
- **Quando si applica:** `always`; `decided` dal responsabile della decisione;
  `event` (la richiesta indica un evento della funzione); `termination_run`
  (il calcolo chiude il rapporto); `outside_input` (la richiesta non ha un
  campo per il dato necessario: un caso con quel dato è fuori dagli input
  del motore).
- **Gestore:** il codice che decide e traccia la funzione (`pipeline`, `event`,
  `decision`). Una funzione non supportata non ha un gestore.
- **Dati:** quelli letti dalla richiesta. Per `outside_input`, il dato che
  manca nella richiesta.

Ogni calcolo indica per ogni funzione `applicable`, `not_applicable` oppure
`outside_input`. Solo una funzione applicabile può lasciare un vuoto. Una
funzione non supportata blocca il pagamento. Una funzione parziale eseguita
rende parziale la copertura e blocca il pagamento.

| Etichetta | Significato |
|---|---|
| verificato | Una persona identificata ha controllato tutte le regole incluse lette |
| fornito dal chiamante | Aliquote o importi forniti sostituiscono una regola |
| attuato | Calcolata; le regole incluse che legge, se presenti, citano una fonte |
| semplificato | Parziale oppure legge una regola `assumed` o `missing` |
| non disponibile | Non calcolata dal motore |

La colonna delle regole conta le regole incluse che incidono sul pagamento e
che ogni funzione legge, per stato della fonte: verified / derived / assumed /
missing. "nessuna regola inclusa" indica che la funzione non legge tabelle
incluse: calcola con le formule del motore o gli importi dichiarati.

| Ambito | native | caller_supplied | partial | unsupported |
|---|---:|---:|---:|---:|
| core | 34 | 0 | 0 | 0 |
| scenario | 29 | 11 | 0 | 0 |
| outside_input | 0 | 0 | 0 | 0 |

| Funzione | Descrizione | Ambito | Livello | Attuazione | Quando si applica | Gestore | Dati | Varianti | Etichetta | Regole (v / d / a / m) |
|---|---|---|---|---|---|---|---|---|---|---|
| `base_salary` | Paga base contrattuale | core | gross | native | always | pipeline | nessuno | nessuna | attuato | 7671 / 3166 / 0 / 0 |
| `seniority` | Scatti di anzianità | core | gross | native | decided | decision | `employment.seniority` | nessuna | attuato | 64 / 73 / 0 / 0 |
| `worker_category` | Categoria lavoratore (dichiarata o fissata dal livello) | core | gross | native | decided | decision | `employment.category` | nessuna | attuato | nessuna regola inclusa |
| `inps_employee` | Contributi INPS a carico dipendente | core | net | native | always | pipeline | nessuno | nessuna | semplificato | 57 / 30 / 62 / 0 |
| `inps_employer` | Contributi INPS a carico azienda | core | net | native | always | pipeline | nessuno | nessuna | semplificato | 67 / 30 / 72 / 0 |
| `inail` | Premio INAIL a carico azienda (imponibile del mese per il tasso applicato alla posizione, per mille) | core | net | native | decided | decision | `employer.inail_rate` | nessuna | attuato | nessuna regola inclusa |
| `contribution_exemption` | Esonero contributivo del datore (DL 60/2024 artt. 22-24, L. 199/2025 cc. 210-213; L. 381/1991 art. 4 c. 3) | core | net | native | decided | decision | `employment.contribution_exemption`, `employment.mothers_exemption`, `employment.type_b_disadvantaged`, `employment.type_b_detainee` | young, women, zes, mothers, worker_mothers | attuato | nessuna regola inclusa |
| `fiscal_adjustment` | Conguaglio da assistenza fiscale (730-4): rimborsi, saldi e acconti in busta con rate, interessi e incapienza (DM 164/1999 art. 19) | core | net | native | decided | decision | `employment.tax_returns` | nessuna | attuato | nessuna regola inclusa |
| `maternity_leave` | Congedo di maternità: indennità INPS anticipata e integrazione CCNL | scenario | work_rules | native | event | event | nessuno | inps_indemnity, ccnl_top_up | verificato | 1 / 0 / 0 / 0 |
| `paternity_leave` | Congedo di paternità obbligatorio: indennità INPS al 100% anticipata dal datore | scenario | work_rules | native | event | event | nessuno | inps_indemnity | attuato | 0 / 1 / 0 / 0 |
| `gender_violence_leave` | Congedo delle donne vittime di violenza di genere (art. 24 D.Lgs. 80/2015): indennità INPS al 100% anticipata dal datore, giornaliera o oraria, e giorni aggiunti dal CCNL a carico del datore | scenario | work_rules | native | event | event | nessuno | inps_indemnity | attuato | 0 / 1 / 0 / 0 |
| `military_recall` | Richiamo alle armi (L. 653/1940; CCNL): giorni trattenuti e tenuti nella base del TFR, ferie e mensilità aggiuntive sospese, indennità INPS anticipata dal datore alle categorie che l'INPS non paga direttamente | scenario | work_rules | native | event | event | nessuno | inps_indemnity | attuato | 0 / 1 / 0 / 0 |
| `wage_support` | Ordinary bilateral fund allowance advanced for certified unworked hours, with dated ceilings and a general wage-guarantee floor. | scenario | work_rules | native | event | event | nessuno | ordinary_fund_allowance | attuato | nessuna regola inclusa |
| `weather_stop` | Sosta per cause meteorologiche in cantiere: integrazione salariale ordinaria anticipata dal datore (D.Lgs. 148/2015) e differenza a carico dell'impresa per le ore di permanenza in cantiere (CCNL edilizia artt. 8-9) | scenario | work_rules | native | event | event | nessuno | inps_indemnity, ccnl_top_up | attuato | 0 / 2 / 0 / 0 |
| `parental_leave` | Congedo parentale: indennità INPS al 30% o all'80% anticipata dal datore | scenario | work_rules | native | event | event | nessuno | inps_indemnity | attuato | 0 / 1 / 0 / 0 |
| `disability_permits` | Permessi L. 104/1992: indennità INPS pari all'intera retribuzione dei giorni, anticipata dal datore | scenario | work_rules | native | event | event | nessuno | inps_indemnity | attuato | 0 / 1 / 0 / 0 |
| `nursing_rests` | Riposi giornalieri D.Lgs. 151/2001 artt. 39-41: indennità INPS pari all'intera retribuzione delle ore, anticipata dal datore | scenario | work_rules | native | event | event | nessuno | inps_indemnity | attuato | nessuna regola inclusa |
| `board_lodging` | Indennità sostitutiva di vitto e alloggio del lavoratore domestico convivente per i giorni in cui non ne usufruisce (CCNL lavoro domestico artt. 17, 18, 24, 27, 29, 36): valore mensile in natura / 30 x giorni | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `meal_indennity` | Indennità sostitutiva del pasto del lavoratore domestico con orario di almeno 6 ore e presenza continuativa, per i giorni in cui il pasto non è erogato (CCNL lavoro domestico art. 14 c. 8, Tabella F): valore convenzionale x giorni | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `hardship_allowance` | Indennità per lavori speciali disagiati degli operai edili (CCNL edilizia industria art. 20): ore dichiarate x elementi orari dell'art. 24 punto 3 x la percentuale maggiore delle condizioni concomitanti, più pioggia o neve | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `paid_training` | Ore di formazione fuori dal turno retribuite e non computate nell'orario di lavoro (apprendistato Turismo e Pubblici esercizi) | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `presence_work` | Prestazioni diverse dalla presenza richieste in una notte di presenza (lavoro domestico, art. 11 c. 2) | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `polling_duty` | Giorni festivi o non lavorativi al seggio elettorale (art. 119 D.P.R. 361/1957, art. 1 L. 69/1992): una quota giornaliera ciascuno in aggiunta alla retribuzione mensile, o riposo compensativo | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `absent_teammate` | Sostituzione di un assente nella squadra: la retribuzione del giorno dell'assente divisa tra chi ne ha fatto il lavoro, nei sotto-settori dove il CCNL lo prevede (work_rules.crew_cover) | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `piecework` | Lavoro a cottimo: l'utile delle ore a cottimo in aggiunta alla retribuzione mensile, integrato fino al minimo del CCNL (work_rules.piecework) | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `termination_notice` | Preavviso: indennità sostitutiva del preavviso non lavorato (art. 2118 c.c.), dovuta dal datore, sulla tabella CCNL; tassazione separata con l'aliquota del TFR (art. 19 c. 2 TUIR) | scenario | work_rules | native | event | event | nessuno | notice_indemnity | attuato | nessuna regola inclusa |
| `extraordinary_leave` | Congedo straordinario art. 42 c. 5 D.Lgs. 151/2001: indennità INPS sull'ultima retribuzione entro il massimale annuo, anticipata dal datore | scenario | work_rules | native | event | event | nessuno | inps_indemnity | attuato | 0 / 1 / 0 / 0 |
| `workplace_injury` | Infortunio sul lavoro: giorno dell'evento, carenza, indennità INAIL e integrazione CCNL | scenario | work_rules | native | event | event | nessuno | injury_day_and_carenza, inail_indemnity, ccnl_top_up | verificato | 1 / 0 / 0 / 0 |
| `termination_residual_leave` | Indennità sostitutiva di ferie e permessi residui alla cessazione, sulla base del CCNL | scenario | gross | native | termination_run | decision | `employment.employment_period`, `opening_balances.leave_balances` | nessuna | attuato | 49 / 22 / 0 / 0 |
| `naspi_dismissal` | Contributo NASpI per le interruzioni dei rapporti a tempo indeterminato e di apprendistato (L. 92/2012 art. 2 cc. 31-32): 41% del massimale mensile NASpI per ogni dodici mesi di anzianità negli ultimi tre anni | scenario | net | native | termination_run | decision | `employment.employment_period` | nessuna | verificato | 2 / 0 / 0 / 0 |
| `termination_tfr` | Liquidazione TFR a tassazione separata (artt. 17 e 19 TUIR): fondo, quote dell'anno e aliquota media calcolati, importo e aliquota del chiamante come override; anticipazioni pagate in corso di rapporto da un datore che non è sostituto d'imposta, tolte dal fondo e dalla liquidazione dell'anno | scenario | net | native | event | event | nessuno | nessuna | attuato | 2 / 4 / 0 / 0 |
| `contract_renewal_arrears` | Arretrati rinnovo contratto: tassazione separata se di anni precedenti (aliquota dal chiamante), ordinaria se dell'anno | scenario | gross | caller_supplied | event | event | nessuno | nessuna | fornito dal chiamante | nessuna regola inclusa |
| `una_tantum` | Una tantum contrattuale (rate per livello del CCNL, in proporzione al servizio) | core | gross | native | decided | decision | nessuno | nessuna | attuato | nessuna regola inclusa |
| `board_price` | Prezzo del vitto e dell'alloggio forniti dal datore e trattenuto sul netto (CCNL Turismo Allegato 1 lett. d, FIPE Allegato C): non valutabile ai fini contrattuali ed assicurativi; vitto e alloggio del convivente (Commercio art. 233) valutati in quota della retribuzione di fatto, trattenuti se a carico del lavoratore, altrimenti nella base del TFR | scenario | net | caller_supplied | event | event | nessuno | nessuna | fornito dal chiamante | nessuna regola inclusa |
| `disciplinary_fine` | Multa disciplinare trattenuta sul netto, entro quattro ore di retribuzione base (art. 7 c. 4 L. 300/1970; Commercio art. 242) o il limite minore del CCNL (Commercio, operatori di vendita, artt. 7 e 22): non riduce l'imponibile IRPEF né la base INPS | scenario | net | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `union_dues` | Contributo sindacale su delega: quota della paga base trattenuta dal netto (FIPE art. 53, Turismo art. 47, Sanità privata art. 80, Gas acqua art. 8) | core | net | native | decided | decision | nessuno | nessuna | attuato | nessuna regola inclusa |
| `personal_withholdings` | Pignoramenti presso il datore di lavoro, cessioni del quinto e delegazioni sul netto (art. 545 c.p.c., artt. 5 e 68-70 DPR 180/1950, art. 72-ter DPR 602/1973) | core | net | native | decided | decision | nessuno | nessuna | attuato | nessuna regola inclusa |
| `additional_irpef_base` | Redditi di altri sostituti nel conguaglio (art. 23 c. 4 DPR 600/1973): IRPEF, trattamento integrativo, addizionali e somma esente sul totale, ritenute e crediti dei precedenti sostituti come già trattenuti o erogati | core | net | native | decided | decision | `current_year.prior_employers` | nessuna | attuato | nessuna regola inclusa |
| `territorial_supplement` | Integrazione da contratto territoriale (EmployerProfile.second_level_elements) | scenario | gross | caller_supplied | decided | decision | nessuno | nessuna | fornito dal chiamante | 181 / 0 / 0 / 0 |
| `company_supplement` | Integrazione da contratto aziendale (EmployerProfile.second_level_elements) | scenario | gross | caller_supplied | decided | decision | nessuno | nessuna | fornito dal chiamante | nessuna regola inclusa |
| `tfr` | Trattamento di Fine Rapporto | core | net | native | always | pipeline | `employment.tfr_treasury_fund` | nessuna | semplificato | 25 / 0 / 25 / 0 |
| `tfr_revaluation` | Rivalutazione del fondo TFR al 31 dicembre e imposta sostitutiva (art. 2120 c. 4 c.c.) | core | net | native | decided | decision | `employment.tfr_fund` | nessuna | attuato | 1 / 2 / 0 / 0 |
| `irpef` | IRPEF (sostituto d'imposta) | core | net | native | always | pipeline | nessuno | nessuna | semplificato | 12 / 0 / 12 / 0 |
| `trattamento_integrativo` | Trattamento integrativo (ex bonus 80€) | core | net | native | decided | decision | nessuno | nessuna | semplificato | 10 / 0 / 10 / 0 |
| `ulteriore_detrazione_lavoro` | Ulteriore detrazione lavoro dipendente | core | net | native | decided | decision | nessuno | nessuna | semplificato | 10 / 0 / 10 / 0 |
| `somma_esente` | Somma esente L. 207/2024 art. 1 c. 4 | core | net | native | decided | decision | nessuno | nessuna | semplificato | 1 / 0 / 1 / 0 |
| `special_supplement` | Trattamento integrativo speciale del turismo e della somministrazione L. 199/2025 art. 1 cc. 18-21: 15% della retribuzione lorda del lavoro notturno e dello straordinario festivo, 1 gennaio - 30 settembre 2026 | core | net | native | decided | decision | nessuno | nessuna | attuato | nessuna regola inclusa |
| `sunday_holiday` | Festività cadente di domenica (L. 260/1949 art. 5 per le festività civili; la clausola del CCNL per le altre): un'ulteriore quota giornaliera della retribuzione | core | gross | native | decided | decision | nessuno | nessuna | attuato | nessuna regola inclusa |
| `withholding_shortfall` | Ritenute non capienti riportate ai cedolini successivi | core | net | native | decided | decision | nessuno | nessuna | attuato | nessuna regola inclusa |
| `shortfall_deferral` | Differimento scritto dell'IRPEF incapiente del conguaglio con interessi 0,50% mensile (art. 23 c. 3 DPR 600/1973) | core | net | native | decided | decision | nessuno | nessuna | attuato | nessuna regola inclusa |
| `foreign_tax_credit` | Credito imposte estere art. 165 TUIR al conguaglio, anche per redditi esteri di anni precedenti (c. 7) | core | net | native | decided | decision | nessuno | nessuna | attuato | nessuna regola inclusa |
| `addizionale_regionale` | Addizionale regionale IRPEF | core | net | native | decided | decision | `facts.regione` | nessuna | semplificato | 1 / 0 / 1 / 0 |
| `addizionale_comunale` | Addizionale comunale IRPEF | core | net | native | decided | decision | `facts.comune_belfiore` | nessuna | semplificato | 0 / 1 / 1 / 0 |
| `family_deductions` | Detrazioni familiari a carico (Art. 12 TUIR) | core | net | native | decided | decision | `facts.family_composition`, `current_year` | children, other_dependants, sole_parent_first_child, spouse, spouse_increase_bands | semplificato | 4 / 0 / 4 / 0 |
| `art15_deductions` | Detrazioni art. 15 TUIR al conguaglio per gli oneri trattenuti o erogati dal datore (art. 23 c. 3 DPR 600/1973): spese sanitarie e premi assicurativi | core | net | native | decided | decision | `current_year.art15_expenses` | nessuna | attuato | nessuna regola inclusa |
| `overtime` | Lavoro straordinario e supplementare | scenario | work_rules | caller_supplied | event | event | nessuno | ccnl_band_multiplier, caller_multiplier | fornito dal chiamante | 1136 / 199 / 0 / 0 |
| `night_work` | Lavoro notturno | scenario | work_rules | caller_supplied | event | event | nessuno | nessuna | fornito dal chiamante | 380 / 12 / 0 / 0 |
| `holiday_work` | Lavoro festivo | scenario | work_rules | caller_supplied | event | event | nessuno | nessuna | fornito dal chiamante | 825 / 129 / 0 / 0 |
| `shift_work` | Lavoro a turni | scenario | work_rules | caller_supplied | event | event | nessuno | nessuna | fornito dal chiamante | 406 / 102 / 0 / 0 |
| `standby` | Reperibilità (importi del CCNL per livello) | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `absence` | Assenze ingiustificate | scenario | work_rules | caller_supplied | event | event | nessuno | nessuna | fornito dal chiamante | 138 / 0 / 0 / 0 |
| `leave` | Ferie, ROL ed ex festività godute e permessi di studio: retribuiti nella paga del mese; le prime scalano il saldo maturato, i secondi si verificano sul monte ore del CCNL | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | 135 / 56 / 0 / 0 |
| `sickness` | Malattia: episodi su più periodi, carenza, fasce INPS e integrazione CCNL | scenario | work_rules | native | event | event | nessuno | multi_period_episode, inps_bands_and_carenza, ccnl_tiers | attuato | 180 / 111 / 0 / 0 |
| `fringe_benefit` | Fringe benefit (informativo) | scenario | work_rules | native | event | event | nessuno | nessuna | semplificato | 0 / 1 / 1 / 0 |
| `travel_allowance` | Indennità di trasferta (importo giornaliero dal chiamante, quota esente art. 51 c. 5 TUIR) | scenario | work_rules | caller_supplied | event | event | nessuno | nessuna | fornito dal chiamante | nessuna regola inclusa |
| `welfare` | Welfare aziendale (informativo) | scenario | work_rules | native | event | event | nessuno | nessuna | attuato | nessuna regola inclusa |
| `bonus_pdr` | Premio di risultato PDR (informativo) | core | net | native | decided | decision | nessuno | nessuna | semplificato | 0 / 1 / 1 / 0 |
| `rinnovo_substitute_tax` | Imposta sostitutiva aumenti da rinnovo L. 199/2025 art. 1 c. 7 | core | net | native | decided | decision | `prior_year` | nessuna | semplificato | 0 / 1 / 1 / 0 |
| `notte_festivi_turni_substitute_tax` | Imposta sostitutiva notturno, festivo e turni L. 199/2025 art. 1 cc. 10-11 | core | net | native | decided | decision | `prior_year` | nessuna | semplificato | 0 / 1 / 1 / 0 |
| `nurse_overtime_substitute_tax` | Imposta sostitutiva straordinari infermieri L. 207/2024 art. 1 c. 354 e L. 199/2025 art. 1 cc. 944-945 | core | net | native | decided | decision | `employment.private_nurse_overtime` | nessuna | attuato | nessuna regola inclusa |
| `bilateral_funds` | Fondi bilaterali (importi dal chiamante) | scenario | work_rules | caller_supplied | event | event | nessuno | nessuna | fornito dal chiamante | nessuna regola inclusa |
| `contractual_funds` | Fondi sanitari e bilaterali del CCNL, o l'elemento distinto dovuto al lavoratore in loro vece | core | net | native | decided | decision | `employer.contractual_funds` | nessuna | verificato | 175 / 0 / 0 / 0 |
| `pension_fund_contribution` | Previdenza complementare CCNL su adesione e contributo contrattuale | core | net | native | decided | decision | `employment.pension_fund` | ccnl_fund_on_enrolment, ccnl_contractual_contribution | semplificato | 293 / 125 / 10 / 0 |
| `assistance_contribution` | Contributi di assistenza contrattuale per ora retribuita (Cas.Sa.Colf, lavoro domestico) | core | net | native | decided | decision | `facts.contributable_hours` | nessuna | verificato | 3 / 0 / 0 / 0 |

Per le righe di ogni contratto, vedi l'[indice dei contratti](register/index.md#tabella).
