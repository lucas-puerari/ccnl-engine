"""Revaluation of the TFR fund at 31 December, through the period calculation.

Art. 2120 c. 4 c.c. (Normattiva, in force from 11-4-1991,
https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:regio.decreto:1942-03-16;262~art2120)
revalues the TFR, "con esclusione della quota maturata nell'anno", at 31
December by 1.5% plus 75% of the yearly increase of the ISTAT FOI index;
c. 5 revalues a fraction of the year at termination.  D.Lgs. 47/2000 art.
11 cc. 3-4 (text in force until 31-12-2026) taxes the revaluation at 17%
and charges the tax to the fund.  ISTAT has not published the December
2026 index: the final branch runs on rules patched with a hypothetical one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import NoPensionFund, TfrFundBalance
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, calculate_period
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.severance.revaluation.rules import (
    YEAR_END,
    TfrRevaluation,
    revalue,
)
from italian_payroll_engine.severance.revaluation.services import (
    run_tfr_revaluation,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.sector.models import YearRules
    from italian_payroll_engine.severance.revaluation.models import TfrRevaluationRules

_FUND = TfrFundBalance(2025, Decimal("10000.00"))
_HIRED_2020 = EmploymentPeriod(date(2020, 1, 1))
_BUNDLED = BundledKnowledgeRepository()


class _Repository(BundledKnowledgeRepository):
    """Bundled rules with the revaluation of the year replaced."""

    def __init__(self, revaluation: TfrRevaluationRules | None) -> None:
        self._revaluation = revaluation

    def load_year_rules(
        self, year: int, sector: TaxSector, num_employees: int
    ) -> YearRules:
        rules = super().load_year_rules(year, sector, num_employees)
        return rules.model_copy(update={"tfr_revaluation": self._revaluation})


def _bundled_rules() -> TfrRevaluationRules:
    rules = _BUNDLED.load_year_rules(2026, TaxSector.INDUSTRIA, 50).tfr_revaluation
    assert rules is not None
    return rules


def _with_december(december: str, *, months: int = 12, **update: object) -> _Repository:
    """Return the bundled 2026 rules with a hypothetical December index.

    ``months`` keeps the indexes of the first months alone.

    Returns:
        A repository serving them, with ``update`` applied to the rules.
    """
    rules = _bundled_rules()
    index = rules.price_index
    index = index.model_copy(
        update={"december": Decimal(december), "monthly": index.monthly[:months]}
    )
    return _Repository(rules.model_copy(update={"price_index": index, **update}))


def _run(
    month: int = 12,
    *,
    repo: BundledKnowledgeRepository = _BUNDLED,
    kind: RunKind = RunKind.REGULAR,
    **kwargs: object,
) -> PeriodResult:
    kwargs.setdefault("employment_period", _HIRED_2020)
    return calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            seniority=new_hire(),
            tfr_treasury_fund=False,
            pension_fund=NoPensionFund(),
            run=PayrollRun(run_kind=kind, month=month, year=2026),
            **kwargs,  # type: ignore[arg-type]
        ),
        repo=repo,
        resolver=bundled_policies(),
    )


def _decisions(result: PeriodResult) -> list[CalculationDecision]:
    return [d for d in result.decisions if d.capability == "tfr_revaluation"]


def _decision(result: PeriodResult) -> CalculationDecision:
    (decision,) = _decisions(result)
    return decision


def _codes(result: PeriodResult) -> set[str]:
    return {issue.code for issue in result.issues}


def test_a_month_before_december_does_not_revalue() -> None:
    """The fund is revalued at 31 December only."""
    assert _decisions(_run(3, tfr_fund=_FUND)) == []


def test_revalued_fund_with_a_december_index() -> None:
    """10,000.00 revalued with a hypothetical December 2026 index of 103.7.

    Increase: 103.7 x 1.214 / 121.5 - 1 = 125.8918 / 121.5 - 1 =
    0.03614650206; rate: 0.015 + 0.75 x 0.03614650206 = 0.04210987654;
    revaluation: 10,000.00 x 0.04210987654 = 421.0987654 -> 421.10;
    substitute tax: 17% x 421.10 = 71.587 -> 71.59; net to the fund:
    421.10 - 71.59 = 349.51.
    """
    result = _run(repo=_with_december("103.7"), tfr_fund=_FUND)
    decision = _decision(result)
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "revalued"
    assert decision.amount == Decimal("421.10")
    assert decision.inputs["substitute_tax"] == Decimal("71.59")
    assert decision.inputs["net_revaluation"] == Decimal("349.51")
    assert decision.rule == "tax/2026/tfr-revaluation:rate"
    assert decision.source is not None
    assert "tax/2026/tfr-revaluation" in {r.identity.id for r in result.rulesets}
    assert "tfr_revaluation" not in {e.pay_item_kind for e in result.ledger_entries}


def test_revaluation_does_not_change_the_pay_of_the_run() -> None:
    """The fund grows; net pay and employer cost of December do not."""
    revalued = _run(repo=_with_december("103.7"), tfr_fund=_FUND)
    empty = _run(tfr_fund=TfrFundBalance(2025, Decimal("0.00")))
    assert revalued.period_net == empty.period_net
    assert revalued.period_employer_cost == empty.period_employer_cost


def test_unpublished_december_index_is_not_computed() -> None:
    """The bundle has no December 2026 index: incomplete, never final."""
    result = _run(tfr_fund=_FUND)
    decision = _decision(result)
    assert decision.status is CalculationStatus.INCOMPLETE
    assert decision.reason_code == "price_index_not_published"
    assert decision.amount is None
    assert decision.inputs["fund"] == Decimal("10000.00")
    assert not result.is_payable


@pytest.mark.parametrize(
    "repo",
    [_Repository(None), _with_december("103.7", year=2025)],
    ids=["no_rules", "rules_of_another_year"],
)
def test_rules_missing_for_the_year_are_not_computed(
    repo: BundledKnowledgeRepository,
) -> None:
    """Without the rules of the year the rate is unknown."""
    decision = _decision(_run(repo=repo, tfr_fund=_FUND))
    assert decision.reason_code == "price_index_not_published"
    assert decision.rule == "tax/2026/tfr-revaluation:rate"


def test_rules_without_identity_name_the_year() -> None:
    """A table without its ruleset block names the rule after the year."""
    decision = _decision(
        _run(repo=_with_december("103.7", ruleset=None), tfr_fund=_FUND)
    )
    assert decision.rule == "tax/2026/tfr-revaluation:rate"
    assert decision.rule_version == "2026"


def test_negative_rate_is_not_computed() -> None:
    """95 x 1.214 / 121.5 - 1 = -0.0508; 0.015 + 0.75 x -0.0508 < 0."""
    decision = _decision(_run(repo=_with_december("95"), tfr_fund=_FUND))
    assert decision.reason_code == "negative_rate"
    assert decision.status is CalculationStatus.INCOMPLETE
    assert Decimal(str(decision.inputs["rate"])) < 0


def test_hire_in_the_year_has_nothing_to_revalue() -> None:
    """Employed from 2026: no fund at 31 December 2025, no fact needed."""
    result = _run(employment_period=EmploymentPeriod(date(2026, 1, 1)))
    decision = _decision(result)
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "no_opening_fund"
    assert decision.amount == Decimal(0)
    assert decision.inputs["fund"] == Decimal("0.00")
    assert decision.inputs["moment"] == "year_end"
    assert "tfr_fund_unknown" not in _codes(result)
    assert "tfr_revaluation" not in {g.feature for g in result.capability_report.gaps}
    assert "tfr_revaluation" not in result.capability_report.rule_sources


def test_empty_fund_has_nothing_to_revalue() -> None:
    """A stated zero balance is revalued to zero, final."""
    decision = _decision(_run(tfr_fund=TfrFundBalance(2025, Decimal("0.00"))))
    assert (decision.reason_code, decision.amount) == ("no_opening_fund", Decimal(0))
    assert decision.inputs["fund"] == Decimal("0.00")
    assert decision.inputs["moment"] == "year_end"


@pytest.mark.parametrize(
    ("kwargs", "reason"),
    [
        ({}, "required_fact_missing"),
        ({"employment_period": None}, "required_fact_missing"),
        (
            {"tfr_fund": TfrFundBalance(2024, Decimal("10000.00"))},
            "fund_of_another_year",
        ),
    ],
    ids=["hired_before_the_year", "employment_not_tracked", "fund_of_2024"],
)
def test_fund_of_the_year_not_stated_is_a_missing_fact(
    kwargs: dict[str, Any], reason: str
) -> None:
    """The fund at 31 December 2025 is required: a missing_fact blocker."""
    result = _run(**kwargs)
    decision = _decision(result)
    assert (decision.status, decision.reason_code) == (
        CalculationStatus.INCOMPLETE,
        reason,
    )
    assert "tfr_fund_unknown" in _codes(result)
    assert ("missing_fact", "tfr_fund") in {
        (b.code.value, b.detail) for b in result.blockers
    }
    assert decision.inputs["moment"] == "year_end"
    assert decision.inputs["fund"] == "unknown"
    assert decision.inputs.get("fund_year") == (
        "2024" if reason == "fund_of_another_year" else None
    )
    (issue,) = (i for i in result.issues if i.code == "tfr_fund_unknown")
    assert issue.capability == "tfr_revaluation"
    assert issue.fact == "tfr_fund"
    assert issue.message.startswith(
        "tfr_revaluation: the TFR fund at 31 December 2025 is not stated"
    )


@pytest.mark.parametrize(
    ("month", "kind", "ended_on", "months", "amount"),
    [
        (5, RunKind.REGULAR, date(2026, 5, 20), 5, "266.15"),
        (5, RunKind.TERMINATION, date(2026, 5, 20), 5, "266.15"),
        (10, RunKind.TERMINATION, date(2026, 10, 10), 9, "428.56"),
        (11, RunKind.TERMINATION, date(2026, 11, 10), 10, "523.49"),
        (11, RunKind.TERMINATION, date(2026, 11, 30), 11, "513.51"),
        (1, RunKind.TERMINATION, date(2026, 1, 14), 0, "0.00"),
    ],
    ids=[
        "regular_last_month",
        "termination_run",
        "early_october",
        "early_november",
        "end_of_november",
        "early_january",
    ],
)
def test_termination_before_year_end_revalues_a_fraction(
    month: int, kind: RunKind, ended_on: date, months: int, amount: str
) -> None:
    """Art. 2120 c. 5: the months of the year and the index of the last one.

    Out on 20 May: five months (20 days of May count it whole), the May
    index 102.8: 0.015 x 5 / 12 + 0.75 x (102.8 x 1.214 / 121.5 - 1) =
    0.00625 + 0.02036543 = 0.02661543, the ISTAT coefficient for May;
    10,000.00 x 0.02661543 = 266.15.  Out on 10 October: nine months, the
    September index 104.3: 0.01125 + 0.75 x 0.04214156 = 0.04285617,
    428.56.  Out on 10 November: ten months, the October index 105.4:
    0.0125 + 0.75 x 0.05313251 = 0.05234938, 523.49.  Out on 30 November:
    eleven months, the November index 105.1: 0.01375 + 0.75 x 0.05013498
    = 0.05135123, 513.51.  Out on 14 January: no month, nothing to revalue.
    """
    period = EmploymentPeriod(date(2020, 1, 1), ended_on)
    decision = _decision(
        _run(month, kind=kind, employment_period=period, tfr_fund=_FUND)
    )
    assert decision.inputs["moment"] == "termination"
    assert decision.inputs["months"] == Decimal(months)
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "revalued",
        Decimal(amount),
    )


@pytest.mark.parametrize(
    ("month", "ended_on", "reason"),
    [
        (12, date(2026, 12, 15), "price_index_not_published"),
        (5, None, "termination_not_computed"),
    ],
    ids=["ends_mid_december", "no_end"],
)
def test_termination_without_its_index_or_day_is_not_computed(
    month: int, ended_on: date | None, reason: str
) -> None:
    """December is not published yet; a termination run needs its last day."""
    period = EmploymentPeriod(date(2020, 1, 1), ended_on)
    decision = _decision(
        _run(month, kind=RunKind.TERMINATION, employment_period=period, tfr_fund=_FUND)
    )
    assert decision.inputs["moment"] == "termination"
    assert decision.reason_code == reason
    assert decision.status is CalculationStatus.INCOMPLETE


def test_employment_ending_on_31_december_is_revalued_once() -> None:
    """The December run revalues the year; the termination run does not."""
    period = EmploymentPeriod(date(2020, 1, 1), date(2026, 12, 31))
    repo = _with_december("103.7")
    regular = _run(repo=repo, employment_period=period, tfr_fund=_FUND)
    termination = _run(
        repo=repo, kind=RunKind.TERMINATION, employment_period=period, tfr_fund=_FUND
    )
    assert _decision(regular).inputs["moment"] == "year_end"
    assert _decision(regular).amount == Decimal("421.10")
    assert _decisions(termination) == []


def test_not_computed_revaluation_is_unresolved() -> None:
    """An incomplete decision traces the capability unresolved."""
    result = _run(tfr_fund=_FUND)
    gaps = {gap.feature: gap.kind.value for gap in result.capability_report.gaps}
    assert gaps["tfr_revaluation"] == "unresolved"


def test_the_revaluation_carries_its_tax_and_its_net() -> None:
    """421.10 revalued, 71.59 of tax, 349.51 net; unknown amount, no net."""
    repo = _with_december("103.7")
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 27),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employer=EmployerProfile(headcount=Headcount(50)),
        seniority=new_hire(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=12, year=2026),
        employment_period=_HIRED_2020,
        tfr_fund=_FUND,
    )
    revaluation = run_tfr_revaluation(build_context(request, repo, bundled_policies()))

    assert revaluation is not None
    assert (revaluation.amount, revaluation.substitute_tax, revaluation.net) == (
        Decimal("421.10"),
        Decimal("71.59"),
        Decimal("349.51"),
    )
    unknown = TfrRevaluation("year_end", "x", CalculationStatus.INCOMPLETE, {})
    assert (unknown.substitute_tax, unknown.net) == (Decimal(0), None)


def test_a_household_charges_no_tax_to_the_fund() -> None:
    """Art. 11 c. 4 D.Lgs. 47/2000: the worker pays the 17%, 71.59, apart."""
    rules = _with_december("103.7").load_year_rules(2026, TaxSector.INDUSTRIA, 50)
    charged, whole = (
        revalue(YEAR_END, Decimal(10000), rules.tfr_revaluation, 2026, taxed=taxed)
        for taxed in (True, False)
    )

    assert charged.amount == whole.amount == Decimal("421.10")
    assert (charged.substitute_tax, charged.net) == (
        Decimal("71.59"),
        Decimal("349.51"),
    )
    assert "worker_substitute_tax" not in charged.inputs
    assert (whole.substitute_tax, whole.net) == (Decimal(0), Decimal("421.10"))
    assert whole.inputs["worker_substitute_tax"] == Decimal("71.59")
    assert whole.inputs["substitute_tax_rate"] == Decimal("0.17")
    assert whole.inputs["substitute_tax"] == Decimal(0)
    assert whole.inputs["net_revaluation"] == Decimal("421.10")
