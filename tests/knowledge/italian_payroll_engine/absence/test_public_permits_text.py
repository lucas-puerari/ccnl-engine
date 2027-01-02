"""Marriage leave and hours of L. 106/2025 of the public employers, by the texts.

Fifteen consecutive days of marriage leave with "l'intera retribuzione" (page of
the PDF): Funzioni Centrali CCNL 9.5.2022 art. 24 (31-32); Funzioni Locali CCNL
23.2.2026 art. 31 (43); Sanità CCNL 2.11.2022 art. 50 (74); university CCNL
18.1.2024 art. 97 (116-117), of the tecnologi too; research the same CCNL art.
127 (153-154); school CCNL 29.11.2007 art. 15 (26); AFAM CCNL 16.2.2005 art. 10
(10); Area Funzioni Centrali CCNL 9.3.2020 art. 18 (24); Area Funzioni Locali
CCNL 16.7.2024 art. 14 (23); Area Istruzione CCNL 6.8.2026 art. 4 (9); Area
Sanità CCNL 23.1.2024 art. 33 (59).  Police: D.P.R. 3/1957 artt. 37 and 40, the
cut of the first day not applied to a marriage (L. 724/1994 art. 22 c. 23).

The ten hours a year of L. 106/2025 art. 2 are whole by our reading: the law
gives them the rules of the life-saving therapies, which the agreements pay
whole.  An hour of an assistente of the Funzioni Centrali is 1,834.56 / 156 =
11.76, ten are 117.60; at 66.66%, the other reading, they would be 78.39.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InsuredPermitKind,
    LeaveHours,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_IMPIEGATO, _DIRIGENTE = WorkerCategory.IMPIEGATO, WorkerCategory.DIRIGENTE
_FC = "funzioni-centrali-aran"
_POSTS = {
    _FC: ("ASSISTENTI", _IMPIEGATO, "1834.56"),
    "funzioni-locali-aran": ("ISTRUTTORI", _IMPIEGATO, "2051.69"),
    "sanita-aran": ("PROFESSIONISTI", _IMPIEGATO, "2174.27"),
    "istruzione-ricerca-aran": ("DOCENTE_SECONDARIA", _IMPIEGATO, "2310.69"),
    "universita-aran": ("COLLABORATORE", _IMPIEGATO, "2132.25"),
    "universita-tecnologi-aran": ("TECNOLOGO", _IMPIEGATO, "2878.15"),
    "enti-ricerca-aran": ("VI", _IMPIEGATO, "2170.13"),
    "afam-aran": ("ASSISTENTE", _IMPIEGATO, "1862.46"),
    "dirigenza-funzioni-centrali-aran": ("SECONDA_FASCIA", _DIRIGENTE, "5001.62"),
    "dirigenza-funzioni-locali-aran": ("DIRIGENTE", _DIRIGENTE, "3885.07"),
    "dirigenza-istruzione-ricerca-aran": ("SECONDA_FASCIA", _DIRIGENTE, "5001.61"),
    "dirigenza-sanitaria-area-sanita-aran": ("DIRIGENTE", _DIRIGENTE, "4574.35"),
    "dirigenza-sanitaria-medico-veterinaria-aran": (
        "DIRIGENTE",
        _DIRIGENTE,
        "5606.55",
    ),
    "forze-polizia-ordinamento-civile": ("AGENTE", _IMPIEGATO, "2419.05"),
}
_WEDDING = date(2026, 3, 7)


def _run(
    ccnl: str,
    *events: DisabilityPermitEvent,
    month: int = 3,
    roles: frozenset[str] = frozenset(),
) -> PeriodResult:
    level, category, _ = _POSTS[ccnl]
    return commercio_run(
        *events,
        ccnl_id=ccnl,
        level_code=level,
        category=category,
        month=month,
        roles=roles,
    )


def _marriage(days: int, first: date = _WEDDING) -> DisabilityPermitEvent:
    return DisabilityPermitEvent(
        tuple(first + timedelta(days=n) for n in range(days)),
        kind=InsuredPermitKind.MARRIAGE,
    )


def _medical(*hours: str, month: int = 3) -> DisabilityPermitEvent:
    return DisabilityPermitEvent(
        (),
        tuple(
            LeaveHours(date(2026, month, 2 + n), Decimal(taken))
            for n, taken in enumerate(hours)
        ),
        kind=InsuredPermitKind.MEDICAL,
    )


def _lines(result: PeriodResult) -> tuple[Decimal, Decimal]:
    """Return what the leave takes off the month and what is paid for it.

    Returns:
        The deduction and the pay of the administration.
    """
    kinds = ("absence_deduction", "absence_integration_item")
    off, paid = (
        sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))
        for kind in kinds
    )
    return off, paid


def _assert_as_worked(result: PeriodResult, worked: PeriodResult) -> None:
    """Check that the leave changes nothing of the month and blocks nothing."""
    off, paid = _lines(result)
    assert off == paid
    assert off > 0
    assert result.period_net == worked.period_net
    assert result.contribution_breakdown == worked.contribution_breakdown
    assert result.period_employer_cost == worked.period_employer_cost
    assert {b.detail for b in result.assurance.blockers} == {
        b.detail for b in worked.assurance.blockers
    }


@pytest.mark.parametrize("ccnl", _POSTS, ids=list(_POSTS))
def test_a_marriage_of_fifteen_days_is_paid_whole(ccnl: str) -> None:
    """From 7 to 21 March: the pay and every contribution of a month worked."""
    worked, result = _run(ccnl), _run(ccnl, _marriage(15))

    assert gross_before_public_tfr(worked) == Decimal(_POSTS[ccnl][2])
    _assert_as_worked(result, worked)


@pytest.mark.parametrize("ccnl", _POSTS, ids=list(_POSTS))
def test_a_sixteenth_day_of_marriage_leave_is_refused(ccnl: str) -> None:
    """No text gives more than fifteen consecutive days."""
    with pytest.raises(InvalidInputError, match="15 consecutive days") as error:
        _run(ccnl, _marriage(16))

    assert error.value.field == "DisabilityPermitEvent.days"


def test_the_days_of_marriage_leave_are_consecutive() -> None:
    """Two days fifteen days apart span sixteen."""
    apart = DisabilityPermitEvent(
        (_WEDDING, _WEDDING + timedelta(days=15)), kind=InsuredPermitKind.MARRIAGE
    )

    with pytest.raises(InvalidInputError, match="15 consecutive days"):
        _run(_FC, apart)


@pytest.mark.parametrize("month", [3, 4])
def test_a_marriage_leave_over_two_months(month: int) -> None:
    """From 25 March to 8 April, passed whole to both runs."""
    leave = _marriage(15, date(2026, 3, 25))

    _assert_as_worked(_run(_FC, leave, month=month), _run(_FC, month=month))


def test_a_nurse_keeps_the_twelve_month_allowances() -> None:
    """CCNL 27.10.2025 art. 59 c. 2 lett. c): fixed allowances "per dodici mensilità".

    2,174.27 with 87.79 of the nurses and 36.15 of the profession: 2,298.21.
    """
    roles = frozenset({"infermiere"})
    worked = _run("sanita-aran", roles=roles)

    assert gross_before_public_tfr(worked) == Decimal("2298.21")
    _assert_as_worked(_run("sanita-aran", _marriage(15), roles=roles), worked)


@pytest.mark.parametrize(
    "hours", [("5", "5"), ("1.5",), ("1",)], ids=["ten", "one-and-a-half", "one"]
)
@pytest.mark.parametrize("ccnl", _POSTS, ids=list(_POSTS))
def test_the_medical_hours_are_paid_whole(ccnl: str, hours: tuple[str, ...]) -> None:
    """Ten hours a year, one at least on each day, parts of an hour after it."""
    worked, result = _run(ccnl), _run(ccnl, _medical(*hours))

    assert result.period_net == worked.period_net
    assert result.contribution_breakdown == worked.contribution_breakdown
    assert {b.detail for b in result.assurance.blockers} == {
        b.detail for b in worked.assurance.blockers
    }


@pytest.mark.parametrize(
    ("ccnl", "ten_hours"),
    [
        (_FC, "117.60"),
        # Art. 59(4), p. 96: 4,574.35 / 156 x 10, 5,606.55 / 156 x 10.
        ("dirigenza-sanitaria-area-sanita-aran", "293.23"),
        ("dirigenza-sanitaria-medico-veterinaria-aran", "359.39"),
    ],
)
def test_ten_medical_hours_are_taken_off_and_paid_back(
    ccnl: str, ten_hours: str
) -> None:
    """An hour is 1/156 of the month: 1,834.56 / 156 = 11.76, ten are 117.60."""
    amount = Decimal(ten_hours)

    assert _lines(_run(ccnl, _medical("5", "5"))) == (amount, amount)


@pytest.mark.parametrize(
    "hours", [("5", "5", "1"), ("0.5",)], ids=["eleven", "half-an-hour"]
)
def test_medical_hours_outside_the_limits_are_refused(hours: tuple[str, ...]) -> None:
    """Eleven hours, or half an hour alone: refused for every employer."""
    with pytest.raises(InvalidInputError, match="ten hours at most, one or more a day"):
        _medical(*hours)


@pytest.mark.census("funzioni-locali-aran")
def test_local_oncology_permit_has_a_one_hour_minimum_after_renewal() -> None:
    """Art. 28(5), p. 37: a November hour replaces 2,051.69 / 156 = 13.15."""
    agreement = "funzioni-locali-aran"
    worked = _run(agreement, month=11)
    result = _run(agreement, _medical("1", month=11), month=11)
    assert _lines(result) == (Decimal("13.15"), Decimal("13.15"))
    assert gross_before_public_tfr(result, paid=True) == Decimal("2051.69")
    _assert_as_worked(result, worked)
    with pytest.raises(InvalidInputError, match="one or more a day"):
        _medical("0.5", month=11)
