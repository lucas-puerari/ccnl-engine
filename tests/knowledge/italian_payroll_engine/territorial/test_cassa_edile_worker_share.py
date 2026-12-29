"""The worker's Cassa Edile contribution in the INPS base, Torino.

L. 153/1969 art. 12 c. 6 (Normattiva, sha256 d740720b...): "Le somme a
carico del datore di lavoro e del lavoratore versate alle predette casse
ad altro titolo sono soggette a contribuzione di previdenza e assistenza
nella misura pari al 15 per cento del loro ammontare."  The worker's share,
withheld from a pay already in the base, enters it at 15% only, as the
Cassa Edile di Vicenza example deducts it ("2.598,58 - 7,89 + 19,84").

Level 2 operaio of Edilizia ANCE, Torino, March 2026, 176 hours: gross
2,302.78.  Cassa sums in the 15%: Cassa Edile 34.72 of the employer and
7.06 of the worker, formazione e sicurezza 18.57, prepensionamenti 3.71,
APE 51.99, 116.05 in all, 17.4075 at 15%; the fondo qualificazione 3.71 is
out of the Torino Cassa's 15%.  The base is 2,302.78 - 7.06 + 17.41 =
2,313.13, 2,313 to the euro; it was 2,320 with the worker's 7.06 in full.
Without a Cassa share every sum stays out and the worker's 7.06 in: 2,303.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.inputs import ContributableHours, Permanent, WorkerCategory
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL

_D = Decimal
_CENT = _D("0.01")
_RUN = "2026-03-regular"
_EMPLOYER_FUNDS = (
    "cassa_edile_contributi",
    "formazione_sicurezza",
    "fondo_prepensionamenti",
    "ape",
)
_WORKER = f"cassa_edile_contributi_{_RUN}_emp"


class _WithoutShare(BundledKnowledgeRepository):
    """The bundle, with Edilizia ANCE stating no Cassa Edile share."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = super().load_ccnl(ccnl_id)
        parameters = ccnl.parameters.model_copy(
            update={"cassa_edile_inps_base_share": None}
        )
        return ccnl.model_copy(update={"parameters": parameters})


def _run(engine: PayrollEngine) -> PeriodResult:
    return engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="2",
                contract_type=Permanent(),
                category=WorkerCategory("operaio"),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(_D(176)),
                work_province="IT-TO",
            ),
        )
    )


@pytest.fixture(scope="module")
def with_share() -> PeriodResult:
    """Run March 2026 in Torino with the bundled 15%.

    Returns:
        The result of the run.
    """
    return _run(PayrollEngine.bundled())


@pytest.fixture(scope="module")
def without_share() -> PeriodResult:
    """Run March 2026 in Torino with no Cassa Edile share.

    Returns:
        The result of the run.
    """
    return _run(PayrollEngine(repository=_WithoutShare()))


def _item(result: PeriodResult, item_id: str) -> Decimal:
    (amount,) = (i.amount for i in result.pay_items if i.item_id == item_id)
    return amount


def _ivs_base(result: PeriodResult) -> Decimal:
    (base,) = {
        c.base
        for c in result.contribution_breakdown.components
        if c.name == "ivs_employee"
    }
    return base


def test_the_worker_share_leaves_the_base_and_comes_back_at_15(
    with_share: PeriodResult,
) -> None:
    """2,302.78 - 7.06 + 15% of 116.05: 2,313."""
    employer = sum(
        (_item(with_share, f"{code}_{_RUN}_er") for code in _EMPLOYER_FUNDS), _D(0)
    )
    worker = _item(with_share, _WORKER)
    fifteen = ((employer + worker) * _D("0.15")).quantize(_CENT, ROUND_HALF_UP)
    expected = (with_share.period_gross - worker + fifteen).quantize(
        _D(1), ROUND_HALF_UP
    )

    assert (with_share.period_gross, worker, employer) == (
        _D("2302.78"),
        _D("7.06"),
        _D("108.99"),
    )
    assert _ivs_base(with_share) == expected == _D("2313.00")


def test_without_a_share_the_worker_share_stays_in_full(
    without_share: PeriodResult,
) -> None:
    """No Cassa share: the gross, the worker's 7.06 in it, 2,303."""
    assert _ivs_base(without_share) == _D("2303.00")
    assert _item(without_share, _WORKER) == _D("7.06")


@pytest.mark.parametrize(
    "suffix",
    [
        *(f"{code}_{_RUN}_er" for code in _EMPLOYER_FUNDS),
        f"fondo_qualificazione_settore_{_RUN}_er",
        f"sanedil_{_RUN}_er",
        f"sanedil_{_RUN}_solidarity",
    ],
)
def test_the_employer_shares_do_not_move(
    with_share: PeriodResult, without_share: PeriodResult, suffix: str
) -> None:
    """The employer items and the Sanedil solidarity are the same either way."""
    assert _item(with_share, suffix) == _item(without_share, suffix)


def test_the_employer_share_still_enters_at_15(
    with_share: PeriodResult, without_share: PeriodResult
) -> None:
    """The base moves by 15% of the employer's 108.99 less 85% of the 7.06.

    16.3485 - 6.0010 = 10.3475, 10 to the euro on the 2,303 without a
    share: the employer's 15% is what it was before the worker's share
    left the base.
    """
    employer = sum(
        (_item(with_share, f"{code}_{_RUN}_er") for code in _EMPLOYER_FUNDS), _D(0)
    )
    worker = _item(with_share, _WORKER)
    delta = employer * _D("0.15") - worker * _D("0.85")

    assert delta.quantize(_CENT, ROUND_HALF_UP) == _D("10.35")
    assert _ivs_base(with_share) - _ivs_base(without_share) == _D(10)
