"""The contract of a run: INPS rules of its competence year, hourly divisor."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.period.context.agreement.services import (
    with_competence_contributions,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, calculate_period
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.flat_pay.rules import flat_pay_divisor
from tests.integration.italian_payroll_engine.year.builders import (
    NextYearRepository,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sector.models import YearRules

_CEILING_2027 = Decimal("130000.00")


class _Repository(NextYearRepository):
    """2026 rules for 2027, with a 2027 massimale of its own."""

    def load_year_rules(
        self, year: int, sector: TaxSector, num_employees: int
    ) -> YearRules:
        """Return the rules of ``year``; 2027 has a massimale of 130,000.

        Returns:
            The rules, labelled with ``year``.
        """
        rules = super().load_year_rules(year, sector, num_employees)
        if year != 2027 or rules.inps is None:
            return rules
        inps = rules.inps.model_copy(update={"ceiling": _CEILING_2027})
        return rules.model_copy(update={"inps": inps})


def _ceiling(run: PayrollRun, paid_on: date) -> object:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=run.year, month=run.month),
            payment_date=paid_on,
            ccnl_id="commercio-confcommercio",
            level_code="4",
            run=run,
        ),
        repo=_Repository(),
        resolver=bundled_policies(),
    )
    (decision,) = (
        d for d in result.decisions if d.capability == "ivs_ceiling_eligibility"
    )
    return decision.inputs["ceiling"]


def test_late_december_reads_the_massimale_of_its_competence_year() -> None:
    """December 2026 paid in 2027: 2026 massimale, 2027 IRPEF rules."""
    assert _ceiling(PayrollRun.regular(2026, 12), date(2027, 1, 13)) == Decimal(
        "122295.00"
    )
    assert _ceiling(PayrollRun.regular(2027, 1), date(2027, 1, 28)) == _CEILING_2027


def test_rules_of_the_competence_year_are_returned_unchanged() -> None:
    """A run paid in its own year keeps the rules it was given."""
    repository = _Repository()
    rules = repository.load_year_rules(2027, TaxSector.TERZIARIO, 50)

    assert (
        with_competence_contributions(repository, rules, 2027, TaxSector.TERZIARIO, 50)
        is rules
    )


class TestFlatPayDivisor:
    """A flat-pay regime divides its pay by the hours of the employment."""

    _REDUCED = "lavoro-domestico-convivente-orario-ridotto"

    def test_divisor_of_the_weekly_hours(self) -> None:
        """20 weekly hours: 20 x 52 / 12 = 86.67 instead of the file's 130."""
        ccnl = flat_pay_divisor(
            load_ccnl(self._REDUCED), WeeklyHours(Decimal(20)), "BS"
        )
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 3, 1)) == Decimal(
            "86.67"
        )

    def test_unchanged_without_weekly_hours(self) -> None:
        """Without the hours the divisor of the file stands."""
        ccnl = load_ccnl(self._REDUCED)
        assert flat_pay_divisor(ccnl, None, "BS") is ccnl

    def test_unchanged_outside_a_flat_pay_regime(self) -> None:
        """Commercio is not a flat-pay regime."""
        ccnl = load_ccnl("commercio-confcommercio")
        assert flat_pay_divisor(ccnl, WeeklyHours(Decimal(20)), "BS") is ccnl
