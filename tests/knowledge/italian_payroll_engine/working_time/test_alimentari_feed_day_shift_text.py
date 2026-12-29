"""Alimentari art. 31, third nota a verbale, PDF p. 92: feed day shifts.

"Per gli addetti all'industria degli alimenti zootecnici, nelle lavorazioni
eseguite su tre turni continui e avvicendati, il lavoro compreso nei due
turni diurni sarà compensato con una maggiorazione del 5%."  The premium
belongs to the feed industry alone: the carni workers have none.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.subsector.rules import with_subsector


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("subsector", "rates"),
    [("alimenti_zootecnici", [Decimal("0.05")]), ("carni", [])],
    ids=["feed", "carni"],
)
def test_the_two_day_shifts_take_5_percent(
    subsector: str, rates: list[Decimal]
) -> None:
    """5% on the day shifts of the three-shift cycle, feed industry only."""
    ccnl, unknown = with_subsector(
        load_ccnl("alimentari-federalimentare"), subsector, WorkerCategory.OPERAIO
    )
    assert not unknown
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None

    assert [
        band.rate.periods[-1].value
        for band in ccnl.work_rules.time_supplements.supplement_bands
        if band.work.value == "day_shift"
    ] == rates
