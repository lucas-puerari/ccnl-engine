# Imponibile INPS per competenza

Vuoi sapere in quale anno contano i contributi di dicembre pagato tardi? Il cedolino sotto è pagato il 13 gennaio. Il primo anno stampato è quello INPS, il secondo quello fiscale.

```python
from datetime import date

from italian_payroll_engine import (
    CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine,
    TaxYearPlan,
)
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()
employment = Employment(
    ccnl_id="metalmeccanico-federmeccanica", level_code="C3",
    contract_type=Permanent(),
)
employer = EmployerProfile(headcount=Headcount(50))
plan_2027 = CompetenceYearPlan(year=2027, employment=employment, employer=employer)
plan_2026 = CompetenceYearPlan(
    year=2026, employment=employment, employer=employer,
    payment_dates={12: date(2027, 1, 13)},
)
tax_2026 = engine.calculate_tax_year(
    TaxYearPlan(tax_year=2026, competence_years=(plan_2026,))
)
tax_2027 = engine.calculate_tax_year(
    TaxYearPlan(
        tax_year=2027,
        competence_years=(plan_2026, plan_2027),
        opening_state=tax_2026.next_opening_state,
    )
)
december = tax_2027.period_results[0]
print(december.closing_state.accrual.inps_bases[0].year, december.closing_state.tax_year)
```

Risultato:

```text
2026 2027
```

## Imponibile INPS per competenza { #inps-base-by-competence }

I contributi INPS seguono il mese di competenza, qualunque sia la data di pagamento. Il massimale IVS (il tetto ai contributi per la pensione) limita l'imponibile dell'anno solare (art. 2 c. 18 L. 335/1995; circolare INPS 237/2016 parr. 2.1 e 3.1). `accrual.inps_bases` conserva un `InpsBaseYtd(year, own, other_employers)` per anno, anche dopo `close_tax_year`.

Dicembre 2026 pagato il 13 gennaio 2027 è reddito IRPEF 2027 ma imponibile INPS 2026, con aliquote e massimale 2026. L'esecuzione usa regole INPS della competenza e IRPEF della cassa. Dicembre 2025 tardivo richiede tabelle INPS 2025, assenti dal motore (`UnsupportedTaxYearError`).

Il massimale è per lavoratore: conta anche l'imponibile di altri rapporti precedenti o simultanei nell'anno (circolare 237/2016 par. 3.1, Certificazione Unica (CU) del precedente datore o dichiarazione del lavoratore). Passalo in `CurrentYearTaxFacts.other_employment_inps_base` oppure importa `InpsBaseYtd.other_employers`. `None` è ignoto e blocca (vedi [stato iniziale](opening-state.md#inps-base-of-other-employments)).

L'altro imponibile qui non genera contributi ordinari. Riduce però lo spazio sotto il massimale per questo rapporto. Conta anche per l'addizionale dell'1%: il conguaglio la calcola su tutti i rapporti e toglie il già trattenuto.

Gli elementi variabili di dicembre liquidati in gennaio possono seguire aliquote e massimale di gennaio (DM 7.10.1993). Il motore non gestisce questa opzione e attribuisce tutto al mese di competenza.
