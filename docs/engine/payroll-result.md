# Leggere le voci e i totali { #output-periodresult }

Vuoi riportare le voci del risultato nel cedolino del tuo programma? Associa al codice del motore il codice che usi. Qui `0001` identifica la paga base. Il netto rimane quello calcolato dal motore.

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

engine = PayrollEngine.bundled()
employment = Employment(
    ccnl_id="metalmeccanico-federmeccanica",
    level_code="C3",
    contract_type=Permanent(),
)
employer = EmployerProfile(headcount=Headcount(50))

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=employment,
        employer=employer,
    )
)
for line in result.payslip_lines({"base_salary_earning": "0001"}):
    if line.voce == "0001":
        print(line.voce, line.unit, line.quantity)
print("Netto:", result.period_net)
```

Risultato:

```text
0001 units 1
Netto: 1777.09
```

## Importi, voci e controlli

| Campo | Cosa leggere |
|---|---|
| `period_gross`, `period_net`, `period_employer_cost` | Lordo prima delle trattenute per assenza, netto e costo del datore. |
| `unpaid_absence_deduction` | Paga trattenuta per assenze non retribuite. |
| `pay_items`, `ledger_entries` | Voci prodotte e registrazioni contabili. |
| `is_payable`, `blockers`, `issues` | Se puoi pagare, cosa lo impedisce e quali segnalazioni restano. |
| `assurance`, `mode`, `rulesets` | Affidabilità, modalità (simulazione di default) e regole lette, con id, hash, tipo e stato. |
| `decisions`, `capability_report` | Esiti e dati di ogni funzione applicata. |
| `closing_state` | Stato finale da passare al cedolino successivo. |

## Righe e progressivi

`payslip_lines()` trasforma le registrazioni in righe di cedolino. Ogni `PayslipLine` espone voce (codice del fornitore se `voci` associa quello del motore, per esempio `{"base_salary_earning": "0001"}`), quantità, unità (ore, giorni o unità), tariffa unitaria e importo nelle competenze o trattenute. Competenze meno trattenute danno `period_net`: non devi rifare il calcolo. Una riga di legge (INPS, IRPEF, addizionale) usa come chiave il conto in cui viene registrata e non ha quantità. Ogni voce retributiva espone `voce_code`, `unit`, `voce_quantity`, `rate` e `side`.

`progressives` mostra, alla chiusura del cedolino, lordo, imponibile, contributi INPS del lavoratore, IRPEF e addizionali dell'anno fiscale; imponibile INPS dell'anno di competenza; TFR maturato presso il datore di lavoro (`tfr_accrued`); e, per cedolino ordinario o cessazione, ratei maturati di ogni mensilità aggiuntiva alla fine del mese (`extra_months`). Ogni `ExtraMonthProgress` indica i mesi della finestra corrente e la quota di stipendio mensile maturata. Sono i ratei della finestra lasciata nello stato finale, contati prima che il pagamento o la cessazione li rimuova. Le assenze che fermano la maturazione contano se sono nel cedolino, nei cedolini precedenti conservati nello stato o, nel piano annuale, negli altri cedolini.

`CompetenceYearResult` e `TaxYearResult` sommano i cedolini in `annual_gross`, `annual_net` e `annual_employer_cost`. Conservano tutti i `PeriodResult` in `period_results` ed espongono `assurance` complessiva, `is_payable`, `blockers`, `rulesets`, `issues`, `decisions`, `closing_state` dell'ultimo cedolino, pagamenti di conguaglio (`conguagli`) e `next_opening_state`. `TaxYearResult` elenca anche i `payments` dell'anno fiscale e il suo `conguaglio`. Leggi [come si determina l'affidabilità](../trust/reading-a-result.md).

## Ricostruire il calcolo { #computation-chain }

Vedi [Ricostruire una riga](trace-a-line.md) per collegare importo, regola ed esito.
