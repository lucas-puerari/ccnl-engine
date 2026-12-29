"""The piecework of Metalmeccanica Federmeccanica.

Definitive text of 22 November 2025, Section four, Title IV art. 2 (pp.
128-131): a profit of at least 0.87% to 0.98% of the minimo by level, 0.97% for
a C3; 80% or 85% of an average while a tariff settles.  Title II art. 7 (pp.
76-77): 85% of the average profit in the indirect works of a steel crew.

The hour of a C3 from June 2026 is 2,211.43 / 173 = 12.78283, the least profit
of an hour 12.78283 x 0.97% = 0.123993.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import (
    AbsentTeammateEvent,
    NightShiftEvent,
    OvertimeEvent,
    PieceworkEvent,
)
from italian_payroll_engine.inputs import Apprentice
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_DAY = date(2026, 9, 30)
_MONTH = Decimal(173)


def _work(hours: str, profit: str) -> PieceworkEvent:
    return PieceworkEvent(_DAY, Decimal(hours), Decimal(profit))


def _tfr(result: PeriodResult) -> Decimal:
    entries = result.ledger_entries
    return sum(
        (e.amount for e in entries if e.account == AccountKind.TFR_ACCRUAL), Decimal(0)
    )


def _excess(result: PeriodResult) -> list[bool]:
    code = "piecework_advances_exceed_job"
    return [i.blocks for i in result.issues if i.code == code]


def test_the_minimum_of_the_month() -> None:
    """2,211.43 x 0.97% = 21.45 for the 173 hours of a month without profit.

    It is pay like the rest: contributions, IRPEF and TFR are due on it.  The
    TFR of the month is (2,241.07 + 21.45) / 13.5 = 167.59, less 0.5% of 2,263
    = 11.32: 156.27, in place of 154.80.
    """
    plain = run(9)
    result = run(9, PieceworkEvent(_DAY, _MONTH, Decimal(0)))

    assert paid(result, "_piecework_minimum") == Decimal("21.45")
    assert paid(result, "_piecework") == 0
    assert result.period_gross - plain.period_gross == Decimal("21.45")
    assert (_tfr(plain), _tfr(result)) == (Decimal("154.80"), Decimal("156.27"))


def test_a_profit_under_the_minimum_is_topped_up() -> None:
    """100 hours: 12.40 at least; 5.00 earned, 7.40 added."""
    result = run(9, _work("100", "5"))

    assert paid(result, "_piecework") == Decimal("5.00")
    assert paid(result, "_piecework_minimum") == Decimal("7.40")


@pytest.mark.parametrize(
    ("level", "profit"),
    [
        pytest.param("C3", "12.40", id="reached"),
        pytest.param("B2", "1.00", id="level-without-a-share"),
    ],
)
def test_a_profit_over_the_minimum_is_paid_as_it_is(level: str, profit: str) -> None:
    """12.40 for 100 hours is enough; the table names no share for a B2."""
    result = run(9, _work("100", profit), level=level)

    assert paid(result, "_piecework") == Decimal(profit)
    assert paid(result, "_piecework_minimum") == 0


@pytest.mark.parametrize(
    ("guarantee", "amount"),
    [
        pytest.param("settling", "16.00", id="settling"),
        pytest.param("long_settling", "17.00", id="long-settling"),
        pytest.param("indirect_work", "17.00", id="indirect-work"),
        pytest.param("average", "20.00", id="average"),
    ],
)
def test_the_guaranteed_shares_of_an_average(guarantee: str, amount: str) -> None:
    """40 hours on an average of 0.50: 80%, 85%, 85% and the whole of 20.00."""
    event = PieceworkEvent(
        _DAY,
        Decimal(40),
        Decimal(0),
        guarantee=guarantee,  # type: ignore[arg-type]
        average_profit=Decimal("0.50"),
    )

    suffix = "average" if guarantee == "average" else "minimum"
    assert paid(run(9, event), f"_piecework_{suffix}") == Decimal(amount)


def test_the_minimum_is_due_while_a_tariff_settles() -> None:
    """40 hours on an average of 0.10: 3.20, less than 0.123993 x 40 = 4.96.

    The indirect works have their own share alone: 0.10 x 85% x 40 = 3.40.
    """
    settling = PieceworkEvent(
        _DAY, Decimal(40), Decimal(0), "settling", average_profit=Decimal("0.10")
    )
    indirect = PieceworkEvent(
        _DAY, Decimal(40), Decimal(0), "indirect_work", average_profit=Decimal("0.10")
    )

    assert paid(run(9, settling), "_piecework_minimum") == Decimal("4.96")
    assert paid(run(9, indirect), "_piecework_minimum") == Decimal("3.40")


def test_the_two_kinds_of_tariff_do_not_offset() -> None:
    """A rich settled tariff leaves the 4.96 of the settling one due."""
    settling = PieceworkEvent(
        _DAY, Decimal(40), Decimal(0), "settling", average_profit=Decimal("0.10")
    )
    result = run(9, _work("100", "50"), settling)

    assert paid(result, "_piecework") == Decimal("50.00")
    assert paid(result, "_piecework_minimum") == Decimal("4.96")


def test_the_average_of_the_month_before_in_the_thirteenth() -> None:
    """0.50 an hour in November, times 173: 86.50 more in the thirteenth."""
    event = PieceworkEvent(
        date(2026, 12, 20),
        _MONTH,
        Decimal(0),
        "average",
        average_profit=Decimal("0.50"),
    )
    result = run(12, event, thirteenth=True)

    assert paid(result, "_piecework_average") == Decimal("86.50")


def test_the_extra_hours_of_a_crew_at_the_average_hour() -> None:
    """Two hours at the average hour of 13.50, with 25%: 33.75."""
    event = OvertimeEvent(date(2026, 9, 7), Decimal(2), hourly_rate=Decimal("13.50"))
    result = run(9, event, subsector="steel")

    assert paid(result, "_evt0") == Decimal("33.75")


def test_the_works_of_a_crew_in_the_weekly_stop() -> None:
    """Two hours at the average hour of 13.50, no premium named: 27.00."""
    event = OvertimeEvent(
        date(2026, 9, 5),
        Decimal(2),
        hourly_rate=Decimal("13.50"),
        multiplier=Decimal(1),
    )
    result = run(9, event, subsector="steel")

    assert paid(result, "_evt0") == Decimal("27.00")


def test_an_apprentice_is_not_paid_by_piecework() -> None:
    """P. 223: "L'apprendista non potrà essere retribuito a cottimo"."""
    with pytest.raises(InvalidInputError, match="apprentice"):
        run(9, _work("100", "5"), apprentice=Apprentice(0, "professionalizzante_36"))


def test_an_average_needs_its_kind() -> None:
    """The share and the average are stated together, or neither."""
    with pytest.raises(InvalidInputError, match="average"):
        PieceworkEvent(_DAY, Decimal(1), Decimal(0), average_profit=Decimal(1))


@pytest.mark.parametrize(
    ("event", "more"),
    [
        pytest.param(OvertimeEvent(_DAY, Decimal(100)), "3.10", id="overtime"),
        pytest.param(NightShiftEvent(_DAY, hours=Decimal(100)), "3.72", id="night"),
    ],
)
def test_the_premiums_of_a_pieceworker(
    event: OvertimeEvent | NightShiftEvent, more: str
) -> None:
    """The premium of 100 hours is on 0.123993 more an hour, the hour is not.

    Overtime at 25%: 3.10 more; night work after 22:00 at 30%: 3.72 more.
    """
    plain = run(9, event, roles=frozenset())
    raised = run(9, event, roles=frozenset({"cottimista"}))

    assert raised.period_gross - plain.period_gross == Decimal(more)


def _role_notice(result: PeriodResult) -> list[bool]:
    code = "pieceworker_role_unstated"
    return [i.blocks for i in result.issues if i.code == code]


def test_piecework_and_premiums_without_the_roles_raise_a_notice() -> None:
    """The run has both facts in hand: it names the role and blocks nothing."""
    result = run(9, _work("100", "20"), OvertimeEvent(_DAY, Decimal(2)))

    assert _role_notice(result) == [False]
    assert any("'cottimista'" in i.message for i in result.issues)


@pytest.mark.parametrize("roles", [set(), {"cottimista"}], ids=["none", "the-role"])
def test_stated_roles_answer_the_question(roles: set[str]) -> None:
    """A worker who takes piecework now and then states no role: no notice."""
    events = (_work("100", "20"), OvertimeEvent(_DAY, Decimal(2)))
    assert not _role_notice(run(9, *events, roles=frozenset(roles)))


@pytest.mark.parametrize(
    ("premium", "level"),
    [
        pytest.param(OvertimeEvent(_DAY, Decimal(2)), "B2", id="no-share"),
        pytest.param(
            OvertimeEvent(_DAY, Decimal(2), hourly_rate=Decimal(13)),
            "C3",
            id="stated-rate",
        ),
        pytest.param(
            NightShiftEvent(_DAY, supplement_amount=Decimal(5)),
            "C3",
            id="stated-amount",
        ),
    ],
)
def test_no_notice_when_no_premium_can_be_short(
    premium: OvertimeEvent | NightShiftEvent, level: str
) -> None:
    """The premium has no minimum profit to miss."""
    assert not _role_notice(run(9, _work("100", "20"), premium, level=level))


def test_no_notice_without_both() -> None:
    """Piecework alone, or overtime alone, names no role."""
    assert not _role_notice(run(9, _work("100", "20")))
    overtime = OvertimeEvent(_DAY, Decimal(2))
    assert not _role_notice(run(9, overtime))


def test_the_role_alone_changes_nothing() -> None:
    """A pieceworker without premiums, and a B2 with them, have no raise."""
    role = frozenset({"cottimista"})
    extra = OvertimeEvent(_DAY, Decimal(100))

    assert run(9, roles=role).period_gross == run(9).period_gross
    assert (
        run(9, extra, level="B2", roles=role).period_gross
        == run(9, extra, level="B2", roles=frozenset()).period_gross
    )


@pytest.mark.parametrize(
    ("hours", "profit", "advances", "parts"),
    [
        pytest.param("100", "20", "18", ("2.00", "0"), id="profit"),
        pytest.param("1000", "50", "45", ("5.00", "73.99"), id="minimum"),
        pytest.param("1000", "50", "60", ("0", "63.99"), id="over-the-profit"),
        pytest.param("100", "20", "20", ("0", "0"), id="all-paid"),
    ],
)
def test_a_long_job_is_settled_at_its_end(
    hours: str, profit: str, advances: str, parts: tuple[str, str]
) -> None:
    """The profit of the whole job less the advances: 20.00 - 18.00 = 2.00.

    1,000 hours over several months are owed 123.99 at least: 50.00 of profit
    and 73.99 of top-up, less what was paid.
    """
    event = PieceworkEvent(
        _DAY, Decimal(hours), Decimal(profit), already_paid=Decimal(advances)
    )
    result = run(9, event)

    assert paid(result, "_piecework") == Decimal(parts[0])
    assert paid(result, "_piecework_minimum") == Decimal(parts[1])


def test_advances_over_the_job_stay_with_the_worker() -> None:
    """20.00 is due and 25.00 was paid: nothing more, nothing taken back.

    Ten periods of 100 hours at the least of 12.40 make 124.00, against the
    123.99 of the 1,000 hours: the cents raise no notice.
    """
    over = PieceworkEvent(_DAY, Decimal(100), Decimal(20), already_paid=Decimal(25))
    cents = PieceworkEvent(_DAY, Decimal(1000), Decimal(0), already_paid=Decimal(124))
    plain = run(9).period_gross
    first, second = run(9, over), run(9, cents)

    assert first.period_gross == second.period_gross == plain
    assert _excess(first) == [False]
    assert not _excess(second)


def test_the_hours_of_a_period_fit_in_its_month() -> None:
    """1,000 hours are of a long job: without its advances they are refused."""
    with pytest.raises(InvalidInputError, match="hours"):
        PieceworkEvent(_DAY, Decimal(1000), Decimal(20))


def test_the_pay_of_an_absent_member_is_shared() -> None:
    """Art. 9, steel: 86.20 among three, 28.73 each, in the TFR as well.

    The TFR has 28.73 / 13.5 = 2.128 less 0.5% of 29, 0.145: 1.98.
    """
    event = AbsentTeammateEvent(_DAY, Decimal("86.20"), 3)
    result = run(9, event, subsector="steel")

    assert paid(result, "_crew_share") == Decimal("28.73")
    assert _tfr(result) - _tfr(run(9, subsector="steel")) == Decimal("1.98")


def test_no_other_sub_sector_shares_the_pay_of_an_absent_member() -> None:
    """The clause is of the steel plants alone."""
    event = AbsentTeammateEvent(_DAY, Decimal("86.20"), 3)
    with pytest.raises(MissingRuleError, match="absent member"):
        run(9, event)
