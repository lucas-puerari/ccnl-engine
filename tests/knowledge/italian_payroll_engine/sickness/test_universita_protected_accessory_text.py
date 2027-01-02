"""University CCNL 2008 Art. 35(14) p. 29 and Art. 83 p. 60.

Collaboratore March 2026: EUR 1,949.99 tabellare plus EUR 182.26
accessory Ateneo (2025-2027 Table B2 p. 27; 2022-2024 Table B3
p. 55). Six ordinary sick days deduct 426.45 and restore 195.00
for three waiting days plus 194.99 for three integration days = 2,095.79;
certified therapy retains full pay. Art. 39(2) restores whole pay for
recognized service cause, read with the accessory clause of Art. 35(15).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-aran")


def _net(episode: SicknessEpisode) -> Decimal:
    result = commercio_run(
        episode,
        ccnl_id="universita-aran",
        level_code="COLLABORATORE",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(min(date(2026, 1, 1), episode.started_on)),
    )
    returned = sum(
        (i.amount for i in result.pay_items if i.kind == "sickness_item"), Decimal(0)
    )
    deducted = sum(
        (i.amount for i in result.pay_items if i.kind == "absence_deduction"),
        Decimal(0),
    )
    return Decimal("2132.25") - deducted + returned


def test_ordinary_and_certified_therapy_days() -> None:
    """Art. 35(14): ordinary days lose EUR 36.46; therapy retains full pay."""
    start, end = date(2026, 3, 2), date(2026, 3, 7)
    ordinary = SicknessEpisode("ordinary", start, end)
    therapy = SicknessEpisode("certified", start, end, excluded_comporto_days=(start,))
    assert _net(ordinary) == Decimal("2095.79")
    assert _net(therapy) == Decimal("2101.87")  # five ordinary days: 30.38
    all_therapy = SicknessEpisode(
        "therapy",
        start,
        end,
        excluded_comporto_days=tuple(date(2026, 3, d) for d in range(2, 8)),
    )
    assert _net(all_therapy) == Decimal("2132.25")


def test_assigned_ep_ordinary_illness_restores_fixed_pay_after_ten_days() -> None:
    """2008 art. 35(15) p. 29; 2000 art. 34(8)(a) pp. 51-52.

    "intera retribuzione fissa mensile, comprese le indennità pensionabili",
    less the pay "legato alla effettiva prestazione".  Declared reading: the
    EP position pay, monthly and fixed by the assignment (2024 art. 88(6)
    p. 107), stays like the Ateneo.  €2,502.56 tabellare + €298.10 Ateneo
    + €238.38 position = €3,039.04; the first ten of thirty days lose a
    third of the two allowances, 536.48 / 3 = 178.83: sick pay 2,860.21.
    The TFR reduction is 3,039.04 x .80 x .025 = 60.78.
    """
    result = commercio_run(
        SicknessEpisode("ordinary", date(2026, 3, 1), date(2026, 3, 30)),
        ccnl_id="universita-aran",
        level_code="ELEVATA_PROFESSIONALITA",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"ep_assignment"}),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    sick = sum(
        (i.amount for i in result.pay_items if i.kind == "sickness_item"), Decimal(0)
    )
    deducted = sum(
        (i.amount for i in result.pay_items if i.kind == "absence_deduction"),
        Decimal(0),
    )
    assert result.period_gross - deducted == Decimal("2799.43")
    assert sick == Decimal("2860.21")


def test_service_cause_restores_whole_pay_from_day_one() -> None:
    """2008 art. 39(2) p. 30 and art. 35(15) p. 29: €2,132.25 whole."""
    first, last = date(2026, 3, 2), date(2026, 3, 7)
    service = SicknessEpisode("recognized", first, last, service_cause=True)
    assert _net(service) == Decimal("2132.25")
    certified = SicknessEpisode(
        "service-and-therapy",
        first,
        last,
        service_cause=True,
        excluded_comporto_days=tuple(date(2026, 3, d) for d in range(2, 8)),
    )
    assert _net(certified) == Decimal("2132.25")


def test_service_cause_keeps_pay_in_the_fifty_percent_band() -> None:
    """Art. 39(2) p. 30: €1,949.99 + €182.26 = €2,132.25, not half."""
    first, last = date(2025, 3, 1), date(2026, 3, 31)
    assert _net(SicknessEpisode("service", first, last, service_cause=True)) == Decimal(
        "2132.25"
    )
    assert _net(
        SicknessEpisode("ordinary", first, last, service_cause=False)
    ) == Decimal("1066.13")
