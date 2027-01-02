# Pagamenti e calendario fiscale

Vuoi chiudere l’anno fiscale quando dicembre è pagato tardi? Nell’esempio la tredicesima chiude il 2026. Lo stipendio di dicembre è il primo pagamento dell’anno fiscale 2027.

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
print(tax_2026.conguaglio)
tax_2027 = engine.calculate_tax_year(
    TaxYearPlan(
        tax_year=2027,
        competence_years=(plan_2026, plan_2027),
        opening_state=tax_2026.next_opening_state,
    )
)
print(tax_2027.payments[0])
```

Risultato:

```text
2026-12-thirteenth@2026-12-28
2026-12-regular@2027-01-13
```

## Calendario delle trattenute dell'anno fiscale { #withholding-schedule-of-the-tax-year }

`WithholdingSchedule` elenca un posto per ogni pagamento soggetto a trattenuta nell’anno fiscale, anche se riguarda un altro anno di competenza. Il motore cerca quel cedolino in `cash.payments`; per una mensilità aggiuntiva basta lo stesso tipo e anno. Prima dell’ultimo pagamento applica la [trattenuta del periodo](fiscal.md#withholding-of-a-run). L’ultimo chiude il saldo annuo (art. 23 DPR 600/1973).

- `calculate_tax_year` e `calculate_competence_year` usano i pagamenti già chiusi e quelli previsti, ordinati per data. L'ultimo è il conguaglio.
- `calculate_period` da solo usa i pagamenti chiusi, quello corrente e, se li passi, `PeriodInput.planned_payments`. Altrimenti aggiunge le esecuzioni non pagate del calendario standard CCNL nell'anno fiscale, nei mesi del rapporto. Passa `planned_payments=()` se quello corrente è l'ultimo dell'anno ma il calendario ne prevede altri: per esempio sulla tredicesima, quando lo stipendio di dicembre è pagato dopo il 12 gennaio.
- Se arriva un pagamento non previsto dopo il conguaglio, il motore rifà il conguaglio con imponibili e trattenute progressivi aggiornati e corregge il saldo precedente.

## Piani di competenza e fiscali { #competence-and-tax-year-plans }

`CompetenceYearPlan` elenca le esecuzioni di un anno di competenza: rapporto, datore di lavoro, dati per esecuzione, calendario personalizzato e date di pagamento (`payment_day` oppure `payment_dates`, con chiavi come `periods`). `TaxYearPlan` raccoglie gli anni di competenza pagati in un anno fiscale; usa la data per selezionare i pagamenti, dopo quelli già chiusi in `opening_state`.

Esempio con 14 cedolini per anno di competenza e tredicesima pagata il 28 dicembre:

| Dicembre 2026 pagato il | Pagamenti 2026 | Conguaglio 2026 | Pagamenti 2027 |
|---|---|---|---|
| 28 dicembre 2026 | 14 | tredicesima (28 dicembre) | 14 |
| 12 gennaio 2027 (cassa allargata: conta nel 2026) | 14 | stipendio di dicembre (12 gennaio 2027) | 14 |
| 13 gennaio 2027 | 13 | tredicesima (28 dicembre) | 15, prima il dicembre tardivo |

Per il caso comune usa `calculate_competence_year(plan)`. Calcola prima i pagamenti nell'anno di competenza e chiude l'anno fiscale con `close_tax_year`. Poi quelli pagati nell'anno fiscale successivo, proiettando le esecuzioni standard CCNL ancora da pagare.

`result.next_opening_state` apre l'anno di competenza seguente. È il risultato di `close_tax_year()` se l'ultimo pagamento ha fatto il conguaglio. Altrimenti è lo stato finale, già nell'anno fiscale successivo con dicembre tardivo. `result.conguagli` elenca i pagamenti di conguaglio.

Usa invece `calculate_tax_year` se un pagamento arriva dopo il primo pagamento dell'anno di competenza seguente, per esempio dicembre pagato in giugno. Il piano di competenza non vede quell'anno: metterebbe il pagamento tardivo per primo, prima di quelli già fatti.

Servono le regole fiscali dell'anno di pagamento e quelle INPS dell'anno di competenza: controlla entrambi gli anni nel bundle installato. Per escludere un dicembre tardivo dall'anno fiscale 2026, calcola il 2026 con `calculate_tax_year(TaxYearPlan(tax_year=2026, ...))`.

Se riprendi un piano, i `PaymentId` già chiusi sono saltati. Riprendere dopo k pagamenti dà lo stesso stato finale di un'unica elaborazione; ripetere sullo stato finale non calcola nulla. Una competenza chiusa con altra data o in altro anno fiscale causa `InvalidInputError` (`accrual_state`). Il piano rifiuta uno stato iniziale con totali progressivi ma senza pagamenti: non può sapere quali saltare.

Per interrompere un piano, salvare lo stato e riprendere da giugno, vedi [l’esempio completo](../examples/resume/example.py).
