"""AIOP-ARIS arts. 30, 31, 60, 61(a)-(b) on level D, hand-computed.

Holiday turn (art. 61 b): EUR 17.82 above half the scheduled turn, 8.91 for
at least two hours and at most half; with the compensatory rest of art. 31
or on a Sunday of art. 30 the monthly pay covers the hours, without it the
hours are due apart and the run reports them.

Radiation risk (art. 61 a): 1,239.50 / 12 = 103.29 a month to the role
radiation_risk, out of the tredicesima (art. 66).  On-call (art. 60): 21.69
for a 12-hour turn.  The closed list of art. 73 names neither: both are out
of the TFR base and lower the quota by the 0.5% due on the gross only.

TFR of a month: round(base / 13.5) - round(gross * 0.5%), base 1953.87:
144.73 - 9.77 = 134.96; gross 1975.56 with on-call, 144.73 - 9.88 = 134.85;
gross 2057.16 with radiation, 144.73 - 10.29 = 134.44.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    StandbyEvent,
    StandbyKind,
)
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.working_time.types import HolidayWorkKind
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_REST = HolidayWorkKind.HOLIDAY_COMPENSATORY_REST
_RADIATION = frozenset({"radiation_risk"})


def _run(
    month: int,
    events: tuple[HolidayWorkEvent | StandbyEvent, ...] = (),
    roles: frozenset[str] = frozenset(),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="sanita-privata-aiop-aris",
                level_code="D",
                category=WorkerCategory.OPERAIO,
                seniority=new_hire(),
                roles=roles,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="A005", events=events),
        )
    )


def _turn(kind: HolidayWorkKind, service: str | None, day: int = 25) -> PeriodResult:
    event = HolidayWorkEvent(
        date(2026, 12, day), hours=Decimal(8), kind=kind, shifts=1, service=service
    )
    return _run(12, (event,))


@pytest.mark.census("sanita-privata-aiop-aris")
@pytest.mark.parametrize(
    ("kind", "service", "day", "amount", "status"),
    [
        (_REST, "over_half_shift", 25, "17.82", CalculationStatus.FINAL),
        (_REST, "half_shift_or_less", 25, "8.91", CalculationStatus.FINAL),
        (
            HolidayWorkKind.SUNDAY,
            "over_half_shift",
            20,
            "17.82",
            CalculationStatus.FINAL,
        ),
        (
            HolidayWorkKind.SUNDAY,
            "half_shift_or_less",
            20,
            "8.91",
            CalculationStatus.FINAL,
        ),
        (
            HolidayWorkKind.HOLIDAY,
            "over_half_shift",
            25,
            "17.82",
            CalculationStatus.FINAL,
        ),
        (
            HolidayWorkKind.HOLIDAY,
            "half_shift_or_less",
            25,
            "8.91",
            CalculationStatus.FINAL,
        ),
    ],
)
def test_one_holiday_turn_pays_its_indemnity(
    kind: HolidayWorkKind,
    service: str,
    day: int,
    amount: str,
    status: CalculationStatus,
) -> None:
    """17.82 or 8.91 per turn; principal must be declared at settlement."""
    result = _turn(kind, service, day)

    decisions = [d for d in result.decisions if d.capability == "holiday_work"]
    assert [(d.amount, d.status) for d in decisions] == [(Decimal(amount), status)]
    assert not [i for i in result.issues if i.code == "supplement_hours_not_posted"]
    assert result.period_gross - _run(12).period_gross == Decimal(amount)


def test_a_turn_without_its_share_of_the_shift_is_rejected() -> None:
    """The CCNL pays the turn by the share worked: the event must state it."""
    with pytest.raises(InvalidInputError, match="service"):
        _turn(_REST, None)


@pytest.mark.census("sanita-privata-aiop-aris")
def test_radiation_risk_is_a_monthly_twelfth_of_the_year() -> None:
    """103.29 a month to the role, nothing without it."""
    with_role = _run(7, roles=_RADIATION)
    without = _run(7)

    radiation = [i.amount for i in with_role.pay_items if "RISCHIO_RADIAZ" in i.item_id]
    assert radiation == [Decimal("103.29")]
    assert not [i for i in without.pay_items if "RISCHIO_RADIAZ" in i.item_id]
    assert with_role.period_gross - without.period_gross == Decimal("103.29")


def test_radiation_risk_stays_out_of_the_tredicesima() -> None:
    """In December the role adds only its own 103.29, no rateo in the 13th."""
    with_role = _run(12, roles=_RADIATION)
    without = _run(12)

    assert with_role.period_gross - without.period_gross == Decimal("103.29")


def test_radiation_and_on_call_stay_out_of_the_tfr() -> None:
    """144.73 less 9.77 plain, 9.88 with an on-call turn, 10.29 with radiation."""
    turn = StandbyEvent(date(2026, 7, 2), StandbyKind.HOURS, Decimal(12))

    plain = _run(7)
    on_call = _run(7, (turn,))
    radiation = _run(7, roles=_RADIATION)

    assert [r.period_gross for r in (plain, on_call, radiation)] == [
        Decimal("1953.87"),
        Decimal("1975.56"),
        Decimal("2057.16"),
    ]
    assert [r.progressives.tfr_accrued for r in (plain, on_call, radiation)] == [
        Decimal("134.96"),
        Decimal("134.85"),
        Decimal("134.44"),
    ]
