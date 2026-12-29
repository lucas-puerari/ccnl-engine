# Per iniziare { #get-started }

Usa italian-payroll-engine per controllare una busta paga o simulare un anno. Puoi provare entrambe le operazioni nella [demo](../../demo/) senza scrivere codice, oppure usare il pacchetto Python. Scegli il controllo se hai già un cedolino con i suoi totali. Scegli la simulazione se vuoi conoscere gli importi dei cedolini di un intero anno.

| Operazione | Cosa ti serve | Cosa ottieni |
|---|---|---|
| [Controlla una busta paga](#check-a-payslip) | Mese, CCNL, livello e totali stampati | Differenze rispetto ai totali calcolati dal motore |
| [Simula un anno](#simulate-a-year-of-pay) | CCNL, livello e tipo di contratto | Lordo, netto e costo del datore di lavoro per ogni cedolino dell'anno |

## Installa { #install }

Serve Python 3.12 o successivo:

```bash
pip install italian-payroll-engine
```

Fissa la versione per ottenere risultati riproducibili: un aggiornamento delle regole cambia gli importi.

## Controlla una busta paga { #check-a-payslip }

```python
--8<-- "docs/examples/check_payslip/example.py"
```

Una differenza non indica ancora un errore nel cedolino. `result.blockers` elenca i dati che mancano al motore, per esempio il comune e i mesi precedenti. Forniscili, poi confronta di nuovo. Parti dai dati stampati sul cedolino: il motore usa il mese, il CCNL e il livello per calcolare i propri totali, che confronta con quelli indicati.

Leggi anche [come confrontare un caso](../examples.md#compare-an-example-payslip) e [i saldi dei mesi precedenti](../engine/opening-state.md).

## Simula un anno { #simulate-a-year-of-pay }

```python
--8<-- "docs/examples/simulate_year/example.py"
```

L'anno non è liquidabile finché non fornisci i dati elencati in `blockers`.

Leggi anche [come trovare un CCNL e i livelli](../examples.md#find-a-ccnl-and-its-levels) e [il calcolo dell'anno intero](../engine/index.md#full-year-calculate_competence_year).

## Leggi il risultato { #read-the-result }

- [Leggi un risultato](../trust/reading-a-result.md): quando un dato mancante blocca il pagamento e come distinguere un importo calcolato da uno liquidabile.
- [Verifica delle regole](../trust/what-is-verified.md): quali prove sostengono le regole.
- [Copertura dei contratti](../contracts/index.md) e [matrice delle funzionalità](../contracts/capability-matrix.md).
- [Integra il motore](../engine/integration.md) nel tuo sistema paghe.
