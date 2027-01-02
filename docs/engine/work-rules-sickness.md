# Malattia: base INPS ed episodi { #sickness-inps-base-and-episodes }

Vuoi controllare su quale paga l’INPS calcola l’indennità di malattia? Passa la paga del mese precedente. Nell’esempio l’impiegato ha una paga teorica di 2.400 € a febbraio. Il motore aggiunge la quota di tredicesima prima di dividere per 30.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import Permanent, WorkerCategory

episode = SicknessEpisode(
    "cert-1", date(2026, 3, 9), date(2026, 3, 13),
    inps_base=InpsSicknessBase(Decimal("2400"), Decimal("0")),
)
result = PayrollEngine.bundled().calculate_period(PeriodInput(
    run=PayrollRun.regular(year=2026, month=3),
    payment_date=date(2026, 3, 27),
    employment=Employment(
        ccnl_id="metalmeccanico-federmeccanica", level_code="C3",
        contract_type=Permanent(), category=WorkerCategory.IMPIEGATO,
    ),
    employer=EmployerProfile(headcount=Headcount(50)),
    facts=PeriodFacts(events=(episode,)),
))
for decision in result.decisions:
    if decision.capability == "sickness" and "inps_daily_base" in decision.inputs:
        print(f"{decision.inputs['inps_daily_base']:.2f}")
```

Risultato:

```text
86.67
```

## Base giornaliera INPS { #inps-daily-base }

In `SicknessEpisode.inps_base` indica, per il mese subito precedente:

- la retribuzione teorica UniEmens (la denuncia mensile all’INPS);
- i giorni lavorati o pagati;
- le somme ricorrenti dell’anno;
- per un mese incompleto, la paga mensile piena.

Il motore usa il CCNL vigente in quel mese per calcolare la quota mensile delle mensilità aggiuntive sulla paga piena. Paga e quota danno la retribuzione media globale giornaliera (RMGG), base dell’indennità INPS.

| Categoria | RMGG |
| --- | --- |
| Impiegato, quadro, dirigente | (Paga + quota) / 30 |
| Impiegato, mese incompleto | Paga / giorni lavorati o pagati (incluse domeniche e festività pagate) + quota / 30 |
| Operaio | Paga / giorni lavorati o pagati + quota / 25 |
| Spettacolo (`SpettacoloSicknessBase`) | Paga degli ultimi 40 contributi giornalieri, tredicesima e premi inclusi, divisa per il loro numero. Massimo 100 € per tempo determinato. |

La base resta fissa per l’episodio. Una variazione di paga cambia la trattenuta e l’integrazione del datore, non l’indennità INPS. Una ricaduta senza base propria eredita quella dell’episodio precedente.

Se la base non è utilizzabile, il motore simula l’indennità con la quota giornaliera del CCNL. `sickness_inps_base_unknown` blocca il pagamento (`missing_fact` su `inps_base`). Controlla la base nella catena di ricadute, la categoria, i giorni dell’operaio, la paga piena per il mese incompleto dell’impiegato o i contributi giornalieri dello spettacolo.

## Giorni e riposo settimanale { #days-and-weekly-rest }

La quota di malattia del CCNL esclude `Employment.weekly_rest_day` (domenica se non lo indichi). La domenica conta se il riposo cade altrove.

Una festività sul riposo segue la regola festiva di malattia o infortunio, salvo che la quota festività la paghi già.

Con una base INPS dichiarata contano:

- per l’operaio i feriali, incluso il sabato della settimana corta, ma non domeniche e festività nazionali;
- per impiegati e lavoratori dello spettacolo tutti i giorni tranne le festività di domenica.

Per l’INPS conta la domenica anche se il riposo cade altrove.

Senza base dichiarata il motore usa i giorni pagabili del CCNL. Tra le festività nazionali conta il 4 ottobre dal 2026.

Fonti: circolari INPS 134368 A.G.O. 14/1981, punto 11; 55/2024, Allegato 1, punti 7.2.1 e 7.2.2; 132/2021, punto 2.4 (spettacolo); L. 260/1949 e successive modifiche (festività).

## Malattie cumulate fra episodi { #sickness-counted-over-several-episodes }

Il **comporto** è il periodo durante il quale il CCNL conserva il posto. La durata della paga intera può essere più breve. Alcuni CCNL sommano più episodi: controlla [la finestra e lo storico da fornire](work-rules-sickness-history.md#sickness-counted-over-several-episodes). Senza regola di cumulo, il motore conta solo l’episodio e le sue ricadute (`sickness_cumulation_window`).

## Mesi di una fascia { #months-of-a-tier }

Di norma un mese di fascia vale 30 giorni. Con `calendar_months` una malattia continuativa segue i mesi del calendario dal primo giorno. Se c’è una ricaduta, somma i giorni dell’episodio precedente in mesi da 30 giorni. Per le fasce di paga vedi [Cedolino di malattia](work-rules-sick-pay.md#sickness).

## Cottimo nei giorni di assenza { #piecework-of-the-days-away }

Se il CCNL include il cottimo nella paga di assenza, passa la [media oraria del trimestre precedente](work-rules-piecework-absence.md#piecework-of-the-days-away).
