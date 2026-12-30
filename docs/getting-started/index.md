# Per iniziare { #get-started }

Calcola la paga di gennaio 2026 per un dipendente a tempo indeterminato nel commercio. Vedrai il lordo (prima delle trattenute), il netto (dopo le trattenute) e se il risultato è utilizzabile per pagare.

## Installa { #install }

Con Python 3.12 o successivo, installa il pacchetto in un ambiente virtuale attivo:

```bash
python -m pip install italian-payroll-engine
```

Per ripetere il calcolo con le stesse regole, fissa la versione del pacchetto. Gli aggiornamenti possono cambiare gli importi.

## Calcola un mese { #calculate-a-month }

Salva il codice in `primo_calcolo.py` ed esegui `python primo_calcolo.py`. La richiesta indica il mese, il giorno di paga, il contratto collettivo (CCNL), il livello nella tabella delle paghe e il numero di dipendenti dell'azienda.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)

print(f"Lordo: {result.period_gross:.2f} euro")
print(f"Netto: {result.period_net:.2f} euro")
print("Si può pagare:", "sì" if result.is_payable else "no")
```

## Leggi il risultato { #read-the-result }

Otterrai:

```text
Lordo: 1781.68 euro
Netto: 1527.85 euro
Si può pagare: no
```

Il netto è una stima. Mancano dati, tra cui il comune di residenza. Non pagare in base a questi importi. Leggi i motivi in `result.blockers`, fornisci i dati mancanti e ripeti il calcolo. Vedi [come leggere i blocchi](../trust/reading-a-result.md).

## Riferimenti

- [Confronta una busta paga](../examples.md#check-a-payslip) o [simula un anno](../examples.md#simulate-a-year-of-pay). Per provare senza Python, usa la [demo](../../demo/).
- [Trova contratto e livello](../examples.md#find-a-ccnl-and-its-levels) e controlla la [copertura delle funzioni](../contracts/capability-matrix.md).
- [Integra il motore](../engine/integration.md), consulta il [riferimento API](../api/index.md) e scopri [quali regole sono verificate](../trust/what-is-verified.md).
