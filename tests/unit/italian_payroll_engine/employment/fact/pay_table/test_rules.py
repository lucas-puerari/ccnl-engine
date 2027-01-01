"""The general pay table of a CCNL that has others for some sub-sectors."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.pay_table.rules import pay_table_issue

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_START = date(2026, 1, 1)


def _series(value: str, start: date = _START) -> TimeSeries:
    period = ValidityPeriod(valid_from=start, valid_until=None, value=Decimal(value))
    return TimeSeries(periods=(period,))


def _ctx(
    subsector: str | None = None,
    *,
    general: TimeSeries | None = None,
    defaulted_subsector: bool = False,
    **tables: TimeSeries,
) -> RunContext:
    level = SimpleNamespace(
        base_salary=general or _series("1700"), base_salary_by_subsector=tables
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            defaulted_subsector=defaulted_subsector,
            request=SimpleNamespace(employer=SimpleNamespace(subsector=subsector)),
            contract=SimpleNamespace(
                level=level, tctx=SimpleNamespace(competence=date(2026, 9, 1))
            ),
        ),
    )


def test_the_notice_names_the_sub_sectors_of_another_amount() -> None:
    """Sorted, without the table of the same amount, and not blocking."""
    issue = pay_table_issue(
        _ctx(travel=_series("1650"), same=_series("1700"), small=_series("1690"))
    )

    assert issue is not None
    assert issue.code == "pay_table_subsector_default"
    assert issue.capability == "base_salary"
    assert issue.message == (
        "the CCNL has another pay table for some sub-sectors (small, travel) "
        "and the employer states none: the level is paid the general table; an "
        "employer of one of them has to state it in EmployerProfile.subsector"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "subsector"
    assert not issue.blocks


def test_inferred_material_warns_about_the_craft_table() -> None:
    """An inferred material still requires an explicit PMI declaration."""
    issue = pay_table_issue(
        _ctx("lapidei", defaulted_subsector=True, lapidei_pmi=_series("1711"))
    )
    assert issue is not None
    assert not issue.blocks
    assert "craft table for its material" in issue.message
    assert "legno_pmi or lapidei_pmi" in issue.message


def test_inferred_material_names_each_sub_sector_in_order() -> None:
    """Lapidei at 1711 and legno at 1690, both against the general 1700.

    Both sub-sectors differ from the general table, so both are named, in
    alphabetical order, in the craft-table notice.
    """
    issue = pay_table_issue(
        _ctx(
            "lapidei",
            defaulted_subsector=True,
            lapidei_pmi=_series("1711"),
            legno_pmi=_series("1690"),
        )
    )

    assert issue is not None
    assert issue.message == (
        "the CCNL has another pay table for some sub-sectors "
        "(lapidei_pmi, legno_pmi) and the employer states none: the level is "
        "paid the craft table for its material; a small or medium firm must "
        "state legno_pmi or lapidei_pmi in EmployerProfile.subsector"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx("travel", travel=_series("1650")),
        _ctx("other", travel=_series("1650")),
        _ctx(),
        _ctx(travel=_series("1700")),
        _ctx(travel=_series("1650", date(2026, 10, 1))),
        _ctx(general=_series("1700", date(2026, 10, 1)), travel=_series("1650")),
    ],
    ids=["stated", "another", "no-table", "same-pay", "later", "no-general"],
)
def test_no_notice(ctx: RunContext) -> None:
    """The sub-sector is stated, or no table gives another amount that day."""
    assert pay_table_issue(ctx) is None
