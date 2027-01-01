"""The interest of a TFR paid late (Commercio art. 255)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import TfrAdvancePaid, TfrQuotaYtd
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from tests.knowledge.italian_payroll_engine.termination.test_commercio_end_of_employment_text import (  # noqa: E501
    interest,
    settled,
)
from tests.mutation.italian_payroll_engine.severance.settlement.test_services_wiring import (  # noqa: E501
    _run,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.agreement.models import CCNL

pytestmark = pytest.mark.census("commercio-confcommercio")

_LATE = date(2026, 6, 14)


class _NoCcnlRuleset(BundledKnowledgeRepository):
    """The bundled data with the ruleset of the CCNLs left unstated."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the bundled CCNL without its ruleset identity.

        Returns:
            The CCNL, with no ruleset.
        """
        return super().load_ccnl(ccnl_id).model_copy(update={"ruleset": None})


def _reasons(result: PeriodResult) -> list[str]:
    return [d.reason_code for d in result.decisions]


def test_the_decision_and_the_postings() -> None:
    """4,500 x 4% x 30 / 365 = 14.79; at 23%, 3.40."""
    result = settled(_LATE, "0.02")
    (decision,) = (d for d in result.decisions if d.reason_code == "late_interest")

    assert decision.amount == Decimal("14.79")
    assert decision.capability == "termination_tfr"
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule == "ccnl/commercio-confcommercio:work_rules.late_tfr_interest"
    assert decision.source is not None
    assert decision.inputs == {
        "tfr_paid": Decimal(4500),
        "term": "2026-05-15",
        "days_late": "30",
        "official_rate": Decimal("0.02"),
        "interest_rate": Decimal("0.04"),
        "separate_tax": Decimal("3.40"),
    }
    (item,) = (i for i in result.pay_items if i.item_id.startswith("tfr_interest"))
    assert item.item_id == "tfr_interest_2026-03-termination"
    assert item.amount == Decimal("14.79")
    entries = [e for e in result.ledger_entries if e.source_item_id == item.item_id]
    assert [(e.entry_id, e.account, e.amount) for e in entries] == [
        (item.item_id, AccountKind.TFR_SETTLEMENT, Decimal("14.79")),
        (f"{item.item_id}_tax", AccountKind.SEPARATE_TAX, Decimal("3.40")),
    ]
    assert entries[0].remittance_code is None
    assert entries[1].remittance_code is not None


def test_a_rate_of_zero_leaves_the_two_points() -> None:
    """4,500 x 2% x 30 / 365 = 7.40."""
    result = settled(_LATE, "0")
    assert interest(result, AccountKind.TFR_SETTLEMENT) == Decimal("7.40")


@pytest.mark.parametrize(
    ("paid_on", "paid"),
    [(date(2026, 5, 15), "0"), (date(2026, 5, 16), "0.49")],
    ids=["last-day", "first-late-day"],
)
def test_the_first_day_of_the_interest(paid_on: date, paid: str) -> None:
    """The 46th day owes 4,500 x 4% / 365 = 0.49."""
    result = settled(paid_on, "0.02")
    assert interest(result, AccountKind.TFR_SETTLEMENT) == Decimal(paid)
    assert ("late_interest" in _reasons(result)) is (paid != "0")


def test_a_tfr_without_a_computed_tax_leaves_the_interest_untaxed() -> None:
    """An advance of 700 paid in the year: no rate of the TFR, no tax.

    Out on 31 January, paid on 16 April: 30 days after the 45.
    """
    zero = PeriodState.zero()
    advance = TfrAdvancePaid(date(2026, 1, 10), Decimal(700))
    quotas = (TfrQuotaYtd(2026, Decimal(0), (advance,)),)
    result = _run(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        events=(TerminationTFREvent(date(2026, 1, 31), official_rate=Decimal("0.02")),),
        payment_date=date(2026, 4, 16),
        opening_state=replace(zero, accrual=replace(zero.accrual, tfr_quotas=quotas)),
    )
    (decision,) = (d for d in result.decisions if d.reason_code == "late_interest")
    paid = Decimal(str(decision.inputs["tfr_paid"]))

    assert paid > 19000
    assert decision.inputs["days_late"] == "30"
    assert decision.amount == (paid * Decimal("0.04") * 30 / 365).quantize(
        Decimal("0.01")
    )
    assert decision.inputs["separate_tax"] == "not_computed"
    entries = [
        e for e in result.ledger_entries if e.entry_id.startswith("tfr_interest")
    ]
    assert [(e.account, e.amount) for e in entries] == [
        (AccountKind.TFR_SETTLEMENT, decision.amount)
    ]


def test_the_notice_of_the_rate_not_stated() -> None:
    """It names the days, the term, the points and the fact."""
    result = settled(_LATE, None)
    (issue,) = (i for i in result.issues if "late_interest" in i.code)

    assert issue.code == "tfr_late_interest_rate_unstated"
    assert issue.message == (
        "the TFR is paid 30 days past its term of 2026-05-15: when the delay is "
        "not of the worker the CCNL owes an interest at the official rate plus "
        "2.00 points; state TerminationTFREvent.official_rate, none is posted"
    )
    assert issue.fact == "official_rate"
    assert issue.capability == "termination_tfr"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False


def test_a_ccnl_without_the_clause() -> None:
    """The rate is refused, and a late payment has no notice."""
    with pytest.raises(InvalidInputError, match="no interest on a TFR paid late") as e:
        settled(_LATE, "0.02", "autoscuole-unasca", "4")
    assert e.value.field == "TerminationTFREvent.official_rate"
    result = settled(_LATE, None, "autoscuole-unasca", "4")
    assert not [i for i in result.issues if "late_interest" in i.code]


@pytest.mark.parametrize("rate", ["-0.01", "1.01"])
def test_the_rate_is_a_fraction(rate: str) -> None:
    """2% is 0.02."""
    with pytest.raises(InvalidInputError) as e:
        TerminationTFREvent(date(2026, 3, 31), official_rate=Decimal(rate))
    assert e.value.field == "TerminationTFREvent.official_rate"


def test_the_interest_is_one_payment_posted_to_the_tfr_settlement() -> None:
    """One payment of 14.79, and its entries carry the TFR settlement policy."""
    result = settled(_LATE, "0.02")
    (item,) = (i for i in result.pay_items if i.item_id.startswith("tfr_interest"))
    assert item.quantity == Decimal(1)
    entries = [e for e in result.ledger_entries if e.source_item_id == item.item_id]
    assert entries
    assert {e.policy_decision_id for e in entries} == {"it/tfr/settlement"}


def test_the_interest_is_taxed_at_the_average_rate_of_the_tfr() -> None:
    """20,270.13 x 4% x 30 / 365 = 66.64; the TFR of 5,084.81 on 19,709.87 is 25.80%.

    The event states no separate rate, so the run taxes the interest at the
    rate it computed for the TFR: 66.64 x 25.80% = 17.19.
    """
    result = _run(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        events=(TerminationTFREvent(date(2026, 1, 31), official_rate=Decimal("0.02")),),
        payment_date=date(2026, 4, 16),
    )
    (decision,) = (d for d in result.decisions if d.reason_code == "late_interest")
    assert decision.amount == Decimal("66.64")
    assert decision.inputs["separate_tax"] == Decimal("17.19")


def test_the_decision_names_the_ruleset_of_the_ccnl() -> None:
    """The rule version of the late interest is the ruleset of the CCNL."""
    ruleset = load_ccnl("commercio-confcommercio").ruleset
    assert ruleset is not None
    result = settled(_LATE, "0.02")
    (decision,) = (d for d in result.decisions if d.reason_code == "late_interest")
    assert decision.rule_version == ruleset.version


def test_the_decision_names_the_tax_year_without_a_ccnl_ruleset() -> None:
    """Without a ruleset for the CCNL, the rule version is the fiscal year: 2026."""
    result = _run(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        events=(TerminationTFREvent(date(2026, 1, 31), official_rate=Decimal("0.02")),),
        payment_date=date(2026, 4, 16),
        repo=_NoCcnlRuleset(),
    )
    (decision,) = (d for d in result.decisions if d.reason_code == "late_interest")
    assert decision.rule_version == "2026"
