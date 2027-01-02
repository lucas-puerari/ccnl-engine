# Stato della paga { #payroll-state-and-the-year-change }

Vuoi continuare dal cedolino precedente? Conserva lo stato finale: contiene ciò che hai già calcolato e pagato. Qui salvi lo stato in JSON, lo rileggi e trovi un mese ordinario chiuso. L’esempio è una simulazione, non un’autorizzazione a pagare.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import (
    Permanent, stored_closing_state, stored_state_from_json, stored_state_to_json,
)

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3), payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
stored = stored_state_from_json(stored_state_to_json(stored_closing_state(result)))
print(stored.state.accrual.regular_months(2026))
```

Risultato:

```text
1
```

## Nello stesso anno fiscale { #within-a-tax-year }

Passa `closing_state` come `opening_state` del cedolino seguente. Usa `PeriodState.zero()` solo al primo cedolino del rapporto, con data iniziale nota. Senza storico il motore blocca il pagamento (`missing_fact opening_state`). Se importi da un altro fornitore, usa i [saldi di partenza](opening-state.md).

| Parte dello stato | Cosa conserva |
|---|---|
| `accrual` | Cedolini chiusi, imponibili INPS per competenza, saldi delle ferie, ratei e TFR maturato presso il datore. Non si azzera a gennaio. |
| `cash` | Pagamenti, conguaglio, redditi, fringe, imposte e crediti dell’anno fiscale. `state.tax_year` è lo stesso di `state.cash.tax_year`. |
| `cash.obligations` | Obblighi che possono proseguire: rate di recupero dei crediti, addizionali, 730-4 e IRPEF rinviata su richiesta. Vedi [cambio d’anno](payroll-state-next-year.md). |

Le quote TFR sono in `accrual.tfr_quotas` (`TfrQuotaYtd`, con eventuali `TfrAdvancePaid`). `tfr_quotas_known_from` indica da quando sono note. Alla [liquidazione](pay-components-tfr-settlement.md#settlement-at-the-termination) si aggiungono al fondo dell’anno precedente.

## Esecuzioni di competenza e pagamenti { #competence-runs-and-payments }

La **competenza** indica il mese a cui si riferisce il cedolino. La **cassa** segue il pagamento. Dicembre 2026 pagato il 13 gennaio 2027 ha competenza 2026 e anno fiscale 2027.

- `accrual.competence_runs` conserva i `PayrollRunId` in ordine di chiusura. `regular_months(year)` conta i mesi ordinari (massimo 12); `extra_months_paid(year)` elenca tredicesima e quattordicesima.
- `cash.payments` conserva i `PaymentId` dell’anno fiscale in ordine di data, anche oltre 12. Esempio: `2026-12-regular@2027-01-13`. `prior_competence_payments` indica quelli di anni di competenza precedenti. `withholding_payments_closed` conta tutti i pagamenti tranne le rettifiche.
- `cash.conguaglio` contiene il pagamento che chiude il saldo annuo. Prima è `None`; dopo, `cash.is_complete` è vero.

Puoi leggere le forme testuali con `PayrollRunId.parse()` e `PaymentId.parse()`. Ogni tipo si chiude una volta per mese; le rettifiche hanno anche una sequenza univoca, per esempio `PayrollRun.adjustment(2026, 12, sequence=2)` corrisponde a `2026-12-adjustment-2`. Se ometti `run`, chiudi il mese ordinario.

Il motore solleva `InvalidInputError` se:

- Il cedolino è già chiuso, anche in un anno fiscale precedente (`accrual_state`).
- Un mese ordinario precede un altro mese ordinario già chiuso dello stesso anno di competenza. Dopo la cessazione dello stesso anno accetta solo rettifiche. Tredicesima e quattordicesima non devono seguire l’ordine dei mesi ordinari.
- Paghi prima dell’ultimo pagamento chiuso o in un altro anno fiscale (`tax_cash_state` o `tax_year`).
- Tenti di pagare una mensilità aggiuntiva nel mese della cessazione o dopo, quando il cedolino finale l’ha già liquidata (`payroll_run`).

### Straordinario pagato il mese dopo { #overtime-paid-the-month-after }

Alcuni contratti pagano lo straordinario con il cedolino del mese dopo: ABI, per esempio. Calcola prima `PayrollRun.adjustment` per il mese in cui le ore sono state lavorate, con la data di pagamento del mese dopo e i dati del rapporto di allora. Poi calcola il cedolino del mese dopo, partendo dallo stato che la rettifica ha chiuso.

Le ore prendono la paga del mese di lavoro. I contributi restano in quel mese; l'IRPEF segue il pagamento, con la regola del 12 gennaio. Indica le ore una volta sola: sono due calcoli da riportare sullo stesso cedolino.

## Salvare e ricaricare lo stato

Usa `stored_state_to_json()` e `stored_state_from_json()` da `italian_payroll_engine.inputs`. `stored_closing_state(result)` registra il motore e la versione del bundle del risultato, anche se hai fornito un repository diverso. `stored_imported_state(state)` identifica i saldi importati (`StateOrigin.OPENING_BALANCES`, senza versione del bundle). Se ripeti un piano già finito e non ottieni uno stato finale, conserva il `StoredState` iniziale: non puoi salvarlo dal risultato vuoto.

La lettura controlla lo schema, non la versione del produttore. Lo schema più vecchio leggibile è il 30, scritto dalla prima versione pubblicata (`v0.1.0`). Gli schemi successivi restano leggibili nelle versioni future; gli stati con uno schema precedente al 30 sono rifiutati. Dati malformati e schemi non supportati causano `InvalidInputError`: ricalcola o importa i totali con `OpeningBalances`.

Salvataggi e migrazioni conservano il produttore originale, anche per il formato con `engine_version` e `bundle_version` al livello superiore. Consulta `StoredState.migrations` per sapere quale motore ha migrato lo stato.

Con gli stessi dati e lo stesso stato iniziale ottieni lo stesso stato finale. Non ricalcolare sullo stato che contiene già quel pagamento.

Nello stato che il motore restituisce:

- i pagamenti di `TaxCashState` appartengono allo stesso anno fiscale, sono distinti e in ordine di data;
- ciascuna mensilità aggiuntiva compare al massimo una volta nell’anno;
- il conguaglio è l’ultimo pagamento con trattenuta;
- `PeriodState` contiene solo pagamenti di cedolini già chiusi per competenza.

Per partire dai saldi di un altro programma usa [`OpeningBalances`](opening-state.md#balances-from-a-previous-provider).

## Saldi ferie e permessi { #leave-balances }

`EmploymentAccrualState.leave` è un `LeaveAccount` per l'intero rapporto. Contiene un `LeaveBalance` per anno di maturazione e tipo (`ferie`, `rol`, `ex_festivita`): giorni o ore maturati, goduti, liquidati e residui. Maturazione e godimento sono in dodicesimi (`accrued_twelfths`, `taken_twelfths`): dieci mesi da 26 giorni sono 260 dodicesimi. Il residuo si divide e arrotonda solo alla liquidazione.

`close_tax_year` conserva il conto; si usano prima i saldi più vecchi. La cessazione liquida tutti i saldi una sola volta. `OpeningBalances.leave_balances` permette di continuare i saldi importati; `None` li rende ignoti e impedisce di liquidare il residuo (`missing_fact leave_balances`).

### Ferie dopo un cambio di orario

Quando le ferie sono godute o liquidate, ogni quota vale la più alta tra due cifre: la paga in vigore e il valore calcolato con l'orario di maturazione. Per il secondo si usa la base retributiva applicabile al pagamento, non lo stipendio storico.

Una clausola `period_hours` può far valere il solo orario di maturazione anche quando dà meno, ma solo nel suo ambito: per esempio, durante il part time nel Commercio e per i giorni maturati nell'anno solare del pagamento nella Logistica. La regola non cambia il conteggio dei giorni di assenza; ROL e permessi in ore sono già proporzionati alla maturazione.

Il piano annuale ricava l'orario da `EmploymentChange` e conserva le quote in ordine di maturazione.

Per importare un saldo in un'elaborazione singola, indica le quote residue in `LeaveBalance.hours_lots`, in ordine dalla più vecchia, come coppie `(dodicesimi di giorni, rapporto di orario)`. Per esempio, `((Decimal(120), Decimal(1)),)` indica dieci giorni maturati a tempo pieno. Lascia il campo vuoto se non hai il dettaglio: le quote non specificate seguono il calcolo ordinario. Se il cambio è dichiarato ma le quote mancano, usa `hours_changed=True` per ricevere un avviso non bloccante quando le ferie interessate sono pagate. I saldi degli schemi 30 e 31 conservano l'eventuale valore medio già registrato in `hours_twelfths`.

### Mensilità aggiuntive alla cessazione { #extra-months-at-the-termination }

Alla cessazione, il motore liquida le mensilità aggiuntive che sarebbero pagate dopo la fine del rapporto. Lo fa nell'esecuzione che paga il mese della cessazione: quella ordinaria, oppure quella di cessazione se l'ordinaria non è chiusa. Conta i ratei nella finestra fino al pagamento successivo, limitandola alla data di cessazione, e applica `ratei: n/12`. Le esecuzioni `calculate_period` concatenate pagano così quanto dovuto per l'anno di competenza. Una mensilità aggiuntiva già liquidata, nel mese o dopo, è rifiutata.

Due casi bloccano invece la liquidazione. `CompetenceYearPlan` li risolve entrambi:

- `extra_month_paid_before_termination`: una mensilità della finestra era già pagata, e il residuo non è calcolato;
- `termination_window_absences_unknown`: mancano le assenze dei mesi precedenti della finestra, che possono sospendere la maturazione.

## Altre guide

<span id="withholding-schedule-of-the-tax-year"></span>[Calendario delle trattenute dell'anno fiscale](payroll-calendar.md#withholding-schedule-of-the-tax-year) · <span id="competence-and-tax-year-plans"></span>[Piani di competenza e fiscali](payroll-calendar.md#competence-and-tax-year-plans)

<span id="year-to-date-totals-and-credit-accounts"></span>[Progressivi e conti dei crediti](payroll-credit-recovery.md#year-to-date-totals-and-credit-accounts) · <span id="somma-esente"></span>[Somma esente](payroll-credit-recovery.md#somma-esente) · <span id="recovery-at-the-end-of-the-employment"></span>[Recupero alla cessazione](payroll-credit-recovery.md#recovery-at-the-end-of-the-employment) · <span id="adjustment-runs-after-the-conguaglio"></span>[Aggiustamenti dopo il conguaglio](payroll-credit-recovery.md#adjustment-runs-after-the-conguaglio)

<span id="inps-base-by-competence"></span>[Imponibile INPS per competenza](contribution-by-competence.md#inps-base-by-competence)
