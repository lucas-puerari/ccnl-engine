"""Hand oracle: the uplift IVS and the assistance of the ex IPOST fund.

INPS circ. 35/2011: the fixed pay is raised by 18% for the IVS and the
credit, the accessory pay counting only past that 18% (par. 2.1); the
worker pays 0.40% on 80% of the fixed pay net of the pension withholding
(par. 3).  Fixed pay 2000.00, IVS 8.85 and 23.80: uplift 360.00, worker
31.86, employer 85.68; assistance base 2000 x 0.9115 x 0.80 = 1458.40,
0.40% = 5.83.  With 100.00 of accessory pay the uplift is 260.00; with a
deduction of 500.00 the fixed pay is 1500.00 and the uplift 270.00.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.amount.types import PublicTerms
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.contribution.special_fund.models import (
    FundAssistance,
    SpecialPensionFund,
    with_special_fund,
)
from italian_payroll_engine.contribution.special_fund.services import (
    ASSISTANCE_EMPLOYEE,
    UPLIFT_EMPLOYEE,
    UPLIFT_EMPLOYER,
    FundContributions,
    _with,
    uplift_excluded,
    with_fund_contributions,
)
from italian_payroll_engine.employer.inputs import Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.period.step.input.services import (
    amounts_input,
    variable_events,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from tests.unit.italian_payroll_engine.builders import EMPLOYER_50, run_context
from tests.unit.italian_payroll_engine.contribution.builders import inps_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.sector.models import YearRules

_PROVENANCE = RuleProvenance.model_validate({"status": "assumed", "location": None})
_FUND = SpecialPensionFund(
    code="IPOST",
    employer_ivs_rate=Decimal("0.2380"),
    employee_ivs_rate=Decimal("0.0885"),
    excluded_employer_rate=Decimal("0.0068"),
    tfr_ivs_deduction=False,
    credit_employee_rate=Decimal("0.0035"),
    assistance=FundAssistance(
        employee_rate=Decimal("0.0040"), base_share=Decimal("0.80")
    ),
    fixed_pay_uplift=Decimal("0.18"),
    provenance=_PROVENANCE,
)


def _rules(ceiling: str | None = None) -> YearRules:
    return with_special_fund(inps_year_rules(ceiling), _FUND)


@dataclass(frozen=True)
class _Input:
    rules: YearRules
    monthly_gross: Decimal = Decimal("2000.00")
    event_inps_base: Decimal = Decimal(0)
    additional_month: bool = False
    ivs_ceiling_applies: bool = False
    ytd_inps_base: Decimal = Decimal(0)
    public: PublicTerms = field(default_factory=lambda: PublicTerms(special_fund=_FUND))
    contract_type: Permanent = field(default_factory=Permanent)
    category: None = None


_EMPLOYEE = ContributionComponent(
    "ivs_employee", Decimal(2000), Decimal("0.0885"), Decimal("177.00")
)
_EMPLOYER = ContributionComponent(
    "ivs_employer", Decimal(2000), Decimal("0.2380"), Decimal("476.00")
)
_BREAKDOWN = ContributionBreakdown(
    Decimal("177.00"), Decimal("476.00"), (_EMPLOYEE, _EMPLOYER)
)


def _run(inp: _Input, ivs_base: Decimal = Decimal(2000)) -> FundContributions:
    return with_fund_contributions(cast("_AmountsInput", inp), _BREAKDOWN, ivs_base)


def _amounts(inp: _Input) -> dict[str, Decimal]:
    return {c.name: c.amount for c in _run(inp).breakdown.components}


def test_the_uplift_and_the_assistance_of_a_month() -> None:
    """Uplift 360.00 at both IVS rates, assistance 5.83, in their places."""
    result = _run(_Input(_rules()))
    names = [c.name for c in result.breakdown.components]
    assert names == [
        "ivs_employee",
        UPLIFT_EMPLOYEE,
        ASSISTANCE_EMPLOYEE,
        "ivs_employer",
        UPLIFT_EMPLOYER,
    ]
    amounts = {c.name: c for c in result.breakdown.components}
    assert amounts[UPLIFT_EMPLOYEE].base == Decimal("360.00")
    assert amounts[UPLIFT_EMPLOYEE].rate == Decimal("0.0885")
    assert amounts[UPLIFT_EMPLOYEE].amount == Decimal("31.86")
    assert amounts[UPLIFT_EMPLOYER].rate == Decimal("0.2380")
    assert amounts[UPLIFT_EMPLOYER].amount == Decimal("85.68")
    assert amounts[ASSISTANCE_EMPLOYEE].base == Decimal("1458.40")
    assert amounts[ASSISTANCE_EMPLOYEE].rate == Decimal("0.0040")
    assert amounts[ASSISTANCE_EMPLOYEE].amount == Decimal("5.83")
    assert result.uplift == Decimal("360.00")
    assert result.employee_rate == Decimal("0.0040") * Decimal("0.9115") * Decimal(
        "0.80"
    )
    assert result.breakdown.employee == Decimal("177.00") + Decimal("31.86") + Decimal(
        "5.83"
    )
    assert result.breakdown.employer == Decimal("476.00") + Decimal("85.68")


def test_the_uplift_uses_the_reduced_ivs_rates_of_an_apprentice() -> None:
    """The 360.00 uplift takes first-year IVS at 5.84% and 1.50%."""
    ctx = run_context(
        "poste-italiane-k700",
        "C",
        employer=replace(EMPLOYER_50, headcount=Headcount(5000)),
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(months_elapsed=1),
    )
    inp = amounts_input(
        ctx, variable_events(ctx)[0], None, None, ivs_ceiling_applies=False
    )
    inp = replace(
        inp,
        rules=_rules(),
        monthly_gross=Decimal(2000),
        event_inps_base=Decimal(0),
        public=PublicTerms(special_fund=_FUND),
    )
    ordinary = ContributionBreakdown(
        Decimal("116.80"),
        Decimal("62.20"),
        (
            ContributionComponent(
                "ivs_employee", Decimal(2000), Decimal("0.0584"), Decimal("116.80")
            ),
            ContributionComponent(
                "ivs_employer", Decimal(2000), Decimal("0.015"), Decimal("30.00")
            ),
            ContributionComponent(
                "non_ivs_employer", Decimal(2000), Decimal("0.0161"), Decimal("32.20")
            ),
        ),
    )
    result = with_fund_contributions(inp, ordinary, Decimal(2000))
    components = {
        component.name: component for component in result.breakdown.components
    }

    assert components[UPLIFT_EMPLOYEE].amount == Decimal("21.02")
    assert components[UPLIFT_EMPLOYER].amount == Decimal("5.40")


def test_employee_assistance_follows_existing_components_without_an_employer_side() -> (
    None
):
    """With no employer components, append assistance after the worker's IVS."""
    ordinary = ContributionBreakdown(_EMPLOYEE.amount, Decimal(0), (_EMPLOYEE,))
    assistance = ContributionComponent(
        ASSISTANCE_EMPLOYEE, Decimal("1458.40"), Decimal("0.0040"), Decimal("5.83")
    )

    assert _with(ordinary, (assistance,), ()) == ContributionBreakdown(
        Decimal("182.83"), Decimal(0), (_EMPLOYEE, assistance)
    )


@pytest.mark.parametrize(
    ("events", "uplift"),
    [
        (Decimal("100.00"), Decimal("260.00")),
        (Decimal("360.00"), None),
        (Decimal("500.00"), None),
        (Decimal("-500.00"), Decimal("270.00")),
    ],
)
def test_the_accessory_pay_counts_only_past_the_uplift(
    events: Decimal, uplift: Decimal | None
) -> None:
    """Accessories reduce the uplift; a net deduction lowers the fixed pay."""
    assert _amounts(_Input(_rules(), event_inps_base=events)).get(UPLIFT_EMPLOYEE) == (
        None
        if uplift is None
        else (uplift * Decimal("0.0885")).quantize(Decimal("0.01"))
    )


def test_a_deduction_lowers_the_assistance_base() -> None:
    """Fixed pay 1500.00: base 1500 x 0.9115 x 0.80 = 1093.80."""
    result = _run(_Input(_rules(), event_inps_base=Decimal("-500.00")))
    base = {c.name: c.base for c in result.breakdown.components}
    assert base[ASSISTANCE_EMPLOYEE] == Decimal("1093.80")


def test_a_deduction_of_the_whole_pay_leaves_nothing() -> None:
    """No fixed pay: no uplift and no assistance."""
    result = _run(_Input(_rules(), event_inps_base=Decimal("-2500.00")))
    assert result.breakdown is _BREAKDOWN
    assert result.uplift == Decimal(0)
    assert result.employee_rate == Decimal(0)


def test_an_extra_month_has_no_uplift_and_no_assistance() -> None:
    """The tredicesima is not monthly fixed pay."""
    result = _run(_Input(_rules(), additional_month=True))
    assert result.breakdown is _BREAKDOWN


@pytest.mark.parametrize(
    ("ytd", "applies", "uplift"),
    [
        (Decimal("119000.00"), True, Decimal("360.00")),
        (Decimal("119900.00"), True, Decimal("100.00")),
        (Decimal("121000.00"), True, None),
        (Decimal("121000.00"), False, Decimal("360.00")),
    ],
)
def test_the_uplift_stops_at_the_massimale(
    ytd: Decimal, applies: bool, uplift: Decimal | None
) -> None:
    """Massimale 122000.00: the uplift fits what the year leaves."""
    inp = _Input(_rules("122000.00"), ivs_ceiling_applies=applies, ytd_inps_base=ytd)
    bases = {c.name: c.base for c in _run(inp).breakdown.components}
    assert bases.get(UPLIFT_EMPLOYER) == uplift


def test_no_massimale_no_cap() -> None:
    """Without a massimale the whole uplift is charged."""
    inp = _Input(_rules(), ivs_ceiling_applies=True, ytd_inps_base=Decimal("10E6"))
    assert _run(inp).uplift == Decimal("360.00")


def test_a_fund_without_uplift_or_assistance_adds_nothing() -> None:
    """Only the rates of the fund apply."""
    bare = _FUND.model_copy(update={"fixed_pay_uplift": None, "assistance": None})
    result = _run(_Input(_rules(), public=PublicTerms(special_fund=bare)))
    assert result.breakdown is _BREAKDOWN
    assert result.uplift == Decimal(0)


def test_without_a_fund_nothing_is_added() -> None:
    """A worker of the FPLD."""
    result = _run(_Input(inps_year_rules(), public=PublicTerms()))
    assert result.breakdown is _BREAKDOWN
    assert (result.uplift, result.employee_rate) == (Decimal(0), Decimal(0))


@pytest.mark.parametrize(
    ("events", "uplift"),
    [(Decimal(0), Decimal("270.00")), (Decimal("100.00"), Decimal("170.00"))],
)
def test_the_excluded_allowances_are_not_raised(
    events: Decimal, uplift: Decimal
) -> None:
    """A contingenza of 500.00 read as IIS: 18% of 1500.00 = 270.00."""
    terms = PublicTerms(special_fund=_FUND, uplift_excluded=Decimal("500.00"))
    inp = _Input(_rules(), event_inps_base=events, public=terms)
    result = _run(inp)
    assert result.uplift == uplift
    bases = {c.name: c.base for c in result.breakdown.components}
    assert bases[ASSISTANCE_EMPLOYEE] == Decimal("1458.40")


def test_an_excluded_allowance_above_the_fixed_pay_raises_nothing() -> None:
    """Nothing is left to raise; the accessory pay stays contributory as is."""
    terms = PublicTerms(special_fund=_FUND, uplift_excluded=Decimal("2500.00"))
    assert _run(_Input(_rules(), public=terms)).uplift == Decimal(0)


@pytest.mark.parametrize(
    ("ccnl", "level", "excluded"),
    [
        ("poste-italiane-k700", "C", "524.86"),
        ("metalmeccanico-federmeccanica", "C3", "0"),
    ],
)
def test_only_allowances_named_by_the_fund_are_excluded(
    ccnl: str, level: str, excluded: str
) -> None:
    """Poste level C excludes its contingenza; ordinary IVS excludes nothing."""
    ctx = run_context(
        ccnl,
        level,
        employer=replace(EMPLOYER_50, headcount=Headcount(5000)),
        category=WorkerCategory.IMPIEGATO,
    )

    amount = uplift_excluded(ctx)

    assert isinstance(amount, Decimal)
    assert amount == Decimal(excluded)
