# Arretrati da rinnovo { #renewal-arrears }

Vuoi pagare a marzo 2026 un arretrato di dicembre 2025? Indica il mese a cui si riferisce, non quello in cui lo paghi.

```python
from datetime import date
from decimal import Decimal
from italian_payroll_engine.events import ArrearsEvent, PeriodId

arrears = ArrearsEvent(
    date(2026, 3, 27), Decimal("100"), reference_period=PeriodId(2025, 12),
)
print(arrears.reference_period.year < arrears.event_date.year)
```

Risultato:

```text
True
```

## Scegli il trattamento in base all’anno fiscale

Confronta `reference_period` con l’anno fiscale del calcolo. Dicembre pagato entro il 12 gennaio appartiene ancora all’anno di dicembre. Il confronto dell’esempio non usa quel caso.

| Anno di riferimento | Trattamento | Decisione `contract_renewal_arrears` |
| --- | --- | --- |
| Precedente | Imposta separata sulla somma al netto dell’INPS (codice 1002). | `separate_taxation`, definitiva |
| Corrente | IRPEF ordinaria. Il motore ignora l’aliquota separata. | `ordinary_taxation`, definitiva |
| Ignoto (`None`) | Simulazione separata e blocco `missing_fact reference_period` (`arrears_reference_period_unknown`). | `reference_period_unknown`, `incomplete` |
| Futuro | `InvalidInputError` | |

## Imposta separata, contributi e TFR

Per gli arretrati di anni precedenti dovuti a un accordo collettivo (art. 17 c. 1 lett. b TUIR), passa `separate_tax_rate` o `PriorYearTaxFacts.net_income_biennio`. Il motore usa l’aliquota media degli scaglioni dell’anno fiscale su metà del reddito complessivo netto dei due anni precedenti. Se solo un anno ha reddito, usa metà di quello; se nessuno ne ha, usa il primo scaglione (art. 21 cc. 1 e 3 TUIR). Se mancano sia aliquota sia reddito, non calcola l’imposta e blocca con `arrears_separate_rate_unknown` (`missing_fact net_income_biennio`).

Dichiara le detrazioni non usate in `ArrearsEvent.unused_deductions`, o in `PriorYearTaxFacts.arrears_unused_deductions` per l’una tantum pagata dal motore. Riducono l’imposta (art. 21 c. 4 TUIR). Se non le dichiari, non c’è riduzione e scatta `arrears_unused_deductions_unknown` (`missing_fact unused_deductions`).

Gli arretrati entrano sempre nell’imponibile INPS. I contributi del lavoratore relativi agli arretrati tassati separatamente riducono quel solo imponibile fiscale. Il motore ripartisce i contributi in proporzione agli imponibili, tenendo conto di minimale, massimale e IVS aggiuntiva dell’1%. La decisione espone `employee_inps` e `taxable`. Se il datore non è sostituto d’imposta, non trattiene l’imposta (`not_withholding_agent`) e l’aliquota non serve.

Gli arretrati entrano nella base TFR dell’anno di pagamento (art. 2120 c. 2 c.c.). Per le voci escluse dal CCNL usa `in_tfr_base=False`. Se paghi insieme voci incluse ed escluse, crea due eventi. L’una tantum pagata direttamente dal motore resta esclusa.

## Arretrati da reintegrazione

Usa `ReinstatementBackpayEvent` con la data di pagamento (`event_date`) e le date del periodo non lavorato (`first_day`, `last_day`). Indica, se noti, `already_paid`, `separate_tax_rate` e `unused_deductions`. Il motore usa l’orario parziale della richiesta e consuma le detrazioni dichiarate una sola volta sui mesi tassati separatamente.
