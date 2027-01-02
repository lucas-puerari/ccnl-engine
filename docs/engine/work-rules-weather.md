# Sospensioni per maltempo

Registra le ore in cui il cantiere si ferma. Indica quante ore il lavoratore è rimasto sul posto. L’esempio registra otto ore di fermo, tutte trascorse sul posto.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent
from italian_payroll_engine.inputs import Permanent, ContributableHours, WorkerCategory

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="edilizia-ance", level_code="3", contract_type=Permanent(),
            category=WorkerCategory.OPERAIO, full_time_week_days=5,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(
            ordinary_hours_worked=ContributableHours(Decimal(168)),
            events=(WeatherStopEvent((
                WeatherStopDay(date(2026, 3, 3), Decimal(8), Decimal(8)),
            )),),
        ),
    )
)
for item in result.pay_items:
    if item.kind in ('maternity_item', 'absence_integration_item'):
        print(item.kind, item.amount)
```

Risultato:

```text
maternity_item 73.12
absence_integration_item 35.38
```

## Sospensioni per maltempo { #weather-stops }

### Registrare ore e giorni { #weatherstopevent }

Passa un `WeatherStopDay` per ogni data. Non includere le ore di fermo in `ordinary_hours_worked`.

`WeatherStopEvent` è un evento per cedolino per un lavoratore edile pagato a ore. Le ore di fermo non sono ore lavorate (Edilizia ANCE artt. 8-9, `weather_stop`).

Il datore anticipa la cassa integrazione (D.Lgs. 148/2015) come `maternity_item`. Per ogni ora vale il minore tra l'80% della paga e il massimo mensile edile diviso per le ore mensili a tempo pieno (INPS circ. 4/2026, msg. 17610/2012), meno il 5,84%. Vale fino alle ore CCNL (150 meno `pending_hours`).

Nei giorni con più di due ore di fermo, la soglia del CCNL, il datore paga per le ore `on_site` (trascorse sul posto) anche la differenza fino alla paga piena, come `absence_integration_item` nell'imponibile INPS; se il dato manca compare `missing_fact` `weather_stop_on_site_unknown`.

Il TFR comprende tutte le ore. Senza massimo annuale non registra nulla (`weather_stop_maximum_unknown`); lo stesso vale senza regola CCNL (`weather_stop_not_modelled`). Il recupero di un anticipo rifiutato dall'INPS non è modellato.

Per il settore agricolo vedi [giornate CISOA](work-rules-farm.md#days-of-cisoa-of-a-farm-worker).
