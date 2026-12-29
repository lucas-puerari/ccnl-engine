"""The CCNL as it applies to a worker paid by the service percentage."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.service_percentage.rules import (
    with_role_pay,
    with_service_percentage,
)

_FIPE = load_ccnl("pubblici-esercizi-fipe-angem")
_JUNE = date(2026, 6, 1)
_WAITER = frozenset({"percentualista"})
_NIGHT = frozenset({"percentualista_locale_notturno"})


@pytest.mark.parametrize("roles", [None, frozenset(), frozenset({"extra"})])
def test_any_other_worker_keeps_the_contract(roles: frozenset[str] | None) -> None:
    """The very same object."""
    assert with_service_percentage(_FIPE, roles, "4") is _FIPE


def test_a_contract_without_work_rules_is_unchanged() -> None:
    """Nothing to pay in part."""
    bare = _FIPE.model_copy(update={"work_rules": None})

    assert with_service_percentage(bare, _WAITER, "4") is bare


def test_a_contract_without_time_supplements_keeps_none() -> None:
    """The extra months change all the same."""
    assert _FIPE.work_rules is not None
    work = _FIPE.work_rules.model_copy(update={"time_supplements": None})
    paid = with_service_percentage(
        _FIPE.model_copy(update={"work_rules": work}), _WAITER, "4"
    )

    assert paid.work_rules is not None
    assert paid.work_rules.time_supplements is None
    assert paid.parameters.additional_months.value_at(_JUNE) == Decimal("13.70")


def test_the_fourteenth_is_a_share_with_its_own_source() -> None:
    """13 + 0.70 monthly payments, cited to art. 178."""
    spec = _FIPE.parameters.service_percentage
    paid = with_service_percentage(_FIPE, _WAITER, "4").parameters.additional_months

    assert spec is not None
    assert [p.valid_from for p in paid.periods] == [
        p.valid_from for p in _FIPE.parameters.additional_months.periods
    ]
    assert {p.value for p in paid.periods} == {Decimal("13.70")}
    assert paid.periods[0].provenance == spec.fourteenth_provenance


@pytest.mark.parametrize(
    ("roles", "night"), [(_WAITER, "0.25"), (_NIGHT, "0")], ids=["day", "night-venue"]
)
def test_the_hours_are_paid_by_the_percentage(
    roles: frozenset[str], night: str
) -> None:
    """Overtime and holidays pay the premium alone; the night by the venue."""
    paid = with_service_percentage(_FIPE, roles, "4")
    assert paid.work_rules is not None
    assert _FIPE.work_rules is not None
    times = paid.work_rules.time_supplements
    before = _FIPE.work_rules.time_supplements
    assert times is not None
    assert before is not None

    assert times.overtime_bands
    assert not any(b.hour_paid for b in times.overtime_bands)
    assert [b.rate for b in times.overtime_bands] == [
        b.rate for b in before.overtime_bands
    ]
    bands = {b.work.value: b for b in times.supplement_bands}
    assert bands["holiday"].paid_apart is False
    assert bands["holiday"].rate.value_at(_JUNE) == Decimal("0.20")
    assert bands["night"].rate.value_at(_JUNE) == Decimal(night)
    kept = {"holiday", "night"}
    assert [b for b in times.supplement_bands if b.work.value not in kept] == [
        b for b in before.supplement_bands if b.work.value not in kept
    ]


def test_the_pay_of_a_role_is_one_of_the_two() -> None:
    """The extra: twelve payments; the waiter: 13.70; the others: 14."""
    months = {
        role: with_role_pay(
            _FIPE, frozenset({role}), "4"
        ).parameters.additional_months.value_at(_JUNE)
        for role in ("extra", "percentualista", "other")
    }

    assert months == {
        "extra": Decimal(12),
        "percentualista": Decimal("13.70"),
        "other": Decimal(14),
    }


def test_the_extra_months_keep_the_scatti() -> None:
    """The exclusion of art. 184 c. 1 is not of this staff."""
    paid = with_service_percentage(_FIPE, _WAITER, "4").parameters

    kept = _FIPE.parameters.seniority_increments
    assert kept.excluded_from_extra_months
    assert paid.seniority_increments == kept.model_copy(
        update={"excluded_from_extra_months": ()}
    )
