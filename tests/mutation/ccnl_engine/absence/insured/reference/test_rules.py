"""The injury of a florovivaista on the contractual wage of 1 February.

Area 2: 8.09101 x 169 = 1,367.38 a month, 52.59 a day; from 1 June 2026
8.50259 x 169 = 1,436.94.  The month is 1,401.46 with three increments.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.absence.insured.reference.rules import WAGE_UNKNOWN, on_february_wage
from ccnl_engine.absence.insured.rules import MonthPay
from ccnl_engine.absence.insured.services import InsuredTerms
from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.decision.models import CalculationStatus, IssueCause
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.period.services import bundled_repository
from ccnl_engine.sickness.term.rules import DailyQuota
from tests.knowledge.ccnl_engine.employment.agri_builders import (
    AGRI,
    FLOWERS,
    PART_TIME,
    agri_run,
    posted,
    provincial,
)

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult
    from ccnl_engine.absence.insured.injury_models import InjuryRules

D = Decimal
_YEAR = 2026
_EVENT = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 31))


def _rules() -> InjuryRules:
    work = load_ccnl(AGRI).work_rules
    assert work is not None
    rules = work.subsector_rules[FLOWERS].injury_rules
    assert rules is not None
    return rules


def _pay(base: str, seniority: str = "0") -> MonthPay:
    return MonthPay(
        chain=MonthlyPayChain(D(base), D(seniority), ()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, D(26)),
        extra_months=2,
        employee_rate=D(0),
    )


def _terms(
    february: str | None, pay: MonthPay | None, part_time: Decimal | None = None
) -> InsuredTerms:
    return InsuredTerms(
        employed=None,
        pay=pay,
        rates=bundled_repository().load_insured_absence_rates(),
        rules=None,
        hourly_divisor=D(169),
        weekly_hours=D(39),
        permanent=True,
        apprentice=False,
        rule="r",
        rule_version="1",
        part_time=part_time,
        february_pay=None if february is None else D(february),
    )


def _rates(rules: InjuryRules | None) -> list[Decimal]:
    assert rules is not None
    return [b.rate for b in rules.integration_bands]


def test_the_bands_are_the_share_of_the_wage_of_february() -> None:
    """1,300 / 26 = 50 of the 65 a day the month pays."""
    terms = _terms("1300", _pay("1430", "260"))
    rules, issues = on_february_wage(_rules(), terms, _EVENT, _YEAR)
    assert (_rates(rules), issues) == ([D(50) * 26 / D(1690), D(0)], ())


def test_the_wage_of_a_part_time_worker() -> None:
    """Half of the 50 a day; a whole wage the event states is not cut again."""
    terms = _terms("1300", _pay("650"), D("0.5"))
    rules, _ = on_february_wage(_rules(), terms, _EVENT, _YEAR)
    assert _rates(rules) == [D(1), D(0)]
    stated = replace(_EVENT, contractual_wage_by_year={_YEAR: D("12.5")})
    rules, _ = on_february_wage(_rules(), terms, stated, _YEAR)
    assert _rates(rules) == [D("0.5"), D(0)]


def test_the_wage_the_event_states_for_the_year() -> None:
    """The one of another year is not read."""
    terms = _terms("1300", _pay("1300"))
    stated = replace(_EVENT, contractual_wage_by_year={_YEAR: D(40), 2027: D(45)})
    for year, rate in ((_YEAR, D("0.8")), (2027, D("0.9")), (2028, D(1))):
        rules, issues = on_february_wage(_rules(), terms, stated, year)
        assert (_rates(rules), issues) == ([rate, D(0)], ())


def test_a_wage_not_known_is_that_of_the_month() -> None:
    """The contractual pay of the run, without the increments, and it is asked for."""
    terms = _terms(None, _pay("1300", "130"))
    rules, (issue,) = on_february_wage(_rules(), terms, _EVENT, _YEAR)
    assert _rates(rules) == [D(50) * 26 / D(1430), D(0)]
    assert issue.code == WAGE_UNKNOWN == "injury_reference_wage_unknown"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == "workplace_injury"
    assert (issue.cause, issue.fact) == (IssueCause.FACT, "contractual_wage_by_year")
    assert issue.message == (
        "the CCNL tops the injury up to the contractual daily wage of 1 February of "
        "the year: state WorkInjuryEvent.contractual_wage_by_year, or the provincial "
        "element in force on that day; the wage of the month is used meanwhile"
    )


def test_the_wage_is_not_asked_for_without_a_top_up() -> None:
    """The law alone needs none."""
    law = _rules().model_copy(update={"integration_bands": ()})
    rules, issues = on_february_wage(law, _terms(None, _pay("1300")), _EVENT, _YEAR)
    assert (_rates(rules), issues) == ([], ())


def test_what_the_clause_does_not_touch() -> None:
    """No rules, a top-up on the pay of the month, no monthly pay."""
    terms = _terms("1300", _pay("1430"))
    apart = _rules().model_copy(update={"february_wage": False})
    assert on_february_wage(None, terms, _EVENT, _YEAR) == (None, ())
    assert on_february_wage(apart, terms, _EVENT, _YEAR) == (apart, ())
    for pay in (None, _pay("0")):
        same = on_february_wage(_rules(), _terms("1300", pay), _EVENT, _YEAR)
        assert same == (_rules(), ())


def _top_up(result: PeriodResult) -> tuple[Decimal, list[str]]:
    codes = [i.code for i in result.issues if i.code == WAGE_UNKNOWN]
    return posted(result)["evt0_intg"], codes


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_top_up_of_the_month() -> None:
    """March, June after the rise, part time and a contratto provinciale.

    March: 52.59 x 22 = 1,156.98 less the 980.90 of INAIL.  June keeps the wage of
    February, 21 days, though the month is paid with the new table.
    """
    june = WorkInjuryEvent(date(2026, 6, 2), date(2026, 6, 30))
    since = provincial("100", date(2026, 6, 1))
    runs = [
        agri_run(_EVENT, sector=FLOWERS),
        agri_run(june, sector=FLOWERS, month=6),
        agri_run(_EVENT, sector=FLOWERS, **PART_TIME),
        agri_run(_EVENT, sector=FLOWERS, element=provincial("100")),
        agri_run(june, sector=FLOWERS, month=6, element=since),
    ]
    assert [_top_up(r) for r in runs] == [
        (D("176.08"), []),
        (D("114.29"), []),
        (D("108.29"), []),
        (D("190.57"), []),
        (D("183.90"), [WAGE_UNKNOWN]),
    ]
