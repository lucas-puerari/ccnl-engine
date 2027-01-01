"""The additional 1% IVS over a year: monthly charge and conguaglio.

D.L. 384/1992 art. 3-ter, as INPS applies it:

- circ. 6/2026 par. 5: the band of 2026 is 56,224.00, "rapportato a dodici
  mesi" 4,685.00, and "deve essere osservato il criterio della
  mensilizzazione";
- circ. 7/2010 par. 3 and msg. 5327/2015 par. 2.1: each month the 1% is due
  on the pay of the month above 4,685.00, "senza tenere conto del
  superamento del tetto minimo su base annua";
- msg. 5327/2015 par. 2.3 and circ. 156/2025 par. 5: the conguaglio settles
  the 1% of the year at year end or "con la denuncia relativa al mese nel
  corso del quale è cessato il rapporto di lavoro", credit or debit.

Metalmeccanico C3 at an industrial employer of 50, every other fact explicit
(:mod:`tests.knowledge.italian_payroll_engine.period.builders`).  The C3
minimum from June 2026 is
2,211.43
(``tests.knowledge.italian_payroll_engine.period.oracles``).
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.additional_ivs.rules import (
    AdditionalIvsPosition,
)
from italian_payroll_engine.contribution.additional_ivs.services import (
    additional_ivs_position,
    additional_ivs_rules,
)
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.run.models import PayrollRun

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.rate.models import InpsRates
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.legal_scenario


@pytest.mark.parametrize(("month", "base"), [(6, 4800), (7, 0)])
def test_position_carries_only_the_current_competence_month(
    month: int, base: int
) -> None:
    """The June base stays in June; own €2 and earlier employer €3 carry to July."""
    history = InpsBaseYtd(
        2026,
        own=Decimal(9000),
        other_employers=Decimal(500),
        additional_ivs=Decimal(2),
        other_employers_additional_ivs=Decimal(3),
        month=6,
        month_base=Decimal(4800),
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            payment=SimpleNamespace(run_id=PayrollRun.regular(2026, month).identifier),
            opening=PeriodState(accrual=EmploymentAccrualState(inps_bases=(history,))),
            request=SimpleNamespace(employment_period=None),
        ),
    )
    assert additional_ivs_position(ctx) == AdditionalIvsPosition(
        Decimal(base), Decimal(5)
    )


def test_the_1pct_rule_is_listed_with_its_record() -> None:
    """A sector with the 1% names it; one without lists nothing."""
    record = object()
    rates = cast(
        "InpsRates",
        SimpleNamespace(employee_additional=SimpleNamespace(provenance=record)),
    )
    assert additional_ivs_rules("inps", rates) == (
        ("inps:inps.employee_additional", record),
    )
    assert additional_ivs_rules("inps", None) == ()
    no_rule = cast("InpsRates", SimpleNamespace(employee_additional=None))
    assert additional_ivs_rules("inps", no_rule) == ()
