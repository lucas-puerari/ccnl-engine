"""A band paid per day on the daily quota of the monthly pay.

Vigilanza ASSIV servizi fiduciari, level D, March 2026: paga conglobata
1262.86 and one scatto of 15.00 (art. 25), normale retribuzione 1277.86
(art. 23).  Over 26 (art. 10) the daily quota is 49.14846, 10% = 4.91; over
22 on a five-day week 58.08455, 10% = 5.81.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.daily.rules import (
    DailyQuota,
    day_pay,
)
from italian_payroll_engine.working_time.supplement.models import (
    HourlyBaseMethod,
    SupplementBand,
)
from italian_payroll_engine.working_time.supplement.policies import SupplementPay
from italian_payroll_engine.working_time.week.rules import with_week_days

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_SF = load_ccnl("vigilanza-privata-assiv-sf")
_DAY = date(2026, 3, 15)
_CHAIN = MonthlyPayChain(
    base=Decimal("1262.86"), seniority=Decimal("15.00"), allowances=()
)
_EVENT = HolidayWorkEvent(
    _DAY, hours=Decimal(8), kind=HolidayWorkKind.REST_DAY, service="recovered"
)
_RULESET = "ccnl/vigilanza-privata-assiv-sf"
_WHERE = ("HolidayWorkEvent.supplement_amount", "holiday_work")


def _band() -> SupplementBand:
    rules = _SF.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    return next(
        b
        for b in rules.time_supplements.supplement_bands
        if b.code == "SF_RIPOSO_SETTIMANALE"
    )


def _terms(ccnl: CCNL = _SF, **changes: object) -> HourlyTerms:
    values: dict[str, object] = {
        "ccnl": ccnl,
        "chain": _CHAIN,
        "level_code": "D",
        "ruleset": _RULESET,
    }
    values.update(changes)
    return HourlyTerms(**values)  # type: ignore[arg-type]


def _with_absence(**update: object) -> CCNL:
    rules = _SF.work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    absence = rules.absence_rules.model_copy(update=update)
    return _SF.model_copy(
        update={"work_rules": rules.model_copy(update={"absence_rules": absence})}
    )


@pytest.mark.parametrize(
    ("base", "excluded", "monthly", "expected"),
    [
        (None, None, "1277.86", "4.91"),
        (HourlyBaseMethod.MINIMO_TABELLARE, None, "1262.86", "4.86"),
        (None, ("seniority",), "1262.86", "4.86"),
    ],
    ids=["contract-base", "band-base", "band-exclusion"],
)
def test_the_share_of_the_daily_quota_on_26(
    base: HourlyBaseMethod | None,
    excluded: tuple[str, ...] | None,
    monthly: str,
    expected: str,
) -> None:
    """Pay 10% of one twenty-sixth, including the 15.00 scatto unless omitted."""
    band = SupplementBand.model_validate(
        _band().model_dump() | {"base": base, "base_excluded": excluded}
    )
    amount, quota = day_pay(_EVENT, band, Decimal("0.10"), _terms(), _WHERE)

    assert amount == Decimal(expected)
    assert (quota.method, quota.divisor, quota.base.monthly) == (
        DailyDivisorMethod.BY_26,
        Decimal(26),
        Decimal(monthly),
    )
    assert quota.quota == Decimal(monthly) / Decimal(26)


def test_the_five_day_week_divides_by_22() -> None:
    """Art. 10: 22 on a five-day week, 1277.86 / 22 x 10% = 5.81."""
    amount, quota = day_pay(
        _EVENT, _band(), Decimal("0.10"), _terms(with_week_days(_SF, 5)), _WHERE
    )

    assert (amount, quota.divisor) == (Decimal("5.81"), Decimal(22))


def test_the_inputs_show_the_quota() -> None:
    """The elements, the daily method, divisor and rule, the quota."""
    _, quota = day_pay(_EVENT, _band(), Decimal("0.10"), _terms(), _WHERE)
    terms = _terms()

    assert quota.inputs(terms) == {
        "per_day": "true",
        "hourly_base_method": "minimo_e_anzianita",
        "daily_base[base_salary]": Decimal("1262.86"),
        "daily_base[seniority]": Decimal("15.00"),
        "daily_base_monthly": Decimal("1277.86"),
        "daily_divisor_method": "by_26",
        "daily_divisor": Decimal(26),
        "daily_divisor_rule": _RULESET + ":work_rules.absence_rules",
        "daily_quota": Decimal("1277.86") / Decimal(26),
        "individual_elements": "none",
        "hourly_base_rule": (
            _RULESET + ":work_rules.time_supplements.hourly_base_method"
        ),
    }


def test_the_quota_property() -> None:
    """The monthly elements over the divisor, unrounded."""
    base = HourlyBase(
        Decimal(0), Decimal(52), Decimal(173), HourlyBaseMethod.MINIMO_TABELLARE, ()
    )

    assert DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), base).quota == 2


def _raw(**fields: object) -> dict[str, object]:
    return {
        "code": "X",
        "description": "x",
        "work": "rest_day",
        "rate": {
            "periods": [
                {"valid_from": "2024-01-01", "valid_until": None, "value": "0.1"}
            ]
        },
        "hours_paid_apart": False,
        "provenance": {"status": "missing"},
        "per_day": True,
        **fields,
    }


@pytest.mark.parametrize(
    "other", [{"fixed_per_hour": True}, {"per_shift": True}, {"added": True}]
)
def test_a_band_per_day_has_no_other_unit(other: dict[str, object]) -> None:
    """Per day excludes per hour, per turn and an added band."""
    with pytest.raises(ValueError, match="share of the day"):
        SupplementBand.model_validate(_raw(**other))


def test_a_band_per_day_alone_is_valid() -> None:
    """Per day alone validates; the default is not per day."""
    assert SupplementBand.model_validate(_raw()).per_day is True
    assert SupplementBand.model_validate(_raw(per_day=False)).per_day is False


@pytest.mark.parametrize(
    ("hours", "amount"),
    [("2", "9.80"), ("3", "2.41"), ("5", "0"), (None, "24.57")],
)
def test_the_least_a_call_pays(hours: str | None, amount: str) -> None:
    """Half a day is 24.5742, an hour 1277.86 / 173 = 7.3865."""
    share = Decimal("0.5")
    band = _band().model_copy(update={"day_minimum": True})
    event = HolidayWorkEvent(
        _DAY,
        hours=None if hours is None else Decimal(hours),
        supplement_amount=Decimal(1) if hours is None else None,
        kind=HolidayWorkKind.REST_DAY,
        service="recovered",
    )
    terms = _terms()
    paid, quota = day_pay(event, band, share, terms, _WHERE)
    assert quota.divisor == 26
    assert paid == Decimal(amount)


def test_a_minimum_of_the_day_is_paid_per_day() -> None:
    """The hours have no minimum of a day."""
    band = _band().model_dump()
    whole = SupplementBand.model_validate({**band, "day_minimum": True})
    assert whole.day_minimum
    code = whole.code
    with pytest.raises(ValidationError, match=f"{code} has a day_minimum but no per_"):
        SupplementBand.model_validate({**band, "day_minimum": True, "per_day": False})


def test_the_base_of_the_premium_alone_needs_hours_paid_apart() -> None:
    """A band whose hours the monthly pay holds has no hour to price."""
    data = _band().model_dump() | {"per_day": False, "base_of_premium": True}
    code = data["code"]
    with pytest.raises(ValidationError, match=f"{code} pays no hour of its own"):
        SupplementBand.model_validate(data | {"hours_paid_apart": False})
    apart = SupplementBand.model_validate(data | {"hours_paid_apart": True})
    assert apart.base_of_premium


def test_a_premium_of_the_day_leaves_out_the_elements_of_the_hour_alone() -> None:
    """The scatto kept out of premiums: 1262.86 / 26 x 10% = 4.86."""
    rules = _SF.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    supplements = rules.time_supplements
    elements = supplements.hourly_base_elements.model_copy(
        update={"hour_only": ("seniority",)}
    )
    changed = supplements.model_copy(update={"hourly_base_elements": elements})
    ccnl = _SF.model_copy(
        update={"work_rules": rules.model_copy(update={"time_supplements": changed})}
    )

    amount, quota = day_pay(_EVENT, _band(), Decimal("0.10"), _terms(ccnl), _WHERE)

    assert (amount, quota.base.monthly) == (Decimal("4.86"), Decimal("1262.86"))


@pytest.mark.parametrize(
    ("terms", "message"),
    [
        pytest.param(_terms(part_time=True), "part-time worker", id="part-time"),
        pytest.param(
            _terms(_with_absence(provenance=None)), "status none", id="unverified"
        ),
        pytest.param(
            _terms(_with_absence(daily_divisor_method=DailyDivisorMethod.BY_HOURLY)),
            f"by {DailyDivisorMethod.BY_HOURLY.value}, which the band",
            id="hourly-method",
        ),
        pytest.param(
            _terms(
                _with_absence(daily_divisor_method=DailyDivisorMethod.BY_MONTH_HOURS)
            ),
            f"by {DailyDivisorMethod.BY_MONTH_HOURS.value}, which the band",
            id="month-hours-method",
        ),
        pytest.param(
            _terms(chain=None), "no verified hourly base", id="missing-hourly-base"
        ),
    ],
)
def test_a_quota_not_derived_says_why_on_the_day(
    terms: HourlyTerms, message: str
) -> None:
    """Full-time quota, verified rule, 22, 25, 26 or 30 days of a monthly pay."""
    with pytest.raises(MissingRuleError, match=message) as raised:
        day_pay(_EVENT, _band(), Decimal("0.10"), terms, _WHERE)

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "holiday_work")
    assert "HolidayWorkEvent.supplement_amount" in (raised.value.remediation or "")


@pytest.mark.parametrize(
    ("apart", "due"), [(True, "59.09"), (False, "0")], ids=["paid", "in-the-pay"]
)
def test_the_hours_of_a_day_are_paid_at_its_elements(apart: bool, due: str) -> None:
    """Eight hours at 1277.86 / 173 = 7.386474 are 59.09 when due apart."""
    amount, quota = day_pay(_EVENT, _band(), Decimal("0.10"), _terms(), _WHERE)
    band = _band().model_copy(update={"hours_paid_apart": apart})
    pay = SupplementPay(amount, band, Decimal("0.10"), Decimal(8), None, quota)

    assert pay.apart == Decimal(due)
    assert pay.posted
