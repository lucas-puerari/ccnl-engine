# Massimale e addizionale IVS

Vuoi calcolare i contributi per la pensione (IVS)? Indica quando è stato accreditato il primo contributo. Qui l’accredito è nel 2001: il motore applica il limite annuo all’imponibile IVS.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, ContributionHistory

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            contribution_history=ContributionHistory(date(2001, 1, 1)),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
for decision in result.decisions:
    if decision.capability == "ivs_ceiling_eligibility":
        print(decision.reason_code)
```

Risultato:

```text
first_enrolment_after_1995
```

## Massimale IVS { #ivs-ceiling }

Il massimale limita l'imponibile IVS e l'addizionale dell'1% per chi non ha contributi prima del 1 gennaio 1996 o ha scelto il sistema contributivo (art. 2 c. 18 e art. 1 c. 23 L. 335/1995). Il valore, con fonte, sta nelle regole INPS dell'anno: 122.295 € per il 2026 (circ. INPS 6/2026).

Per applicarlo, passa `Employment.contribution_history` (`ContributionHistory`), con la data del primo contributo accreditato a una pensione obbligatoria e l'eventuale opzione contributiva.

Passa la storia vigente al momento dell'elaborazione. Contributi precedenti al 1996 accreditati su richiesta eliminano il massimale solo dal mese dopo la richiesta (art. 1 c. 280 L. 208/2015); l'opzione vale da quando è esercitata. Per elaborazioni anteriori passa la storia di allora: il motore non modella la data di effetto delle modifiche.

Ogni elaborazione con regole INPS che prevedono il massimale registra `ivs_ceiling_eligibility`:

| Ragione | Condizione | Esito |
|---|---|---|
| `first_enrolment_after_1995` | Primo contributo dal 1 gennaio 1996 | Applica il massimale |
| `contributory_option` | Opzione contributiva esercitata | Applica il massimale |
| `enrolled_before_1996` | Contributi precedenti, senza opzione | Non lo applica |
| `ceiling_not_reached` | Storia assente, imponibile INPS progressivo più elaborazione non oltre il massimale | I due calcoli coincidono |
| `required_fact_missing` | Storia assente, massimale superato | Esito indeterminato |

Nell'ultimo caso il risultato non è pagabile. La decisione è `provisional` e mostra nei dati i contributi di lavoratore e datore per entrambi i calcoli. `inps_employee` e `inps_employer` sono `incomplete`, senza importo. Il problema `ivs_ceiling_eligibility_unknown` indica `contribution_history`, con il blocco `missing_fact`. Dettaglio, contabilità e netto mostrano solo una simulazione senza massimale.

Il massimale comprende tutti i datori dell'anno (circ. INPS 237/2016 par. 3.1): importa l'imponibile degli altri in `InpsBaseYtd.other_employers` con `engine.import_opening_balances`. Imponibile e massimale seguono l'anno di competenza: dicembre pagato a gennaio conta nell'anno di dicembre, vedi [Imponibile INPS per competenza](contribution-by-competence.md#inps-base-by-competence).

Le condizioni che riducono l'affidabilità compaiono in `result.issues`, mai come testo libero.

## Addizionale IVS dell'1% { #additional-1-ivs }

Il lavoratore paga l'1% in più sulla retribuzione oltre una soglia annua, la prima fascia pensionabile (art. 3-ter D.L. 384/1992), entro il massimale se applicato. Nel 2026 la fascia è 56.224 €.

L'INPS lo calcola mese per mese, la *mensilizzazione* (circ. 6/2026 par. 5, circ. 7/2010 par. 3, msg. 5327/2015 par. 2.1): ogni mese conta l'imponibile che supera la fascia mensile, 4.685 € nel 2026, qualunque sia il totale dell'anno. Le elaborazioni dello stesso mese di competenza condividono la soglia.

Lo stato conserva solo l'imponibile dell'ultimo mese. Dopo una rettifica di un mese precedente, sia la rettifica sia la nuova elaborazione del mese corrente ripartono da zero; il conguaglio corregge la differenza. Le due soglie pubblicate da INPS stanno nel blocco `employee_additional` delle regole annuali.

Conguagliano l'anno le elaborazioni di competenza di dicembre, del mese di cessazione e di chiusura del rapporto (msg. 5327/2015 par. 2.3; circ. 156/2025 par. 5). Calcolano l'1% dell'imponibile annuo entro il massimale oltre la fascia annuale, meno l'1% già trattenuto. Se una prima elaborazione di dicembre ha già conguagliato, la successiva liquida solo il residuo. Un credito al lavoratore appare negativo nel componente `addizionale_1pct_conguaglio` e può rendere altrettanto negativi i contributi del lavoratore; il componente mensile è `addizionale_1pct`.

`InpsBaseYtd.additional_ivs` conserva le trattenute per anno di competenza. Anche gli imponibili degli altri datori concorrono alla fascia: importa dalla Certificazione Unica (CU) anche quanto hanno trattenuto, in `InpsBaseYtd.other_employers_additional_ivs`.

Se ci sono imponibili di altri datori ma il campo è `None`, il conguaglio non può detrarre quella trattenuta. Il problema `other_employers_additional_ivs_unknown` (`incomplete`, `fact="other_employers_additional_ivs"`) crea un blocco `missing_fact` e impedisce il pagamento.

## Contributi degli apprendisti { #apprentice-contributions }

Per i datori fino a nove dipendenti, l'aliquota IVS datoriale dell'apprendistato passa dall'1,5% al 3% e poi al 10%. Durante la formazione, se l'anniversario cade il primo del mese, la nuova aliquota vale da quel mese; se cade più avanti, vale dal mese successivo. È una lettura dichiarata: la circolare INPS 108/2018, par. 3.2, non indica come ripartire il mese dell'anniversario.

Nei dodici mesi dopo la formazione si mantiene lo scaglione dell'ultimo mese di apprendistato, salvo le assunzioni escluse dall'art. 47, comma 4, del D.Lgs. 81/2015.

Se al datore spetta la riduzione del Fondo di integrazione salariale (FIS) dallo 0,50% allo 0,30%, si riducono anche le quote FIS dell'apprendista e del suo datore (circolare INPS 5/2025, par. 2.1).
