# Lavoro a domicilio { #home-work-lavoro-a-domicilio }

Usa `PeriodFacts.home_work` per calcolare la paga a tariffa del lavorante a domicilio. Per esempio, con 1.000,00 € di paga a tariffa la clausola del CCNL paga 220,00 € di indennità indiretta.

Il lavorante a domicilio lavora per un'impresa a casa propria o in un locale di cui dispone. È pagato a cottimo, cioè per pezzo prodotto, secondo una tariffa (L. 877/1973). Non esiste una tariffa nazionale. La clausola è in `parameters.home_work`; il CCNL Area comunicazione artigianato la prevede all'art. 54.

Indica il ruolo `lavorante_a_domicilio` e passa `PeriodFacts.home_work=HomeWorkFacts(tariff_pay=..., measured_hours=...)`, entrambi `Decimal` non negativi:

- `tariff_pay` è la paga lorda a tariffa prima delle percentuali CCNL;
- `measured_hours` sono le ore misurate dalla tariffa, non quelle lavorate.

Se mancano le ore, il cedolino ha un blocco `missing_fact`, salvo tariffa zero. Leggi il [riferimento degli input](../api/inputs.md).

| Su 1.000,00 € a tariffa | Componente | Importo |
|---|---|---|
| Tariffa almeno pari alla paga interna + 7% sulle `measured_hours` | `base_salary` | 1.000,00 € |
| 22% sostitutivo di tredicesima, ferie e festività | `allowance_home_work_indirect` | 220,00 € |
| 3% per macchine, locali ed energia, tassato con avviso | `allowance_home_work_expenses` | 30,00 € |
| 7,4% sostitutivo del TFR (trattamento di fine rapporto), meno lo 0,50% della L. 297/1982 | `tfr` | 67,75 € |

Gli importi sostitutivi dei fondi bilaterali si pagano interi e rientrano nel 22% e nel 3%; senza lavoro nel mese non si paga nulla. Per il minimo INPS servono i giorni retribuiti (`presence_days`), richiesti solo se la paga può essere inferiore al minimo. Il motore rifiuta il cedolino di mensilità aggiuntiva, `LeaveTakenEvent`, part time, apprendistato ed eventi basati sull'orario aziendale, indicando i relativi motivi.
