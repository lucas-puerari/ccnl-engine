# Eventi degli operai agricoli

Vuoi registrare una sospensione, un infortunio o ore abituali di notte o nei festivi? Per le sospensioni, indica le ore perse e i giorni CISOA già contati nell’anno.

```python
from datetime import date
from decimal import Decimal
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent

stop = WeatherStopEvent(days=(WeatherStopDay(date(2026, 3, 10), Decimal("8")),), days_in_year=0)
print(stop.days[0].day, stop.days[0].hours, stop.days_in_year)
```

Risultato:

```text
2026-03-10 8 0
```

## Giornate CISOA dell'operaio agricolo { #days-of-cisoa-of-a-farm-worker }

La CISOA è la Cassa integrazione salariale degli operai agricoli.

Con `WeatherStopEvent` e la regola `farm_stop` (operai agricoli art. 64), ogni giornata intera riduce il mese di un ventiseiesimo. Il datore anticipa l'80% della paga giornaliera con i ratei delle mensilità aggiuntive, meno il 5,84%, senza massimale (L. 457/1972, D.Lgs. 148/2015 art. 18 c. 2). Aggiunge all'imponibile INPS il 10% della paga contrattuale, scatti inclusi.

Il limite è 90 giorni annui: se `days_in_year` manca quando potresti superarlo, c'è `missing_fact`. `other_cause` indica una sospensione non meteorologica.

Da luglio a dicembre 2026, per maltempo paga INPS, anche per tempi determinati e mezze giornate (messaggio INPS 2418/2026): il motore registra solo il 10%. INPS calcola l'80% sulla paga del mese precedente, `daily_pay_before` (media giornaliera senza ratei). Se manca, usa il mese corrente; nel mese di una nuova tabella segnala `missing_fact` `farm_stop_pay_before_unknown`.

## Infortunio del florovivaista { #injury-of-a-florovivaista }

Con `injury_rules.february_wage` (operai florovivaisti art. 62), l'integrazione porta l'indennità INAIL alla paga contrattuale giornaliera del 1 febbraio dell'anno: minimo, elemento provinciale e scatti di quel giorno divisi per 26. Puoi sostituirla con `WorkInjuryEvent.contractual_wage_by_year`. Se l'elemento provinciale decorre dopo, il motore usa la paga del mese e segnala `missing_fact` `injury_reference_wage_unknown`.

Se una cassa extra legem (oltre quelle di legge) provinciale paga le integrazioni dell'art. 62 ai lavoratori delle imprese associate, imposta `EmployerProfile.extra_legem_fund_member` a true: il datore non paga né l'integrazione per infortunio né il 25% per malattia. Se il dato manca, paga il datore.

Chi è a tempo determinato ha l'integrazione dal giorno 31 del rapporto, fino a 45 giorni per anno solare (`injury_rules.fixed_term`). Indica gli eventuali giorni di infortuni precedenti in `top_up_days_in_year`; se mancano, il motore ne conta zero e segnala `missing_fact` `injury_top_up_days_unknown` quando si potrebbe superare 45.

La clausola richiede trenta giorni consecutivi di lavoro: se paghi l'integrazione, o il 25% per malattia, prima di cinque settimane dall'assunzione, ricevi `continuous_work_assumed`.

## TFR di notti e festivi abituali dell'operaio agricolo { #tfr-of-the-regular-nights-and-holidays-of-a-farm-worker }

Per operai agricoli a tempo determinato, art. 58, il TFR è il 10% della paga per le ore di lavoro non ordinario non occasionali e l'8,63% per le altre. Lo straordinario `non_occasional` usa il 10%. Le ore ordinarie notturne o festive `regular`, e le notti di turno salvo indicazione di occasionalità, aggiungono la differenza dell'1,37%. A queste aliquote, superiori alla quota di legge, non si sottrae lo 0,50% della L. 297/1982 art. 3 previsto per i lavoratori a tempo indeterminato.
