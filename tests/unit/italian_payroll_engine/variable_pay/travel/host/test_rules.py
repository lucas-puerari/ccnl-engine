"""The integration of a trasferta up to the pay of the host province."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.host.rules import host_supplement
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_REMEDY = "Pay the indennità territoriale temporanea as an event of its own."
_AWAY = TravelAllowanceEvent(
    date(2026, 3, 2),
    3,
    outside_municipality=True,
    meals_lodging="both",
    overnight=True,
    worked_hours=Decimal(8),
    host_province="IT-MI",
)


def _terms(
    ccnl_id: str = "edilizia-ance",
    *,
    level: str | None = "3",
    province: str | None = "IT-LE",
    roles: frozenset[str] = frozenset(),
) -> TravelTerms:
    ccnl = load_ccnl(ccnl_id)
    assert ccnl.work_rules is not None
    return TravelTerms(
        ccnl.work_rules.travel_allowance,
        ccnl_id,
        category=WorkerCategory.OPERAIO,
        roles=roles,
        hourly=HourlyTerms(ccnl=ccnl, level_code=level, work_province=province),
    )


@pytest.mark.parametrize(
    ("daily", "pay"),
    [("0", "5.28"), ("0.76", "3.00"), ("1.76", "0.00"), ("10.14", "0.00")],
)
def test_the_gap_less_the_diaria(daily: str, pay: str) -> None:
    """1.50 at Milano less 1.280 at Lecce, 8 hours: 1.76 a day for 3 days."""
    assert host_supplement(_AWAY, _terms(), Decimal(daily)) == Decimal(pay)


def test_no_other_province_reads_nothing() -> None:
    """Not even the CCNL."""
    event = replace(_AWAY, host_province=None)
    assert host_supplement(event, None, Decimal(0)) == Decimal(0)


def test_a_role_that_absorbs_the_diaria() -> None:
    """The railway works: nothing, whatever is missing."""
    terms = _terms(roles=frozenset({"armamento_ferroviario"}))
    event = replace(_AWAY, worked_hours=None)
    assert host_supplement(event, terms, Decimal(0)) == Decimal(0)


@pytest.mark.parametrize(
    ("event", "terms", "message"),
    [
        (_AWAY, None, "no sourced rule on the pay of the host province"),
        (_AWAY, TravelTerms(None, "none"), "no sourced rule on the pay of the host"),
        (
            _AWAY,
            _terms("logistica-trasporto-confetra-viaggiante"),
            "no sourced rule on the pay of the host",
        ),
        (replace(_AWAY, worked_hours=None), _terms(), "state worked_hours, the hours"),
        (_AWAY, _terms(province=None), "'its' for level '3' in the province None"),
        (_AWAY, _terms(level="9"), "'its' for level '9' in the province IT-MI"),
        (_AWAY, _terms(level=None), "'its' for level '' in the province IT-MI"),
        (_AWAY, replace(_terms(), hourly=None), "for level '' in the province IT-MI"),
    ],
    ids=[
        "no_terms",
        "no_rules",
        "no_clause",
        "no_hours",
        "no_origin",
        "no_such_level",
        "level_unknown",
        "no_hourly_terms",
    ],
)
def test_what_is_missing_is_refused(
    event: TravelAllowanceEvent, terms: TravelTerms | None, message: str
) -> None:
    """The refusal names the fact and the way out."""
    if terms is not None:
        terms = replace(terms, legacy=False)
    with pytest.raises(MissingRuleError, match=message) as error:
        host_supplement(event, terms, Decimal(0))
    assert error.value.as_of == date(2026, 3, 2)
    assert error.value.feature == "travel_allowance"
    assert error.value.remediation == _REMEDY


def test_a_ccnl_without_provincial_tables() -> None:
    """No family, no amount."""
    terms = _terms()
    assert terms.hourly is not None
    other = replace(terms.hourly, ccnl=load_ccnl("commercio-confcommercio"))
    with pytest.raises(MissingRuleError, match="no amount of 'its'"):
        host_supplement(_AWAY, replace(terms, hourly=other), Decimal(0))


def test_a_missing_category_names_the_day_of_the_event() -> None:
    """A diaria of the operai alone needs the category stated."""
    terms = _terms()
    rules = present(terms.rules).model_copy(
        update={"by_category": {}, "host_element": "its"}
    )

    with pytest.raises(MissingRuleError, match="categories") as error:
        host_supplement(_AWAY, replace(terms, rules=rules, category=None), Decimal(0))

    assert error.value.as_of == _AWAY.event_date


def test_an_element_listed_after_others_is_still_read() -> None:
    """EVR: 0.32 at Milano less 0.22 at Lecce, 8 hours for 3 days."""
    terms = _terms()
    rules = present(terms.rules).model_copy(
        update={"host_element": "evr", "by_category": {}}
    )

    assert host_supplement(_AWAY, replace(terms, rules=rules), Decimal(0)) == Decimal(
        "2.40"
    )
