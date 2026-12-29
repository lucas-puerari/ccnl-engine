# Contrattazione di secondo livello { #second-level-bargaining }

Usa gli input del datore di lavoro per aggiungere importi aziendali o territoriali al minimo nazionale. Il bundle contiene solo i CCNL nazionali: passa ogni importo concordato come `SecondLevelElement` in `EmployerProfile`, per esempio un'indennità mensile di 50 €.

## Elementi di secondo livello { #second-level-elements }

| Campo | Cosa indica | Quando serve |
|---|---|---|
| `code` | Codice unico presso il datore di lavoro | Per identificare l'elemento |
| `monthly` | Importo mensile a tempo pieno, positivo | Per calcolare la paga |
| `agreement` | Accordo `company` o `territorial` | Per indicare l'origine |
| `valid_from` | Primo giorno di validità | Sempre |
| Data finale e `levels` | Scadenza ed eventuali livelli ammessi | `levels` vuoto vale per tutti i livelli |
| `extra_months`, `tfr_relevant` | Inclusione nelle mensilità aggiuntive e nel TFR | `extra_months=False` o `tfr_relevant=False` le esclude |
| `apprenticeship_pct=True` | Riduce l'importo secondo la percentuale dell'apprendista | Il default `False` paga l'intero importo |

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import SecondLevelAgreement, SecondLevelElement

employer = EmployerProfile(
    headcount=Headcount(60),
    second_level_elements=(
        SecondLevelElement(
            code="premio_presenza",
            monthly=Decimal("50.00"),
            agreement=SecondLevelAgreement.COMPANY,
            valid_from=date(2026, 1, 1),
            levels=("4", "5"),
        ),
    ),
)
```

Il motore paga l'elemento nei cedolini la cui data di competenza rientra nella validità e il cui livello è ammesso. Lo tratta come indennità fissa CCNL: lo riduce per part time e mesi parziali, lo include nelle mensilità aggiuntive e nell'imponibile TFR salvo esclusione. Entra negli imponibili INPS e IRPEF come la retribuzione ordinaria.

Ogni elemento pagato produce una decisione `company_supplement` o `territorial_supplement`, con origine `caller_supplied` e motivo `caller_supplied_amount`. Il report delle funzionalità lo elenca tra i valori forniti da te: il bundle non ne certifica l'importo.

Per un premio una tantum, come un premio di risultato, usa invece un evento del cedolino, per esempio `BonusEvent`. Leggi [Dominio: contrattazione di secondo livello](../domain/components.md#12-second-level-bargaining-contrattazione-di-secondo-livello) per il quadro giuridico.

## Accordi aziendali e calendario { #company-agreements-and-the-calendar }

Un accordo aziendale può spostare il pagamento di una mensilità aggiuntiva o concedere più di quanto prevede il CCNL. Indica una nuova data in `payment_dates`. Per sostituire il calendario, passa `CalendarOverride` con una motivazione: il motore lo verifica rispetto al calendario CCNL.

```python
--8<-- "docs/examples/calendar/example.py"
```

!!! note
    Un *premio di risultato* da accordo di secondo livello è un `BonusEvent` con `kind="productivity_bonus"`. Per applicare l'imposta sostitutiva dell'1% serve il reddito da lavoro dell'anno precedente in `PriorYearTaxFacts`; altrimenti il premio segue le aliquote ordinarie.

**Riferimento API:** [`CompetenceYearPlan`, `CalendarOverride`](../api/italian_payroll_engine.md)
