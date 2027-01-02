# Lavoro domestico: orari e mansioni particolari

Vuoi pagare due lavoratori che condividono un posto, o chi assiste di notte? Qui una persona copre 30 delle 54 ore del posto. Il lordo è la sua quota.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput, PeriodFacts,
)
from italian_payroll_engine.inputs import Permanent, SharedWeeklyHours, ContributableHours

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="lavoro-domestico-convivente", level_code="B", contract_type=Permanent(),
            weekly_hours=SharedWeeklyHours(Decimal(30), Decimal(54)),
        ),
        employer=EmployerProfile(headcount=Headcount(1)),
        facts=PeriodFacts(contributable_hours=ContributableHours(Decimal(130))),
    )
)
print(result.period_gross)
```

Risultato:

```text
546.20
```

## Lavoro ripartito { #a-shared-job }

Due persone possono dividere un posto (art. 8). Per la paga mensile del convivente passa `SharedWeeklyHours(value, job_hours)` come `weekly_hours`: ciascuno riceve la quota delle ore. B a 30 delle 54 ore del posto prende 546,20 € mensili senza indicare il tempo pieno; B super dell'art. 14 c. 2 a 15 di 30 prende 368,70 €. Per il non convivente pagato a ore basta `WeeklyHours`.

Il motore non sa chi dei due conviva. Per vitto e alloggio applica queste letture:

| Posto | Valore applicato | Tredicesima e TFR mensile | Altra lettura |
|---|---|---|---|
| B, 30 su 54 | 199,80 € interi a ciascuno | 746,00 € e 55,26 € | Proporzionato alle ore: 657,20 € e 48,68 € |
| B super art. 14 c. 2, 15 su 30 | Proporzionato alle ore | 468,60 € e 34,71 € | Intero se convivono entrambi: 568,50 € e 42,11 € |

Chi non convive non riceve quel valore.

## Assistenza notturna e sostituti nei riposi { #night-care-and-relief-carers }

I file convivente e non convivente includono anche:

| Livelli | Attività | Tabella | `weekly_hours` |
|---|---|---|---|
| `BS_NOTTE`, `CS_NOTTE`, `DS_NOTTE` | Assistenza fra 20 e 8 (art. 10) | D, mensile | 48 |
| `PRESENZA_NOTTE` | Presenza fra 21 e 8 (art. 11) | E, mensile | 30 |
| `CS_RIPOSI`, `DS_RIPOSI` | Sostituzione nei riposi degli assistenti a tempo pieno (art. 14 c. 9) | G, oraria | Ore lavorate |

D ed E pagano un importo mensile indipendente dalle ore. Indica le ore convenzionali: otto o cinque al giorno su sei giorni (artt. 10 c. 3 e 11 c. 3). Oltre il limite ottieni `InvalidInputError`; sotto cambia solo la paga oraria.

La maggiorazione notturna del 20% non si applica a questi lavoratori (art. 14 c. 6). Al non convivente di assistenza notturna spettano colazione, cena e posto per dormire, inclusi in tredicesima e TFR come per il convivente.

Per il lavoro aggiuntivo durante la presenza notturna non usare `OvertimeEvent`: il motore lo rifiuta per `PRESENZA_NOTTE` (art. 11 c. 2). Passa `PresenceWorkEvent` con ore giornaliere, ore fra 22 e 6 e livello delle mansioni. Si aggiunge alla Tabella E e al TFR (art. 41 c. 1: «sull'ammontare delle retribuzioni percepite nell'anno»).

| Due ore di B super | Paga |
|---|---|
| Fuori dalle 22 alle 6 | 2 × 7,45 € della Tabella C = 14,90 € |
| Fra le 22 e le 6 | Maggiorazione 20% (art. 14 c. 6) = 17,88 € |
| Domenica o festivo (`rest_day_or_holiday`) | Solo maggiorazione 60% (artt. 13 c. 4 e 16 c. 3) = 23,84 € |

Il testo non specifica la maggiorazione per queste mansioni. Il motore applica il 20%, lettura favorevole al lavoratore; `presence_work_night_premium` indica entrambi gli importi.

Aggiungi le ore a `contributable_hours`: le cinque ore giornaliere della presenza non le comprendono (art. 11 c. 3). Il riposo non pagato il giorno dopo una domenica lavorata non cambia gli importi e non è gestito.

## Festività del lavoratore a ore { #holidays-of-the-hourly-worker }

Il lavoratore a ore riceve ogni festività, anche in un giorno non lavorato, per un sesto delle ore settimanali (art. 16 c. 2). La paga mensile contiene già le festività nei giorni lavorati. Una festività dal lunedì al sabato senza ore in `Employment.work_pattern` aggiunge 1/26 della paga mensile: B super dal lunedì al venerdì riceve 49,67 € in più per sabato 25 aprile 2026. Senza le ore di ciascun giorno non aggiunge nulla e segnala `holiday_weekdays_unknown`.

## Trasferimento { #transfer }

`TravelAllowanceEvent` con `relocation` paga il 20% della retribuzione globale dei primi 15 giorni nel nuovo comune (art. 32 c. 2): 125,32 € per B super convivente. Indica tutto il trasferimento in un solo evento. Il rimborso delle spese di viaggio e trasporto (c. 3) non è retribuzione e non viene calcolato.
