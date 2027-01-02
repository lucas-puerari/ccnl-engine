# Previdenza complementare

Vuoi versare al fondo pensione del lavoratore? Indica il codice, l’aliquota scelta e se conferire il TFR. Qui versi a Fon.Te. con aliquota del lavoratore dello 0,55% e conferisci il TFR.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, PensionFundEnrolment

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="commercio-confcommercio", level_code="4", contract_type=Permanent(),
            pension_fund=PensionFundEnrolment("FONTE", Decimal("0.0055"), True),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
for entry in result.ledger_entries:
    if str(entry.account).startswith("pension_fund"):
        print(entry.account, entry.amount)
```

Risultato:

```text
pension_fund_tfr 123.07
pension_fund_employee 9.80
pension_fund_employer 27.62
```

## Previdenza complementare { #pension-funds-previdenza-complementare }

L'adesione è volontaria (art. 1 c. 2 D.Lgs. 252/2005): il motore non la presume. Indicala in `Employment.pension_fund` con un `PensionFundEnrolment`.

| Campo | Cosa indica | Quando serve |
|---|---|---|
| `fund_code` | Codice del fondo nella [scheda del CCNL](../contracts/index.md) | Un codice non previsto causa `InvalidInputError` |
| `employee_rate` | Aliquota scelta dal lavoratore | Non può scendere sotto il minimo registrato nel bundle: ALIFOND 1%, Fon.Te. 0,55% |
| `tfr_to_fund` | Se conferire il TFR maturando | Obbligatorio, senza default |

Con `NoPensionFund()` dichiari che non c’è un’adesione volontaria. La decisione `pension_fund_contribution` indica `not_enrolled` se il CCNL prevede un fondo e non è dovuta una quota contrattuale.

Con `pension_fund=None` il dato è ignoto. Salvo il lavoro domestico, il motore non registra le quote di adesione e blocca il pagamento con `missing_fact` per `pension_fund`, anche se il bundle non contiene il fondo. La decisione è `incomplete`, con motivo `required_fact_missing`. Spetta a te stabilire se il silenzio del lavoratore comporta il conferimento del TFR (art. 8 c. 7 D.Lgs. 252/2005).

Se il lavoratore aderisce, ogni calcolo registra:

| Voce | Conto | Importo | Effetto |
|---|---|---|---|
| Quota datore | `pension_fund_employer` | Aliquota CCNL per base del fondo | Costo del datore |
| Solidarietà | `employer_contributions` | 10% della quota datore | Costo del datore |
| Quota lavoratore | `pension_fund_employee` | Aliquota scelta per base del fondo | Trattenuta sul netto |
| TFR conferito | `pension_fund_tfr` anziché `tfr_accrual` o `tfr_treasury_fund` | TFR del calcolo, al netto dello 0,50% IVS aggiuntivo (art. 3 c. 16 L. 297/1982) | Nessuna variazione del costo |

**Base.** Verifica la [scheda del CCNL](../contracts/index.md). La base `inps_base` (default) comprende gli eventi; `tfr_base` comprende paga, beni in natura ed eventi utili al TFR. Straordinari e premi non utili al TFR entrano soltanto nella prima. Alcuni fondi applicano un’altra aliquota datoriale agli apprendisti (`apprentice_rate`). Per Fonchim la quota datoriale include lo 0,25% per premorienza e invalidità.

**Deduzione.** Dal periodo d'imposta 2026 i contributi del datore e del lavoratore sono deducibili fino a 5.300,00 € annui (art. 8 c. 4 D.Lgs. 252/2005, modificato dalla L. 199/2025; art. 10 c. 1 lett. e-bis e art. 51 c. 2 lett. h TUIR). Entro il limite la quota del lavoratore riduce l'imponibile; oltre il limite la quota del datore diventa imponibile. Il TFR conferito non conta. Il già dedotto è in `closing_state.cash.earnings.pension_deducted`, oppure in `OpeningBalances.pension_deducted` se importi l'anno in corso.

**Solidarietà.** Sui contributi del datore, escluso il TFR, il motore versa il 10% all'INPS; questi contributi restano fuori dalla base INPS (art. 16 c. 1 D.Lgs. 252/2005; art. 9-bis D.L. 103/1991, conv. L. 166/1991). La voce va in `employer_contributions`, non in `contribution_breakdown`, che raccoglie solo i contributi INPS sulla paga.

## Primo versamento

Indica `PensionFundEnrolment` a partire dal primo versamento richiesto dal fondo. Per i cedolini precedenti senza adesione effettiva usa `NoPensionFund()`, non `None`.

Passa la data d’iscrizione in `PensionFundEnrolment.enrolled_on`. Il primo contributo può includere una quota d’iscrizione (`EmployerFund.enrolment_fee`). Chi era già iscritto prima dell’assunzione non la paga. Se una persona si iscrive all’assunzione e non indichi la data, il motore segnala `pension_fund_enrolled_on_unknown` nel periodo interessato.

Per alcuni fondi la quota datoriale dipende dall’aliquota del lavoratore (`EmployerFund.employer_rate_tiers`). Per Fondapi nella chimica PMI, per esempio, il datore versa l’1,66% sulla base TFR. Versa il 2% se il lavoratore versa almeno l’1,60%, anziché il minimo dell’1,06%.

Questa è la quota d'iscrizione, in euro:

| Fondo | Datore | Lavoratore | Quando si paga |
|---|---|---|---|
| Fon.Te. | 11,88 | 3,62 | Mese d'iscrizione |
| Fon.Te. (farmacie private) | 8,00 | 2,00 | Mese d'iscrizione, non prima del settimo mese di servizio |
| Previmoda (pelli, calzature, concia, tessile) | 5,00 | 5,00 | Mese d'iscrizione |
| Previmoda (occhialeria) | Nessuna | 2,58 | Mese d'iscrizione |
| Cometa (orafi) | 5,16 | 5,16 | Secondo la finestra Cometa |
| Previmoda (lavanderie industriali) | Nessuna | 2,58 | Mese successivo |
| Priamo | 5,16 | 5,16 | Mese d'iscrizione |
| Previambiente (multiservizi) | 5,16 | 5,16 | Mese successivo |
| Fondo Gomma Plastica | Nessuna | 3,62 | Mese successivo |
| Arco | Nessuna | 10,33 | Mese d'iscrizione; nulla per chi conferisce solo il TFR |
| Fonchim | 12,00 | 4,00 | Mese successivo |
| Cometa | 5,16 | 5,16 | Mese successivo se l'iscrizione coincide con l'assunzione; altrimenti aprile, luglio, ottobre o gennaio, almeno due mesi dopo |

`EmployerFund.minimum_service_months` indica l'anzianità continuativa necessaria: per Fon.Te. nelle farmacie private sono sei mesi (art. 81). Prima si conferisce solo il TFR. Nel mese in cui i sei mesi maturano si paga l'intero contributo e, se già iscritto, la quota d'iscrizione.

L'anzianità parte da `EmploymentPeriod.uninterrupted_service_started_on`, altrimenti dall'assunzione; se manca anche questa, segnala `pension_fund_service_unknown`. 

Se `EmployerFund.extra_months` è false, le mensilità aggiuntive separate hanno base zero. Byblos negli Esercizi cinematografici (art. 43) versa 1% datore e 1% lavoratore solo per 12 mensilità annue.

Per quote fisse e condizioni particolari vedi [Previdenza complementare: casi particolari](pension-fund-special-cases.md).
