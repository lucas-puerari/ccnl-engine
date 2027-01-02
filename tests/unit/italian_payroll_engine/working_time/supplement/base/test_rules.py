"""The hourly base a supplement band measures its rate on.

The chains hold only a minimo, chosen to divide evenly by the hourly divisor
of each CCNL in March 2026: Autostrade 167 (170 for the workers on shifts),
Commercio 168, ANAS 156 with thirteen monthly payments.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import (
    Allowance as PayAllowance,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    NightShiftEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.inputs import ShiftKind
from italian_payroll_engine.working_time.supplement.base.rules import band_base

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

_DAY = date(2026, 3, 16)


def _band(ccnl_id: str, code: str) -> SupplementBand:
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.time_supplements is not None
    return next(b for b in work.time_supplements.supplement_bands if b.code == code)


def _terms(ccnl_id: str, minimo: int, commission: int = 0) -> HourlyTerms:
    chain = MonthlyPayChain(base=Decimal(minimo), seniority=Decimal(0), allowances=())
    return HourlyTerms(
        ccnl=load_ccnl(ccnl_id),
        chain=chain,
        roles=frozenset(),
        commission=Decimal(commission),
    )


@pytest.mark.parametrize(
    ("event", "divisor"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(8)), 167),
        (HolidayWorkEvent(_DAY, hours=Decimal(8), in_periodic_shift=True), 170),
        (ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT), 170),
    ],
    ids=["daytime-worker", "turnista", "shift-work"],
)
def test_the_hour_of_a_worker_on_shifts_has_the_shift_divisor(
    event: NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent, divisor: int
) -> None:
    """The minimo of 10 x divisor gives an hour of 10 on that divisor only."""
    ccnl = "autostrade-trafori"
    band = _band(ccnl, "U_NIGHT_0")

    base = band_base(event, "field", "night_work", band, _terms(ccnl, 1670))

    assert base is not None
    assert base.divisor == Decimal(divisor)
    assert base.rate == Decimal(1670) / Decimal(divisor)


def test_the_commissions_enter_the_pay_of_fact_only() -> None:
    """Commercio's night is on the pay of fact: (1680 + 168) / 168 = 11."""
    ccnl = "commercio-confcommercio"
    terms = _terms(ccnl, 1680, commission=168)
    event = NightShiftEvent(_DAY, hours=Decimal(8))

    base = band_base(event, "field", "night_work", _band(ccnl, "TDS_NOTTURNO"), terms)

    assert base is not None
    assert (base.monthly, base.rate) == (Decimal(1848), Decimal(11))
    assert ("commission_average", Decimal(168)) in base.components


def test_a_band_on_its_own_base_leaves_the_commissions_out() -> None:
    """Autostrade's night is not on the pay of fact: the minimo alone."""
    ccnl = "autostrade-trafori"
    terms = _terms(ccnl, 1670, commission=167)
    event = NightShiftEvent(_DAY, hours=Decimal(8))

    base = band_base(event, "field", "night_work", _band(ccnl, "U_NIGHT_0"), terms)

    assert base is not None
    assert (base.monthly, base.rate) == (Decimal(1670), Decimal(10))


def test_a_band_on_the_overtime_hour_holds_the_extra_month() -> None:
    """13 payments: 1,560 + 1,560 / 12 = 1,690 a month over 156."""
    ccnl = "anas"
    event = NightShiftEvent(_DAY, hours=Decimal(8))

    base = band_base(
        event,
        "field",
        "night_work",
        _band(ccnl, "U_HOLIDAY_1"),
        _terms(ccnl, 1560),
    )

    assert base is not None
    assert base.monthly == Decimal(1690)
    assert base.rate == Decimal(1690) / Decimal(156)


def test_a_band_with_its_own_shift_divisor_divides_the_month_by_it() -> None:
    """Comunicazione artigianato, night shift: 1,560 a month over 156 is 10."""
    ccnl = "comunicazione-artigianato-confartigianato"
    event = NightShiftEvent(_DAY, hours=Decimal(8))

    base = band_base(
        event,
        "field",
        "night_work",
        _band(ccnl, "U_NIGHT_SHIFT_7"),
        _terms(ccnl, 1560),
    )

    assert base is not None
    assert (base.monthly, base.divisor, base.rate) == (
        Decimal(1560),
        Decimal(156),
        Decimal(10),
    )


def _terms_with_allowance(
    ccnl: str, minimo: int, code: str, amount: int, *, individual: bool = False
) -> HourlyTerms:
    monthly = Decimal(amount)
    allowance = PayAllowance(
        code=code,
        description=code,
        monthly=TimeSeries(
            periods=(ValidityPeriod(valid_from=_DAY, valid_until=None, value=monthly),)
        ),
        individual=individual,
    )
    return replace(
        _terms(ccnl, minimo),
        chain=MonthlyPayChain(
            base=Decimal(minimo),
            seniority=Decimal(0),
            allowances=((allowance, monthly),),
        ),
    )


def test_a_bands_exclusion_overrides_the_contract_hourly_base() -> None:
    """The night guard's gross base excludes the equalisation element: 1,600 only."""
    ccnl = "chimica-affini-pmi-unionchimica"
    terms = _terms_with_allowance(ccnl, 1600, "ELEMENTO_PEREQUATIVO", 100)
    event = NightShiftEvent(_DAY, hours=Decimal(1))

    base = band_base(event, "field", "night_work", _band(ccnl, "CH_NIGHT_GUARD"), terms)

    assert base is not None
    assert base.monthly == Decimal(1600)


@pytest.mark.parametrize(
    ("code", "monthly", "state"),
    [
        ("superminimo_ex_categoria", 1804, "included"),
        ("other_superminimo", 1640, "not_included"),
    ],
)
def test_only_the_individual_code_named_by_the_band_enters_the_base(
    code: str, monthly: int, state: str
) -> None:
    """The named element adds exactly 1 per hour on the divisor of 164."""
    ccnl = "scuole-private-agidae"
    terms = _terms_with_allowance(ccnl, 1640, code, 164, individual=True)
    event = NightShiftEvent(_DAY, hours=Decimal(8))

    base = band_base(event, "field", "night_work", _band(ccnl, "U_NIGHT_0"), terms)

    assert base is not None
    assert (base.monthly, base.rate, base.individual) == (
        Decimal(monthly),
        Decimal(monthly) / 164,
        state,
    )


@pytest.mark.parametrize(("actual", "monthly"), [(False, 1680), (True, 1848)])
def test_only_the_actual_pay_band_counts_the_superminimo(
    *, actual: bool, monthly: int
) -> None:
    """With hour-only individual pay, only the actual-pay base adds 168 to 1,680."""
    ccnl = "commercio-confcommercio"
    terms = _terms_with_allowance(ccnl, 1680, "superminimo", 168, individual=True)
    band = _band(ccnl, "TDS_NOTTURNO").model_copy(
        update={"premium_on_actual_pay": actual}
    )
    event = NightShiftEvent(_DAY, hours=Decimal(1))

    base = band_base(event, "field", "night_work", band, terms)

    assert base is not None
    assert base.monthly == Decimal(monthly)


def test_the_maggiorazione_alone_has_its_own_base() -> None:
    """Pulizia artigianato art. 20: the hours on the global pay, not the rate.

    The minimo 1,730 over 173 is 10 an hour for the maggiorazione; the 173 of
    superminimo stay on the hours alone.
    """
    ccnl = "pulizia-artigianato-confartigianato"
    extra = cast(
        "Allowance",
        SimpleNamespace(
            code="extra",
            in_kind=False,
            territorial=False,
            company=False,
            individual=False,
        ),
    )
    chain = MonthlyPayChain(
        base=Decimal(1730),
        seniority=Decimal(0),
        allowances=((extra, Decimal(173)),),
    )
    terms = replace(_terms(ccnl, 1730), chain=chain)
    event = HolidayWorkEvent(_DAY, hours=Decimal(8))

    base = band_base(event, "field", "holiday_work", _band(ccnl, "FESTIVO"), terms)

    assert base is not None
    assert (base.monthly, base.rate) == (Decimal(1730), Decimal(10))
    assert base.hour_only == Decimal(173)
