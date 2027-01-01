"""Months of service and average rate of the TFR settlement.

Art. 2120 c. 1 c.c.: "computandosi come mese intero le frazioni di mese
uguali o superiori a 15 giorni".  Art. 19 c. 1 TUIR: the rate is the
average IRPEF rate of the TFR over the years of service times 12.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def test_a_death_before_five_years_states_the_deemed_service() -> None:
    """Tessile SMI art. 79, one month served: 59 more at 1,853.17 x 13 / 12 / 13.5."""
    ended = date(2026, 1, 31)
    result = commercio_run(
        TerminationTFREvent(ended, eligible_death_survivor=True),
        month=1,
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), ended, TerminationCause.DEATH
        ),
    )

    (due,) = (d for d in result.decisions if d.reason_code == "tfr_due")
    assert due.inputs["eligible_death_survivor"] == "true"
    assert due.inputs["conventional_tfr"] == Decimal("8773.96")
