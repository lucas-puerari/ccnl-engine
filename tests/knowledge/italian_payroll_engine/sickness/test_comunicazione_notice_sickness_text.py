"""Area comunicazione arts. 62 and 69: an illness of the notice is paid whole.

Signed text of 27 February 2018, PDF pages.

- Art. 62 b) 4 (p. 52), operai: "In caso di malattia del lavoratore durante il
  periodo di preavviso, il datore di lavoro [...] corrisponderà la normale
  retribuzione per le ore lavorative mancanti al compimento di quanto è dovuto, per
  i giorni stessi, dall'INPS": no day without pay in a short illness, no limit of 180.
- Art. 69 (p. 56), impiegati: "uguali diritti [...] in periodo di preavviso e sino
  alla scadenza del periodo stesso".

Level 4 in March 2026: 1,808.56, a day 69.56; three days are 208.68.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan, issues
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_END = date(2026, 3, 31)
_BASE = InpsSicknessBase(Decimal("1808.56"), Decimal(0))
_SHORT = (date(2026, 3, 9), date(2026, 3, 11))
_LONG = (date(2025, 8, 1), _END)


def _missing(
    days: tuple[date, date], category: WorkerCategory, notice: bool | None
) -> tuple[Decimal, bool]:
    """Return the pay the illness leaves out and whether the run asks the fact.

    Returns:
        The deduction less what INPS and the firm pay, and the question.
    """
    result = artisan(
        SicknessEpisode("s", *days, inps_base=_BASE, during_notice=notice),
        category=category,
        employment_period=EmploymentPeriod(
            date(2025, 1, 1), _END, TerminationCause.RESIGNATION
        ),
    )
    lost = paid(result, "_abs") - sum(
        paid(result, f"_evt0_{part}") for part in ("crnz", "inps", "intg")
    )
    return lost, "sickness_during_notice_unstated" in issues(result)


@pytest.mark.parametrize(
    ("days", "category", "notice", "lost", "asked"),
    [
        pytest.param(_SHORT, _O, True, "0", False, id="operaio-three-days"),
        pytest.param(_SHORT, _O, False, "208.68", False, id="operaio-no-notice"),
        pytest.param(_SHORT, _O, None, "208.68", True, id="operaio-not-stated"),
        pytest.param(_SHORT, _I, True, "0", False, id="impiegato-three-days"),
        pytest.param(_LONG, _O, True, "0", False, id="operaio-past-180-days"),
        pytest.param(_LONG, _I, True, "0", False, id="impiegato-past-six-months"),
        pytest.param(_LONG, _I, False, "1808.56", False, id="impiegato-no-notice"),
    ],
)
def test_the_pay_an_illness_leaves_out(
    days: tuple[date, date],
    category: WorkerCategory,
    notice: bool | None,
    lost: str,
    *,
    asked: bool,
) -> None:
    """Nothing in the notice; else the first days and those past the limit."""
    assert _missing(days, category, notice) == (Decimal(lost), asked)
