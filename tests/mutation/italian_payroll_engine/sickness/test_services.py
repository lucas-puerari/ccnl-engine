"""The daily-quota method of a sick day, read from the CCNL work rules."""

from __future__ import annotations

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.services import _method


def test_a_ccnl_without_work_rules_has_no_sick_day_method() -> None:
    """No sickness nor absence rules: no daily-quota method."""
    ccnl = load_ccnl("commercio-confcommercio").model_copy(update={"work_rules": None})
    assert _method(ccnl) is None


def test_the_sickness_rule_sets_the_quota_of_a_whole_month_only() -> None:
    """Gomma: 1/26 for sickness, the working days of the month for its pay."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    assert _method(ccnl) is DailyDivisorMethod.BY_26
    assert _method(ccnl, partial=True) is DailyDivisorMethod.BY_MONTH_HOURS


def test_a_sickness_quota_beside_a_fixed_one_holds_in_a_partial_month() -> None:
    """Domestic work: thirtieths for sickness, 1/26 for the absences."""
    ccnl = load_ccnl("lavoro-domestico-convivente")
    assert _method(ccnl) is DailyDivisorMethod.BY_30
    assert _method(ccnl, partial=True) is DailyDivisorMethod.BY_30


def test_without_a_sickness_quota_the_absence_rule_sets_it() -> None:
    """Multiservizi: 1/22 for both."""
    ccnl = load_ccnl("multiservizi-anip")
    assert _method(ccnl) is DailyDivisorMethod.BY_22
