"""Marriage leave and ten medical hours of Metalmeccanica Federmeccanica.

Definitive text of 22 November 2025, Section four: Title VI art. 3 (p. 161)
keeps the "normale trattamento economico complessivo netto" for the fifteen
days of the marriage leave; Title VII art. 12 (pp. 182-183) tops the ten hours
of L. 106/2025 up "fino al raggiungimento della normale retribuzione".  INPS
owes an operaio seven days of the marriage leave (msg. 2951/2023) and 66.66% of
the medical hours (circ. 152/2025).

A C3 with one scatto has 2,241.07 a month, 12.954 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
    SicknessEpisode,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_NONE: frozenset[str] = frozenset()
_WEDDING = DisabilityPermitEvent(
    tuple(date(2026, 9, day) for day in range(7, 22)),
    kind=InsuredPermitKind.MARRIAGE,
)


def _medical(base: InpsSicknessBase | None) -> DisabilityPermitEvent:
    return DisabilityPermitEvent(
        (),
        tuple(LeaveHours(date(2026, 9, day), Decimal(5)) for day in (7, 8)),
        kind=InsuredPermitKind.MEDICAL,
        permit_base_pay=base,
    )


def _codes(result: PeriodResult) -> set[str]:
    return {issue.code for issue in result.issues}


def _net(result: PeriodResult) -> Decimal:
    return (
        Decimal("2241.07")
        - paid(result, "_abs")
        + paid(result, "_inps")
        - paid(result, "inps_employee_2026-09-regular")
        - paid(result, "irpef_2026-09-regular")
    )


def test_the_marriage_leave_of_an_operaio_costs_the_employer_less() -> None:
    """INPS pays 2,241.07 x 7 / 26 = 603.37, in place of 666.63 gross.

    603.37 / (1 - 9.49%) = 666.63: the net pay is that of a month worked,
    1,818.65, but for three cents of rounding.
    """
    plain = run(9, category=OPERAIO, roles=_NONE)
    leave = run(9, _WEDDING, category=OPERAIO, roles=_NONE)

    assert paid(leave, "_inps") == Decimal("603.37")
    assert paid(leave, "_abs") == Decimal("666.63")
    assert _net(plain) == Decimal("1818.65")
    assert abs(_net(leave) - _net(plain)) <= Decimal("0.03")


@pytest.mark.parametrize(
    ("event", "less"),
    [
        (_WEDDING, "2.94"),
        (SicknessEpisode("s", date(2026, 9, 7), date(2026, 9, 20)), "1.95"),
        (SicknessEpisode("s", date(2026, 9, 1), date(2026, 9, 30)), "5.51"),
    ],
    ids=["marriage", "sick_fourteen_days", "sick_all_month"],
)
def test_the_tax_at_5_percent_is_not_made_up(event: WorkEvent, less: str) -> None:
    """The employer keeps the net of the contributions, not that of the 5%.

    Of the increase of 53.17 the marriage leave leaves 53.17 x (2,241.07 -
    666.63) / 2,241.07 = 37.35 at 5%: the other 15.82 is taxed by brackets.
    The provenance of the marriage leave declares the three amounts.
    """
    income = Decimal(28000)
    worked = run(9, category=OPERAIO, roles=_NONE, income=income)
    away = run(9, event, category=OPERAIO, roles=_NONE, income=income)

    assert worked.period_net == Decimal("1833.43")
    assert worked.period_net - away.period_net == Decimal(less)


def test_the_marriage_leave_of_an_impiegato_is_the_employer_s() -> None:
    """INPS owes an impiegato nothing: the month is paid as worked."""
    plain = run(9, category=IMPIEGATO, roles=_NONE)
    leave = run(9, _WEDDING, category=IMPIEGATO, roles=_NONE)

    assert [(i.item_id, i.amount) for i in leave.pay_items] == [
        (i.item_id, i.amount) for i in plain.pay_items
    ]


def test_a_marriage_leave_begun_the_month_before_is_not_offset_again() -> None:
    """The run of the first day offsets the seven days, the next one none."""
    days = tuple(date(2026, 8, day) for day in range(24, 32))
    later = tuple(date(2026, 9, day) for day in range(1, 8))
    event = DisabilityPermitEvent(days + later, kind=InsuredPermitKind.MARRIAGE)

    assert paid(run(8, event, roles=_NONE), "_inps") > 0
    assert paid(run(9, event, roles=_NONE), "_inps") == 0


def test_the_medical_permit_is_topped_up_to_the_whole_pay() -> None:
    """Ten hours are 129.54: 78.05 of INPS and 51.49 of the employer.

    The average daily pay of an operaio paid 26 days is 2,241.07 / 26 plus
    the thirteenth 2,241.07 / 12 / 25: 93.6649, 11.7081 an hour, x 66.66% x 10.
    """
    base = InpsSicknessBase(Decimal("2241.07"), Decimal(0), paid_days=26)
    result = run(9, _medical(base), category=OPERAIO, roles=_NONE)

    assert paid(result, "_abshours") == Decimal("129.54")
    assert paid(result, "_inpshours") == Decimal("78.05")
    assert paid(result, "_intg") == Decimal("51.49")
    assert "permit_base_pay_unknown" not in _codes(result)


def test_the_medical_permit_asks_for_the_pay_of_the_month_before() -> None:
    """Without it the pay of the run stands, and the hours are still whole."""
    result = run(9, _medical(None), category=OPERAIO, roles=_NONE)

    assert "permit_base_pay_unknown" in _codes(result)
    assert paid(result, "_inpshours") + paid(result, "_intg") == Decimal("129.54")


@pytest.mark.parametrize(
    ("days", "hours", "kind"),
    [
        ((date(2026, 9, 7),), (), InsuredPermitKind.MEDICAL),
        ((), (Decimal("0.5"),), InsuredPermitKind.MEDICAL),
        ((), (Decimal(8), Decimal(3)), InsuredPermitKind.MEDICAL),
        ((), (Decimal(8),), InsuredPermitKind.MARRIAGE),
    ],
    ids=["whole_day", "half_an_hour", "eleven_hours", "marriage_in_hours"],
)
def test_a_permit_outside_its_law_is_refused(
    days: tuple[date, ...], hours: tuple[Decimal, ...], kind: InsuredPermitKind
) -> None:
    """The medical hours are ten at most, one a day at least; a marriage is in days."""
    spread = tuple(LeaveHours(date(2026, 9, 7 + n), h) for n, h in enumerate(hours))
    with pytest.raises(InvalidInputError, match="kind"):
        DisabilityPermitEvent(days, spread, kind=kind)


def test_inps_pays_whole_medical_hours() -> None:
    """INPS circ. 152/2025 par. 4: "ore intere e non di frazione di ora"."""
    part = DisabilityPermitEvent(
        (),
        (LeaveHours(date(2026, 9, 7), Decimal("1.5")),),
        kind=InsuredPermitKind.MEDICAL,
    )

    with pytest.raises(InvalidInputError, match="in whole hours") as error:
        run(9, part, category=OPERAIO, roles=_NONE)

    assert error.value.field == "DisabilityPermitEvent.hours"
