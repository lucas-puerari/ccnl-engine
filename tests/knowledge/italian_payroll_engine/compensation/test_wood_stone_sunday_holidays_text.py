"""2014 signed CCNL arts. 35-36, PDF pp. 35-36.

The closed Sunday list includes 1 November but excludes 4 October. Art. 36
also awards the Sunday treatment for 4 November, whose observance shifts to
the following Sunday. In November 2026 both trigger. Wood D's printed
October 2026 minimum is EUR 1,674.71; the worker hired in January 2020
has two earlier steps of EUR 9.296 and a 2026 step of EUR 14.296,
EUR 32.89 in the pay month. The firm pays SAN.ARTI. but not EBNA, so
art. 17's EUR 30 monthly EAR is also part of ordinary pay. Two daily
quotas at /26 give 2 x (1,674.71 + 32.89 + 30.00) / 26 = EUR 133.66.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_abolished_fourth_november_and_all_saints_sunday_quotas() -> None:
    """Sunday 1 November 2026 and the transferred 4 November each earn a day."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=11,
        employer=EmployerProfile(
            headcount=Headcount(10), contractual_funds=frozenset({"sanarti"})
        ),
    )
    assert amounts(result, "sunday_holiday") == [Decimal("133.66")]


def test_fourth_october_is_not_a_contractual_holiday() -> None:
    """The art. 35 closed list omits the fourth of October."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=10,
        employer=EmployerProfile(
            headcount=Headcount(10), contractual_funds=frozenset({"sanarti"})
        ),
    )
    assert amounts(result, "sunday_holiday") == []
