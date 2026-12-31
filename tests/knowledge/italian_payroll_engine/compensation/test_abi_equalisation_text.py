"""Art. 31 declaration, signed coordinated PDF p. 65, national guarantee."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def _guarantee(premium: bool, roles: frozenset[str] = frozenset()) -> Decimal:
    """Return the monthly national guarantee on the supplied payroll facts.

    Returns:
        The amount of the guarantee, or zero when it is not due.
    """
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employer=EmployerProfile(headcount=Headcount(20), second_level_premium=premium),
        roles=roles,
    )
    return sum(
        (item.amount for item in result.pay_items if "ABI_GUARANTEE" in item.item_id),
        Decimal(0),
    )


def test_annual_guarantee_without_collective_pay() -> None:
    """The signed EUR 258 per year divided over 12 payments is EUR 21.50.

    False certifies both no second-level agreement and no other collective pay.
    """
    assert _guarantee(False) == Decimal("21.50")
    assert _guarantee(True) == Decimal(0)


def test_negative_appraisal_withholds_the_guarantee() -> None:
    """Article 84(5): EUR 258 / 12 falls from EUR 21.50 to zero."""
    assert _guarantee(False, frozenset({"negative_performance_appraisal"})) == 0


def test_half_time_guarantee_and_tfr_categories() -> None:
    """Art. 38(12), p. 97: half of EUR 21.50 is EUR 10.75.

    Art. 90, pp. 219-220: the professional-area TFR list is closed;
    continuous QD pay enters its broader TFR base.
    """
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employer=EmployerProfile(headcount=Headcount(20), second_level_premium=False),
        weekly_hours=WeeklyHours(Decimal("18.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
    )
    assert sum(
        (item.amount for item in result.pay_items if "ABI_GUARANTEE" in item.item_id),
        Decimal(0),
    ) == Decimal("10.75")
    ccnl = load_ccnl("bancari-abi")
    for level in ccnl.levels:
        guarantee = next(a for a in level.fixed_allowances if a.code == "ABI_GUARANTEE")
        assert guarantee.tfr_relevant == level.code.startswith("QD")


@pytest.mark.parametrize(
    ("level", "category", "increase"),
    [("3A1", WorkerCategory.IMPIEGATO, "0"), ("QD3", WorkerCategory.QUADRO, "21.50")],
)
def test_only_quadri_include_the_guarantee_in_tfr(
    level: str, category: WorkerCategory, increase: str
) -> None:
    """The art. 90 base changes by the recurring allowance only for quadri."""
    bases = []
    for premium in (True, False):
        result = commercio_run(
            ccnl_id="bancari-abi",
            level_code=level,
            category=category,
            employer=EmployerProfile(
                headcount=Headcount(20), second_level_premium=premium
            ),
        )
        base = next(d for d in result.decisions if d.capability == "tfr").inputs["base"]
        assert isinstance(base, Decimal)
        bases.append(base)
    assert bases[1] - bases[0] == Decimal(increase)
