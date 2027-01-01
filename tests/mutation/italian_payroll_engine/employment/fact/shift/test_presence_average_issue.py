"""The GPG presence average the thirteenth of the ASSIV guards holds.

Vigilanza privata ASSIV pays a GPG allowance by the days present on the
night and risk allowances; its thirteenth holds their annual monthly
average.  The average is asked on the thirteenth, and on any run that pays
ratei of it, unless the worker is administrative staff (who hold none).
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.shift.rules import presence_average_issue
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ASSIV = "vigilanza-privata-assiv"
_THIRTEENTH = ExtraMonthKind.THIRTEENTH


def _ctx(
    kind: RunKind = RunKind.THIRTEENTH,
    *,
    roles: frozenset[str] = frozenset(),
    average: Decimal | None = None,
    ratei: tuple[tuple[ExtraMonthKind, int], ...] = (),
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=kind,
            contract=SimpleNamespace(ccnl=load_ccnl(_ASSIV)),
            settlements=tuple(
                SimpleNamespace(kind=which, accrued=Decimal(months))
                for which, months in ratei
            ),
            request=SimpleNamespace(
                thirteenth_presence_average=average, held_roles=roles
            ),
        ),
    )


def test_a_thirteenth_without_the_average_is_asked() -> None:
    """The run pays the thirteenth and no average is stated: a blocking fact."""
    issue = presence_average_issue(_ctx())

    assert issue is not None
    assert issue.code == "thirteenth_presence_average_unknown"
    assert issue.capability == "base_salary"
    assert issue.fact == "thirteenth_presence_average"
    assert issue.status is CalculationStatus.INCOMPLETE


def test_a_regular_run_paying_ratei_of_the_thirteenth_is_asked() -> None:
    """Three months of thirteenth ratei accrued on a regular run: asked too."""
    issue = presence_average_issue(_ctx(RunKind.REGULAR, ratei=((_THIRTEENTH, 3),)))

    assert issue is not None
    assert issue.fact == "thirteenth_presence_average"


def test_a_worker_with_a_gpg_role_is_asked() -> None:
    """A GPG role of the allowances and no administrative role: asked."""
    assert presence_average_issue(_ctx(roles=frozenset({"coordinamento"}))) is not None


@pytest.mark.parametrize(
    "roles",
    [frozenset({"amministrativo"}), frozenset({"presenza_amministrativa"})],
    ids=["amministrativo", "presenza-amministrativa"],
)
def test_administrative_staff_hold_no_average(roles: frozenset[str]) -> None:
    """Administrative roles hold no presence allowance: nothing is asked."""
    assert presence_average_issue(_ctx(roles=roles)) is None


@pytest.mark.parametrize(
    ("kind", "ratei", "average"),
    [
        (RunKind.THIRTEENTH, (), Decimal(0)),
        (RunKind.REGULAR, (), None),
        (RunKind.REGULAR, ((_THIRTEENTH, 0),), None),
    ],
    ids=["stated", "regular-month", "no-accrual"],
)
def test_nothing_is_asked(
    kind: RunKind,
    ratei: tuple[tuple[ExtraMonthKind, int], ...],
    average: Decimal | None,
) -> None:
    """A stated average, a regular month, or ratei with nothing accrued."""
    assert presence_average_issue(_ctx(kind, ratei=ratei, average=average)) is None


@pytest.mark.parametrize(
    "role",
    ["gpg_scorta", "coordinamento", "rischio_strada"],
    ids=["gpg-prefix", "coordinamento", "rischio-strada"],
)
def test_a_gpg_role_is_named_as_such(role: str) -> None:
    """A ``gpg_`` role or one of the night and risk allowances is technical."""
    issue = presence_average_issue(_ctx(roles=frozenset({role})))

    assert issue is not None
    assert issue.message.startswith("the GPG technical-operative role: ")


@pytest.mark.parametrize(
    "roles",
    [frozenset[str](), frozenset({"quadro"})],
    ids=["none", "unrelated"],
)
def test_an_unknown_qualification_is_said(roles: frozenset[str]) -> None:
    """Neither a GPG nor an administrative role: the message says so."""
    issue = presence_average_issue(_ctx(roles=roles))

    assert issue is not None
    assert issue.message.startswith(
        "the worker's GPG technical-operative or administrative role is not stated: "
    )
