"""Chimica art. 9 H: the amount in cifra on the night overtime of a shift.

"Per il lavoro effettuato in turno notturno [...] per le prestazioni effettivamente
svolte": 13.50 EUR every eight hours, 15.50 from 1 July 2027, on an added night
shift too (declared reading).  "L'importo definito non ha riflesso alcuno su altri
istituti" and "è escluso dalla base di calcolo del trattamento di fine rapporto".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import (
    PolicyContext,
    PolicyResolver,
    _Rule,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.regime.models import EmployerActivity, EmploymentSector
from italian_payroll_engine.regime.requirement.rules import RegimeFacts
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.supplement.models import (
    SupplementBand,
    SupplementWork,
)
from italian_payroll_engine.working_time.supplement.overtime.handlers import (
    _handle_overtime,
    shift_amount,
)
from italian_payroll_engine.working_time.tfr.models import (
    SupplementTfr,
    SupplementTfrRule,
)

_O = OvertimeKind
_CODE = "CHIM_TURNO_NOTTURNO_CIFRA"
_CYCLE = frozenset({"turno_3x7"})


@pytest.mark.parametrize(
    ("day", "sector", "rate"),
    [
        (date(2027, 6, 30), None, "1.6875"),
        (date(2027, 7, 1), None, "1.9375"),
        (date(2027, 7, 1), "fibre", "0.75"),
    ],
)
def test_the_rate_of_the_day(day: date, sector: str | None, rate: str) -> None:
    """13.50, 15.50 and 6 EUR over eight hours."""
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    supplements = (
        rules.subsector_rules[sector].time_supplements
        if sector
        else rules.time_supplements
    )
    assert supplements is not None
    (band,) = (b for b in supplements.supplement_bands if b.code == _CODE)

    assert band.rate.value_at(day) == Decimal(rate)


@pytest.mark.parametrize("change", [{"added": False}, {"fixed_per_hour": False}])
def test_only_an_added_amount_per_hour_is_paid_on_overtime(
    change: dict[str, bool],
) -> None:
    """A percentage or the band of the work has its own overtime bands."""
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = rules.time_supplements.supplement_bands
    (band,) = (b for b in bands if b.code == _CODE)

    with pytest.raises(ValidationError):
        SupplementBand.model_validate({**band.model_dump(), **change})


_CCNL = load_ccnl("chimica-farmaceutica-federchimica")
_REGIME = bundled_repository().load_variable_pay_rules(2026).notte_festivi_turni


def _overtime_terms(
    *,
    starts: date = date(2019, 1, 1),
    night_taxed: bool = False,
    band_tfr: SupplementTfr | None = SupplementTfr.INCLUDED,
    first_band_covers_overtime: bool = True,
) -> HourlyTerms:
    """Chimica with the amount of the night overtime inside the TFR base.

    Returns:
        The hourly terms; with ``night_taxed`` the band of the night shift
        asks the ordinary tax.
    """
    rules = _CCNL.work_rules
    assert rules is not None
    supplements = rules.time_supplements
    assert supplements is not None
    (cifra,) = (b for b in supplements.supplement_bands if b.code == _CODE)
    hours = cifra.overtime
    assert hours is not None
    period = cifra.rate.periods[0].model_copy(
        update={"valid_from": starts, "valid_until": None, "value": Decimal("1.6875")}
    )
    cifra = cifra.model_copy(
        update={
            "tfr": band_tfr,
            "rate": TimeSeries(periods=(period,)),
        }
    )
    other_role = cifra.model_copy(
        update={
            "code": "OTHER_ROLE",
            "overtime": (
                hours.model_copy(update={"roles": ("guardian",)})
                if first_band_covers_overtime
                else None
            ),
        }
    )
    night = tuple(
        b.model_copy(update={"ordinary_tax": night_taxed})
        for b in supplements.supplement_bands
        if b.work is SupplementWork.NIGHT_SHIFT and not b.added
    )
    changed = supplements.model_copy(
        update={"supplement_bands": (other_role, cifra, *night)}
    )
    fallback = SupplementTfrRule(
        overtime=SupplementTfr.EXCLUDED,
        premiums=SupplementTfr.IF_REGULAR,
        provenance=cifra.provenance,
    )
    ccnl = _CCNL.model_copy(
        update={
            "work_rules": rules.model_copy(
                update={"time_supplements": changed, "supplement_tfr": fallback}
            )
        }
    )
    return HourlyTerms(ccnl=ccnl, level_code="D1", roles=_CYCLE)


def _ctx(terms: HourlyTerms, *, regime: bool = False) -> _EventHandlerCtx:
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    payment = date(2026, 9, 25)
    return _EventHandlerCtx(
        evt_id="night",
        cp=CompetencePeriod(year=2026, month=9),
        payment_date=payment,
        resolver=bundled_policies(),
        context=PolicyContext(year=2026, as_of=payment),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        overtime_bands=CCNLOvertimeBands(rules.time_supplements.overtime_bands),
        hourly=terms,
        work_time_regime=_REGIME if regime else None,
    )


_UNDECLARED_INCOME = RegimeFacts(
    sector=EmploymentSector.PRIVATE, activity=EmployerActivity.OTHER
)
_ELIGIBLE = replace(_UNDECLARED_INCOME, prior_income=Decimal(20000))
_PRICED = OvertimeEvent(
    date(2026, 9, 10),
    Decimal(8),
    kind=_O.NIGHT,
    hourly_rate=Decimal(10),
    weekly_hours_before=Decimal(40),
)


@pytest.mark.parametrize(
    ("event", "terms"),
    [
        pytest.param(
            _PRICED, _overtime_terms(starts=date(2027, 1, 1)), id="future-rate"
        ),
        pytest.param(
            replace(_PRICED, multiplier=Decimal("1.5")),
            _overtime_terms(),
            id="stated-multiplier",
        ),
        pytest.param(_PRICED, HourlyTerms(), id="no-supplements"),
    ],
)
def test_shift_amount_requires_an_active_band_and_derived_overtime_rate(
    event: OvertimeEvent, terms: HourlyTerms
) -> None:
    """Without an applicable clause, or on caller-priced overtime, add nothing."""
    assert shift_amount(event, terms) is None


@pytest.mark.parametrize(
    "first_band_covers_overtime",
    [pytest.param(True, id="other-role"), pytest.param(False, id="no-overtime-clause")],
)
def test_an_inapplicable_band_does_not_end_the_search(
    first_band_covers_overtime: bool,
) -> None:
    """Skip the inapplicable first band and pay 8 x 1.6875 under the next."""
    terms = _overtime_terms(first_band_covers_overtime=first_band_covers_overtime)

    found = shift_amount(_PRICED, terms)

    assert found is not None
    assert (found.band.code, found.rate, found.hours, found.amount) == (
        _CODE,
        Decimal("1.6875"),
        Decimal(8),
        Decimal("13.50"),
    )


@pytest.mark.parametrize(
    "band_tfr",
    [
        pytest.param(SupplementTfr.INCLUDED, id="band"),
        pytest.param(None, id="agreement"),
    ],
)
def test_the_amount_joins_the_bases_of_the_overtime(
    band_tfr: SupplementTfr | None,
) -> None:
    """Add 13.50 to INPS and IRPEF and count it as a regular shift for TFR."""
    effect = _handle_overtime(_PRICED, _ctx(_overtime_terms(band_tfr=band_tfr)))

    overtime, amount = (item.amount for item in effect.items)
    assert amount == Decimal("13.50")
    assert effect.inps_delta == overtime + amount
    assert effect.irpef_delta == overtime + amount
    assert effect.tfr_delta == Decimal("13.50")
    assert effect.work_tfr.included == Decimal("13.50")


def test_the_shift_has_its_own_cash_posting() -> None:
    """Keep the overtime posting and post 8 x 1.6875 on a distinct shift line."""
    effect = _handle_overtime(_PRICED, _ctx(_overtime_terms()))

    overtime, shift = effect.intents
    assert overtime.source_item_id == "night"
    assert (shift.source_item_id, shift.amount) == ("night_shift", Decimal("13.50"))
    assert [item.item_id for item in effect.items] == ["night", "night_shift"]


def test_the_shift_decision_sits_between_the_overtime_and_its_tax_decision() -> None:
    """Keep the decisions for pricing both lines and separately taxing the shift."""
    ctx = replace(_ctx(_overtime_terms(), regime=True), worker_facts=_ELIGIBLE)

    effect = _handle_overtime(_PRICED, ctx)

    overtime, shift, tax = effect.decisions
    assert overtime.capability == "overtime"
    assert (shift.capability, shift.inputs["band_code"], shift.amount) == (
        "shift_work",
        _CODE,
        Decimal("13.50"),
    )
    assert tax.capability == "notte_festivi_turni_substitute_tax"


def test_the_shift_adds_its_amount_to_the_policy_substitute_base() -> None:
    """A substitute policy on shift earnings adds 8 x 1.6875 to its tax base."""
    ctx = _ctx(_overtime_terms())
    shift = _Rule(
        policy_id="shift-policy",
        policy_version="1",
        kinds=("night_holiday_shift_earning",),
        effective_from=date(2026, 1, 1),
        effective_until=None,
        tax="substitute",
        contribution="included",
        tfr="special",
        cost="employee_cash",
        legal_basis="Synthetic earnings policy",
    )
    overtime = replace(
        shift, policy_id="overtime-policy", kinds=("overtime_earning",), tax="ordinary"
    )
    resolver = PolicyResolver([shift, overtime])

    effect = _handle_overtime(_PRICED, replace(ctx, resolver=resolver))

    assert effect.substitute_delta == Decimal("13.50")


def test_the_amount_draws_on_the_cap_of_the_work_time_regime() -> None:
    """The shift amount is taxed apart, and asks the prior income."""
    ctx = _ctx(_overtime_terms(), regime=True)
    ctx = replace(ctx, worker_facts=_ELIGIBLE)

    effect = _handle_overtime(_PRICED, ctx)

    assert effect.regime_cap_used == Decimal("13.50")


def test_the_issues_of_the_amount_are_kept() -> None:
    """Without the prior income the regime of the shift amount is open."""
    ctx = _ctx(_overtime_terms(), regime=True)
    effect = _handle_overtime(_PRICED, replace(ctx, worker_facts=_UNDECLARED_INCOME))

    assert [i.fact for i in effect.issues] == ["employment_income"]


def test_the_amount_follows_the_tax_of_the_night_shift_band() -> None:
    """A night band at the ordinary tax leaves the amount out of the regime."""
    ctx = _ctx(_overtime_terms(night_taxed=True), regime=True)
    ctx = replace(ctx, worker_facts=_ELIGIBLE)

    effect = _handle_overtime(_PRICED, ctx)

    assert effect.regime_cap_used == Decimal(0)
