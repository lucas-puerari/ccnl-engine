"""2014 signed CCNL art. 81 PDF p. 68 and 2024 arts. 91, 99 pp. 5-6.

DECLARED reading: art. 81 refers to Civil Code art. 2122 but does not print
a death-specific formula. The run gives heirs the applicable dismissal-band
indemnity and includes the thirteenth; without an inferred contractual death
amount, this run would pay EUR 0 notice. At two years' service a first step
matures: wood D pays
(1,639.71 + 14.296) x 13/12 = EUR 1,791.84 for one notice month;
stone 5 pays (1,718.71 + 12.75) x 13/12 = EUR 1,875.75.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("subsector", "level", "amount"),
    [("legno", "D", "1791.84"), ("lapidei", "5", "1875.75")],
)
def test_heirs_receive_notice_indemnity(
    subsector: str, level: str, amount: str
) -> None:
    """Declared dismissal-band reading: these two levels have one month."""
    worker = Leaver(
        _ID, level, date(2024, 1, 1), WorkerCategory.OPERAIO, subsector=subsector
    )
    result = terminate(worker, date(2026, 1, 10), TerminationCause.DEATH)
    assert decision(result, "notice_indemnity_due").amount == Decimal(amount)


@pytest.mark.parametrize(
    ("subsector", "level", "quota", "net"),
    [("legno", "D", "42.41", "30.59"), ("lapidei", "5", "44.40", "32.02")],
)
def test_heirs_death_run_accrues_tfr_as_well_as_notice(
    subsector: str, level: str, quota: str, net: str
) -> None:
    """Art. 81 p. 68 names notice and TFR; this is January's TFR only."""
    worker = Leaver(
        _ID, level, date(2024, 1, 1), WorkerCategory.OPERAIO, subsector=subsector
    )
    result = terminate(worker, date(2026, 1, 10), TerminationCause.DEATH)
    tfr = next(item for item in result.decisions if item.capability == "tfr")
    assert tfr.inputs["quota"] == Decimal(quota)
    assert [
        item.amount for item in result.pay_items if item.item_id.startswith("tfr_2026")
    ] == [Decimal(net)]
    assert decision(result, "notice_indemnity_due").amount is not None
