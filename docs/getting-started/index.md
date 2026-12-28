# Get started

There are two ways to use ccnl-engine. Both run in the [demo](../../demo/) without
writing code, and in Python with the package.

| | You need | You get |
|---|---|---|
| [Check a payslip](#check-a-payslip) | The month, the CCNL, the level and the totals printed on the payslip | The differences from the totals the engine calculates |
| [Simulate a year of pay](#simulate-a-year-of-pay) | The CCNL, the level and the type of contract | Gross, net and employer cost of every payslip of the year |

## Install

Python 3.12 or later:

```bash
pip install ccnl-engine
```

Pin the version for reproducible results: a ruleset update changes amounts.

## Check a payslip

```python
--8<-- "docs/examples/check_payslip/example.py"
```

A difference is not yet an error of the payslip. `result.blockers` lists the
facts the engine does not know, such as the municipality and the months before:
state them, then compare again.

More: [compare a case](../examples.md#compare-an-example-payslip), the
[balances of the months before](../engine/opening-state.md).

## Simulate a year of pay

```python
--8<-- "docs/examples/simulate_year/example.py"
```

The year is not payable until the facts listed in `blockers` are stated.

More: [find a CCNL and its levels](../examples.md#find-a-ccnl-and-its-levels),
[the full year](../engine/index.md#full-year-calculate_competence_year).

## Read the result

- [Reading a result](../trust/reading-a-result.md): why a fact left unstated may
  block payment, and how a calculated amount differs from a payable one.
- [What is verified](../trust/what-is-verified.md): the evidence behind the rules.
- [Contract coverage](../contracts/index.md) and the
  [capability matrix](../contracts/capability-matrix.md).
- [Integrate the engine](../engine/integration.md) in a payroll of your own.
