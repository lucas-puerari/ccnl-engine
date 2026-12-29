"""Monthless una tantum is requested only by a caller role in the current run."""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.models import (
    UnaTantum,
    UnaTantumInstallment,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run


def test_monthless_installment_requires_a_caller_role() -> None:
    """EUR 30 without a contractual month cannot be paid without a request role."""
    with pytest.raises(ValidationError):
        UnaTantumInstallment(paid_in=None, amounts={"L": Decimal(30)})


def test_repeated_monthless_role_cannot_double_pay() -> None:
    """The same role cannot authorize two payments of EUR 111.70."""
    una = next(
        item
        for item in load_ccnl("istruzione-ricerca-aran").parameters.una_tantum
        if item.code == "SCHOOL_2023_24_TEACHER"
    )
    payload = una.model_dump()
    payload["installments"] = [una.installments[0].model_dump()] * 2
    with pytest.raises(ValidationError):
        UnaTantum.model_validate(payload)


def test_dated_installment_cannot_precede_covered_period() -> None:
    """The dated EUR 111.70 payment cannot precede the covered service."""
    una = next(
        item
        for item in load_ccnl("istruzione-ricerca-aran").parameters.una_tantum
        if item.code == "SCHOOL_2023_24_TEACHER"
    )
    payload = una.model_dump()
    payload["installments"][0]["paid_in"] = date(2023, 8, 1)
    with pytest.raises(ValidationError):
        UnaTantum.model_validate(payload)


def test_dated_installment_still_requires_first_day() -> None:
    """A dated EUR 30 installment cannot be attributed to an arbitrary day."""
    with pytest.raises(ValidationError):
        UnaTantumInstallment(paid_in=date(2026, 3, 5), amounts={"L": Decimal(30)})


def test_past_service_role_selects_exactly_one_amount() -> None:
    """EUR 111.70 is the teacher rate even if the current level is other staff."""
    role = frozenset({"school_2023_24_teacher_eligible"})
    requested = march_run(
        "istruzione-ricerca-aran",
        "ASSISTENTE",
        WorkerCategory.IMPIEGATO,
        roles=role,
    )
    not_requested = march_run(
        "istruzione-ricerca-aran",
        "ASSISTENTE",
        WorkerCategory.IMPIEGATO,
        roles=frozenset(),
    )
    assert [i.amount for i in requested.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("111.70")
    ]
    assert not [i for i in not_requested.pay_items if i.item_id.endswith("_evt0")]
