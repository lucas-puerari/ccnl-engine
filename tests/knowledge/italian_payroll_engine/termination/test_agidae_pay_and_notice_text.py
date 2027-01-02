"""AGIDAE Scuola: night hour, frozen seniority, notice, mission allowance.

Signed CCNL 2024-2027 (PDF sheets of the scan): art. 32 (p. 21) "Il salario
di anzianità è costituito da quanto [...] maturato alla data del 31/12/2005,
non rivalutabile e non riassorbibile"; art. 36 c. 2 (p. 24) 50.00 a day to
who is out for several days; art. 52 c. 1 (p. 33) night 15% of the
"retribuzione tabellare"; arts. 86 and 87 (p. 46): "La sopravvenuta malattia
interrompe il preavviso", 1 month for levels 1-3, 2 for 4-6, 4 "in caso di
chiusura totale dell'Istituto".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodInput
from italian_payroll_engine.events import (
    NightShiftEvent,
    SicknessEpisode,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    DismissalGround,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import (
    EMPLOYER,
    ENGINE,
    regular_period,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

_AGIDAE = "scuole-private-agidae"
pytestmark = pytest.mark.census("scuole-private-agidae")


def test_the_night_hours_at_fifteen_percent_of_the_tabular_pay() -> None:
    """L3, July 2026: 1,767.98 / 164 x 8 x 15% = 12.94."""
    event = NightShiftEvent(date(2026, 7, 10), hours=Decimal(8))
    result = regular_period(ccnl_id=_AGIDAE, level_code="L3", month=7, events=(event,))
    paid = [i.amount for i in result.pay_items if "_evt0" in i.item_id]

    assert paid == [Decimal("12.94")]


@pytest.mark.parametrize(
    ("elements", "premium"),
    [((), "12.94"), (("superminimo_ex_categoria",), "14.46")],
)
def test_only_the_former_category_superminimo_enters_the_night_base(
    elements: tuple[str, ...], premium: str
) -> None:
    """Art. 52.1: (1,767.98 + 207.64) / 164 x 8 x 15% = 14.46."""
    worker = Employment(
        ccnl_id=_AGIDAE,
        level_code="L3",
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        individual_elements=tuple(
            IndividualElement(
                code=code,
                monthly=Decimal("207.64"),
                absorbable=False,
                extra_months=True,
                tfr_relevant=True,
            )
            for code in ("unrelated_superminimo", *elements)
        ),
    )
    event = NightShiftEvent(date(2026, 7, 10), hours=Decimal(8))
    result = regular_period(employment=worker, month=7, events=(event,))

    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal(premium)
    ]


def _gross(run: PayrollRun, paid_on: date, frozen: Decimal | None) -> Decimal:
    hired = date(2000, 1, 1)
    elements: tuple[IndividualElement, ...] = ()
    if frozen is not None:
        elements = (
            IndividualElement(
                code="frozen_seniority",
                monthly=frozen,
                absorbable=False,
                extra_months=True,
                tfr_relevant=True,
            ),
        )
    employment = Employment(
        ccnl_id=_AGIDAE,
        level_code="L2",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        individual_elements=elements,
    )
    return ENGINE.calculate_period(
        PeriodInput(
            run=run, payment_date=paid_on, employment=employment, employer=EMPLOYER
        )
    ).period_gross


@pytest.mark.parametrize(
    ("run", "paid_on"),
    [
        (PayrollRun.regular(2026, 1), date(2026, 1, 28)),
        (PayrollRun.thirteenth(2026, 12), date(2026, 12, 16)),
    ],
    ids=["january", "thirteenth"],
)
def test_the_seniority_frozen_in_2005(run: PayrollRun, paid_on: date) -> None:
    """The 100.00 matured in 2005 is paid as it is, thirteenth included."""
    added = _gross(run, paid_on, Decimal(100)) - _gross(run, paid_on, None)

    assert added == Decimal("100.00")


@pytest.mark.parametrize(
    ("level", "ground", "months", "amount"),
    [
        ("L2", None, 1, "1863.19"),
        ("L5", None, 2, "4137.90"),
        ("L2", DismissalGround.CLOSURE, 4, "7452.77"),
        ("L5", DismissalGround.CLOSURE, 4, "8275.80"),
    ],
    ids=["l2", "l5", "l2-closure", "l5-closure"],
)
def test_the_notice_of_the_closure_of_the_school(
    level: str, ground: DismissalGround | None, months: int, amount: str
) -> None:
    """Dismissal on 15 March 2026 without notice.

    L2: 1,719.87 x 13/12 = 1,863.1925 a month; L5: 1,909.80 x 13/12 =
    2,068.95.
    """
    leaver = Leaver(_AGIDAE, level, date(2023, 1, 1))
    result = terminate(leaver, date(2026, 3, 15), ground=ground)
    (owed,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")

    assert str(owed.inputs["indemnity_months"]) == str(months)
    assert owed.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("sick", "unworked"), [(False, "0"), (True, "5")], ids=["well", "sick"]
)
def test_a_sickness_interrupts_the_notice(*, sick: bool, unworked: str) -> None:
    """One month from 15 March to 15 April; five sick days in April."""
    episodes = (SicknessEpisode("s", date(2026, 4, 1), date(2026, 4, 5)),)
    result = terminate(
        Leaver(_AGIDAE, "L2", date(2023, 1, 1)),
        date(2026, 3, 15),
        ended=date(2026, 4, 15),
        sickness=episodes if sick else (),
    )
    (notice,) = (d for d in result.decisions if "unworked_days" in d.inputs)

    assert str(notice.inputs["unworked_days"]) == unworked


@pytest.mark.parametrize(
    ("days", "mission", "paid"),
    [(3, 3, "150.00"), (1, 4, "50.00"), (1, 1, "0")],
    ids=["three-days", "one-of-four", "single-day"],
)
def test_the_allowance_of_a_mission_of_several_days(
    days: int, mission: int, paid: str
) -> None:
    """50.00 a day paid, when the whole mission lasts more than one."""
    event = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=days,
        mission_days=mission,
        hours_away=Decimal(10),
        outside_municipality=True,
        meals_lodging="both",
        tfr_base="none",
    )
    result = regular_period(ccnl_id=_AGIDAE, level_code="L4", month=3, events=(event,))
    items = [i.amount for i in result.pay_items if "_evt0" in i.item_id]

    assert sum(items, Decimal(0)) == Decimal(paid)
