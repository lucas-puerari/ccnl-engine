# Fringe benefit { #events-with-their-own-tax }

Vuoi sapere quanto di un fringe benefit entra nell’imponibile? Passa il valore del bene o servizio. Qui un benefit di 600 € resta sotto la soglia annuale.

```python
from datetime import date
from decimal import Decimal
from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import FringeEvent
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(PeriodInput(
    run=PayrollRun.regular(year=2026, month=3),
    payment_date=date(2026, 3, 27),
    employment=Employment(
        ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
    ),
    employer=EmployerProfile(headcount=Headcount(50)),
    facts=PeriodFacts(events=(FringeEvent(date(2026, 3, 10), Decimal("600")),)),
))
for item in result.pay_items:
    if item.kind == "fringe_benefit_item":
        print(item.ytd_total, item.taxable_amount)
```

Risultato:

```text
600 0
```

## Soglia annuale { #fringe-benefits }

Dal 2025 al 2027 beni e servizi sono esenti da IRPEF e INPS fino a 1.000 € annui. Il limite sale a 2.000 € se il lavoratore dichiara al datore i codici fiscali dei figli nelle condizioni dell’art. 12 c. 2 TUIR (L. 207/2024 art. 1 cc. 390 e 391).

Passa ogni figlio dichiarato come `Dependent` in `PeriodFacts.family_composition`, anche se minorenne. Il periodo a carico deve toccare l’anno fiscale. Il reddito proprio (`own_income`) non deve superare 2.840,51 €, oppure 4.000 € se il figlio compie al massimo 24 anni nell’anno. Non valgono i requisiti di età e residenza della detrazione dell’art. 12.

## Se superi la soglia

Superata la soglia, tutto il totale annuo diventa imponibile (AdE circ. 4/E/2025, par. 2.7). Passa lo stato di chiusura di ogni calcolo al successivo: il totale è in `opening_state.cash.fringe`. Se registri 600 € a febbraio e 600 € a marzo, a marzo diventano imponibili 1.200 €. Altri 300 € ad aprile sono imponibili da soli.

`FringeBenefitItem` espone `threshold_annual`, `ytd_total` e `taxable_amount`. Quest’ultimo può superare l’importo dell’evento. Cerca la decisione `fringe_benefit`: il motivo è `within_threshold`, `above_threshold` o `above_threshold_retroactive`. La decisione riporta anche la condizione dei figli, l’imponibile in `amount` e la quota recuperata in `retroactive_amount`.

## Se mancano dati sui figli

Senza composizione familiare, o senza `own_income` di un figlio potenzialmente a carico se nessun altro rientra nel limite, il motore usa 1.000 €. Se la soglia di 2.000 € cambierebbe l’imposta, la decisione è `provisional` e il calcolo non è liquidabile (`incomplete`, `fringe_threshold_undetermined`). Se la composizione è presente, il problema indica `own_income`.

## Altri eventi

### Regimi a imposta sostitutiva { #substitute-tax-regimes }

[Regimi a imposta sostitutiva](substitute-tax-regimes.md).

### Arretrati da rinnovo { #renewal-arrears }

[Arretrati da rinnovo](work-rules-arrears.md#renewal-arrears).

### Acconto TFR { #tfr-advance-during-the-employment }

[Acconto TFR](work-rules-tfr-advance.md#tfr-advance-during-the-employment).

### Giornate CISOA { #days-of-cisoa-of-a-farm-worker }

[Giornate CISOA](work-rules-farm.md#days-of-cisoa-of-a-farm-worker).

### Infortunio del florovivaista { #injury-of-a-florovivaista }

[Infortunio del florovivaista](work-rules-farm.md#injury-of-a-florovivaista).

- [TFR agricolo di notti e festivi](work-rules-farm.md#tfr-of-the-regular-nights-and-holidays-of-a-farm-worker)
- [Indennità, rimborsi e multe](work-rules-special-pay.md#education-risk-and-mileage)
