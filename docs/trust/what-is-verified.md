# Che cosa viene verificato

Vuoi capire chi ha ricontrollato le regole del contratto? Prima del calcolo, leggi `readiness`. L’esempio mostra il livello del contratto e se almeno un caso è stato confrontato con un cedolino reale o un esempio ufficiale.

```python
from italian_payroll_engine import PayrollEngine

ruleset = PayrollEngine.bundled().inspect_ruleset("metalmeccanico-federmeccanica")
print(ruleset.readiness.value, ruleset.axes.externally_compared)
```

Risultato:

```text
ai_verified True
```

## Correttezza del software { #layer-1-software-correctness }

I test verificano che il motore applichi le regole modellate. Non dimostrano che le regole siano giuste o che tu abbia fornito tutti i dati. Vedi [Prove di correttezza](../contributing/quality-and-review.md#software-correctness-evidence).

## Correttezza delle fonti { #layer-2-source-correctness }

Una tabella vecchia resta scorretta, anche se il software la applica senza errori. Solo i contratti collettivi (CCNL) hanno un livello di verifica. Fisco, INPS e addizionali registrano la [provenienza](provenance.md) per singola regola. Il bundle contiene <!-- trust:readiness-ai -->44<!-- /trust:readiness-ai --> CCNL verificati con AI, <!-- trust:readiness-human -->0<!-- /trust:readiness-human --> con controllo umano e <!-- trust:rules-verified -->11028<!-- /trust:rules-verified --> regole pagabili verificate.

## Completezza del caso { #layer-3-case-completeness }

Le prove coprono condizioni precise. Controlla se coincidono con il tuo caso. Leggi `blockers`, `issues`, `decisions` e `capability_report`: un dato o una regola mancante possono lasciare il calcolo incompleto o provvisorio.

## Come mettere insieme i tre controlli { #reading-all-three-layers-together }

| Che cosa osservi | Che cosa fare |
| --- | --- |
| Errore o NaN (un valore che non è un numero) | Segnala su GitHub un caso riproducibile, senza dati personali. |
| Importi diversi dal cedolino | Controlla le fonti in `result.rulesets` e le condizioni del confronto. |
| Voci mancanti o differenze piccole | Leggi blocchi, decisioni e perimetro del caso. Non presumere che sia un arrotondamento. |

`is_payable` dice solo che il motore non ha trovato blocchi. `simulation` può accettare una bozza; `operational` no. Vedi [le modalità di calcolo](reading-a-result.md#simulation-and-operational-modes).

## Completezza e stato di verifica { #completeness-and-readiness }

La completezza dice quante clausole lette sono chiuse ([rapporto](completeness.md)). Il livello dice chi ha ricontrollato i valori. Un contratto completo resta una bozza finché manca il controllo. Finché restano clausole aperte non può salire di livello, salvo lacune dichiarate come un testo non pubblicato.

## I tre livelli { #the-three-levels }

| Livello | `readiness` | Requisiti | CCNL |
|---|---|---|---:|
| 📝 Bozza | `draft` | Valori letti dal testo, ognuno con la propria fonte | <!-- trust:readiness-draft -->93<!-- /trust:readiness-draft --> |
| 🤖 Verificato dall'AI | `ai_verified` | Modello completo, revisione AI separata dall'estrazione sul testo firmato, almeno un cedolino confrontato con un risultato non prodotto dal motore | <!-- trust:readiness-ai -->44<!-- /trust:readiness-ai --> |
| 🧑 Verificato da una persona | `human_verified` | Gli stessi controlli e un nuovo controllo degli stessi valori da parte di una persona | <!-- trust:readiness-human -->0<!-- /trust:readiness-human --> |

Per alcuni CCNL verificati dall'AI il programma di confronto ha lavorato su una paga inserita da noi. Conferma quindi contributi, imposta, netto e TFR, ma non la paga, il lordo o il costo del datore. La paga del contratto è confermata da una seconda lettura della tabella, non da un cedolino.

Il bundle comprende <!-- trust:ccnl-total -->137<!-- /trust:ccnl-total --> CCNL. Le [pagine dei contratti](../contracts/index.md) mostrano i livelli e le clausole. La CI applica i [criteri di promozione](../contributing/quality-and-review.md#promotion-criteria).

Usa una bozza per stime o prove, non per presentare un netto certo. Per un contratto verificato con AI, mostra livello e data di revisione accanto agli importi, oppure confrontali con il fornitore paghe. Controlla gli importi prima di pagare e avverti che nessuna persona li ha firmati. Anche la verifica umana non certifica ogni caso. Se accetti solo quella, controlla `RulesetReadiness.HUMAN_VERIFIED` prima del calcolo.

### Stato di verifica nell’API pubblica { #readiness-in-the-public-api }

- `engine.list_contracts()` mostra `ContractSummary.readiness` e `validity` (`first_day`, `last_day`). Per la data di calcolo usa `validity`, non `RulesetIdentity.effective_from`: la decorrenza dell’accordo può precedere la prima tranche. `catalog.get_ccnl(ccnl_id)` espone la stessa validità.
- `engine.inspect_ruleset(ccnl_id)` mostra identità, `source_hash`, livello e assi di confronto. `is_verified` vale oltre `draft`. Per fisco, INPS e addizionali `readiness` e `axes` sono `None`.
- `result.rulesets` indica i dati effettivamente letti. Nell’anno di competenza, un’esecuzione senza paga base alla data richiesta resta fuori con `run_not_computed`. Succede anche se indichi anzianità e manca l’importo relativo.

### Assi di verifica { #assurance-axes }

`externally_compared` indica almeno un caso `verified` con cedolino o esempio ufficiale; `program_compared` almeno un confronto con altro programma su dati fittizi. Il secondo è più debole: nessuno ha ricevuto quella paga. Il controllo dello schema allinea `verification.verified_cases` e `verification.generated_cases` ai casi. I [test di rilascio](../contributing/quality-and-review.md#software-correctness-evidence) riguardano il commit del bundle, non ogni insieme di regole.

## Cosa non viene verificato { #what-is-not-verified }

Il bundle contiene <!-- trust:reference-cases -->83<!-- /trust:reference-cases --> casi tabellari: <!-- trust:reference-cases-verified -->17<!-- /trust:reference-cases-verified --> confrontati con un cedolino o esempio ufficiale, <!-- trust:reference-cases-generated -->32<!-- /trust:reference-cases-generated --> con un altro programma su dati fittizi e <!-- trust:reference-cases-source-linked -->34<!-- /trust:reference-cases-source-linked --> collegati solo alle tabelle modellate. Non verificano un cedolino completo. Vedi [Criteri delle prove](../contributing/quality-and-review.md#reference-case-verification-status) e [come confrontare il tuo caso](comparing-payroll-results.md).

## Note sulla copertura e semplificazioni { #coverage-notes-and-simplifications }

Ogni pagina contrattuale elenca `coverage.notes`, traccia delle scelte di modellazione. Le note `simplification` indicano errori noti, dove il modello si discosta volutamente dal testo. Leggile prima di usare un risultato in un contesto delicato.

Un esempio di scelta dichiarata, dal [registro del CCNL Legno Arredamento Federlegno](../contracts/register/legno-arredamento-federlegno.md):

!!! warning "Lettura dichiarata"
    Nel terzo periodo di apprendistato la paga è intermedia fra la categoria attuale e quella finale (accordo firmato del 13 dicembre 2016, p. 35). La clausola non elenca le voci da considerare. Il motore fa la media dell'intera paga tabellare (minimo, contingenza ed EDR): è una nostra interpretazione.
