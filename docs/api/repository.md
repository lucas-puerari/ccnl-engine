# ccnl_engine.repository

Usa un `KnowledgeRepository` se devi aggiungere una variante CCNL o un anno assente dal bundle. `PayrollEngine` legge attraverso questo repository ogni CCNL, anno fiscale, tabella delle addizionali, catalogo delle funzioni e limite. Il pacchetto fornisce `BundledKnowledgeRepository`.

Crea di norma un repository che estende quello incluso e modifica solo i metodi di caricamento necessari. L'esempio mostra la firma del metodo, ma non cambia alcuna regola. Per aggiungere un anno, restituisci un `YearRules` valido, delega le altre chiamate al repository incluso e verifica che nessun altro metodo di caricamento usi dati inattesi.

```python
from ccnl_engine import PayrollEngine
from ccnl_engine.repository import BundledKnowledgeRepository, YearRules


class WithMyYear(BundledKnowledgeRepository):
    def load_year_rules(self, year, sector, num_employees) -> YearRules:
        return super().load_year_rules(year, sector, num_employees)


engine = PayrollEngine(repository=WithMyYear())
```

Ogni servizio riceve il repository passato al motore. Nessuno ripiega sui dati inclusi: un'esecuzione non mescola due fonti. I modelli restituiti sono immutabili; crea una variante con `model_copy(update=...)`.

::: ccnl_engine.repository.KnowledgeRepository

::: ccnl_engine.repository.BundledKnowledgeRepository

::: ccnl_engine.repository.PolicyResolver

::: ccnl_engine.repository.bundled_policies

::: ccnl_engine.repository.CCNL

::: ccnl_engine.repository.YearRules

::: ccnl_engine.repository.SurtaxRules

::: ccnl_engine.repository.VariablePayRules

::: ccnl_engine.repository.FamilyDeductionRules

::: ccnl_engine.repository.InpsSickPayRates

::: ccnl_engine.repository.InsuredAbsenceRates
