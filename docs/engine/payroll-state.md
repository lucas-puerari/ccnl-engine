# Stato paghe e cambio d'anno { #payroll-state-and-the-year-change }

Usa lo stato per seguire pagamenti e obblighi tra le esecuzioni. Ti serve, per esempio, quando lo stipendio di dicembre è pagato dopo il 12 gennaio e passa all'anno fiscale successivo.

Passa un `PeriodState` a ogni esecuzione e conserva `result.closing_state` per la successiva. Competenza e cassa seguono tempi diversi:

| Parte | Tipo | Durata | Cosa conserva |
|---|---|---|---|
| `state.accrual` | `EmploymentAccrualState` | rapporto di lavoro | `competence_runs`, tupla di `PayrollRunId` in ordine di chiusura: mesi e mensilità aggiuntive pagati per anno di competenza; `inps_bases`, imponibili verso il massimale IVS per anno (vedi [imponibile INPS](#inps-base-by-competence)); `tfr_quotas`, quote TFR per anno presso il datore di lavoro, `TfrQuotaYtd(year, amount, advances)` con acconti `TfrAdvancePaid(paid_on, amount)`. Se importi saldi senza quote, `tfr_quotas_known_from` indica da quando sono note; la [liquidazione TFR](pay-components-tfr-settlement.md#settlement-at-the-termination) le aggiunge al fondo dell'anno precedente. |
| `state.cash` | `TaxCashState` | anno fiscale | `payments`, tupla di `PaymentId` in ordine di pagamento; `conguaglio`, pagamento che lo chiude; progressivi di redditi, fringe, imposte e acconto comunale trattenuti, trattamento integrativo, somma esente, tetto per lavoro notturno, festivo e a turni; IRPEF e addizionali da trattenere (`shortfall`). |
| `state.cash.obligations` | `EmploymentObligations` | anche negli anni successivi | Recuperi rateali di trattamento integrativo (D.L. 3/2020 art. 1 c. 3), somma esente e ulteriore detrazione (L. 207/2024 art. 1 c. 7); addizionali da conguaglio ancora da trattenere (`surtax`); IRPEF da conguaglio rinviata su richiesta scritta del lavoratore (`deferred_shortfall`, art. 23 c. 3 DPR 600/1973). |

`state.tax_year` equivale a `state.cash.tax_year`.

## Nello stesso anno fiscale { #within-a-tax-year }

Passa `closing_state` come `opening_state` dell'esecuzione seguente. Usa `PeriodState.zero()` solo per la prima esecuzione di un rapporto con data iniziale nota. Senza lo storico, le altre esecuzioni hanno il blocco `missing_fact opening_state` (vedi [stato iniziale](opening-state.md#history-of-the-employment)). Se l'anno fiscale del pagamento non coincide con quello dello stato, il motore solleva `InvalidInputError` (vedi [anno fiscale e data](index.md#tax-year-and-payment-date)).

## Esecuzioni di competenza e pagamenti { #competence-runs-and-payments }

Un'esecuzione riguarda un mese o una mensilità aggiuntiva; il pagamento la salda. Dicembre 2026 pagato il 13 gennaio 2027 è competenza 2026 e cassa 2027 (art. 51 c. 1 TUIR).

- `state.accrual.competence_runs` conserva le esecuzioni chiuse nell'intero rapporto. `accrual.regular_months(year)` conta i mesi ordinari dell'anno, al massimo 12. `accrual.extra_months_paid(year)` elenca tredicesima e quattordicesima.
- `state.cash.payments` conserva i `PaymentId` dell'anno fiscale: `run_id` e `payment_date`, per esempio `"2026-12-regular@2027-01-13"`; `PaymentId.parse()` legge la forma testuale. Non c'è un massimo: con dicembre tardivo, tredicesima e quattordicesima puoi avere 15 pagamenti. `cash.prior_competence_payments` indica quelli di competenze precedenti.
- `state.cash.withholding_payments_closed` conta i pagamenti con uno slot di trattenuta IRPEF, cioè ogni tipo tranne gli aggiustamenti. Non ha un massimo e deriva da `payments`.
- `state.cash.conguaglio` contiene il pagamento del conguaglio, prima è `None`. Con esso impostato, `cash.is_complete` è vero.

`PayrollRunId` contiene anno, mese, `RunKind` e numero di sequenza. La sua forma testuale è il `run_id` di `PayrollRun`, per esempio `"2026-12-thirteenth"`; `PayrollRunId.parse()` la legge. Ogni tipo si chiude una volta per mese, salvo gli aggiustamenti numerati. Una seconda correzione è `PayrollRun.adjustment(2026, 12, sequence=2)`, identificata da `"2026-12-adjustment-2"`, e anch'essa si chiude una volta. Senza `run`, il periodo chiude il mese ordinario.

Il motore solleva `InvalidInputError` prima di calcolare importi se:

- la competenza è già chiusa, anche in un anno fiscale precedente: lo stato di competenza attraversa il cambio d'anno (funzione `accrual_state`);
- un mese ordinario precede un mese ordinario già chiuso dello stesso anno, oppure una competenza non di aggiustamento segue la cessazione dello stesso anno (`accrual_state`). Tredicesima e quattordicesima non devono seguire l'ordine dei mesi ordinari: i ratei dipendono dalle date del rapporto. Puoi quindi pagare la tredicesima di dicembre prima dello stipendio di dicembre, o la quattordicesima prima dello stipendio di luglio pagato in agosto. Aggiustamenti e anni di competenza diversi non hanno questo vincolo d'ordine;
- il pagamento appartiene a un altro anno fiscale o precede l'ultimo pagamento chiuso (`tax_cash_state` o `tax_year`);
- una tredicesima o quattordicesima cade nel mese di cessazione o dopo, quando la mensilità aggiuntiva è già liquidata dall'esecuzione di quel mese (`payroll_run`).

### Mensilità aggiuntive alla cessazione { #extra-months-at-the-termination }

Alla cessazione, il motore liquida le mensilità aggiuntive che sarebbero pagate dopo la fine del rapporto: usa l'esecuzione che paga il mese della cessazione, quella ordinaria oppure quella di cessazione se l'ordinaria non è chiusa. Conta i ratei nella finestra fino al pagamento successivo, limitandola alla data di cessazione, e applica `ratei: n/12`. Le esecuzioni `calculate_period` concatenate pagano così quanto dovuto per l'anno di competenza. Una mensilità aggiuntiva già liquidata, nel mese o dopo, è rifiutata.

Due casi bloccano invece la liquidazione: `extra_month_paid_before_termination` se una mensilità della finestra era già pagata, perché il residuo non è calcolato; `termination_window_absences_unknown` se mancano le assenze dei mesi precedenti della finestra, che possono sospendere la maturazione. `CompetenceYearPlan` risolve entrambi.

Per conservare lo stato tra esecuzioni usa `italian_payroll_engine.inputs.stored_state_to_json` e `stored_state_from_json`. Un `StoredState` contiene stato, produttore e migrazioni. Al primo salvataggio `stored_closing_state(result)` registra il motore e la `bundle_version` del repository letto dal risultato, anche se iniettato e diverso dal bundle installato. Se un piano annuale ripetuto sullo stato finale non produce pagamenti né stato, questa funzione lo rifiuta: conserva il `StoredState` iniziale e il suo produttore. `stored_imported_state(state)` registra invece saldi di un altro fornitore (`StateOrigin.OPENING_BALANCES`, senza versione del bundle).

Il JSON contiene `PeriodState.SCHEMA_VERSION`, produttore e migrazioni. La lettura verifica solo lo schema; conserva il produttore per la revisione, anche dopo aggiornamenti del motore o del bundle. Anche un nuovo salvataggio non lo sostituisce. Un JSON con `engine_version` e `bundle_version` al livello superiore viene letto come prodotto da quelle versioni. Gli schemi precedenti vengono migrati un passo alla volta, tramite una tabella interna, prima della decodifica; `StoredState.migrations` registra ogni passaggio con la versione del motore, distinta dal produttore. Ogni nuovo schema richiede il proprio passaggio, verificato da un test. Lo schema 15 ha aggiunto le quote TFR: per uno stato di schema 14 sono note solo dall'anno successivo all'ultima esecuzione chiusa. Schemi futuri o anteriori al primo schema conservato sono rifiutati: ricalcola o importa i totali con `OpeningBalances`. Un registro interno esplicito identifica ogni valore per nome di tipo, mai per percorso di modulo, e lo ricostruisce col costruttore. Dati malformati o estranei causano `InvalidInputError`.

La chiusura è idempotente per pagamento: stessa richiesta e stesso stato iniziale producono lo stesso stato finale. Lo stato che contiene già il pagamento lo rifiuta, senza ricontare competenza, lordo e trattenute. Anche uno stato costruito a mano deve rispettare le regole: `TaxCashState` richiede `tax_year` se elenca pagamenti, tutti di quell'anno, di esecuzioni distinte, ordinati per data; una mensilità aggiuntiva compare una sola volta nell'anno, qualunque sia il mese. `conguaglio` deve essere l'ultimo pagamento con slot di trattenuta. `PeriodState` rifiuta pagamenti di esecuzioni non chiuse nello stato di competenza.

## Saldi ferie e permessi { #leave-balances }

`EmploymentAccrualState.leave` è un `LeaveAccount` per l'intero rapporto. Contiene un `LeaveBalance` per anno di maturazione e tipo (`ferie`, `rol`, `ex_festivita`): giorni o ore maturati, goduti, liquidati e residui. Maturazione e godimento sono in dodicesimi (`accrued_twelfths`, `taken_twelfths`): dieci mesi da 26 giorni sono 260 dodicesimi. Il residuo si divide e arrotonda solo alla liquidazione. `close_tax_year` conserva il conto; si usano prima i saldi più vecchi. La cessazione liquida tutti i saldi una sola volta. `OpeningBalances.leave_balances` permette di continuare i saldi importati; `None` li rende ignoti e impedisce di liquidare il residuo (`missing_fact leave_balances`). Uno stato di schema 14 legge i saldi come ignoti.

### Ferie dopo un cambio di orario

Al godimento e alla liquidazione, ogni quota di ferie vale il maggiore tra la paga in vigore e il valore calcolato con l'orario di maturazione sulla base retributiva applicabile al pagamento, non sullo stipendio storico. Una clausola `period_hours` può far valere il solo orario di maturazione anche quando dà meno, ma solo nel suo ambito: per esempio, durante il part time nel Commercio e per i giorni maturati nell'anno solare del pagamento nella Logistica. Non cambia il conteggio dei giorni di assenza; ROL e permessi in ore sono già proporzionati alla maturazione.

Il piano annuale ricava l'orario da `EmploymentChange` e conserva le quote in ordine di maturazione. Per importare un saldo in un'elaborazione singola, in `LeaveBalance.hours_lots` indica le quote residue in ordine dalla più vecchia, come coppie `(dodicesimi di giorni, rapporto di orario)`. Per esempio, `((Decimal(120), Decimal(1)),)` indica dieci giorni maturati a tempo pieno. Lascia il campo vuoto se non hai il dettaglio: le quote non specificate seguono il calcolo ordinario. Se il cambio è dichiarato ma le quote mancano, usa `hours_changed=True` per ricevere un avviso non bloccante quando le ferie interessate sono pagate. I saldi precedenti allo schema 32 conservano l'eventuale valore medio già registrato in `hours_twelfths`.

## Calendario delle trattenute dell'anno fiscale { #withholding-schedule-of-the-tax-year }

IRPEF previsionale e conguaglio usano `WithholdingSchedule`: uno slot per pagamento dell'anno fiscale, qualunque sia la competenza. Il motore identifica gli slot dal pagamento, non dal numero: uno slot è pagato se `cash.payments` contiene il pagamento della sua esecuzione (per una mensilità aggiuntiva confronta tipo e anno). Il pagamento che non lascia slot aperti fa il conguaglio (art. 23 c. 3 DPR 600/1973). Prima, ogni pagamento trattiene l'IRPEF del proprio periodo (art. 23 c. 2; vedi [fisco](fiscal.md#withholding-of-a-run)). Trattamento integrativo e somma esente dividono invece il dovuto tra gli slot ancora aperti, incluso quello corrente.

- `calculate_tax_year` e `calculate_competence_year` usano i pagamenti già chiusi e quelli previsti, ordinati per data. L'ultimo è il conguaglio.
- `calculate_period` da solo usa pagamenti chiusi, pagamento corrente e, se forniti, `PeriodInput.planned_payments`. Altrimenti aggiunge le esecuzioni non pagate del calendario standard CCNL nell'anno fiscale, nei mesi del rapporto. Passa `planned_payments=()` se l'ultimo pagamento non è previsto dal calendario, per esempio la tredicesima quando lo stipendio di dicembre è pagato dopo il 12 gennaio.
- Se arriva un pagamento non previsto dopo il conguaglio, il motore rifà il conguaglio con imponibili e trattenute progressivi aggiornati e corregge il saldo precedente.

## Piani di competenza e fiscali { #competence-and-tax-year-plans }

`CompetenceYearPlan` elenca le esecuzioni di un anno di competenza: rapporto, datore di lavoro, dati per esecuzione, calendario personalizzato e date di pagamento (`payment_day` oppure `payment_dates`, con chiavi come `periods`). `TaxYearPlan` raccoglie gli anni di competenza pagati in un anno fiscale; usa la data per selezionare i pagamenti, dopo quelli già chiusi in `opening_state`.

| Dicembre 2026 pagato il | Pagamenti 2026 | Conguaglio 2026 | Pagamenti 2027 |
|---|---|---|---|
| 28 dicembre 2026 | 14 | tredicesima (28 dicembre) | 14 |
| 12 gennaio 2027 (cassa allargata) | 14 | stipendio di dicembre (12 gennaio 2027) | 14 |
| 13 gennaio 2027 | 13 | tredicesima (28 dicembre) | 15, prima il dicembre tardivo |

```python
from datetime import date

from italian_payroll_engine import (
    CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine,
    TaxYearPlan,
)
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()
employment = Employment(
    ccnl_id="metalmeccanico-federmeccanica", level_code="C3",
    contract_type=Permanent(),
)
employer = EmployerProfile(headcount=Headcount(50))
plan_2027 = CompetenceYearPlan(year=2027, employment=employment, employer=employer)
plan_2026 = CompetenceYearPlan(
    year=2026, employment=employment, employer=employer,
    payment_dates={12: date(2027, 1, 13)},
)
tax_2026 = engine.calculate_tax_year(
    TaxYearPlan(tax_year=2026, competence_years=(plan_2026,))
)
tax_2026.conguaglio            # 2026-12-thirteenth@2026-12-28
tax_2027 = engine.calculate_tax_year(
    TaxYearPlan(
        tax_year=2027,
        competence_years=(plan_2026, plan_2027),
        opening_state=tax_2026.next_opening_state,
    )
)
```

Per il caso comune usa `calculate_competence_year(plan)`. Calcola prima i pagamenti nell'anno di competenza e chiude l'anno fiscale con `close_tax_year`; poi calcola quelli pagati nell'anno fiscale successivo, proiettando le esecuzioni standard CCNL ancora da pagare. `result.next_opening_state` apre l'anno di competenza seguente: è il risultato di `close_tax_year()` se l'ultimo pagamento ha fatto il conguaglio, altrimenti è lo stato finale, già nell'anno fiscale successivo con dicembre tardivo. `result.conguagli` elenca i pagamenti di conguaglio.

Se un pagamento arriva dopo il primo pagamento dell'anno di competenza seguente, per esempio dicembre pagato in giugno, usa `calculate_tax_year`: il piano di competenza isolerebbe il pagamento tardivo e daterebbe quelli precedenti dell'anno successivo prima di esso. Servono regole fiscali dell'anno di pagamento e INPS dell'anno di competenza: controlla entrambi gli anni nel bundle installato. Per escludere un dicembre tardivo dall'anno fiscale 2026, calcola il 2026 con `calculate_tax_year(TaxYearPlan(tax_year=2026, ...))`.

Chiudi i pagamenti dell'anno fiscale in ordine di data: ogni trattenuta legge i totali precedenti. Nell'anno di competenza solo i mesi ordinari sono ordinati; dopo la cessazione non si chiude nulla. I ratei delle mensilità aggiuntive dipendono dalle date del rapporto: puoi pagare la tredicesima il 15 dicembre e lo stipendio di dicembre il 10 gennaio, o la quattordicesima in giugno e lo stipendio di giugno in luglio.

Se riprendi un piano, i `PaymentId` già chiusi sono saltati. Riprendere dopo k pagamenti dà lo stesso stato finale di un'unica elaborazione; ripetere sullo stato finale non calcola nulla. Una competenza chiusa con altra data o in altro anno fiscale causa `InvalidInputError` (`accrual_state`). Il piano rifiuta uno stato iniziale con totali progressivi ma senza pagamenti: non può sapere quali saltare.

L'esempio eseguibile interrompe il piano dopo maggio, salva e rilegge il JSON, poi paga da giugno a dicembre con lo stesso stato finale del piano intero. Paga la tredicesima il 24 dicembre prima dello stipendio del 28. Dicembre pagato il 13 gennaio 2027 entra nel 2027 fiscale, che paga la stessa quattordicesima dell'anno di competenza 2027 aperto nel 2026.

```python
--8<-- "docs/examples/resume/example.py"
```

## Imponibile INPS per competenza { #inps-base-by-competence }

I contributi INPS seguono il mese di competenza, qualunque sia la data di pagamento. Il massimale IVS limita l'imponibile dell'anno solare (art. 2 c. 18 L. 335/1995; circolare INPS 237/2016 parr. 2.1 e 3.1). `accrual.inps_bases` conserva un `InpsBaseYtd(year, own, other_employers)` per anno e attraversa `close_tax_year`. Dicembre 2026 pagato il 13 gennaio 2027 è reddito IRPEF 2027 ma imponibile INPS 2026, con aliquote e massimale 2026. L'esecuzione usa regole INPS della competenza e IRPEF della cassa. Dicembre 2025 tardivo richiede tabelle INPS 2025 assenti dal bundle (`UnsupportedTaxYearError`).

Il massimale è per lavoratore: conta anche l'imponibile di altri rapporti precedenti o simultanei nell'anno (circolare 237/2016 par. 3.1, CU del precedente datore o dichiarazione del lavoratore). Passalo in `CurrentYearTaxFacts.other_employment_inps_base` oppure importa `InpsBaseYtd.other_employers`; `None` è ignoto e blocca (vedi [stato iniziale](opening-state.md#inps-base-of-other-employments)). Limita imponibile IVS e addizionale dell'1% di questo rapporto, ma qui non genera contributi. Gli elementi variabili di dicembre liquidati in gennaio possono seguire aliquote e massimale di gennaio (DM 7.10.1993): il motore non gestisce questa opzione e attribuisce tutto al mese di competenza.

## Progressivi e conti dei crediti { #year-to-date-totals-and-credit-accounts }

I progressivi `earnings`, `tax` e `fringe` non scendono sotto zero, anche con aggiustamenti negativi. Uno stato non valido è rifiutato; un'esecuzione che lo produce genera `DataIntegrityError`. Oltre a `fringe.taxed <= fringe.value`, non ci sono vincoli tra totali: un fringe imponibile senza lordo in denaro può rendere l'imponibile superiore al lordo.

Trattamento integrativo, somma esente e ulteriore detrazione condividono `CreditAccount` (`TrattamentoAccount`, `SommaEsenteAccount`, `UlterioreDetrazioneAccount`). Per la detrazione `recognized` è la quota applicata alla trattenuta (vedi [fisco](tax-credits.md#ulteriore-detrazione-recognized-and-recovered)).

| Nome | Cosa indica | Quando serve |
|---|---|---|
| `recognized` | credito pagato nell'anno fiscale | Per calcolare il saldo |
| `recovered` | credito recuperato nell'anno, non oltre `recognized` | Per sottrarlo dal pagato |
| `due` | diritto annuale aggiornato dall'ultima esecuzione | Per verificare l'eccedenza |
| `reason` | codice dell'ultima decisione | Per spiegare il calcolo |
| `net` | `recognized - recovered` | Per il saldo netto |
| `residual` | eccedenza da recuperare, `max(net - due, 0)` | Per il recupero |

Il piano rateale può superare l'anno: sta in `state.cash.obligations`, per credito e anno d'origine, accessibile con `obligations.recovery_of(tax_year, kind)`.

## Somma esente { #somma-esente }

La somma esente (art. 1 c. 4 L. 207/2024) è pagata a ogni esecuzione nella quota dell'importo annuale sul reddito previsto, entro il residuo dovuto. L'importo annuale è una percentuale del reddito da lavoro dell'anno. La fascia dipende dal reddito «rapportato all'intero anno» (c. 5): `income * 365 / days`. La circolare AdE 4/E del 16 maggio 2025, esempio 1, indica 2.000 € in 62 giorni: 5,3%, cioè 106 €.

Il limite di 20.000 € riguarda il reddito complessivo: reddito di questo rapporto più quanto dichiarato in `current_year` (`CurrentYearTaxFacts`), esclusa l'abitazione principale come richiede c. 9. Gli altri redditi possono solo aumentarlo. Solo se l'esecuzione ha un importo dovuto e manca `current_year`, segnala `somma_esente_income_unknown` (`incomplete`) e blocca con `missing_fact current_year`. Il reddito da lavoro presso altri datori non cambia la base percentuale, che resta il reddito presso questo datore; l'esecuzione segnala `somma_esente_band_assumed` (`provisional`).

All'ultimo slot, il conguaglio verifica il diritto (art. 1 c. 7):

- paga il saldo ancora dovuto, fino all'importo annuale;
- recupera l'indebito al netto dell'ulteriore detrazione della stessa esecuzione (`inputs["compensated"]`, vedi [fisco](tax-credits.md#ulteriore-detrazione-recognized-and-recovered)). Fino a 60 € recupera tutto; oltre, usa dieci rate uguali dal cedolino del conguaglio, proseguendo in N+1 se serve.

Prima del conguaglio, se il dovuto scende sotto il pagato, non paga e non recupera (`overpayment_pending_conguaglio`). Ogni esecuzione registra una `CalculationDecision` per la funzione `somma_esente`, con importo firmato e motivo: `share_paid`, `not_due`, `overpayment_pending_conguaglio`, `settled_at_conguaglio`, `overpayment_recovered`, `overpayment_recovery_opened`, `overpayment_recovered_at_termination`, `installment_posted`, `last_installment_posted`, `installment_posted_adjustment_run`, `settled_at_termination`. Il recupero registra `somma_esente_recovery_{run_id}` su `CREDIT_RECOVERIES`, codice 1704 come l'importo pagato (vedi [conti e F24](payroll-state-next-year.md#ledger-accounts-and-f24-remittance)).

Il trattamento integrativo segue una regola diversa: recupera l'indebito appena rilevato, in otto rate se supera 60 € (art. 1 c. 3 D.L. 3/2020). Ogni recupero registra una `CalculationDecision` per `trattamento_integrativo_recovery`, con importo negativo e residuo.

## Recupero alla cessazione { #recovery-at-the-end-of-the-employment }

Nessuna rata supera la fine del rapporto. Le circolari AdE 29/E/2020 par. 6 e 4/E/2025 par. 1.2 richiedono al conguaglio di fine rapporto il recupero dei crediti non dovuti «in un'unica soluzione, indipendentemente dall'importo, in mancanza di ulteriori retribuzioni sulle quali operare il recupero in maniera dilazionata». Le leggi (art. 1 c. 3 D.L. 3/2020 e art. 1 c. 7 L. 207/2024) non disciplinano la cessazione.

L'ultima esecuzione è quella `termination`, oppure l'ultimo slot di trattenuta se il rapporto finisce nell'anno fiscale. Se finisce il 31 dicembre, è la tredicesima e non lo stipendio ordinario di dicembre. Qui i tre crediti seguono `RecoveryPlan.post`:

- recupera per intero un'eccedenza rilevata al conguaglio, anche sopra 60 € (`overpayment_recovered_at_termination`);
- registra tutto il residuo di un piano corrente o precedente (`settled_at_termination`) e lo chiude. Se il residuo del piano corrente non è più un'eccedenza, chiude il piano e salda il credito: può pagare di nuovo il trattamento integrativo dovuto.

Se il cedolino non copre il recupero, l'importo non scompare: le circolari richiamano l'art. 23 c. 3 DPR 600/1973 e va comunicato al lavoratore. Il tetto delle trattenute dà precedenza ai recuperi dei crediti, poi a IRPEF e addizionali. La parte scoperta genera `credit_recovery_shortfall_{run_id}` su `CREDIT_RECOVERY_SHORTFALL`; quando viene poi trattenuta, la stessa riga va su `CREDIT_RECOVERIES`. È tracciata in `shortfall.credit_recovery`, separata da IRPEF, e segnalata da `withholding_shortfall_unrecovered` (`provisional`).

Esempio: piano somma esente 2025 di 200 EUR in dieci rate da 20, tre già registrate; rapporto dal 1 gennaio al 31 marzo 2026. Gennaio e febbraio registrano 20 EUR ciascuno, marzo 200 - 5 x 20 = 100 EUR. Nessun recupero resta nello stato finale.

## Aggiustamenti dopo il conguaglio { #adjustment-runs-after-the-conguaglio }

Un aggiustamento pagato dopo il conguaglio dell'anno N applica ancora i suoi effetti: registra la rata seguente di ogni piano aperto, con `installment_posted_adjustment_run`.

- Trattamento integrativo e somma esente registrano la rata su `CREDIT_RECOVERIES`. Il piano continua solo finché il residuo resta pari all'eccedenza ancora pagata; se un aggiustamento cambia il reddito e il residuo non è più tale eccedenza, lo chiude e salda quanto ora dovuto, anche pagando il credito tornato spettante.
- Il piano dell'ulteriore detrazione fa parte dell'IRPEF di N. L'aggiustamento rifà il saldo cumulato, trattenendo il saldo meno quanto resta rinviato dopo la rata. Se il saldo scende sotto quel residuo, per esempio perché torna la detrazione, chiude il piano e salda l'anno (`recovery_absorbed_by_conguaglio`). Un nuovo indebito durante il piano è recuperato per intero nell'esecuzione, senza aggiungerlo al piano.

Per gli obblighi residui, vedi [stato dell'anno successivo e conti](payroll-state-next-year.md).

<!-- docguard: frammenti di backtick prodotti da due righe spezzate nella pagina originale: ` per year), and survives ` e `. Chained ` -->
