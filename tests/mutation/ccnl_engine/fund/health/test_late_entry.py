"""The year of a fund owed whole to who comes after the month charged, or leaves."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.period.inputs import EmploymentPeriod
from ccnl_engine.fund.health.coverage.rules import excluded
from ccnl_engine.fund.health.models import ContractualFund
from ccnl_engine.fund.health.yearly.rules import yearly_share
from ccnl_engine.inputs import Permanent


def _fund(**update: object) -> ContractualFund:
    (fund,) = (
        f
        for f in load_ccnl("informatica-pmi-unimatica").parameters.health_funds
        if f.code == "flexible_benefits"
    )
    return ContractualFund.model_validate(fund.model_dump() | update)


def _charged(month: int) -> TimeSeries:
    period = ValidityPeriod(
        valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(month)
    )
    return TimeSeries(periods=(period,))


def _share(
    fund: ContractualFund,
    period: EmploymentPeriod | None,
    day: date,
    paid: frozenset[str] | None = None,
) -> Decimal:
    ctx = SimpleNamespace(
        request=SimpleNamespace(employment_period=period, funds_paid_this_year=paid),
        contract=SimpleNamespace(tctx=SimpleNamespace(competence=day)),
    )
    share = yearly_share(fund, ctx)  # type: ignore[arg-type]
    assert share is not None
    return share


@pytest.mark.parametrize(
    ("hired", "probation", "months"),
    [
        (date(2025, 6, 1), None, [2]),
        (date(2026, 1, 12), None, [2]),
        (date(2026, 2, 28), None, [2]),
        (date(2026, 3, 1), None, [2, 3]),
        (date(2026, 12, 31), None, [2, 12]),
        (date(2025, 12, 1), date(2026, 2, 27), [2]),
        (date(2025, 12, 1), date(2026, 2, 28), [2, 3]),
        (date(2025, 6, 1), date(2025, 9, 30), [2]),
    ],
)
def test_the_months_charged(
    hired: date, probation: date | None, months: list[int]
) -> None:
    """February for all, and the month of who comes later (who is covered then)."""
    period = EmploymentPeriod(hired, probation_until=probation)
    fund = _fund()
    shares = [_share(fund, period, date(2026, m, 1)) for m in range(1, 13)]
    assert [m for m, share in enumerate(shares, 1) if share] == months
    assert set(shares) == {Decimal(0), Decimal(1)}


@pytest.mark.parametrize(
    ("update", "months"),
    [
        ({"late_entry_whole": False, "leaver_whole": False}, [2]),
        ({"excludes_probation": False}, [2, 4]),
        ({"charged_in_month": _charged(0)}, []),
        ({"charged_in_month": _charged(1)}, [1, 7]),
    ],
    ids=["without-the-rule", "probation-counts", "no-month", "january"],
)
def test_what_the_rule_reads(update: dict[str, object], months: list[int]) -> None:
    """Hired on 14 April, the probation to 30 June."""
    period = EmploymentPeriod(date(2026, 4, 14), probation_until=date(2026, 6, 30))
    fund = _fund(**update)
    assert [m for m in range(1, 13) if _share(fund, period, date(2026, m, 1))] == months


@pytest.mark.parametrize(
    ("paid", "share"),
    [(None, 1), (frozenset({"QUAS"}), 1), (frozenset({"flexible_benefits"}), 0)],
    ids=["unstated", "another-fund", "paid"],
)
def test_a_worker_hired_again_in_the_year(
    paid: frozenset[str] | None, share: int
) -> None:
    """Once a year for who the same firm hires again (art. 10 bis)."""
    period = EmploymentPeriod(date(2026, 9, 7))
    assert _share(_fund(), period, date(2026, 9, 1), paid) == share


@pytest.mark.parametrize(
    ("late", "paid", "share"),
    [
        (True, None, 1),
        (True, frozenset({"quas"}), 1),
        (True, frozenset({"flexible_benefits"}), 0),
        (False, frozenset({"flexible_benefits"}), 1),
    ],
    ids=["unstated", "another-fund", "paid", "without-the-rule"],
)
@pytest.mark.parametrize(
    "period", [None, EmploymentPeriod(date(2025, 6, 1))], ids=["no-period", "period"]
)
def test_the_month_charged_when_already_paid(
    period: EmploymentPeriod | None,
    late: bool,
    paid: frozenset[str] | None,
    share: int,
) -> None:
    """February owes nothing for the fund named, with the rule alone."""
    fund = _fund(late_entry_whole=late, leaver_whole=late)
    assert _share(fund, period, date(2026, 2, 1), paid) == share


@pytest.mark.parametrize(
    ("ended", "probation", "update", "months"),
    [
        (date(2026, 3, 31), None, {}, [3]),
        (date(2026, 5, 31), None, {}, [5]),
        (date(2026, 6, 1), None, {}, [6]),
        (date(2026, 7, 1), None, {}, [6]),
        (date(2027, 3, 31), None, {}, [6]),
        (date(2026, 3, 31), None, {"leaver_whole": False}, [6]),
        (date(2026, 3, 31), date(2026, 3, 30), {}, [3]),
        (date(2026, 3, 31), date(2026, 3, 31), {}, [6]),
        (date(2026, 3, 31), date(2026, 3, 31), {"excludes_probation": False}, [3]),
        (date(2026, 3, 31), None, {"charged_in_month": _charged(0)}, []),
    ],
)
def test_the_month_of_the_end_before_the_charge(
    ended: date, probation: date | None, update: dict[str, object], months: list[int]
) -> None:
    """Charged in June: who leaves before it, past the probation, has it then.

    The share alone: no run comes after the end of the employment.
    """
    period = EmploymentPeriod(date(2025, 6, 1), ended, probation_until=probation)
    fund = _fund(**{"charged_in_month": _charged(6)} | update)
    shares = {m: _share(fund, period, date(2026, m, 1)) for m in range(1, 13)}
    last = ended.month if ended.year == 2026 and months == [ended.month] else 12
    assert [m for m, share in shares.items() if share and m <= last] == months


def test_who_leaves_has_it_once_a_year() -> None:
    """Nothing at the end when the year was paid by the same firm."""
    period = EmploymentPeriod(date(2026, 1, 7), date(2026, 1, 30))
    day, paid = date(2026, 1, 1), frozenset({"flexible_benefits"})
    assert _share(_fund(), period, day, paid) == 0
    assert _share(_fund(), period, day) == 1


def test_nothing_at_the_end_before_the_first_year_of_the_series() -> None:
    """The fund starts in 2026: an end in January 2025 owes nothing."""
    period = EmploymentPeriod(date(2020, 1, 1), date(2025, 1, 20))
    assert _share(_fund(charged_in_month=_charged(2)), period, date(2025, 1, 1)) == 0


def test_nothing_before_the_first_year_of_the_series() -> None:
    """The fund starts in 2026: a hiring of 2025 owes nothing that year."""
    fund = _fund(charged_in_month=_charged(2))
    period = EmploymentPeriod(date(2025, 4, 14))
    assert _share(fund, period, date(2025, 4, 14)) == 0


@pytest.mark.parametrize(
    ("late", "probation", "first"),
    [
        (True, date(2026, 5, 12), 5),
        (True, date(2026, 5, 30), 5),
        (True, date(2026, 5, 31), 6),
        (False, date(2026, 5, 12), 6),
        (False, date(2026, 5, 31), 6),
        (False, date(2026, 4, 30), 5),
    ],
)
def test_the_month_the_probation_ends_in(
    late: bool, probation: date, first: int
) -> None:
    """Covered whole with the rule, from the month after it without."""
    fund = _fund(late_entry_whole=late, leaver_whole=late)
    request = SimpleNamespace(
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(
            date(2026, 1, 12), probation_until=probation
        ),
        fund_opt_ins=None,
        work_province=None,
        employer=EmployerProfile(headcount=Headcount(20)),
        weekly_hours=None,
    )
    covered = [
        m
        for m in range(1, 13)
        if not excluded(fund, request, date(2026, m, 1))  # type: ignore[arg-type]
    ]
    assert covered == list(range(first, 13))


def test_the_end_needs_the_late_entry() -> None:
    """Who leaves first and who comes later have the year by the same words."""
    with pytest.raises(
        ValueError, match=r"flexible_benefits: leaver_whole needs late_entry_whole\b"
    ):
        _fund(late_entry_whole=False)


def test_the_rule_needs_the_month() -> None:
    """A fund charged every month has no late entry."""
    with pytest.raises(
        ValueError,
        match=r"flexible_benefits: late_entry_whole needs charged_in_month\b",
    ):
        _fund(charged_in_month=None)
