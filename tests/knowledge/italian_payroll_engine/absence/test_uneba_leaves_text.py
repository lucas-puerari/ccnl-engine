"""UNEBA: the leaves, the parents, the sickness of an apprentice and the recall.

CCNL UNEBA 2023-2025, signed text (sha256
5d70e03494dc0a1cdacd1b9f68d0faaf89c87809c41fe9cfa446f76c41f13cbc), PDF pages.
Level 4S, no increment, from March 2026: 1,542.86 a month, 59.3408 a day over
26, 9.407683 an hour over 164; with 13th and 14th 1,800.00 a month, 60.00 a day
over 30, the base of INPS.

- Art. 62 (p. 67) and Allegato 7 (p. 121): the maternity "fino al raggiungimento
  dell'100% della normale retribuzione": 31 days at 48.00 from INPS, 1,488.00,
  and 54.86.  The five months count for ferie, permits and extra months.
- Allegato 7 (pp. 122-126): the leaves of D.Lgs. 151/2001 as INPS pays them:
  30% of the fourth month 540.00, 80% of the first 1,440.00; five days of the
  father 300.00; ten hours of nursing 94.08; a sick child has no pay.
- Art. 62 (p. 69): three days a month for a disabled relative, 178.02.
- Art. 8 ter (pp. 20-21): 90 days "pari al 100% dell'ultima retribuzione", then
  90 more with no pay and "senza la maturazione di ratei".
- Art. 22 (p. 37): "Durante il periodo di prova, in caso di malattia,
  l'apprendista avrà diritto a percepire il solo trattamento INPS".  4S at 85%,
  50.44 a day: 2 to 13 March are 11 days, 554.84; INPS 50% of eight, 201.76; the
  waiting days 136.19 and the top-up to 90% 161.41 after the prova.
- Art. 69 (p. 75): the place is kept for 365 days in three years.
- Art. 61 (p. 65): the recall has the indemnity of L. 653/1940, 1,800.00.
- Arts. 24, 25, 33, 35, 64 C and 68 (pp. 41-45, 71-74): leaves with no pay that
  mature no institute; art. 11 (p. 22) eight days without pay.
- Art. 36 (p. 46): the hours of the permits are "trattenute dalle somme erogate
  con l'ultima retribuzione" of who resigns within two years: 20 h, 188.15.
- Art. 23 (p. 40): a debt of hours of the home care, "conguagliate, fino a
  capienza": the same deduction.
- Art. 35 (p. 44): 30 paid hours of study, "da riproporzionarsi" in a part time.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("uneba-uneba")

_FIRST, _LAST = date(2026, 3, 1), date(2026, 3, 31)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_PAY = Decimal("1542.86")
_BORN = date(2025, 12, 1)


def _run(*events: WorkEvent, month: int = 3, **worker: object) -> PeriodResult:
    fields: dict[str, object] = {
        "ccnl_id": "uneba-uneba",
        "level_code": "4S",
        "employment_period": EmploymentPeriod(date(2024, 3, 1)),
    }
    return commercio_run(*events, month=month, **(fields | worker))  # type: ignore[arg-type]


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


def _accruals(result: PeriodResult) -> tuple[object, ...]:
    # The months of 13th and 14th, and the ferie and ROL of the month.
    leave = [b.accrued for b in result.leave_balances if b.year == _FIRST.year]
    return ([m.months for m in result.extra_months], leave)


def _off(hours: str, days: int | None, *, whole_month: bool = False) -> AbsenceEvent:
    return AbsenceEvent(
        _FIRST if whole_month else _WEEK[0],
        Decimal(hours),
        end_date=_LAST if whole_month else _WEEK[0],
        working_days=days,
        no_pay_due=True,
        suspends_accrual=whole_month,
    )


def test_the_maternity_reaches_the_whole_pay() -> None:
    """A month of 31 days, and every institute accrues."""
    result = _run(MaternityLeaveEvent(_FIRST, _LAST, first_day_of_leave=_FIRST))

    assert amounts(result, "2026-03-regular_evt0_inps") == [Decimal("1488.00")]
    assert amounts(result, "2026-03-regular_evt0_intg") == [Decimal("54.86")]
    assert _accruals(result) == _accruals(_run())


@pytest.mark.parametrize(
    ("first", "topped"),
    [(date(2025, 11, 1), [Decimal("54.86")]), (date(2025, 10, 1), [])],
    ids=["fifth-month", "sixth-month"],
)
def test_the_top_up_lasts_five_months(first: date, topped: list[Decimal]) -> None:
    """March is the fifth month from November, the sixth from October."""
    result = _run(MaternityLeaveEvent(_FIRST, _LAST, first_day_of_leave=first))

    assert amounts(result, "2026-03-regular_evt0_intg") == topped


@pytest.mark.parametrize(
    ("before", "inps"), [(90, "540.00"), (0, "1440.00")], ids=["30", "80"]
)
def test_the_parental_leave(before: int, inps: str) -> None:
    """April, 30 days: INPS alone, and the ferie and the ratei go on."""
    event = ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        date(2025, 6, 1),
        ParentalLeaveTaken(before, 0, 0),
    )
    result = _run(event, month=4)

    assert _items(result, "maternity_item") == [Decimal(inps)]
    assert _accruals(result) == _accruals(_run(month=4))
    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("event", "lost", "paid"),
    [
        (PaternityLeaveEvent(_WEEK), "296.70", "300.00"),
        (
            NursingRestEvent(
                tuple(LeaveHours(day, Decimal(2)) for day in _WEEK), _BORN
            ),
            "94.08",
            "94.08",
        ),
        (DisabilityPermitEvent(days=_WEEK[:3]), "178.02", "178.02"),
        (
            GenderViolenceLeaveEvent(
                days=_WEEK, violence_base_pay=InpsSicknessBase(_PAY, Decimal(0))
            ),
            "296.70",
            "300.00",
        ),
    ],
    ids=["father", "nursing", "disabled-relative", "violence"],
)
def test_the_leaves_inps_pays(event: WorkEvent, lost: str, paid: str) -> None:
    """The days or the hours off the pay, and the indemnity in their place."""
    result = _run(event)

    assert _items(result, "absence_deduction") == [Decimal(lost)]
    assert _items(result, "maternity_item") == [Decimal(paid)]
    assert _accruals(result) == _accruals(_run())


@pytest.mark.parametrize(
    ("hours", "days", "lost"),
    [("7.6", 1, "59.34"), ("2", None, "18.82"), ("20", None, "188.15")],
    ids=["day", "two-hours", "twenty-hours"],
)
def test_the_hours_without_pay(hours: str, days: int | None, lost: str) -> None:
    """A sick child, a union officer, a debt of hours: the ratei stay."""
    result = _run(_off(hours, days))

    assert _items(result, "absence_deduction") == [Decimal(lost)]
    assert _accruals(result) == _accruals(_run())


def test_a_month_of_leave_accrues_nothing() -> None:
    """No pay, no ferie, no ROL, no twelfth of 13th and 14th, no TFR."""
    result = _run(_off("167.2", 22, whole_month=True))

    assert _items(result, "absence_deduction") == [_PAY]
    assert result.period_net == Decimal(0)
    assert tfr_quota(result) == Decimal(0)
    assert _accruals(result) == ([Decimal(2), Decimal(8)], [Decimal(0), Decimal(0)])


@pytest.mark.parametrize(
    ("contract", "until", "waiting", "topped"),
    [
        ("apprentice", date(2026, 4, 30), [], []),
        ("apprentice", date(2026, 2, 28), ["136.19"], ["161.41"]),
        ("permanent", date(2026, 4, 30), ["160.22"], ["189.89"]),
    ],
    ids=["apprentice-in-prova", "apprentice-after", "worker-in-prova"],
)
def test_the_sickness_in_the_probation(
    contract: str, until: date, waiting: list[str], topped: list[str]
) -> None:
    """INPS alone for the apprentice; the clause does not name the others."""
    kind = Apprentice(months_elapsed=0, track="standard_24")
    result = _run(
        sickness_episode("s", _WEEK[0], date(2026, 3, 13)),
        category=WorkerCategory.OPERAIO,
        contract_type=kind if contract == "apprentice" else Permanent(),
        employment_period=EmploymentPeriod(date(2026, 2, 2), probation_until=until),
    )

    assert amounts(result, "2026-03-regular_evt0_crnz") == [
        Decimal(amount) for amount in waiting
    ]
    assert amounts(result, "2026-03-regular_evt0_intg") == [
        Decimal(amount) for amount in topped
    ]


@pytest.mark.parametrize("apprentice", [True, False])
def test_the_end_of_the_probation_is_asked_to_the_apprentices(
    *, apprentice: bool
) -> None:
    """Hired in February, the end of the prova not stated."""
    kind = Apprentice(months_elapsed=0, track="standard_24")
    result = _run(
        sickness_episode("s", _WEEK[0], date(2026, 3, 13)),
        category=WorkerCategory.OPERAIO,
        contract_type=kind if apprentice else Permanent(),
        employment_period=EmploymentPeriod(date(2026, 2, 2)),
    )

    codes = {issue.code for issue in result.issues}
    assert ("sickness_probation_unknown" in codes) is apprentice


@pytest.mark.parametrize(
    ("first", "past"),
    [(date(2025, 4, 1), False), (date(2025, 3, 31), True)],
    ids=["day-365", "day-366"],
)
def test_the_place_is_kept_for_365_days(first: date, *, past: bool) -> None:
    """31 March 2026 is the 365th day of an illness from 1 April 2025."""
    result = _run(sickness_episode("s", first, _LAST))

    assert ("sickness_beyond_comporto" in {i.code for i in result.issues}) is past


def test_a_month_of_recall() -> None:
    """The indemnity with its ratei; the TFR stays on 1,542.86: 114.29."""
    result = _run(MilitaryRecallEvent(_FIRST, _LAST))

    assert _items(result, "absence_deduction") == [_PAY]
    assert _items(result, "maternity_item") == [Decimal("1800.00")]
    assert tfr_quota(result) == Decimal("114.29")


@pytest.mark.parametrize(
    ("week", "hours"), [("38", "30"), ("19", "15")], ids=["full", "part"]
)
def test_the_paid_hours_of_study(week: str, hours: str) -> None:
    """The last hour is in the pay, the one after it is refused."""

    def gross(taken_before: Decimal) -> Decimal:
        study = StudyPermitEvent(
            _WEEK[0], StudyPermitKind.RIGHT_TO_STUDY, Decimal(1), taken_before
        )
        return _run(
            study,
            weekly_hours=WeeklyHours(Decimal(week)),
            full_time_weekly_hours=WeeklyHours(Decimal(38)),
        ).period_gross

    limit = Decimal(hours)
    assert gross(limit - 1) == (_PAY * Decimal(week) / 38).quantize(Decimal("0.01"))
    with pytest.raises(InvalidInputError, match="the CCNL pays"):
        gross(limit)
