"""A run the closing state cannot take is an engine fault."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.closing import services
from italian_payroll_engine.errors import DataIntegrityError, InvalidInputError
from italian_payroll_engine.period.result import services as period_result
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState


def test_a_run_closed_twice_is_a_data_integrity_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The outcome of March, taken again by the state March left."""
    seen: list[services.RunOutcome] = []

    def recording(opening: PeriodState, outcome: services.RunOutcome) -> PeriodState:
        seen.append(outcome)
        return services.closing_state(opening, outcome)

    monkeypatch.setattr(period_result, "closing_state", recording)
    closed = commercio_run().closing_state

    with pytest.raises(DataIntegrityError, match="Closing state rejected: ") as caught:
        services.closing_state(closed, seen[0])

    assert isinstance(caught.value.__cause__, InvalidInputError)
