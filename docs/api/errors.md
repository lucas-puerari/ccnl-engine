# Errori { #errors }

Intercetta `PayrollEngineError` o una sua sottoclasse quando gestisci un ingresso errato, dati mancanti o difetti del bundle. La classe è esportata dalla radice del pacchetto. Ogni errore ha un `code` stabile, una `feature`, il `ruleset` coinvolto e una `remediation`. Non è un `ValueError`.

| Errore | `code` | Quando compare |
|---|---|---|
| `InvalidInputError` | `invalid_input` | Un ingresso o argomento della facciata non è valido; `field` lo identifica, per esempio `"PeriodFacts.events[2]"` o `"Employment.roles['x']"` |
| `UnknownCcnlError` | `unknown_ccnl` | Lo slug o il codice CCNL non è nel bundle |
| `UnknownLevelError` | `unknown_level` | Il codice del livello non appartiene al CCNL |
| `MissingRuleError` | `missing_rule` | Il bundle non ha un valore della regola alla data in cui l'esecuzione la legge |
| `MissingRequiredFactError` | `missing_required_fact` | Il calcolo richiede un fatto non fornito da chi chiama |
| `UnsupportedTaxYearError` | `unsupported_tax_year` | Mancano le tabelle fiscali per l'anno del pagamento |
| `OutOfScopeError` | `out_of_scope` | Il motore non modella il calcolo richiesto |
| `DataIntegrityError` | `data_integrity` | Un file incluso manca, è illeggibile, non è JSON o non corrisponde all'hash del manifesto, verificato una volta per risorsa; oppure l'esecuzione viola un'invariante di stato. Reinstalla il pacchetto |

Gli ingressi sono dataclass immutabili, validati alla creazione. I validatori condivisi controllano tipo e intervallo degli scalari: gli importi `Decimal` devono essere finiti e avere valore assoluto inferiore a `1E+9`; un campo `int` non accetta `bool`; una data non accetta `datetime`; un enum accetta un membro o il suo valore stringa. Le raccolte sono controllate elemento per elemento e memorizzate come tuple o insiemi immutabili.

Un fatto mancante che riduce il risultato produce un `CalculationIssue`. Il suo `fact` indica il campo pubblico da compilare, per esempio `seniority`, `contribution_history`, `sector`, `activity`, `agreement_signed_on` o `employment_income`.

::: italian_payroll_engine.PayrollEngineError

::: italian_payroll_engine.DataIntegrityError

::: italian_payroll_engine.InvalidInputError

::: italian_payroll_engine.MissingRequiredFactError

::: italian_payroll_engine.MissingRuleError

::: italian_payroll_engine.OutOfScopeError

::: italian_payroll_engine.UnknownCcnlError

::: italian_payroll_engine.UnknownLevelError

::: italian_payroll_engine.UnsupportedTaxYearError

Una parola chiave sconosciuta al costruttore di un ingresso, o un argomento obbligatorio omesso, genera il `TypeError` nativo di Python prima della validazione del motore. È un errore di programmazione, non un valore d'ingresso errato. Una richiesta salvata con un'altra versione dello schema genera `InvalidInputError` con un rimedio: non esiste migrazione. Leggila con la versione che l'ha scritta o ricreala.
