"""A longer certificate that adds no waiting pay adjusts nothing."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.carenza_adjustment.rules import carenza_adjustment
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms
from italian_payroll_engine.types import present

_START = date(2026, 1, 28)


def test_one_more_day_below_the_threshold_gives_nothing_back() -> None:
    """Six days to seven: the waiting days of January are paid as before."""
    ccnl = load_ccnl("acconciatura-estetica-confartigianato")
    clause = present(present(ccnl.work_rules).sickness_rules)
    old = SicknessEpisode("same", _START, date(2026, 2, 2))
    terms = SicknessTerms(
        employed=(date(2026, 2, 1), date(2026, 2, 28)),
        rules=SickPayRules(load_sick_pay_rates(), True, clause),
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        history=SicknessHistory((old,)),
        counted=Decimal(5),
    )
    longer = SicknessEpisode("same", _START, date(2026, 2, 3))

    assert carenza_adjustment(longer, terms) is None
