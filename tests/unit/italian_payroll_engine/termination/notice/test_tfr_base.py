"""Whether the indemnity is in the TFR base, by the band or by the CCNL."""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand


@pytest.mark.parametrize(
    ("ccnl", "band", "expected"),
    [
        (None, None, False),
        (True, None, True),
        (False, None, False),
        (None, True, True),
        (False, True, True),
        (True, False, False),
    ],
)
def test_the_band_speaks_before_the_ccnl(
    ccnl: bool | None, band: bool | None, expected: bool
) -> None:
    """Metalmeccanico artigianato: art. 67 says so, art. 62 does not."""
    work = load_ccnl("edilizia-ance").work_rules
    assert work is not None
    assert work.notice is not None
    rules = work.notice.model_copy(update={"tfr_base": ccnl})
    of_band = NoticeBand(
        levels=("1",), causes=(TerminationCause.DISMISSAL,), days=7, tfr_base=band
    )

    assert rules.in_tfr_base(of_band) is expected
