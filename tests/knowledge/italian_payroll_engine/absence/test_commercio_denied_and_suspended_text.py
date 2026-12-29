"""Commercio arts. 157, 191 and 195, PDF pp. 185 and 208-212.

Level 4 hired in 2020, 1,823.00 a month, 1,823.00 / 26 = 70.1154 a day.

- Art. 191: "Le indennità a carico del datore di lavoro non sono dovute se
  l'INPS non corrisponde per qualsiasi motivo l'indennità di cui alla lettera
  a) del presente articolo".  Ill from Monday 2 to Friday 13 March 2026, denied:
  the three waiting days stay due, 3 x 70.1154 = 210.35, and the eight days
  after them have no top-up (8 x 25% x 70.1154 = 140.23 for a recognised one).
- Art. 195, the holiday, is another article: ill from Friday 3 to Wednesday 8
  April, denied, the two working days of the first three are 140.23, Easter
  Monday is a whole day, 70.12, and the Tuesday and the Wednesday nothing.
- "Se l'indennità stessa è corrisposta dall'INPS in misura ridotta, il datore
  di lavoro non è tenuto ad integrare la parte di indennità non corrisposta":
  in hospital from 2 to 13 March without dependants INPS pays two fifths of
  50%, 20%, up to the 12th.  The 30% it leaves out is not made up: seven days
  of 21.0346 are 147.24.  The top-up is the one of an illness at home: 75% of
  eight days, 420.69, less the INPS 280.46 / (1 - 0.0975667) = 310.78, 109.91.
- Art. 157: "Nulla è dovuto ad alcun titolo [...] nel caso che la festività
  ricorra in un periodo di sospensione [...] in conseguenza di provvedimenti
  disciplinari", nor in an unjustified absence or another cause imputable to
  the worker.  Sunday 1 November 2026 is Ognissanti and the day of the 4
  November: two quotas of 1,858.00 / 26 = 71.46, 142.92, or nothing.
- Art. 193: "L'indennità a carico del datore di lavoro non è dovuta se
  l'INAIL non corrisponde per qualsiasi motivo l'indennità prevista dalla
  legge".  Hurt on Monday 2 March 2026 and away to Friday 13, denied and not an
  illness: the 2 March is a whole day, the ten days from Tuesday 3 (Mondays to
  Saturdays) are 701.15 less, 1,121.85.  An illness for INPS is a
  SicknessEpisode of the same days: the 210.35 and 109.91 above.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _paid(episode: SicknessEpisode) -> dict[str, Decimal]:
    """Return the amounts of the sickness by the suffix of their item.

    Returns:
        ``crnz`` the waiting days, ``intg`` the top-up, ``inps`` the indemnity.
    """
    result = commercio_run(
        episode, month=episode.started_on.month, category=WorkerCategory.IMPIEGATO
    )
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id and not i.item_id.endswith("_abs")
    }


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("first", "last", "paid"),
    [
        (date(2026, 3, 2), date(2026, 3, 13), {"crnz": "210.35"}),
        (date(2026, 4, 3), date(2026, 4, 8), {"crnz": "140.23", "intg": "70.12"}),
    ],
    ids=["march", "easter-monday"],
)
def test_the_illness_inps_denies(first: date, last: date, paid: dict[str, str]) -> None:
    """The waiting days and the holiday alone are paid."""
    episode = SicknessEpisode("s", first, last, inps_recognized=False)

    assert _paid(episode) == {k: Decimal(v) for k, v in paid.items()}


@pytest.mark.census("commercio-confcommercio")
def test_a_hospital_stay_without_dependants() -> None:
    """The worker loses the part INPS leaves out: the top-up does not grow."""
    span = (date(2026, 3, 2), date(2026, 3, 13))
    base = InpsSicknessBase(
        theoretical_pay=Decimal(1823), recurring_annual=Decimal(0), paid_days=26
    )
    known = {"inps_recognized": True, "inps_base": base}
    home = _paid(SicknessEpisode("s", *span, **known))  # type: ignore[arg-type]
    stay = _paid(
        SicknessEpisode(
            "s",
            *span,
            hospital_stays=(span,),
            has_dependants=False,
            **known,  # type: ignore[arg-type]
        )
    )

    assert home["intg"] == stay["intg"] == Decimal("109.91")
    assert home["crnz"] == stay["crnz"] == Decimal("210.35")
    assert home["inps"] - stay["inps"] == Decimal("147.24")


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("reason", "owed"),
    [
        ("disciplinary_suspension", "0"),
        ("unjustified_absence", "0"),
        ("imputable_to_worker", "0"),
        ("unpaid_leave", "142.92"),
    ],
    ids=["suspended", "unjustified", "imputable", "another-reason"],
)
def test_the_holidays_of_a_disciplinary_suspension(reason: str, owed: str) -> None:
    """Two quotas of November, or none in an absence the worker causes."""
    absence = AbsenceEvent(
        date(2026, 11, 1),
        Decimal(16),
        end_date=date(2026, 11, 3),
        working_days=2,
        reason=reason,
    )
    result = commercio_run(absence, month=11)
    paid = [i.amount for i in result.pay_items if "sunday_holiday" in i.item_id]

    assert sum(paid, Decimal(0)) == Decimal(owed)


@pytest.mark.census("commercio-confcommercio")
def test_an_injury_inail_denies_is_an_unpaid_absence() -> None:
    """The day of the injury is paid and the employer owes nothing after it."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 3),
            Decimal(72),
            end_date=date(2026, 3, 13),
            working_days=10,
            no_pay_due=True,
        )
    )

    assert result.unpaid_absence_deduction == Decimal("701.15")
