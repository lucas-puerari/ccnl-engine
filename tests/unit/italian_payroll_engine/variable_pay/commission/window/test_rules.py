"""Which stated average of the commissions each institute of a worker reads."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.commission.window.rules import (
    Window,
    check_commission,
    commission_worker,
    field_of,
    month_commissions,
    notice_only_average,
    reads_average_only,
    role_leave_average,
    suspension_average,
    window_amount,
)
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commercio_commission_averages_text as text,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_COMMERCIO = load_ccnl("commercio-confcommercio")
_COOPERATIVE = load_ccnl("alimentaristi-cooperative-e016")
_HOSPITALS = load_ccnl("sanita-privata-aiop-aris")
_BARE = _COMMERCIO.model_copy(update={"work_rules": None})
_VP = frozenset({"viaggiatore_piazzista"})
_ALL = CommissionFacts(
    twelve_month_average=Decimal(1),
    year_average=Decimal(2),
    leave_amount=Decimal(3),
    notice_average=Decimal(4),
    half_year_average=Decimal(5),
)


def _request(
    level: str = "4",
    facts: CommissionFacts | None = None,
    events: tuple[object, ...] = (),
    roles: frozenset[str] | None = None,
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(level_code=level, commission=facts, events=events, roles=roles),
    )


def _sales(amount: str) -> BonusEvent:
    return BonusEvent(text._SALES.event_date, Decimal(amount), kind="commission")


_BONUS = BonusEvent(text._SALES.event_date, Decimal(9), kind="bonus")


@pytest.mark.parametrize(
    ("window", "level_4", "sales_operator"),
    [
        (Window.THIRTEENTH, "2", "1"),
        (Window.FOURTEENTH, "1", "1"),
        (Window.LEAVE, "3", "1"),
        (Window.NOTICE, "4", "1"),
        (Window.OVERTIME, "5", "1"),
        (Window.OTHER, "1", "1"),
    ],
)
def test_each_institute_reads_its_window(
    window: Window, level_4: str, sales_operator: str
) -> None:
    """Level 4 by the articles, OV1 the twelve months of protocol art. 15."""
    for level, amount in (("4", level_4), ("OV1", sales_operator)):
        request = _request(level, _ALL)
        assert window_amount(_COMMERCIO, request, window) == Decimal(amount)


@pytest.mark.parametrize(
    ("window", "field"),
    [
        (Window.THIRTEENTH, "year_average"),
        (Window.FOURTEENTH, "year_average"),
        (Window.LEAVE, "year_average"),
        (Window.NOTICE, None),
        (Window.OVERTIME, None),
        (Window.OTHER, None),
    ],
)
def test_only_the_producers_floor_institutes_read_the_annual_average(
    window: Window, field: str | None
) -> None:
    """ASSIV art. 34: annual commissions cover the extra months and ferie only."""
    slug = "vigilanza-privata-assiv"
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 12),
        payment_date=date(2026, 12, 18),
        ccnl_id=slug,
        level_code="4",
        roles=frozenset({"produttore_esattore"}),
        commission=CommissionFacts(
            year_average=Decimal(1700), twelve_month_average=Decimal(650)
        ),
    )
    ccnl = load_ccnl(slug)

    assert field_of(ccnl, request, window) == field
    assert window_amount(ccnl, request, window) == (
        Decimal(1700) if field else Decimal(0)
    )


def test_an_unstated_average_is_none_and_no_commissions_zero() -> None:
    """None asks for the fact; a worker without commissions holds zero."""
    thirteenth = Window.THIRTEENTH
    stated = _request(facts=CommissionFacts(twelve_month_average=Decimal(1)))
    assert window_amount(_COMMERCIO, stated, thirteenth) is None
    assert window_amount(_COMMERCIO, _request("OV2"), thirteenth) is None
    assert field_of(_COMMERCIO, _request(), thirteenth) is None
    assert window_amount(_COMMERCIO, _request(), thirteenth) == 0


def test_who_is_paid_by_commission() -> None:
    """The object stated, a commission in the month, or an OV level."""
    assert not commission_worker(_COMMERCIO, _request())
    assert not commission_worker(_COMMERCIO, _request(events=(_BONUS,)))
    assert commission_worker(_COMMERCIO, _request(events=(_sales("0.01"),)))
    assert commission_worker(_COMMERCIO, _request(facts=CommissionFacts()))
    assert commission_worker(_COMMERCIO, _request("OV1"))
    for ccnl in (_BARE, _COOPERATIVE):
        assert not commission_worker(ccnl, _request("OV1", _ALL))
        assert not reads_average_only(ccnl, "OV1")


def test_the_commissions_of_the_month_add_up() -> None:
    """10 and 5.50; another bonus and another event are left out."""
    events = (_sales("10"), _BONUS, object(), _sales("5.50"))
    assert month_commissions(_request(events=events)) == Decimal("15.50")


@pytest.mark.parametrize(
    ("ccnl", "level", "roles", "window", "field"),
    [
        (_COOPERATIVE, "2", _VP, Window.THIRTEENTH, "twelve_month_average"),
        (_COOPERATIVE, "2", _VP, Window.FOURTEENTH, None),
        (_COOPERATIVE, "2", frozenset(), Window.THIRTEENTH, None),
        (_COOPERATIVE, "2", None, Window.THIRTEENTH, None),
        (_COOPERATIVE, "1", _VP, Window.THIRTEENTH, None),
        (_BARE, "4", None, Window.THIRTEENTH, None),
    ],
    ids=["vp", "fourteenth", "no-role", "unstated-role", "level", "no-rules"],
)
@pytest.mark.census("alimentaristi-cooperative-e016")
def test_the_viaggiatore_reads_the_average_in_the_tredicesima_only(
    ccnl: CCNL,
    level: str,
    roles: frozenset[str] | None,
    window: Window,
    field: str | None,
) -> None:
    """Protocollo V.P. art. 2, by level, role and extra month."""
    assert field_of(ccnl, _request(level, roles=roles), window) == field


def test_a_clause_without_a_role_holds_for_the_whole_level() -> None:
    """With no role in the clause the level is enough."""
    work = _COOPERATIVE.work_rules
    assert work is not None
    assert work.commission_levels is not None
    levels = work.commission_levels.model_copy(update={"role": None})
    changed = work.model_copy(update={"commission_levels": levels})
    ccnl = _COOPERATIVE.model_copy(update={"work_rules": changed})
    assert field_of(ccnl, _request("2"), Window.THIRTEENTH) == "twelve_month_average"


@pytest.mark.parametrize(
    ("ccnl", "request_", "field"),
    [
        (_COMMERCIO, _request("OV1", CommissionFacts(leave_amount=Decimal(0))), None),
        (
            _COOPERATIVE,
            _request("2", CommissionFacts(twelve_month_average=Decimal(1))),
            "twelve_month_average",
        ),
        (
            _COOPERATIVE,
            _request("2", CommissionFacts(year_average=Decimal(1)), roles=_VP),
            "year_average",
        ),
    ],
    ids=["ferie-of-OV1", "not-a-vp", "year-of-a-vp"],
)
def test_an_amount_no_clause_reads_is_refused(
    ccnl: CCNL, request_: PeriodCalculationRequest, field: str | None
) -> None:
    """The error names the field, the CCNL and the level."""
    field = field or "leave_amount"
    with pytest.raises(InvalidInputError) as raised:
        check_commission(ccnl, request_)
    assert raised.value.field == f"CommissionFacts.{field}"
    assert raised.value.feature == "sales_commission"
    assert str(raised.value).startswith(
        f"no clause of {ccnl.meta.ccnl_id} reads CommissionFacts.{field} for a "
        f"worker of level {request_.level_code}"
    )


def test_the_amounts_a_clause_reads_are_accepted() -> None:
    """Every field at level 4, the average at OV1 and of a V.P., none at all."""
    average = CommissionFacts(twelve_month_average=Decimal(1), fixed_part=Decimal(1))
    check_commission(_COMMERCIO, _request("4", _ALL))
    check_commission(_COMMERCIO, _request("OV1", average))
    check_commission(_COOPERATIVE, _request("2", average, roles=_VP))
    check_commission(_BARE, _request())


@pytest.mark.parametrize("name", list(CommissionFacts.__dataclass_fields__))
def test_a_negative_amount_is_refused(name: str) -> None:
    """Zero is none; a negative amount is an error on its field."""
    assert getattr(CommissionFacts(**{name: Decimal(0)}), name) == 0
    with pytest.raises(InvalidInputError) as raised:
        CommissionFacts(**{name: Decimal("-0.01")})
    assert raised.value.field == f"CommissionFacts.{name}"


@pytest.mark.parametrize(
    ("ccnl", "request_", "average"),
    [
        (_COMMERCIO, _request("4", _ALL), Decimal(1)),
        (_COMMERCIO, _request("OV1"), None),
        (_COMMERCIO, _request(), Decimal(0)),
        (_COOPERATIVE, _request("2", _ALL, roles=_VP), Decimal(1)),
        (_COOPERATIVE, _request("3", CommissionFacts(), roles=_VP), None),
        (_COOPERATIVE, _request("2", roles=_VP), None),
        (_COOPERATIVE, _request("2"), Decimal(0)),
        (_COOPERATIVE, _request("1", roles=_VP), Decimal(0)),
        (_BARE, _request("4"), Decimal(0)),
    ],
    ids=[
        "level-4",
        "unstated-OV1",
        "no-commissions",
        "vp",
        "vp-without-the-average",
        "vp-without-facts",
        "not-a-vp",
        "vp-of-another-level",
        "no-rules",
    ],
)
def test_the_tfr_of_a_suspension_reads_the_twelve_months(
    ccnl: CCNL, request_: PeriodCalculationRequest, average: Decimal | None
) -> None:
    """Art. 2120 c. 3 c.c., whatever the CCNL pays in the absence."""
    assert suspension_average(ccnl, request_) == average


_CHIMICA = load_ccnl("chimica-farmaceutica-federchimica")
_SALES = frozenset({"operatore_vendita"})
_HUNDRED = CommissionFacts(twelve_month_average=Decimal(100))


@pytest.mark.census("chimica-farmaceutica-federchimica")
@pytest.mark.parametrize(
    ("ccnl", "request_", "average"),
    [
        (_CHIMICA, _request("D1", _HUNDRED, roles=_SALES), "100"),
        (_CHIMICA, _request("D1", roles=_SALES), "0"),
        (_CHIMICA, _request("D1", _HUNDRED), "0"),
        (_COOPERATIVE, _request("2", _HUNDRED, roles=_VP), "0"),
        (_COMMERCIO, _request("4", _ALL), "0"),
    ],
    ids=["role", "unstated", "no-role", "thirteenth-only", "level"],
)
def test_the_ferie_of_a_role(
    ccnl: CCNL, request_: PeriodCalculationRequest, average: str
) -> None:
    """Chimica, Appendix 3 art. 31 point 1; a level of Commercio reads its own."""
    assert role_leave_average(ccnl, request_) == Decimal(average)


def test_the_ferie_alone_read_the_average() -> None:
    """A clause on the ferie only: the average is no amount to refuse."""
    work = _CHIMICA.work_rules
    assert work is not None
    assert work.commission_levels is not None
    levels = work.commission_levels.model_copy(update={"runs": ("leave",)})
    changed = work.model_copy(update={"commission_levels": levels})
    ccnl = _CHIMICA.model_copy(update={"work_rules": changed})
    request = _request("D1", _HUNDRED, roles=_SALES)
    check_commission(ccnl, request)
    assert field_of(ccnl, request, Window.LEAVE) == "twelve_month_average"
    assert field_of(ccnl, request, Window.THIRTEENTH) is None


def test_the_flat_mission_rate_is_read_for_the_role_the_clause_names() -> None:
    """ABI art. 51 c. 4: 40% of the flat missions of the 1999 ACRI cohort."""
    facts = CommissionFacts(flat_mission_monthly=Decimal(100))
    request = _request("3A1", facts, roles=frozenset({"acri_1999"}))

    check_commission(load_ccnl("bancari-abi"), request)


def test_the_flat_mission_rate_is_refused_without_the_role() -> None:
    """No clause reads it for another 3A1."""
    facts = CommissionFacts(flat_mission_monthly=Decimal(100))

    with pytest.raises(InvalidInputError) as raised:
        check_commission(load_ccnl("bancari-abi"), _request("3A1", facts))

    assert raised.value.field == "CommissionFacts.flat_mission_monthly"


@pytest.mark.census("sanita-privata-aiop-aris")
def test_the_clause_on_the_notice_reads_its_average_alone() -> None:
    """Sanità privata art. 72: no other institute, and no commission worker."""
    stated = _request("C", CommissionFacts(notice_average=Decimal("37.50")))
    assert field_of(_HOSPITALS, stated, Window.NOTICE) == "notice_average"
    assert all(
        field_of(_HOSPITALS, stated, window) is None
        for window in Window
        if window is not Window.NOTICE
    )
    assert not commission_worker(_HOSPITALS, stated)
    check_commission(_HOSPITALS, stated)
    with pytest.raises(InvalidInputError, match=r"CommissionFacts\.leave_amount"):
        check_commission(_HOSPITALS, _request("C", _leave()))


def _leave() -> CommissionFacts:
    return CommissionFacts(leave_amount=Decimal(1))


@pytest.mark.census("sanita-privata-aiop-aris")
def test_the_average_only_the_notice_holds() -> None:
    """Unknown without the amount; zero where the extra months hold it too."""
    facts = CommissionFacts(notice_average=Decimal(4))
    assert notice_only_average(_HOSPITALS, _request("C", facts)) == Decimal(4)
    assert notice_only_average(_HOSPITALS, _request("C")) is None
    assert notice_only_average(_COMMERCIO, _request("4", facts)) == 0
    assert notice_only_average(_COMMERCIO, _request("4")) == 0
    assert notice_only_average(_BARE, _request("4")) == 0
    metal = load_ccnl("metalmeccanico-confapi")
    assert not commission_worker(metal, _request("C2", facts))
    assert notice_only_average(metal, _request("C2", facts)) == 0
    assert notice_only_average(metal, _request("C2")) == 0
