"""Overtime by sub-sector and by population, read on the signed texts.

- Tessile-moda artigianato art. 43 (PDF pp. 77-78): the Settore Chimica,
  Gomma-Plastica, Vetro pays 25% day, 65% night, 60% holiday or Sunday and
  70% night holiday and Sunday night overtime; the Settore Ceramica 24%
  day, 45% night and 45% holiday overtime, no night holiday row (45%, the
  higher absorbs the lower). Both pay one day rate past 40 hours; a run
  stating no sub-sector keeps the Tessile/Moda rates.
- Dirigenza funzioni centrali art. 71 c. 1: overtime only for the dirigenti
  sanitari of art. 56; the stored prima and seconda fascia are owed none.
- Orafi argentieri art. 6: no night holiday overtime row; the caller states
  the multiplier, and the coverage note says so.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import (
    overtime_issues,
    resolve_overtime_rate,
)
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_DAY = date(2026, 3, 10)
_TESSILE = "tessile-moda-artigianato-confartigianato"
_DIRIGENZA = "dirigenza-funzioni-centrali-aran"
_ORAFI = "orafi-argentieri-industria-federorafi"


def _rate(
    subsector: str | None, kind: OvertimeKind, weekly_before: Decimal | None = None
) -> tuple[Decimal, str, set[str]]:
    """Resolve one overtime hour of Tessile-moda for ``subsector``.

    Returns:
        The multiplier, the band code and the issue codes.
    """
    ccnl, unknown = with_subsector(load_ccnl(_TESSILE), subsector, None)
    assert unknown is False
    event = OvertimeEvent(
        _DAY, Decimal(1), Decimal(30), kind=kind, weekly_hours_before=weekly_before
    )
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(ccnl, 2026))
    assert rate.band is not None
    issues = {i.code for i in overtime_issues(event, rate)}
    return rate.multiplier, rate.band.code, issues


_CHIMICA = [
    (OvertimeKind.WEEKDAY, "1.25", "OT_DIURNO_CHIMICA_VETRO"),
    (OvertimeKind.SATURDAY, "1.25", "OT_DIURNO_CHIMICA_VETRO"),
    (OvertimeKind.NIGHT, "1.65", "OT_NOTTURNO_CHIMICA_VETRO"),
    (OvertimeKind.HOLIDAY, "1.60", "OT_FESTIVO_CHIMICA_VETRO"),
    (OvertimeKind.SUNDAY, "1.60", "OT_FESTIVO_CHIMICA_VETRO"),
    (OvertimeKind.REST_DAY, "1.60", "OT_FESTIVO_CHIMICA_VETRO"),
    (OvertimeKind.NIGHT_HOLIDAY, "1.70", "OT_NOTTURNO_FESTIVO_CHIMICA_VETRO"),
    (OvertimeKind.NIGHT_SUNDAY, "1.70", "OT_NOTTURNO_DOMENICALE_CHIMICA_VETRO"),
]
_CERAMICA = [
    (OvertimeKind.WEEKDAY, "1.24", "OT_DIURNO_CERAMICA"),
    (OvertimeKind.NIGHT, "1.45", "OT_NOTTURNO_CERAMICA"),
    (OvertimeKind.HOLIDAY, "1.45", "OT_FESTIVO_CERAMICA"),
    (OvertimeKind.SUNDAY, "1.45", "OT_FESTIVO_CERAMICA"),
    (OvertimeKind.REST_DAY, "1.45", "OT_FESTIVO_CERAMICA"),
    (OvertimeKind.NIGHT_HOLIDAY, "1.45", "OT_NOTTURNO_FESTIVO_CERAMICA"),
    (OvertimeKind.NIGHT_SUNDAY, "1.45", "OT_NOTTURNO_CERAMICA"),
]
_MAIN = [
    (OvertimeKind.WEEKDAY, "1.30", "OT_DIURNO"),
    (OvertimeKind.NIGHT, "1.50", "OT_NOTTURNO"),
    (OvertimeKind.SUNDAY, "1.50", "OT_FESTIVO"),
    (OvertimeKind.NIGHT_HOLIDAY, "1.50", "OT_NOTTURNO_FESTIVO"),
    (OvertimeKind.NIGHT_SUNDAY, "1.50", "OT_NOTTURNO"),
]


@pytest.mark.parametrize(
    ("subsector", "kind", "multiplier", "code"),
    [
        *(("chimica", *row) for row in _CHIMICA),
        *(("vetro", *row) for row in _CHIMICA),
        *(("ceramica", *row) for row in _CERAMICA),
        *((None, *row) for row in _MAIN),
        *(("calzaturiero", *row) for row in _MAIN),
    ],
)
def test_tessile_overtime_by_subsector(
    subsector: str | None, kind: OvertimeKind, multiplier: str, code: str
) -> None:
    """Art. 43: each sector its own table; no sub-sector stays Tessile/Moda."""
    paid, band, _ = _rate(subsector, kind)
    assert (paid, band) == (Decimal(multiplier), code)


@pytest.mark.parametrize(
    ("subsector", "multiplier", "code"),
    [
        ("chimica", "1.25", "OT_DIURNO_EXTRA_CHIMICA_VETRO"),
        ("vetro", "1.25", "OT_DIURNO_EXTRA_CHIMICA_VETRO"),
        ("ceramica", "1.24", "OT_DIURNO_EXTRA_CERAMICA"),
        (None, "1.35", "OT_DIURNO_EXTRA"),
    ],
)
def test_tessile_day_rate_past_the_44th_hour(
    subsector: str | None, multiplier: str, code: str
) -> None:
    """Chimica and ceramica pay one rate past 40 hours; Tessile 35% past 44."""
    paid, band, issues = _rate(subsector, OvertimeKind.WEEKDAY, Decimal(45))
    assert (paid, band, issues) == (Decimal(multiplier), code, set())


def test_tessile_chimica_night_overtime_in_a_run() -> None:
    """Level 3 chimica, 10 night overtime hours: 65%, the 30% not added on top."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10), subsector="chimica"),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_TESSILE,
            level_code="3",
            opening_state=PeriodState.zero(),
            events=(
                OvertimeEvent(_DAY, Decimal(10), Decimal(20), kind=OvertimeKind.NIGHT),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = [
        d for d in result.decisions if d.reason_code == "ccnl_overtime_band_applied"
    ]
    assert decision.inputs["multiplier"] == Decimal("1.65")
    assert decision.inputs["band_code"] == "OT_NOTTURNO_CHIMICA_VETRO"
    (amount,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))
    assert amount == Decimal("330.00")


def test_dirigenza_overtime_scope_is_the_dirigenti_sanitari() -> None:
    """Art. 71 c. 1: overtime of art. 56 only; prima and seconda fascia none."""
    ccnl = load_ccnl(_DIRIGENZA)
    rules = ccnl.work_rules
    assert rules is not None
    basis = rules.capability_basis["overtime"]
    assert basis.kind == "none_by_law"
    assert "sets none" not in (basis.provenance.transformation or "")
    assert "Titolo V Capo I" in (basis.provenance.transformation or "")
    supplements = rules.time_supplements
    assert supplements is not None
    assert supplements.overtime_bands
    for band in supplements.overtime_bands:
        assert band.provenance is not None
        assert "dirigenti of art. 56" in (band.provenance.transformation or "")
    assert ccnl.parameters.hourly_divisor is not None
    assert ccnl.parameters.hourly_divisor.periods[-1].value == Decimal(165)
    assert supplements.hourly_base_provenance is None
    (note,) = [n for n in ccnl.coverage.notes if n.text.startswith("OVERTIME SCOPE")]
    assert "divided by 156" in note.text


def test_orafi_night_holiday_overtime_is_left_to_the_caller() -> None:
    """Art. 6 prints no night holiday row: the note says the caller states it."""
    ccnl = load_ccnl(_ORAFI)
    (note,) = [
        n for n in ccnl.coverage.notes if n.text.startswith("NIGHT HOLIDAY OVERTIME")
    ]
    assert note.capability == "overtime"
    assert "OvertimeEvent.multiplier" in note.text
    event = OvertimeEvent(
        _DAY, Decimal(1), Decimal(30), kind=OvertimeKind.NIGHT_HOLIDAY
    )
    with pytest.raises(MissingRuleError, match="no first-tier percentage"):
        resolve_overtime_rate(event, CCNLOvertimeBands.of(ccnl, 2026, "3"))
