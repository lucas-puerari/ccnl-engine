"""The public TFR reduction carries its payroll policy to the ledger."""

from datetime import date
from decimal import Decimal

from ccnl_engine import Employment
from ccnl_engine.inputs import NoPensionFund, Permanent, PublicEndOfService
from tests.knowledge.ccnl_engine.irpef.other_income.builders import employment_only
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.support import regular_period


def test_public_tfr_reduction_posts_under_its_deduction_policy() -> None:
    """DPCM 20 December 1999 art. 1 c. 3: reduce gross by 2.50%.

    January 2026 ENPAS base is 80% of 2227.99 = 1782.39 EUR;
    1782.39 x 2.50% rounds to a 44.56 EUR reduction.  The deduction
    policy must remain identifiable on its cash-earnings posting.
    """
    result = regular_period(
        employment=Employment(
            ccnl_id="funzioni-centrali-aran",
            level_code="FUNZIONARI",
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            public_end_of_service=PublicEndOfService.TFR_INPS,
        ),
        current_year=employment_only(),
    )
    (entry,) = (
        e for e in result.ledger_entries if e.pay_item_kind == "public_tfr_reduction"
    )
    assert entry.amount == Decimal("-44.56")
    assert entry.payment_date == date(2026, 1, 27)
    assert entry.policy_decision_id == "it/deduction/public_tfr_reduction"
