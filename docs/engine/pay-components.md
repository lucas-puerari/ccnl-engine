# Voci fisse della paga { #pay-components }

Vuoi aggiungere un importo fisso sopra il minimo del contratto collettivo (CCNL)? Registra il superminimo come elemento individuale. L’esempio mostra quanto entra nel cedolino.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, IndividualElement

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            individual_elements=(IndividualElement("superminimo", Decimal(200)),),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=()),
    )
)
for d in result.decisions:
    if d.reason_code == "individual_element_paid":
        print(d.reason_code, d.amount)
```

Risultato:

```text
individual_element_paid 200
```

## Elementi individuali { #individual-elements-superminimo-assegno-ad-personam }

Indica ogni importo concordato in `Employment.individual_elements`, con un codice distinto. Il motore lo riduce per part time e mese parziale. Per l’apprendista non applica la riduzione per apprendistato.

| Campo | Effetto |
| --- | --- |
| `extra_months` | Lo include nelle mensilità aggiuntive, se `True` (default). |
| `tfr_relevant` | Lo include nel TFR, se `True` (default), salvo esclusione del CCNL. |
| `absorbable` | Se `True`, gli aumenti del minimo del livello successivi ad `as_of` riducono l’importo. Un calo del minimo non lo aumenta. Il residuo non scende sotto zero. |

Per una voce assorbibile indica sempre `as_of`, la data dell’importo concordato. Cerca `individual_element_paid` o `individual_element_absorbed` tra le decisioni. Per gli scatti che riducono un elemento assorbibile vedi [i tecnologi universitari](pay-components-seniority.md#tecnologi-universitari).

## Paga oraria di base { #hourly-base }

Il CCNL decide se l’elemento entra nella tariffa oraria, nella base delle maggiorazioni, in entrambe o in nessuna. Vedi [Paga oraria e maggiorazioni](work-rules-premiums.md#hourly-rate-supplements-and-absence-quota-from-the-ccnl).

## Indennità legate al ruolo { #role-allowances }

Usa `Employment.roles` con un `frozenset` di codici. Un insieme vuoto significa «nessun ruolo». `None` significa «non lo so». Se il livello prevede un’indennità condizionata e il ruolo è ignoto, il motore la esclude e segnala `missing_fact` su `roles`. Lo stesso dato serve per le fasce orarie riservate a un ruolo.

`Employment.category=WorkerCategory.QUADRO` vale come ruolo `quadro`. Non basta che il livello sia riservato ai quadri. Se dichiari un’altra categoria insieme al ruolo `quadro`, ottieni `InvalidInputError`. Le altre categorie non abilitano ruoli in automatico. Se un’indennità richiede anche un altro ruolo, dichiaralo separatamente.

## Altre voci che cambiano la paga

Vedi [Part time](pay-components-part-time.md), [Scatti di anzianità](pay-components-seniority.md), [Quota TFR](pay-components-tfr.md) e [Fondi del datore](pay-components-funds.md).

## Casi particolari

Per il compenso accessorio dei supplenti tecnici, indica in `Employment.roles` se l'incarico è annuale su posto vacante o fino al termine didattico. Solo il secondo ha il limite di dieci mesi per anno accademico. Indica `EmploymentPeriod.started_on`: l'ultimo mese utile paga un trentesimo per giorno spettante.

## Mansioni affidate al portiere { #tasks-entrusted-to-a-porter-proprietari-di-fabbricati }

Dichiara le unità in `Employment.assigned_tasks`. Per codici, importi e livelli consulta [Proprietari di fabbricati](../contracts/portieri-fabbricati-confedilizia.md).

- La mappa deve essere completa. Una mansione assente dalla mappa non è affidata. Con `None` il motore non paga le mansioni e segnala `assigned_tasks_unstated`.
- Per la reperibilità dovuta dal contratto a tempo pieno, il motore applica `on_call` in automatico nei livelli previsti (`assigned_task_by_default`). Indica zero per escluderla.
- Rifiuta mansioni non pagate al livello, sconosciute o incompatibili. Non ripeterle in `individual_elements`: il motore pagherebbe due volte e lo segnalerebbe.
- Per cortile e verde indica l’area intera e non solo l’eccedenza. Per i vani indica anche quelli già compresi nella paga. Per la riscossione indica il totale del mese in euro.
- Indica le caldaie a ogni cedolino della stagione. Due unità indicano due caldaie nello stesso locale, con il 50% in più. Il CCNL non disciplina due locali distinti.
