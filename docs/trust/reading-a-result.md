# Leggere un risultato { #reading-a-result }

Calcoli la paga di gennaio, ma non indichi il comune di residenza. Il motore mostra comunque degli importi. Non usarli per pagare: senza il comune il motore non può valutare l'imposta comunale. Vedi [l'esempio in Python](#reading-the-assurance).

Leggi i motivi del blocco. Inserisci i dati mancanti e ripeti il calcolo. Se manca una regola o il motore non copre il caso, non basta aggiungere dati: fai verificare gli importi fuori dal motore prima di pagare. Se devi riportare un totale bloccato, indicalo come stima, non come importo da pagare.

## Che cosa controllare

- **Puoi usare gli importi per pagare?** Il motore risponde sì o no con `result.is_payable`.
- **Che cosa impedisce il pagamento?** L'elenco `result.blockers` contiene un blocco (`ResultBlocker`) per ogni causa. Leggi `remediation` per sapere cosa fare. Un importo mostrato non è per forza pronto da pagare.
- **Su che cosa si basa il risultato?** Il riepilogo `result.assurance` (`ResultAssurance`) dice se il calcolo è definitivo, che cosa copre, quali prove sostengono le regole, quali insiemi di regole ha letto, in quale modalità gira e quali limiti restano.

Il motore ricava i primi due campi dal riepilogo. Chi lo chiama non li imposta. Il motore deve avere dati dichiarati per ogni funzione necessaria, oppure registrare perché non la applica. Un valore preimpostato non sostituisce un dato richiesto.

Per risalire alle regole usate, leggi anche `result.rulesets`. Ogni `RulesetAssurance` indica identità, impronta del contenuto (hash), tipo e stato di verifica. Gli insiemi possono riguardare contratto collettivo (CCNL), imposte, contributi INPS, retribuzione variabile e imposte locali.

`CompetenceYearResult` espone gli stessi quattro campi per l'anno. Ogni aspetto prende lo stato peggiore dei singoli calcoli. Insiemi di regole, blocchi e limiti compaiono una volta sola. L'anno è pagabile solo se lo sono tutti i calcoli.

## Leggere la garanzia { #reading-the-assurance }

Qui il codice stampa solo i blocchi per i fatti da dichiarare a ogni esecuzione. Il risultato può avere anche altri blocchi.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()
result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(regione="IT-25"),  # Comune e famiglia non dichiarati.
    )
)

print(result.is_payable)
for blocker in result.blockers:
    if blocker.code.value == "requirement_unresolved":
        print(blocker.feature, blocker.detail)
```

Risultato:

```text
False
addizionale_comunale facts.comune_belfiore
family_deductions facts.family_composition
```

## Segnali del risultato { #result-signals }

### Pagabilità { #1-payability }

Controlla anche `is_net_pay_payable` per il netto e `is_employer_cost_complete` per `period_employer_cost`. Per esempio, se manca un’aliquota INAIL applicabile, il netto può essere pagabile anche se il costo del datore è incompleto. Lo stesso vale per un fondo sanitario dovuto ma non modellato.

### Decisioni { #2-decisions }

`issues` spiega che cosa peggiora lo stato del calcolo. `decisions` spiega che cosa ha deciso il motore, anche se non deve pagare nulla. Ogni importo registrato ha almeno una decisione. Una cifra fornita al posto di una regola ha origine `caller_supplied`. Vedi [Decisioni e versioni](decisions.md#decisions-and-attribution) e usa `bundle_version` per identificare la base dati.

### Rapporto sulle capacità { #3-capability-report }

`capability_report` dice che cosa il motore ha calcolato e se manca qualcosa. Leggi i [codici dei blocchi, gli stati e i valori preimpostati](result-blockers.md). Nell’anno le decisioni seguono l’ordine dei pagamenti e i problemi non si ripetono.

## Pagamento prudente { #fail-closed-payability }

Ogni funzione applicabile va calcolata per intero. Se un dato obbligatorio per stabilire l’applicabilità resta al valore preimpostato, il motore chiede il dato con `requirement_unresolved`, a meno che una decisione escluda la funzione. Una rata dell’addizionale precedente non basta a decidere quella di quest’anno.

| Funzione | Dato da dichiarare |
| --- | --- |
| Addizionale regionale | `facts.regione` |
| Addizionale comunale | `facts.comune_belfiore` |
| Detrazioni per familiari | `facts.family_composition`: `FamilyComposition()` dichiara che non ce ne sono. |

Il datore domestico non è sostituto d’imposta: il motore non gli chiede questi dati. Per il sostituto, un domicilio ignoto dà `residence_unknown`, importo `None` e stato `incomplete`, non un’esenzione. Vedi [Decisioni sulle addizionali](../engine/surtax-decisions.md#surtax-decisions).

## Regole di pagabilità { #payability-rules }

Una regola `derived` cita la fonte senza un controllo registrato sul valore. Non blocca da sola. Nel bundle <!-- trust:rules-verified -->11250<!-- /trust:rules-verified --> regole pagabili sono `verified`. Leggi `remediation` come testo per persone; nel tuo codice usa `code`, `feature` e `detail`. Vedi [Tabella dei blocchi](result-blockers.md#payability-rules).

### Cosa offre il bundle { #what-the-bundle-gives }

Controlla i blocchi anche se hai dichiarato residenza e famiglia. Potrebbero mancare lo stato iniziale, i redditi e i contributi di altri rapporti, la destinazione del TFR alla Tesoreria o l’aliquota INAIL. Una regola può essere `assumed`, per esempio se il comune non ha ancora chiuso l’elenco delle delibere. Il bundle ha <!-- trust:extra-months-assumed -->0 su 137<!-- /trust:extra-months-assumed --> CCNL senza clausola citata sul numero di mensilità.

Il bundle contiene <!-- trust:rules-missing -->0<!-- /trust:rules-missing --> regole `missing`. Se il motore ne legge una, registra anche `rule_source_missing` e stato `incomplete`. Vedi [Provenienza](provenance.md#current-counts).

## Limiti del modello { #model-limitations }

Un **limite** è un punto in cui il modello semplifica o non copre una regola. Può essere chiuso, con una fonte o una nostra scelta, oppure valere ancora: aperto, senza fonte o in attesa di pubblicazione. I limiti del motore stanno in `knowledge/limitation/engine.json`; quelli scritti nel file di un contratto sono nelle sue note di copertura. Restano <!-- trust:limitations-holding -->26<!-- /trust:limitations-holding --> limiti. Di questi, <!-- trust:limitations-current -->22<!-- /trust:limitations-current --> possono bloccare un cedolino calcolato con le regole del <!-- trust:limitations-year -->2027<!-- /trust:limitations-year -->, <!-- trust:limitations-later -->1<!-- /trust:limitations-later --> contano solo dagli anni successivi e <!-- trust:limitations-none -->3<!-- /trust:limitations-none --> non bloccano alcun calcolo.<!-- trust:limitations-past --><!-- /trust:limitations-past -->

<!-- trust:limitations-closed -->Limiti chiusi con una fonte: 125; limiti chiusi con una nostra scelta: 54.<!-- /trust:limitations-closed -->

Il risultato elenca i limiti che riguardano quel cedolino in `result.assurance.limitations` e i motivi di blocco in `result.blockers`. Per le clausole non ancora lette, consulta la [completezza dei contratti](completeness.md).

## Modalità simulazione e operativa { #simulation-and-operational-modes }

`PayrollEngine.bundled(mode=...)` cambia i blocchi, non gli importi. In `simulation` (predefinita) puoi ottenere un risultato pagabile anche da una bozza. Lo stato di verifica è visibile, ma non blocca.

In `operational`, un CCNL in bozza o senza identità blocca con `ruleset_not_verified`. Lo stesso vale per un insieme di regole che traccia un livello e non risulta verificato, o se la revisione è scaduta. Il motore mostra comunque importi e blocchi. I <!-- trust:readiness-ai -->43<!-- /trust:readiness-ai --> CCNL verificati con AI e i <!-- trust:readiness-human -->0<!-- /trust:readiness-human --> verificati da persone superano il requisito sul livello, non necessariamente gli altri blocchi.

### Data di revisione durante l’esecuzione { #review-date-at-run-time }

Il giorno di `RulesetAssurance.review_due` è ancora valido. Se paghi dopo, `operational` blocca e `remediation` mostra entrambe le date. Il controllo vale anche con la libreria installata. `is_verified` indica il livello del file: per una data precisa usa `review_overdue(day)`. `simulation` non blocca né per livello né per data. Vedi [i tre livelli](what-is-verified.md#the-three-levels).
