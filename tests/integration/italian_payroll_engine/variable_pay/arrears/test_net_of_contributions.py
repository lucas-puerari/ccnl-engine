"""The separate tax of arrears is due on them net of the worker's INPS.

AdE, istruzioni CU 2026, punti 511-516 (p. 43): the arrears of earlier years
"soggetti a tassazione separata, al netto dei contributi previdenziali e
assistenziali a carico del dipendente" (PDF sha256
a6ccf7cf53edcbd0d084c2266868649f8d17c348644401b540efd5e3fc95e841); art. 51
c. 2 lett. a TUIR: the contributions paid by law are no income (Normattiva
page sha256 e60699037935308a9289fb6b46d10f6c1b8c4f4100251300a175cee7d16aa2aa).

Autostrade, level C, July 2026: 2,593.63 of pay, 9.49% on 2,594 = 246.17 of
INPS and 2,347.46 of ordinary taxable.  With 700.00 of arrears the INPS is
312.60, on 3,294.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import ArrearsEvent, NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    PeriodState,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.termination.notice.test_handlers import (
    _TFR,
)
from tests.integration.italian_payroll_engine.termination.notice.test_handlers import (
    _run as _termination,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_D = Decimal


def _arrears(amount: str, year: int = 2025, **facts: Any) -> ArrearsEvent:  # noqa: ANN401
    facts = {"separate_tax_rate": _D("0.23"), "unused_deductions": _D(0)} | facts
    return ArrearsEvent(
        date(2026, 1, 1),
        _D(amount),
        reference_period=PeriodId(year, 1),
        **facts,
    )


def _run(*events: ArrearsEvent, month: int = 7, **facts: Any) -> PeriodResult:  # noqa: ANN401
    kwargs: dict[str, Any] = {
        "employer": EmployerProfile(headcount=Headcount(20)),
        "ccnl_id": "autostrade-trafori",
        "level_code": "C",
        "opening_state": PeriodState.zero(),
        "category": WorkerCategory.IMPIEGATO,
        "seniority": SeniorityFact.since(
            date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    } | facts
    return calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            events=events,
            **kwargs,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _account(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum((e.amount for e in result.ledger_entries if e.account is account), _D(0))


def _taxed(result: PeriodResult) -> list[tuple[Any, ...]]:
    return [
        (d.inputs["employee_inps"], d.inputs["taxable"], d.amount)
        for d in result.decisions
        if d.capability == "contract_renewal_arrears" and "employee_inps" in d.inputs
    ]


def _taxable(result: PeriodResult) -> Decimal:
    return result.closing_state.cash.earnings.taxable


def test_the_inps_follows_the_part_apart_and_the_ordinary_part() -> None:
    """350.00 of 2025 and 350.00 of 2026, as the una tantum of July 2026.

    312.60 x 350 / 3,294 = 33.21 leave 316.79, taxed 72.86 and not 80.50.
    The ordinary taxable is 2,593.63 + 350.00 - (312.60 - 33.21) = 2,664.24.
    """
    result = _run(_arrears("350"), _arrears("350", 2026))

    assert _account(result, AccountKind.EMPLOYEE_CONTRIBUTIONS) == _D("312.60")
    assert _taxed(result) == [(_D("33.21"), _D("316.79"), _D("72.86"))]
    assert _account(result, AccountKind.SEPARATE_TAX) == _D("72.86")
    assert _taxable(result) == _D("2664.24")


def test_two_arrears_share_the_inps_to_the_cent() -> None:
    """350.00 and 100.00: 288.88 x 450 / 3,044 = 42.71, 33.22 and 9.49.

    The ordinary taxable is the 2,347.46 of the month without arrears.
    """
    result = _run(_arrears("350"), _arrears("100", 2024))

    assert _taxed(result) == [
        (_D("33.22"), _D("316.78"), _D("72.86")),
        (_D("9.49"), _D("90.51"), _D("20.82")),
    ]
    assert _taxable(result) == _taxable(_run()) == _D("2347.46")


def test_the_additional_one_per_cent_is_in_the_share() -> None:
    """5,000.00: 720.67 on 7,594 and 1% of 2,909 above 4,685, 749.76 in all.

    749.76 x 5,000 / 7,594 = 493.65; 4,506.35 x 23% = 1,036.46.
    """
    result = _run(_arrears("5000"))

    assert _account(result, AccountKind.EMPLOYEE_CONTRIBUTIONS) == _D("749.76")
    assert _taxed(result) == [(_D("493.65"), _D("4506.35"), _D("1036.46"))]


def test_the_ivs_ceiling_lowers_the_share() -> None:
    """500 left of the massimale: IVS 45.95 and CIGS 12.63 on 4,211.

    58.58 x 2,000 / 4,211 = 27.82; 1,972.18 x 23% = 453.60.
    """
    opening = PeriodState(
        accrual=EmploymentAccrualState(inps_bases=(InpsBaseYtd(2026, _D("121795.00")),))
    )
    result = _run(
        _arrears("2000"),
        month=6,
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employer=EmployerProfile(headcount=Headcount(50)),
        opening_state=opening,
        seniority=None,
        contribution_history=ContributionHistory(first_enrolled_on=date(2001, 9, 1)),
    )

    assert _account(result, AccountKind.EMPLOYEE_CONTRIBUTIONS) == _D("58.58")
    assert _taxed(result) == [(_D("27.82"), _D("1972.18"), _D("453.60"))]


def test_the_notice_keeps_its_own_share() -> None:
    """The arrears take theirs; the indemnity is taxed as without them.

    6,246.66 of indemnity less 592.81 of INPS: 5,653.85 x 23% = 1,300.39.
    """
    notice = NoticeIndemnityEvent(date(2026, 3, 10))
    alone, both = (
        _termination(notice, *arrears, _TFR) for arrears in ((), (_arrears("350"),))
    )

    for result in (alone, both):
        (decision,) = (
            d for d in result.decisions if d.reason_code == "taxed_at_tfr_rate"
        )
        assert decision.inputs["employee_inps"] == _D("592.81")
        assert decision.inputs["taxable"] == _D("5653.85")
        assert decision.amount == _D("1300.39")
    assert _taxed(both) == [(_D("33.22"), _D("316.78"), _D("72.86"))]
    assert _taxable(both) == _taxable(alone)


def test_a_household_taxes_nothing_and_asks_for_no_rate() -> None:
    """The domestic employer withholds none (art. 23 c. 1 DPR 600/1973)."""
    result = _run(
        _arrears("300", separate_tax_rate=None, unused_deductions=None),
        ccnl_id="lavoro-domestico-convivente",
        category=None,
        level_code="BS",
        weekly_hours=WeeklyHours(_D(54)),
        contributable_hours=ContributableHours(_D(234)),
    )
    (decision,) = (
        d for d in result.decisions if d.capability == "contract_renewal_arrears"
    )

    assert (decision.reason_code, decision.amount) == (
        "not_withholding_agent",
        _D(0),
    )
    assert decision.status is CalculationStatus.FINAL
    assert _account(result, AccountKind.SEPARATE_TAX) == 0
    assert not [i for i in result.issues if i.capability == "contract_renewal_arrears"]


def test_an_arrears_of_nothing_owes_nothing() -> None:
    """No pay taxed apart, no share of the INPS."""
    result = _run(_arrears("0"))

    assert _taxed(result) == [(0, 0, 0)]
    assert _taxable(result) == _D("2347.46")


def test_without_a_rate_the_taxable_is_shown() -> None:
    """The decision stays incomplete, with the INPS that follows the arrears."""
    result = _run(_arrears("350", separate_tax_rate=None))

    assert _taxed(result) == [(_D("33.22"), _D("316.78"), None)]
    assert _taxable(result) == _D("2347.46")
    assert "arrears_separate_rate_unknown" in {i.code for i in result.issues}


def test_the_unused_deductions_reduce_the_tax_on_the_net() -> None:
    """316.78 x 23% = 72.86, less 50.00."""
    result = _run(replace(_arrears("350"), unused_deductions=_D(50)))

    assert _taxed(result) == [(_D("33.22"), _D("316.78"), _D("22.86"))]


def test_a_base_raised_to_the_minimum_is_shared_too() -> None:
    """1,445.14 of pay, contributions on the minimum of 1,511: 142.64.

    The arrears take their part of the whole, 142.64 x 52 / 1,445 = 5.13:
    46.87 x 23% = 10.78.
    """
    result = _run(
        _arrears("52"),
        month=2,
        ccnl_id="pulizia-artigianato-confartigianato",
        level_code="5",
        category=WorkerCategory.OPERAIO,
        seniority=None,
    )

    assert _account(result, AccountKind.EMPLOYEE_CONTRIBUTIONS) == _D("142.64")
    assert _taxed(result) == [(_D("5.13"), _D("46.87"), _D("10.78"))]
