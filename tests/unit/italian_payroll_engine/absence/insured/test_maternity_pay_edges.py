"""Direct maternity pay across dated targets and uncovered days."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.inputs import MaternityVariablePay
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.maternity.models import (
    MaternityRateChange,
    MaternityRules,
)
from italian_payroll_engine.absence.insured.rules import MonthPay, maternity_pay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota

_FIRST = date(2026, 6, 1)
_LAST = date(2026, 6, 2)
_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_PAY = MonthPay(
    MonthlyPayChain(Decimal(3000), Decimal(0), ()),
    DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
    0,
    Decimal(0),
)


@pytest.mark.parametrize(
    ("first", "initial_rate", "top_up", "ratei", "indemnity"),
    [
        (_FIRST, Decimal("0.80"), Decimal(56), Decimal(0), Decimal(160)),
        (_FIRST, None, Decimal(0), Decimal(0), Decimal(160)),
        (date(2026, 6, 3), None, Decimal(0), Decimal(0), Decimal(0)),
    ],
    ids=["last-day-increase", "no-general-target", "empty-span"],
)
def test_only_covered_maternity_days_use_the_dated_and_variable_target(
    first: date,
    initial_rate: Decimal | None,
    top_up: Decimal,
    ratei: Decimal,
    indemnity: Decimal,
) -> None:
    """Two €100 days plus €40 variable pay; 80% then 100%, less €80 each.

    This pays €16 + €40. A duration and a dated rate are insufficient without
    an initial target; an empty span also cannot withhold any ratei.
    """
    rules = MaternityRules(
        integration_rate=initial_rate,
        integration_days=2,
        integration_rate_changes=(
            MaternityRateChange(valid_from=_LAST, rate=Decimal(1), provenance=_SOURCE),
        ),
        included_variable_kinds=frozenset({"work_performed"}),
        provenance=_SOURCE,
    )
    paid = maternity_pay(
        first,
        _LAST,
        _FIRST,
        _PAY,
        load_insured_absence_rates().maternity,
        rules,
        Decimal(100),
        variable_pay=(MaternityVariablePay("work_performed", Decimal(600)),),
        withheld=Decimal("0.1") if initial_rate is None else Decimal(0),
    )

    assert (paid.integration, paid.insurer_ratei, paid.indemnity) == (
        top_up,
        ratei,
        indemnity,
    )
