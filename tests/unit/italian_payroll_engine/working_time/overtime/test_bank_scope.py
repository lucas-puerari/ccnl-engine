"""Whom the CCNL keeps the rest in place of overtime to.

- Pubblici esercizi art. 127: "lavoratori stagionali in aziende di stagione",
  the seasonal term (art. 89 c. 2) of a seasonal business (c. 1).
- Turismo art. 114 bis c. 5 has expired since 1 July 2024: no worker rests
  the overtime in place of its pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.inputs import (
    FixedTerm,
)
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from tests.unit.italian_payroll_engine.builders import run_context

_FIPE = "pubblici-esercizi-fipe-angem"


def _term(exclusion: NaspiExclusion) -> FixedTerm:
    return FixedTerm(
        renewals=0, naspi_exclusion=exclusion, term_ends_on=date(2026, 9, 30)
    )


_SEASONAL = _term(NaspiExclusion.SEASONAL)


@pytest.mark.parametrize("missing", ["work_rules", "time_supplements"])
def test_a_ccnl_without_time_supplements_has_no_bank(missing: str) -> None:
    """Without work rules or time supplements there are no bands and no bank."""
    fipe = load_ccnl(_FIPE)
    assert fipe.work_rules is not None
    rules = fipe.work_rules.model_copy(update={"time_supplements": None})
    bare = fipe.model_copy(
        update={"work_rules": None if missing == "work_rules" else rules}
    )
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=bare, tctx=SimpleNamespace(competence=SimpleNamespace(year=2026))
        ),
        request=SimpleNamespace(
            level_code="4",
            employer=EmployerProfile(headcount=Headcount(20)),
            roles=None,
            events=(),
            weekly_rest_day=Weekday.SUNDAY,
            work_pattern=None,
            weekly_hours=None,
            full_time_weekly_hours=None,
            full_time_week_days=None,
            contract_type=_SEASONAL,
        ),
    )

    bands = CCNLOvertimeBands.of_run(ctx)  # type: ignore[arg-type]

    assert (bands.bands, bands.bank_share, bands.bank_source) == ((), None, None)
    assert bands.ccnl_id == _FIPE


@pytest.mark.parametrize(
    ("term", "share"),
    [(_SEASONAL, Decimal(0)), (_term(NaspiExclusion.REPLACEMENT), None)],
    ids=["seasonal-worker", "replacement"],
)
def test_the_bank_is_kept_to_the_seasonal_workers(
    term: FixedTerm, share: Decimal | None
) -> None:
    """Art. 127: both the seasonal term and the seasonal business."""
    employer = EmployerProfile(
        headcount=Headcount(20), options={"seasonal_business": "seasonal"}
    )
    context = run_context(
        _FIPE,
        "4",
        employer=employer,
        contract_type=term,
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
    )

    bands = CCNLOvertimeBands.of_run(context)

    assert bands.bank_share == share
    assert (bands.bank_source is None) is (share is None)
