"""The paid holiday quota records each full and half day."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.sunday_holiday import services
from italian_payroll_engine.compensation.sunday_holiday.services import (
    SundayHoliday,
    _ex_november_fourth,
    _less_outside,
    _paid,
    _permits,
    _section,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import PeriodId
from tests.unit.italian_payroll_engine.working_time.category.builders import context


def test_paid_preserves_half_days_and_eligibility_record() -> None:
    """One 100 quota plus two halves of 50 pays 200 for two units."""
    ctx = context("commercio-confcommercio", "4")
    chain = MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=())
    result = _paid(
        replace(ctx, regular_chain=chain),
        None,
        [date(2026, 3, 8)],
        Decimal(26),
        [date(2026, 3, 15), date(2026, 3, 22)],
    )
    (item,) = result.items
    (entry,) = result.entries
    (decision,) = result.decisions
    assert (item.quantity, item.amount, result.amount) == (
        Decimal(2),
        Decimal(200),
        Decimal(200),
    )
    assert (entry.account, entry.amount) == (AccountKind.CASH_EARNINGS, Decimal(200))
    assert (decision.reason_code, decision.inputs, decision.amount) == (
        "statutory",
        {
            "days": "2026-03-08",
            "half_days": "2026-03-15,2026-03-22",
            "divisor": Decimal(26),
            "monthly": Decimal(2600),
        },
        Decimal(200),
    )


@pytest.mark.parametrize("mode", ["law", "missing", "no_section", "section"])
def test_section_selects_law_or_clause_origin(mode: str) -> None:
    """A clause without a location or section keeps the neutral contract label."""
    work = context("commercio-confcommercio", "4").contract.ccnl.work_rules
    assert work is not None
    clause = work.sunday_holidays
    assert clause is not None
    if mode == "law":
        assert _section(None, "statute") == "statute"
        return
    provenance = clause.provenance
    location = provenance.location
    assert location is not None
    if mode == "missing":
        provenance = RuleProvenance(status=ProvenanceStatus.MISSING)
    else:
        location = location.model_copy(
            update={"section": "Synthetic section" if mode == "section" else None}
        )
        provenance = provenance.model_copy(update={"location": location})
    clause = clause.model_copy(update={"provenance": provenance})
    assert _section(clause, "statute") == (
        "Synthetic section" if mode == "section" else "the CCNL"
    )


def test_former_november_quota_without_a_source_location() -> None:
    """The August payment is one quota: 1730 x 8 / 173 = 80."""
    ctx = context("ceramica-industria-confindustria", "D1")
    work = ctx.contract.ccnl.work_rules
    assert work is not None
    clause = work.sunday_holidays
    assert clause is not None
    ex = clause.ex_november_fourth
    assert ex is not None
    ex = ex.model_copy(
        update={"provenance": RuleProvenance(status=ProvenanceStatus.MISSING)}
    )
    clause = clause.model_copy(update={"ex_november_fourth": ex})
    payment = date(2026, 8, 27)
    tctx = replace(ctx.contract.tctx, competence=date(2026, 8, 1), payment=payment)
    ctx = replace(
        ctx,
        regular_chain=MonthlyPayChain(Decimal(1730), Decimal(0), ()),
        request=replace(ctx.request, period_id=PeriodId(2026, 8), payment_date=payment),
        contract=replace(ctx.contract, tctx=tctx),
    )
    result = _ex_november_fourth(ctx, clause)
    (item,) = result.items
    (decision,) = result.decisions
    assert (item.quantity, item.amount) == (Decimal(1), Decimal(80))
    assert (decision.reason_code, decision.amount) == (
        "ex_november_fourth",
        Decimal(80),
    )


def test_holiday_quota_excludes_the_shift_share_from_tfr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The 260 average of 2600 puts one tenth of the 100 quota outside TFR."""
    ctx = context("commercio-confcommercio", "4")
    ctx = replace(ctx, regular_chain=MonthlyPayChain(Decimal(2600), Decimal(0), ()))
    shift = Mock(return_value=Decimal(260))
    monkeypatch.setattr(services, "shift_average_outside_tfr", shift)
    found = _less_outside(ctx, SundayHoliday(amount=Decimal(100)), Decimal(2600))
    assert (found.amount, found.outside_tfr) == (Decimal(100), Decimal(10))
    shift.assert_called_once_with(ctx.contract.ccnl, ctx.request)


def test_holiday_permit_records_explicit_zero_without_a_posting() -> None:
    """A permit is not an unknowable amount or a cash payment."""
    ctx = context("commercio-confcommercio", "4")
    day = date(2026, 3, 8)
    result = _permits(ctx, [("sample", day)])
    (decision,) = result.decisions
    assert (decision.reason_code, decision.amount, decision.inputs) == (
        "taken_as_permit",
        Decimal(0),
        {"days": "sample:2026-03-08"},
    )
    assert result.items == ()
    assert result.entries == ()
    assert _permits(ctx, []) == SundayHoliday()


def test_a_closed_list_leaves_the_whole_day_out_of_the_tfr() -> None:
    """Servizi ambientali: the 100.00 of the day are not in the list."""
    ctx = context("igiene-ambientale-utilitalia", "C1")
    found = _less_outside(ctx, SundayHoliday(amount=Decimal(100)), Decimal(2600))
    assert (found.amount, found.outside_tfr) == (Decimal(100), Decimal(100))
