# Aprire l’anno fiscale successivo { #next-year-state-and-ledger }

Vuoi continuare un rapporto nell’anno fiscale seguente? Riusa lo stato finale: così conservi le rate ancora da trattenere senza riportare i totali fiscali dell’anno chiuso. L’esempio apre il 2027, senza pagamenti già chiusi per il nuovo anno.

## Apertura dell’anno fiscale successivo { #opening-the-next-tax-year }

```python
from datetime import date

from italian_payroll_engine import (
    CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine,
)
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent

engine = PayrollEngine.bundled()
employment = Employment(
    ccnl_id="metalmeccanico-federmeccanica", level_code="C3",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(date(2026, 1, 1)),
)
employer = EmployerProfile(headcount=Headcount(50))
year_2026 = engine.calculate_competence_year(
    CompetenceYearPlan(year=2026, employment=employment, employer=employer)
)
opening_2027 = year_2026.next_opening_state
year_2027 = engine.calculate_competence_year(
    CompetenceYearPlan(
        year=2027, employment=employment, employer=employer,
        opening_state=opening_2027,
    )
)
print(opening_2027.cash.tax_year, len(opening_2027.cash.payments))
```

Risultato:

```text
2027 0
```

## Quale stato usare

Passa lo stato finale di N a `PayrollEngine.close_tax_year(closing_state)`. Serve un ultimo pagamento che abbia fatto il conguaglio (`cash.is_complete`). Il motore rifiuta, per esempio, lo stato dopo dicembre ma prima della tredicesima se il conguaglio non è ancora avvenuto. Rifiuta anche uno stato mai eseguito o già aperto per l’anno seguente.

`next_opening_state` può esistere anche se ci sono blocchi o esecuzioni mancanti. Deriva dall’ultimo stato disponibile, o da quello iniziale se nulla è stato calcolato. Prima di riusarlo controlla `is_payable` e `uncovered_runs`. Risolvi i blocchi e completa le esecuzioni.

Con `calculate_period()` il motore proietta il calendario standard oltre i pagamenti chiusi. Se l’ultimo pagamento reale non coincide con quello previsto, passa `planned_payments=()` oppure usa `calculate_tax_year`.

`PeriodState.zero()` serve a un nuovo rapporto. Al cambio d’anno perderebbe gli obblighi. Per un rapporto già iniziato o senza data iniziale il motore blocca con `missing_fact opening_state`.

## Cosa passa al nuovo anno

`cash` riparte a zero, compresi il contatore dei pagamenti e il tetto per notte, festivi e turni. `accrual` resta invariato: non puoi pagare di nuovo una competenza già chiusa. `cash.obligations` conserva i debiti e l’anno fiscale di origine.

### Recuperi nell’anno successivo { #recovery-carried-into-the-next-year }

Se il conguaglio trova trattamento integrativo, somma esente o ulteriore detrazione non dovuti, sopra 60 € recupera in rate uguali dal cedolino di conguaglio. Le rate sono otto per il trattamento (art. 1 c. 3 D.L. 3/2020) e dieci per gli altri due (art. 1 c. 7 L. 207/2024). Anche gli aggiustamenti di N registrano rate. In N+1 il recupero riprende dalla prima esecuzione, una rata per volta. Alla cessazione trattiene tutto il residuo.

In N la rata aumenta `recovered` del conto credito. In N+1 la riga `{kind}_recovery_{N}_{run_id}` va su `CREDIT_RECOVERIES`, senza cambiare il conto credito nuovo. Può esserci un solo recupero per credito e anno d’origine. La decisione del recupero indica l’anno, la rata, il residuo precedente e l’importo negativo (`installment_posted`, `last_installment_posted`, `installment_posted_adjustment_run` o `settled_at_termination`).

### Addizionali nell’anno successivo { #surtax-carried-into-the-next-year }

`cash.obligations.surtax` conserva al massimo un `SurtaxObligation` per componente e anno di conguaglio: `REGIONAL_BALANCE`, `MUNICIPAL_BALANCE` o `MUNICIPAL_ADVANCE`. Ogni obbligo conserva il destinatario e il piano `RecoveryPlan`. `TaxYtd.municipal_advance` registra l’acconto trattenuto nell’anno. `TaxYtd.regional_settled` e `TaxYtd.municipal_settled` tengono conto di quanto trattenuto al primo conguaglio se la cessazione ne richiede un altro. Vedi [rate e cessazione](surtax.md#when-the-surtax-is-withheld).

### IRPEF rinviata nell’anno successivo { #deferred-shortfall-carried-into-the-next-year }

Per una [richiesta scritta](fiscal-shortfall.md#written-deferral-of-the-year-end-shortfall) indica `PriorYearTaxFacts.shortfall_deferral`. Al conguaglio di N il motore sposta l’IRPEF non coperta dal cedolino in `cash.obligations.deferred_shortfall`. Leggi con `obligations.deferred_of(N)` l’anno, la firma, l’importo e `deferred_from`, primo giorno del periodo di paga del conguaglio. Senza richiesta il residuo resta in `cash.shortfall` e si chiude con l’anno.

Da marzo di N+1, in ogni esecuzione tranne gli aggiustamenti, il motore trattiene dal netto rimasto il massimo capitale che può coprire, inclusi interessi dello 0,50% al mese da `deferred_from`. Le righe di capitale e interessi vanno in `ORDINARY_TAX`, codice 1066. Non entrano in `cash.tax.irpef` di N+1. Al conguaglio di N+1 o alla cessazione il residuo viene abbandonato con `deferred_shortfall_unrecovered` (`provisional`).

## Altre operazioni

### Pignoramenti e cessioni { #garnishments-and-salary-assignments }

Anche il totale delle trattenute personali passa all’anno seguente. Vedi [Pignoramenti e cessioni dello stipendio](personal-withholdings.md#garnishments-and-salary-assignments).

### Conti e F24 { #ledger-accounts-and-f24-remittance }

Per raccogliere le trattenute per codice tributo, leggi [Conti e versamenti F24](payroll-remittance.md#ledger-accounts-and-f24-remittance).

### Stato iniziale di un altro fornitore { #opening-state-and-balances-from-a-previous-provider }

Per passare i dati di un altro gestore, leggi [Stato iniziale e saldi importati](opening-state.md).
