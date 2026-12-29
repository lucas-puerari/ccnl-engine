# `italian_payroll_engine.catalog`

Consulta il catalogo prima di eseguire un calcolo. Trovi i contratti nel bundle, i loro livelli e stato di verifica, l'identità degli insiemi di regole e il catalogo delle funzioni. Vedi [Trova un CCNL e i suoi livelli](../examples.md#find-a-ccnl-and-its-levels).

## Contratti e insiemi di regole { #contracts-and-rulesets }

Chiama `engine.list_contracts()` per avere un `ContractSummary` per ogni CCNL del repository: `ccnl_id`, `name`, `cnel_code`, `family`, `readiness`, `validity`. Con `engine.inspect_ruleset(ccnl_id)` ottieni il `RulesetAssurance` di un CCNL, cercato per slug o codice CNEL. È lo stesso valore che trovi in `result.rulesets`.

```python
from italian_payroll_engine import PayrollEngine

engine = PayrollEngine.bundled(mode="operational")
ruleset = engine.inspect_ruleset("commercio-confcommercio")
if not ruleset.is_verified:
    print(ruleset.readiness)  # the run of this CCNL is blocked
```

| Campo di `RulesetAssurance` | Cosa indica |
|---|---|
| `identity` | `RulesetIdentity`: identificativo, versione, validità, fonte e `source_hash` |
| `kind` | `RulesetKind`: `ccnl`, `tax`, `inps` o `surtax`, assegnato dal loader |
| `readiness` | `RulesetReadiness` del CCNL; `None` se il tipo non ha un livello |
| `is_verified` | `True` se un modello di IA o una persona ha verificato i valori (`ai_verified`, `human_verified`) |
| `review_due` | Data della prossima revisione del CCNL (`verification.review_due`); `None` per gli altri tipi |
| `review_overdue(day)` | `True` se `review_due` precede `day`; blocca l'esecuzione `operational` pagata dopo tale data |
| `axes` | `AssuranceAxes` del CCNL (`externally_compared`, `program_compared`); `None` per gli altri tipi |

`ContractSummary.validity` è la `ValidityWindow` in cui ogni regola del CCNL nel bundle ha un valore: tabelle retributive, parametri e regole di lavoro. Include `first_day` e `last_day`, entrambi inclusi; `last_day` vale `None` se non c'è una scadenza. Un mese compreso non genera `MissingRuleError`. Fuori dalla finestra, l'errore compare quando il calcolo legge una regola non valida alla data richiesta.

Quattro CCNL hanno tabelle retributive del 2026 che partono dopo gennaio: `anas` dal 1 marzo, `igiene-ambientale-utilitalia` dal 1 febbraio, `lavanderie-industriali-assosistema` dal 1 maggio e `metalmeccanico-confimi-pmi` dal 1 giugno. Per loro, un anno di competenza o fiscale che parte da gennaio è parziale. Vedi [Risultati](italian_payroll_engine.md#results).

```python
from italian_payroll_engine import PayrollEngine

engine = PayrollEngine.bundled()
(anas,) = (c for c in engine.list_contracts() if c.ccnl_id == "anas")
anas.validity.first_day  # → datetime.date(2026, 3, 1)
```

## Famiglie contrattuali { #contract-families }

Ogni CCNL indica in `meta.family` l'identificativo di una famiglia nel catalogo centrale. `list_families()` restituisce `ContractFamily` con `id`, `name`, `description` e `criteria`. La famiglia raggruppa contratti di un settore produttivo anche se cambiano dimensione, forma giuridica o firmatari del datore di lavoro: `metalmeccanica` include industria, piccola industria, cooperative e artigianato. Non seleziona regole e non dipende da `tax_sector` né dal codice CNEL.

Filtra con `engine.list_contracts(family=...)` o `search_ccnls(query, family=...)`, sia nel bundle sia in un repository personalizzato. Un identificativo assente dal catalogo genera `InvalidInputError`.

```python
from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.catalog import list_families

engine = PayrollEngine.bundled()
for family in list_families():
    print(family.id, family.name)
engine.list_contracts(family="edilizia")  # the five construction CCNLs
```

::: italian_payroll_engine.catalog.ContractFamily

::: italian_payroll_engine.catalog.FamilyAssignment

::: italian_payroll_engine.catalog.list_families

::: italian_payroll_engine.catalog.CapabilityCatalog

::: italian_payroll_engine.catalog.CapabilityEntry

::: italian_payroll_engine.catalog.CapabilityImplementation

::: italian_payroll_engine.catalog.CcnlId

::: italian_payroll_engine.catalog.ContractSummary

::: italian_payroll_engine.catalog.LevelSummary

::: italian_payroll_engine.catalog.RulesetAssurance

::: italian_payroll_engine.catalog.AssuranceAxes

::: italian_payroll_engine.catalog.RulesetIdentity

::: italian_payroll_engine.catalog.RulesetKind

::: italian_payroll_engine.catalog.RulesetReadiness

::: italian_payroll_engine.catalog.ValidityWindow

::: italian_payroll_engine.catalog.get_ccnl

::: italian_payroll_engine.catalog.search_ccnls

::: italian_payroll_engine.catalog.supported_tax_years

## Luoghi e fonti { #places-and-sources }

| Campo o funzione | Cosa indica | Quando serve |
|---|---|---|
| `regions(year)`, `municipalities(year)` | Codici e nomi dei luoghi | Per compilare `PeriodFacts.regione` e `PeriodFacts.comune_belfiore` |
| `ContractSummary.sources` | Documenti citati dal file del CCNL | Per risalire alle fonti |
| `ContractSummary.withholding_agent` | Se il datore di lavoro trattiene l'IRPEF | Per conoscere il ruolo del datore |
| `LevelSummary.apprenticeship_tracks` | Percorsi di apprendistato che portano al livello | Per scegliere il percorso |
| `LevelSummary.named_tracks` | Percorsi seguiti solo se `Apprentice.track` li indica, anche quando il livello ne ha uno solo | Per specificare il percorso |
| `LevelSummary.valid_until` | Primo giorno in cui il livello non è più accettato | Per verificare la scadenza |
| `list_levels(ccnl_id, period=...)` | Livelli ammessi nel periodo di competenza | Per scegliere il livello |

::: italian_payroll_engine.catalog.regions

::: italian_payroll_engine.catalog.municipalities

::: italian_payroll_engine.catalog.Jurisdiction

::: italian_payroll_engine.catalog.SourceDocument
