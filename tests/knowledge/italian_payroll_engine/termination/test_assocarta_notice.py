"""Carta e cartone Assocarta art. 31, read as derived (decision of 2026-12-17).

The text is an IPSOA reproduction of the 2021 CCNL; the 2026 ipotesi
leaves art. 31 unchanged. For either cause, from the 1st or the 15th:

- group A (and the quadri, art. 95): 2 months 15 days up to 5 years of
  service, 3 months 15 days over;
- group B: 1 month 15 days, then 2 months;
- group C: 1 month, then 1 month 15 days;
- groups D and E: 2 weeks, 14 days, at any service.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.termination.notice.types import NoticeStart

_WORK = load_ccnl("carta-cartone-assocarta").work_rules
_RULES = None if _WORK is None else _WORK.notice
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.census("carta-cartone-assocarta")
@pytest.mark.parametrize(
    ("level", "cause", "months", "expected"),
    [
        ("Q", _D, 60, (2, 15)),
        ("AS", _R, 61, (3, 15)),
        ("B2S", _D, 12, (1, 15)),
        ("B1", _R, 120, (2, 0)),
        ("C3", _D, 30, (1, 0)),
        ("C1S", _D, 72, (1, 15)),
        ("E", _R, 200, (0, 14)),
        ("D1", _D, 6, (0, 14)),
    ],
)
def test_the_band_of_each_group(
    level: str, cause: TerminationCause, months: int, expected: tuple[int, int]
) -> None:
    """Months and days of the band by group and service."""
    assert _RULES is not None
    band = _RULES.band(level, cause, months)

    assert band is not None
    assert (band.months, band.days) == expected


@pytest.mark.census("carta-cartone-assocarta")
def test_the_terms_run_from_the_first_or_the_fifteenth() -> None:
    """In the TFR base, derived until the signed text."""
    assert _RULES is not None
    assert _RULES.starts is NoticeStart.FIRST_OR_FIFTEENTH
    assert _RULES.tfr_base is True
    assert _RULES.provenance.status is ProvenanceStatus.DERIVED
