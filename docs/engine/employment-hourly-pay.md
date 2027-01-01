# Paga mensile calcolata a ore

Vuoi pagare un operaio dell’edilizia per le ore effettive? Passa le ore ordinarie lavorate nel mese. Qui sono 160.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput, PeriodFacts,
)
from italian_payroll_engine.inputs import Permanent, WorkerCategory, ContributableHours

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="edilizia-ance", level_code="2", contract_type=Permanent(),
            category=WorkerCategory.OPERAIO,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(ordinary_hours_worked=ContributableHours(Decimal(160))),
    )
)
for decision in result.decisions:
    if decision.capability == "base_salary":
        print(decision.reason_code, decision.amount)
```

Risultato:

```text
pay_chain_paid_by_the_hour 1697.60
hourly_percentage_paid 83.56
cassa_edile_accrued 312.28
```

## Ore dichiarate: edilizia

Con `hourly_pay` (operai edilizia industria), per le `categories` previste il cedolino che paga il mese moltiplica la catena retributiva (minimo, scatti e indennità fisse del livello) divisa per il divisore orario per `PeriodFacts.ordinary_hours_worked`. Anche il part time riceve la tariffa oraria intera sulle ore lavorate. Le `percentages` di base e indennità nominate formano `hourly_percentage_earning`, soggetto a IRPEF ordinaria, INPS e TFR. La quota `cash` si paga con la retribuzione (riposi annui 4.95%); `cassa_edile` matura presso la Cassa Edile, l'ente dell'edilizia che la paga poi al lavoratore, al netto delle trattenute (18.5%, Allegato D). Il `net_rate` sulla base (14.2%) è trattenuto dal netto con `employee_withholding_item` su `bilateral_fund_employee`. Ferie e permessi a ore non sono pagati a giorni; la malattia non detrae giorni. `AbsenceEvent` causa `InvalidInputError`, perché le sue ore sono già escluse dalle ore lavorate. Le mansioni superiori in `ContributableHours.at_levels` sono pagate al livello superiore se esiste `higher_duties` (Edilizia ANCE Art. 3), altrimenti rifiutate. La proiezione IRPEF aggiunge le percentuali di un mese intero a ogni futuro cedolino ordinario. La decisione `base_salary` usa `pay_chain_paid_by_the_hour`. Senza ore non paga nulla e blocca con `missing_fact` `hourly_pay_hours_unknown`.

## Ore dal calendario: portieri

Con `hourly_pay` e `month` (portieri di livello B, D2 e D4), se mancano le ore il motore le conta dai giorni del mese e dalla settimana (`weekly_hours`, `work_pattern`, `full_time_week_days`, `weekly_rest_day`; cinque giorni se non specificati). Sottrae festività e ore delle assenze del cedolino, inclusi permessi pagati da INPS. L'avviso non bloccante `hourly_pay_hours_counted` indica ore e settimana. Se passi `ordinary_hours_worked`, prevale: include ferie e permessi retribuiti, non festività. Una festività vale un sesto della settimana. Le assenze non riducono la paga, perché le ore non sono conteggiate; il TFR conserva la paga per malattia, infortunio o maternità (art. 2120 c. 3 c.c.). Un cambio di livello o ore nel mese è rifiutato.
