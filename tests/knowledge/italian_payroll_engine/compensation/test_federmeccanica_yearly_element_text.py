"""Yearly element of the monthly pay of Metalmeccanica Federmeccanica.

Definitive text of 22 November 2025, Section four, Title IV, art. 3,
transitional rule (p. 132): the workers in force on 31 December 2008 under
the Disciplina Speciale, Parte Prima (the operai) have with the pay of
December "un'erogazione annua ragguagliata a 11 ore e 10 minuti", and at the
end of the employment "il pagamento ... in proporzione dei dodicesimi
maturati".

An operaio C3 hired in 2000 has the minimo of 2,211.43 and five scatti of
29.64: 2,359.63 a month, 13.6395 an hour, by 173.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    paid,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_OLD = date(2000, 1, 1)
_NONE: frozenset[str] = frozenset()


def _element(month: int, **facts: object) -> Decimal:
    result = run(month, **facts)  # type: ignore[arg-type]
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("holiday_bonus")),
        Decimal(0),
    )


def test_december_pays_the_yearly_element() -> None:
    """2,359.63 / 173 x 670 / 60 = 152.31, in December alone."""
    assert _element(12, hired=_OLD, roles=_NONE) == Decimal("152.31")
    assert _element(11, hired=_OLD, roles=_NONE) == Decimal(0)
    assert _element(12, hired=_OLD, roles=_NONE, thirteenth=True) == Decimal(0)


def test_the_last_day_of_2008_is_in_and_the_next_out() -> None:
    """In force on 31 December 2008, not hired on 1 January 2009."""
    assert _element(12, hired=date(2008, 12, 31), roles=_NONE) == Decimal("152.31")
    assert _element(12, hired=date(2009, 1, 1), roles=_NONE) == Decimal(0)


def test_the_end_of_the_employment_pays_the_twelfths() -> None:
    """The end on 16 September counts nine months, on the 15th eight.

    152.3079 x 9 / 12 = 114.23; x 8 / 12 = 101.54.
    """
    end = {"ended_by": TerminationCause.RESIGNATION, "hired": _OLD, "roles": _NONE}
    assert _element(9, ended=date(2026, 9, 16), **end) == Decimal("114.23")
    assert _element(9, ended=date(2026, 9, 15), **end) == Decimal("101.54")


def test_the_end_of_the_year_pays_it_once() -> None:
    """An employment ended on 31 December has the 152.31 once."""
    assert _element(
        12,
        hired=_OLD,
        roles=_NONE,
        ended=date(2026, 12, 31),
        ended_by=TerminationCause.RESIGNATION,
    ) == Decimal("152.31")


def _asked_for_the_element(result: PeriodResult) -> bool:
    return any(
        i.code == "roles_unknown" and "ELEMENTO_ANNUO_MENSILIZZAZIONE" in i.message
        for i in result.issues
    )


def test_who_was_an_operaio_in_2008_states_the_role() -> None:
    """An impiegato of 2000 has it with the role; without the roles it is asked."""
    role = frozenset({"disciplina_speciale_parte_prima_2008"})
    assert _element(12, hired=_OLD, category=IMPIEGATO, roles=role) == Decimal("152.31")
    assert _element(12, hired=_OLD, category=IMPIEGATO, roles=_NONE) == Decimal(0)

    unknown = run(12, hired=_OLD, category=IMPIEGATO)
    assert _asked_for_the_element(unknown)
    young = run(12, hired=date(2020, 1, 1), category=IMPIEGATO)
    assert not _asked_for_the_element(young)


def test_the_roles_are_asked_only_when_the_element_is_paid() -> None:
    """An impiegato of 2000: asked in December and at the end, not in between."""
    office = {"hired": _OLD, "category": IMPIEGATO}
    end = {"ended": date(2026, 9, 16), "ended_by": TerminationCause.RESIGNATION}
    assert not _asked_for_the_element(run(9, hired=_OLD, category=IMPIEGATO))
    assert _asked_for_the_element(run(9, **office, **end))  # type: ignore[arg-type]
    extra = run(12, hired=_OLD, category=IMPIEGATO, thirteenth=True)
    assert not _asked_for_the_element(extra)


def test_the_yearly_element_is_in_the_tfr() -> None:
    """The TFR of December grows by 152.31 / 13.5 less 0.50% of it: 10.52."""
    old = run(12, hired=date(2008, 12, 31), roles=_NONE)
    new = run(12, hired=date(2009, 1, 1), roles=_NONE)
    assert old.period_gross - new.period_gross == Decimal("152.31")
    item = "tfr_2026-12-regular"
    assert paid(old, item) - paid(new, item) == Decimal("10.52")
