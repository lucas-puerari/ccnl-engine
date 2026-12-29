"""The region of the domicilio fiscale, from the comune when not stated.

January 2026, Commercio level 4: with Alghero (A192) alone the run used to
block on the regional surtax; the comune names its region, IT-88.  Trento
and Bolzano keep their own codes.  An unknown comune leaves the region
unknown, and a region that contradicts the comune is still refused.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.input.services import period_request
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.surtax.jurisdiction.services import with_domicile_region
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
)

_ENGINE = PayrollEngine.bundled()


def _january(regione: str | None, comune: str | None) -> object:
    facts = replace(RESIDENT_ALGHERO, regione=regione, comune_belfiore=comune)
    return period(commercio_l4(), 1, facts=facts)


def test_the_comune_alone_makes_the_run_payable() -> None:
    """A192 alone pays as A192 with IT-88: same net, same decisions."""
    alone = _ENGINE.calculate_period(_january(None, "A192"))  # type: ignore[arg-type]
    both = _ENGINE.calculate_period(_january("IT-88", "A192"))  # type: ignore[arg-type]
    assert alone.is_payable
    assert alone.period_net == both.period_net
    assert alone.decisions == both.decisions


@pytest.mark.parametrize(
    ("comune", "regione"),
    [("A192", "IT-88"), ("L378", "IT-TN"), ("A952", "IT-BZ"), ("Z999", None)],
    ids=["alghero", "trento", "bolzano", "unknown"],
)
def test_the_region_of_the_comune(comune: str, regione: str | None) -> None:
    """Each comune's province names its region; an unknown code names none."""
    request = period_request(_january(None, comune))
    assert with_domicile_region(request, bundled_repository()).regione == regione


def test_a_stated_region_is_kept_and_a_contradiction_refused() -> None:
    """A stated region is not replaced; Rome in Sardinia is refused."""
    request = period_request(_january("IT-88", "A192"))
    assert with_domicile_region(request, bundled_repository()) is request
    with pytest.raises(InvalidInputError, match="domicilio fiscale"):
        _ENGINE.calculate_period(_january("IT-88", "H501"))  # type: ignore[arg-type]


def test_no_comune_leaves_the_region_unknown() -> None:
    """Without a comune nothing is derived: the run reports the residence."""
    request = period_request(_january(None, None))
    assert with_domicile_region(request, bundled_repository()) is request
