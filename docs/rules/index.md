# Regole e base dati { #rules-and-the-knowledge-base }

Leggi qui per capire da dove arrivano le regole JSON del motore e come verificarne l'identità. La [documentazione del bundle](../api/knowledge.md#layout) descrive risorse, manifest e loader.

I file JSON sono distribuiti con il motore, ma hanno una versione distinta dal codice. `italian_payroll_engine.bundle_version` unisce la serie di rilascio al digest del manifest. Nel manifest ogni risorsa ha un hash del contenuto. La risorsa registra `ruleset.source_hash`, calcolato sul contenuto senza il campo hash; il loader lo controlla prima dell'uso.

```python
from italian_payroll_engine import PayrollEngine

ruleset = PayrollEngine.bundled().inspect_ruleset("metalmeccanico-federmeccanica")
print(ruleset.id, ruleset.identity.version, ruleset.readiness)
```

Nell'esempio, `PayrollEngine.bundled()` usa le regole distribuite nel pacchetto. `inspect_ruleset("metalmeccanico-federmeccanica")` permette di leggere l'insieme di regole del contratto. La stampa mostra `ruleset.id`, `ruleset.identity.version` e `ruleset.readiness`: identità, versione e stato di verifica. Non confondere la versione dell'insieme di regole con quella del codice. Il manifest identifica il contenuto del bundle; la serie di rilascio, insieme al suo digest, forma `italian_payroll_engine.bundle_version`. Per ogni risorsa, l'hash nel manifest permette al loader di controllare il contenuto prima di usarlo. Nel calcolo di `ruleset.source_hash` il campo che contiene l'hash stesso viene escluso. I file e il motore arrivano nello stesso pacchetto, ma la loro versione resta separata. Il bundle è quindi la fonte dei dati letti dal motore, mentre il codice del motore ha una versione propria. Il loader controlla l'hash prima di usare la risorsa, non dopo il calcolo. L'identità stampata nell'esempio riguarda il contratto richiesto, non tutte le risorse del pacchetto.

Per le fonti delle regole leggi [Provenienza](../trust/provenance.md). Per distinguere la completezza dallo stato di verifica leggi [Cosa è verificato](../trust/what-is-verified.md#completeness-and-readiness).
