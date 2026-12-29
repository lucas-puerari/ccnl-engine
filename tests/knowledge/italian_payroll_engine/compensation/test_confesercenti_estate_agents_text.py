"""Confesercenti protocol 4, the estate agents of ANAMA (text of 2026, pp. 355-360).

Art. 8 (pp. 359-360): the hour "e di eventuali superminimi" and 15% beyond the
week, 30% on a holiday, 30% at night, 50% at night on a holiday.  Level IV in
March 2026 with two scatti: 1,781.68 + 41.32 = 1,823.00, an hour 10.85119.  Two
hours: 24.96 at 15%, 28.21 at 30%, 32.55 at 50%; the general night of art. 152
is 50%.  A quadro (2,984.22 + 50.92 = 3,035.14) is not left out of art. 8: two
hours 41.55, where art. 149 pays nothing.  With a superminimo of 200 the 15% is
on 2,023.00 / 168: 27.70, against 27.34 of art. 152, whose 15% leaves it out.

Art. 3 (p. 358): in a tourist locality "una indennità pari al 10% della paga base
conglobata", 1,257.46 / 168 x 10% x 8 = 5.99; elsewhere the 30% of art. 156,
1,823.00 / 168 x 30% x 8 = 26.04.

Art. 5 (p. 358): a week over the contractual one earns 45 minutes of permit in a
programme up to 44 hours, 70 in one up to 48.  The hours not taken are paid "con la
maggiorazione prevista per le ore di straordinario", the 15%, "entro e non oltre il
sesto mese successivo" to the end of the programme (p. 359).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.events import (
    FlexibilityWeekEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from italian_payroll_engine.leave.flexibility.services import (
    flexibility_premiums,
    payout_month,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.inputs import HolidayWorkKind
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_DAY, _SUNDAY = date(2026, 3, 10), date(2026, 3, 8)
_ESTATE = "agenti_immobiliari"


def _employer(subsector: str | None) -> EmployerProfile:
    return EmployerProfile(
        headcount=Headcount(20), subsector=subsector, flexibility_programme_month=1
    )


def _paid(
    event: OvertimeEvent | HolidayWorkEvent,
    subsector: str | None,
    level: str = "IV",
    category: WorkerCategory | None = None,
    elements: tuple[IndividualElement, ...] = (),
) -> list[Decimal]:
    result = commercio_run(
        event,
        employer=_employer(subsector),
        ccnl_id="terziario-confesercenti",
        level_code=level,
        category=category,
        individual_elements=elements,
    )
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("kind", "subsector", "amount"),
    [
        (OvertimeKind.WEEKDAY, _ESTATE, "24.96"),
        (OvertimeKind.HOLIDAY, _ESTATE, "28.21"),
        (OvertimeKind.NIGHT, _ESTATE, "28.21"),
        (OvertimeKind.NIGHT_HOLIDAY, _ESTATE, "32.55"),
        (OvertimeKind.NIGHT, None, "32.55"),
    ],
    ids=["weekday", "holiday", "night", "night-holiday", "night-of-art-152"],
)
def test_the_overtime_of_art_8(
    kind: OvertimeKind, subsector: str | None, amount: str
) -> None:
    """Two hours of a level IV."""
    event = OvertimeEvent(_DAY, Decimal(2), kind=kind)

    assert _paid(event, subsector) == [Decimal(amount)]


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("subsector", "amount"), [(_ESTATE, "41.55"), (None, "0")], ids=["estate", "other"]
)
def test_a_quadro_takes_art_8(subsector: str | None, amount: str) -> None:
    """Two weekday hours: art. 8 leaves no level out, art. 149 pays nothing."""
    event = OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.WEEKDAY)

    paid = _paid(event, subsector, "Q", WorkerCategory.QUADRO)

    assert paid == [Decimal(amount)]


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("subsector", "amount"),
    [(_ESTATE, "27.70"), (None, "27.34")],
    ids=["estate", "other"],
)
def test_the_premium_is_on_the_superminimo_too(
    subsector: str | None, amount: str
) -> None:
    """Two weekday hours with a superminimo of 200."""
    element = IndividualElement(
        "superminimo", Decimal(200), absorbable=True, as_of=date(2026, 1, 1)
    )
    event = OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.WEEKDAY)

    assert _paid(event, subsector, elements=(element,)) == [Decimal(amount)]


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("service", "amount"),
    [("localita_turistica", "5.99"), (None, "26.04")],
    ids=["tourist-locality", "elsewhere"],
)
def test_the_sunday_of_art_3(service: str | None, amount: str) -> None:
    """Eight Sunday hours: 10% of the paga base, or the 30% of art. 156."""
    event = HolidayWorkEvent(
        _SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY, service=service
    )

    assert _paid(event, _ESTATE) == [Decimal(amount)]


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("hours", "programme", "minutes"),
    [("44", "44", 45), ("48", "48", 70), ("42", "48", 70)],
)
def test_the_permit_of_a_week_of_flexibility(
    hours: str, programme: str, minutes: int
) -> None:
    """45 or 70 minutes by the programme, whatever the hours of the week."""
    result = commercio_run(
        FlexibilityWeekEvent(date(2026, 3, 9), Decimal(hours), Decimal(programme)),
        employer=_employer(_ESTATE),
        ccnl_id="terziario-confesercenti",
        level_code="IV",
    )
    accrued = sum(
        (
            Decimal(b.accrued_twelfths)
            for b in result.closing_state.accrual.leave.balances
            if b.bucket is LeaveBucket.FLESSIBILITA
        ),
        Decimal(0),
    )

    assert accrued.quantize(Decimal(1)) == Decimal(minutes) / 5


@pytest.mark.census("terziario-confesercenti")
def test_the_permits_left_are_paid_with_the_overtime_premium() -> None:
    """15% in the pay of June 2027 for the programme of the year 2026."""
    ccnl, _ = with_subsector(
        load_ccnl("terziario-confesercenti"), _ESTATE, None, level_code="IV"
    )
    work = ccnl.work_rules
    assert work is not None
    rules = work.leave_rules
    assert rules is not None
    assert rules.flexibility is not None

    assert flexibility_premiums(ccnl, rules, date(2027, 6, 1)) == {
        LeaveBucket.FLESSIBILITA: Decimal("0.15")
    }
    assert payout_month(2026, 1, rules.flexibility.payout_months_after) == (2027, 6)
