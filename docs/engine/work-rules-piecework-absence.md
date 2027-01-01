# Cottimo nei giorni di assenza { #piecework-of-the-days-away }

Vuoi includere nella paga di assenza la quota che il dipendente avrebbe guadagnato a cottimo, cioè in base alla produzione? Passa la media oraria del trimestre precedente. Cinque giornate da otto ore a 1,50 € l’ora valgono 60 € a paga intera.

```python
from decimal import Decimal
from italian_payroll_engine import PeriodFacts

facts = PeriodFacts(piecework_hourly_average=Decimal("1.50"))
print(facts.piecework_hourly_average * 5 * 8)
```

Risultato:

```text
60.00
```

## Quali ore contano

Usa `PeriodFacts.piecework_hourly_average`, la stessa media usata per le ferie. Passa zero se non c’è cottimo. Controlla se il [CCNL](../contracts/register/index.md) include il cottimo nella paga di assenza e nel TFR. Se lo esclude dal TFR, la media entra solo nella paga.

| Caso | Base |
| --- | --- |
| Giorno di assenza o festività feriale | Ore di `WorkPattern.weekday_hours`. Senza orario per giorno, il motore distribuisce le ore settimanali da lunedì su cinque giorni o sui sei di `full_time_week_days`, tenendo conto di `weekly_rest_day`. |
| Mese intero | 173 ore, proporzionate nel part time, a prescindere dai giorni lavorativi. |
| Frazione di mese | Ore dei giorni, massimo 173. |
| Fascia ridotta | Media alla percentuale della fascia. |
| Paternità obbligatoria e congedo per violenza di genere pagati dall’INPS | Solo base TFR. |
| Congedo per violenza di genere aggiunto dal CCNL | Anche paga ordinaria. |
| Giorni oltre il comporto | Base TFR con paga fissa. Una lettura restrittiva limita il periodo al comporto. |

## Casi particolari

- Senza media, `piecework_hourly_average_unknown` avvisa senza bloccare se il dipendente ha ruolo `cottimista` o ha cottimo nel mese.
- `PieceworkEvent` con garanzia `"average"` usa la stessa media per le ferie. Il motore rifiuta medie diverse e ore datate in un giorno di assenza, per non contarle due volte. Se indichi quelle ore con una data diversa, il motore non le distingue dalle ferie.
- Il giorno dell’infortunio conta come lavorato. Nell’evento di quella data indica le ore perse, pagate per intero. Indica le ore anche negli eventi di matrimonio e permesso: il motore non aggiunge la media da solo.
