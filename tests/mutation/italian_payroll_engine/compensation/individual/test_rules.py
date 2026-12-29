"""Individual pay elements through a run of Commercio Confcommercio, 4th level.

Paga base 1,222.46 EUR from 1 March 2025, 1,257.46 from 1 November 2025,
1,292.46 from 1 November 2026 (Art. 23 as renewed on 22 March 2024).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.rules import (
    individual_element_decisions,
    monthly_on,
    with_individual_elements,
)
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus, DecisionOrigin
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.results import AccountKind
from italian_payroll_engine.working_time.tfr.models import SupplementTfr

_HIRED = date(2025, 1, 1)
_CCNL = "commercio-confcommercio"


def _run(*elements: IndividualElement, run: PayrollRun | None = None) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, 12),
            payment_date=date(2026, 12, 18),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                individual_elements=elements,
            ),
            employer=EmployerProfile(
                headcount=Headcount(60), provincial_pay_element=False
            ),
        )
    )


def _tfr(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    )


def test_a_non_absorbable_element_stays_whole() -> None:
    """An assegno ad personam of 80 EUR is paid whole after the renewal."""
    result = _run(IndividualElement("ad_personam", Decimal(80)))

    items = [i.amount for i in result.pay_items if "ad_personam" in i.item_id]
    assert items == [Decimal("80.00")]
    (decision,) = [
        d for d in result.decisions if d.reason_code.startswith("individual")
    ]
    assert decision.reason_code == "individual_element_paid"
    assert "as_of" not in decision.inputs


def test_an_element_out_of_the_extra_months() -> None:
    """``extra_months`` false: the tredicesima leaves it out."""
    plain = _run(run=PayrollRun.thirteenth(2026, 12))
    with_it = _run(
        IndividualElement("premio", Decimal(80), extra_months=False),
        run=PayrollRun.thirteenth(2026, 12),
    )

    assert with_it.period_gross == plain.period_gross


def test_an_element_out_of_the_tfr() -> None:
    """``tfr_relevant`` false: no TFR quota on it.

    The additional 0.50% IVS on its INPS base still comes off the TFR (L.
    297/1982 art. 3 c. 15-16).
    """
    plain = _run()
    with_it = _run(IndividualElement("premio", Decimal(80), tfr_relevant=False))

    assert with_it.period_gross - plain.period_gross == Decimal(80)
    assert _tfr(plain) - _tfr(with_it) == Decimal("0.40")


def test_an_increase_larger_than_the_element_absorbs_it_whole() -> None:
    """Stated on 1 January 2025, 30 EUR: the 70 EUR of increases leave zero."""
    element = IndividualElement(
        "superminimo", Decimal(30), absorbable=True, as_of=date(2025, 1, 1)
    )
    result = _run(element)

    (decision,) = [
        d for d in result.decisions if d.reason_code.startswith("individual")
    ]
    assert decision.reason_code == "individual_element_absorbed"
    assert decision.amount == Decimal(0)


def test_a_cut_of_the_minimo_does_not_raise_the_element() -> None:
    """A lower minimo on the run than on ``as_of`` leaves the stated amount."""
    level = load_ccnl(_CCNL).level_by_code("4")
    cut = level.model_copy(
        update={
            "base_salary": TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=date(2025, 1, 1),
                        valid_until=date(2026, 1, 1),
                        value=Decimal(1300),
                    ),
                    ValidityPeriod(
                        valid_from=date(2026, 1, 1),
                        valid_until=None,
                        value=Decimal(1200),
                    ),
                )
            )
        }
    )
    element = IndividualElement(
        "superminimo", Decimal(100), absorbable=True, as_of=date(2025, 6, 1)
    )

    assert monthly_on(element, cut, date(2026, 6, 1)) == Decimal(100)


def test_an_as_of_before_the_tables_is_rejected() -> None:
    """The level has no minimo in 1990 to absorb from."""
    element = IndividualElement(
        "superminimo", Decimal(100), absorbable=True, as_of=date(1990, 1, 1)
    )

    with pytest.raises(InvalidInputError, match="no minimo"):
        _run(element)


def test_no_elements_or_an_unknown_level_leave_the_ccnl_as_it_is() -> None:
    """Every level takes the worker's elements, at the worker's amount.

    An apprentice may be paid on a level below the destination: its chain
    pays the element as the destination's would.  An absorbable element
    is valued on the minimo of the worker's level 4 (1,222.46 on 1 March
    2025, 1,257.46 on 1 June 2026: 100 - 35 = 65), not of level 5.
    """
    ccnl = load_ccnl(_CCNL)
    element = IndividualElement("ad_personam", Decimal(10))
    absorbable = IndividualElement(
        "superminimo", Decimal(100), absorbable=True, as_of=date(2025, 3, 1)
    )
    day = date(2026, 6, 1)

    assert with_individual_elements(ccnl, "4", (), day) is ccnl
    assert with_individual_elements(ccnl, "9Z", (element,), day) is ccnl
    changed = with_individual_elements(ccnl, "4", (element, absorbable), day)
    for code in ("4", "5"):
        added = changed.level_by_code(code).fixed_allowances[-2:]
        assert [a.code for a in added] == ["ad_personam", "superminimo"]
        assert [a.monthly.value_at(day) for a in added] == [Decimal(10), Decimal(65)]


@pytest.mark.parametrize(
    ("individual", "held"),
    [(None, True), (SupplementTfr.INCLUDED, True), (SupplementTfr.EXCLUDED, False)],
)
def test_the_ccnl_may_keep_the_elements_out_of_the_tfr(
    individual: SupplementTfr | None, *, held: bool
) -> None:
    """Whatever the element says; its amount and its months stay."""
    ccnl = load_ccnl("chimica-affini-pmi-unionchimica")
    work = ccnl.work_rules
    assert work is not None
    assert work.supplement_tfr is not None
    rule = work.supplement_tfr.model_copy(update={"individual": individual})
    ccnl = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"supplement_tfr": rule})}
    )
    merit = IndividualElement("merit", Decimal(100), extra_months=False)
    out = IndividualElement("other", Decimal(50), tfr_relevant=False)
    level = with_individual_elements(
        ccnl, "D", (merit, out), date(2026, 9, 1)
    ).level_by_code("D")
    lines = {a.code: a for a in level.fixed_allowances if a.individual}

    assert {c: a.tfr_relevant for c, a in lines.items()} == {
        "merit": held,
        "other": False,
    }
    assert lines["merit"].months_per_year == 12
    assert lines["merit"].monthly.value_at(date(2026, 9, 1)) == Decimal(100)


def test_individual_decisions_record_both_amounts_and_rule_identity() -> None:
    """Commercio art. 23: 1,257.46 to 1,292.46 absorbs 35 of 100 EUR.

    An 80 EUR non-absorbable element stays at 80; the decision must retain
    both the agreed amount and the date from which the 35 EUR is measured.
    """
    elements = (
        IndividualElement(
            "superminimo", Decimal(100), absorbable=True, as_of=date(2026, 6, 1)
        ),
        IndividualElement("merit", Decimal(80)),
    )
    period = PeriodInput(
        run=PayrollRun.regular(2026, 12),
        payment_date=date(2026, 12, 18),
        employment=Employment(
            ccnl_id=_CCNL,
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            individual_elements=elements,
        ),
        employer=EmployerProfile(headcount=Headcount(60)),
    )
    ctx = build_context(
        period.calculation_request(), bundled_repository(), bundled_policies()
    )
    ruleset = ctx.contract.ccnl.ruleset
    assert ruleset is not None

    distinct = ruleset.model_copy(
        update={"id": "ccnl/individual-agreement", "version": "2026.1"}
    )
    for contract, rule, version in (
        (
            replace(
                ctx.contract,
                ccnl=ctx.contract.ccnl.model_copy(update={"ruleset": distinct}),
            ),
            "ccnl/individual-agreement",
            "2026.1",
        ),
        (ctx.contract, ruleset.id, ruleset.version),
        (
            replace(
                ctx.contract,
                ccnl=ctx.contract.ccnl.model_copy(update={"ruleset": None}),
            ),
            "ccnl/commercio-confcommercio",
            "2026",
        ),
    ):
        decisions = individual_element_decisions(replace(ctx, contract=contract))
        assert len(decisions) == 2
        for decision, reason, inputs, amount in zip(
            decisions,
            ("individual_element_absorbed", "individual_element_paid"),
            (
                {
                    "element": "superminimo",
                    "stated": Decimal(100),
                    "as_of": "2026-06-01",
                },
                {"element": "merit", "stated": Decimal(80)},
            ),
            (Decimal(65), Decimal(80)),
            strict=True,
        ):
            assert (
                decision.capability,
                decision.status,
                decision.reason_code,
                decision.rule,
                decision.rule_version,
                dict(decision.inputs),
                decision.source,
                decision.amount,
                decision.origin,
            ) == (
                "base_salary",
                CalculationStatus.FINAL,
                reason,
                rule,
                version,
                inputs,
                None,
                amount,
                DecisionOrigin.ENGINE,
            )


def test_invalid_as_of_identifies_the_rejected_input() -> None:
    """Art. 23: a 1990 minimo is unavailable; 100 EUR cannot be absorbed."""
    element = IndividualElement(
        "superminimo", Decimal(100), absorbable=True, as_of=date(1990, 1, 1)
    )
    with pytest.raises(InvalidInputError, match="no minimo") as exc:
        monthly_on(element, load_ccnl(_CCNL).level_by_code("4"), date(2026, 12, 1))
    assert exc.value.field == "IndividualElement.as_of"
    assert exc.value.feature == "base_salary"
    assert exc.value.code == "invalid_input"


def test_non_absorbable_stated_before_the_tables_stays_whole() -> None:
    """An 80 EUR ad personam not subject to art. 23 absorbs no 1990 minimo."""
    element = IndividualElement("merit", Decimal(80), as_of=date(1990, 1, 1))
    assert monthly_on(
        element, load_ccnl(_CCNL).level_by_code("4"), date(2026, 12, 1)
    ) == Decimal(80)


def _allowance(
    code: str,
    amount: str,
    *,
    months: int | None = None,
    individual: bool = False,
    apprenticeship_pct_relevant: bool = True,
    absorbed_by_individual_excess: bool = False,
    absorbed_share: Decimal | None = None,
) -> Allowance:
    """Build a single-tranche monthly allowance for a clause scenario.

    Returns:
        The allowance with its stated amount and flags.
    """
    return Allowance(
        code=code,
        description=f"individual element {code}" if individual else code,
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date.min, valid_until=None, value=Decimal(amount)
                ),
            )
        ),
        months_per_year=months,
        individual=individual,
        apprenticeship_pct_relevant=apprenticeship_pct_relevant,
        absorbed_by_individual_excess=absorbed_by_individual_excess,
        absorbed_share=absorbed_share,
    )


def test_twelve_month_elements_absorb_only_regular_month_pay() -> None:
    """Turismo art. 145: 50 less (20 + 15 + 30) is zero in December.

    The extra month keeps 50 - 30 = 20: the first 12-month element gives
    up 20, while the second keeps 15 and the extra-month element keeps 30.
    """
    ccnl = load_ccnl(_CCNL)
    base = _allowance("supplement", "50", absorbed_by_individual_excess=True)
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                lv.model_copy(update={"fixed_allowances": (*lv.fixed_allowances, base)})
                for lv in ccnl.levels
            )
        }
    )
    elements = (
        IndividualElement("first", Decimal(20), extra_months=False),
        IndividualElement("second", Decimal(15), extra_months=False),
        IndividualElement("extra", Decimal(30)),
    )
    level = with_individual_elements(
        ccnl, "4", elements, date(2026, 12, 1)
    ).level_by_code("4")
    assert level.fixed_allowances[-5:] == (
        base.model_copy(update={"monthly": _allowance("supplement", "0").monthly}),
        _allowance(
            "supplement_EXTRA_MONTHS",
            "20",
            individual=True,
            apprenticeship_pct_relevant=False,
        ),
        _allowance(
            "first", "0", months=12, individual=True, apprenticeship_pct_relevant=False
        ),
        _allowance(
            "second",
            "15",
            months=12,
            individual=True,
            apprenticeship_pct_relevant=False,
        ),
        _allowance("extra", "30", individual=True, apprenticeship_pct_relevant=False),
    )


def test_share_is_rounded_down_and_only_the_current_tranche_changes() -> None:
    """Comunicazione art. 71: half of 10.03 is 5.015, capped at 5.01 EUR."""
    ccnl = load_ccnl(_CCNL)
    base = _allowance(
        "supplement",
        "10.03",
        absorbed_by_individual_excess=True,
        absorbed_share=Decimal("0.5"),
    )
    old = ValidityPeriod(
        valid_from=date(2025, 1, 1),
        valid_until=date(2026, 1, 1),
        value=Decimal(8),
    )
    current = ValidityPeriod(
        valid_from=date(2026, 1, 1), valid_until=None, value=Decimal("10.03")
    )
    base = base.model_copy(update={"monthly": TimeSeries(periods=(old, current))})
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                lv.model_copy(update={"fixed_allowances": (*lv.fixed_allowances, base)})
                for lv in ccnl.levels
            )
        }
    )
    level = with_individual_elements(
        ccnl, "4", (IndividualElement("merit", Decimal(20)),), date(2026, 12, 1)
    ).level_by_code("4")
    assert level.fixed_allowances[-2:] == (
        base.model_copy(
            update={
                "monthly": TimeSeries(
                    periods=(old, current.model_copy(update={"value": Decimal("5.02")}))
                )
            }
        ),
        _allowance("merit", "20", individual=True, apprenticeship_pct_relevant=False),
    )


def test_missing_tfr_policy_keeps_individual_tfr_entitlement() -> None:
    """Civil code art. 2120: an 80 EUR element enters TFR absent exclusion."""
    ccnl = load_ccnl(_CCNL).model_copy(update={"work_rules": None})
    line = (
        with_individual_elements(
            ccnl, "4", (IndividualElement("merit", Decimal(80)),), date(2026, 12, 1)
        )
        .level_by_code("4")
        .fixed_allowances[-1]
    )
    assert line == _allowance(
        "merit", "80", individual=True, apprenticeship_pct_relevant=False
    )


@pytest.mark.parametrize(
    ("not_absorbed_from", "paid"),
    [
        pytest.param(None, "30.00", id="every-increase-absorbs"),
        pytest.param(date(2025, 11, 1), "100.00", id="none-absorbs"),
        pytest.param(date(2025, 11, 2), "65.00", id="the-first-one-absorbs"),
        pytest.param(date(2025, 6, 1), "100.00", id="before-the-stated-day"),
        pytest.param(date(2026, 11, 1), "65.00", id="the-last-one-adds"),
    ],
)
def test_the_increases_from_a_day_on_add_to_the_element(
    not_absorbed_from: date | None, paid: str
) -> None:
    """Two increases of EUR 35.00: 1 November 2025 and 1 November 2026."""
    element = IndividualElement(
        "superminimo", Decimal(100), absorbable=True, as_of=date(2025, 10, 1)
    )
    level = load_ccnl(_CCNL).level_by_code("4")
    amount = monthly_on(element, level, date(2026, 11, 1), not_absorbed_from)
    assert amount == Decimal(paid)
