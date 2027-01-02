# Maternità e paternità

Vuoi registrare un congedo obbligatorio? Passa le date del congedo e la paga del mese precedente. Qui un giorno di paternità produce una trattenuta e un’indennità INPS.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import PaternityLeaveEvent, InpsSicknessBase
from italian_payroll_engine.inputs import Permanent, WorkerCategory

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            category=WorkerCategory.IMPIEGATO,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(PaternityLeaveEvent((date(2026, 3, 10),), InpsSicknessBase(Decimal(2000), Decimal(0))),)),
    )
)
for item in result.pay_items:
    if item.kind in ('absence_deduction', 'maternity_item'):
        print(item.kind, item.amount)
```

Risultato:

```text
absence_deduction 83.01
maternity_item 72.22
```

## Scegliere l'evento { #other-events }

Passa lo stesso evento a ogni cedolino ordinario interessato. Il motore tratta solo i giorni del mese. Sottrae la quota giornaliera del CCNL o tutta la paga se il congedo copre l'intero mese.

## Congedo obbligatorio { #maternity-and-paternity-leave }

### Paternità { #paternityleaveevent }

Indica `days` e `paternity_base_pay`.

### Maternità { #maternityleaveevent }

Indica `started_on`, `ended_on`, `maternity_base_pay` e, per la continuazione, `first_day_of_leave`.

| Evento | Dati | Indennità |
| --- | --- | --- |
| `MaternityLeaveEvent` | Intervallo e `maternity_base_pay` | L'INPS paga l'80% per ogni giorno di calendario. Il datore anticipa `maternity_item`, fuori dagli imponibili INPS e TFR. Può aggiungere `absence_integration_item` secondo il CCNL. |
| `PaternityLeaveEvent` | Giorni lavorativi nell'ordine e `paternity_base_pay` | L'INPS paga il 100% per 10 giorni, o 20 con `multiple_birth=True`. Per un congedo spezzato indica `days_taken_before`. Verifica eventuali giorni ulteriori nella scheda del CCNL. |

La base giornaliera è la paga precedente divisa per 30 (per un operaio, per i giorni lavorati o pagati), più il rateo giornaliero delle mensilità aggiuntive (D.Lgs. 151/2001, artt. 22, 23, 27-bis e 29). Passala come `InpsSicknessBase`.

## Casi particolari

- Se dividi la maternità in più eventi per nascita o proroga, indica `first_day_of_leave` nei successivi. La durata dell'integrazione decorre da quella data. Una clausola che copre tutto il congedo segue le date passate anche per parto tardivo o proroga. Una seconda fascia può avere aliquota e durata diverse.
- Alcuni CCNL integrano la maternità solo se l'assenza dopo il parto non supera un numero di mesi (Tessile-moda artigianato, ceramica: 7). Indica `long_absence_after_birth`: con `True` l'integrazione non è dovuta. Se non lo indichi, il motore la paga e segnala `maternity_absence_after_birth_assumed`.
- Con `extra_months_withheld`, il rateo INPS (le mensilità aggiuntive comprese nell'indennità) non riduce l'integrazione. Il motore lo registra nei giorni integrati e lo trattiene nella mensilità aggiuntiva come `insurer_ratei_<run>`.
- Se la base manca o è incompleta (operaio o mese non intero senza i giorni), il motore usa la paga corrente senza la parte variabile e segnala `maternity_base_pay_unknown` o `paternity_base_pay_unknown`. Se non conosce categoria o mensilità, usa la paga corrente con l'avviso `maternity_leave_run_pay_fallback` o `paternity_leave_run_pay_fallback`.
- Se il motore non ha il trattamento del CCNL, applica gli importi di legge con `provisional` (`insured_absence_ccnl_not_modelled`). Senza quota giornaliera, non calcola importi e segnala `incomplete` (`insured_absence_without_daily_quota`).

Consulta la [scheda del tuo CCNL](../contracts/index.md) per fasce, durate e articoli.

Per chi lavora nella pubblica amministrazione, leggi [Congedi dei dipendenti pubblici](work-rules-public-leaves.md). Per le altre assenze, vedi [Congedo parentale](work-rules-parental.md), [Permessi di legge](work-rules-permits.md), [Infortuni](work-rules-injury.md) e [Assenze non pagate](work-rules-unpaid.md).

## Leggere il risultato { #reading-the-result }

Cerca le voci in `result.pay_items` e i problemi in `result.issues`. Prima di pagare, controlla [quali problemi bloccano il cedolino](../api/results.md#assurance-and-payability).
