"""The union dues of one run, on stub contexts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.models import (
    BaseSalaryEarning,
    FixedAllowanceEarning,
    SeniorityEarning,
)
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.personal_withholding.union.models import (
    UnionDues,
    UnionDuesReference,
)
from italian_payroll_engine.personal_withholding.union.services import (
    _paid_components,
    post_union_dues,
    union_dues_due,
)
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

_JULY = date(2026, 7, 15)
_CP = CompetencePeriod(year=2026, month=7)


def _series(*periods: tuple[str, str | None]) -> TimeSeries:
    return TimeSeries.model_validate({
        "periods": [
            {
                "valid_from": start,
                "valid_until": end,
                "value": value,
                **({} if value else {"gap_kind": "missing"}),
            }
            for start, end, value in _chain(periods)
        ]
    })


def _chain(
    periods: tuple[tuple[str, str | None], ...],
) -> list[tuple[str, str | None, str | None]]:
    starts = [p[0] for p in periods]
    return [
        (start, starts[i + 1] if i + 1 < len(starts) else None, value)
        for i, (start, value) in enumerate(periods)
    ]


_TABLE = _series(("2026-01-01", "1500.00"), ("2026-06-01", "1600.00"))


def _ctx(
    dues: UnionDues | None,
    *,
    start: date | None = date(2026, 1, 1),
    amount: Decimal | None = None,
    kind: RunKind = RunKind.REGULAR,
    table: TimeSeries = _TABLE,
    fixed_allowances: tuple[SimpleNamespace, ...] = (),
    work_rules: bool = True,
    sector: str | None = None,
    roles: frozenset[str] | None = None,
) -> RunContext:
    rules = SimpleNamespace(union_dues=dues) if work_rules else None
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(
                    work_rules=rules, meta=SimpleNamespace(ccnl_id="test")
                ),
                tctx=SimpleNamespace(competence=_JULY),
                level=SimpleNamespace(
                    base_salary=table, fixed_allowances=fixed_allowances, code="test"
                ),
            ),
            request=SimpleNamespace(
                union_dues_from=start,
                union_dues_amount=amount,
                employer=SimpleNamespace(subsector=sector),
                held_roles=roles,
                payment_date=date(2026, 7, 27),
            ),
            run_kind=kind,
            run_id="r1",
            cp=_CP,
        ),
    )


def _base(amount: str) -> PayItem:
    return BaseSalaryEarning(
        item_id="b",
        competence_period=_CP,
        payment_date=date(2026, 7, 27),
        quantity=Decimal(1),
        amount=Decimal(amount),
    )


_ALLOWANCE = FixedAllowanceEarning(
    item_id="a",
    competence_period=_CP,
    payment_date=date(2026, 7, 27),
    quantity=Decimal(1),
    amount=Decimal(100),
)
_CONTINGENZA = _ALLOWANCE.model_copy(
    update={"allowance_code": "CONTINGENZA", "amount": Decimal("500.00")}
)


def _dues(
    reference: UnionDuesReference = UnionDuesReference.MONTH,
    payments: int = 12,
    rate: TimeSeries | None = None,
    allowances: tuple[str, ...] = (),
) -> UnionDues:
    return UnionDues(
        rate=rate or _series(("2020-01-01", "0.01")),
        reference=reference,
        payments=payments,  # type: ignore[arg-type]
        allowances=allowances,
    )


def test_no_paid_components_are_a_decimal_zero() -> None:
    """The sum of no eligible components is a Decimal amount."""
    result = _paid_components(_ctx(_dues()), _dues(), ())

    assert isinstance(result, Decimal)
    assert result == Decimal(0)


def test_the_month_base_salary_bears_the_rate() -> None:
    """1% of the 1600.00 the run pays; an allowance is no base."""
    assert union_dues_due(_ctx(_dues()), (_base("1600.00"), _ALLOWANCE)) == Decimal(
        "16.00"
    )


def test_the_january_reference_values_the_base_on_1_january() -> None:
    """1600.00 paid at the July table is 1500.00 at the January one: 15.00.

    A part-time half pays half: 800.00 is 750.00 on 1 January, 7.50.
    """
    january = _dues(UnionDuesReference.JANUARY)

    assert union_dues_due(_ctx(january), (_base("1600.00"),)) == Decimal("15.00")
    assert union_dues_due(_ctx(january), (_base("800.00"),)) == Decimal("7.50")


@pytest.mark.parametrize(
    ("day", "read_on"),
    [
        (date(2026, 1, 31), date(2025, 6, 1)),
        (date(2026, 6, 30), date(2025, 6, 1)),
        (date(2026, 7, 1), date(2026, 6, 1)),
        (date(2026, 12, 31), date(2026, 6, 1)),
    ],
)
def test_the_june_reference_starts_in_july(day: date, read_on: date) -> None:
    """The minimo of June counts from July to the next June."""
    assert UnionDuesReference.JUNE.on(day) == read_on


@pytest.mark.parametrize("day", [date(2026, 1, 1), date(2026, 12, 31)])
def test_the_december_reference_is_the_end_of_the_year_before(day: date) -> None:
    """The table of 31 December 2025 counts for the whole of 2026."""
    assert UnionDuesReference.DECEMBER.on(day) == date(2025, 12, 31)


@pytest.mark.parametrize("paid", ["1600.00", "800.00"])
def test_reference_date_applies_to_the_allowances_too(paid: str) -> None:
    """The paid share applies to the prior tabular salary and named allowance."""
    dues = _dues(UnionDuesReference.JANUARY, allowances=("CONTINGENZA",)).model_copy(
        update={"reference_allowances": True}
    )
    monthly = _series(("2026-01-01", "100.00"), ("2026-06-01", "500.00"))
    allowances = (
        SimpleNamespace(code="CONTINGENZA", monthly=monthly),
        SimpleNamespace(code="OTHER", monthly=monthly),
    )
    ctx = _ctx(dues, fixed_allowances=allowances)
    assert union_dues_due(ctx, (_base(paid), _CONTINGENZA)) == Decimal(paid) / 100
    missing = _ctx(dues, table=_series(("2027-01-01", "1500.00")))
    assert union_dues_due(missing, (_base(paid), _CONTINGENZA)) == 0


def test_the_june_reference_values_the_base_on_1_june() -> None:
    """1600.00 paid in July at the June table: 16.00."""
    june = _dues(UnionDuesReference.JUNE)
    assert union_dues_due(_ctx(june), (_base("1600.00"),)) == Decimal("16.00")


@pytest.mark.parametrize(
    ("kind", "payments", "due"),
    [
        (RunKind.REGULAR, 12, "16.00"),
        (RunKind.TERMINATION, 12, "16.00"),
        (RunKind.THIRTEENTH, 12, "0"),
        (RunKind.THIRTEENTH, 13, "16.00"),
        (RunKind.FOURTEENTH, 13, "0"),
        (RunKind.FOURTEENTH, 14, "16.00"),
        (RunKind.ADJUSTMENT, 14, "0"),
    ],
)
def test_the_payments_that_bear_the_dues(
    kind: RunKind, payments: int, due: str
) -> None:
    """An extra month bears them when the CCNL counts it; an adjustment never."""
    ctx = _ctx(_dues(payments=payments), kind=kind)

    assert union_dues_due(ctx, (_base("1600.00"),)) == Decimal(due)


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(None),
        _ctx(_dues(), work_rules=False),
        _ctx(_dues(), start=None),
        _ctx(_dues(), start=date(2026, 8, 1)),
        _ctx(_dues(rate=_series(("2027-01-01", "0.01")))),
        _ctx(_dues(rate=_series(("2020-01-01", None)))),
        _ctx(_dues(), table=_series(("2027-01-01", "1500.00"))),
    ],
    ids=[
        "no-rule",
        "no-work-rules",
        "no-delegation",
        "later-delegation",
        "rate-not-yet",
        "rate-gap",
        "no-table",
    ],
)
def test_nothing_is_due(ctx: RunContext) -> None:
    """No rule, no delegation in force, no rate or no table on the date."""
    assert union_dues_due(ctx, (_base("1600.00"),)) == Decimal(0)


def test_a_delegation_of_the_month_of_the_run_withholds() -> None:
    """A delegation from 20 July bears the July payslip."""
    ctx = _ctx(_dues(), start=date(2026, 7, 20))

    assert union_dues_due(ctx, (_base("1600.00"),)) == Decimal("16.00")


def test_nothing_due_posts_nothing() -> None:
    """No line, no entry, no issue, no decision."""
    assert post_union_dues(_ctx(None), (_base("1600.00"),), ()) == ((), (), (), ())


def test_dues_beyond_the_net_are_reported() -> None:
    """No net pay: no line, the 16.00 reported, the decision of the whole."""
    lines, entries, issues, decisions = post_union_dues(
        _ctx(_dues()), (_base("1600.00"),), ()
    )

    assert (lines, entries) == ((), ())
    assert [i.code for i in issues] == ["union_dues_residual"]
    assert "16.00" in issues[0].message
    (decision,) = decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.amount == Decimal("16.00")
    assert decision.rule == "test:work_rules.union_dues"
    assert decision.rule_version == "2026"


def test_level_base_overrides_the_salary_table() -> None:
    """The level's 1200 base, not its 1600 salary, bears 1%."""
    dues = _dues().model_copy(
        update={"level_bases": {"test": _series(("2020-01-01", "1200"))}}
    )
    assert union_dues_due(_ctx(dues), (_base("1600"),)) == Decimal("12.00")


def test_missing_level_base_falls_back_to_salary() -> None:
    """A different level's base does not replace the salary of this level."""
    dues = _dues().model_copy(
        update={"level_bases": {"other": _series(("2020-01-01", "1200"))}}
    )
    assert union_dues_due(_ctx(dues), (_base("1600"),)) == Decimal("16.00")


def test_reference_allowances_include_only_named_codes() -> None:
    """The named 100 allowance joins salary; the other 300 does not."""
    dues = _dues(allowances=("A",)).model_copy(update={"reference_allowances": True})
    allowances = (
        SimpleNamespace(code="A", monthly=_series(("2020-01-01", "100"))),
        SimpleNamespace(code="B", monthly=_series(("2020-01-01", "300"))),
    )
    assert union_dues_due(
        _ctx(dues, fixed_allowances=allowances), (_base("1600"),)
    ) == Decimal("17.00")


def test_positive_pay_below_one_euro_allows_dues() -> None:
    """A positive gross satisfies requires_pay even below one euro."""
    dues = _dues().model_copy(update={"requires_pay": True})
    assert union_dues_due(
        _ctx(dues, amount=Decimal(8)), (), paid_gross=Decimal("0.50")
    ) == Decimal("8.00")


def _entry(account: AccountKind, amount: str) -> LedgerEntry:
    return LedgerEntry(
        entry_id=str(account),
        competence_period=_CP,
        payment_date=_JULY,
        pay_item_id="p",
        pay_item_kind="test",
        account=account,
        amount=Decimal(amount),
    )


def test_post_uses_cash_less_employee_deductions_as_paid_gross() -> None:
    """One percent of 100 cash less 40 deductions is 0.60, even with no net."""
    dues = _dues().model_copy(update={"paid_gross": True})
    entries = (
        _entry(AccountKind.CASH_EARNINGS, "100"),
        _entry(AccountKind.EMPLOYEE_DEDUCTIONS, "40"),
        _entry(AccountKind.ORDINARY_TAX, "60"),
    )
    _, _, _, decisions = post_union_dues(_ctx(dues), (), entries)
    assert decisions[0].amount == Decimal("0.60")


def test_the_named_allowances_join_the_base_as_paid() -> None:
    """1% of 1600.00 and of the 500.00 contingenza: 21.00; no other allowance.

    On a January reference the base is revalued, the allowance is not:
    1% of 1500.00 and 500.00, 20.00.
    """
    items = (_base("1600.00"), _CONTINGENZA, _ALLOWANCE)
    month = _dues(allowances=("CONTINGENZA",))
    january = _dues(UnionDuesReference.JANUARY, allowances=("CONTINGENZA",))

    assert union_dues_due(_ctx(month), items) == Decimal("21.00")
    assert union_dues_due(_ctx(january), items) == Decimal("20.00")
    assert union_dues_due(_ctx(_dues()), items) == Decimal("16.00")


def test_the_dues_on_the_whole_pay_read_the_gross_of_the_run() -> None:
    """1% of 2,345.67 is 23.46, whatever the lines of the base salary are."""
    dues = UnionDues(rate=_series(("2020-01-01", "0.01")), whole_pay=True)
    ctx = _ctx(dues)
    ctx.monthly_gross = Decimal("2345.67")  # type: ignore[misc]

    assert union_dues_due(ctx, ()) == Decimal("23.46")


_DELEGATED = UnionDues()


@pytest.mark.parametrize(
    ("start", "amount", "due"),
    [
        (date(2026, 7, 1), "15.505", "15.51"),
        (None, "15.50", "15.50"),
        (date(2026, 8, 1), "15.50", "0"),
        (None, None, "0"),
        (date(2026, 7, 1), None, None),
    ],
    ids=["from-july", "no-start", "from-august", "no-delegation", "not-stated"],
)
def test_the_amount_of_the_delegation(
    start: date | None, amount: str | None, due: str | None
) -> None:
    """A CCNL that sets no share: the amount is withheld as stated."""
    stated = None if amount is None else Decimal(amount)
    ctx = _ctx(_DELEGATED, start=start, amount=stated)

    assert union_dues_due(ctx, (_base("1600.00"),)) == (
        None if due is None else Decimal(due)
    )


def test_the_amount_comes_before_the_rate() -> None:
    """20.00 where the 1% of the CCNL, its least, gives 16.00."""
    ctx = _ctx(_dues(), amount=Decimal(20))
    assert union_dues_due(ctx, (_base("1600.00"),)) == Decimal(20)


def test_an_unstated_amount_blocks_the_net() -> None:
    """No line and no decision: an incomplete issue asks for the amount."""
    items, entries, issues, decisions = post_union_dues(
        _ctx(_DELEGATED), (_base("1600.00"),), ()
    )
    (issue,) = issues
    assert (items, entries, decisions) == ((), (), ())
    assert issue.code == "union_dues_amount_unknown"
    assert issue.capability == "union_dues"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.cause is IssueCause.FACT
    assert issue.fact == "union_dues_amount"
    assert issue.blocks
    assert issue.message == (
        "a union delegation is in force and the CCNL leaves the amount to the "
        "delegation: nothing is withheld; state Employment.union_dues_amount"
    )


@pytest.mark.parametrize(
    ("stated", "expected"), [(None, "8.20"), ("3", "8.20"), ("11", "11.00")]
)
def test_a_floor_includes_seniority_and_uses_the_dated_level_base(
    stated: str | None, expected: str
) -> None:
    """Half of 1500 plus 70 in seniority is 820, so the floor is 8.20."""
    dues = _dues(UnionDuesReference.JANUARY).model_copy(
        update={"floor": True, "seniority": True, "level_bases": {"test": _TABLE}}
    )
    step = SeniorityEarning(
        item_id="s",
        competence_period=_CP,
        payment_date=_JULY,
        quantity=Decimal(1),
        amount=Decimal(70),
    )
    ctx = _ctx(dues, amount=None if stated is None else Decimal(stated))
    assert union_dues_due(ctx, (_base("800"), step)) == Decimal(expected)


def test_a_month_without_pay_never_bears_dues() -> None:
    """The no-pay rule also defeats a previously stated amount."""
    dues = _dues().model_copy(update={"requires_pay": True})
    ctx = _ctx(dues, amount=Decimal(8))
    assert union_dues_due(ctx, (_base("1600"),)) == 0
    assert union_dues_due(ctx, (_base("1600"),), paid_gross=Decimal(10)) == 8


@pytest.mark.parametrize(("gross", "due"), [("540", "5.40"), ("-20", "0")])
def test_actual_earnings_base(gross: str, due: str) -> None:
    """Use cash earnings after absence deductions, not the table salary."""
    dues = _dues().model_copy(update={"paid_gross": True})
    assert union_dues_due(
        _ctx(dues), (_base("1600"),), paid_gross=Decimal(gross)
    ) == Decimal(due)


@pytest.mark.parametrize(
    ("sector", "roles", "due"),
    [
        ("special", None, "8.00"),
        (None, None, "21.00"),
        ("other", frozenset({"sales"}), "16.00"),
    ],
)
def test_only_declared_subsector_changes_base_and_roles_remove_allowance(
    sector: str | None, roles: frozenset[str] | None, due: str
) -> None:
    """Select 0.8% of 1000, or 1% of 1600 with contingency unless excluded."""
    dues = _dues(allowances=("CONTINGENZA",)).model_copy(
        update={
            "inps_rates": {"special": _series(("2020-01-01", "0.008"))},
            "role_excluded_allowance": "CONTINGENZA",
            "excluded_roles": frozenset({"sales"}),
        }
    )
    assert union_dues_due(
        _ctx(dues, sector=sector, roles=roles),
        (_base("1600"), _CONTINGENZA),
        inps_base=Decimal(1000),
    ) == Decimal(due)
