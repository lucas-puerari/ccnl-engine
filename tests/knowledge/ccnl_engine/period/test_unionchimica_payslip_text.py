"""Chimica affini PMI: by hand, the pieces another payroll program lacks.

March 2026, level D, twenty employees, 30,000 of income in 2025: the facts of the
validation packet of the ordinary month.  The pay is the minimo, 2,206.00 at
31 December 2025 and 61.00 from 1 January 2026 (ipotesi of 23 February 2026, p. 18).

- Renewal of 8 March 2019, point 11: ENFEA, 6.00 a month in a firm without an RLS;
  Enfea Salute, 10.00 a month.
- INPS solidarity (D.L. 103/1991 art. 9-bis): 10% of the 10.00.
- L. 199/2025 art. 1 c. 7: 5% on the 61.00, out of the IRPEF base.

The same facts say when a tannery is paid.  Annex 10 of the CCNL of 5 October 2006
(note 1 of arts. 21 and 63, pp. 149 and 266) is not held: a firm that states the
concia is never payable, every other one is.
"""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any, Final

import pytest

from ccnl_engine import CompetenceYearPlan, PayrollEngine
from ccnl_engine.events import LeaveTakenEvent
from ccnl_engine.inputs import (
    InailCoverage,
    InpsBaseYtd,
    NaspiCase,
    OpeningBalances,
    TerminationCause,
)
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.pay_item.rounding.policies import money
from tests.knowledge.ccnl_engine.period.services.test_observed_replay import _request
from tests.knowledge.ccnl_engine.period.validation_packet.runner import (
    FOLDER,
    compute_result,
)

if TYPE_CHECKING:
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_CCNL: Final = "chimica-affini-pmi-unionchimica"
_PAY = Decimal("2267.00")
_WORKER = Decimal("215.14")
_RENEWAL = Decimal("61.00")


def _inputs(scenario: str) -> dict[str, Any]:
    packet = json.loads((FOLDER / f"{_CCNL}_{scenario}.json").read_text("utf-8"))
    return dict(packet["inputs"])


@pytest.fixture(scope="module")
def march() -> PeriodResult:
    """Return March 2026 of the packet.

    Returns:
        The run.
    """
    return compute_result(_inputs("ordinary_month"))


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.replace("_2026-03-regular", ""): i.amount for i in result.pay_items
    }


def test_the_funds_and_the_solidarity(march: PeriodResult) -> None:
    """10.00 and 6.00 to the funds, 1.00 to INPS."""
    items = _items(march)

    assert items["enfea_salute_er"] == Decimal("10.00")
    assert items["enfea_salute_solidarity"] == Decimal("1.00")
    assert items["enfea_er"] == Decimal("6.00")


def test_the_renewal_leaves_the_irpef_base(march: PeriodResult) -> None:
    """5% of 61.00; brackets on 1,990.86 less the work deduction of the month.

    The income of the year is 25,881.20: 1910 + 1190 x (28,000 - income) / 13,000,
    and 65 more between 25,000 and 35,000.
    """
    taxable = _PAY - _WORKER - _RENEWAL
    share = Decimal("0.1629")
    work = money((1910 + 1190 * share + 65) * 31 / 365)
    further = money(Decimal(1000) * 31 / 365)
    five = [
        e.amount
        for e in march.ledger_entries
        if e.account is AccountKind.SUBSTITUTE_TAX
    ]

    assert 0 <= (28000 - Decimal("25881.20")) / 13000 - share < Decimal("0.0001")
    assert taxable == Decimal("1990.86")
    assert five == [money(_RENEWAL / 20)] == [Decimal("3.05")]
    irpef = _items(march)["irpef"]
    assert irpef == money(taxable * 23 / 100) - work - further == Decimal("188.77")


def test_the_net(march: PeriodResult) -> None:
    """The pay less INPS, IRPEF and the 5%."""
    assert march.period_net == _PAY - _WORKER - Decimal("191.82")


_ENGINE: Final = PayrollEngine.bundled()


def _run(
    scenario: str, subsector: str | None, *events: LeaveTakenEvent
) -> PeriodResult:
    """Return the run of a packet, INAIL out, for a firm of *subsector*.

    Returns:
        The run of the packet, in a year that opens with nothing carried.
    """
    request = _request({
        k: v
        for k, v in _inputs(scenario).items()
        if k not in {"scenario", "leave_carried"}
    })
    employment = request.employment
    assert employment.employment_period is not None
    if employment.employment_period.ended_on is not None:
        employment = replace(
            employment,
            employment_period=replace(
                employment.employment_period,
                ended_by=TerminationCause.RESIGNATION,
                just_cause=False,
                naspi_case=NaspiCase.ORDINARY,
            ),
        )
    year = _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=request.run.year,
            employment=replace(employment, roles=frozenset()),
            employer=replace(
                request.employer,
                subsector=subsector,
                inail_rate=InailCoverage.NOT_APPLICABLE,
            ),
            prior_year=request.prior_year,
            current_year=request.current_year,
            periods={request.run.run_id: replace(request.facts, events=events)},
            opening_state=_ENGINE.import_opening_balances(
                OpeningBalances(
                    tax_year=request.run.year,
                    inps_bases=(InpsBaseYtd(request.run.year, Decimal(0), Decimal(0)),),
                    recoveries=(),
                    surtax_obligations=(),
                    leave_balances=(),
                )
            ),
            default_facts=replace(request.facts, events=()),
        )
    )
    return next(r for r in year.period_results if r.run == request.run)


_FERIE = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(5))


@pytest.mark.parametrize(
    ("scenario", "events"),
    [
        ("ordinary_month", ()),
        ("ordinary_month", (_FERIE,)),
        ("extra_month", ()),
        ("termination", ()),
    ],
    ids=["ordinary-month", "ferie-taken", "thirteenth", "end-with-ferie-paid"],
)
def test_a_stated_concia_is_never_payable(
    scenario: str, events: tuple[LeaveTakenEvent, ...]
) -> None:
    """The one obstacle is the annex; every other firm is paid the same run."""
    tannery = _run(scenario, "concia", *events)
    limits = {b.detail for b in tannery.blockers}

    assert not tannery.is_payable
    assert not tannery.is_net_pay_payable
    assert limits <= {f"{_CCNL}/concia_tfr_base", f"{_CCNL}/concia_ferie"}
    assert all(
        "annex 10 of the CCNL of 5 October 2006" in limitation.remediation
        for limitation in tannery.limitations
        if limitation.id in limits
    )
    for other in ("chimica", "coibentazione", None):
        assert _run(scenario, other, *events).blockers == ()
