"""The notice of a seasonal contract whose business is not described."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.seasonal.validators import (
    SEASONAL_RATE_EXCLUDED,
    SEASONAL_UNSTATED,
    seasonal_business_issue,
    seasonal_rate_excluded_issue,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    Permanent,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_FIPE = load_ccnl("pubblici-esercizi-fipe-angem")
_TERM = date(2026, 9, 30)
_LATE = EmploymentPeriod(date(2026, 6, 1), date(2026, 10, 3))
_ON_TIME = EmploymentPeriod(date(2026, 6, 1), _TERM)
_SEASONAL = FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=_TERM)
_SUPPLEMENT = "the supplement of the seasonal pay"
_RATEI = "the ratei in 26ths of the days past the agreed term"


@dataclass(frozen=True)
class _Request:
    contract_type: object
    employment_period: EmploymentPeriod
    employer: EmployerProfile


@dataclass(frozen=True)
class _Contract:
    ccnl: CCNL


@dataclass(frozen=True)
class _Ctx:
    request: _Request
    contract: _Contract = field(default_factory=lambda: _Contract(_FIPE))


def _ctx(
    contract: object = _SEASONAL,
    period: EmploymentPeriod = _ON_TIME,
    subsector: str | None = None,
    options: dict[str, str] | None = None,
    ccnl: CCNL = _FIPE,
    rate: str | None = None,
) -> RunContext:
    employer = EmployerProfile(
        headcount=Headcount(20),
        subsector=subsector,
        options=options or {},
        seasonal_rate=None if rate is None else Decimal(rate),
    )
    request = _Request(contract, period, employer)
    return cast("RunContext", _Ctx(request, _Contract(ccnl)))


@pytest.mark.parametrize(
    ("period", "subsector", "left"),
    [
        (_ON_TIME, None, _SUPPLEMENT),
        (_LATE, None, f"{_SUPPLEMENT} and {_RATEI}"),
        (_LATE, "stabilimenti_balneari", _RATEI),
    ],
    ids=["on-time", "late", "late-seaside"],
)
def test_the_notice_names_what_the_default_leaves_out(
    period: EmploymentPeriod, subsector: str | None, left: str
) -> None:
    """A provisional notice of the options fact that does not block."""
    issue = seasonal_business_issue(_ctx(period=period, subsector=subsector))

    assert issue is not None
    assert SEASONAL_UNSTATED == "option_seasonal_business_unstated"
    assert (issue.code, issue.capability) == (SEASONAL_UNSTATED, "base_salary")
    assert (issue.status, issue.fact) == (CalculationStatus.PROVISIONAL, "options")
    assert not issue.blocks
    assert issue.message == (
        "the contract is seasonal and the employer does not state whether its "
        "business closes to the public in the year: the amounts shown take an "
        f"ordinary business, without {left}; state "
        "EmployerProfile.options['seasonal_business'] (ordinary, seasonal)"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(contract=Permanent()),
        _ctx(contract=FixedTerm(term_ends_on=_TERM), period=_LATE),
        _ctx(period=_LATE, options={"seasonal_business": "ordinary"}),
        _ctx(period=_LATE, options={"seasonal_business": "seasonal"}),
        _ctx(subsector="stabilimenti_balneari"),
        _ctx(period=_LATE, ccnl=load_ccnl("turismo-federalberghi")),
        _ctx(
            period=_LATE,
            ccnl=load_ccnl("turismo-federalberghi").model_copy(
                update={"work_rules": None}
            ),
        ),
    ],
    ids=[
        "permanent",
        "not-seasonal",
        "ordinary-stated",
        "seasonal-stated",
        "seaside-on-time",
        "ccnl-without-clauses",
        "ccnl-without-work-rules",
    ],
)
def test_no_notice_when_nothing_is_left_out(ctx: RunContext) -> None:
    """Nothing lost by the default, or the choice stated."""
    assert seasonal_business_issue(ctx) is None


def test_a_rate_the_balneari_are_not_paid_is_said() -> None:
    """Art. 240 c. 3: the rate stated is left out, and the run says so."""
    issue = seasonal_rate_excluded_issue(
        _ctx(subsector="stabilimenti_balneari", rate="0.25")
    )

    assert issue is not None
    assert SEASONAL_RATE_EXCLUDED == "seasonal_rate_excluded"
    assert (issue.code, issue.capability) == (SEASONAL_RATE_EXCLUDED, "base_salary")
    assert (issue.status, issue.fact) == (
        CalculationStatus.PROVISIONAL,
        "seasonal_rate",
    )
    assert not issue.blocks
    assert issue.message == (
        "the CCNL leaves the seasonal supplement out of the sub-sector "
        "stabilimenti_balneari: the EmployerProfile.seasonal_rate stated is not "
        "paid; state a supplement a territorial agreement owes to this "
        "sub-sector as a second-level element"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(subsector="stabilimenti_balneari"),
        _ctx(subsector="stabilimenti_balneari", rate="0"),
        _ctx(subsector="alberghi_diurni", rate="0.25"),
        _ctx(rate="0.25", ccnl=load_ccnl("commercio-confcommercio")),
    ],
    ids=["unstated", "zero", "day-hotel", "no-supplement"],
)
def test_a_rate_paid_or_not_stated_has_no_notice(ctx: RunContext) -> None:
    """Nothing is left out."""
    assert seasonal_rate_excluded_issue(ctx) is None
