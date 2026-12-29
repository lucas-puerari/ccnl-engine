"""The premium of a worker with an element out of the TFR, in the TFR base.

Unionmeccanica-Confapi over 173: 1,730.00 are 10.00 an hour, an element of
173.00 is 1.00 more.  Eight hours of a holiday are paid with 55% more: 136.40,
124.00 without the element.  Eight elastic hours at 10% are 8.80 and 8.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.event.standard.handlers import _standard_event_gross
from italian_payroll_engine.events import AbsenceEvent, HolidayWorkEvent, OvertimeEvent
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.category.services import resolve_worked_event
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands
from italian_payroll_engine.working_time.tfr.policies import in_tfr_terms
from italian_payroll_engine.working_time.tfr.rules import TfrShare

_DAY = date(2026, 6, 2)
_CCNL = load_ccnl("metalmeccanico-confapi")


def _element(code: str, *, individual: bool = True, tfr: bool = False) -> Allowance:
    return Allowance.model_validate({
        "code": code,
        "description": "a",
        "monthly": {
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "value": "173.00"}
            ]
        },
        "individual": individual,
        "tfr_relevant": tfr,
    })


def _terms(*elements: Allowance) -> HourlyTerms:
    chain = MonthlyPayChain(
        base=Decimal(1730),
        seniority=Decimal(0),
        allowances=tuple((e, Decimal(173)) for e in elements),
    )
    return HourlyTerms(
        ccnl=_CCNL, level_code="4", chain=chain, pay_chain=chain, roles=frozenset()
    )


def _bands() -> CCNLOvertimeBands:
    supplements = present(present(_CCNL.work_rules).time_supplements)
    return CCNLOvertimeBands(supplements.overtime_bands)


_HOLIDAY = HolidayWorkEvent(_DAY, hours=Decimal(8), regular=True)
_ELASTIC = OvertimeEvent(
    _DAY, Decimal(8), kind=OvertimeKind.ELASTIC_PLACEMENT, non_occasional=True
)


@pytest.mark.parametrize(
    ("event", "paid", "included"),
    [(_HOLIDAY, "136.40", "124.00"), (_ELASTIC, "8.80", "8.00")],
    ids=["holiday", "elastic-hours"],
)
def test_the_premium_is_whole_and_its_tfr_without_the_element(
    event: HolidayWorkEvent | OvertimeEvent, paid: str, included: str
) -> None:
    """The worker is paid on the hour of 11.00, the TFR counts that of 10.00."""
    found = resolve_worked_event(event, _bands(), _terms(_element("ebm_element")))

    assert _standard_event_gross(found.event) + found.apart == Decimal(paid)
    assert found.tfr == TfrShare(included=Decimal(included))
    assert found.decisions


def test_an_element_of_the_tfr_stays_in_the_premium() -> None:
    """A superminimo the TFR counts: 136.40 in both."""
    terms = _terms(_element("superminimo", tfr=True))
    found = resolve_worked_event(_HOLIDAY, _bands(), terms)

    assert found.tfr == TfrShare(included=Decimal("136.40"))


def test_the_terms_lose_the_individual_elements_out_of_the_tfr_alone() -> None:
    """An allowance of the level and an element of the TFR stay."""
    level = _element("level", individual=False)
    kept = _element("superminimo", tfr=True)
    terms = _terms(level, _element("ebm_element"), kept)
    chain = present(in_tfr_terms(terms).chain)

    assert [a.code for a, _ in chain.allowances] == ["level", "superminimo"]
    assert chain.base == Decimal(1730)


def test_the_same_terms_without_such_an_element() -> None:
    """Nothing to take out: no second price of the event."""
    for terms in (_terms(), _terms(_element("superminimo", tfr=True)), HourlyTerms()):
        assert in_tfr_terms(terms) is terms


def test_an_absence_has_no_share() -> None:
    """Its deduction is the TFR rule of the absences, not of the premiums."""
    absence = AbsenceEvent(_DAY, Decimal(8), hourly_rate=Decimal(11))
    found = resolve_worked_event(absence, _bands(), _terms(_element("ebm_element")))

    assert found.tfr == TfrShare()
