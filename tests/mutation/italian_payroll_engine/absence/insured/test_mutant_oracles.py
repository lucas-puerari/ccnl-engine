"""Whole insured-term and role-selection oracles."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import (
    _injury_rules,
    _insured_pay,
    insured_terms,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.context.services import RunContext
from italian_payroll_engine.sickness.services import sickness_terms
from tests.mutation.italian_payroll_engine.absence.insured.test_terms_of_the_run import (  # noqa: E501
    _context,
)


def _role_context(roles: frozenset[str]) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                roles=roles,
                employer=None,
            )
        ),
    )


def test_injury_role_selects_the_whole_clause() -> None:
    """The silk specialist takes its injury rule, keeping the other insured rules."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    assert work.insured_absence is not None
    clause = work.injury_rules_by_role["silk_finishing_superspecialist"]
    selected = _injury_rules(
        _role_context(frozenset({"silk_finishing_superspecialist"})), work
    )
    assert selected == work.insured_absence.model_copy(update={"injury": clause})


def test_two_injury_roles_name_the_entire_error() -> None:
    """Two roles are ambiguous; neither injury rule can set the indemnity."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    role = "silk_finishing_superspecialist"
    clause = work.injury_rules_by_role[role]
    changed = work.model_copy(
        update={"injury_rules_by_role": {role: clause, "other": clause}}
    )
    with pytest.raises(InvalidInputError) as raised:
        _injury_rules(_role_context(frozenset({role, "other"})), changed)
    error = raised.value
    assert (str(error), error.field, error.feature, error.code, error.remediation) == (
        "more than one injury role applies",
        "Employment.roles",
        "workplace_injury",
        "invalid_input",
        "Correct Employment.roles and build the input again.",
    )


def test_no_work_rules_means_no_insured_clause() -> None:
    """Without a work agreement there is no injury or maternity rule."""
    assert _injury_rules(_role_context(frozenset()), None) is None


def test_a_role_without_any_insured_clause_still_has_no_rule() -> None:
    """An injury role cannot replace a missing insured-absence rule."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    changed = work.model_copy(update={"insured_absence": None})
    assert (
        _injury_rules(
            _role_context(frozenset({"silk_finishing_superspecialist"})), changed
        )
        is None
    )


@pytest.mark.parametrize(("days", "vertical"), [(5, False), (6, True)])
def test_full_time_week_distinguishes_horizontal_and_vertical(
    days: int, vertical: bool
) -> None:
    """Five scheduled days of five are horizontal; five of six are vertical."""
    ctx = _context()
    pattern = WorkPattern(weekday_hours=(Decimal(4),) * 5 + (Decimal(0),) * 2)
    request = replace(ctx.request, work_pattern=pattern, full_time_week_days=days)
    selected = insured_terms(replace(ctx, request=request))
    ordinary = insured_terms(ctx)
    assert selected == replace(
        ordinary,
        pay=selected.pay,
        week_days=days,
        vertical=vertical,
        weekday_hours=pattern.weekday_hours if vertical else None,
    )
    assert selected.pay is not None
    assert selected.pay.extra_months == Decimal(2)


def test_level_specific_week_changes_the_entire_terms() -> None:
    """Sanita E's 38-hour week, not B's 36-hour week, prices the INAIL base."""
    ctx = _context(ccnl_id="sanita-privata-aiop-aris", level_code="E")
    request = replace(ctx.request, full_time_weekly_hours=None)
    terms = insured_terms(replace(ctx, request=request))
    assert terms.weekly_hours == Decimal(38)
    assert terms.week_days == request.full_time_week_days


def test_shift_average_reaches_the_whole_insured_terms() -> None:
    """Chimica shift premium: 18% of EUR 1,210.13 = EUR 217.8234/month."""
    ctx = _context(ccnl_id="chimica-farmaceutica-federchimica", level_code="D1")
    plain = insured_terms(ctx)
    request = replace(ctx.request, roles=frozenset({"turno_3x7"}))
    selected = insured_terms(replace(ctx, request=request))
    assert plain.pay is not None
    assert selected.pay is not None
    assert selected == replace(
        plain,
        pay=replace(plain.pay, tfr_share=Decimal("217.8234")),
        shift_average=Decimal("217.8234"),
    )


def test_monthly_pay_is_retained_in_all_insured_terms() -> None:
    """Turismo's 14 pays: 12 ordinary plus 2 extra; the monthly pay is not lost."""
    terms = insured_terms(_context())
    assert terms.pay is not None
    assert terms.pay.extra_months == Decimal(2)
    assert terms.pay.piecework_in_tfr is True
    assert terms.pay.piecework == {}
    assert terms.shift_average == Decimal(0)
    assert terms.week_days == _context().request.full_time_week_days
    assert terms.vertical is False
    assert terms.employed == (date(2026, 11, 1), date(2026, 11, 30))


@pytest.mark.parametrize(
    ("slug", "extra", "in_tfr"),
    [("turismo-federalberghi", 2, True), ("chimica-affini-pmi-unionchimica", 1, False)],
)
def test_piecework_pay_and_tfr_are_kept_separate(
    slug: str, extra: int, in_tfr: bool
) -> None:
    """EUR 12 piecework remains in pay, but only Turismo includes it in TFR.

    Turismo pays 14 months (2 extra); Chimica 13 (1 extra). Both count
    EUR 12 of piecework in the absence pay, but Chimica excludes it from TFR.
    """
    ctx = _context()
    ccnl = load_ccnl(slug)
    sick = replace(sickness_terms(ctx), piecework={date(2026, 11, 2): Decimal(12)})
    assert sick.chain is not None
    assert sick.quota is not None
    result = _insured_pay(ctx, sick, ccnl, date(2026, 11, 2))
    assert result == MonthPay(
        chain=sick.chain,
        quota=sick.quota,
        extra_months=extra,
        employee_rate=sick.employee_rate,
        piecework={date(2026, 11, 2): Decimal(12)},
        piecework_in_tfr=in_tfr,
    )
    assert result.tfr_piecework == ({date(2026, 11, 2): Decimal(12)} if in_tfr else {})
