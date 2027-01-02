# Permessi di legge

Passa il tipo di permesso e i giorni o le ore. Per un giorno di assistenza ai sensi della legge 104, l’indennità INPS copre la trattenuta.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import DisabilityPermitEvent
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(DisabilityPermitEvent(days=(date(2026, 3, 10),)),)),
    )
)
for item in result.pay_items:
    if item.kind in ('absence_deduction', 'maternity_item'):
        print(item.kind, item.amount)
```

Risultato:

```text
absence_deduction 83.01
maternity_item 83.01
```

## Permessi di legge { #statutory-permits }

### Congedo straordinario { #extraordinaryleaveevent }

Usa `ExtraordinaryLeaveEvent` con `started_on`, `ended_on` e `last_fixed_pay`.

### Riposi per allattamento { #nursingrestevent }

Usa `NursingRestEvent` con `hours` (`LeaveHours`) e `child_born_on`.

### Assistenza o altro permesso { #disabilitypermitevent }

Usa `DisabilityPermitEvent` con `days` o `hours` (`LeaveHours`). Per il permesso medico indica `kind` e `permit_base_pay`.

Passa giorni o ore e tipo di permesso. Il risultato separa la trattenuta dall'indennità.

* L. 104/1992 art. 33 c. 3: tre giorni al mese per ogni persona assistita. Il motore trattiene alla quota giornaliera CCNL e paga l'indennità INPS piena (D.Lgs. 151/2001 art. 43, `maternity_item`), fuori dall'imponibile INPS perché coperta da contributi figurativi (art. 44 c. 2). Restano ratei di tredicesima e ferie (art. 43 c. 2). Il TFR include i giorni secondo la prassi: è una scelta registrata come `disability_permit_tfr`.

    Per ore (`DisabilityPermitEvent.hours`) valgono al massimo tre giorni convertiti in ore: ore settimanali divise per i giorni lavorativi della settimana, per tre (INPS msg. 16866/2007), limite non verificato.

    La trattenuta e l'indennità usano la base oraria CCNL del giorno, quella dello straordinario senza aliquota passata dal chiamante. Se non è ricavabile, nessun importo e `incomplete` con `disability_permit_hours_underived`.

    Usa le ore anche per i due riposi giornalieri dell'art. 33 cc. 2 e 6 e dell'art. 42 c. 1 D.Lgs. 151/2001, cui l'art. 33 c. 4 applica gli artt. 43 e 44.
* L. 106/2025 art. 2: `InsuredPermitKind.MEDICAL` concede dieci ore annue, un evento per ogni malato, almeno un'ora al giorno. INPS paga solo ore intere al 66,66% della media oraria del mese precedente indicata in `permit_base_pay` (circ. 152/2025); `medical_permit` integra secondo il CCNL. Il motore non controlla malattia né tetto annuo.
* Matrimonio: passa `InsuredPermitKind.MARRIAGE` con tutti i `days` a ogni mese interessato. Con `marriage_leave`, INPS paga sette giorni all'operaio (msg. 2951/2023), compensati nel cedolino del primo giorno; il datore paga il resto. Per l'impiegato paga tutto il datore.

    Con `net_basis` l'assegno esente da contributi sostituisce una paga lorda maggiore. Se il datore non versa il contributo CUAF (Cassa unica assegni familiari), non passare l'evento.
* Matrimonio, quanto il CCNL non paga: con `month_hours` il CCNL paga un numero di ore al posto del mese (Tessile-moda artigianato art. 64: 80 ore a operai e apprendisti). Il motore toglie le ore lavorative del congedo oltre quel numero, otto se i quindici giorni ne contengono undici lavorativi, nel mese in cui cadono le ultime.

    Con `after_probation` il CCNL esclude il periodo di prova per le categorie indicate (Telecomunicazioni art. 32 c. 5, operai): resta il solo assegno INPS. Senza `EmploymentPeriod.probation_until` il motore paga tutto con l'avviso non bloccante `marriage_leave_probation_unknown`.
* Riposi nel primo anno del figlio, D.Lgs. 151/2001 artt. 39-41: due riposi di un'ora al giorno, uno se il lavoro dura meno di sei ore, mezz'ora con asilo del datore, raddoppiati nel parto plurimo. Passa le ore: il motore non verifica i limiti.

    Trattiene alla base oraria CCNL e paga tutto come INPS (`maternity_item`, art. 43 c. 1), fuori dall'imponibile INPS per contributi figurativi (art. 44 c. 1); restano nel TFR perché l'art. 39 c. 2 le considera lavorate per la paga. Senza base oraria ricavabile, nessun importo e `incomplete` con `nursing_rest_hours_underived`.
* Congedo straordinario, D.Lgs. 151/2001 art. 42 c. 5: ogni giorno è `absence_deduction` fuori da INPS e TFR, compensato dall'INPS con `maternity_item`.

    Passa l'ultima paga mensile fissa e continuativa in `ExtraordinaryLeaveEvent.last_fixed_pay`, altrimenti `missing_fact`. Il motore aggiunge i ratei delle mensilità aggiuntive, divide per 365 (366 negli anni bisestili) e applica il massimo giornaliero dell'anno (2026: 119,14 €). Se il motore non ha il massimo, paga senza tetto con `extraordinary_leave_ceiling_unknown`. La regola del divisore è il limite dichiarato `extraordinary_leave_daily_base`.

    Non maturano ferie né tredicesima (c. 5-quinquies); nel mese intero non vale il minimale INPS grazie ai contributi figurativi (c. 5-ter).
