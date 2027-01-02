# Retribuzione insufficiente per le trattenute

Vuoi capire perché il netto è zero ma resta un importo da trattenere? Nell’esempio il lavoratore riceve un benefit in natura e ha ore di assenza: non c’è abbastanza paga in denaro per tutta l’IRPEF.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput, PeriodFacts,
)
from italian_payroll_engine.inputs import Permanent, CurrentYearTaxFacts
from italian_payroll_engine.events import AbsenceEvent, FringeEvent
result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        current_year=CurrentYearTaxFacts.employment_only(2026, date(2026, 1, 1)),
        facts=PeriodFacts(events=(
            AbsenceEvent(date(2026, 1, 10), Decimal(100), hourly_rate=Decimal("12.50")),
            FringeEvent(date(2026, 1, 15), Decimal(3000)),
        )),
    )
)
print("Netto:", result.period_net)
print("IRPEF da trattenere:", result.closing_state.cash.shortfall.irpef)
```

Risultato:

```text
Netto: 0.00
IRPEF da trattenere: 136.02
```

## Retribuzione incapiente { #pay-that-does-not-cover-the-tax }

Quando la paga rimasta dopo contributi e altre trattenute non basta per IRPEF e addizionali, il motore trattiene prima l'IRPEF e poi le addizionali, fino a netto zero. I rimborsi non hanno limite.

Quello che resta va in `state.cash.shortfall` (`irpef`, `surtax`). Al calcolo successivo il motore lo trattiene per intero, oltre all'IRPEF di quel periodo. La decisione `withholding_shortfall` indica paga disponibile e dovuto: `withholding_capped` quando rinvia, `shortfall_withheld` quando recupera. Se resta un residuo all'ultimo pagamento, hai il problema provvisorio `withholding_shortfall_unrecovered`.

Il conguaglio cumulativo regola l'intero anno (art. 23 c. 3 DPR 600/1973, vigente nel 2026; art. 33 c. 4 D.Lgs. 33/2025 dal 1 gennaio 2027, art. 243 come modificato da D.L. 200/2025 art. 4). Comunica al lavoratore quanto non trattenuto a fine anno per cessazione o incapienza (paga troppo bassa): deve versarlo entro il 15 gennaio successivo, oppure chiedere il [rinvio scritto](#written-deferral-of-the-year-end-shortfall).

Il recupero prima del conguaglio non è previsto dalla legge: è una scelta del motore. L'art. 23 c. 1, seconda frase (art. 33 c. 1 dal 2027), riguarda valori in natura e qui non si applica.

Anche i recuperi dei crediti (trattamento integrativo, somma esente, rate di anni precedenti) sono limitati dalla paga e vengono prima dell'IRPEF. Il residuo torna sulla riga `credit_recovery_shortfall_{run_id}` e in `shortfall.credit_recovery`, distinto dall'IRPEF. All'ultima busta paga produce lo stesso problema provvisorio (AdE circ. 29/E/2020 par. 6; 4/E/2025 par. 1.2, art. 23 c. 3 DPR 600/1973).

## Debito da cedolino incapiente { #debito-da-cedolino-incapiente }

Se le trattenute già contabilizzate superano la paga disponibile, il cedolino chiude a netto zero. Il datore anticipa la differenza, registrata in `net_pay_shortfall`, senza cambiare imponibili, contributi o versamenti. `PeriodResult.net_pay_debt` indica il debito residuo.

Se il debito nasce prima dell'ultimo cedolino, l'avviso non bloccante `net_pay_debt_carried` indica l'importo da recuperare e ricorda che i contributi INPS sono versati per intero. Per esempio, con zero paga disponibile e 146,35 € di INPS del lavoratore su un fringe benefit in natura, il debito è di 146,35 €.

Il piano annuale riprende il saldo dallo stato e lo recupera con `net_pay_debt_recovery`, nei limiti del netto disponibile dopo le altre trattenute. Per un cedolino o un piano annuale, passa lo stato di chiusura precedente. In alternativa importa il saldo del precedente fornitore con `OpeningBalances.net_pay_debt` e usa lo stato restituito da `PayrollEngine.import_opening_balances()`. Il debito non sostituisce lo storico del rapporto.

Alla cessazione e nei cedolini calcolati dopo quello che chiude il rapporto, il residuo resta nel risultato con `net_pay_debt_residual`, da regolare fuori busta, e non passa al prossimo stato. Restano distinti l'IRPEF non trattenuta e i recuperi già disciplinati, come pignoramenti e cessioni: i loro limiti non cambiano.

## Rinvio scritto dell'incapienza di fine anno { #written-deferral-of-the-year-end-shortfall }

Se il lavoratore chiede per iscritto di rinviare la trattenuta IRPEF del conguaglio, passa `PriorYearTaxFacts.shortfall_deferral` come `ShortfallDeferralRequest(signed_on=...)`. La firma deve cadere tra il 1 gennaio dell'anno fiscale e la fine del febbraio seguente, termine del conguaglio; altrimenti `InvalidInputError`. Senza richiesta comunica il residuo al lavoratore con il problema provvisorio. La legge consente il versamento o la trattenuta sui periodi dopo il secondo, con interessi dello 0,50% mensile sugli importi differiti; il termine è il 28 febbraio (art. 23 c. 3 DPR 600/1973, seconda e terza frase, identico all'art. 33 c. 4 D.Lgs. 33/2025 dal 2027).

Al conguaglio dell'anno N, la sola IRPEF incapiente diventa `DeferredShortfall` in `state.cash.obligations.deferred_shortfall`, con data della firma e periodo del conguaglio. `state.cash.shortfall.irpef` torna a zero; la decisione `shortfall_deferral` con motivo `shortfall_deferred` registra l'importo. `close_tax_year` lo porta in N+1. Addizionali e recuperi dei crediti restano problemi provvisori. Se il conguaglio è anche l'ultimo pagamento del rapporto, non ci sarà una busta paga successiva: `deferral_not_possible` e il problema rimane.

In N+1 il motore interpreta «dopo il secondo» come da marzo, poiché gennaio e febbraio consentono ancora il conguaglio di N, e «stesso periodo d'imposta» come entro N+1.

Non ci sono rate fissate dalla legge. Da marzo, ogni pagamento (escluse le rettifiche) trattiene dal netto, dopo ogni altra voce, il massimo capitale che trova copertura insieme agli interessi, fino all'estinzione. Calcola interessi semplici: 0,50% per ogni mese intero dal periodo del conguaglio al periodo della trattenuta, sul capitale trattenuto in quel periodo. La legge non fissa l'inizio del conteggio: è la lettura del motore. `deferred_shortfall_withheld` registra capitale, interessi, mesi e aliquota.

Entrambi gli importi vanno in `ORDINARY_TAX`, nelle righe `deferred_irpef_{N}_{run_id}` e `deferred_irpef_{N}_interest_{run_id}`, codice **1066** «Ritenute [...] operate dopo il relativo conguaglio di fine anno» (risoluzione AdE 6/E/2021), con N come anno di riferimento. Gli interessi usano lo stesso codice dell'IRPEF, perché non ne esiste uno specifico. Nessuno dei due entra nell'IRPEF trattenuta in N+1 (`state.cash.tax.irpef`).

Il residuo al conguaglio di N+1 o all'ultima busta paga del rapporto viene eliminato con decisione e problema provvisorio `deferred_shortfall_unrecovered`, e comunicato al lavoratore. Una rettifica di N successiva al conguaglio conta l'IRPEF rinviata come già trattenuta e trattiene solo l'imposta della propria paga. Non può rimborsare IRPEF mentre il rinvio è aperto: ridurlo del rimborso non è previsto e dà `OutOfScopeError` (`shortfall_deferral_refund`). Una cessazione in N dopo il conguaglio elimina il rinvio con lo stesso problema, perché non seguiranno cedolini di N+1.

Esempio: 300,00 € rinviati dal conguaglio di dicembre 2025 e trattenuti a marzo 2026. Tre mesi di interessi: `300.00 × 0.50% × 3` = 4,50 €. Il netto scende di 304,50 €, F24 codice 1066 per 304,50 €. Se marzo non ha paga disponibile, aprile trattiene dopo quattro mesi, con 6,00 € di interessi.
