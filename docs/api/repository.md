# italian_payroll_engine.repository

Usa un `KnowledgeRepository` se devi aggiungere una variante CCNL o un anno assente dal bundle. `PayrollEngine` legge attraverso questo repository ogni CCNL, anno fiscale, tabella delle addizionali, catalogo delle funzioni e limite. Il pacchetto fornisce `BundledKnowledgeRepository`.

Crea di norma un repository che estende quello incluso e modifica solo i metodi di caricamento necessari. L'esempio mostra la firma del metodo, ma non cambia alcuna regola. Per aggiungere un anno, restituisci un `YearRules` valido, delega le altre chiamate al repository incluso e verifica che nessun altro metodo di caricamento usi dati inattesi.

```python
from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.repository import BundledKnowledgeRepository, YearRules


class WithMyYear(BundledKnowledgeRepository):
    def load_year_rules(self, year, sector, num_employees) -> YearRules:
        return super().load_year_rules(year, sector, num_employees)


engine = PayrollEngine(repository=WithMyYear())
```

Ogni servizio riceve il repository passato al motore. Nessuno ripiega sui dati inclusi: un'esecuzione non mescola due fonti. I modelli restituiti sono immutabili; crea una variante con `model_copy(update=...)`.

::: italian_payroll_engine.repository.KnowledgeRepository

::: italian_payroll_engine.repository.BundledKnowledgeRepository

::: italian_payroll_engine.repository.PolicyResolver

::: italian_payroll_engine.repository.bundled_policies

::: italian_payroll_engine.repository.CCNL

::: italian_payroll_engine.repository.YearRules

::: italian_payroll_engine.repository.SurtaxRules

::: italian_payroll_engine.repository.VariablePayRules

::: italian_payroll_engine.repository.FamilyDeductionRules

::: italian_payroll_engine.repository.InpsSickPayRates

::: italian_payroll_engine.repository.InsuredAbsenceRates
