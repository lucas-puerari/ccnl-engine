# Stato iniziale e saldi importati { #opening-state-and-imported-balances }

Usa questa pagina quando inizi a calcolare cedolini con uno storico già esistente. Per esempio, importa tre pagamenti precedenti con `OpeningBalances` prima di calcolare aprile.

Ogni cedolino parte dallo stato iniziale per l'IRPEF progressiva dell'anno fiscale (art. 23 c. 1 e c. 3 DPR 600/1973) e per l'imponibile INPS dell'anno di competenza fino al massimale IVS (L. 335/1995 art. 2 c. 18). Il primo cedolino del nuovo anno trattiene anche quanto resta dal conguaglio precedente: addizionali, recuperi rateizzati e insufficienze differite. Servono quindi lo stato e gli imponibili degli altri rapporti del lavoratore. Senza questi dati il calcolo è una simulazione non pagabile. Vedi [Stato del cedolino e cambio d'anno](payroll-state.md).

## Storico del rapporto { #history-of-the-employment }

Il motore verifica il contenuto dello stato, non solo se hai passato il campo. Segnala il blocco `missing_fact opening_state` (anomalia `opening_state_unknown`, stato `incomplete`) nei seguenti casi:

* Manca un mese ordinario precedente nell'anno di competenza, da gennaio o dall'inizio del rapporto. `PeriodState.zero()` su giugno, per un assunto a gennaio, perde gennaio fino a maggio anche se passato esplicitamente invece che come default di `PeriodInput.opening_state`.
* Il rapporto è iniziato prima dell'anno di competenza, oppure `Employment.employment_period` non è specificato, e lo stato non contiene nulla dell'anno fiscale precedente: né cedolini chiusi, né dati di cassa (progressivi, limiti usati, obblighi; un solo debito di netto non conta). Gennaio da zero perderebbe addizionali e recuperi del 2025.
* Lo stato discende da un cedolino senza storico, o dal conguaglio di un sostituto d'imposta calcolato senza `regione` o `comune_belfiore`. Quel conguaglio non determina le addizionali annuali: non trattiene saldo, non apre rate o acconto comunale dell'anno dopo e perde l'acconto pregresso. `PeriodState.history_known` diventa `False` nello stato di chiusura e dopo `close_tax_year()`. I cedolini successivi restano bloccati finché non ricalcoli la catena con i dati mancanti.

Un cedolino dovuto ma non calcolabile perché il bundle non ha regole salariali alla sua data (`uncovered_runs`, blocco annuale `run_not_computed`) non produce saldi. Ogni stato di chiusura lo conserva in `PeriodState.uncomputed_runs`. Il blocco riguarda i cedolini successivi, che perdono i progressivi, e il conguaglio anche se il cedolino mancante è successivo: se mancano le tabelle di dicembre e della tredicesima, il conguaglio di novembre è bloccato.

Ogni cedolino bloccato chiude con `history_known` a `False`; `close_tax_year()` conserva entrambi i campi e il blocco continua nell'anno successivo. Lo stato conserva autonomamente i cedolini omessi: dopo `stored_state_to_json(stored_closing_state(result))` e `stored_state_from_json(text).state`, anche un `calculate_period` senza indicazione dei cedolini mancanti si blocca. Ricalcola la catena con un bundle completo oppure usa `import_opening_balances()` per ripartire senza cedolini non calcolati.

`PeriodState.zero()` è un dato valido solo per il primo cedolino di un rapporto con data iniziale indicata nello stesso mese. Vale anche per il primo pagamento di `CompetenceYearPlan` o `TaxYearPlan` con `opening_state=None`. Se il rapporto è iniziato in un anno precedente, usa `close_tax_year()` dell'anno prima o importa i saldi. Uno stato creato a mano con `PeriodState(...)` dichiara lo storico che hai costruito.

## Imponibile INPS di altri rapporti { #inps-base-of-other-employments }

Il massimale riguarda il lavoratore (INPS circ. 237/2016 par. 3.1). Gli imponibili di altri rapporti precedenti o simultanei nell'anno di competenza contano anche per la fascia dell'1% IVS aggiuntivo (D.L. 384/1992 art. 3-ter; INPS circ. 6/2026 nota 10). `InpsBaseYtd.other_employers` ha tre valori: `None` se ignoto, `Decimal(0)` se non ci sono altri rapporti, oppure l'imponibile certificato dalla CU o dichiarato.

Passalo in `CurrentYearTaxFacts.other_employment_inps_base` insieme agli altri redditi dell'anno (`CurrentYearTaxFacts.employment_only()` dichiara zero), oppure in `OpeningBalances.inps_bases` con l'imponibile di questo rapporto. Se l'anno fiscale dei fatti coincide con quello di competenza, il dato aggiornato sostituisce quello dello stato e passa ai cedolini successivi.

Un imponibile ignoto non ha limite superiore: con imponibile INPS positivo potrebbe oltrepassare il massimale o la soglia dell'1%. Il motore calcola solo su questo rapporto, senza stimare. Se le regole prevedono un massimale applicabile (storia contributiva ignota o ingresso nella coorte contributiva) o la soglia dell'1%, segnala il blocco `missing_fact other_employers` (anomalia `other_employment_inps_base_unknown`). Il lavoro domestico, contributivo a ore senza queste soglie, non legge l'imponibile degli altri rapporti.

## Storico della malattia { #sickness-history }

`OpeningBalances.sickness_episodes` elenca gli episodi fino all'importazione. `OpeningBalances.sickness_known_from` è il primo giorno da cui l'elenco è completo: usa l'inizio del rapporto se contiene tutti gli episodi. Con `None` l'elenco copre solo l'anno fiscale dal 1 gennaio. Alcuni CCNL contano anni precedenti (Metalmeccanici Federmeccanica: comporto triennale e trattamento cumulato tra episodi; vedi [Malattia su più episodi](work-rules-sickness.md#sickness-counted-over-several-episodes)).

Prima del giorno indicato potrebbero mancare tanti giorni di malattia quanti sono i giorni tra l'inizio della finestra, o del rapporto se successivo, e quel giorno. Per un CCNL che conta la malattia degli anni precedenti, se quei giorni possono superare una soglia, un cedolino di malattia dopo un'importazione a rapporto iniziato senza questa data riceve il blocco `missing_fact sickness_known_from` (anomalia `sickness_history_unknown`); accade sempre se il rapporto è iniziato oltre circa sei mesi prima.

Prima di calcolare, i piani annuali confrontano tutta la sequenza dei pagamenti con i mesi di competenza già chiusi. Non puoi riprendere da un mese precedente, anche se il pagamento è ancora dovuto. Vedi [Ordine dei pagamenti annuali](integration.md#annual-payment-order).

## Saldi di un altro fornitore { #balances-from-a-previous-provider }

`OpeningBalances` contiene i progressivi di un anno fiscale del precedente fornitore e i recuperi ancora attivi. `PayrollEngine.import_opening_balances(balances)` li trasforma nel `PeriodState` iniziale: è la via consigliata per i progressivi non calcolati dal motore, perché li controlla uno per uno. In alternativa puoi [costruire lo stato a mano](#state-built-by-hand). Per conservarlo, usa `stored_imported_state(state)` e `stored_state_to_json`. Il JSON indica l'origine `StateOrigin.OPENING_BALANCES` e il motore che lo ha creato, senza `bundle_version`; conserva queste informazioni ai successivi salvataggi.

Specifica `inps_bases`, `recoveries` e `surtax_obligations`: non hanno default; usa `()` quando sono vuoti. Ogni anno di competenza presente in `payments` o `competence_runs` richiede il suo `InpsBaseYtd`. `import_opening_balances` verifica ogni saldo: importi non negativi e massimo due decimali, più queste condizioni:

| Campo | Controllo |
|---|---|
| `payments` | I `PaymentId` appartengono all'anno fiscale, sono ordinati per pagamento e hanno cedolini distinti. I progressivi richiedono i pagamenti che li hanno generati. |
| `competence_runs` | Cedolini di competenza chiusi in anni fiscali precedenti, anche dicembre pagato nell'anno fiscale successivo. |
| `inps_bases` | Una base per anno di competenza, inclusa quella di altri datori. |
| `trattamento_*`, `somma_esente_*` | Il credito recuperato non supera quello riconosciuto. |
| Saldi fringe | Il fringe tassato non supera il suo valore. |
| `regional_settled`, `municipal_settled` | Addizionali già saldate a una precedente cessazione. |
| `irpef_shortfall`, `surtax_shortfall`, `credit_recovery_shortfall` | Insufficienze ancora da trattenere. |
| `recoveries` | Nessun recupero inizia dopo l'anno fiscale. |
| `surtax_obligations` | Obblighi derivanti dal conguaglio di un anno precedente. |
| `municipal_advance_withheld` | L'acconto non supera l'addizionale trattenuta. |
| `deferred_shortfall` | Il differimento IRPEF richiesto per iscritto deriva solo dal conguaglio di `tax_year - 1`. |

Le violazioni sollevano `InvalidInputError` con feature `opening_balances`.

Se i progressivi includono un precedente rapporto nello stesso anno con lo stesso datore (riassunzione), indica i giorni in `employment_spells`: un `EmploymentSpell(first_day, last_day, fixed_term)` per rapporto. La detrazione dell'art. 13 considera i giorni dei redditi proiettati nei prossimi cedolini (vedi [Regole fiscali](fiscal.md)). `()` indica nessuno; il prossimo cedolino aggiunge il periodo del rapporto attuale.

Per le mensilità aggiuntive, metti in `extra_month_windows` un `ImportedRatei` per ogni mensilità ancora da pagare:

| Nome | Cosa indica |
|---|---|
| `kind` | Tipo `ExtraMonthKind`, oppure `"thirteenth"` o `"fourteenth"`. |
| `payment_year` | Anno di pagamento. |
| `through` | Ultimo giorno conteggiato, nell'anno di pagamento o nel precedente. |
| `matured`, `liquidated` | Ratei maturati fino a quel giorno e parte già liquidata. |
| `weighted` | Se noto, ratei ponderati per la quota part time alla maturazione. |
| `insurer_ratei` | Quota delle indennità INPS e INAIL attribuibile ai ratei, se il CCNL la sottrae alla mensilità (Autoscuole art. 23 D c. 5). `0` significa assente; `None` significa ignota: non si trattiene e compare `insurer_ratei_unknown` al pagamento. |

`OpeningBalances.insurer_ferie` registra la stessa quota per le ferie residue. Il motore sostituisce i mesi fino a `through` con i ratei importati; `None` lascia ignota la finestra fino all'ultimo mese importato.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.inputs import (
    ExtraMonthKind,
    ImportedRatei,
    InpsBaseYtd,
    OpeningBalances,
    PaymentId,
)

engine = PayrollEngine.bundled()
taken_over = engine.import_opening_balances(OpeningBalances(
    tax_year=2026,
    payments=tuple(
        PaymentId.parse(f"2026-0{m}-regular@2026-0{m}-28") for m in (1, 2, 3)
    ),
    inps_bases=(InpsBaseYtd(2026, Decimal(6000), Decimal(0)),),
    recoveries=(),
    surtax_obligations=(),
    extra_month_windows=(
        ImportedRatei(
            kind=ExtraMonthKind.FOURTEENTH,
            payment_year=2026,
            through=date(2026, 3, 31),
            matured=Decimal(1),
        ),
    ),
))
```

L'esempio completo è in `docs/examples/takeover/example.py`: salva lo stato importato in JSON, lo rilegge senza modifiche e riprende da aprile. La quattordicesima paga quattro ratei: quello importato e quelli da aprile a giugno.

```python
--8<-- "docs/examples/takeover/example.py"
```

Per importare un recupero di un credito avviato nel 2026 e ancora aperto, passalo in `recoveries`.

```python
from decimal import Decimal

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.inputs import (
    InpsBaseYtd,
    OpeningBalances,
    RecoveryObligation,
    RecoveryPlan,
)

engine = PayrollEngine.bundled()
opening = engine.import_opening_balances(OpeningBalances(
    tax_year=2027,
    recoveries=(
        RecoveryObligation(
            tax_year=2026,
            plan=RecoveryPlan(
                kind="trattamento_integrativo",
                original_amount=Decimal(160),
                installment_amount=Decimal(20),
                installments_total=8,
                installments_posted=4,
            ),
        ),
    ),
    # No payment of 2027 yet and no other employment of the worker in 2027.
    inps_bases=(InpsBaseYtd(2027, Decimal(0), Decimal(0)),),
    surtax_obligations=(),
))
```

## Stato costruito a mano { #state-built-by-hand }

Se inizi a metà anno puoi anche scrivere direttamente un `PeriodState`. Ha due parti principali:

* `accrual`: quello che è maturato. Cedolini di competenza chiusi, imponibile INPS, TFR, ferie e permessi, ratei delle mensilità aggiuntive.
* `cash`: quello che è stato pagato nell'anno fiscale. Pagamenti, progressivi, crediti riconosciuti e periodi di lavoro.

Il motore non può sapere cosa hai omesso: un campo non indicato vale zero o vuoto, per esempio nessuna addizionale da trattenere. I tipi sono elencati in [Saldi di partenza](../api/inputs.md#state-types).

L'esempio calcola giugno 2026 per un assunto del 1 gennaio. I progressivi da gennaio a maggio sono quelli che il motore calcola per lo stesso lavoratore. Per questo giugno dà lo stesso lordo (1.783,75 €) e lo stesso netto (1.523,46 €) del piano annuale.

```python
--8<-- "docs/examples/midyear/example.py"
```
