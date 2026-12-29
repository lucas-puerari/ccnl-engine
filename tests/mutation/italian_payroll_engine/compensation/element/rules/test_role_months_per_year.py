"""The payments a year of an allowance for a worker holding a role.

Alimentaristi cooperative, protocollo V.P. art. 5 (TU 2019-2023, PDF p. 63,
sha256 a38eb5c832d99cddb4c6fe1b31c24b72291c8362b8633aa3c523c6a189fc043a):
"La 14ma mensilità del viaggiatore o piazzista sarà computata sul minimo
tabellare, l'indennità di contingenza e sugli aumenti biennali di
anzianità": the IAR of a V.P. is paid 13 times, out of the fourteenth.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.rules import allowance_in_month
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.integration.italian_payroll_engine.default.builders import _january
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.unit.italian_payroll_engine.builders import _series

_DAY = date(2026, 6, 1)
_VP = frozenset({"viaggiatore_piazzista"})


def _iar() -> Allowance:
    level = load_ccnl("alimentaristi-cooperative-e016").level_by_code("2")
    return next(a for a in level.fixed_allowances if a.code == "IAR")


def test_the_iar_of_a_vp_is_paid_thirteen_times() -> None:
    """A V.P. takes 13 payments; any other worker the 14 of the CCNL."""
    iar = _iar()
    assert iar.months_per_year == 14
    assert allowance_in_month(iar, _DAY, _VP).months_per_year == 13
    assert allowance_in_month(iar, _DAY, frozenset({"quadro"})) is iar
    assert allowance_in_month(iar, _DAY) is iar


def test_the_fewest_payments_of_the_roles_held_apply() -> None:
    """Two roles with their own payments: the smaller number."""
    allowance = Allowance(
        code="X",
        description="X",
        monthly=TimeSeries.model_validate(_series("10.00")),
        role_months_per_year={"a": 13, "b": 12},
    )
    held = allowance_in_month(allowance, _DAY, frozenset({"a", "b"}))
    assert held.months_per_year == 12


@pytest.mark.census("alimentaristi-cooperative-e016")
def test_the_fourteenth_run_of_a_vp_leaves_the_iar_out() -> None:
    """The June fourteenth of a V.P. pays the IAR item of no other worker."""
    base = _january()

    def items(roles: frozenset[str]) -> list[str]:
        employment = replace(
            base.employment,
            ccnl_id="alimentaristi-cooperative-e016",
            level_code="2",
            category=None,
            roles=roles,
            employment_period=EmploymentPeriod(date(2024, 1, 1)),
            seniority=new_hire(),
        )
        result = PayrollEngine().calculate_period(
            replace(
                base,
                employment=employment,
                run=PayrollRun.fourteenth(2026, 6),
                payment_date=date(2026, 6, 28),
            )
        )
        return [str(i.amount) for i in result.pay_items if i.kind.endswith("earning")]

    other, vp = items(frozenset()), items(_VP)
    assert len(other) == len(vp) + 1
    assert set(vp) < set(other)
