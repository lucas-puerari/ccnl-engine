# IRPEF e trattenute { #fiscal-computation }

Vuoi sapere quanto il datore trattiene per l’IRPEF? Calcola il cedolino e leggi l’imposta trattenuta. Qui è il primo pagamento dell’anno fiscale e il lavoratore non dichiara altri redditi.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, CurrentYearTaxFacts

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        current_year=CurrentYearTaxFacts.employment_only(2026, date(2026, 1, 1)),
    )
)
print("IRPEF trattenuta:", result.closing_state.cash.tax.irpef)
print("Netto:", result.period_net)
```

Risultato:

```text
IRPEF trattenuta: 176.38
Netto: 1777.09
```

## Dal lordo alla trattenuta { #irpef-flow }

1. Sottrai dal lordo imponibile i contributi INPS del lavoratore: ottieni l’imponibile IRPEF.
2. Applica le aliquote per scaglioni (art. 11 del testo unico delle imposte sui redditi, TUIR): ottieni l’IRPEF lorda.
3. Sottrai la detrazione da lavoro, le [detrazioni per familiari](fiscal-family.md) e l’ulteriore detrazione. Il motore tiene conto dei recuperi senza scendere sotto zero. Al conguaglio applica anche [spese e crediti dichiarati](fiscal-adjustments.md).

L’IRPEF segue l’[anno fiscale del pagamento](payroll-calendar.md). Per le voci ad aliquota fissa vedi [Regimi sostitutivi](substitute-tax-regimes.md); per le imposte regionali e comunali, [Addizionali](surtax.md).

## Trattenuta a ogni pagamento { #withholding-of-a-run }

Il motore somma imponibile già pagato, quello corrente e la paga ricorrente dei pagamenti futuri. Stima anche i ratei delle mensilità aggiuntive dalle date del rapporto. Usa questa proiezione e gli altri redditi dichiarati (`current_year`) per le detrazioni. Corregge la previsione con i dati effettivi al conguaglio.

| Pagamento | Trattenuta (art. 23 DPR 600/1973) |
|---|---|
| Ordinario | Scaglioni annui divisi per dodici. |
| Mensilità aggiuntiva o compenso analogo | Stessi scaglioni mensili, senza detrazioni. |
| Rettifica prima del conguaglio | Trattiene sul proprio imponibile. Non ripete le detrazioni del mese. |
| Ultimo pagamento dell’anno | Salda l’imposta annua, anche con rimborso. Se arriva un altro pagamento, ricalcola il conguaglio. Vedi [Calendario fiscale](payroll-calendar.md#withholding-schedule-of-the-tax-year). |

Nel pagamento ordinario, le detrazioni da lavoro e l’ulteriore detrazione si ripartiscono secondo i giorni retribuiti del mese su quelli dell’anno. Per i familiari aventi diritto nel mese vale un dodicesimo. La detrazione che supera l’imposta del mese non passa al mese dopo: si regola al conguaglio.

Bonus, premi ordinari e la quota di premio di risultato oltre il limite si tassano come una mensilità aggiuntiva, a parte nello stesso cedolino, al netto dell’INPS del lavoratore all’aliquota del periodo (AdE circ. 15/E/2007 par. 2.4). Straordinari, turni, festivi, arretrati dell’anno, aumenti da rinnovo e fringe benefit seguono la paga ordinaria per la parte non esente o non tassata a parte.

## Giorni di detrazione e rapporti brevi

Il motore riproporziona la detrazione da lavoro, l'ulteriore detrazione, il trattamento integrativo e il correttivo di 75 € ai giorni retribuiti dell’anno, al massimo 365. Usa il rapporto `giorni / 365` senza troncarlo. Tronca invece a quattro decimali i rapporti di reddito della detrazione da lavoro (art. 13 c. 6 TUIR).

In `AbsenceEvent` dichiara `no_pay_due=True` se il giorno non dà diritto a paga. Per uno sciopero usa `False`: non toglie il giorno dalla detrazione. Con `None` il motore segnala `deduction_days_unknown`. `EmploymentSpell.unpaid_days` conserva i giorni non retribuiti.

Fino a 15.000 € il cedolino applica il maggiore tra detrazione ordinaria e minimo, entrambi proporzionati ai giorni (istruzioni CU 2026, punto 367, applicate anche al 2026). Il minimo annuo è 690 €, o 1.380 € se almeno un rapporto considerato è a termine. L’apprendistato è a tempo indeterminato. In dichiarazione spetta il minimo intero. Se supera la detrazione applicata, la decisione `minimum_proportioned_to_days` espone `minimum` e `tax_return_balance`, senza importo. Il motore non accetta la richiesta di applicare il minimo intero in busta.

Per più rapporti contano i giorni sull’unione dei periodi, senza doppioni. `TaxCashState.employment_spells` identifica ciascun rapporto dalla data iniziale e usa il 31 dicembre se manca la fine. Nello stesso anno di competenza, dopo una cessazione sono ammesse solo rettifiche. Apri la riassunzione con uno stato nuovo. Per includere gli altri rapporti nel conguaglio, vedi [CU precedenti](fiscal-adjustments.md#earlier-employments-of-the-year-at-the-conguaglio).

## Crediti e altre detrazioni

- **Ulteriore detrazione.** Sopra 20.000 € e fino a 32.000 € spetta fino a 1.000 € annui. Poi cala in proporzione fino a zero a 40.000 €, senza troncare il rapporto a quattro decimali. Il reddito complessivo include la quota esente di impatriati e ricercatori, non il reddito dell’abitazione principale. Se spetta ma manca `current_year` dell’anno fiscale, il motore segnala `ulteriore_income_unknown`. Vedi [riconoscimento e recupero](tax-credits.md#ulteriore-detrazione-recognized-and-recovered).
- **Somma esente.** Spetta fino a 20.000 € di reddito complessivo, con la stessa regola su abitazione e quota esente. La quota esente di impatriati e ricercatori non conta invece per la detrazione per familiari. Il motore applica la percentuale all’imponibile del periodo (`somma_esente_period`), entro il residuo. Vedi [saldo e recupero](payroll-credit-recovery.md#somma-esente).
- **Trattamento integrativo.** Fino a 15.000 € di reddito complessivo spetta fino a 1.200 € annui se l’IRPEF lorda supera la detrazione da lavoro meno il correttivo di 75 €, rapportato ai giorni. Sopra 15.000 € e fino a 28.000 €, paga l’eventuale differenza tra detrazioni degli artt. 12 e 13 c. 1 e IRPEF lorda, entro 1.200 €. Sopra 28.000 € non spetta. Divide l’importo residuo tra i pagamenti rimasti, tredicesima inclusa.

Per il trattamento integrativo non conta l’ulteriore detrazione. Il motore non conosce le detrazioni per mutui contratti e spese rateizzate entro il 31 dicembre 2021: il credito in dichiarazione può essere maggiore. Include invece l’aumento di 65 € dell’art. 13 c. 1.1 tra 25.000 e 35.000 €. La legge cita solo il c. 1: se i 65 € cambiano il diritto, segnala `trattamento_increment_reading_open` e blocca il pagamento. Per la paga tassata a parte vedi [Crediti fiscali](tax-credits.md#pay-under-a-substitute-tax).

## Quando la paga non basta

<span id="pay-that-does-not-cover-the-tax"></span>[Retribuzione incapiente](fiscal-shortfall.md#pay-that-does-not-cover-the-tax) · <span id="debito-da-cedolino-incapiente"></span>[Debito da cedolino incapiente](fiscal-shortfall.md#debito-da-cedolino-incapiente) · <span id="written-deferral-of-the-year-end-shortfall"></span>[Rinvio scritto dell'incapienza di fine anno](fiscal-shortfall.md#written-deferral-of-the-year-end-shortfall)
