# Glossario

Qui trovi i termini della busta paga e i concetti usati dal motore. Consultalo quando leggi un input, un risultato o uno stato persistito.

## Termini della busta paga { #italian-payroll-terms }

| Termine | Cosa indica | Nel motore |
|---|---|---|
| Paga base (minimo tabellare) | Minimo mensile del livello CCNL | Voce `base_salary_earning`, totale `base_salary` |
| Superminimo | Retribuzione pattuita oltre il minimo | `Employment.individual_elements` |
| Scatti di anzianità | Aumenti CCNL per anzianità di servizio | `Employment.seniority`, voce `seniority_earning` |
| Quadri, impiegati, operai | Categorie che modificano aliquote INPS e alcune regole CCNL | `Employment.category` (`WorkerCategory`) |
| Tredicesima, quattordicesima | Mensilità aggiuntive | Esecuzioni `PayrollRun.thirteenth`, `.fourteenth` |
| Straordinari | Ore oltre l'orario, con maggiorazione CCNL | `OvertimeEvent` |
| Ferie, permessi, ex festività | Ferie annuali, ore di permesso retribuito e ore per festività soppresse | `LeaveTakenEvent`, saldi nello stato |
| Malattia | Indennità INPS e integrazione del datore | `SickLeaveEvent`, `SicknessEpisode` |
| Maternità | Congedo e indennità INPS | `MaternityLeaveEvent` |
| Infortunio | Indennità INAIL e integrazione CCNL | `WorkInjuryEvent`; per i premi INAIL ordinari serve `EmployerProfile.inail_rate` se il settore non dà l'aliquota |
| Una tantum | Somma del rinnovo CCNL | `una_tantum` nei dati CCNL come arretrati dei mesi coperti; se manca nei dati, la passa chi chiama come evento |
| Arretrati | Somme di periodi passati, a tassazione separata se di anni precedenti | `ArrearsEvent` |
| Premio di risultato | Premio di accordo di secondo livello, con imposta sostitutiva | `BonusEvent` di tipo `productivity_bonus` |
| TFR | Somma maturata ogni mese e liquidata alla fine del rapporto | Totale `tfr`, `TerminationTFREvent` |
| Previdenza complementare | Fondo pensione, come Fon.Te. o Cometa | `Employment.pension_fund` (`PensionFundEnrolment`) |
| Enti bilaterali, fondi sanitari | Fondi previsti dal CCNL; quelli sanitari esterni al CCNL non sono calcolati | `EmployerProfile.contractual_funds` |
| Conguaglio | Ricalcolo di IRPEF e crediti a fine anno o rapporto | Ultima scadenza delle trattenute dell'anno |
| Addizionali regionale e comunale | Imposte locali sull'IRPEF | `PeriodFacts.regione`, `comune_belfiore` |
| Detrazioni (art. 12, 13 TUIR) | Per familiari a carico e lavoro dipendente | `PeriodFacts.family_composition`, regole annuali dell'art. 13 |
| Trattamento integrativo | Credito fino a 1.200 € annui per redditi bassi | Credito `trattamento_integrativo` |
| Convivente | Lavoratore domestico che vive presso il datore | CCNL `lavoro-domestico-convivente` |
| CNEL, ARAN | Archivio nazionale dei CCNL e agenzia che firma quelli pubblici | `ContractSummary.cnel_code` |
| UniEmens, F24, CU | Denuncia INPS mensile, modello di versamento, certificazione annuale | Non prodotti; `remittance_summary()` dà gli importi F24 per codice tributo |

## Termini del motore { #engine-terms }

### Lordo { #gross-lordo }

Somma delle voci monetarie del periodo prima delle trattenute: minimo, scatti, indennità, straordinari, maggiorazioni notturne e festive, premi e arretrati da rinnovo. Esclude benefici non monetari e costi solo del datore. `period_gross = CASH_EARNINGS ledger total`.

### Retribuzione monetaria { #cash-netto-monetario-in-entrata }

Per le voci pagate al lavoratore coincide con il lordo. Fringe benefit e welfare non entrano mai nelle voci monetarie, anche se imponibili.

### Imponibile fiscale { #taxable-imponibile-fiscale }

Base di IRPEF e addizionali. La proiezione annua somma imponibile già maturato, esecuzione corrente e lordo ricorrente delle scadenze future, meno i contributi INPS del lavoratore relativi a quelle scadenze. Nell'ultima scadenza usa l'imponibile definitivo. La proiezione misura le detrazioni annue; prima del conguaglio trattieni l'IRPEF sull'imponibile del singolo periodo, secondo il [piano delle ritenute](#withholding-schedule-piano-delle-ritenute). I benefici non monetari possono diventare imponibili oltre la [soglia fringe benefit](#fringe-benefit-decision-decisione-sul-fringe-benefit).

### Trattenuta { #withheld-ritenuta }

IRPEF effettivamente tolta dal netto del periodo, incassata dal datore. Non è il debito annuo. `withheld = ORDINARY_TAX ledger total for the period`.

### Debito fiscale annuo stimato { #liability-debito-fiscale-annuo-stimato }

IRPEF stimata: `irpef_gross_annual − work_income_deduction − family_deductions − credits`. Può differire dall'imposta definitiva a fine anno o alla cessazione.

### Maturazione { #accrual-maturazione-competenza }

Registra un diritto o un debito nel periodo di competenza, anche se pagato dopo. TFR, mensilità aggiuntive e ferie maturano a ogni periodo. Usa `TFR_ACCRUAL ledger account`; `ExtraMonthAccrual` segue i ratei. Leggi [Stato del cedolino](../engine/payroll-state.md) per riporto e pagamento.

### Liquidazione { #settlement-liquidazione-pagamento-conguaglio }

Pagamento che estingue un debito maturato: TFR alla cessazione, mensilità aggiuntive nel mese previsto dal CCNL, di solito novembre o dicembre. Il conguaglio IRPEF chiude a fine anno o rapporto la differenza tra debito e trattenuto progressivo. Usa `TFR_SETTLEMENT ledger account`.

### Mensilità equivalenti { #extra-month-entitlement-mensilità-equivalenti }

Retribuzione annua equivalente a 12 mesi ordinari più mensilità aggiuntive anche frazionarie: 13.5 significa tredicesima intera e metà quattordicesima. Non conta i cedolini. Leggi `parameters.additional_months` nel CCNL: `ExtraMonthEntitlement`, `WorkCalendar.entitlement`.

### Numero di cedolini { #payroll-run-count-numero-di-cedolini }

12 esecuzioni ordinarie più una per ogni mensilità aggiuntiva, anche parziale. Con 13.5 mensilità equivalenti ottieni 14 esecuzioni: `PayrollRunCount`, `PayrollSchedule.run_count`.

### Piano delle ritenute { #withholding-schedule-piano-delle-ritenute }

Una scadenza IRPEF per ogni pagamento nell'anno fiscale, indipendentemente dalla competenza (art. 51 c. 1 TUIR). Prima dell'ultima, trattieni sul periodo pagato (art. 23 c. 2 DPR 600/1973) con detrazioni calcolate sulla proiezione annua. Il pagamento che chiude tutte le scadenze, identificato dai pagamenti già chiusi, fa il conguaglio sull'imponibile definitivo (art. 23 c. 3). Addizionali e somma esente si dividono per scadenza; il conguaglio determina la somma esente dovuta e recupera l'eccedenza (L. 207/2024 art. 1 c. 7). Non ricavare le scadenze dalle mensilità equivalenti. `WithholdingSchedule`, `WithholdingSlot`, `WithholdingPosition`, `TaxCashState.conguaglio`.

### Anno di competenza e anno fiscale { #competence-year-and-tax-year-anno-di-competenza-e-periodo-dimposta }

Il primo genera esecuzioni ordinarie e aggiuntive; il secondo raccoglie i pagamenti. Dicembre pagato entro il 12 gennaio appartiene all'anno fiscale di competenza (cassa allargata), se pagato dopo appartiene al successivo. I contributi INPS seguono la competenza (INPS circ. 237/2016). `CompetenceYearPlan`, `TaxYearPlan`, `PaymentId`, `InpsBaseYtd`.

### Deroga al calendario { #calendar-override-deroga-al-calendario }

Sostituisce il calendario CCNL con motivo e nota. `PAYMENT_MONTH` sposta il pagamento della mensilità aggiuntiva e la fine della sua finestra di maturazione di 12 mesi, senza cambiare il diritto. `MORE_FAVOURABLE_TREATMENT` registra un accordo migliorativo (art. 2077 c.c.). Nessun motivo permette di sopprimere o ridurre una mensilità prevista. `CalendarOverride`, `CalendarOverrideReason`, `CompetenceYearResult.calendar`.

### Stato del calcolo { #calculation-status-stato-del-calcolo }

Gradi dal meno al più grave: `final`, `provisional`, `incomplete`, `rejected`. Per l'esecuzione vale il peggiore fra anomalie e decisioni, oppure `final` se assenti. Per l'anno vale il peggiore delle esecuzioni. Un dato normativo ignoto impedisce `final`. È l'asse di calcolo dell'affidabilità: `CalculationStatus`, `ResultAssurance.calculation`.

### Affidabilità del risultato { #result-assurance-affidabilità-del-risultato }

Dice se puoi pagare gli importi. Combina calcolo, copertura, prove e insiemi di regole letti. Elenca i blocchi: anomalie, decisioni non definitive, dati mancanti, funzioni non calcolate, regole `assumed` o `missing` nel bundle, regole fornite da chi chiama e limiti aperti del modello con impatto monetario. Pagabile solo senza blocchi. `ResultAssurance`, `ResultBlocker`, `BlockerCode`, `PeriodResult.is_payable`, `CompetenceYearResult.is_payable`.

### Anomalia di calcolo { #calculation-issue-anomalia-di-calcolo }

Condizione che peggiora lo stato: ha un `code` stabile in minuscolo con trattini bassi, per esempio `regional_surtax_unknown`, un messaggio, lo stato conseguente e, se presente, la fonte normativa. `CalculationIssue`, `PeriodResult.issues`.

### Decisione di calcolo { #calculation-decision-decisione-di-calcolo }

Registra per una funzione stato, `reason_code` stabile, input normalizzati, regola e versione, fonte normativa e importo (`None` se ignoto). Anche se nulla è dovuto prende una decisione, per esempio 0 con `income_above_upper_threshold`. Dalle decisioni nasce la traccia delle funzioni. `CalculationDecision`, `PeriodResult.decisions`, `CompetenceYearResult.decisions`.

### Traccia delle funzioni { #capability-trace-traccia-di-esecuzione }

Descrive cosa ha davvero eseguito ogni funzione del registro, non cosa chiede l'input: calcolata, parziale, irrisolta, saltata o non applicabile. Una decisione `final` la rende calcolata, `provisional` parziale, `incomplete` o `rejected` irrisolta. Una funzione legata a eventi è calcolata solo se il gestore ha registrato un importo non nullo o una decisione. Il rapporto segnala funzioni applicabili con traccia insufficiente: non supportate, irrisolte, con risultato parziale o implementazione parziale eseguita. `DecisionTrace`, `TraceState`, `CapabilityReport`, `CapabilityGapKind`.

### Decisione sulla categoria { #worker-category-decision-decisione-sulla-categoria }

Registra la categoria usata per paga e contributi: `declared` nel rapporto oppure `fixed_by_level` se il livello ammette una sola categoria. Nessuna decisione se non si applica alcuna categoria. `CalculationDecision`, `WorkerCategory`.

### Decisione sui crediti fiscali { #tax-credit-decision-decisione-sulle-detrazioni }

Per `ulteriore_detrazione_lavoro` o `trattamento_integrativo` registra diritto annuo e ramo della regola, per esempio `full_amount`, `tapered_amount`, `deductions_not_above_irpef`. Vale per ogni esecuzione in un anno fiscale in cui il credito è previsto. `CalculationDecision`, `CreditOutcome`.

### Reddito complessivo { #reddito-complessivo-current-year-income }

Per le detrazioni familiari dell'art. 12 TUIR somma reddito di lavoro proiettato e `CurrentYearTaxFacts.external_income`: altri datori e altri redditi, esclusa l'abitazione principale (c. 4-bis). Senza `CurrentYearTaxFacts` dell'anno fiscale è ignoto, non zero; se un familiare dà diritto alla detrazione, `family_deductions` decide `required_fact_missing`. Leggi [Detrazioni familiari](../engine/fiscal-adjustments.md#family-deductions-art-12-tuir).

### Decisione sulle addizionali { #surtax-decision-decisione-sulle-addizionali }

La `CalculationDecision` per `addizionale_regionale` o `addizionale_comunale` distingue:

| Esito | Stato e importo |
|---|---|
| `determined_at_conguaglio` | Prima del conguaglio, `final`, 0 |
| `no_irpef_due`, `below_exemption_threshold` | Non dovuta, `final`, 0 |
| `table_applied`, `prior_year_rates_in_force` | Tabella applicata, `final` |
| `prior_year_rates_applied`, `dependent_provisions_not_applied`, `specific_exemptions_not_applied` | Tabella applicata, `provisional` |
| `table_unknown` | Codice valido senza riga, `incomplete`, `None`; anomalia `regional_surtax_unknown` o `municipal_surtax_unknown` |
| `residence_unknown` | `regione` o `comune_belfiore` non indicato durante una trattenuta: `incomplete`, `None`, `inputs["fact"]` nomina il dato; non è «non applicabile» |

La Regione usa ISO 3166-2:IT (`IT-45`); le province autonome usano `IT-BZ` e `IT-TN`. Un codice malformato è input invalido, non tabella ignota. `CalculationDecision`, `REGION_CODES`, `PeriodFacts.regione`, `PeriodFacts.comune_belfiore`.

### Decisione sul fringe benefit { #fringe-benefit-decision-decisione-sul-fringe-benefit }

La `CalculationDecision` (`fringe_benefit`) riguarda un `FringeEvent`. Negli anni fiscali 2025-2027 la soglia annua è 1.000 €, oppure 2.000 € se un figlio in `PeriodFacts.family_composition` rispetta il limite di reddito personale dell'art. 12 c. 2 TUIR (L. 207/2024 art. 1 cc. 390-391, deroga all'art. 51 c. 3 TUIR). Se il totale annuo supera la soglia, tutto l'importo, non solo l'eccedenza, diventa imponibile IRPEF e INPS (AdE circ. 4/E del 16 maggio 2025, par. 2.7).

| Motivo | Effetto |
|---|---|
| `within_threshold` | Importo imponibile 0 |
| `above_threshold` | Beneficio imponibile |
| `above_threshold_retroactive` | Il superamento rende imponibili anche le somme prima esenti dell'anno |

Gli input sono `threshold_annual`, `dependent_children` (`true`, `false`, `unknown`), `ytd_before`, `ytd_total`, `taxed_before`, `retroactive_amount`. L'importo deciso è l'imponibile del beneficio. `FringeBenefitItem` riporta `threshold_annual`, `ytd_total` e `taxable_amount`. `CalculationDecision`, `FringeEvent`, `FringeBenefitItem`, `FringeYtd`.

### Regime di imposta sostitutiva { #preferential-tax-regime-regime-di-imposta-sostitutiva }

Un'aliquota fissa sostituisce IRPEF e addizionali sulle voci ammesse negli anni previsti, entro un eventuale tetto annuo. I requisiti possono riguardare reddito da lavoro dell'anno precedente entro la soglia, settore, attività del datore, data di firma dell'accordo e assenza di rinuncia scritta. Parametri e fonte normativa sono nel bundle fiscale; dichiara i dati del lavoratore nell'input. `PreferentialTaxRegime`, `PriorYearTaxFacts`, `EmploymentSector`, `EmployerActivity`.

### Plafond annuo del regime agevolato { #regime-cap-account-plafond-annuo-del-regime-agevolato }

Registra quanto del tetto annuo è già stato tassato con aliquota sostitutiva. Per maggiorazioni notturne, festive e per turni (L. 199/2025 art. 1 cc. 10-11, tetto 1.500 €) resta nello stato fiscale fra le esecuzioni dell'anno. Solo la parte residua ha imposta sostitutiva; l'eccedenza è reddito ordinario. Riparte nel nuovo anno fiscale. `RegimeCapAccount`, `PeriodState.cash.work_time_regime`.

### Progressivi di cassa dell'anno fiscale { #tax-cash-state-progressivi-di-cassa-dellanno-fiscale }

Conservano pagamenti, contatore e scadenze delle trattenute, progressivi di retribuzione, fringe, imposta trattenuta, trattamento integrativo, somma esente e tetto dei regimi, più obblighi riportati. Contano tutti i pagamenti nell'anno, senza massimo e indipendentemente dalla competenza (art. 51 c. 1 TUIR). I totali non sono negativi. Pagamenti e conti ripartono da zero nel nuovo anno. `TaxCashState`, `PeriodState.cash`.

### Stato delle competenze { #accrual-state-competenze-maturate-del-rapporto }

Conserva i mesi e le mensilità aggiuntive di competenza già chiusi nel rapporto, anche se pagati in un altro anno fiscale. Ogni esecuzione si chiude una volta: al massimo 12 mesi ordinari per anno di competenza. Lo stato passa invariato al nuovo anno. `EmploymentAccrualState`, `PeriodState.accrual`.

### Identificativo del cedolino { #payroll-run-id-identificativo-del-cedolino }

Anno, mese e tipo: `"2026-12-thirteenth"`. Nell'anno di competenza ogni esecuzione chiude una volta, in ordine di pagamento. Le esecuzioni di rettifica e quelle di anni di competenza diversi non seguono tale ordine. `PayrollRunId`, `PayrollRun.identifier`, `EmploymentAccrualState.competence_runs`.

### Identificativo del pagamento { #payment-id-identificativo-del-pagamento }

Esecuzione e data di pagamento: `"2026-12-regular@2027-01-13"`. La data sceglie l'anno fiscale; ogni pagamento chiude una volta, senza duplicare i tentativi ripetuti. `PaymentId`, `TaxCashState.payments`.

### Conto del credito d'imposta { #credit-account-conto-del-credito-dimposta }

Registra un credito pagato nel cedolino anche in eccesso: riconosciuto, recuperato, diritto aggiornato, motivo dell'ultima decisione e residuo da recuperare. Serve per trattamento integrativo e somma esente; il piano di recupero è negli obblighi del rapporto. Non serve per il tetto di un regime, che limita l'uso e non si recupera. `CreditAccount`, `TrattamentoAccount`, `SommaEsenteAccount`.

### Obblighi del rapporto { #employment-obligations-obbligazioni-del-rapporto }

Debiti e crediti che passano da un'esecuzione all'altra oltre l'anno fiscale di origine. Comprendono rate di recupero del trattamento integrativo (D.L. 3/2020 art. 1 c. 3) e della somma esente (L. 207/2024 art. 1 c. 7), legate al credito e all'anno del conguaglio. Comprendono addizionale regionale e saldo comunale dell'anno, più acconto comunale successivo, determinati al conguaglio e trattenuti a rate l'anno dopo (D.Lgs. 446/1997 art. 50 c. 4; D.Lgs. 360/1998 art. 1 c. 5). Le rate pagate dopo non entrano nel conto del credito del nuovo anno. `EmploymentObligations`, `RecoveryObligation`, `SurtaxObligation`, `TaxCashState.obligations`.

### Chiusura dell'anno fiscale { #year-close-chiusura-dellanno-fiscale }

Dopo l'ultima esecuzione dell'anno N, apre N+1 con progressivi di cassa nuovi e obblighi e competenze riportati. Rifiuta la chiusura se resta aperta una scadenza di trattenuta di N. `close_tax_year`, `PayrollEngine.close_tax_year`.

### Progressivi di subentro { #opening-balances-progressivi-di-subentro }

Totali dell'anno e recuperi in corso forniti dal precedente gestore paghe; il motore li valida e li trasforma nello stato della prima esecuzione. `OpeningBalances`.

### Spettanza del regime agevolato { #regime-eligibility-spettanza-del-regime-agevolato }

Per ogni voce: `eligible` applica l'aliquota sostitutiva fino al tetto e quella ordinaria sull'eccesso; `ineligible` applica quella ordinaria; `unknown` per dato richiesto mancante applica quella ordinaria e segnala un'anomalia provvisoria. Una esclusione certa prevale sul dato mancante. La decisione ha un `reason_code` stabile, come `prior_income_above_ceiling`. `RegimeEligibility`, `assess_regime`.

---

## Invarianti di riconciliazione { #reconciliation-invariants }

Dopo ogni periodo `reconcile()` in `src/italian_payroll_engine/reconciliation/validators.py` verifica le condizioni seguenti. Se una fallisce, `calculate_period` solleva `DataIntegrityError` con ogni violazione come `[code] message`; il codice è l'`invariant_id` stabile. Prima del calcolo input che non possono produrre cedolino causano `InvalidInputError` (tipo errato, esecuzione ordinaria fuori rapporto, assenze oltre la paga) o `OutOfScopeError` (assenze che lasciano meno paga delle trattenute dovute).

| Codice | Cosa controlla |
|---|---|
| `pay_item_posted` | Ogni voce retributiva ha almeno una registrazione contabile. |
| `earning_contribution_exclusive` | Nessuna voce registra insieme `CASH_EARNINGS` e `EMPLOYEE_CONTRIBUTIONS`. |
| `net_identity` | `CASH_EARNINGS + CREDITS + TAX_REFUNDS + SURTAX_REFUNDS + CREDIT_RECOVERY_SHORTFALL + TFR_SETTLEMENT - CREDIT_RECOVERIES - EMPLOYEE_CONTRIBUTIONS - BILATERAL_FUND_EMPLOYEE - PENSION_FUND_EMPLOYEE - EMPLOYEE_DEDUCTIONS - SUBSTITUTE_TAX - ORDINARY_TAX - SURTAX - SEPARATE_TAX - PERSONAL_WITHHOLDINGS = period_net` |
| `employer_cost_identity` | `CASH_EARNINGS - EMPLOYEE_DEDUCTIONS + NON_CASH_BENEFITS + EMPLOYER_CONTRIBUTIONS + BILATERAL_FUND_EMPLOYER + TFR_ACCRUAL + PENSION_FUND_EMPLOYER + PENSION_FUND_TFR + TFR_TREASURY_FUND = period_employer_cost` |
| `gross_identity` | `CASH_EARNINGS = period_gross` |
| `ledger_entry_unique` | Gli identificativi delle registrazioni sono unici nell'esecuzione. |
| `irpef_withheld_continuity` | IRPEF trattenuta progressiva finale = iniziale + `ORDINARY_TAX` meno `TAX_REFUNDS`. |
| `gross_non_negative` | `period_gross >= 0` |
| `employee_deduction_non_negative` | Ogni `EMPLOYEE_DEDUCTIONS` e `PERSONAL_WITHHOLDINGS` è `>= 0`. |
| `substitute_tax_non_negative`, `ordinary_tax_non_negative` | Ogni `SUBSTITUTE_TAX` e `ORDINARY_TAX` è `>= 0`; rimborsi in `TAX_REFUNDS`. |
| `employee_contribution_non_negative`, `employer_contribution_non_negative` | Ogni `EMPLOYEE_CONTRIBUTIONS` e `EMPLOYER_CONTRIBUTIONS` è `>= 0`; le rettifiche sono movimenti distinti. |
| `credit_non_negative` | Ogni `CREDITS`, `CREDIT_RECOVERIES`, `CREDIT_RECOVERY_SHORTFALL`, `TAX_REFUNDS`, `SURTAX_REFUNDS` è `>= 0`; il credito restituito diventa recupero. |
| `net_pay_non_negative` | `period_net >= 0` |
| `run_counters_advance` | Esecuzione e pagamento entrano una volta nei rispettivi progressivi; il contatore delle trattenute cresce di uno se si usa una scadenza. |
| `ytd_continuity` | Saldo finale = iniziale + importo dell'esecuzione per lordo (`CASH_EARNINGS`), INPS del lavoratore (`EMPLOYEE_CONTRIBUTIONS`), addizionali (`SURTAX` meno `SURTAX_REFUNDS`) e crediti netti di trattamento integrativo e somma esente (`CREDITS` meno `CREDIT_RECOVERIES`). |
| `credit_recovery_bounds` | Ogni conto recupera tra zero e quanto riconosciuto. |
| `carried_recovery_advance` | Il recupero riportato da un altro anno registra la rata successiva e avanza di un passo, oppure registra tutto il residuo all'ultima esecuzione del rapporto. |
| `substitute_tax_plafond` | Il tetto per le maggiorazioni avanza con gli importi ammessi, resta entro il massimo annuo e concorda con `cap_available` delle decisioni; il progressivo PdR avanza con `bonus_pdr` e resta entro il limite PdR. |
| `substitute_tax_eligibility` | `SUBSTITUTE_TAX` registrata coincide con l'imposta delle decisioni su regime e PdR; se la decisione non è `eligible`, nessuna imposta sostitutiva. |
| `amount_has_decision` | Ogni registrazione non nulla ha una decisione di una funzione abilitata a registrarla. |
| `decision_provenance` | Ogni decisione definitiva cita regola e versione. |
| `run_within_employment` | Il mese dell'esecuzione ordinaria comprende almeno un giorno di rapporto. |
| `extra_month_accrual_limit` | I ratei pagati per mensilità aggiuntiva e finestra non superano 12 mesi. |
| `contribution_ceiling` | Se vale il massimale IVS, imponibile IVS dell'esecuzione entro `max(0, massimale - opening INPS base YTD)`. |
| `irpef_annual_reconciliation` | All'ultima scadenza, IRPEF trattenuta progressiva = IRPEF annua lorda meno detrazioni, almeno zero, entro un centesimo; imponibile del calcolo = progressivo finale entro due centesimi di arrotondamento. |
| `remittance_code_consistent` | Ogni registrazione `ORDINARY_TAX`, `SEPARATE_TAX`, `CREDITS` ha un codice tributo ammesso per il suo conto. |

Non si verificano l'imponibile INPS e l'imponibile fiscale progressivi (richiederebbero di ricalcolare l'esecuzione), il passaggio all'imponibile IRPEF della parte ordinaria di una voce a imposta sostitutiva e i ratei aggiuntivi pagati in esecuzioni precedenti (non sono nello stato; `run_within_employment` intercetta l'esecuzione dopo la cessazione).

---

## Nomi delle directory { #directory-names }

Sotto `src/italian_payroll_engine`, `tests`, `scripts` e `demo` usa per le directory solo i nomi elencati. I file prendono il nome dal ruolo tecnico (`docs/engine/architecture.md`). Aggiungi qui un nome prima di usarlo per una directory.

**Concetti**, radici di `src/italian_payroll_engine`: `absence`, `agreement`, `amount`, `apprenticeship`, `assurance`, `balance`, `bundle`, `calendar`, `capability`, `catalog`, `codec`, `collection`, `comparison`, `compensation`, `contribution`, `decision`, `default`, `employer`, `employment`, `end_of_service`, `event`, `extra_month`, `family`, `fund`, `interchange`, `irpef`, `knowledge`, `leave`, `ledger`, `limitation`, `pay_item`, `pension_fund`, `period`, `provenance`, `reconciliation`, `regime`, `run`, `sector`, `seniority`, `severance`, `sickness`, `surtax`, `tax_credit`, `termination`, `variable_pay`, `withholding`, `working_time`, `year`.

**Sottodomini**: `account`, `accrual`, `additional_ivs`, `agent`, `allocation`, `amount`, `applicability`, `arrears`, `ascendant`, `assistance`, `attribution`, `base`, `benefit`, `calendar`, `cap`, `cash`, `category`, `ceiling`, `change`, `child`, `cigs`, `closing`, `competence`, `computation`, `conguaglio`, `context`, `contractual`, `conversion`, `coverage`, `cumulation`, `day`, `declaration`, `deduction`, `deferral`, `domestic`, `element`, `eligibility`, `enam`, `enrolment`, `entitlement`, `extraction`, `fact`, `fis`, `fixed_term`, `foreign`, `gap`, `headcount`, `health`, `hourly`, `indemnity`, `individual`, `input`, `insured`, `insured_group`, `integration`, `issue`, `jurisdiction`, `ladder`, `lifecycle`, `line`, `liquidation`, `metadata`, `minimum`, `minimum_base`, `month`, `naspi`, `net`, `obligation`, `opening`, `other_employment`, `other_income`, `override`, `overtime`, `pay`, `payment`, `payslip`, `permit`, `persistence`, `plan`, `posting`, `progress`, `proration`, `provider`, `provincial_element`, `provision`, `public`, `qualification`, `raccordo`, `rate`, `raw`, `recovery`, `registry`, `relief`, `remittance`, `renewal_minimum`, `repricing`, `request`, `requirement`, `residence`, `result`, `revaluation`, `review`, `rounding`, `rule`, `rule_source`, `ruleset`, `schedule`, `second_level`, `sector`, `selection`, `separate`, `sequence`, `settlement`, `sick_pay_supplement`, `sign`, `solidarity`, `somma_esente`, `source`, `spell`, `spouse`, `stage`, `standard`, `standby`, `statute`, `step`, `supplement`, `support`, `table`, `tax`, `tax_year`, `taxable`, `term`, `time`, `total`, `totals`, `trace`, `transition`, `trattamento_integrativo`, `travel`, `treatment`, `tree`, `ulteriore_detrazione`, `validity`, `voce`, `work_deduction`, `zone`.

**Temi di test**, per `tests/knowledge`, `tests/integration`, elencati in `scripts/quality/test_tree/check.py`: `afam`, `boundary`, `earned`, `fasce`, `promotion`.

**Operazioni** in `scripts`: `architecture`, `baseline`, `capability_matrix`, `contract_example`, `contract_page`, `coverage_matrix`, `distribution`, `documentation`, `dossier`, `evidence`, `fiscal`, `label`, `manifest`, `mutation`, `provenance`, `quality`, `readiness`, `reference_case`, `replay`, `review_plan`, `smoke`, `staleness`, `statutory`, `test_tree`, `trust_count`, `validation_matrix`, `validation_packet`.

---

## Errori da evitare { #anti-patterns }

- Non includere fringe benefit e welfare nel lordo monetario: sono `NON_CASH` o `EXEMPT`, mai `CASH_EARNINGS`.
- Non confondere trattenuta del periodo e debito annuo: cambiano con i progressivi e il conguaglio.
- Non dividere il totale annuo per 12: calcola ogni periodo autonomamente.
- Non usare `max(0, liability − withheld)` per bloccare i rimborsi: il conguaglio può essere negativo e dare un credito al lavoratore.
