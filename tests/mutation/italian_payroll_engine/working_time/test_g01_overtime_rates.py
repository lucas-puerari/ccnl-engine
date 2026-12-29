"""G01 overtime: the 48th weekly hour, ANCC art. 126 and Fiori art. 33.

``OvertimeEvent.weekly_hours_before`` counts every hour worked in the week:
the band 'eccedente la 48a ora' starts at 48.  Commercio art. 149, two hours
after 47: one at 15%, one at 20% (multiplier 1.175).  ANCC art. 126: 20%
up to the 48th hour, 35% on holidays, 55% at night; art. 121 ordinary night
25%.  Fiori art. 33: 30%, 55% beyond the 48th hour, 55% holiday, 70% night,
75% night-holiday; art. 31 holiday work 50%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period


def _multiplier(before: Decimal) -> Decimal:
    result = regular_period(
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        current_year=employment_only(),
        events=(
            OvertimeEvent(date(2026, 1, 15), Decimal(2), weekly_hours_before=before),
        ),
    )
    (decision,) = [
        d for d in result.decisions if d.reason_code == "ccnl_overtime_band_applied"
    ]
    multiplier = decision.inputs["multiplier"]
    assert isinstance(multiplier, Decimal)
    return multiplier


@pytest.mark.parametrize(
    ("before", "multiplier"),
    [
        (Decimal(40), Decimal("1.15")),
        (Decimal(47), Decimal("1.175")),
        (Decimal(48), Decimal("1.20")),
    ],
)
def test_the_twenty_percent_starts_after_the_48th_hour(
    before: Decimal, multiplier: Decimal
) -> None:
    """Hours 41-48 at 15%, beyond at 20%."""
    assert _multiplier(before) == multiplier


def _rates(
    slug: str, day: date = date(2026, 6, 1)
) -> dict[str, tuple[str, Decimal | None]]:
    work = load_ccnl(slug).work_rules
    assert work is not None
    assert work.time_supplements is not None
    supplements = work.time_supplements
    bands = {
        b.code: (str(b.rate.value_at(day)), b.hour_threshold_per_week)
        for b in supplements.overtime_bands
    }
    bands.update({
        b.code: (str(b.rate.value_at(day)), None) for b in supplements.supplement_bands
    })
    return bands


def test_ancc_rates_of_articles_121_to_132() -> None:
    """20/25/35/55% overtime, ordinary night 25%, rest day and holiday 35%."""
    assert _rates("distribuzione-cooperativa-ancc") == {
        "OT_DIURNO": ("0.20", None),
        "OT_DIURNO_EXTRA": ("0.25", 48),
        "OT_FESTIVO": ("0.35", None),
        "OT_NOTTURNO": ("0.55", None),
        "OT_NOTTURNO_FESTIVO": ("0.55", None),
        "ANCC_NOTTURNO": ("0.25", None),
        "ANCC_FESTIVO": ("0.35", None),
        "ANCC_RIPOSO": ("0.35", None),
    }


def test_fiori_rates_of_articles_31_and_33() -> None:
    """30/55/55/70/75% overtime, holiday and rest-day work 50%."""
    assert _rates("fiori-recisi-ancef") == {
        "OT_DIURNO": ("0.30", None),
        "OT_DIURNO_EXTRA": ("0.55", 48),
        "OT_FESTIVO": ("0.55", None),
        "OT_NOTTURNO": ("0.70", None),
        "OT_NOTTURNO_FESTIVO": ("0.75", None),
        "FIORI_FESTIVO": ("0.50", None),
        "FIORI_RIPOSO": ("0.50", None),
    }


def test_ced_rates_of_articles_104_to_118() -> None:
    """15/20/30/50% overtime, holiday and rest day 30%, shifts 15% (art. 111).

    Elastic clause hours 15% (art. 90).
    """
    assert _rates("ced-assoced") == {
        "OT_DIURNO": ("0.15", None),
        "OT_DIURNO_EXTRA": ("0.20", Decimal(48)),
        "OT_FESTIVO": ("0.30", None),
        "OT_NOTTURNO": ("0.50", None),
        "OT_NOTTURNO_FESTIVO": ("0.50", None),
        "CED_FESTIVO": ("0.30", None),
        "CED_RIPOSO": ("0.30", None),
        "U_DAY_SHIFT_0": ("0.15", None),
        "U_NIGHT_SHIFT_1": ("0.15", None),
        "OT_ELASTICA_COLLOCAZIONE": ("0.15", None),
        "OT_ELASTICA_AUMENTO": ("0.15", None),
    }


@pytest.mark.census("ortofrutticoli-agrumari")
def test_ortofrutticoli_rates_of_articles_48_to_55() -> None:
    """35/42/50/60% overtime; shift night 15%, Sunday and rest day 30%."""
    assert _rates("ortofrutticoli-agrumari") == {
        "OT_ORDINARIO": ("0.35", None),
        "OT_FESTIVO": ("0.42", None),
        "OT_NOTTURNO": ("0.50", None),
        "OT_FESTIVO_NOTTURNO": ("0.60", None),
        "ORTO_NOTTURNO_TURNI": ("0.15", None),
        "ORTO_DOMENICA": ("0.30", None),
        "ORTO_RIPOSO": ("0.30", None),
        "ORTO_FESTIVO": ("0.30", None),
        "U_NIGHT_SHIFT_0": ("0.15", None),
    }


def test_studi_rest_day_takes_the_premium_alone() -> None:
    """Studi art. 97 F: the hours on the rest day take the 30% premium alone."""
    rates = _rates("studi-professionali-confprofessioni", date(2026, 12, 4))
    assert rates["STUDI_RIPOSO"] == ("0.30", None)
    assert rates["STUDI_FESTIVO"] == ("0.30", None)
