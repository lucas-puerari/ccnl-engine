"""A national holiday falling in a sickness: the CCNL target of the day.

Studi professionali art. 124: the employer tops the INPS indemnity of a
festività in a sickness up to 100% of the pay.  A Studi impiegato of
level 3 sick from Monday 27 April to Friday 8 May 2026 is paid in May at
75% on days 4-20 (art. 117); Friday 1 May reaches 100%: the integration
of May rises by 25% of the daily quota, 459.41 / 7 = 65.63, by 16.41, from
114.85 to 131.26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday

_MAY_1 = date(2026, 5, 1)


def test_clause_without_categories_covers_unknown_category() -> None:
    """An unrestricted clause covers every category, even if unknown."""
    holiday = SicknessHoliday(
        rate=Decimal(1), provenance=RuleProvenance(status=ProvenanceStatus.MISSING)
    )

    assert holiday.covers(None) is True


def _rules(*, holiday: bool) -> SickPayRules:
    rules = SimpleNamespace(
        holiday=SimpleNamespace(rate=Decimal(1)) if holiday else None
    )
    return SickPayRules(
        inps=cast("object", None),  # type: ignore[arg-type]
        inps_cover=True,
        ccnl=cast("object", rules),  # type: ignore[arg-type]
        holidays=frozenset({_MAY_1}),
    )


def _day(*, beyond: bool = False) -> CcnlDay:
    return CcnlDay(
        beyond_comporto=beyond, rate=Decimal("0.75"), carenza_rate=Decimal(0)
    )


def test_the_target_rises_only_on_a_holiday_within_the_comporto() -> None:
    """The holiday and its carenza reach 100%; other days and the comporto do not."""
    treatment = _rules(holiday=True)._with_holidays(lambda _i, _d: _day())
    assert treatment(5, _MAY_1) == CcnlDay(False, Decimal(1), Decimal(1))
    assert treatment(5, date(2026, 5, 4)) == _day()
    beyond = _rules(holiday=True)._with_holidays(lambda _i, _d: _day(beyond=True))
    assert beyond(5, _MAY_1) == _day(beyond=True)


def test_without_the_clause_the_treatment_is_unchanged() -> None:
    """No holiday rule: the treatment of the CCNL itself."""

    def plain(_index: int, _day_date: date) -> CcnlDay:
        return _day()

    assert _rules(holiday=False)._with_holidays(plain) is plain
