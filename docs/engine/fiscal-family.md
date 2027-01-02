# Detrazioni per familiari a carico

Vuoi ridurre l’IRPEF per un familiare a carico? Passa la sua situazione e il reddito dell’anno. Qui il coniuge non ha redditi propri e rispetta il requisito di residenza.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput, PeriodFacts,
)
from italian_payroll_engine.inputs import Permanent, CurrentYearTaxFacts, Dependent, FamilyComposition

family = FamilyComposition(dependents=(
    Dependent("spouse", own_income=Decimal(0), residency_eligibility=True,
              dependent_from=None, dependent_until=None),
))
result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(family_composition=family),
        current_year=CurrentYearTaxFacts.employment_only(2026, date(2026, 3, 1)),
    )
)
for decision in result.decisions:
    if decision.capability == "family_deductions":
        print(decision.reason_code, decision.amount)
```

Risultato:

```text
deductions_applied 690.00
```

## Detrazioni per familiari (art. 12 TUIR) { #family-deductions-art-12-tuir }

Per l’art. 12 TUIR conta il reddito complessivo. Somma il reddito da lavoro previsto per l’anno, quello degli altri datori e gli altri redditi in `CurrentYearTaxFacts`. Escludi il reddito dell’abitazione principale (c. 4-bis).

| Familiare | Importo annuo; R è il reddito complessivo |
|---|---|
| Coniuge, lett. a | `800 − 110 × R/15.000` fino a 15.000 €; 690 € fino a 40.000 €; `690 × (80.000 − R)/40.000` fino a 80.000 € |
| Aumento coniuge, lett. b | +10 € oltre 29.000 € fino a 29.200 €; +20 € fino a 34.700 €; +30 € fino a 35.000 €; +20 € fino a 35.100 €; +10 € fino a 35.200 € |
| Figlio, lett. c | `950 × (C − R)/C`, C = 95.000 € più 15.000 € per ogni figlio avente diritto dopo il primo; da 21 a 29 anni, da 30 solo con disabilità (art. 3 L. 104/1992) |
| Ascendente, lett. d | `750 × (80.000 − R)/80.000`, solo se convive con il lavoratore |

- **Rapporti, c. 4:** tronca ogni rapporto a quattro decimali prima di moltiplicarlo. Se è zero o negativo non spetta la detrazione; per figli e ascendenti non spetta neppure con rapporto pari a uno (nessun reddito).
- **Mesi, c. 3:** conta sia il mese iniziale sia quello finale. `Dependent.dependent_from` e `dependent_until` delimitano la condizione (matrimonio, separazione, convivenza); per i figli conta dal mese dei 21 anni al mese dei 30. Moltiplica l'importo annuo per mesi su dodici e per `allocation_pct`, poi arrotonda una sola volta al centesimo.
- **Reddito proprio, c. 2:** massimo 2.840,51 €, oppure 4.000 € per il figlio che compie al massimo 24 anni nell'anno; vale per tutto l'anno secondo le istruzioni 730 dell'Agenzia delle Entrate.
- **Genitore solo, lett. c, ultimo periodo:** con `FamilyComposition.sole_parent`, il figlio maggiore avente diritto prende la detrazione per coniuge se più alta.

Dichiara le condizioni in `Dependent`: il motore non può verificarle. `None` significa sconosciuto, non soddisfatto.

| Campo | Per chi | Cosa indica e quando serve |
|---|---|---|
| `own_income` | Ogni familiare | Il limite di reddito proprio del c. 2: 2.840,51 €, oppure 4.000 € per un figlio fino a 24 anni. |
| `residency_eligibility` | Ogni familiare | Il c. 2-bis esclude la detrazione per familiari residenti all'estero se il contribuente non è cittadino italiano, UE o di uno Stato SEE. `True` se il lavoratore ha tale cittadinanza oppure il familiare non risiede all'estero. |
| `cohabiting` | Ascendente | La convivenza richiesta dalla lett. d. |
| `allocation_pct` | Figlio, ascendente | Per genitori non separati legalmente ed effettivamente, la lett. c assegna il 50% ciascuno, oppure il 100% al genitore con reddito più alto previo accordo. Esistono regole per i separati; se un coniuge è fiscalmente a carico dell'altro, quest'ultimo prende tutto. La lett. d ripartisce pro quota fra gli aventi diritto. Poiché il motore non conosce separazione, accordo o reddito dell'altro genitore, non presume una quota. La detrazione del coniuge non si divide: accetta solo `None` o `100`. |

Se un familiare potrebbe avere diritto in un mese ma manca una condizione, non riceve detrazioni. La decisione `required_fact_missing` indica `inputs["missing_facts"]`; per ogni campo compare il problema `dependent_condition_unknown` (`incomplete`, `fact` uguale al nome del campo) e un blocco `missing_fact`.

Una condizione ignota non blocca se il familiare non può aver diritto, per esempio figlio sotto i 21 anni per tutto l'anno o ascendente dichiarato non convivente. L'intervallo non ha default: passa `dependent_from=None` e `dependent_until=None` per gli estremi aperti.

La decisione `family_deductions` registra reddito, mesi e importo per rapporto:

| Ragione | Stato | Quando |
|---|---|---|
| `deductions_applied`, `no_deduction_due` | `final` | Reddito complessivo noto; oppure reddito non necessario perché nessuno ha diritto in alcun mese o il reddito di questo rapporto da solo azzera ogni detrazione. |
| `required_fact_missing` | `provisional` | Condizione ignota, oppure familiare avente diritto e `current_year` assente o di altro anno fiscale. Nessun importo nella decisione: `inputs["simulated_amount"]` contiene la detrazione simulata sul solo reddito del rapporto, usata dall'IRPEF della busta (come per massimale IVS e anzianità). Il problema `family_income_unknown` (`incomplete`, `fact="current_year"`) produce un blocco `missing_fact`: risultato `incomplete`, non pagabile. |
| `estimated_income_at_conguaglio` | `provisional` | Il conguaglio usa `current_year` di qualità `estimated`: fornisci dati `declared` o `certified` per chiudere l'anno. |

Il reddito mancante non diventa zero. Se il lavoratore ha solo questo reddito, usa `CurrentYearTaxFacts.employment_only(tax_year, estimated_on)`.

Se passi `TaxYearPlan.current_year`, sostituisce i dati degli anni di competenza: anche il dicembre pagato a gennaio usa quelli dell'anno di pagamento. Fa eccezione l'imponibile INPS di altri datori, che per un anno di competenza precedente resta quello del suo piano.
