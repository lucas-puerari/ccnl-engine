# Saldi e recuperi dei crediti fiscali

Vuoi sapere quanto di un credito hai pagato o recuperato? Leggi il conto nello stato finale. Qui stampa somma esente pagata, recuperata e netta.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, CurrentYearTaxFacts, EmploymentPeriod

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 7),
        payment_date=date(2026, 7, 28),
        employment=Employment(
            ccnl_id="commercio-confcommercio", level_code="4", contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 7, 1)),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        current_year=CurrentYearTaxFacts.employment_only(2026, date(2026, 7, 1)),
    )
)
account = result.closing_state.cash.somma_esente
print(account.recognized, account.recovered, account.net)
```

Risultato:

```text
77.18 0 77.18
```

## Progressivi e conti dei crediti { #year-to-date-totals-and-credit-accounts }

I progressivi `earnings`, `tax` e `fringe` non scendono sotto zero, anche con aggiustamenti negativi. Uno stato non valido è rifiutato; un'esecuzione che lo produce genera `DataIntegrityError`. Oltre a `fringe.taxed <= fringe.value`, non ci sono vincoli tra totali: un fringe imponibile senza lordo in denaro può rendere l'imponibile superiore al lordo.

Trattamento integrativo, somma esente e ulteriore detrazione condividono `CreditAccount` (`TrattamentoAccount`, `SommaEsenteAccount`, `UlterioreDetrazioneAccount`). Per la detrazione `recognized` è la quota applicata alla trattenuta (vedi [fisco](tax-credits.md#ulteriore-detrazione-recognized-and-recovered)).

| Nome | Cosa indica | Quando serve |
|---|---|---|
| `recognized` | credito pagato nell'anno fiscale | Per calcolare il saldo |
| `recovered` | credito recuperato nell'anno, non oltre `recognized` | Per sottrarlo dal pagato |
| `due` | diritto annuale aggiornato dall'ultima esecuzione | Per verificare l'eccedenza |
| `reason` | codice dell'ultima decisione | Per spiegare il calcolo |
| `net` | `recognized - recovered` | Per il saldo netto |
| `residual` | eccedenza da recuperare, `max(net - due, 0)` | Per il recupero |

Il piano rateale può superare l'anno: sta in `state.cash.obligations`, per credito e anno d'origine, accessibile con `obligations.recovery_of(tax_year, kind)`.

## Somma esente { #somma-esente }

La somma esente (art. 1 c. 4 L. 207/2024) è una percentuale del reddito da lavoro dell'anno. Il motore la applica al reddito di ogni esecuzione, entro il residuo dovuto.

La fascia dipende dal reddito «rapportato all'intero anno» (c. 5): `income * 365 / days`. La circolare AdE 4/E del 16 maggio 2025, esempio 1, indica 2.000 € in 62 giorni: 5,3%, cioè 106 €.

Il limite di 20.000 € riguarda il reddito complessivo: reddito di questo rapporto più quanto dichiarato in `current_year` (`CurrentYearTaxFacts`), esclusa l'abitazione principale come richiede c. 9. Gli altri redditi possono solo aumentarlo.

Solo se l'esecuzione ha un importo dovuto e manca `current_year`, segnala `somma_esente_income_unknown` (`incomplete`) e blocca con `missing_fact current_year`. Il reddito da lavoro presso altri datori non cambia la base percentuale, che resta il reddito presso questo datore; l'esecuzione segnala `somma_esente_band_assumed` (`provisional`).

All'ultimo slot, il conguaglio verifica il diritto (art. 1 c. 7):

- paga il saldo ancora dovuto, fino all'importo annuale;
- recupera l'indebito al netto dell'ulteriore detrazione della stessa esecuzione (`inputs["compensated"]`, vedi [fisco](tax-credits.md#ulteriore-detrazione-recognized-and-recovered)). Fino a 60 € recupera tutto; oltre, usa dieci rate uguali dal cedolino del conguaglio, proseguendo in N+1 se serve.

Prima del conguaglio, se il dovuto scende sotto il pagato, non paga e non recupera (`overpayment_pending_conguaglio`).

Ogni esecuzione registra una `CalculationDecision` per la funzione `somma_esente`, con importo firmato e motivo: `share_paid`, `not_due`, `overpayment_pending_conguaglio`, `settled_at_conguaglio`, `overpayment_recovered`, `overpayment_recovery_opened`, `overpayment_recovered_at_termination`, `installment_posted`, `last_installment_posted`, `installment_posted_adjustment_run`, `settled_at_termination`.

Il recupero registra `somma_esente_recovery_{run_id}` su `CREDIT_RECOVERIES`, codice 1704 come l'importo pagato (vedi [conti e F24](payroll-remittance.md#ledger-accounts-and-f24-remittance)).

Il trattamento integrativo segue una regola diversa: recupera l'indebito appena rilevato, in otto rate se supera 60 € (art. 1 c. 3 D.L. 3/2020). Ogni recupero registra una `CalculationDecision` per `trattamento_integrativo_recovery`, con importo negativo e residuo.

## Recupero alla cessazione { #recovery-at-the-end-of-the-employment }

Nessuna rata supera la fine del rapporto. Le circolari AdE 29/E/2020 par. 6 e 4/E/2025 par. 1.2 richiedono al conguaglio di fine rapporto il recupero dei crediti non dovuti «in un'unica soluzione, indipendentemente dall'importo, in mancanza di ulteriori retribuzioni sulle quali operare il recupero in maniera dilazionata». Le leggi (art. 1 c. 3 D.L. 3/2020 e art. 1 c. 7 L. 207/2024) non disciplinano la cessazione.

L'ultima esecuzione è quella `termination`, oppure l'ultimo slot di trattenuta se il rapporto finisce nell'anno fiscale. Se finisce il 31 dicembre, è la tredicesima e non lo stipendio ordinario di dicembre. Qui i tre crediti seguono `RecoveryPlan.post`:

- recupera per intero un'eccedenza rilevata al conguaglio, anche sopra 60 € (`overpayment_recovered_at_termination`);
- registra tutto il residuo di un piano corrente o precedente (`settled_at_termination`) e lo chiude. Se il residuo del piano corrente non è più un'eccedenza, chiude il piano e salda il credito: può pagare di nuovo il trattamento integrativo dovuto.

Se il cedolino non copre il recupero, l'importo non scompare: le circolari richiamano l'art. 23 c. 3 DPR 600/1973 e va comunicato al lavoratore. Il tetto delle trattenute dà precedenza ai recuperi dei crediti, poi a IRPEF e addizionali.

La parte scoperta genera `credit_recovery_shortfall_{run_id}` su `CREDIT_RECOVERY_SHORTFALL`; quando viene poi trattenuta, la stessa riga va su `CREDIT_RECOVERIES`. È tracciata in `shortfall.credit_recovery`, separata da IRPEF, e segnalata da `withholding_shortfall_unrecovered` (`provisional`).

Esempio: piano somma esente 2025 di 200 EUR in dieci rate da 20, tre già registrate; rapporto dal 1 gennaio al 31 marzo 2026. Gennaio e febbraio registrano 20 EUR ciascuno, marzo 200 - 5 x 20 = 100 EUR. Nessun recupero resta nello stato finale.

## Aggiustamenti dopo il conguaglio { #adjustment-runs-after-the-conguaglio }

Un aggiustamento pagato dopo il conguaglio dell'anno N applica ancora i suoi effetti: registra la rata seguente di ogni piano aperto, con `installment_posted_adjustment_run`.

- Trattamento integrativo e somma esente registrano la rata su `CREDIT_RECOVERIES`. Il piano continua solo finché il residuo resta pari all'eccedenza ancora pagata. Se un aggiustamento cambia il reddito e il residuo non è più tale eccedenza, chiude il piano e salda quanto ora dovuto, anche pagando il credito tornato spettante.
- Il piano dell'ulteriore detrazione fa parte dell'IRPEF di N. L'aggiustamento rifà il saldo cumulato e trattiene il saldo meno quanto resta rinviato dopo la rata. Se il saldo scende sotto quel residuo, per esempio perché torna la detrazione, chiude il piano e salda l'anno (`recovery_absorbed_by_conguaglio`). Un nuovo indebito durante il piano è recuperato per intero nell'esecuzione, senza aggiungerlo al piano.
- Il piano dell'ulteriore detrazione fa parte dell'IRPEF di N. L'aggiustamento rifà il saldo cumulato, trattenendo il saldo meno quanto resta rinviato dopo la rata. Se il saldo scende sotto quel residuo, per esempio perché torna la detrazione, chiude il piano e salda l'anno (`recovery_absorbed_by_conguaglio`). Un nuovo indebito durante il piano è recuperato per intero nell'esecuzione, senza aggiungerlo al piano.

Per gli obblighi residui, vedi [stato dell'anno successivo e conti](payroll-state-next-year.md).
