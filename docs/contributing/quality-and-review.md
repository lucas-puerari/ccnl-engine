# Promuovere la verifica di un CCNL

Vuoi promuovere un contratto da bozza a verificato? Controlla prima il livello attuale. Esegui l’esempio per leggere il livello già dichiarato per Federmeccanica.

```python
from italian_payroll_engine import PayrollEngine

ruleset = PayrollEngine.bundled().inspect_ruleset("metalmeccanico-federmeccanica")
print(ruleset.readiness.value)
```

Risultato:

```text
ai_verified
```

## Criteri di promozione { #promotion-criteria }

### Da `draft` a `ai_verified` { #from-draft-to-ai_verified }

Fai controllare il file sul testo firmato da una persona o da un modello AI, separatamente dall’estrazione. Servono tutti questi requisiti:

1. Il [rapporto di completezza](../trust/completeness.md) conferma il censimento dal testo e la chiusura di ogni requisito. Non restano regole pagabili deboli o limiti aperti, salvo residui dichiarati. `scripts/completeness/report.py --check` blocca un CCNL verificato incompleto.
2. La fonte primaria è accessibile tramite `meta.sources`. Minimi, scatti, mensilità aggiuntive, divisore orario e indennità fisse coincidono con il testo.
3. Il [registro revisioni](contract-review-log.md#review-log) contiene la revisione. Ogni valore controllato è `verified` e ha il suo `review_id`.
4. Assegna una fonte a ogni regola pagabile `assumed` o `missing` del file e portala a `derived` o `verified`.
5. Controlla settore INPS, apprendistato e TFR su fonti primarie.
6. Aggiungi un [caso `verified`](reference-case-evidence.md#reference-case-verification-status) da un cedolino reale anonimizzato o da un esempio ufficiale non sintetico. Se non ne hai nessuno, vale un [cedolino prodotto da un altro programma](reference-case-evidence.md#a-payslip-generated-by-another-program). `scripts/provenance/check.py` non concede esenzioni per il caso di riferimento. Con `python scripts/provenance/check.py --index` vedi casi, livelli, stati e grandezze per CCNL.
7. Copri gli otto importi nei risultati della [matrice](../trust/validation-matrix.md#evidence-per-ccnl): minimo, lordo, contributi del lavoratore, contributi del datore, imposta, netto, TFR e costo del datore. Componenti e aliquote non sostituiscono i totali.

    Per ogni CCNL e importo il controllo guarda due cose: se c’è una prova qualsiasi e se c’è un risultato indipendente dalle fonti del bundle (`provider output`: un altro programma o un esempio ufficiale). Rifiuta ogni importo mancante che non sia già elencato in `scripts/provenance/readiness/baseline.json`.

    La lista può solo ridursi. Una nuova voce richiede una riga `allow-growth:` nella pull request per `scripts/quality/baseline/check.py` e riguarda solo CCNL senza cedolino, esempio ufficiale o tabella di un programma indipendente.
8. Compila `verification.owner` con responsabile e tempo per aggiornare dopo un rinnovo. `verification.review_due` deve seguire l’ultima revisione. Vedi [Piano delle revisioni](../trust/review-plan.md).
9. Imposta `verification.readiness` a `"ai_verified"` nel JSON.

### Da `ai_verified` a `human_verified` { #from-ai_verified-to-human_verified }

Una persona ricontrolla sul testo firmato tutti i valori delle altre revisioni. La nuova voce ha `reviewer_kind` e `independence` pari a `human`. Indica le voci in `rechecks`, i valori in `checked` e il ruolo, mai il nome. Il controllo respinge i valori che nessuna persona ha letto. Poi imposta `verification.readiness` a `"human_verified"`.

## Guide di riferimento

### Registro revisioni { #review-log }

Vedi [come registrare il controllo e le divergenze](contract-review-log.md#review-log).

### Prove di correttezza { #software-correctness-evidence }

Vedi [che cosa provano i test e che cosa controlla la CI](quality-checks.md#software-correctness-evidence).

### Stato dei casi di riferimento { #reference-case-verification-status }

Vedi [come scegliere una prova indipendente](reference-case-evidence.md#reference-case-verification-status).
