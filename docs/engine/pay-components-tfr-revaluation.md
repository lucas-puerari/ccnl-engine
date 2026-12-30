# Rivalutazione del TFR

A dicembre passa il saldo del TFR al 31 dicembre precedente. Il motore lo rivaluta se il bundle contiene l’indice ufficiale dei prezzi necessario. Nell’esempio manca l’indice.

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
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, TfrFundBalance

engine = PayrollEngine.bundled()
result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=12),
        payment_date=date(2026, 12, 23),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
            tfr_fund=TfrFundBalance(2025, Decimal("15000.00")),
            tfr_treasury_fund=True,
        ),
        employer=EmployerProfile(headcount=Headcount(60)),
    )
)
(revaluation,) = (d for d in result.decisions if d.capability == "tfr_revaluation")
print(revaluation.reason_code)
```

Risultato:

```text
price_index_not_published
```

## Rivalutazione al 31 dicembre { #revaluation-at-31-december }

Passa `tfr_fund` come `TfrFundBalance(year, amount)`: saldo presso il datore al 31 dicembre di `year`, già rivalutato e al netto dell'imposta sostitutiva e delle anticipazioni pagate. Include il Fondo Tesoreria, non il fondo pensione. Il cedolino ordinario di dicembre rivaluta il saldo, esclusa la quota maturata nell'anno (art. 2120 c. 4 c.c.). Aliquota: 1.5% più il 75% della crescita dell'indice ISTAT FOI senza tabacchi tra due dicembre (L. 81/1992 art. 4 c. 1). Se cambia la base, moltiplica il rapporto per il coefficiente di raccordo ISTAT: 1.214 dalla base 2015 alla base 2025. L'imposta sostitutiva del 17% riduce il fondo (D.Lgs. 47/2000 art. 11 cc. 3-4).

| Motivo `tfr_revaluation` | Caso | Importo |
|---|---|---|
| `revalued` | Saldo dell'anno precedente e indice di dicembre nel bundle, oppure indice dell'ultimo mese conteggiato alla cessazione | Rivalutazione; input `substitute_tax`, `net_revaluation`; per un datore domestico `worker_substitute_tax` |
| `no_opening_fund` | Saldo zero oppure `tfr_fund=None` per rapporto iniziato nell'anno | `0` |
| `required_fact_missing` | `tfr_fund=None` per rapporto preesistente o senza data d'inizio | `None`, `missing_fact` `tfr_fund` |
| `fund_of_another_year` | `tfr_fund.year` diverso dall'anno precedente | `None`, `missing_fact` `tfr_fund` |
| `price_index_not_published` | Manca nel bundle l'indice di dicembre, dell'ultimo mese alla cessazione o del mese di un acconto | `None` |
| `termination_not_computed` | Cessazione senza ultimo giorno del rapporto | `None` |
| `negative_rate` | Indice sceso tanto da rendere negativa l'aliquota; manca una fonte per applicarla | `None` |

Tranne i primi due motivi, la decisione è `incomplete` e il cedolino non è pagabile. Se l’indice non è ancora nel bundle, il cedolino di dicembre con saldo da rivalutare resta bloccato. La rivalutazione non entra nel libro paga: modifica il fondo, non la paga, il netto o il costo del cedolino.

Per un rapporto iniziato nell'anno il motore presume saldo zero. Se il TFR è stato trasferito con il lavoratore, per esempio ai sensi dell'art. 2112 c.c. o alla riassunzione, passa comunque `tfr_fund`. Il motore non restituisce il saldo: per l'anno seguente calcola `tfr_fund` + `net_revaluation` + le registrazioni annue `tfr_accrual` e `tfr_treasury_fund`, meno le anticipazioni pagate.

Non calcola qui la rivalutazione infrannuale alla cessazione (vedi [Liquidare il TFR](pay-components-tfr-settlement.md)), né l'acconto dell'imposta sostitutiva (90% entro il 16 dicembre), il saldo (16 febbraio), la quota di rivalutazione del Fondo Tesoreria recuperabile dal datore, o il TFR dei dipendenti pubblici gestito dall'INPS. Per questi ultimi `tfr_fund` resta richiesto a dicembre.
