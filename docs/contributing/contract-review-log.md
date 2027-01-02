# Registrare la revisione di un CCNL

Vuoi aggiungere un controllo al registro? Parti dall’ultima voce per capire che cosa è stato verificato. L’esempio la legge dalla radice del repository senza modificarla.

```python
import json
from pathlib import Path

folder = Path("src/italian_payroll_engine/knowledge/agreement")
contract = json.loads((folder / "metalmeccanico-federmeccanica.json").read_text())
review = contract["verification"]["reviews"][-1]
print(review["reviewer_kind"], bool(review["checked"]))
```

Risultato:

```text
ai True
```

## Registro revisioni { #review-log }

`verification.reviews` contiene le revisioni dalla più vecchia. Aggiungi una voce senza riscrivere le precedenti. Persone e modelli AI usano gli stessi campi:

| Nome | Cosa indica | Quando serve |
|---|---|---|
| `id` | Identificatore unico nel file | Per citare la revisione |
| `date` | Data della revisione | Per ordinare le voci |
| `reviewer` | Ruolo (`maintainer`) o identificatore del modello | Per attribuire il controllo |
| `reviewer_kind` | `human` o `ai` | Per distinguere chi controlla |
| `scope` | File intero o regole esaminate | Per delimitare il controllo |
| `independence` | `same_process`, `separate_session`, `separate_model` o `human` | Per valutare l'indipendenza |
| `checked` | Campi e valori confrontati, per esempio `levels[C3].base_salary 2026-06-01` | Per sapere cosa è stato letto |
| `rechecks` | `id` delle voci ricontrollate, facoltativo | Per collegare i ricontrolli |
| `outcome` | `confirmed`, `corrected`, `flagged` (da ricontrollare) o `demoted` | Per registrare l'esito |
| `sources` | URL e sha256 dei documenti letti | Per ritrovare le fonti |
| `findings` | Differenze e note sul perimetro | Per spiegare i rilievi |
| `divergences` | Differenze rispetto a cedolino o tabella ufficiale dei costi, chiuse con decisione | Per gestire il confronto indipendente |

Compila `checked` dalle domande e risposte della lettura, non copiando elenchi passati.

Unica eccezione alla regola di non riscrivere le voci: il 26 dicembre 2026 gli elenchi `checked` e `rechecks` copiati da voci precedenti sono stati ridotti a quanto effettivamente letto e i nomi di file non più presenti sono stati sostituiti con quelli attuali. Ogni voce lo segnala in un rilievo datato.

Chiudi ogni divergenza con `subject` (entrambi i valori), `cause` e una `decision`:

| Decisione | Significato | Dato richiesto |
|---|---|---|
| `engine_bug` | Errore del motore corretto | `evidence` cita il test di regressione |
| `source_context_missing` | Nell'uscita manca un fatto necessario al confronto | `limitation` cita il limite del file che blocca le esecuzioni interessate |
| `accepted_external_variance` | Differenza spiegata e mantenuta | `review_by` fissa il nuovo esame |
| `external_artifact_error` | Documento incoerente con anno o perimetro del caso, quindi non è prova | `evidence` cita il documento letto |

Il responsabile dell'insieme di regole risponde della divergenza. Un file che cita un limite non dichiarato non si carica. Una differenza inspiegata resta un rilievo `flagged`, non una corrispondenza.

Ogni valore controllato è `verified` e punta alla voce tramite `extraction.review_id`. Il responsabile approva la revisione AI quando viene integrata la pull request. Non duplicare l’approvazione nel registro. Ogni [pagina del contratto](../contracts/index.md) mostra la cronologia.

Controlla le aliquote INPS sulla tabella settoriale dell'anno, se disponibile. Altrimenti usa quella di un settore vicino e le leggi sulle componenti diverse; registra la derivazione.

Nel 2026 l'industria in genere usa la tabella industria edile Assimpredil ANCE 2026 e CIGO e CIGS del D.Lgs. 148/2015 artt. 13 e 23.

L'artigianato usa la stessa tabella e le esenzioni della L. 388/2000 art. 120 e L. 266/2005 art. 1 c. 361, ma resta `derived`: CUAF artigianato, maternità e malattia di imprese artigiane non edili non hanno fonte primaria dell'anno.

L'industria edile è verificata sulla tabella Assimpredil ANCE.

Per il terziario, il bundle cita l'allegato della circ. INPS 117/2022; FIS e CIGS seguono il D.Lgs. 148/2015 artt. 29 e 23.

`scripts/provenance/check.py --schema` respinge un insieme verificato con regole pagabili `assumed` o `missing` nel proprio file o senza i campi richiesti. Non esiste baseline per questi errori.

## Cosa registra una revisione { #what-a-review-records }

`verified` significa controllato dal processo del progetto, non necessariamente da una persona. Leggi [cosa è verificato](../trust/what-is-verified.md#completeness-and-readiness). Il registro indica `reviewer_kind` e responsabile. Se chi estrae controlla anche il valore, può mantenere lo stesso errore interpretativo; solo un risultato non prodotto dal motore, come un caso `verified` nella [matrice di validazione](../trust/validation-matrix.md), rompe tale dipendenza.

Per ogni revisione di un CCNL verificato registra `sources`, `checked` e `independence`.

`same_process` vale solo se una voce successiva, `separate_model` o `human`, datata non prima della prima, la cita in `rechecks` e ricontrolla in `checked` tutti i suoi valori. Conserva entrambe le voci. Le voci più vecchie precedono questi campi e non li riportano: leggi invece `scope` e `findings`.

## Prove per la promozione { #evidence-for-promotion }

La promozione richiede una revisione registrata da persona o modello AI; nessuno script promuove automaticamente.

| Dichiarazione | Campi richiesti |
|---|---|
| Regola `verified` | Citazione, `extraction.verified_by`, `extraction.verified_at`, posizione esatta (`location.page` o `location.section`), `location.source_document.sha256` del file letto; nel CCNL anche `extraction.review_id` che cita `verification.reviews` |
| Stato CCNL `ai_verified` | Voce in `verification.reviews`, nessuna regola pagabile `assumed` o `missing` nel file, `verification.owner` e `verification.review_due` dopo l'ultima revisione |
| Stato CCNL `human_verified` | Prove di `ai_verified` e voce di una persona con `independence` `human` che ricontrolla tutte le altre |
