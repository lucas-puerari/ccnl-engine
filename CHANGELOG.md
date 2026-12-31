# Changelog

See [GitHub releases](https://github.com/lucas-puerari/italian-payroll-engine/releases) for published release notes.

## Unreleased

- Removed migrations for saved payroll states older than schema 30, the schema
  written by `v0.1.0`. States from `v0.1.0` onward remain readable, and the writer
  still uses schema 33. For older states, recalculate or import opening balances.
