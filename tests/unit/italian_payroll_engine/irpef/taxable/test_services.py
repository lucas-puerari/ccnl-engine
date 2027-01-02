"""Taxable income of one run: the PdR split, the run, the projection, lett. b)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.irpef.taxable import services
from italian_payroll_engine.irpef.taxable.services import (
    _alone_in_the_run,
    _PdrSplit,
    pdr_split,
    taxable_income,
)
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime

if TYPE_CHECKING:
    from italian_payroll_engine.pension_fund.rules import PensionContribution

_D = Decimal
_RATE = _D("0.0919")


def _inp(**changes: object) -> Any:  # noqa: ANN401
    """Return the facts of a run that the taxable reads, ``changes`` applied.

    Returns:
        A stand-in for the amounts input of the run.
    """
    facts: dict[str, object] = {
        "pdr_rules": SimpleNamespace(max_amount=_D(3000), flat_tax_rate=_D("0.05")),
        "opening": SimpleNamespace(
            fringe=SimpleNamespace(pdr=_D(0)),
            earnings=SimpleNamespace(taxable=_D(10000)),
        ),
        "event_substitute_base": _D(0),
        "event_irpef_base": _D(0),
        "event_separate_base": _D(0),
        "event_apart_inps_base": _D(0),
        "event_inps_base": _D(0),
        "monthly_gross": _D(2000),
        "upcoming_gross": _D(12000),
        "upcoming_elements": _D(0),
        "upcoming_substitute": _D(0),
        "additional_month": False,
        "impatriati": None,
        "rules": SimpleNamespace(inps=SimpleNamespace(base_whole_euro=True)),
    }
    facts.update(changes)
    return SimpleNamespace(**facts)


_NO_PDR = _PdrSplit(eligible=_D(0), excess=_D(0), substitute_tax=_D(0))


def test_the_pdr_beyond_the_cap_left_is_its_excess() -> None:
    """1,000 of a 3,000 cap used: 2,500 of PdR, 229.75 INPS, 270.25 beyond it."""
    opening = SimpleNamespace(
        fringe=SimpleNamespace(pdr=_D(1000)), earnings=SimpleNamespace(taxable=_D(0))
    )

    inp = _inp(
        event_substitute_base=_D(2500), event_inps_base=_D(2500), opening=opening
    )
    split = pdr_split(inp, _D("413.55"), _RATE)

    assert split == _PdrSplit(
        eligible=_D(2000),
        excess=_D("270.25"),
        substitute_tax=_D(100),
        inps=_D("229.75"),
    )
    assert split.net == _D("2270.25")


def test_the_pdr_within_the_cap_is_taxed_net_of_its_inps() -> None:
    """AdE circ. 28/E/2016 par. 1.4: 1,000 at 9.757% leaves 902.43 to the rate."""
    inp = _inp(event_substitute_base=_D(1000), event_inps_base=_D(1000))
    split = pdr_split(inp, _D("292.71"), _D("0.09757"))

    assert split == _PdrSplit(
        eligible=_D("902.43"),
        excess=_D(0),
        substitute_tax=_D("45.12"),
        inps=_D("97.57"),
    )


def test_the_inps_of_the_pdr_is_no_deduction_of_the_ordinary_taxable() -> None:
    """The run: 2,000 gross with 1,000 of PdR and 275.70 INPS keeps 1,816.20."""
    inp = _inp(event_substitute_base=_D(1000), event_inps_base=_D(1000))
    inps = _D("275.70")
    with_pdr = taxable_income(inp, inps, _RATE, pdr_split(inp, inps, _RATE))
    plain = taxable_income(_inp(), _D("183.80"), _RATE, _NO_PDR)

    assert with_pdr.period == plain.period == _D("1816.20")


def test_the_excess_pdr_joins_the_irpef_base_and_the_run() -> None:
    """The run: gross less INPS plus the IRPEF base, the PdR excess included."""
    pdr = _PdrSplit(eligible=_D(0), excess=_D(300), substitute_tax=_D(0))

    taxable = taxable_income(_inp(event_irpef_base=_D(100)), _D(183.80), _RATE, pdr)

    assert taxable.irpef_base == _D(400)
    assert taxable.period == _D("2216.20")
    assert taxable.projected == _D(10000) + _D("2216.20") + _D(12000) - _D("1102.80")


def test_a_pension_fund_changes_the_run_and_the_projection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The adjustment of the run, and that of the slots still to come, add up."""
    seen: list[object] = []

    def projected(inp: object, pension: object) -> Decimal:
        seen.append(pension)
        return _D(-50) if pension is not None else _D(0)

    monkeypatch.setattr(services, "projected_adjustment", projected)
    pension: PensionContribution = SimpleNamespace(taxable_adjustment=_D(-20))  # type: ignore[assignment]

    taxable = taxable_income(_inp(), _D(183.80), _RATE, _NO_PDR, pension)

    assert seen == [pension]
    assert taxable.period == _D("1796.20")
    assert taxable.projected == _D(10000) + _D("1796.20") + _D(12000) - _D(
        "1102.80"
    ) - _D(50)


@pytest.mark.parametrize(
    ("separate_base", "excess", "expected"),
    [
        (_D(1000), _D(0), _D("908.10")),
        (_D(600), _D("363.24"), _D("908.10")),
        (_D(5000), _D(0), _D("1816.20")),
    ],
)
def test_lett_b_withholds_the_premiums_net_of_the_inps_of_the_run(
    separate_base: Decimal, excess: Decimal, expected: Decimal
) -> None:
    """Premiums less INPS at the run rate, plus the net PdR excess, capped."""
    pdr = _PdrSplit(eligible=_D(0), excess=excess, substitute_tax=_D(0))

    taxable = taxable_income(
        _inp(event_separate_base=separate_base), _D(183.80), _RATE, pdr
    )

    assert taxable.separate == min(expected, taxable.period)


def test_the_inps_of_the_pay_taxed_apart_is_no_ordinary_deduction() -> None:
    """Art. 19 c. 2 TUIR: 1000 taxed apart at 9.49% gives 94.90 back."""
    rate = _D("0.0949")
    plain = taxable_income(_inp(), _D("189.80"), rate, _NO_PDR)
    inp = _inp(event_apart_inps_base=_D(1000), event_inps_base=_D(1000))
    apart = taxable_income(inp, _D("284.70"), rate, _NO_PDR)

    assert (apart.period, apart.apart_inps) == (plain.period, _D("94.90"))


def _alone(**changes: object) -> Any:  # noqa: ANN401
    """Return the facts of a run without ordinary pay.

    Returns:
        :func:`_inp` with no monthly pay.
    """
    return _inp(monthly_gross=_D(0), **changes)


def test_the_pay_taxed_apart_alone_takes_the_whole_inps() -> None:
    """751.88 of notice: the INPS is 9.44% of 752, 70.99, not 70.98 of 751.88."""
    amount = _D("751.88")
    inp = _alone(event_inps_base=amount, event_apart_inps_base=amount)

    found = taxable_income(inp, _D("70.99"), _D("0.0944"), _NO_PDR)

    assert (found.period, found.apart_inps) == (_D(0), _D("70.99"))


@pytest.mark.parametrize(
    ("facts", "apart", "period"),
    [
        ({}, "70.99", "0.00"),
        ({"event_irpef_base": _D(100)}, "70.98", "99.99"),
        ({"rules": SimpleNamespace(inps=None)}, "0", "-70.99"),
    ],
    ids=["no_ordinary_pay", "ordinary_pay", "no_inps_rules"],
)
def test_a_sum_of_the_firm_in_the_base_leaves_the_inps_to_the_notice(
    facts: dict[str, object], apart: str, period: str
) -> None:
    """751.88 of notice and 0.30 for the 2.00 the firm owes the Cassa Edile."""
    inp = _alone(
        event_inps_base=_D("752.18"), event_apart_inps_base=_D("751.88"), **facts
    )

    found = taxable_income(inp, _D("70.99"), _D("0.0944"), _NO_PDR)

    assert (found.apart_inps, found.period) == (_D(apart), _D(period))


def test_the_pdr_alone_takes_the_whole_inps() -> None:
    """751.88 of PdR leave 680.89 to the substitute tax and nothing else."""
    amount = _D("751.88")
    inp = _alone(event_inps_base=amount, event_substitute_base=amount)
    inps, rate = _D("70.99"), _D("0.0944")

    split = pdr_split(inp, inps, rate)

    assert (split.inps, split.eligible) == (inps, _D("680.89"))
    assert taxable_income(inp, inps, rate, split).period == _D(0)


def test_the_two_shares_of_the_inps_add_up_to_it() -> None:
    """94.91 on 500 of notice and 500 of PdR: 47.46 and the 47.45 left."""
    half, inps, rate = _D(500), _D("94.91"), _D("0.0949")
    inp = _alone(
        event_inps_base=_D(1000), event_apart_inps_base=half, event_substitute_base=half
    )

    split = pdr_split(inp, inps, rate)
    found = taxable_income(inp, inps, rate, split)

    assert (split.inps, found.apart_inps) == (_D("47.46"), _D("47.45"))
    assert found.period == _D(0)


def test_a_pdr_left_ordinary_has_no_share_of_its_own() -> None:
    """An employer that withholds no tax: the PdR stays in the ordinary taxable."""
    half, inps = _D(500), _D("94.91")
    inp = _alone(
        event_inps_base=_D(1000), event_apart_inps_base=half, event_substitute_base=half
    )
    ordinary = _PdrSplit(eligible=_D(0), excess=half, substitute_tax=_D(0))

    found = taxable_income(inp, inps, _D("0.0949"), ordinary)

    assert found.apart_inps == _D("47.46")
    assert found.period == _D("452.55")


def test_a_pay_above_the_base_of_the_run_is_at_the_rate() -> None:
    """An absence of 700 leaves a base of 300 under 1,000 of notice: 94.90."""
    inp = _alone(event_inps_base=_D(300), event_apart_inps_base=_D(1000))

    found = taxable_income(inp, _D("28.47"), _D("0.0949"), _NO_PDR)

    assert found.apart_inps == _D("94.90")


def test_a_run_without_pay_shares_nothing() -> None:
    """No base, no INPS: the taxable is zero."""
    assert taxable_income(_alone(), _D(0), _RATE, _NO_PDR).period == _D(0)


@pytest.mark.parametrize(
    ("whole_euro", "share"), [(True, "91.70"), (False, "91.68")], ids=["euro", "cent"]
)
def test_the_share_is_taken_on_the_base_as_rounded(
    *, whole_euro: bool, share: str
) -> None:
    """1,000 of 2,000.49 with 183.40: over 2,000, or 2,000.49 to the cent."""
    rules = SimpleNamespace(inps=SimpleNamespace(base_whole_euro=whole_euro))
    inp = _inp(
        monthly_gross=_D("1000.49"),
        event_inps_base=_D(1000),
        event_apart_inps_base=_D(1000),
        rules=rules,
    )

    found = taxable_income(inp, _D("183.40"), _D("0.0917"), _NO_PDR)

    assert found.apart_inps == _D(share)


def test_a_base_rounded_to_zero_is_not_divided_by() -> None:
    """0.40 of base, 0.30 of it apart: three quarters of 0.04."""
    inp = _inp(
        monthly_gross=_D("0.10"),
        event_inps_base=_D("0.30"),
        event_apart_inps_base=_D("0.30"),
    )

    assert taxable_income(inp, _D("0.04"), _RATE, _NO_PDR).apart_inps == _D("0.03")


def test_a_domestic_worker_owes_nothing_on_a_part_of_the_pay() -> None:
    """The contributions go by the hour worked: no share on the notice."""
    inp = _inp(
        event_apart_inps_base=_D(1000),
        event_inps_base=_D(1000),
        rules=SimpleNamespace(inps=None),
    )

    assert taxable_income(inp, _D(50), _D(0), _NO_PDR).apart_inps == _D(0)


@pytest.mark.parametrize(("part", "alone"), [(0, False), (50, True), (100, False)])
def test_apart_pay_alone_requires_a_positive_share_with_room_in_the_event_base(
    part: int, alone: bool
) -> None:
    """The special leftover-share rule only applies between zero and the base."""
    inp = _inp(monthly_gross=_D(0), event_inps_base=_D(100))
    assert _alone_in_the_run(inp, _D(part), _D(0)) is alone


@pytest.mark.parametrize(
    ("salary", "event_base", "inps", "apart", "period"),
    [(0, 310, 31, 11, 0), (1000, 300, 130, 10, 900)],
)
def test_apart_inps_excludes_the_pdr_share_when_both_are_paid(
    salary: int, event_base: int, inps: int, apart: int, period: int
) -> None:
    """The €100 notice takes €10 INPS or the €11 residual when it is alone."""
    inp = _inp(
        monthly_gross=_D(salary),
        event_inps_base=_D(event_base),
        event_apart_inps_base=_D(100),
        event_substitute_base=_D(200),
    )
    pdr = _PdrSplit(eligible=_D(180), excess=_D(0), substitute_tax=_D(9), inps=_D(20))
    taxable = taxable_income(inp, _D(inps), _D("0.10"), pdr)
    assert (taxable.apart_inps, taxable.period) == (_D(apart), _D(period))


@pytest.mark.parametrize(
    ("gross", "inps", "pension", "taxable_before", "period", "annual"),
    [(600100, 300, 100, 299850, 1670, 302420), (10000, 900, 100, 4500, 910, 5860)],
)
def test_impatriati_reduction_accounts_for_prior_and_projected_net_contributions(
    gross: int, inps: int, pension: int, taxable_before: int, period: int, annual: int
) -> None:
    """Near the cap only €300 remains; below it half of €1,820 and €900 is exempt."""
    inp = _inp(
        opening=SimpleNamespace(
            earnings=SimpleNamespace(
                gross=_D(gross),
                inps_employee=_D(inps),
                pension_deducted=_D(pension),
                taxable=_D(taxable_before),
            )
        ),
        impatriati=ImpatriatiRegime(date(2026, 1, 1), minor_child=False),
        rules=SimpleNamespace(year=2026, inps=SimpleNamespace(base_whole_euro=True)),
        upcoming_gross=_D(1000),
    )
    taxable = taxable_income(inp, _D(180), _D("0.10"), _NO_PDR)
    assert (taxable.period, taxable.projected) == (_D(period), _D(annual))


def test_the_projection_adds_the_elements_and_leaves_out_the_taxed_increment() -> None:
    """Elements recur net of INPS; the 5% renewal increment stays out.

    10,000 opening + 1,800 run + 12,000 upcoming less 1,200 INPS, plus
    300 elements less 30 INPS, less 1,000 increment under the substitute tax.
    """
    found = taxable_income(
        _inp(upcoming_elements=_D(300), upcoming_substitute=_D(1000)),
        _D(200),
        _D("0.1"),
        _NO_PDR,
    )

    assert found.projected == _D(10000) + _D(1800) + _D(12300) - _D(1230) - _D(1000)


@pytest.mark.parametrize(("taxable", "apart"), [("1500", "1500"), ("-10", "0")])
def test_an_extra_month_run_is_separate_as_a_whole(taxable: str, apart: str) -> None:
    """Art. 23 c. 2 lett. b): the whole of it, never below zero."""
    found = services._separate(
        _inp(additional_month=True), _D(taxable), _RATE, _PdrSplit(_D(0), _D(0), _D(0))
    )

    assert found == _D(apart)
