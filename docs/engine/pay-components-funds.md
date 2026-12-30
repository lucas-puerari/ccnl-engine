# Fondi bilaterali del datore { #fondi-del-datore-di-lavoro-e-scelte-contributive }

Vuoi dire al motore quali fondi del CCNL versi? Dichiara la scelta nel profilo del datore. Nell’esempio non aderisci ai fondi con alternativa; il motore mostra le voci che ne risultano.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="commercio-confcommercio", level_code="4", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50), contractual_funds=frozenset()),
    )
)
for decision in result.decisions:
    if "fund" in decision.capability and decision.amount:
        print(decision.reason_code, decision.amount)
```

Risultato:

```text
alternative_element_paid 5.35
alternative_element_paid 16.00
```

## Fondi bilaterali { #bilateral-funds-fondi-bilaterali }

Controlla `parameters.health_funds` nella [scheda del CCNL](../contracts/index.md). Un fondo obbligatorio si versa sempre. Per i fondi che hanno un’alternativa, indica quelli versati in `EmployerProfile.contractual_funds`. Con un insieme vuoto il motore paga l’indennità prevista al posto del fondo. Con `None` blocca se serve una scelta.

Per quote d'iscrizione, addebiti annuali, casi regionali, solidarietà, imponibili, assenze particolari e fonti, vedi il [riferimento sui fondi bilaterali](pay-components-fund-reference.md).

## Scelte del datore di lavoro { #employer-options }

Se il CCNL offre alternative per lo stesso istituto, leggi `parameters.employer_options`. Passa la scelta per codice in `EmployerProfile.options` solo per il tuo CCNL e solo se vuoi discostarti dal default. Il CCNL elenca le scelte e, se fissato dal testo o da una decisione del manutentore, il default.

| Caso | Esito |
|---|---|
| Scelta omessa, default presente | Si applica il default senza blocco |
| Scelta omessa, nessun default | Blocco `missing_fact options` nei calcoli che la usano |
| Codice o scelta non previsti, oppure alternativa della sezione vigente indicata da impresa della sezione precedente (`legacy_section_applicable`) | `InvalidInputError` su `EmployerProfile.options` |

- Nella [Logistica viaggiante](../contracts/logistica-trasporto-confetra-viaggiante.md), solo per la Sezione prima, con `patron_permits="permits"` il patrono è lavorativo e non dà la quota per coincidenza. Il motore non matura le 10 ore sostitutive: nel mese del patrono blocca il pagamento (`patron_permit_accrual`).
- Nella [Logistica](../contracts/logistica-trasporto-confetra.md), `fund_association_share="not_due"` indica che l’impresa iscritta alla FAI versa al FASC il 2,5%, non il 3,1%. Se ometti la scelta, il motore usa il 3,1% e avvisa senza bloccare (`contractual_fund_association_share_unstated`).

## Altre operazioni

<span id="contribution-exemptions"></span>[Esoneri contributivi](contribution-exemptions.md#contribution-exemptions)

<span id="pension-funds-previdenza-complementare"></span>[Previdenza complementare](pension-fund.md#pension-funds-previdenza-complementare)

## Ferie residue alla cessazione { #residual-leave-at-the-termination }

Vedi [Ferie e permessi retribuiti](work-rules-leave.md#paid-leave-ferie-rol-and-ex-festivita).
