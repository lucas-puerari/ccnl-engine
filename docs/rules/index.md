# Regole e base dati { #rules-and-the-knowledge-base }

Leggi qui per capire da dove arrivano le regole del motore e quale versione hai usato. Le regole sono in file JSON (dati in formato testo), distribuiti nello stesso pacchetto del motore. L'insieme di questi file si chiama **bundle**. La [documentazione del bundle](../api/knowledge.md#layout) ne descrive la struttura.

Codice e dati hanno versioni separate. La versione dei dati è `italian_payroll_engine.bundle_version`: unisce la serie di rilascio e il **digest** del manifest, cioè un'impronta calcolata dal suo contenuto. Il **manifest** è l'elenco dei file del bundle, con un'impronta (hash) per ciascuno. Prima di usare un file, il motore controlla che il contenuto corrisponda all'impronta. I file con un insieme di regole riportano la propria impronta anche in `ruleset.source_hash`, calcolata senza il campo stesso.

```python
from italian_payroll_engine import PayrollEngine

ruleset = PayrollEngine.bundled().inspect_ruleset("metalmeccanico-federmeccanica")
print(ruleset.id, ruleset.identity.version, ruleset.readiness)
```

L'esempio legge l'insieme di regole di un contratto, con le regole distribuite nel pacchetto. Stampa identificativo, versione e stato di verifica (`readiness`). La versione stampata è quella di questo contratto, non quella del bundle o del codice.

Per le fonti delle regole leggi [Provenienza](../trust/provenance.md). Per distinguere la completezza dallo stato di verifica leggi [Cosa è verificato](../trust/what-is-verified.md#completeness-and-readiness).
