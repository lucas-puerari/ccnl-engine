"""The hour of overtime and its maggiorazione, each on its own hourly base.

Commercio, divisor 168 for 40 hours: a base salary of 1512 and 168 of
seniority make a normale retribuzione of 1680, 10.00 an hour; a superminimo of
168 makes a retribuzione di fatto of 1848, 11.00 an hour (art. 149).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.hourly.rules import (
    _base_options,
    hourly_paid,
)
from italian_payroll_engine.working_time.overtime.policies import OvertimeRate
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
    from italian_payroll_engine.working_time.models import OvertimeBand

_DAY = date(2026, 3, 10)
_FIELD = "OvertimeEvent.hourly_rate"
_COMMERCIO = load_ccnl("commercio-confcommercio")
_SUPERMINIMO = Allowance(
    code="SUPERMINIMO",
    description="Superminimo",
    monthly=TimeSeries(
        periods=(
            ValidityPeriod(valid_from=date.min, valid_until=None, value=Decimal(168)),
        )
    ),
    individual=True,
)
_PLAIN = MonthlyPayChain(base=Decimal(1512), seniority=Decimal(168), allowances=())
_PERSONAL = MonthlyPayChain(
    base=Decimal(1512),
    seniority=Decimal(168),
    allowances=((_SUPERMINIMO, Decimal(168)),),
)
_MINIMO = HourlyBaseMethod.MINIMO_TABELLARE


@dataclass(frozen=True)
class _Terms(HourlyTerms):
    """The terms of a run that keep the bases asked for."""

    asked: list[tuple[Any, ...]] = field(default_factory=list)

    def base(
        self,
        day: date,
        field: str | None,
        feature: str,
        method: HourlyBaseMethod | None = None,
        *,
        excluded: tuple[str, ...] | None = None,
        individual_codes: tuple[str, ...] | None = None,
        rateo_excluded: tuple[str, ...] = (),
        supplement: bool = False,
        overtime: bool = False,
    ) -> HourlyBase:
        """Return the base of the terms, kept with its arguments.

        Returns:
            The base :class:`HourlyTerms` derives.
        """
        self.asked.append((day, field, feature, method, supplement, overtime))
        return super().base(
            day,
            field,
            feature,
            method,
            excluded=excluded,
            individual_codes=individual_codes,
            rateo_excluded=rateo_excluded,
            supplement=supplement,
            overtime=overtime,
        )


def test_base_options_distinguish_ordinary_and_rateo_exclusions() -> None:
    """The rateo-only allowance stays in the ordinary hourly wage."""
    band = _band(
        hour_base=HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
        base_excluded=("one",),
        rateo_base_excluded=("two",),
    )
    assert _base_options(band) == (
        HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
        ("one",),
        ("two",),
    )
    assert _base_options(None) == (None, None, ())


def _terms(chain: MonthlyPayChain = _PERSONAL, **changes: Any) -> _Terms:  # noqa: ANN401
    """Build hourly terms for a pay chain and optional overrides.

    Returns:
        The hourly terms.
    """
    values: dict[str, Any] = {
        "ccnl": _COMMERCIO,
        "chain": chain,
        "ruleset": "ccnl/commercio-confcommercio",
        "version": "7",
    }
    return _Terms(**{**values, **changes})


def _band(**changes: object) -> OvertimeBand:
    """Return the weekday band of Commercio with ``changes``.

    Returns:
        A copy of ``OT_DIURNO``.
    """
    work = _COMMERCIO.work_rules
    assert work is not None
    assert work.time_supplements is not None
    band = next(
        b for b in work.time_supplements.overtime_bands if b.code == "OT_DIURNO"
    )
    return band.model_copy(update=changes)


def _event(rate: str | None = None) -> OvertimeEvent:
    """Build a four-hour overtime event with an optional stated rate.

    Returns:
        The overtime event.
    """
    return OvertimeEvent(_DAY, Decimal(4), None if rate is None else Decimal(rate))


def _asked(
    method: HourlyBaseMethod | None = None,
    *,
    supplement: bool = False,
    overtime: bool = False,
) -> tuple[Any, ...]:
    """Describe one request for an hourly base.

    Returns:
        The recorded arguments of the request.
    """
    return (_DAY, _FIELD, "overtime", method, supplement, overtime)


def test_the_maggiorazione_leaves_out_the_individual_pay() -> None:
    """Four hours at 25%: 4 x 11.00 + 4 x 25% x 10.00 = 54.00, not 55.00."""
    terms = _terms()
    rate = OvertimeRate(Decimal("1.25"), derived=True, band=_band())

    paid, (decision,) = hourly_paid(_event(), rate, terms)

    restated = 1 + Decimal("0.25") * Decimal(10) / Decimal(11)
    assert (paid.hourly_rate, paid.multiplier) == (Decimal(11), restated)
    assert terms.asked == [
        _asked(overtime=True),
        _asked(overtime=True),
        _asked(supplement=True),
    ]
    assert decision.capability == "overtime"
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "ccnl_hourly_rate_derived"
    assert decision.rule == (
        "ccnl/commercio-confcommercio:work_rules.time_supplements.hourly_base_method"
    )
    assert decision.rule_version == "7"
    assert decision.source is not None
    assert decision.source == terms.base_source
    assert decision.amount == Decimal("54.00")
    assert dict(decision.inputs) == {
        "hours": Decimal(4),
        "hourly_base_method": "gross_incl_allowances",
        "hourly_base[base_salary]": Decimal(1512),
        "hourly_base[seniority]": Decimal(168),
        "hourly_base[SUPERMINIMO]": Decimal(168),
        "hourly_base_monthly": Decimal(1848),
        "hourly_divisor": Decimal(168),
        "hourly_base_rate": Decimal(11),
        "individual_elements": "included",
        "multiplier_on_hour": restated,
    }


@pytest.mark.parametrize(
    ("chain", "band", "amount"),
    [
        (_PLAIN, _band(), "50.00"),
        (_PERSONAL, _band(premium_on_actual_pay=True), "55.00"),
    ],
    ids=["no_individual_pay", "premium_on_actual_pay"],
)
def test_one_base_leaves_the_multiplier_alone(
    chain: MonthlyPayChain, band: OvertimeBand, amount: str
) -> None:
    """4 x 10.00 x 125% = 50.00; art. 96 on the actual pay 4 x 11.00 x 125%."""
    rate = OvertimeRate(Decimal("1.25"), derived=True, band=band)

    paid, (decision,) = hourly_paid(_event(), rate, _terms(chain))

    assert paid.multiplier == Decimal("1.25")
    assert decision.amount == Decimal(amount)
    assert "multiplier_on_hour" not in decision.inputs


def test_a_multiplier_of_the_caller_is_restated_too() -> None:
    """Without a band the maggiorazione still leaves the individual pay out."""
    rate = OvertimeRate(Decimal("1.25"), derived=False)

    _, (decision,) = hourly_paid(_event(), rate, _terms())

    assert decision.amount == Decimal("54.00")


def test_the_unionchimica_premium_uses_the_hour_divisor() -> None:
    """Unionchimica Chimica-Concia arts. 17 and 24 divide both bases by 175.

    The note about 165 applies to Vetro, not Chimica-Concia: four hours at
    1155 / 175 with a 50% premium pay 26.40 + 13.20 = 39.60.
    """
    terms = _terms(
        MonthlyPayChain(base=Decimal(1155), seniority=Decimal(0), allowances=()),
        ccnl=load_ccnl("chimica-affini-pmi-unionchimica"),
        level_code="H",
    )

    paid, (decision,) = hourly_paid(
        _event(), OvertimeRate(Decimal("1.5"), derived=False), terms
    )

    assert paid.hourly_rate == Decimal("6.6")
    assert decision.amount == Decimal("39.60")


def test_the_rateo_is_in_the_hour_alone() -> None:
    """13 payments: 1848 x 13/12 / 168 = 11.9167, the maggiorazione on 10.00.

    Four hours at 25%: 47.67 + 10.00 = 57.67.
    """
    work = _COMMERCIO.work_rules
    assert work is not None
    assert work.time_supplements is not None
    changed = work.time_supplements.model_copy(
        update={"hourly_base_yearly_payments": 13}
    )
    ccnl: CCNL = _COMMERCIO.model_copy(
        update={"work_rules": work.model_copy(update={"time_supplements": changed})}
    )
    rate = OvertimeRate(Decimal("1.25"), derived=False)

    _, (decision,) = hourly_paid(_event(), rate, _terms(ccnl=ccnl))

    assert decision.amount == Decimal("57.67")


def test_the_commissions_are_in_the_hour_and_in_the_premium() -> None:
    """Art. 152: (1848 + 336) / 168 = 13.00, four hours at 125% are 65.00.

    A premium base of the band does not apply to a worker paid by commissions.
    """
    rate = OvertimeRate(Decimal("1.25"), derived=True, band=_band(premium_base=_MINIMO))

    paid, (decision,) = hourly_paid(_event(), rate, _terms(commission=Decimal(336)))

    assert (paid.hourly_rate, paid.multiplier) == (Decimal(13), Decimal("1.25"))
    assert decision.amount == Decimal("65.00")
    assert decision.inputs["hourly_base[commission_average]"] == Decimal(336)
    assert "multiplier_on_hour" not in decision.inputs


def test_the_commissions_need_no_band() -> None:
    """A multiplier of the caller pays the same 65.00."""
    rate = OvertimeRate(Decimal("1.25"), derived=False)

    _, (decision,) = hourly_paid(_event(), rate, _terms(commission=Decimal(336)))

    assert decision.amount == Decimal("65.00")


def test_a_band_that_pays_no_hour_leaves_the_commissions_out() -> None:
    """Quadri, art. 149: the average is no part of the normale retribuzione."""
    rate = OvertimeRate(Decimal("0.25"), derived=True, band=_band(hour_paid=False))

    _, (decision,) = hourly_paid(_event(), rate, _terms(commission=Decimal(336)))

    assert "hourly_base[commission_average]" not in decision.inputs
    assert decision.inputs["hourly_base_rate"] == Decimal(11)


@pytest.mark.parametrize(
    ("multiplier", "amount", "ratio"),
    [
        ("1.5", "62.00", Decimal("15.5") / Decimal(11)),
        ("1", "44.00", Decimal(1)),
        ("0.15", "5.40", Decimal("1.35") / Decimal(11)),
    ],
)
def test_the_premium_base_of_the_band_moves_the_premium(
    multiplier: str, amount: str, ratio: Decimal
) -> None:
    """The base salary alone is 9.00 an hour, the hour 11.00.

    4 x (11 + 50% x 9) = 62; no premium 44; 15% alone 4 x 1.35 = 5.40.  The
    superminimo is in the hour and not in the premium.
    """
    terms = _terms()
    band = _band(premium_base=_MINIMO)
    rate = OvertimeRate(Decimal(multiplier), derived=True, band=band)

    paid, (decision,) = hourly_paid(_event(), rate, terms)

    assert paid.hourly_rate == Decimal(11)
    assert paid.multiplier is not None
    assert paid.multiplier.quantize(Decimal("1e-20")) == ratio.quantize(
        Decimal("1e-20")
    )
    assert decision.amount == Decimal(amount)
    assert decision.inputs["multiplier_on_hour"] == paid.multiplier
    assert decision.inputs["premium_monthly_base"] == Decimal(1512)
    assert terms.asked == [
        _asked(overtime=True),
        _asked(_MINIMO, supplement=True),
    ]


def test_the_hour_base_of_the_band_replaces_that_of_the_ccnl() -> None:
    """The base salary alone, no superminimo: 1512 / 168 = 9.00 an hour."""
    terms = _terms()
    band = _band(hour_base=_MINIMO, premium_on_actual_pay=True)
    rate = OvertimeRate(Decimal(1), derived=True, band=band)

    paid, _ = hourly_paid(_event(), rate, terms)

    assert paid.hourly_rate == Decimal(9)
    assert terms.asked == [_asked(_MINIMO, overtime=True)]


def test_the_premium_base_applies_to_an_hour_of_the_caller() -> None:
    """At 12.00 an hour the 50% on 9.00 is 4.50: 16.50 / 12 = 1.375."""
    terms = _terms()
    rate = OvertimeRate(Decimal("1.5"), derived=True, band=_band(premium_base=_MINIMO))

    paid, decisions = hourly_paid(_event("12"), rate, terms)

    assert (paid.hourly_rate, paid.multiplier) == (Decimal(12), Decimal("1.375"))
    assert decisions == []
    assert terms.asked == [_asked(_MINIMO, supplement=True)]


@pytest.mark.parametrize("band", [None, _band(), _band(premium_base=_MINIMO)])
def test_the_hour_and_the_multiplier_of_the_caller_stay(
    band: OvertimeBand | None,
) -> None:
    """Nothing is derived without a band of the CCNL that says otherwise."""
    terms = _terms()
    derived = band is not None and band.premium_base is None
    rate = OvertimeRate(Decimal("1.5"), derived=derived, band=band)

    paid, decisions = hourly_paid(_event("12"), rate, terms)

    assert (paid.hourly_rate, paid.multiplier) == (Decimal(12), Decimal("1.5"))
    assert (decisions, terms.asked) == ([], [])


def test_without_a_base_the_hour_of_the_caller_is_missing() -> None:
    """A CCNL without a verified base derives no hour."""
    with pytest.raises(MissingRuleError) as missing:
        hourly_paid(_event(), OvertimeRate(Decimal(1), derived=False), HourlyTerms())

    assert missing.value.feature == "overtime"
    assert missing.value.as_of == _DAY
    assert f"{_FIELD} is not stated" in str(missing.value)
