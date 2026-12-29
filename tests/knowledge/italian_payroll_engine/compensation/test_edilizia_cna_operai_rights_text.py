"""Building crafts, operai: ferie, gratifica, riposi, holidays, week and TFR.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.
March 2026, level 3: 1,426.72 + 517.85 = 1,944.57 / 173 = 11.240289 an hour (arts.
14 and 25, pp. 36 and 53); with the 10.33 of the EDR 1,954.90, 11.30 an hour.

- Art. 7 (pp. 31-32): 88 hours of permits, paid with 4.95% of the hours worked:
  96.26 on 173 hours; nothing more is due for those not taken;
- arts. 18, 19 and 21 (pp. 40-43): four weeks of ferie and 173 hours of gratifica
  are the 18.5% (8.5% and 10%) at the Cassa Edile, 359.75, net 14.2% 276.13;
- art. 20 (pp. 41-42): eight hours for a holiday, 90.40, in both percentages:
  1,944.57 x 181 / 173 x 4.95% = 100.71 and 18.5% 376.38; ten hours on the
  week of 48 hours of the discontinui (art. 8, p. 33), eight for 4 November;
- art. 6 (p. 30): 40 hours a week, 173 a month; art. 13 (p. 36): a recovered hour is
  an ordinary one, 11.30 and the 23.45% of 11.24, 13.94;
- art. 38 (pp. 63-64), a closed list: 2,410.91 / 13.5 = 178.59, less the 0.50% of
  L. 297/1982 on the INPS base of 2,415, 12.08.  Ten hours of overtime add nothing;
  of the 10% of a caposquadra only its percentages enter; the 15% of a rail site
  and a gallery (art. 23 B) are in the list, the rain (art. 23 A) is not.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HardshipWorkEvent,
    OvertimeEvent,
    SicknessEpisode,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_THIRD = "edilizia-artigianato-cna 3 operaio"
_DAY = date(2026, 3, 10)
_GALLERY = "galleria_manutenzione"


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("holidays", "riposi", "gross", "net"),
    [(None, "96.26", "359.75", "276.13"), (1, "100.71", "376.38", "288.90")],
    ids=["hours", "holiday"],
)
def test_the_percentages_of_the_month(
    holidays: int | None, riposi: str, gross: str, net: str
) -> None:
    """4.95% paid, 18.5% due and 14.2% at the Cassa Edile."""
    paid = _items(building_payslip(_THIRD, hours=173, holidays=holidays))
    assert paid["riposi_annui"] == Decimal(riposi)
    assert paid["cassa_edile"] == Decimal(gross)
    assert paid["cassa_edile_accrual"] == Decimal(net)


def test_no_run_pays_the_gratifica() -> None:
    """The Cassa Edile pays it: the firm owes no thirteenth month."""
    with pytest.raises(InvalidInputError, match="grants no thirteenth"):
        building_payslip(_THIRD, 12, run=PayrollRun.thirteenth(2026, 12), hours=173)


def test_the_end_pays_no_leave() -> None:
    """Hours worked and percentages alone: neither ferie nor permits."""
    ended = building_payslip(_THIRD, hours=80, ended=date(2026, 3, 13))
    assert ended.period_gross == Decimal("1114.87")
    assert not [i for i in ended.pay_items if i.item_id.startswith("leave_")]


@pytest.mark.parametrize(
    ("week", "worked"), [(40, 8), (48, 10)], ids=["eight_hours", "ten_of_48"]
)
def test_the_hours_of_a_holiday(week: int, worked: int) -> None:
    """A holiday is worth as many hours of ordinary work."""
    paid, plain = (
        building_payslip(
            _THIRD, hours=hours, holidays=days, weekly=week, full_week=week
        )
        for hours, days in ((160, 1), (160 + worked, None))
    )
    assert paid.period_gross == plain.period_gross


def test_the_fourth_of_november_is_eight_hours_for_all() -> None:
    """Art. 20 (p. 42): 65.98 + 23.95 on a week of 48 hours too."""
    paid = _items(building_payslip(_THIRD, 11, hours=198, weekly=48, full_week=48))
    assert paid["former_holiday"] == Decimal("89.93")


def test_a_recovered_hour_is_an_ordinary_one() -> None:
    """Five hours within a stop of the site, 5 x 13.94, no premium."""
    stopped = building_payslip(_THIRD, hours=168)
    recovered = building_payslip(_THIRD, hours=173)
    assert recovered.period_gross - stopped.period_gross == Decimal("69.69")
    assert _items(recovered)["base_salary"] == Decimal("1426.72")


@pytest.mark.parametrize(
    ("role", "event", "quota"),
    [
        ("", None, "165.71"),
        ("", OvertimeEvent(event_date=_DAY, hours=Decimal(10)), "164.95"),
        (" caposquadra", None, "167.89"),
        (" armamento_ferroviario", None, "185.86"),
        ("", HardshipWorkEvent(_DAY, Decimal(8), ("pioggia_neve",)), "165.69"),
        (
            "",
            HardshipWorkEvent(
                _DAY, Decimal(8), (_GALLERY,), local_rates={_GALLERY: Decimal("0.18")}
            ),
            "166.83",
        ),
    ],
    ids=["month", "overtime", "caposquadra", "rail_site", "rain", "gallery"],
)
def test_the_tfr_of_the_list_of_art_38(
    role: str, event: WorkEvent | None, quota: str
) -> None:
    """The elements of the list over 13.5, less the 0.50% (the APE in its base).

    The EDR of 10.33 is not on the list: 0.77 a month less.
    """
    result = building_payslip(
        _THIRD + role,
        hours=173,
        province="IT-RM",
        events=() if event is None else (event,),
    )
    assert tfr_quota(result) == Decimal(quota)


@pytest.mark.parametrize(
    ("hired", "accrued"),
    [(date(2025, 1, 1), "116.45"), (date(2020, 1, 1), "365.98")],
    ids=["nine_months", "twelve_months"],
)
def test_the_months_the_place_is_kept(hired: date, accrued: str) -> None:
    """Art. 27 (p. 55): ill since 10 June 2025, the 274th day is 10 March.

    The 18.5% runs with the place: seven days of 16.6356, or the 22 of the month
    for whom has more than three years and a half of service.
    """
    illness = SicknessEpisode(
        episode_id="long",
        started_on=date(2025, 6, 10),
        ended_on=date(2026, 3, 31),
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )
    paid = building_payslip(_THIRD, hours=0, hired=hired, events=(illness,))
    accrual = [i.amount for i in paid.pay_items if i.item_id.endswith("_sickness0")]
    assert accrual == [Decimal(accrued)]
