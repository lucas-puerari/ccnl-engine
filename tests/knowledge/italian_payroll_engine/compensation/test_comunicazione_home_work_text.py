"""Area comunicazione: the home workers, signed text of 2018, art. 54 (pp. 48-49).

Point 5: the pay of the operai of the firm, by "una tariffa di cottimo pieno".  Point
6: a) the piecework yields "un guadagno minimo del 7%, oltre la normale retribuzione
prevista dal presente contratto per i lavoratori interni della stessa categoria"; b)
"una maggiorazione del 22%" in place of the gratifica natalizia, the ferie and the
holidays, "sull'ammontare complessivo della retribuzione globale percepita"; c) for
the TFR "7,4% da calcolarsi sulla retribuzione globale comprensiva delle maggiorazioni
di cui al punto a)", "accantonato mensilmente"; d) "3%" for machines, premises and
energy, on the pay "di cui al precedente punto 5".

By hand on 1,000.00 by the tariffs: 220.00, 30.00 and 74.00, less the 0.50% of L.
297/1982 on the 1,250.00 with contributions, 6.25: 67.75.  Level 4 in March 2026:
1,808.56 / 173 x 1.07 = 11.185891 an hour at least.  The minimum of INPS is 58.13 a
day (circ. 6/2026 par. 3.3).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.errors import InvalidInputError, OutOfScopeError
from italian_payroll_engine.events import (
    BonusEvent,
    LeaveBucket,
    LeaveTakenEvent,
    OvertimeEvent,
    OvertimeKind,
    TerminationTFREvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    TerminationCause,
    TfrFundBalance,
)
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.comunicazione_cases import (
    NO_FUND,
    artisan,
    issues,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_ROLE = frozenset({"lavorante_a_domicilio"})
_DAY = date(2026, 3, 10)


def _home(
    pay: str | None,
    hours: str | None = "80",
    *events: WorkEvent,
    days: int | None = 15,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    work = None
    if pay is not None:
        measured = None if hours is None else Decimal(hours)
        work = HomeWorkFacts(Decimal(pay), measured_hours=measured)
    facts = PeriodFacts(home_work=work, presence_days=days)
    return artisan(*events, roles=_ROLE, facts=facts, **worker)


def _pay(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.split("_2026")[0].removeprefix("allowance_"): i.amount
        for i in result.pay_items
        if i.item_id.startswith(("base_salary", "allowance", "tfr", "seniority"))
    }


def test_the_tariffs_and_the_percentages() -> None:
    """22% and 3% each month, 7.4% set aside on the tariffs alone."""
    assert _pay(_home("1000")) == {
        "base_salary": Decimal("1000.00"),
        "home_work_indirect": Decimal("220.00"),
        "home_work_expenses": Decimal("30.00"),
        "tfr": Decimal("67.75"),
    }


def test_the_tariffs_yield_seven_per_cent_more_than_inside() -> None:
    """120 hours are 1,342.31; the 22% and the 3% follow, the TFR is 99.33 - 8.39."""
    assert _pay(_home("1000", "120")) == {
        "base_salary": Decimal("1342.31"),
        "home_work_indirect": Decimal("295.31"),
        "home_work_expenses": Decimal("40.27"),
        "tfr": Decimal("90.94"),
    }


def test_the_seniority_adds_nothing_to_the_tariffs() -> None:
    """Point 5 b) lists the elements of a tariff, the scatti are not among them."""
    old = _home("1000", hired=date(2015, 1, 1))

    assert _pay(old) == _pay(_home("1000"))
    assert "seniority_unknown" not in issues(_home("1000", seniority=None))


def test_the_elements_in_place_of_the_funds() -> None:
    """30.00 and 25.00 whole, in the 22% and in the 3%, out of the 7.4%.

    1,055.00 x 22% and x 3%; the 0.50% is on the INPS base, 1,318.75 to the
    euro: 74.00 - 6.60.
    """
    result = _home("1000", funds=NO_FUND)

    assert _pay(result) == {
        "base_salary": Decimal("1000.00"),
        "ebna_element": Decimal("30.00"),
        "sanarti_element": Decimal("25.00"),
        "home_work_indirect": Decimal("232.10"),
        "home_work_expenses": Decimal("31.65"),
        "tfr": Decimal("67.40"),
    }
    assert "home_work_fund_elements" in issues(result)
    assert "home_work_fund_elements" not in issues(_home("1000"))


def test_a_month_without_work_pays_nothing() -> None:
    """Zero is an answer: no pay, no question on the hours or the days.

    Nor the elements of the funds, as for an inside worker absent all the month.
    """
    result = _home("0", None, days=None, funds=NO_FUND)

    assert result.period_gross == 0
    assert not issues(result) & {
        "home_work_pay_unknown",
        "home_work_hours_unknown",
        "inps_minimum_base_undetermined",
        "home_work_expenses_taxed",
    }


def test_what_the_run_asks() -> None:
    """The tariffs always; the hours for the 7%; the days under 26 x 58.13."""
    assert "home_work_pay_unknown" in issues(_home(None))
    assert _home(None, funds=NO_FUND).period_gross == 0
    assert "home_work_hours_unknown" in issues(_home("1000", None))
    assert "inps_minimum_base_undetermined" in issues(_home("1000", days=None))
    assert "inps_minimum_base_undetermined" not in issues(_home("1300", days=None))
    assert "paid_holiday_days_unknown" not in issues(_home("1000"))


def test_the_contributions_are_those_of_an_operaio_on_the_minimum_at_least() -> None:
    """9.19% and 0.15% of FSBA: on 1,250, then on 25 days, 1,453."""
    assert amounts(_home("1000"), "inps_employee") == [Decimal("116.76")]
    assert amounts(_home("1000", days=25), "inps_employee") == [Decimal("135.71")]


def test_the_refund_is_taxed_and_said() -> None:
    """The notice names the other reading and does not block."""
    result = _home("1000")
    (notice,) = (i for i in result.issues if i.code == "home_work_expenses_taxed")

    assert "30.00 would be out of both bases" in notice.message
    assert not notice.blocks


def test_no_thirteenth_and_no_leave_accrue() -> None:
    """The 22% stands for them, at the end of the employment too."""
    end = date(2026, 3, 31)
    period = EmploymentPeriod(date(2026, 1, 1), end, TerminationCause.RESIGNATION)
    result = _home("1000", employment_period=period)

    assert result.extra_months == ()
    assert result.leave_balances == ()
    assert result.period_gross == Decimal("1250.00")


def test_the_tfr_set_aside_is_paid_at_the_end() -> None:
    """1,000.00 of the years before, 3.01 of revaluation and the 67.75 of the month.

    January 2026: a twelfth of 1.5% and 75% of 100.4 x 1.214 / 121.5 - 1, 3.63 less
    the 17% of the tax.
    """
    end = date(2026, 1, 31)
    result = _home(
        "1000",
        "80",
        TerminationTFREvent(end),
        month=1,
        employment_period=EmploymentPeriod(
            date(2020, 1, 1), end, TerminationCause.RESIGNATION
        ),
        tfr_fund=TfrFundBalance(
            2025, Decimal(1000), revaluations=Decimal(100), advances=Decimal(0)
        ),
    )

    assert amounts(result, "2026-01-regular_evt0") == [Decimal("1070.76")]
    assert amounts(result, "tfr") == [Decimal("67.75")]


def test_the_run_of_the_thirteenth_is_refused() -> None:
    """The message names the percentage."""
    with pytest.raises(OutOfScopeError, match="a home worker no thirteenth") as raised:
        _home("0", month=12, run=PayrollRun.thirteenth(2026, 12))
    assert "home_work.indirect_share" in str(raised.value.remediation)


@pytest.mark.parametrize(
    ("event", "words"),
    [
        (LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(8)), "pay them twice"),
        (
            OvertimeEvent(_DAY, hours=Decimal(2), kind=OvertimeKind.WEEKDAY),
            "does not guess",
        ),
    ],
    ids=["ferie", "overtime"],
)
def test_what_a_home_worker_is_not_owed_is_refused(
    event: WorkEvent, words: str
) -> None:
    """Never paid twice, never guessed."""
    with pytest.raises(InvalidInputError, match=words):
        _home("1000", "80", event)


def test_a_bonus_is_paid() -> None:
    """It rests on no hour of the firm."""
    bonus = BonusEvent(_DAY, Decimal(100))
    assert _home("1000", "80", bonus).period_gross == Decimal("1350.00")


def test_the_facts_are_refused_for_an_inside_worker() -> None:
    """The role says who works at home."""
    facts = PeriodFacts(home_work=HomeWorkFacts(Decimal(1000)))
    with pytest.raises(InvalidInputError, match="does not pay as a home worker"):
        artisan(facts=facts)
