"""The notice of a seasonal contract whose business is not described."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.seasonal.validators import (
    SEASONAL_UNSTATED,
    seasonal_business_issue,
)
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    Permanent,
)

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.period.context.services import RunContext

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
) -> RunContext:
    employer = EmployerProfile(
        headcount=Headcount(20), subsector=subsector, options=options or {}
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
