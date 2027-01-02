"""Hourly base of a CCNL: when it is derived and what it is made of."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.month.rules import whole_month_pay
from italian_payroll_engine.absence.policies import pay_divided, stated_rules
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.components.rules import holds_hour_only
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

_COMMERCIO = load_ccnl("commercio-confcommercio")
_DAY = date(2026, 3, 10)
_CHAIN = MonthlyPayChain(
    base=Decimal("1500.00"), seniority=Decimal("50.00"), allowances=()
)


def _terms(**changes: object) -> HourlyTerms:
    values: dict[str, object] = {
        "ccnl": _COMMERCIO,
        "chain": _CHAIN,
        "ruleset": "ccnl/commercio-confcommercio",
    }
    values.update(changes)
    return HourlyTerms(**values)  # type: ignore[arg-type]


def _reject(terms: HourlyTerms, day: date = _DAY) -> str:
    with pytest.raises(MissingRuleError) as caught:
        terms.base(day, "OvertimeEvent.hourly_rate", "overtime")
    return str(caught.value)


def test_default_terms_derive_nothing() -> None:
    """Without a CCNL there is no verified hourly base."""
    assert "has no verified hourly base" in _reject(HourlyTerms())


def test_unsourced_hourly_base_is_not_read() -> None:
    """A CCNL whose hourly base carries no provenance is not derived."""
    ccnl = load_ccnl("edilizia-pmi-confapi-aniem")
    work = ccnl.work_rules
    assert work is not None
    assert work.time_supplements is not None
    bare = work.time_supplements.model_copy(update={"hourly_base_provenance": None})
    ccnl = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"time_supplements": bare})}
    )

    assert "has no verified hourly base" in _reject(_terms(ccnl=ccnl))


def test_another_full_time_week_is_not_derived() -> None:
    """Commercio divides by 168 for 40 hours: a 45-hour week is rejected."""
    message = _reject(_terms(full_time_weekly_hours=Decimal(45)))

    assert "40-hour week" in message
    assert "full-time week of 45 hours" in message


def test_a_day_without_divisor_is_not_derived() -> None:
    """Before the first divisor period no rate is derived."""
    assert "has no hourly divisor" in _reject(_terms(), date(2020, 1, 1))


def test_the_band_method_overrides_the_ccnl_one() -> None:
    """A band with its own base divides the base salary only."""
    base = _terms().base(_DAY, "f", "overtime", HourlyBaseMethod.MINIMO_TABELLARE)

    assert base.components == (("base_salary", Decimal("1500.00")),)
    assert base.rate == Decimal("1500.00") / Decimal(168)


def test_minimo_e_anzianita_leaves_the_allowances_out() -> None:
    """Chimica: base salary and seniority, no allowance."""
    chimica = load_ccnl("chimica-farmaceutica-federchimica")
    allowance = next(a for lv in chimica.levels for a in lv.fixed_allowances)
    chain = MonthlyPayChain(
        base=Decimal("2000.00"),
        seniority=Decimal("40.00"),
        allowances=((allowance, Decimal("30.00")),),
    )

    base = _terms(ccnl=chimica, chain=chain).base(_DAY, "f", "overtime")

    assert base.monthly == Decimal("2040.00")
    assert base.inputs()["hourly_base[seniority]"] == Decimal("40.00")


def _with_superminimo() -> MonthlyPayChain:
    element = Allowance(
        code="superminimo",
        description="individual element superminimo",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date.min, valid_until=None, value=Decimal("168.00")
                ),
            )
        ),
        individual=True,
    )
    return MonthlyPayChain(
        base=Decimal("1500.00"),
        seniority=Decimal("50.00"),
        allowances=((element, Decimal("168.00")),),
    )


def test_closed_hourly_basis_leaves_an_explicit_gross_basis_independent() -> None:
    """The contracted quota counts only RIA, personal awards and higher duties."""
    hospital = load_ccnl("sanita-privata-aiop-aris")
    allowance = hospital.levels[0].fixed_allowances[0]
    chain = _with_superminimo()
    chain = MonthlyPayChain(
        chain.base,
        chain.seniority,
        (
            *chain.allowances,
            (allowance, Decimal("103.29")),
            (
                allowance.model_copy(update={"code": "LEGACY_HEALTH_PROFESSION"}),
                Decimal("51.60"),
            ),
            (allowance.model_copy(update={"code": "HIGHER_DUTIES"}), Decimal("69.07")),
            (allowance.model_copy(update={"code": "UNRELATED"}), Decimal("22.00")),
        ),
    )
    terms = _terms(ccnl=hospital, chain=chain, pay_chain=chain)
    closed = terms.base(_DAY, "rate", "overtime")
    gross = terms.base(
        _DAY, "rate", "sickness", HourlyBaseMethod.GROSS_INCL_ALLOWANCES, excluded=()
    )
    assert closed.monthly == Decimal("1838.67")
    assert closed.rate == Decimal("1838.67") / Decimal(156)
    assert gross.monthly == Decimal("1963.96")
    absence = pay_divided(
        AbsenceEvent(_DAY, Decimal(6)), terms, present(stated_rules(terms))
    )
    assert absence.monthly == Decimal("1941.96")
    assert absence.rate == Decimal("1941.96") / Decimal(156)
    assert whole_month_pay(terms) == Decimal("1941.96")


def test_individual_elements_need_the_ccnl_rule() -> None:
    """Without the CCNL rule the superminimo's place in the base is unknown."""
    supplements = _COMMERCIO.work_rules.time_supplements  # type: ignore[union-attr]
    stripped = supplements.model_copy(update={"individual_elements": None})  # type: ignore[union-attr]
    rules = _COMMERCIO.work_rules.model_copy(update={"time_supplements": stripped})  # type: ignore[union-attr]
    ccnl = _COMMERCIO.model_copy(update={"work_rules": rules})

    terms = _terms(ccnl=ccnl, chain=_with_superminimo())
    with pytest.raises(MissingRuleError) as raised:
        terms.base(_DAY, "OvertimeEvent.hourly_rate", "overtime")
    error = raised.value
    assert (error.as_of, error.feature, error.remediation) == (
        _DAY,
        "overtime",
        "Pass OvertimeEvent.hourly_rate: the engine does not derive it here.",
    )
    assert "individual elements of the worker" in error.detail


@pytest.mark.parametrize(
    ("status", "read"),
    [
        (ProvenanceStatus.VERIFIED, True),
        (ProvenanceStatus.DERIVED, True),
        (ProvenanceStatus.ASSUMED, False),
        (ProvenanceStatus.MISSING, False),
    ],
)
def test_a_declared_reading_of_the_clause_is_a_rule(
    status: ProvenanceStatus, *, read: bool
) -> None:
    """Turismo art. 148 does not settle the superminimo: derived, and paid."""
    supplements = _COMMERCIO.work_rules.time_supplements  # type: ignore[union-attr]
    rule = supplements.individual_elements  # type: ignore[union-attr]
    record = rule.provenance.model_copy(update={"status": status})  # type: ignore[union-attr]
    changed = supplements.model_copy(  # type: ignore[union-attr]
        update={
            "individual_elements": rule.model_copy(update={"provenance": record})  # type: ignore[union-attr]
        }
    )
    rules = _COMMERCIO.work_rules.model_copy(update={"time_supplements": changed})  # type: ignore[union-attr]
    ccnl = _COMMERCIO.model_copy(update={"work_rules": rules})
    terms = _terms(ccnl=ccnl, chain=_with_superminimo())

    if read:
        assert terms.base(
            date(2026, 6, 19), "OvertimeEvent.hourly_rate", "overtime"
        ).monthly == Decimal("1718.00")
    else:
        assert "individual elements of the worker" in _reject(terms)


@pytest.mark.parametrize(
    ("codes", "method", "monthly", "state"),
    [
        (("superminimo",), None, "1718.00", "included"),
        (("dep",), None, "1550.00", "not_included"),
        (("dep",), HourlyBaseMethod.GROSS_INCL_ALLOWANCES, "1718.00", "included"),
    ],
)
def test_a_list_of_codes_closes_the_hourly_base_of_the_ccnl(
    codes: tuple[str, ...], method: HourlyBaseMethod | None, monthly: str, state: str
) -> None:
    """Sanità art. 59 c. 2 b: 1,500 + 50, and 168 only when the list names it."""
    supplements = present(present(_COMMERCIO.work_rules).time_supplements)
    rule = present(supplements.individual_elements)
    listed = rule.model_copy(update={"codes": codes})
    changed = supplements.model_copy(update={"individual_elements": listed})
    rules = present(_COMMERCIO.work_rules).model_copy(
        update={"time_supplements": changed}
    )
    ccnl = _COMMERCIO.model_copy(update={"work_rules": rules})

    base = _terms(ccnl=ccnl, chain=_with_superminimo()).base(
        _DAY, "OvertimeEvent.hourly_rate", "overtime", method
    )

    assert (base.monthly, base.individual) == (Decimal(monthly), state)


def test_commercio_counts_the_superminimo_in_the_hour_only() -> None:
    """Art. 149: (1500 + 50 + 168) / 168 for the hour, 1550 / 168 for the 15%."""
    terms = _terms(chain=_with_superminimo())
    hour = terms.base(_DAY, "OvertimeEvent.hourly_rate", "overtime")
    maggiorazione = terms.base(
        _DAY, "OvertimeEvent.hourly_rate", "overtime", supplement=True
    )

    assert (hour.monthly, hour.individual) == (Decimal("1718.00"), "included")
    assert (maggiorazione.monthly, maggiorazione.individual) == (
        Decimal("1550.00"),
        "not_included",
    )
    assert holds_hour_only(terms.supplements, hour)
    assert not holds_hour_only(terms.supplements, maggiorazione)
    assert not holds_hour_only(None, hour)


@pytest.mark.parametrize(
    ("method", "monthly", "state"),
    [
        (HourlyBaseMethod.MINIMO_TABELLARE, "1500.00", "not_included"),
        (HourlyBaseMethod.MINIMO_E_CONTINGENZA, "1500.00", "not_included"),
        (HourlyBaseMethod.MINIMO_E_ANZIANITA, "1718.00", "included"),
    ],
)
def test_a_band_on_the_paga_base_leaves_the_superminimo_out(
    method: HourlyBaseMethod, monthly: str, state: str
) -> None:
    """The clause that names the paga base alone counts nothing else."""
    terms = _terms(chain=_with_superminimo())

    base = terms.base(_DAY, "HolidayWorkEvent.hours", "holiday_work", method)

    assert (base.monthly, base.individual) == (Decimal(monthly), state)


@pytest.mark.parametrize("overtime", [False, True])
def test_level_method_and_overtime_rateo(overtime: bool) -> None:
    """The level keeps 1500 alone; only overtime adds 1500 / 12 = 125."""
    work = _COMMERCIO.work_rules
    assert work is not None
    assert work.time_supplements is not None
    supplements = work.time_supplements.model_copy(
        update={"hourly_base_yearly_payments": 13}
    )
    level = _COMMERCIO.level_by_code("4").model_copy(
        update={
            "hourly_base_method": HourlyBaseMethod.MINIMO_TABELLARE,
            "hourly_base_provenance": supplements.hourly_base_provenance,
            "hourly_divisor": TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=_DAY,
                        valid_until=None,
                        value=Decimal(150),
                    ),
                )
            ),
        }
    )
    ccnl = _COMMERCIO.model_copy(
        update={
            "work_rules": work.model_copy(update={"time_supplements": supplements}),
            "levels": (level,),
        }
    )
    terms = _terms(ccnl=ccnl, level_code="4", full_time_weekly_hours=Decimal(45))
    base = terms.base(_DAY, "OvertimeEvent.hourly_rate", "overtime", overtime=overtime)
    expected = Decimal(1625 if overtime else 1500)
    assert (base.monthly, base.divisor, base.rate, base.method) == (
        expected,
        Decimal(150),
        expected / Decimal(150),
        HourlyBaseMethod.MINIMO_TABELLARE,
    )
    assert dict(base.components).get("rateo") == (Decimal(125) if overtime else None)


def test_parts_rejects_missing_chain_with_a_verified_contract() -> None:
    """A verified divisor is not enough without the month's pay chain."""
    assert _terms(chain=None)._parts(_DAY) == (
        "the CCNL (ccnl/commercio-confcommercio) has no verified hourly base"
    )
    assert _terms()._parts(_DAY) == (
        _COMMERCIO,
        _CHAIN,
        _terms().supplements,
        Decimal(168),
    )


def test_gross_incl_allowances_leaves_the_excluded_allowances_out() -> None:
    """Logistica: the function allowance in, the EDR of 2021 out."""
    logistica = load_ccnl("logistica-trasporto-confetra")
    (quadro,) = [lv for lv in logistica.levels if lv.code == "Q"]
    found = {a.code: a for a in quadro.fixed_allowances}
    chain = MonthlyPayChain(
        base=Decimal("2000.00"),
        seniority=Decimal("40.00"),
        allowances=(
            (found["IND_FUN"], Decimal("50.00")),
            (found["EDR_2021"], Decimal("12.00")),
        ),
    )

    base = _terms(ccnl=logistica, chain=chain).base(_DAY, "f", "overtime")

    assert base.components == (
        ("base_salary", Decimal("2000.00")),
        ("seniority", Decimal("40.00")),
        ("IND_FUN", Decimal("50.00")),
    )
