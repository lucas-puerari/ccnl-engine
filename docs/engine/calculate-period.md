# Calcolare un cedolino { #entry-point-payrollengine }

Vuoi passare da contratto, livello e data a lordo e netto? Crea un motore con `PayrollEngine.bundled()` e passagli un `PeriodInput`. Il primo valore dice se puoi usare il risultato per pagare.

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
print(result.is_payable, [blocker.code.value for blocker in result.blockers])
print(result.period_gross)
print(result.period_net)
```

Risultato:

```text
False ['missing_fact', 'missing_fact', 'missing_fact', 'missing_fact', 'missing_fact', 'missing_fact', 'missing_fact', 'missing_fact', 'requirement_unresolved', 'requirement_unresolved', 'requirement_unresolved']
2158.26
1777.09
```

## Cosa passare { #input-types }

Indica contratto collettivo (CCNL), livello e tipo di rapporto in `Employment`. `EmployerProfile.headcount` è obbligatorio e deve essere almeno 1: serve a scegliere la fascia contributiva. In `PeriodFacts` puoi indicare eventi, ore contributive, residenza fiscale e familiari. Vedi gli [input](../api/inputs.md) e i [dati necessari per un caso](integration.md#facts-a-scenario-needs).

Per uno straordinario, un’assenza o un benefit, passa l’evento in `PeriodFacts.events`. Usa le [guide agli eventi](work-rules.md#event-types) per scegliere il tipo. Per i risultati vedi [Leggere le voci e i totali](payroll-result.md).

Il motore non conserva dati tra le chiamate. A parità di input e versione delle regole restituisce gli stessi importi. Un esempio senza storico completo è una simulazione: non pagare se `is_payable` è falso.

## Anno fiscale e data di pagamento { #tax-year-and-payment-date }

Indica sempre `payment_date` in `PeriodInput`. La data attribuisce l'anno fiscale secondo l'art. 51 c. 1 TUIR (`TaxYearPolicy`). L'anno e il mese del cedolino scelgono invece le regole contrattuali: tabella retributiva, scatti e indennità.

| Pagamento del cedolino di dicembre 2026 | Anno fiscale | Regola |
|---|---|---|
| Qualsiasi giorno di dicembre 2026 | 2026 | Cassa |
| Dal 1 al 12 gennaio 2027 | 2026 | *Cassa allargata* |
| Dal 13 gennaio 2027, entro il 2027 | 2027 | Cassa |
| Giugno 2028 | 2028 | Cassa |

- La cassa allargata vale solo per i cedolini dell'anno precedente. Dicembre 2025 pagato il 10 gennaio 2027 appartiene al 2027.
- Pagare prima del primo giorno del mese di competenza causa `InvalidInputError`. Non c'è un limite massimo.
- Un cedolino pagato in ritardo non va in tassazione separata. Per gli arretrati di anni precedenti (art. 17 TUIR) usa `ArrearsEvent`, vedi [Arretrati da rinnovo](work-rules-arrears.md#renewal-arrears).
- IRPEF e addizionali seguono l’anno fiscale; INPS segue l’anno di competenza.
- Il motore include i dati 2026 e 2027, ma le tabelle 2027 ripetono provvisoriamente il 2026. Non pagare risultati con `provisional_ruleset` o `provisional_inps_ruleset`, anche se il cedolino è di dicembre 2026.
- Un anno fiscale non disponibile causa `UnsupportedTaxYearError`.
- Se una voce richiede una regola CCNL non disponibile alla data, il motore solleva `MissingRuleError`. Leggi `ruleset`, `feature`, `as_of`, `gap_kind` e `remediation`. La regola mancante non blocca un cedolino che non richiede quella voce.
- Se è impostato, `opening_state.tax_year` deve corrispondere all'anno fiscale attribuito. Dicembre 2026 pagato il 13 gennaio 2027 non può chiudere lo stato 2026: causa `InvalidInputError`.
- Apri il nuovo anno con `PayrollEngine.close_tax_year()` sullo stato finale dell'ultimo cedolino dell'anno precedente. Il metodo azzera lo stato fiscale di cassa. Conserva invece gli obblighi, come un recupero rateale, e i cedolini di competenza già chiusi. Vedi [Cambio d’anno](payroll-state-next-year.md).
- `opening_state` conserva la storia del rapporto. Lo stato zero è un dato valido solo per il primo cedolino se indichi la data di assunzione.
- Devi dichiarare anche l'imponibile INPS degli altri rapporti del lavoratore. Senza questi dati il cedolino non è pagabile. Leggi [i saldi iniziali importati](opening-state.md).
