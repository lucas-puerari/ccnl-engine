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
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands

_HIRED = date(2026, 6, 1)
_FIPE = "pubblici-esercizi-fipe-angem"
_TURISMO = "turismo-federalberghi"


def _term(exclusion: NaspiExclusion) -> FixedTerm:
    return FixedTerm(
        renewals=0, naspi_exclusion=exclusion, term_ends_on=date(2026, 9, 30)
    )


_SEASONAL = _term(NaspiExclusion.SEASONAL)
_PLAIN = _term(NaspiExclusion.NONE)


def _banked(ccnl: str, contract: FixedTerm | Permanent, business: str) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), options={"seasonal_business": business}
            ),
            facts=PeriodFacts(
                events=(OvertimeEvent(date(2026, 7, 10), Decimal(10), banked=True),)
            ),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "overtime_earning"),
        Decimal(0),
    )


def test_the_hours_of_a_worker_of_the_clause_are_rested() -> None:
    """The rest replaces the whole treatment: EUR 0 in the month."""
    assert _banked(_FIPE, _SEASONAL, "seasonal") == Decimal(0)


@pytest.mark.parametrize(
    ("ccnl", "contract", "business"),
    [
        (_FIPE, _SEASONAL, "ordinary"),
        (_FIPE, _PLAIN, "seasonal"),
        (_FIPE, Permanent(), "seasonal"),
        (_TURISMO, _SEASONAL, "seasonal"),
    ],
    ids=[
        "fipe-ordinary-business",
        "fipe-not-seasonal",
        "fipe-permanent",
        "turismo-seasonal",
    ],
)
def test_the_hours_of_any_other_worker_are_refused(
    ccnl: str, contract: FixedTerm | Permanent, business: str
) -> None:
    """Outside the clause there is no rest in place of the pay."""
    with pytest.raises(MissingRuleError, match="the hours are to be paid"):
        _banked(ccnl, contract, business)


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
