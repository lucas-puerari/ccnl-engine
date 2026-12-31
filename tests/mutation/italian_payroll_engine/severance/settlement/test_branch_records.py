"""Complete TFR settlement records at the tax and service boundaries."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.severance.loaders import load_tfr_settlement_rules
from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
from italian_payroll_engine.severance.settlement import services
from italian_payroll_engine.severance.settlement.fund.services import _Fund
from italian_payroll_engine.severance.settlement.services import (
    TfrSettlement,
    _applied_rate,
    _with_tax,
    settle_terminations,
    tfr_settlement,
)
from italian_payroll_engine.termination.inputs import TerminationTFREvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ZERO = Decimal(0)


@pytest.mark.parametrize(
    ("revaluations", "taxable", "tax"),
    [
        (Decimal(200), Decimal(1200), Decimal(276)),
        (_ZERO, Decimal(1400), Decimal(322)),
    ],
)
def test_tax_complete_record(
    revaluations: Decimal, taxable: Decimal, tax: Decimal
) -> None:
    """1000 fund + 400 quotas - 200 taxed revaluations = 1200 at 23%."""
    ctx = cast("RunContext", SimpleNamespace(withholding_agent=True))
    event = TerminationTFREvent(date(2026, 3, 10), separate_tax_rate=Decimal("0.23"))
    settlement = TfrSettlement(Decimal(1400), None, inputs={"fund": Decimal(1000)})
    fund = _Fund(Decimal(1000), revaluations, _ZERO)
    actual = _with_tax(settlement, (ctx, None, ()), fund, Decimal(400), 3, event)
    assert actual == TfrSettlement(
        payout=Decimal(1400),
        payout_gap=None,
        revaluation_pending=False,
        tax=tax,
        tax_gap=None,
        caller_rate=Decimal("0.23"),
        untaxed=False,
        inputs={
            "fund": Decimal(1000),
            "revaluations_taxed": revaluations,
            "taxable": taxable,
            "tax": tax,
        },
    )


def test_paid_advance_reduces_the_taxable_base() -> None:
    """1000 fund + 400 quotas - 200 taxed revaluations - 300 advance = 900."""
    ctx = cast("RunContext", SimpleNamespace(withholding_agent=True))
    advance = TfrAdvancePaid(date(2026, 2, 1), Decimal(300), Decimal(300), Decimal(69))
    event = TerminationTFREvent(date(2026, 3, 10), separate_tax_rate=Decimal("0.23"))
    actual = _with_tax(
        TfrSettlement(Decimal(1100), None),
        (ctx, None, (advance,)),
        _Fund(Decimal(1000), Decimal(200), _ZERO),
        Decimal(400),
        3,
        event,
    )
    assert actual == TfrSettlement(
        Decimal(1100),
        None,
        tax=Decimal(207),
        caller_rate=Decimal("0.23"),
        inputs={
            "revaluations_taxed": Decimal(200),
            "taxable": Decimal(900),
            "tax": Decimal(207),
        },
    )


def test_untaxed_household_keeps_the_whole_settlement() -> None:
    """A household withholds zero: it does not calculate the 23% tax."""
    ctx = cast("RunContext", SimpleNamespace(withholding_agent=False))
    settlement = TfrSettlement(Decimal(1400), None, inputs={"fund": Decimal(1000)})
    event = TerminationTFREvent(date(2026, 3, 10))
    assert _with_tax(
        settlement,
        (ctx, None, ()),
        _Fund(Decimal(1000), Decimal(200), _ZERO),
        Decimal(400),
        3,
        event,
    ) == TfrSettlement(
        Decimal(1400), None, untaxed=True, inputs={"fund": Decimal(1000)}
    )


@pytest.mark.parametrize(
    ("rate", "expected"),
    [
        (Decimal("0.23"), Decimal("0.23")),
        ("unknown", None),
        (None, None),
    ],
)
def test_only_a_decimal_rate_is_carried_forward(
    rate: Decimal | str | None, expected: Decimal | None
) -> None:
    """An invalid or missing average rate cannot tax another indemnity."""
    inputs: dict[str, Decimal | str] = {}
    if rate is not None:
        inputs["average_rate"] = rate
    settlement = TfrSettlement(Decimal(100), None, tax=Decimal(23), inputs=inputs)
    assert _applied_rate(settlement) == expected


def test_missing_tax_does_not_carry_a_rate() -> None:
    """Even a valid average rate is unusable without a computed tax."""
    settlement = TfrSettlement(
        Decimal(100), None, inputs={"average_rate": Decimal("0.23")}
    )
    assert _applied_rate(settlement) is None


@pytest.mark.parametrize("survivor", ["none", "true"])
def test_settle_terminations_passes_same_run_advances_and_flags_only_unknown_survivors(
    survivor: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The €300 advance joins this settlement; an unknown survivor adds a notice."""
    event = TerminationTFREvent(date(2026, 3, 10))
    advance = TfrAdvancePaid(date(2026, 3, 1), Decimal(300))
    ctx = cast(
        "RunContext",
        SimpleNamespace(request=SimpleNamespace(events=(event,)), run_id="run"),
    )
    settled = Mock(
        return_value=TfrSettlement(
            Decimal(1100),
            None,
            tax=Decimal(230),
            inputs={
                "eligible_death_survivor": survivor,
                "average_rate": Decimal("0.23"),
            },
        )
    )
    monkeypatch.setattr(services, "tfr_settlement", settled)
    monkeypatch.setattr(services, "_postings", Mock(return_value=((), ())))
    monkeypatch.setattr(services, "_payout_decision", Mock())
    monkeypatch.setattr(services, "_tax_decision", Mock())

    result = settle_terminations(
        ctx, Decimal(400), run_to_pension_fund=False, paid=(advance,)
    )

    settled.assert_called_once_with(
        ctx, event, Decimal(400), run_to_pension_fund=False, paid=(advance,)
    )
    assert result.rate == Decimal("0.23")
    assert tuple((i.capability, i.code, i.blocks) for i in result.issues) == (
        (("termination_tfr", "death_survivor_eligibility_unknown", False),)
        if survivor == "none"
        else ()
    )


@pytest.mark.parametrize(
    ("supplement", "months", "payout", "years", "revaluation"),
    [
        (_ZERO, "2", Decimal(1400), Decimal(2) / Decimal(12), _ZERO),
        (Decimal(600), "60", Decimal(2000), Decimal(5), _ZERO),
        (_ZERO, "2", Decimal(1400), Decimal(2) / Decimal(12), None),
        (_ZERO, "not_computed", Decimal(1400), "not_computed", _ZERO),
    ],
)
def test_service_supplement_complete_record(
    monkeypatch: pytest.MonkeyPatch,
    supplement: Decimal,
    months: str,
    payout: Decimal,
    years: Decimal | str,
    revaluation: Decimal | None,
) -> None:
    """1000 fund + 400 quota + 600 survivor supplement = 2000; five years."""
    rules = load_tfr_settlement_rules(2026)
    assert rules is not None
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 10), None, None)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(employment_period=period),
            withholding_agent=True,
        ),
    )
    destinations: list[bool] = []

    def destination(_ctx: RunContext, pension: bool) -> None:
        """Record the default: this run stays with the employer."""
        destinations.append(pension)

    monkeypatch.setattr(services, "_destination_gap", destination)
    monkeypatch.setattr(
        services, "_fund", lambda *_: _Fund(Decimal(1000), _ZERO, _ZERO)
    )
    monkeypatch.setattr(services, "_quotas_before", lambda *_: _ZERO)
    monkeypatch.setattr(services, "_revaluation", lambda *_: revaluation)
    monkeypatch.setattr(
        services, "_rules_of", lambda *_: None if months == "not_computed" else rules
    )
    monkeypatch.setattr(services, "advances_before", lambda *_: ())
    received: list[tuple[object, ...]] = []

    def death(
        _ctx: RunContext, actual_event: TerminationTFREvent, service: int | None
    ) -> tuple[Decimal, bool, int]:
        """Capture the requested survivor supplement and its service months.

        Returns:
            The conventional supplement for the test case.
        """
        received.append((actual_event, service))
        return supplement, False, 5

    monkeypatch.setattr(services, "death_supplement", death)
    event = TerminationTFREvent(date(2026, 3, 10), separate_tax_rate=Decimal("0.23"))
    assert tfr_settlement(ctx, event, Decimal(400)) == TfrSettlement(
        payout=payout,
        payout_gap=None,
        revaluation_pending=revaluation is None,
        tax=Decimal(322) if not supplement else Decimal(460),
        tax_gap=None,
        caller_rate=Decimal("0.23"),
        untaxed=False,
        inputs={
            "fund": Decimal(1000),
            "fund_year": "2025",
            "quotas_before_run": _ZERO,
            "run_quota": Decimal(400),
            "revaluation": "not_computed" if revaluation is None else revaluation,
            "started_on": "2026-01-01",
            "ended_on": "2026-03-10",
            "months_of_service": months,
            "years_of_service": years,
            "revaluations_taxed": _ZERO,
            "taxable": payout,
            "tax": Decimal(322) if not supplement else Decimal(460),
        },
    )
    assert destinations == [False]
    assert received == [(event, None if months == "not_computed" else 2)]
