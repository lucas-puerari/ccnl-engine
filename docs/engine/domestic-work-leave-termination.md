# Congedi e cessazione nel lavoro domestico

Vuoi registrare un’aspettativa non pagata dopo la maternità? Usa `ParentalLeaveEvent` per i giorni. Qui la famiglia dichiara anche le ore soggette a contributi rimaste nel mese.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput, PeriodFacts,
)
from italian_payroll_engine.inputs import Permanent, WeeklyHours, ContributableHours
from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="lavoro-domestico-convivente", level_code="BS", contract_type=Permanent(),
            weekly_hours=WeeklyHours(Decimal(54)),
        ),
        employer=EmployerProfile(headcount=Headcount(1)),
        facts=PeriodFacts(
            contributable_hours=ContributableHours(Decimal(190)),
            events=(ParentalLeaveEvent(date(2026, 3, 10), date(2026, 3, 13),
                date(2026, 1, 10), ParentalLeaveTaken(0, 0, 0),
            ),),
        ),
    )
)
print(result.period_net)
```

Risultato:

```text
850.24
```

## Congedi del lavoratore domestico { #leaves-of-a-domestic-worker }

INPS paga direttamente le indennità dei lavoratori domestici (D.L. 663/1979 art. 1 c. 6): la famiglia non le anticipa. Per maternità, dieci giorni del padre e congedo per violenza di genere, il cedolino sottrae i giorni e non mette l'indennità (`insured_absence.inps_pays_directly`). Non ti chiede la paga base né `rmgg` (la retribuzione media giornaliera). Restano i ratei di ferie, tredicesima e TFR dei giorni lavorati (artt. 21 e 25).

| Congedo | Cedolino | Ratei |
|---|---|---|
| Maternità, dieci giorni del padre, violenza di genere | Giorni sottratti; paga INPS | Interi |
| Fino a quattro mesi dopo la maternità (art. 25 c. 7) | Giorni sottratti | Nessuno, nemmeno TFR |
| Infortunio | Tre giorni pagati interamente, poi INAIL | Tredicesima per 10, 45 o 180 giorni secondo anzianità (artt. 29 e 39 c. 3) |

Il congedo parentale di legge non si applica al lavoro domestico (D.Lgs. 151/2001 art. 62). `ParentalLeaveEvent` rappresenta l'aspettativa non pagata dell'art. 25 c. 7. Il motore non controlla né il limite di quattro mesi né la continuità con la maternità.

La malattia matura tredicesima durante il comporto: 10, 45 o 180 giorni secondo anzianità, più metà della durata in caso oncologico (artt. 27 e 39 c. 3). Con un anno di servizio e malattia dal 1 marzo al 30 giugno restano nove dodicesimi.

L'art. 39 c. 3 riconosce la tredicesima durante maternità e infortunio «per la parte non liquidata dagli enti preposti», senza quantificare la detrazione. Il motore paga i ratei interi: per cinque mesi di maternità, CS convivente a 54 ore riceve 580,68 €. Un'altra lettura sottrae la quota già nell'indennità INPS, e ne resterebbero circa 134,28 €. La quota INAIL non è nota.

## Preavviso { #notice }

L'art. 40 lega i giorni a ore settimanali e anzianità. Considera anche questi casi:

- `NoticeIndemnityEvent.maternity_leave_ended_on` raddoppia il preavviso di licenziamento comunicato entro 30 giorni dalla fine del congedo (c. 2).
- `Employment.service_lodging` indica l'alloggio autonomo del datore: 30 giorni fino a un anno di servizio, 60 dopo (c. 3). Chi si dimette li deve interi; se il cedolino li trattiene, `notice_housed_resignation_reading` mostra quanto varrebbe dimezzarli.
- Il ruolo `first_hire_other_region` in `Employment.roles` dà tre giorni per il licenziamento in prova (art. 12 c. 4).
- Con `naspi_case` `PROTECTED_MATERNITY` le dimissioni non richiedono preavviso (art. 25 c. 5) e danno l'indennità di licenziamento: 754,89 € per 15 giorni di C super. L'art. 25 c. 1 richiama la tutela del D.Lgs. 151/2001 art. 55 c. 1; per il padre serve prima il congedo di paternità (art. 55 c. 2).

  È una lettura controversa: l'art. 25 c. 1 dice «con le limitazioni ivi indicate» e l'art. 62 non cita l'art. 55 per i domestici. Con l'altra lettura non è dovuto nulla. `notice_protected_resignation_reading` indica entrambi gli importi.

## Acconto sul TFR { #advance-on-the-tfr }

Il lavoratore può chiedere una volta l'anno fino al 70% del TFR maturato (art. 41 c. 2). Passa `TfrAdvanceEvent` nel periodo del pagamento. Un secondo acconto o uno superiore al 70% viene pagato con un avviso. Esempio: B super convivente, fondo di 1.000,00 €, acconto di 700,00 € il 20 gennaio 2026, fine rapporto il 31 marzo. La rivalutazione dei 300,00 € rimasti è dell'1,4373%; quella dei 700,00 € si ferma allo 0,3630% di gennaio. In tutto sono 6,85 € anziché 14,37 €. Vedi [Acconto TFR](work-rules-taxed-events.md#tfr-advance-during-the-employment).
