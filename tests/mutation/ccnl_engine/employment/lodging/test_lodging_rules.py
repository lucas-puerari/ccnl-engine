"""The Portieri service lodging in a run (art. 119, art. 134 c. 3-4).

A2 in March 2026: Tabella A-bis prints the conventional TFR values 19.34
(alloggio), 1.72 (energia) and 1.72 (riscaldamento), 22.78 a month, which
enter the TFR base only.  The fringe benefit of art. 51 c. 4 lett. c TUIR
is 30% of rendita plus employer expenses less rent, over 12.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.employment.lodging.rules import _month_share
from ccnl_engine.inputs import (
    EmploymentPeriod,
    LodgingHeating,
    Permanent,
    SeniorityFact,
    SenioritySource,
    ServiceLodging,
)
from ccnl_engine.period.results import PeriodResult

_CCNL = "portieri-fabbricati-confedilizia"
_STATED = ServiceLodging(
    heating=LodgingHeating.CENTRAL,
    cadastral_income=Decimal(600),
    employer_expenses=Decimal(1200),
)


def _run(
    level: str = "A2",
    lodging: ServiceLodging | None = None,
    run: PayrollRun | None = None,
    hired: date = date(2026, 1, 1),
) -> PeriodResult:
    payroll = run or PayrollRun.regular(year=2026, month=3)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=payroll,
            payment_date=date(2026, payroll.month, 20),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                service_lodging=lodging,
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
        )
    )


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [item.amount for item in result.pay_items if item.kind == kind]


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    return Decimal(str(decision.inputs["base"]))


def _inps_base(result: PeriodResult) -> Decimal:
    (decision,) = [d for d in result.decisions if d.capability == "inps_employee"]
    return Decimal(str(decision.inputs["actual_base"]))


def _codes(result: PeriodResult) -> set[str]:
    return {issue.code for issue in result.issues}


@pytest.mark.parametrize(
    ("lodging", "added"),
    [
        (None, Decimal("22.78")),
        (_STATED, Decimal("22.78")),
        (ServiceLodging(heating=LodgingHeating.SUBSTITUTE), Decimal("21.06")),
        (ServiceLodging(heating=LodgingHeating.AUTONOMOUS), Decimal("21.06")),
    ],
)
def test_tfr_base_adds_the_conventional_values(
    lodging: ServiceLodging | None, added: Decimal
) -> None:
    """The heating value stays only with a central system (art. 134 c. 4)."""
    assert _tfr_base(_run("A2", lodging)) - _tfr_base(_run("A1")) == added


def test_lodging_values_are_not_paid() -> None:
    """No cash line, no INPS: the A2 gross equals the A1 gross."""
    a2, a1 = _run("A2", _STATED), _run("A1")
    assert _items(a2, "fixed_allowance_earning") == []
    assert _inps_base(a2) == _inps_base(a1) == Decimal("1240.42")


def test_tredicesima_does_not_pay_the_lodging() -> None:
    """The December extra month pays the salary alone, nothing in kind."""
    result = _run("A2", None, PayrollRun.thirteenth(year=2026, payment_month=12))
    assert _items(result, "fixed_allowance_earning") == []
    assert _tfr_base(result) == _tfr_base(
        _run("A1", None, PayrollRun.thirteenth(year=2026, payment_month=12))
    )


def test_stated_lodging_adds_its_fringe_benefit() -> None:
    """(600 + 1200) x 30% / 12 = 45.00, within the threshold: untaxed."""
    result = _run("A2", _STATED)
    assert _items(result, "fringe_benefit_item") == [Decimal("45.00")]
    assert "service_lodging_fringe_unstated" not in _codes(result)


def test_fringe_above_the_threshold_enters_the_bases() -> None:
    """A rendita of 40000 gives 1000.50 a month, above the 1000 threshold.

    Art. 51 c. 3 TUIR: above the threshold the whole value is taxed.
    """
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL,
        cadastral_income=Decimal(40000),
        employer_expenses=Decimal(20),
    )
    result, plain = _run("A2", lodging), _run("A2", _STATED)
    assert _items(result, "fringe_benefit_item") == [Decimal("1000.50")]
    assert _inps_base(result) - _inps_base(plain) == Decimal("1000.50")


def test_fringe_is_prorated_in_the_hire_month() -> None:
    """Hired on 17 March: 15 of 31 days of 45.00 = 21.77."""
    result = _run("A2", _STATED, hired=date(2026, 3, 17))
    assert _items(result, "fringe_benefit_item") == [Decimal("21.77")]


@pytest.mark.parametrize(
    "lodging",
    [None, ServiceLodging(heating=LodgingHeating.CENTRAL, cadastral_income=Decimal(1))],
)
def test_unstated_value_is_a_notice_that_does_not_block(
    lodging: ServiceLodging | None,
) -> None:
    """No fringe, a provisional notice naming the fact, no new blocker."""
    result = _run("A2", lodging)
    (notice,) = [n for n in result.notices if n.fact == "service_lodging"]
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.code == "service_lodging_fringe_unstated"
    assert ("central" in notice.message) is (lodging is None)
    assert _items(result, "fringe_benefit_item") == []
    assert {b.code for b in result.blockers} == {b.code for b in _run("A1").blockers}


def test_level_without_lodging_has_no_notice_and_no_fringe() -> None:
    """A1 has no service lodging: a stated one is ignored."""
    result = _run("A1", _STATED)
    assert "service_lodging_fringe_unstated" not in _codes(result)
    assert _items(result, "fringe_benefit_item") == []


def test_extra_month_has_no_notice_and_no_fringe() -> None:
    """Only a regular run adds the monthly fringe or names the fact."""
    december = PayrollRun.thirteenth(year=2026, payment_month=12)
    for lodging in (None, _STATED):
        result = _run("A2", lodging, december)
        assert "service_lodging_fringe_unstated" not in _codes(result)
        assert _items(result, "fringe_benefit_item") == []


@pytest.mark.parametrize(
    ("period", "share"),
    [
        (None, Decimal(1)),
        (EmploymentPeriod(date(2026, 1, 1)), Decimal(1)),
        (EmploymentPeriod(date(2026, 2, 15)), Decimal(14) / Decimal(28)),
        (
            EmploymentPeriod(date(2026, 1, 1), ended_on=date(2026, 2, 7)),
            Decimal(7) / Decimal(28),
        ),
        (
            EmploymentPeriod(date(2026, 2, 3), ended_on=date(2026, 2, 3)),
            Decimal(1) / Decimal(28),
        ),
    ],
)
def test_month_share_counts_the_days_employed(
    period: EmploymentPeriod | None, share: Decimal
) -> None:
    """February 2026: the calendar days employed over 28."""
    assert _month_share(period, 2026, 2) == share
