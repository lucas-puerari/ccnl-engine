# Glossario

Cerca un termine della busta paga o dell’API. CCNL significa contratto collettivo nazionale di lavoro. Per esempio, `PaymentId` distingue il mese lavorato dalla data del pagamento.

```python
from italian_payroll_engine.inputs import PaymentId

payment = PaymentId.parse("2026-12-regular@2027-01-13")
print(payment.run_id, payment.payment_date)
```

Risultato:

```text
2026-12-regular 2027-01-13
```

## Termini della busta paga { #italian-payroll-terms }

- **INPS, INAIL, IRPEF, TUIR:** l’ente di previdenza; l’assicurazione contro gli infortuni sul lavoro; l’imposta sul reddito delle persone fisiche; il testo unico delle imposte sui redditi.
- **Paga base (minimo tabellare):** minimo mensile del livello CCNL (Voce `base_salary_earning`, totale `base_salary`).
- **Superminimo:** retribuzione pattuita oltre il minimo (`Employment.individual_elements`).
- **Scatti di anzianità:** aumenti CCNL per anzianità di servizio (`Employment.seniority`, voce `seniority_earning`).
- **Quadri, impiegati, operai:** categorie che modificano contributi e paga (`Employment.category` (`WorkerCategory`)).
- **Tredicesima, quattordicesima:** mensilità aggiuntive (Esecuzioni `PayrollRun.thirteenth`, `.fourteenth`).
- **Straordinari:** ore oltre l'orario, con maggiorazione CCNL (`OvertimeEvent`).
- **Ferie, permessi, ex festività:** ferie annuali, ore di permesso retribuito e ore per festività soppresse (`LeaveTakenEvent`, saldi nello stato).
- **Malattia:** indennità INPS e integrazione del datore (`SickLeaveEvent`, `SicknessEpisode`).
- **Maternità:** congedo e indennità INPS (`MaternityLeaveEvent`).
- **Infortunio:** indennità INAIL e integrazione CCNL (`WorkInjuryEvent`).
- **Una tantum:** somma del rinnovo CCNL (`una_tantum` nei dati CCNL oppure evento se manca nei dati).
- **Arretrati:** somme di periodi passati, a tassazione separata se di anni precedenti (`ArrearsEvent`).
- **Premio di risultato:** premio di accordo di secondo livello, con possibile imposta sostitutiva (`BonusEvent` di tipo `productivity_bonus`).
- **TFR (trattamento di fine rapporto):** somma maturata ogni mese e liquidata alla fine del rapporto (Totale `tfr`, `TerminationTFREvent`).
- **Previdenza complementare:** fondo pensione (`Employment.pension_fund` (`PensionFundEnrolment`)).
- **Enti bilaterali, fondi sanitari:** fondi previsti dal CCNL; quelli sanitari esterni al CCNL non sono calcolati (`EmployerProfile.contractual_funds`).
- **Conguaglio:** ricalcolo di IRPEF e crediti a fine anno o rapporto (Ultima scadenza delle ritenute).
- **Addizionali regionale e comunale:** imposte locali sull'IRPEF (`PeriodFacts.regione`, `comune_belfiore`).
- **Detrazioni (art. 12, 13 TUIR):** per familiari a carico e lavoro dipendente (`PeriodFacts.family_composition`, regole annue).
- **Trattamento integrativo:** credito fino a 1.200 € annui per redditi bassi (Credito `trattamento_integrativo`).
- **Convivente:** lavoratore domestico che vive presso il datore (CCNL `lavoro-domestico-convivente`).
- **CNEL, ARAN:** archivio nazionale dei CCNL e agenzia che firma quelli pubblici (`ContractSummary.cnel_code`).
- **UniEmens, F24, CU:** denuncia INPS, modello di versamento e certificazione annuale (Non prodotti; `remittance_summary()` dà gli importi F24 per codice tributo).

## Termini del motore { #engine-terms }

### Esecuzione { #run-esecuzione }

Il calcolo di un cedolino (`PayrollRun`): il mese ordinario, la tredicesima, la quattordicesima, una rettifica o la cessazione.

### Lordo { #gross-lordo }

Paga monetaria prima delle trattenute (`period_gross`), uguale al totale `CASH_EARNINGS`. Esclude benefici non monetari e costi a carico del solo datore.

### Retribuzione monetaria { #cash-netto-monetario-in-entrata }

Somma delle voci in denaro, prima delle trattenute. Fringe benefit e welfare restano fuori anche se imponibili.

### Imponibile fiscale { #taxable-imponibile-fiscale }

Base su cui calcoli [IRPEF e addizionali](../engine/fiscal.md). La proiezione annua serve a calcolare le detrazioni; il conguaglio usa il dato definitivo.

### Trattenuta { #withheld-ritenuta }

Imposta effettivamente tolta dalla paga del periodo. Non coincide con il debito annuo.

### Debito fiscale annuo stimato { #liability-debito-fiscale-annuo-stimato }

IRPEF annua stimata al netto di detrazioni e crediti. Può cambiare al conguaglio.

### Maturazione { #accrual-maturazione-competenza }

Un diritto o debito nasce nel periodo di competenza, anche se il pagamento arriva dopo. Vedi [Stato del cedolino](../engine/payroll-state.md).

### Liquidazione { #settlement-liquidazione-pagamento-conguaglio }

Pagamento di un debito maturato, per esempio TFR alla cessazione (`TFR_SETTLEMENT`). Il conguaglio chiude la differenza tra imposta dovuta e già trattenuta.

### Mensilità equivalenti { #extra-month-entitlement-mensilità-equivalenti }

Retribuzione annua espressa in mesi interi: `13.5` significa 12 mesi, tredicesima e metà quattordicesima. Non conta i cedolini.

### Numero di cedolini { #payroll-run-count-numero-di-cedolini }

In un anno intero, 12 cedolini ordinari più uno per ciascuna mensilità aggiuntiva, anche parziale (`PayrollRunCount`).

### Piano delle ritenute { #withholding-schedule-piano-delle-ritenute }

`WithholdingSchedule` conta le scadenze dei pagamenti nell’anno fiscale, non le mensilità equivalenti. Prima dell’ultima scadenza, si trattiene sul periodo; l’ultima fa il [conguaglio](../engine/fiscal.md).

### Anno di competenza e anno fiscale { #competence-year-and-tax-year-anno-di-competenza-e-periodo-dimposta }

La competenza indica quando il lavoro è svolto; l’anno fiscale indica quando è pagato. Dicembre pagato entro il 12 gennaio conta ancora nell’anno fiscale di competenza; l’INPS segue sempre la competenza.

### Deroga al calendario { #calendar-override-deroga-al-calendario }

`CalendarOverride` sposta il mese di pagamento e la finestra della mensilità aggiuntiva, oppure registra un accordo migliorativo. Non può ridurre o sopprimere una mensilità.

### Stato del calcolo { #calculation-status-stato-del-calcolo }

`CalculationStatus` va da `final` a `provisional`, `incomplete` e `rejected`. Vale il peggiore fra problemi e decisioni, o fra esecuzioni per l’anno.

### Affidabilità del risultato { #result-assurance-affidabilità-del-risultato }

`ResultAssurance` descrive calcolo, copertura, prove, regole e pagabilità. Controlla [i blocchi del risultato](../trust/reading-a-result.md) prima di pagare.

### Anomalia di calcolo { #calculation-issue-anomalia-di-calcolo }

`CalculationIssue` spiega che cosa peggiora lo stato del calcolo. Leggi `code` per riconoscere il problema in un programma.

### Decisione di calcolo { #calculation-decision-decisione-di-calcolo }

`CalculationDecision` registra motivo, fatti, regola, versione, fonte, stato e importo (`None` se ignoto). Registra anche uno zero se nulla è dovuto.

### Traccia delle funzioni { #capability-trace-traccia-di-esecuzione }

`DecisionTrace` registra che cosa il motore ha eseguito davvero. `CapabilityReport` segnala le funzioni applicabili con risultato mancante o parziale.

### Decisione sulla categoria { #worker-category-decision-decisione-sulla-categoria }

Indica se il motore usa `Employment.category` (`declared`) o l’unica categoria ammessa dal livello (`fixed_by_level`).

### Decisione sui crediti fiscali { #tax-credit-decision-decisione-sulle-detrazioni }

Indica il diritto annuo e la regola scelta, per esempio per il trattamento integrativo. Vedi [Detrazioni e crediti](../engine/tax-credits.md).

### Reddito complessivo { #reddito-complessivo-current-year-income }

Per le detrazioni familiari somma il reddito proiettato e `CurrentYearTaxFacts.external_income`, senza l’abitazione principale. Senza fatti dichiarati il reddito è ignoto, non zero.

### Decisione sulle addizionali { #surtax-decision-decisione-sulle-addizionali }

Indica se la tabella locale si applica, se l’importo si decide al conguaglio o se manca un dato. Vedi [Decisioni sulle addizionali](../engine/surtax-decisions.md).

### Decisione sul fringe benefit { #fringe-benefit-decision-decisione-sul-fringe-benefit }

Indica se il beneficio supera la soglia annuale, rendendo imponibile tutto il totale e non solo l’eccedenza. Vedi [Fringe benefit](../engine/work-rules-taxed-events.md#fringe-benefits).

### Regime di imposta sostitutiva { #preferential-tax-regime-regime-di-imposta-sostitutiva }

Un’aliquota fissa sostituisce IRPEF e addizionali su alcune voci, per certi anni e a certe condizioni. Vedi [Regimi sostitutivi](../engine/substitute-tax-regimes.md).

### Plafond annuo del regime agevolato { #regime-cap-account-plafond-annuo-del-regime-agevolato }

`RegimeCapAccount` registra quanta parte del tetto agevolato hai usato. L’eccedenza segue il regime ordinario e il conto riparte nel nuovo anno fiscale.

### Progressivi di cassa dell'anno fiscale { #tax-cash-state-progressivi-di-cassa-dellanno-fiscale }

`PeriodState.cash` conserva pagamenti, scadenze e totali riferiti all’anno fiscale. A inizio anno i progressivi tornano a zero, ma gli obblighi restano.

### Stato delle competenze { #accrual-state-competenze-maturate-del-rapporto }

`PeriodState.accrual` conserva i mesi e le mensilità aggiuntive già chiusi per il rapporto. Passa invariato al nuovo anno.

### Identificativo del cedolino { #payroll-run-id-identificativo-del-cedolino }

`PayrollRunId` indica anno, mese e tipo, per esempio `2026-12-thirteenth`. Un’esecuzione di competenza si chiude una volta.

### Identificativo del pagamento { #payment-id-identificativo-del-pagamento }

`PaymentId` associa l’esecuzione alla data di pagamento, che serve a individuare l’anno fiscale. Ogni pagamento si chiude una volta.

### Conto del credito d'imposta { #credit-account-conto-del-credito-dimposta }

`CreditAccount` conserva credito riconosciuto, recuperato, diritto aggiornato, motivo e residuo. Il piano di recupero è tra gli obblighi, non nel tetto di un regime.

### Obblighi del rapporto { #employment-obligations-obbligazioni-del-rapporto }

`EmploymentObligations` conserva debiti, come recuperi e rate delle addizionali, anche oltre l’anno di origine. Le rate riportate non cambiano il conto credito del nuovo anno.

### Chiusura dell'anno fiscale { #year-close-chiusura-dellanno-fiscale }

`PayrollEngine.close_tax_year` apre l’anno dopo, conservando competenze e obblighi. Rifiuta uno stato senza conguaglio completo.

### Progressivi di subentro { #opening-balances-progressivi-di-subentro }

`OpeningBalances` dichiara totali e recuperi del precedente gestore. Il motore li valida e li trasforma nello stato iniziale.

### Spettanza del regime agevolato { #regime-eligibility-spettanza-del-regime-agevolato }

`eligible` applica l’imposta sostitutiva entro il tetto, `ineligible` quella ordinaria. Un dato mancante dà `unknown` e tassazione ordinaria provvisoria, a meno che l’esclusione sia certa.

## Invarianti di riconciliazione { #reconciliation-invariants }

Sono i controlli contabili di `reconcile()` in `src/italian_payroll_engine/reconciliation/validators.py`: una violazione produce `DataIntegrityError` con un codice stabile. Gli input inadatti producono `InvalidInputError` o `OutOfScopeError`; vedi [Errori](../api/errors.md).

## Nomi delle directory { #directory-names }

Qui sotto trovi le cartelle principali di `src/italian_payroll_engine` (i concetti), alcuni nomi di sottocartella, i temi di test e le operazioni degli script. L’elenco delle sottocartelle non è completo. Riusa un nome già presente quando indica la stessa cosa; per i file usa il ruolo tecnico (vedi [Architettura](../engine/architecture.md)).

**Concetti**, radici di `src/italian_payroll_engine`: `absence`, `agreement`, `amount`, `apprenticeship`, `assurance`, `balance`, `bundle`, `calendar`, `capability`, `catalog`, `codec`, `collection`, `comparison`, `compensation`, `contribution`, `decision`, `default`, `employer`, `employment`, `end_of_service`, `event`, `extra_month`, `family`, `fund`, `interchange`, `irpef`, `knowledge`, `leave`, `ledger`, `limitation`, `pay_item`, `pension_fund`, `period`, `personal_withholding`, `provenance`, `reconciliation`, `regime`, `repository`, `run`, `sector`, `seniority`, `severance`, `sickness`, `surtax`, `tax_credit`, `territorial`, `termination`, `variable_pay`, `withholding`, `working_time`, `year`.

**Sottodomini**: `account`, `accrual`, `additional_ivs`, `agent`, `allocation`, `amount`, `applicability`, `arrears`, `ascendant`, `assistance`, `attribution`, `base`, `benefit`, `calendar`, `cap`, `cash`, `category`, `ceiling`, `change`, `child`, `cigs`, `closing`, `competence`, `computation`, `conguaglio`, `context`, `contractual`, `conversion`, `coverage`, `cumulation`, `day`, `declaration`, `deduction`, `deferral`, `domestic`, `element`, `eligibility`, `enam`, `enrolment`, `entitlement`, `extraction`, `fact`, `fis`, `fixed_term`, `foreign`, `gap`, `headcount`, `health`, `hourly`, `indemnity`, `individual`, `input`, `insured`, `insured_group`, `integration`, `issue`, `jurisdiction`, `ladder`, `lifecycle`, `line`, `liquidation`, `metadata`, `minimum`, `minimum_base`, `month`, `naspi`, `net`, `obligation`, `opening`, `other_employment`, `other_income`, `override`, `overtime`, `pay`, `payment`, `payslip`, `permit`, `persistence`, `plan`, `posting`, `progress`, `proration`, `provider`, `provincial_element`, `provision`, `public`, `qualification`, `raccordo`, `rate`, `raw`, `recovery`, `registry`, `relief`, `remittance`, `renewal_minimum`, `repricing`, `request`, `requirement`, `residence`, `result`, `revaluation`, `review`, `rounding`, `rule`, `rule_source`, `ruleset`, `schedule`, `second_level`, `sector`, `selection`, `separate`, `sequence`, `settlement`, `sick_pay_supplement`, `sign`, `solidarity`, `somma_esente`, `source`, `spell`, `spouse`, `stage`, `standard`, `standby`, `statute`, `step`, `supplement`, `support`, `table`, `tax`, `tax_year`, `taxable`, `term`, `time`, `total`, `totals`, `trace`, `transition`, `trattamento_integrativo`, `travel`, `treatment`, `tree`, `ulteriore_detrazione`, `validity`, `voce`, `work_deduction`, `zone`.

**Temi di test**, per `tests/knowledge`, `tests/integration`, elencati in `scripts/quality/test_tree/check.py`: `afam`, `boundary`, `earned`, `fasce`, `promotion`.

**Operazioni** in `scripts`: `architecture`, `baseline`, `capability_matrix`, `contract_example`, `contract_page`, `coverage_matrix`, `distribution`, `documentation`, `dossier`, `duplicate`, `evidence`, `fiscal`, `label`, `manifest`, `mutation`, `provenance`, `quality`, `readiness`, `reference_case`, `replay`, `review_plan`, `smoke`, `staleness`, `statutory`, `test_tree`, `trust_count`, `validation_matrix`, `validation_packet`.

## Errori da evitare { #anti-patterns }

Non sommare i benefici in natura al lordo monetario e non calcolare un mese dividendo l’anno per 12. Non confondere trattenute e debito annuo: un conguaglio negativo può dare un rimborso.
