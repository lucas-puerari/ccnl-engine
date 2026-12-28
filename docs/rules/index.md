# Rules and the knowledge base

The engine reads bundled JSON rules. The [data bundle](../api/knowledge.md#layout) documents the resource layout, manifest and loaders. The JSON files ship in the same package as the engine, but their version is separate from the code version.

`ccnl_engine.bundle_version` combines the release series with a digest of the manifest. Each resource has a content hash in the manifest. A resource records `ruleset.source_hash`, computed from its content excluding the hash field itself. The loader checks the hash before using the resource.

```python
from ccnl_engine import PayrollEngine

ruleset = PayrollEngine.bundled().inspect_ruleset("metalmeccanico-federmeccanica")
print(ruleset.id, ruleset.identity.version, ruleset.readiness)
```

See [Provenance](../trust/provenance.md) for rule sources and [What is verified](../trust/what-is-verified.md#completeness-and-readiness) for the distinction between completeness and readiness.
