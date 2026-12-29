"""What a month wholly without pay leaves: the elements no quota counts.

The general rule: such a month owes nothing, the elements out of the daily
quota included.  One day paid, also a holiday on a day off, keeps them.  The
clauses that owe an element all the same are the exceptions of the data.
"""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.absence.month.rules import (
    month_pay,
    outside_tfr,
    whole_month_pay,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LodgingHeating,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    ServiceLodging,
    WorkerCategory,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_D = Decimal
_HIRED = date(2015, 1, 1)
_LOGISTICA = "logistica-trasporto-confetra"
_PORTIERI = "portieri-fabbricati-confedilizia"
_VENETO = "panificazione-artigianato-confartigianato"
_ELEMENT = load_ccnl("commercio-confcommercio").levels[0].fixed_allowances[0]


def _run(
    ccnl_id: str,
    level: str,
    *,
    month: int = 7,
    first: int = 1,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    roles: frozenset[str] = frozenset(),
    options: dict[str, str] | None = None,
    lodging: ServiceLodging | None = None,
    province: str | None = None,
) -> PeriodResult:
    """Return the run of a month without pay from its day ``first``.

    Returns:
        The regular run of 2026.
    """
    last = calendar.monthrange(2026, month)[1]
    days = [date(2026, month, d) for d in range(first, last + 1)]
    absence = AbsenceEvent(
        days[0],
        _D(8 * 22),
        end_date=days[-1],
        working_days=sum(d.weekday() < 5 for d in days),
        suspends_accrual=True,
        no_pay_due=True,
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            facts=PeriodFacts(events=(absence,), work_province=province),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                category=category,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=roles,
                service_lodging=lodging,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                legacy_section_applicable=False,
                options=options or {},
            ),
        )
    )
    assert isinstance(result, PeriodResult)
    return result


def _left(result: PeriodResult) -> Decimal:
    return result.period_gross - result.unpaid_absence_deduction


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    return _D(str(decision.inputs["base"]))


def test_a_month_without_pay_loses_the_element_no_quota_counts() -> None:
    """Logistica 3S: 2,124.32 and the 10.00 of the EDR of 2021, 2,134.32."""
    result = _run(_LOGISTICA, "3S")
    assert result.unpaid_absence_deduction == _D("2134.32")
    assert (_left(result), _tfr_base(result), result.period_net) == (_D(0),) * 3


def test_one_day_worked_keeps_the_element() -> None:
    """From 2 July: the quota of the 1st, 96.56, and the 10.00 of the EDR."""
    result = _run(_LOGISTICA, "3S", first=2)
    assert _left(result) == _D("106.56")


def test_a_holiday_paid_by_itself_keeps_the_element() -> None:
    """August: the 96.56 of Saturday 15 (art. 60) are pay of the month."""
    result = _run(_LOGISTICA, "3S", month=8)
    assert (_left(result), _tfr_base(result)) == (_D("106.56"), _D("106.56"))


def test_the_tfr_base_does_not_lose_what_it_never_had() -> None:
    """The cash allowance, 4% of the pay, is out of the TFR: the base is 0.

    With the whole deduction taken off it the base was 74.97 below zero.
    """
    result = _run(_LOGISTICA, "3S", roles=frozenset({"maneggio_denaro"}))
    assert result.unpaid_absence_deduction == _D("2219.29")
    assert (_left(result), _tfr_base(result)) == (_D(0), _D(0))


@pytest.mark.parametrize(
    ("ccnl_id", "level", "left"),
    [
        ("autoferrotranvieri-internavigatori", "100", "0"),
        ("marittimi-industria-armatoriale", "I", "0"),
        ("alimentari-pmi-unionalimentari", "Q", "0"),
        ("trasporto-aereo-assaeroporti", "9", "27.23"),
        ("contoterzismo-caiagromec", "6", "12.50"),
    ],
)
def test_only_the_elements_a_clause_owes_stay(
    ccnl_id: str, level: str, left: str
) -> None:
    """Assaeroporti owes its EDR, not the 10.00 for the washing of the DPI.

    Contoterzismo owes the twelfth of the 150.00 of ten years with the firm.
    """
    options = {"integrative_treatment": "company_agreement"}
    result = _run(
        ccnl_id,
        level,
        roles=frozenset({"lavaggio_dpi"} if "aereo" in ccnl_id else ()),
        options=options if ccnl_id.startswith("autoferro") else None,
    )
    assert (_left(result), _tfr_base(result)) == (_D(left), _D(left))


def test_a_quadro_loses_the_function_allowance() -> None:
    """Autorimesse Q2: the 51.00 the quota leaves out are not owed."""
    result = _run("autorimesse-ic35", "Q2", category=WorkerCategory.QUADRO)
    assert _left(result) == 0


@pytest.mark.parametrize(
    ("lodging", "left"),
    [
        (ServiceLodging(heating=LodgingHeating.SUBSTITUTE), "0"),
        (
            ServiceLodging(
                heating=LodgingHeating.SUBSTITUTE, heating_months=frozenset({3})
            ),
            "33.96",
        ),
        (
            ServiceLodging(
                heating=LodgingHeating.AUTONOMOUS,
                autonomous_heating_refund=_D(40),
            ),
            "40.00",
        ),
        (
            ServiceLodging(
                heating=LodgingHeating.CENTRAL,
                non_resident_rooms=4,
                energy_substitute=_D(9),
                heating_months=frozenset({3}),
            ),
            "33.96",
        ),
        (
            ServiceLodging(
                heating=LodgingHeating.CENTRAL, lodging_from=date(2026, 4, 1)
            ),
            "0",
        ),
    ],
)
def test_the_heating_of_the_lodging_stays(lodging: ServiceLodging, left: str) -> None:
    """Portieri, March: the rooms, the energy and the 123.31 before it go."""
    assert _left(_run(_PORTIERI, "A2", month=3, lodging=lodging)) == _D(left)


def test_a_territorial_element_is_not_deducted_twice() -> None:
    """Verona A2, February: the ERT is 16.42 x 2 / 26 = 1.26 after 24 days.

    Its days are taken off by its own divisor: the month deducts the rest,
    1.26 and not 16.42, and leaves nothing.  The clause pays it "per le ore
    effettivamente lavorate"; the 26 is of the engine.
    """
    result = _run(_VENETO, "A2", month=2, province="IT-VR")
    (ert,) = [i for i in result.pay_items if i.item_id.startswith("allowance_ert")]
    assert ert.amount == _D("1.26")
    assert _left(result) == _D(0)


def _element(code: str, **flags: bool) -> Allowance:
    return Allowance.model_validate(_ELEMENT.model_dump() | {"code": code} | flags)


def _terms(*, holiday_paid: bool = False) -> HourlyTerms:
    out = {"absence_relevant": False}
    chain = MonthlyPayChain(
        base=_D("1000.00"),
        seniority=_D("100.00"),
        allowances=(
            (_element("IN"), _D("1.00")),
            (_element("IN_NO_TFR", tfr_relevant=False), _D("2.00")),
            (_element("OUT", **out), _D("4.00")),
            (_element("OUT_NO_TFR", **out, tfr_relevant=False), _D("8.00")),
            (_element("OWED", **out, owed_without_pay=True), _D("16.00")),
            (
                _element("OWED_NO_TFR", **out, owed_without_pay=True).model_copy(
                    update={"tfr_relevant": False}
                ),
                _D("32.00"),
            ),
            (_element("KIND", in_kind=True), _D("64.00")),
        ),
    )
    return HourlyTerms(pay_chain=chain, holiday_paid=holiday_paid)


def test_the_pay_lost_holds_all_but_what_is_owed() -> None:
    """1,100 + 1 + 2 + 4 + 8 = 1,115.00, of which 2 + 8 out of the TFR."""
    terms = _terms()
    assert whole_month_pay(terms) == _D("1115.00")
    assert outside_tfr(terms) == _D("10.00")
    assert month_pay(terms) == _D("1103.00")


def test_with_a_holiday_paid_the_pay_lost_is_the_pay_of_the_quotas() -> None:
    """1,100 + 1 + 2 = 1,103.00, of which 2 out of the TFR."""
    terms = _terms(holiday_paid=True)
    assert whole_month_pay(terms) == month_pay(terms) == _D("1103.00")
    assert outside_tfr(terms) == _D("2.00")


def test_a_run_without_pay_loses_nothing() -> None:
    """Terms without a pay chain."""
    assert whole_month_pay(HourlyTerms()) == outside_tfr(HourlyTerms()) == _D(0)


def test_only_an_element_out_of_the_quotas_can_be_owed_without_pay() -> None:
    """An element the days of absence reduce cannot survive all of them."""
    with pytest.raises(
        ValueError, match=r"allowance X: owed_without_pay needs no absence_relevant "
    ):
        _element("X", owed_without_pay=True)
