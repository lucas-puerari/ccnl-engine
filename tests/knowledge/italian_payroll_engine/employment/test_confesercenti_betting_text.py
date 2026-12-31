"""Confesercenti protocol 2, the betting agencies (text of 2026, pp. 349-352).

Art. 8 (p. 351): ordinary Sunday work takes "la sola maggiorazione del 20%",
1,823.00 / 168 x 20% x 8 hours = 17.36 at level IV, against 26.04 of art. 156.

For the workers hired before 1 January 2000: art. 6 (p. 351), "un massimo di sei
aumenti biennali", 43.90 at level V and 30.99 at level I; art. 5 (p. 350), thirty
days of ferie for who already had them; art. 9 (p. 352), "l'intero trattamento
economico" for ten months of illness.  March 2026, hired on 31 December 1999:
level V 6 x 43.90 = 263.40 against 8 x 20.30 = 162.40 of art. 209; level I
6 x 30.99 = 185.94 against 8 x 24.84 = 198.72, the better one is paid.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.working_time.inputs import HolidayWorkKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_BETTING = EmployerProfile(headcount=Headcount(20), subsector="agenzie_scommesse")
_OTHER = EmployerProfile(headcount=Headcount(20))
_OLD, _NEW = date(1999, 12, 31), date(2000, 1, 1)


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("employer", "amount"), [(_BETTING, "17.36"), (_OTHER, "26.04")], ids=["bet", "no"]
)
def test_the_sunday_of_art_8(employer: EmployerProfile, amount: str) -> None:
    """Eight Sunday hours of a level IV."""
    result = commercio_run(
        HolidayWorkEvent(
            date(2026, 3, 8), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
        ),
        employer=employer,
        ccnl_id="terziario-confesercenti",
        level_code="IV",
    )

    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal(amount)
    ]


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("hired", "level", "amount"),
    [
        (_OLD, "V", "263.40"),
        (_OLD, "I", "198.72"),
        (_NEW, "V", "162.40"),
    ],
    ids=["1999-V", "1999-I", "2000-V"],
)
def test_the_increments_of_art_6(hired: date, level: str, amount: str) -> None:
    """Six biennial increments before 2000, unless art. 209 pays more."""
    result = commercio_run(
        employer=_BETTING,
        ccnl_id="terziario-confesercenti",
        level_code=level,
        employment_period=EmploymentPeriod(hired, None),
    )

    assert amounts(result, "seniority_") == [Decimal(amount)]


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("hired", "roles", "days"),
    [
        (_OLD, frozenset({"ferie_trenta_giorni"}), 30),
        (_OLD, frozenset(), 26),
        (_NEW, frozenset({"ferie_trenta_giorni"}), 26),
    ],
    ids=["1999-had-thirty", "1999", "2000"],
)
def test_the_ferie_of_art_5(hired: date, roles: frozenset[str], days: int) -> None:
    """Twelfths of a day credited in a month."""
    result = commercio_run(
        employer=_BETTING,
        ccnl_id="terziario-confesercenti",
        level_code="V",
        employment_period=EmploymentPeriod(hired, None),
        roles=roles,
    )
    (ferie,) = (
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    )

    assert Decimal(ferie.accrued_twelfths) == Decimal(days)


@pytest.mark.census("terziario-confesercenti")
def test_the_ten_months_of_illness_of_art_9() -> None:
    """From 1 January the pay is full to 31 October, the 304th day."""
    work = load_ccnl("terziario-confesercenti").work_rules
    assert work is not None
    (cohort,) = (c for c in work.hire_cohorts if c.subsectors)
    rules = cohort.sickness_rules
    assert rules is not None
    first = date(2026, 1, 1)
    treatment = SickPayRules(load_sick_pay_rates(), True, rules).treatment(
        SicknessEpisode("long", first, date(2026, 12, 31)), SicknessHistory(())
    )
    days = {
        n: treatment(n, first + timedelta(days=n - 1)) for n in (1, 4, 20, 304, 305)
    }

    assert (cohort.hired_until, cohort.subsectors) == (_OLD, ("agenzie_scommesse",))
    assert rules.net_basis is True
    assert {n: d.rate for n, d in days.items() if n <= 304} == dict.fromkeys(
        (1, 4, 20, 304), Decimal(1)
    )
    assert [n for n, d in days.items() if d.beyond_comporto] == [305]
