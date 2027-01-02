# Retribuzione a tempo parziale

Indica le ore della settimana lavorata e quelle di una settimana a tempo pieno. Nell’esempio 20 ore su 40 dimezzano il lordo.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, WeeklyHours

engine = PayrollEngine.bundled()


def gross(weekly_hours: WeeklyHours | None = None) -> str:
    employment = Employment(
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        contract_type=Permanent(),
        weekly_hours=weekly_hours,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=employment,
            employer=EmployerProfile(headcount=Headcount(50)),
        )
    )
    return str(result.period_gross)


print("Tempo pieno:", gross())
print("Metà orario:", gross(WeeklyHours(Decimal(20))))
```

Risultato:

```text
Tempo pieno: 2158.26
Metà orario: 1079.13
```

## Part time { #part-time }

Passa `weekly_hours` e `full_time_weekly_hours` in `Employment`. Sono `WeeklyHours`: un `Decimal` maggiore di zero, non oltre 168, con al massimo due decimali (`Decimal("37.5")` significa 37 ore e 30 minuti; un `int` viene rifiutato). `weekly_hours` non può superare `full_time_weekly_hours`. Il motore ricava il rapporto tra i due e riduce la retribuzione contrattuale: 20 ore su 40 dimezzano il minimo mensile.

## Lavoro domestico

Per gran parte dei contratti mensilizzati servono entrambi i valori. Nel lavoro domestico, il non convivente ha 40 ore a tempo pieno come default; il convivente a orario ridotto riceve un importo fisso fino a 30 ore. Leggi [Lavoro domestico](domestic-work.md#convivente-vs-non-convivente). La fascia fino a 24 ore settimanali dipende dalla paga oraria effettiva (circ. INPS 9/2026): retribuzione mensile comprensiva di vitto e alloggio, distribuita su `weekly_hours` x 52 / 12 ore, più la tredicesima. Il cedolino della tredicesima non addebita ore INPS proprie.

## Distribuzione delle ore, part time verticale e misto { #hours-of-each-day-vertical-and-mixed-part-time }

Imposta `Employment.work_pattern` con un `WorkPattern`. Se le ore sono distribuite su ogni giorno della settimana a tempo pieno (cinque, oppure sei se lo indica `full_time_week_days`), il part time è orizzontale. Con meno giorni o solo alcuni `months` è verticale o misto.

| Campo | Cosa indica | Quando serve |
|---|---|---|
| `weekday_hours` | Ore dei sette giorni, da lunedì. Devono sommare `weekly_hours`. | Per esempio 8 ore da lunedì a mercoledì. Se `weekly_hours=None`, la somma diventa l'orario: (4, 4, 4, 4, 4, 0, 0) dà 20 ore. |
| `months` | Mesi di calendario lavorati, per esempio `frozenset(range(1, 7))` da gennaio a giugno. Da soli non indicano ore. | `weekly_hours` descrive la settimana nei mesi lavorati (40 per una settimana piena), non la media annua: altrimenti dimezzi due volte retribuzione e ferie. |

Il rapporto del part time dipende sempre da `weekly_hours`: 24 ore su tre giorni pagano quanto 24 su cinque.

In un mese fuori da `months`, il cedolino ordinario o di cessazione non paga il mese. La decisione `base_salary` indica `vertical_part_time_month_not_worked`, con `month_worked=false`; il minimo INPS indica `month_not_worked`.

In quel mese:

- il fondo contrattuale non è dovuto;
- quello sanitario resta dovuto, senza trattenere la quota del lavoratore (`contractual_fund_share_not_withheld`, vedi [Fondi del datore di lavoro](pay-components-funds.md));
- un `SicknessEpisode` è rifiutato (`InvalidInputError`);
- un `SickLeaveEvent` paga invece l'importo che passi, e il cedolino non è pagabile.

I mesi non lavorati non maturano ratei delle mensilità aggiuntive: da gennaio a giugno maturi metà tredicesima, calcolata sulla paga del mese di pagamento. La previsione annua usata per le trattenute IRPEF lascia fuori i mesi futuri non lavorati. Le mensilità aggiuntive pagate in quei mesi restano, con i ratei dei mesi lavorati.

Se cambi orario con `EmploymentChange`, anche durante il mese, ciascun rateo usa le ore del proprio mese di maturazione, compresi quelli liquidati alla cessazione.

## Cosa non calcola

Per chi è pagato a mese, i mesi parziali (assunzione, cessazione, assenza non retribuita) seguono le quote giornaliere CCNL del calendario, non `weekday_hours`. `weekday_hours` decide però se il mese di assunzione o cessazione è [pagato intero](employment-period.md). Per chi è pagato a ore, dà le ore di ogni giorno.

Il motore non gestisce ore variabili senza una modifica dichiarata (clausola elastica), né i giorni di detrazione dell'art. 13 TUIR nei mesi non lavorati: conta i giorni di calendario del rapporto. Non calcola:

- il fondo contrattuale sui ratei delle mensilità aggiuntive liquidati in un mese non lavorato;
- il minimo contributivo settimanale INPS per l'accredito pensionistico (per nessun lavoratore);
- le clausole CCNL che pagano diversamente il part time verticale, per esempio ratei calcolati sulle ore dell'anno.
