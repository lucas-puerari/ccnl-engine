"""Competence order against the opening accrual state."""

from __future__ import annotations

from dataclasses import replace

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.year.payment.sequence.validators import (
    validate_competence_order,
)
from italian_payroll_engine.year.payment.services import prepare_year
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)


def test_pending_january_cannot_close_after_already_settled_february() -> None:
    """The last settled month constrains even the first pending payment."""
    january, february = prepare_year(
        year(commercio_l4()), bundled_repository()
    ).payments[:2]
    opening = fresh_tax_year(2026)
    opening = replace(
        opening,
        cash=replace(opening.cash, payments=(february.payment,)),
        accrual=replace(opening.accrual, competence_runs=(february.payment.run_id,)),
    )

    with pytest.raises(
        InvalidInputError, match=r"month \(2026, 1\) after month \(2026, 2\)"
    ) as exc:
        validate_competence_order((january,), opening, "TaxYearPlan.competence_years")

    assert exc.value.field == "TaxYearPlan.competence_years"
    assert exc.value.feature == "accrual_state"
