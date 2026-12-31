"""Role supplements on the pay elements of the month, hourly ones included."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.element.supplement.rules import (
    _hours,
    apprentice_supplements,
    monthly_equivalent,
    percentage_supplement,
    role_supplements,
)
from italian_payroll_engine.compensation.models import Allowance
from tests.unit.italian_payroll_engine.builders import _series

_DAY = date(2026, 6, 1)


def _ts(value: str) -> TimeSeries:
    return TimeSeries.model_validate(_series(value))


def _allowance(code: str, monthly: str = "0", **extra: Any) -> Allowance:  # noqa: ANN401
    return Allowance(code=code, description=code, monthly=_ts(monthly), **extra)


def _hourly(code: str, rate: str) -> Allowance:
    return _allowance(code, hourly=_ts(rate))


def _caposquadra(**extra: Any) -> Allowance:  # noqa: ANN401
    return _allowance(
        "CAPOSQUADRA",
        role="caposquadra",
        percentage_rate=Decimal("0.10"),
        percentage_base_allowances=("CONTINGENZA", "its"),
        **extra,
    )


def _ccnl(levels: tuple[Any, ...] = (), divisor: str | None = "173") -> Any:  # noqa: ANN401
    parameters = (
        SimpleNamespace()
        if divisor is None
        else SimpleNamespace(hourly_divisor=_ts(divisor))
    )
    return SimpleNamespace(parameters=parameters, levels=levels)


def _level(code: str, base: str, *allowances: Allowance) -> Any:  # noqa: ANN401
    return SimpleNamespace(
        code=code, base_salary=_ts(base), fixed_allowances=allowances
    )


def test_an_hourly_element_counts_its_rate_on_the_monthly_hours() -> None:
    """ITS 1.16 an hour on 173 hours is 200.68 a month; a monthly one stays."""
    assert monthly_equivalent(_hourly("its", "1.16"), _DAY, Decimal(173)) == Decimal(
        "200.68"
    )
    assert monthly_equivalent(
        _allowance("CONTINGENZA", "512.87"), _DAY, Decimal(173)
    ) == Decimal("512.87")


def test_the_supplement_is_the_rate_on_base_and_named_elements() -> None:
    """10% of 1117.36 + 512.87 + 1.16 x 173, rounded to the cent."""
    elements = (
        (_allowance("CONTINGENZA", "512.87"), Decimal("512.87")),
        (_hourly("its", "1.16"), Decimal(0)),
        (_allowance("EDR", "10.33", percentage_rate=None), Decimal("10.33")),
    )
    own, supplement = percentage_supplement(
        _caposquadra(percentage_include_individual=False),
        Decimal("1117.36"),
        Decimal("40.00"),
        elements,
        (_DAY, Decimal(173)),
    )
    assert own == Decimal("1830.91")
    assert supplement == Decimal("183.09")


@pytest.mark.parametrize(
    ("include_individual", "include_seniority", "expected"),
    [(True, False, "1150.00"), (False, False, "1000.00"), (False, True, "1040.00")],
)
def test_individual_elements_and_seniority_follow_their_flags(
    include_individual: bool, include_seniority: bool, expected: str
) -> None:
    """Individual elements count by default, seniority only when asked."""
    individual = _allowance("SUPERMINIMO", "150", individual=True)
    own, _ = percentage_supplement(
        _caposquadra(
            percentage_include_individual=include_individual,
            percentage_include_seniority=include_seniority,
        ),
        Decimal(1000),
        Decimal(40),
        ((individual, Decimal(150)),),
        (_DAY, Decimal(0)),
    )
    assert own == Decimal(expected)


def test_a_supplement_leaves_a_part_of_the_base_out() -> None:
    """10% of 1,000 + 40 less 240 is 80.00, and the base is still 1,040."""
    own, supplement = percentage_supplement(
        _caposquadra(
            percentage_include_seniority=True, percentage_leaves_out=Decimal(240)
        ),
        Decimal(1000),
        Decimal(40),
        (),
        (_DAY, Decimal(0)),
    )
    assert (own, supplement) == (Decimal(1040), Decimal("80.00"))


def test_role_supplements_price_each_percentage_allowance_in_place() -> None:
    """The supplement replaces the zero amount at its own position."""
    contingenza = _allowance("CONTINGENZA", "512.87")
    its = _hourly("its", "1.16")
    allowances = (
        (contingenza, Decimal("512.87")),
        (_caposquadra(), Decimal(0)),
        (its, Decimal(0)),
    )
    priced = role_supplements(_ccnl(), allowances, Decimal("1117.36"), Decimal(0), _DAY)
    assert [(a.code, v) for a, v in priced] == [
        ("CONTINGENZA", Decimal("512.87")),
        ("CAPOSQUADRA", Decimal("183.09")),
        ("its", Decimal(0)),
    ]


def test_without_an_hourly_element_the_divisor_is_not_read() -> None:
    """A CCNL with no element paid by the hour needs no hourly divisor."""
    allowances = (
        (_allowance("CONTINGENZA", "500"), Decimal(500)),
        (_caposquadra(), Decimal(0)),
    )
    priced = role_supplements(
        _ccnl(divisor=None), allowances, Decimal(1000), Decimal(0), _DAY
    )
    assert priced[1][1] == Decimal("150.00")


@pytest.mark.parametrize(
    ("code", "expected"), [("its", "173"), ("unrelated", "0")]
)
def test_only_a_counted_hourly_element_selects_monthly_hours(
    code: str, expected: str
) -> None:
    """An unrelated hourly rate does not select even one hour of floor pay."""
    elements = ((_hourly(code, "1.20"), Decimal(0)),)

    assert _hours(_ccnl(), _caposquadra(), elements, _DAY) == Decimal(expected)


def test_allowances_without_a_rate_are_left_as_they_are() -> None:
    """Only a percentage allowance is priced."""
    allowances = ((_allowance("EDR", "10.33"), Decimal("10.33")),)
    assert role_supplements(_ccnl(), allowances, Decimal(1000), Decimal(0), _DAY) == (
        allowances
    )


def test_a_shortfall_from_the_floor_level_is_a_separate_integration() -> None:
    """Level 1 under level 2 with its ITS: the gap is paid apart, 10% intact."""
    own_its = _hourly("its", "1.00")
    floor = _level(
        "2",
        "1300.00",
        _allowance("CONTINGENZA", "516.43"),
        _hourly("its", "1.20"),
        _allowance("OTHER", "99"),
    )
    allowances = (
        (_allowance("CONTINGENZA", "512.87"), Decimal("512.87")),
        (_caposquadra(floor_level="2"), Decimal(0)),
        (own_its, Decimal(0)),
    )
    priced = role_supplements(
        _ccnl(levels=(_level("1", "1117.36"), floor)),
        allowances,
        Decimal("1117.36"),
        Decimal(0),
        _DAY,
    )
    integration, shortfall = priced[-1]
    # Own 1117.36 + 512.87 + 173.00 = 1803.23; floor 1300 + 516.43 + 207.60.
    assert shortfall == Decimal("220.80")
    assert priced[1][1] == Decimal("180.32")
    assert integration.code == "CAPOSQUADRA_QUALIFIED_INTEGRATION"
    assert integration.description == (
        "Qualified-worker ordinary remuneration integration"
    )
    assert integration.percentage_rate is None
    assert integration.percentage_base_allowances == ()
    assert integration.floor_level is None
    assert integration.role == "caposquadra"


def test_no_integration_when_the_own_elements_reach_the_floor() -> None:
    """A worker at or above the floor level gets the 10% only."""
    floor = _level("2", "1000.00", _allowance("CONTINGENZA", "500"))
    allowances = (
        (_allowance("CONTINGENZA", "500"), Decimal(500)),
        (_caposquadra(floor_level="2"), Decimal(0)),
    )
    priced = role_supplements(
        _ccnl(levels=(floor,)), allowances, Decimal(1000), Decimal(0), _DAY
    )
    assert len(priced) == 2


def test_an_individual_element_paid_by_the_hour_counts_on_the_monthly_hours() -> None:
    """A stated hourly utile di cottimo of 0.50 counts 86.50 a month (x 173)."""
    cottimo = _allowance("COTTIMO", individual=True, hourly=_ts("0.50"))
    allowances = ((_caposquadra(), Decimal(0)), (cottimo, Decimal(0)))
    priced = role_supplements(_ccnl(), allowances, Decimal(1000), Decimal(0), _DAY)
    assert priced[0][1] == Decimal("108.65")


def _cash(*, reduced: bool = True, **extra: Any) -> Allowance:  # noqa: ANN401
    return _allowance(
        "CASH",
        role="cassiere",
        percentage_rate=Decimal("0.05"),
        percentage_base_allowances=("EPA", "its"),
        apprenticeship_pct_relevant=reduced,
        **extra,
    )


def _shared(*items: tuple[Allowance, str]) -> list[Decimal]:
    priced = apprentice_supplements(
        _ccnl(),
        tuple((a, Decimal(v)) for a, v in items),
        Decimal(750),
        Decimal(20),
        _DAY,
    )
    assert [a for a, _ in priced] == [a for a, _ in items]
    return [v for _, v in priced]


def test_an_apprentice_supplement_counts_a_whole_element_whole() -> None:
    """750 at the percentage and 30 whole: 780 x 5% = 39.00, not 38.62."""
    epa = _allowance("EPA", apprenticeship_pct_relevant=False)

    assert _shared((_cash(), "38.62"), (epa, "30")) == [Decimal("39.00"), Decimal(30)]


def test_an_apprentice_supplement_counts_the_seniority_of_the_clause() -> None:
    """(750 + 20 + 30) x 5% = 40.00."""
    epa = _allowance("EPA", apprenticeship_pct_relevant=False)
    cash = _cash(percentage_include_seniority=True)

    assert _shared((epa, "30"), (cash, "1")) == [Decimal(30), Decimal("40.00")]


def test_an_apprentice_supplement_counts_a_whole_hourly_element() -> None:
    """Its rate on the 173 hours: (750 + 0.10 x 173) x 5% = 38.37 (38.365)."""
    its = _allowance("its", hourly=_ts("0.10"), apprenticeship_pct_relevant=False)

    assert _shared((_cash(), "1"), (its, "0")) == [Decimal("38.37"), Decimal(0)]


@pytest.mark.parametrize(
    ("cash", "other"),
    [
        (_cash(reduced=False), _allowance("EPA", apprenticeship_pct_relevant=False)),
        (_cash(), _allowance("EPA")),
        (_cash(), _allowance("OTHER", apprenticeship_pct_relevant=False)),
    ],
    ids=["paid-whole", "element-reduced", "element-not-named"],
)
def test_an_apprentice_supplement_is_left_as_it_is(
    cash: Allowance, other: Allowance
) -> None:
    """Only a reduced supplement naming a whole element is priced again."""
    assert _shared((cash, "1.23"), (other, "30")) == [Decimal("1.23"), Decimal(30)]
