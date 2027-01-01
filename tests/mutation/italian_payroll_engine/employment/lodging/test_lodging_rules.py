"""The Portieri service lodging in a run (art. 119, art. 134 c. 3-4).

A2 in March 2026: Tabella A-bis prints the conventional TFR values 19.34
(alloggio), 1.72 (energia) and 1.72 (riscaldamento), 22.78 a month, which
enter the TFR base only; no on-call duty.  The fringe benefit of art. 51 c. 4
lett. c TUIR is 30% of rendita plus employer expenses less rent, over 12.
"""

from dataclasses import replace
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
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.lodging.rules import _month_share
from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    LodgingHeating,
    Permanent,
    SeniorityFact,
    SenioritySource,
    ServiceLodging,
)
from italian_payroll_engine.period.results import PeriodResult

_CCNL = "portieri-fabbricati-confedilizia"
_STATED = ServiceLodging(
    heating=LodgingHeating.CENTRAL,
    cadastral_income=Decimal(600),
    employer_expenses=Decimal(1200),
)


def _run(
    level: str = "A2",
    lodging: ServiceLodging | None = None,
    run: PayrollRun | None = None,
    hired: date = date(2026, 1, 1),
    events: tuple[NightShiftEvent, ...] = (),
) -> PeriodResult:
    payroll = run or PayrollRun.regular(year=2026, month=3)
    # A rest day in place of the pay of 19 March, a former festivity.
    joseph = run is None and hired <= date(2026, 3, 19)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=payroll,
            payment_date=date(2026, payroll.month, 20),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                service_lodging=lodging,
                roles=frozenset(),
                assigned_tasks={"on_call": Decimal(0)} if level == "A2" else {},
            ),
            employer=EmployerProfile(headcount=Headcount(1), patron_saint_day="06-24"),
            facts=PeriodFacts(
                events=events, holidays_as_permit=("03-19",) if joseph else ()
            ),
        )
    )


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [item.amount for item in result.pay_items if item.kind == kind]


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    return Decimal(str(decision.inputs["base"]))


def _inps_base(result: PeriodResult) -> Decimal:
    (decision,) = [d for d in result.decisions if d.capability == "inps_employee"]
    return Decimal(str(decision.inputs["actual_base"]))


def _codes(result: PeriodResult) -> set[str]:
    return {issue.code for issue in result.issues}


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(
    ("lodging", "added"),
    [
        (None, Decimal("22.78")),
        (_STATED, Decimal("22.78")),
        (ServiceLodging(heating=LodgingHeating.SUBSTITUTE), Decimal("21.06")),
        (ServiceLodging(heating=LodgingHeating.AUTONOMOUS), Decimal("21.06")),
    ],
)
def test_tfr_base_adds_the_conventional_values(
    lodging: ServiceLodging | None, added: Decimal
) -> None:
    """The heating value stays only with a central system (art. 134 c. 4)."""
    assert _tfr_base(_run("A2", lodging)) - _tfr_base(_run("A1")) == added


def test_lodging_values_are_not_paid() -> None:
    """No cash line, no INPS: the A2 gross equals the A1 gross."""
    a2, a1 = _run("A2", _STATED), _run("A1")
    assert _items(a2, "fixed_allowance_earning") == []
    assert _inps_base(a2) == _inps_base(a1) == Decimal("1240.42")


def test_tredicesima_does_not_pay_the_lodging() -> None:
    """The December extra month pays the salary alone, nothing in kind."""
    result = _run("A2", None, PayrollRun.thirteenth(year=2026, payment_month=12))
    assert _items(result, "fixed_allowance_earning") == []
    assert _tfr_base(result) == _tfr_base(
        _run("A1", None, PayrollRun.thirteenth(year=2026, payment_month=12))
    )


def test_stated_lodging_adds_its_fringe_benefit() -> None:
    """(600 + 1200) x 30% / 12 = 45.00, within the threshold: untaxed."""
    result = _run("A2", _STATED)
    assert _items(result, "fringe_benefit_item") == [Decimal("45.00")]
    assert "service_lodging_fringe_unstated" not in _codes(result)


def test_fringe_above_the_threshold_enters_the_bases() -> None:
    """A rendita of 40000 gives 1000.50 a month, above the 1000 threshold.

    Art. 51 c. 3 TUIR: above the threshold the whole value is taxed.
    """
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL,
        cadastral_income=Decimal(40000),
        employer_expenses=Decimal(20),
    )
    result, plain = _run("A2", lodging), _run("A2", _STATED)
    assert _items(result, "fringe_benefit_item") == [Decimal("1000.50")]
    assert _inps_base(result) - _inps_base(plain) == Decimal("1000.50")


def test_fringe_is_prorated_in_the_hire_month() -> None:
    """Hired on 17 March: 15 of 31 days of 45.00 = 21.77."""
    result = _run("A2", _STATED, hired=date(2026, 3, 17))
    assert _items(result, "fringe_benefit_item") == [Decimal("21.77")]


@pytest.mark.parametrize(
    "lodging",
    [None, ServiceLodging(heating=LodgingHeating.CENTRAL, cadastral_income=Decimal(1))],
)
def test_unstated_value_is_a_notice_that_does_not_block(
    lodging: ServiceLodging | None,
) -> None:
    """No fringe, a provisional notice naming the fact, no new blocker."""
    result = _run("A2", lodging)
    (notice,) = [n for n in result.notices if n.fact == "service_lodging"]
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.code == "service_lodging_fringe_unstated"
    assert notice.capability == "fringe_benefit"
    assert ("central" in notice.message) is (lodging is None)
    assert _items(result, "fringe_benefit_item") == []
    assert {b.code for b in result.blockers} == {b.code for b in _run("A1").blockers}


def test_level_without_lodging_has_no_notice_and_no_fringe() -> None:
    """A1 has no service lodging: a stated one is ignored."""
    result = _run("A1", _STATED)
    assert "service_lodging_fringe_unstated" not in _codes(result)
    assert _items(result, "fringe_benefit_item") == []


def test_extra_month_has_no_notice_and_no_fringe() -> None:
    """Only a regular run adds the monthly fringe or names the fact."""
    december = PayrollRun.thirteenth(year=2026, payment_month=12)
    for lodging in (None, _STATED):
        result = _run("A2", lodging, december)
        assert "service_lodging_fringe_unstated" not in _codes(result)
        assert _items(result, "fringe_benefit_item") == []


@pytest.mark.parametrize(
    ("period", "share"),
    [
        (None, Decimal(1)),
        (EmploymentPeriod(date(2026, 1, 1)), Decimal(1)),
        (EmploymentPeriod(date(2026, 2, 15)), Decimal(14) / Decimal(28)),
        (
            EmploymentPeriod(date(2026, 1, 1), ended_on=date(2026, 2, 7)),
            Decimal(7) / Decimal(28),
        ),
        (
            EmploymentPeriod(date(2026, 2, 3), ended_on=date(2026, 2, 3)),
            Decimal(1) / Decimal(28),
        ),
        (EmploymentPeriod(date(2026, 1, 1), ended_on=date(2026, 1, 20)), Decimal(0)),
    ],
    ids=[
        "none",
        "from-before",
        "from-the-15th",
        "to-the-7th",
        "one-day",
        "ended-before",
    ],
)
def test_month_share_counts_the_days_employed(
    period: EmploymentPeriod | None, share: Decimal
) -> None:
    """February 2026: the calendar days employed over 28."""
    assert _month_share(period, 2026, 2) == share


def _cash(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id.rsplit("_", 1)[0]: item.amount
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning"
    }


def _notice_codes(result: PeriodResult) -> set[str]:
    return {n.code for n in result.notices}


_WINTER = frozenset({1, 2, 3, 11, 12})


@pytest.mark.census("portieri-fabbricati-confedilizia")
def test_heating_substitute_is_paid_in_the_heating_months() -> None:
    """March in the period: 33.96, in the TFR instead of the 1.72 value."""
    lodging = replace(
        _STATED, heating=LodgingHeating.SUBSTITUTE, heating_months=_WINTER
    )
    result = _run("A2", lodging)
    assert list(_cash(result).values()) == [Decimal("33.96")]
    assert _tfr_base(result) - _tfr_base(_run("A1")) == Decimal("55.02")


def test_heating_substitute_is_not_paid_out_of_the_period() -> None:
    """July: nothing, and no notice once the months are stated."""
    lodging = replace(
        _STATED, heating=LodgingHeating.SUBSTITUTE, heating_months=_WINTER
    )
    result = _run("A2", lodging, PayrollRun.regular(2026, 7))
    assert _cash(result) == {}
    assert _notice_codes(result) == set()


def test_heating_substitute_without_months_is_a_notice() -> None:
    """Unheated lodging, no months: nothing paid, a notice."""
    result = _run("A2", replace(_STATED, heating=LodgingHeating.SUBSTITUTE))
    assert _cash(result) == {}
    assert _notice_codes(result) == {"service_lodging_heating_months_unstated"}


def test_the_amount_notices_name_the_base_salary() -> None:
    """Only the fringe notice names the fringe benefit; the amounts the salary."""
    result = _run("A2", replace(_STATED, heating=LodgingHeating.SUBSTITUTE))
    capabilities = {n.capability for n in result.notices if n.fact == "service_lodging"}
    assert capabilities == {"base_salary"}


def test_december_extra_month_includes_the_heating_substitute() -> None:
    """A December in the period: the tredicesima pays 33.96 with the salary."""
    lodging = replace(
        _STATED, heating=LodgingHeating.SUBSTITUTE, heating_months=_WINTER
    )
    result = _run("A2", lodging, PayrollRun.thirteenth(year=2026, payment_month=12))
    assert list(_cash(result).values()) == [Decimal("33.96")]


def test_autonomous_refund_is_pay_out_of_the_tfr_and_the_extra_month() -> None:
    """A refund of 40.00: paid, not in the TFR, not in the tredicesima."""
    lodging = replace(
        _STATED,
        heating=LodgingHeating.AUTONOMOUS,
        autonomous_heating_refund=Decimal(40),
    )
    result = _run("A2", lodging)
    assert list(_cash(result).values()) == [Decimal("40.00")]
    assert _tfr_base(result) - _tfr_base(_run("A1")) == Decimal("21.06")
    december = _run("A2", lodging, PayrollRun.thirteenth(year=2026, payment_month=12))
    assert _cash(december) == {}


def test_autonomous_heating_without_refund_is_a_notice() -> None:
    """No refund stated: nothing paid, a notice."""
    result = _run("A2", replace(_STATED, heating=LodgingHeating.AUTONOMOUS))
    assert _notice_codes(result) == {"service_lodging_heating_refund_unstated"}


@pytest.mark.census("portieri-fabbricati-confedilizia")
def test_lodging_taken_mid_month_pays_the_housing_substitute_before() -> None:
    """From 17 March: 16/31 of 123.31 = 63.64, 15/31 of the values in kind."""
    result = _run("A2", replace(_STATED, lodging_from=date(2026, 3, 17)))
    assert list(_cash(result).values()) == [Decimal("63.64")]
    assert _items(result, "fringe_benefit_item") == [Decimal("21.77")]
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    assert decision.inputs["in_kind"] == Decimal("11.02")


def test_lodging_taken_on_the_day_of_the_hire_pays_no_substitute() -> None:
    """Hired and lodged on 17 March: 45.00 x 15/31 = 21.77 of fringe, no cash."""
    lodging = replace(_STATED, lodging_from=date(2026, 3, 17))
    result = _run("A2", lodging, hired=date(2026, 3, 17))
    assert _cash(result) == {}
    assert _items(result, "fringe_benefit_item") == [Decimal("21.77")]


def test_lodging_taken_after_a_hire_in_the_month_counts_the_days_employed() -> None:
    """Hired on 10 March, lodged from the 17th: 7 of the 22 days without it.

    The substitute is 123.31 x 7 / 22 = 39.24 for the month and 28.68 for the
    19 working days of 26; the fringe is 45.00 x 15/31 = 21.77.
    """
    lodging = replace(_STATED, lodging_from=date(2026, 3, 17))
    result = _run("A2", lodging, hired=date(2026, 3, 10))
    assert list(_cash(result).values()) == [Decimal("28.68")]
    assert _items(result, "fringe_benefit_item") == [Decimal("21.77")]


def test_lodging_taken_after_the_month_pays_the_full_substitute() -> None:
    """From April: March pays 123.31, no value in kind, no fringe, no notice."""
    result = _run("A2", replace(_STATED, lodging_from=date(2026, 4, 1)))
    assert list(_cash(result).values()) == [Decimal("123.31")]
    assert _items(result, "fringe_benefit_item") == []
    assert _notice_codes(result) == set()


def test_lodging_taken_from_the_first_day_pays_no_substitute() -> None:
    """From 1 March: the lodging all month."""
    result = _run("A2", replace(_STATED, lodging_from=date(2026, 3, 1)))
    assert _cash(result) == {}


@pytest.mark.census("portieri-fabbricati-confedilizia")
def test_non_resident_substitute_is_paid_by_room_energy_and_heating() -> None:
    """4 rooms x 11.50, 9.00 of energy, 33.96 in March; nothing in kind."""
    lodging = replace(
        _STATED,
        non_resident_rooms=4,
        energy_substitute=Decimal(9),
        heating_months=frozenset({3}),
    )
    result = _run("A2", lodging)
    assert sorted(_cash(result).values()) == [
        Decimal("9.00"),
        Decimal("33.96"),
        Decimal("46.00"),
    ]
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    assert decision.inputs["in_kind"] == Decimal(0)
    assert _items(result, "fringe_benefit_item") == []


def test_non_resident_substitute_without_its_amounts_has_notices() -> None:
    """No heating months and no energy value: two notices."""
    result = _run("A2", replace(_STATED, non_resident_rooms=2))
    assert _notice_codes(result) == {
        "service_lodging_heating_months_unstated",
        "service_lodging_energy_substitute_unstated",
    }


def test_a_non_resident_substitute_asks_no_fringe_benefit() -> None:
    """No housing in kind for a substitute who does not live with the porter.

    Without the rendita or the expenses, a lodged worker who lives elsewhere
    has no fringe benefit to state: only the two amount notices.
    """
    result = _run(
        "A2", ServiceLodging(heating=LodgingHeating.CENTRAL, non_resident_rooms=2)
    )
    assert _notice_codes(result) == {
        "service_lodging_heating_months_unstated",
        "service_lodging_energy_substitute_unstated",
    }


def test_substitutes_stay_out_of_the_hourly_base() -> None:
    """Night hours of A2 are priced alike with or without the substitute."""
    night = NightShiftEvent(event_date=date(2026, 3, 2), hours=Decimal(10))
    lodging = replace(
        _STATED, heating=LodgingHeating.SUBSTITUTE, heating_months=_WINTER
    )
    plain = replace(_STATED, heating=LodgingHeating.SUBSTITUTE, heating_months=None)

    def priced(stated: ServiceLodging) -> Decimal:
        result = _run("A2", stated, events=(night,))
        return sum(
            (i.amount for i in result.pay_items if "night" in i.kind), Decimal(0)
        )

    assert priced(lodging) == priced(plain) > 0


def test_other_allowances_of_the_level_are_kept() -> None:
    """An individual element of A2 stays beside the lodging elements."""
    element = IndividualElement(code="superminimo", monthly=Decimal(50))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 20),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="A2",
                seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                service_lodging=_STATED,
                individual_elements=(element,),
            ),
            employer=EmployerProfile(headcount=Headcount(1), patron_saint_day="06-24"),
        )
    )
    assert Decimal(50) in _cash(result).values()
