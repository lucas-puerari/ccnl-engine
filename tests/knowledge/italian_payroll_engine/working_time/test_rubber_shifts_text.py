"""Signed base, PDF pp. 38-41, 60 and 67: shift, trip and sickness terms.

At level I (EUR 1,614.73 in January 2026), a continuous-cycle night
of eight hours earns 1,614.73 / 173 * 8 * 40% plus EUR 10.38 for the
night shift. The flat amount is excluded (Art. 12 c. 6), but Art. 57
admits the habitual rota percentage into TFR.
A non-habitual trip of more than 12 hours earns 30% of the daily quota:
1,614.73 / 25 * 30% = EUR 19.37676 before rounding (Art. 30).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.tfr.models import SupplementTfr

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def _rules() -> CCNLWorkRules:
    rules = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert rules is not None
    return rules


def _band(code: str) -> SupplementBand:
    supplements = _rules().time_supplements
    assert supplements is not None
    return next(b for b in supplements.supplement_bands if b.code == code)


def test_rotating_and_continuous_cycle_nights() -> None:
    """Art. 12 c. 4 n. 7 and Art. 13 c. 2, PDF pp. 38 and 40: 28% / 40%."""
    day = date(2026, 1, 1)
    assert _band("GP_TURNO_NOTTURNO").rate.value_at(day) == Decimal("0.28")
    cycle = _band("GP_TURNO_NOTTURNO_CICLO")
    assert cycle.role == "ciclo_continuo"
    assert cycle.rate.value_at(day) == Decimal("0.40")
    assert _band("GP_TURNO_DIURNO").rate.value_at(day) == Decimal("0.04")


def test_fixed_night_shift_by_level() -> None:
    """Art. 12 c. 5, PDF p. 38: I EUR 10.38, I on 18 shifts EUR 10.96."""
    day = date(2026, 1, 1)
    assert _band("GP_TURNO_NOTTURNO_FISSO_I").rate.value_at(day) == Decimal("10.38")
    frequent = _band("GP_TURNO_NOTTURNO_FISSO_I_18")
    assert frequent.rate.value_at(day) == Decimal("10.96")
    assert frequent.role == "turni_18_settimanali"
    assert _band("GP_TURNO_NOTTURNO_FISSO_Q").rate.value_at(day) == Decimal("15.61")
    assert _band("GP_TURNO_NOTTURNO_FISSO_Q_18").rate.value_at(day) == Decimal("16.22")


def test_all_fixed_night_shifts_are_out_of_tfr() -> None:
    """Art. 12 c. 6 p. 39: «non è computabile ... ivi compreso il TFR».

    At level D one EUR 12.95 night amount must not raise the TFR
    provision by EUR 0.96 (12.95 / 13.5, rounded). A percentage
    premium of 28% is a different item and is not excluded by c. 6.
    """
    supplements = _rules().time_supplements
    assert supplements is not None
    fixed = [
        band
        for band in supplements.supplement_bands
        if band.code.startswith("GP_TURNO_NOTTURNO_FISSO_")
    ]
    assert len(fixed) == 14
    assert all(band.tfr is SupplementTfr.EXCLUDED for band in fixed)
    day = date(2026, 1, 1)
    assert _band("GP_TURNO_NOTTURNO_FISSO_B_C_D").rate.value_at(day) == Decimal("12.95")
    assert (Decimal("12.95") / Decimal("13.5")).quantize(Decimal("0.01")) == Decimal(
        "0.96"
    )
    assert _band("GP_TURNO_NOTTURNO").tfr is SupplementTfr.IF_REGULAR


def test_rolling_sickness_window() -> None:
    """Art. 39 clarification 2, PDF p. 67: multiple events within 36 months."""
    rules = _rules()
    sickness = rules.sickness_rules
    assert sickness is not None
    assert sickness.cumulation is not None
    assert sickness.cumulation.window_years == 3
    for category in (WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO):
        cumulation = rules.sickness_rules_by_category[category].cumulation
        assert cumulation is not None
        assert cumulation.window_years == 3


def test_closed_festivity_list() -> None:
    """Art. 15 c. 1, PDF p. 41: Easter and patron, but not 4 October."""
    holiday_rule = _rules().sunday_holidays
    assert holiday_rule is not None
    holidays = holiday_rule.holidays
    assert "easter" in holidays
    assert "patron" in holidays
    assert "10-04" not in holidays
    assert "12-25" in holidays


def test_trip_allowance_base_and_habitual_rate() -> None:
    """Art. 30 cc. 1, 3 and note, PDF pp. 59-60: 30/20% of pay / 25."""
    travel = _rules().travel_allowance
    assert travel is not None
    assert travel.daily_share is not None
    share = travel.daily_share
    assert share.divisor == Decimal(25)
    assert share.rate == Decimal("0.30")
    assert share.habitual_rate == Decimal("0.20")
    assert share.partial_from_hours == Decimal(12)
    assert Decimal("1614.73") / 25 * share.rate == Decimal("19.37676")
