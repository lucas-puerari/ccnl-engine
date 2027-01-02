"""The lavoro supplementare of the Studi professionali (Art. 42 c. 3).

"Le ore di lavoro supplementare verranno retribuite con la quota oraria
della retribuzione di fatto e la maggiorazione forfetaria convenzionalmente
determinata nella misura del 40%".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.models import WorkKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.services import resolve_work_event


def test_the_supplementary_hours_take_40_percent() -> None:
    """One band for the part-time supplementary hours, from the 2024 text."""
    work = load_ccnl("studi-professionali-confprofessioni").work_rules
    assert work is not None
    assert work.time_supplements is not None
    (band,) = [
        b
        for b in work.time_supplements.overtime_bands
        if WorkKind.SUPPLEMENTARE in b.applies_to_kinds
    ]

    assert band.rate.value_at(date(2024, 3, 1)) == Decimal("0.40")


def test_sanita_privata_pays_the_supplementary_hours_15_percent() -> None:
    """Art. 22 (CCNL 8 October 2020, p. 25): 'una maggiorazione pari al 15%'."""
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    assert work.time_supplements is not None
    (band,) = [
        b
        for b in work.time_supplements.overtime_bands
        if WorkKind.SUPPLEMENTARE in b.applies_to_kinds
    ]

    assert band.rate.value_at(date(2026, 3, 1)) == Decimal("0.15")


@pytest.mark.census("sanita-privata-aiop-aris")
def test_sanita_privata_takes_the_supplementary_hour_into_the_tfr() -> None:
    """Arts. 22 and 73: of 4 x 10.00 x 1.15 = 46.00 the base holds 40.00."""
    chain = MonthlyPayChain(Decimal(1560), Decimal(0), ())
    ccnl = load_ccnl("sanita-privata-aiop-aris")
    terms = HourlyTerms(ccnl=ccnl, chain=chain, pay_chain=chain)
    assert terms.supplements is not None
    bands = CCNLOvertimeBands(terms.supplements.overtime_bands)
    event = OvertimeEvent(
        date(2026, 3, 10), Decimal(4), kind=OvertimeKind.SUPPLEMENTARY
    )
    result = resolve_work_event(event, bands, terms)
    assert isinstance(result.event, OvertimeEvent)
    assert result.event.multiplier == Decimal("1.15")
    assert result.tfr.included == Decimal("40.00")
