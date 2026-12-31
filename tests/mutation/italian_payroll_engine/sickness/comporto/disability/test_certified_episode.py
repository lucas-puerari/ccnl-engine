"""The protected and paid days of an illness due to a certified disability."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.sickness.comporto.disability.models import (
    DisabilityBand,
    DisabilityExtension,
)
from italian_payroll_engine.sickness.issue.handlers import _certificate_unstated

_FROM = date(2026, 12, 4)
_RATE = Decimal("0.80")


def _rule(protected: int | None = 360, paid: int | None = 300) -> DisabilityExtension:
    return DisabilityExtension(
        valid_from=_FROM,
        bands=(DisabilityBand(seniority_months_from=0, extra_days=90),),
        rate=_RATE,
        protected_days=protected,
        paid_days=paid,
    )


@pytest.mark.parametrize(
    ("day", "certified", "days"),
    [
        pytest.param(date(2026, 12, 3), True, 0, id="eve"),
        pytest.param(_FROM, True, 360, id="first-day"),
        pytest.param(_FROM, False, 0, id="not-certified"),
    ],
)
def test_the_days_the_job_is_kept(day: date, certified: bool, days: int) -> None:
    """360 days from the first day of the rule, for a certified episode alone."""
    assert _rule().protected_on(day, certified=certified) == days
    assert _rule(None, None).protected_on(day, certified=certified) == 0


@pytest.mark.parametrize(
    ("count", "share"),
    [
        (180, None),
        (181, _RATE),
        (300, _RATE),
        (301, Decimal(0)),
        (360, Decimal(0)),
        (361, None),
    ],
)
def test_the_share_of_each_day(count: int, share: Decimal | None) -> None:
    """After 180 ordinary days: paid to 300, kept unpaid to 360."""
    assert _rule().certified_share(count, 180) == share
    assert _rule(None, None).certified_share(count, 180) is None


def test_the_extension_starts_on_its_effective_date_and_scales_to_one_day() -> None:
    """The eve adds nothing; 1% of 90 days floors to zero and is raised to one."""
    rule = _rule()
    assert rule.extra_days(0, date(2026, 12, 3)) == 0
    assert rule.extra_days(0, _FROM) == 90
    assert rule.scaled(Decimal(".01")).extra_days(0, _FROM) == 1


def _asked(rule: DisabilityExtension | None, *, stated: bool | None) -> tuple[Any, ...]:
    episode = SimpleNamespace(intensive_support_disability_illness=stated)
    ccnl = SimpleNamespace(disability_extension=rule)
    terms = SimpleNamespace(rules=SimpleNamespace(ccnl=ccnl))
    return _certificate_unstated(cast("Any", episode), cast("Any", terms))


def test_the_certificate_is_asked_where_an_episode_decides() -> None:
    """Not where the status of the worker extends the comporto, nor once stated."""
    (issue,) = _asked(_rule(), stated=None)
    assert issue.code == "sickness_intensive_support_unknown"
    assert issue.fact == "intensive_support_disability_illness"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert _asked(_rule(None, None), stated=None) == ()
    assert _asked(None, stated=None) == ()
    assert _asked(_rule(), stated=False) == ()
    no_rules = cast("Any", SimpleNamespace(rules=None))
    assert _certificate_unstated(cast("Any", None), no_rules) == ()
