"""The public TFR reduction carries its payroll policy to the ledger."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine import CompetenceYearPlan, Employment, InvalidInputError
from italian_payroll_engine.extra_month.settlement.services import (
    ExtraMonthSettlement,
)
from italian_payroll_engine.inputs import (
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    PublicEndOfService,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.policies import (
    ContributionAxis,
    PolicyContext,
    TaxAxis,
    TfrAxis,
)
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.severance.public.services import public_tfr_reduction
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import (
    EMPLOYER,
    ENGINE,
    regular_period,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.period.context.services import RunContext


def _public_employment(regime: PublicEndOfService) -> Employment:
    """Use the January 2026 ENPAS salary.

    Returns:
        The public employment with a monthly salary of 2227.99 EUR.
    """
    return Employment(
        ccnl_id="funzioni-centrali-aran",
        level_code="FUNZIONARI",
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        public_end_of_service=regime,
    )


@pytest.mark.parametrize(
    ("withholding", "expected"),
    [(0, (-46, -46, 0)), (-97, (0, 0, -3))],
)
def test_reduction_uses_remaining_tfr_only_pay_and_available_taxable_wages(
    withholding: int, expected: tuple[int, int, int]
) -> None:
    """€2,600 less (€400 minus €100) gives €2,300 x 80% x 2.5% = €46.

    If the period has only €100 minus €97 available, the reduction is €3.
    Synthetic policy axes verify where each signed amount is returned.
    """
    day = date(2026, 1, 27)
    policy = PolicyContext(2026, day)
    original = bundled_policies().resolve("public_tfr_reduction", policy)
    assert original is not None
    resolution = (
        original
        if withholding
        else replace(
            original,
            contribution=ContributionAxis.INCLUDED,
            tfr=TfrAxis.INCLUDED,
            tax=TaxAxis.EXEMPT,
        )
    )
    rates = SimpleNamespace(
        base_share=Decimal("0.80"), tfs_employee_rate=Decimal("0.025")
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(public_end_of_service=PublicEndOfService.TFR_INPS),
            contract=SimpleNamespace(
                year_rules=SimpleNamespace(inps=SimpleNamespace(end_of_service=rates)),
                tctx=SimpleNamespace(payment=day),
            ),
            tfr_only_pay=Decimal(400),
            tfr_pay=Decimal(2600),
            monthly_gross=Decimal(100),
            run_kind=RunKind.REGULAR,
            run_id="run",
            cp=CompetencePeriod(year=2026, month=1),
            resolver=SimpleNamespace(resolve=Mock(return_value=resolution)),
            policy_context=policy,
        ),
    )
    totals = cast(
        "_EventTotals",
        SimpleNamespace(
            tfr_only_lost=Decimal(100),
            tfr_base=Decimal(0),
            irpef_base=Decimal(withholding),
        ),
    )

    result = public_tfr_reduction(ctx, totals)

    assert (result.inps_base, result.tfr_base, result.irpef_base) == tuple(
        map(Decimal, expected)
    )
    assert result.items[0].amount == (Decimal(-3) if withholding else Decimal(-46))


def test_reduction_item_and_posting_are_complete() -> None:
    """DPCM 20 December 1999 art. 1 c. 3: 2227.99 x 80% x 2.5% is 44.56.

    This is one negative earning on January's cash account, not a reduction
    of the contributory or TFR base; its IRPEF base falls by 44.56 EUR.
    """
    result = regular_period(
        employment=_public_employment(PublicEndOfService.TFR_INPS),
        current_year=employment_only(),
    )
    (item,) = (i for i in result.pay_items if i.kind == "public_tfr_reduction")
    (entry,) = (e for e in result.ledger_entries if e.pay_item_kind == item.kind)
    cp = CompetencePeriod(year=2026, month=1)
    assert item.item_id == "public_tfr_reduction_2026-01-regular"
    assert item.competence_period == cp
    assert item.payment_date == date(2026, 1, 27)
    assert item.quantity == Decimal(1)
    assert item.amount == Decimal("-44.56")
    assert item.source == "DPCM 20 dicembre 1999 art. 1 c. 3"
    assert item.attributes == ()
    assert item.policy_decision is None
    assert entry.entry_id == item.item_id
    assert entry.pay_item_id == entry.source_item_id == item.item_id
    assert entry.competence_period == cp
    assert entry.payment_date == item.payment_date
    assert entry.account is AccountKind.CASH_EARNINGS
    assert entry.amount == item.amount
    assert entry.policy_decision_id == "it/deduction/public_tfr_reduction"
    assert not entry.note
    assert entry.remittance_code is None


@pytest.mark.parametrize(
    "employment",
    [
        replace(
            _public_employment(PublicEndOfService.TFS),
            contract_type=FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE),
        ),
        replace(
            _public_employment(PublicEndOfService.TFS),
            pension_fund=PensionFundEnrolment(
                "PERSEO_SIRIO", Decimal("0.01"), tfr_to_fund=True
            ),
        ),
        replace(
            _public_employment(PublicEndOfService.TFR_INPS),
            ccnl_id="commercio-confcommercio",
            level_code="4",
        ),
    ],
    ids=["fixed_tfs", "enrolled_tfs", "private_tfr"],
)
def test_invalid_public_regime_identifies_the_input(employment: Employment) -> None:
    """DPCM 20 December 1999: fixed terms and fund members use TFR, not TFS.

    The public end-of-service regime is also invalid outside public service;
    reject the field and feature instead of silently changing the payslip.
    """
    with pytest.raises(InvalidInputError, match="public_end_of_service") as exc:
        regular_period(employment=employment, current_year=employment_only())
    assert exc.value.code == "invalid_input"
    assert exc.value.field == "Employment.public_end_of_service"
    assert exc.value.feature == "inps_employee"


def test_commission_joins_the_end_of_service_base() -> None:
    """DPCM 20 December 1999 art. 1 c. 3 and art. 2120 c.c.

    A 100 EUR commission enters the TFR pay: 2227.99 + 100 = 2327.99;
    80% is 1862.39 EUR, whose 2.50% is 46.56 EUR, not 44.56 EUR.
    """
    result = regular_period(
        employment=_public_employment(PublicEndOfService.TFR_INPS),
        current_year=employment_only(),
        events=(BonusEvent(date(2026, 1, 15), Decimal(100), kind="commission"),),
    )
    (item,) = (i for i in result.pay_items if i.kind == "public_tfr_reduction")
    assert item.amount == Decimal("-46.56")


def test_enpas_tredicesima_has_no_reduction() -> None:
    """DPR 1032/1973 leaves the ENPAS tredicesima out of its 80% base.

    Without an ENPAS base the 2.50% reduction of DPCM 20 December 1999
    art. 1 c. 3 is zero, unlike the 44.56 EUR January reduction.
    """
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=_public_employment(PublicEndOfService.TFR_INPS),
            employer=EMPLOYER,
            current_year=employment_only(),
        )
    )
    (extra,) = (
        r
        for r in year.period_results
        if r.run is not None and r.run.run_kind == "thirteenth"
    )
    assert not any(i.kind == "public_tfr_reduction" for i in extra.pay_items)
    assert not any(
        e.pay_item_kind == "public_tfr_reduction" for e in extra.ledger_entries
    )


def test_inadel_tredicesima_reduces_the_gross() -> None:
    """L. 152/1968 art. 11 includes INADEL's thirteenth in the 80% base.

    A 40.39 EUR TFS employee contribution on that base becomes a 40.39 EUR
    gross reduction under DPCM 20 December 1999 art. 1 c. 3 instead.
    """
    employment = replace(
        _public_employment(PublicEndOfService.TFR_INPS),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
    )
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=employment,
            employer=EMPLOYER,
            current_year=employment_only(),
        )
    )
    (extra,) = (
        r
        for r in year.period_results
        if r.run is not None and r.run.run_kind == "thirteenth"
    )
    (item,) = (i for i in extra.pay_items if i.kind == "public_tfr_reduction")
    assert item.amount == Decimal("-40.39")


@pytest.mark.parametrize(
    ("regime", "irpef_base"),
    [(PublicEndOfService.TFS, 0), (PublicEndOfService.TFR_INPS, -100)],
    ids=["another-regime", "no-wages-left"],
)
def test_nothing_is_reduced_outside_the_tfr_or_without_wages(
    regime: PublicEndOfService, irpef_base: int
) -> None:
    """Only the TFR at INPS reduces the gross, and only out of wages paid.

    The base is 2,600 x 80% = 2,080; the wages of the month are 100, less 100.
    """
    rates = SimpleNamespace(
        base_share=Decimal("0.80"), tfs_employee_rate=Decimal("0.025")
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(public_end_of_service=regime),
            contract=SimpleNamespace(
                year_rules=SimpleNamespace(inps=SimpleNamespace(end_of_service=rates))
            ),
            tfr_only_pay=Decimal(0),
            tfr_pay=Decimal(2600),
            monthly_gross=Decimal(100),
            run_kind=RunKind.REGULAR,
        ),
    )
    totals = cast(
        "_EventTotals",
        SimpleNamespace(
            tfr_only_lost=Decimal(0),
            tfr_base=Decimal(0),
            irpef_base=Decimal(irpef_base),
        ),
    )

    assert public_tfr_reduction(ctx, totals) == ExtraMonthSettlement()
