"""Medical-visit leave under four 2024 sections of the signed agreement.

School art. 69 pp. 85-86; university art. 101 pp. 119-120; research
art. 130 pp. 154-155; AFAM art. 170 PDF pp. 200-201. An hourly visit keeps
fixed and accessory pay; a whole day loses the first-ten-day accessory
share. The 18-hour cap depends on previous employer leave-bank hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import MedicalVisitEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 2)


def _run(ccnl: str, level: str, event: MedicalVisitEvent) -> PeriodResult:
    return commercio_run(
        event,
        ccnl_id=ccnl,
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
    )


def _paid(result: PeriodResult, kind: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))


def _check(ccnl: str, level: str, deducted: str, returned: str) -> None:
    daily = _run(
        ccnl,
        level,
        MedicalVisitEvent(_DAY, used_hours=Decimal(12), daily_hours=Decimal(6)),
    )
    hourly = _run(ccnl, level, MedicalVisitEvent(_DAY, Decimal(2), Decimal(12)))
    assert _paid(daily, "absence_deduction") == Decimal(deducted)
    assert _paid(daily, "sickness_item") == Decimal(returned)
    assert _paid(hourly, "absence_deduction") == 0
    assert _paid(hourly, "sickness_item") == 0
    assert hourly.unpaid_absence_deduction == 0
    assert not any(i.code.startswith("medical_visit_hours_") for i in hourly.issues)


@pytest.mark.census("istruzione-ricerca-aran")
def test_school_daily_and_hourly_ata_visit() -> None:
    """2024 art. 69(1,3,6), p. 85: 97.80/30 = EUR 3.26 lost per day."""
    _check("istruzione-ricerca-aran", "ASSISTENTE", "59.54", "56.28")


@pytest.mark.census("afam-aran")
def test_afam_daily_and_hourly_visit() -> None:
    """2024 art. 170(1,3,6), PDF pp. 200-201: 126.98/30 = EUR 4.23."""
    _check("afam-aran", "ASSISTENTE", "62.08", "57.85")


@pytest.mark.census("enti-ricerca-aran")
def test_research_daily_and_hourly_visit() -> None:
    """2024 art. 130(1,3,6), pp. 154-155: 124.26/30 = EUR 4.14."""
    _check("enti-ricerca-aran", "III", "108.17", "104.03")


@pytest.mark.census("universita-aran")
def test_university_daily_and_hourly_visit() -> None:
    """2024 art. 101(1,3,6), pp. 119-120: 182.26/30 = EUR 6.08."""
    _check("universita-aran", "COLLABORATORE", "71.08", "65.00")


def _bank(result: PeriodResult) -> tuple[list[object], list[str]]:
    """Read the leave bank granted to an hourly visit.

    Returns:
        The hours of the bank and the codes of the visit notices.
    """
    return [
        d.inputs["hours_limit"]
        for d in result.decisions
        if d.reason_code == "medical_visit_hourly"
    ], [i.code for i in result.issues if i.code.startswith("medical_visit_")]


_BOTH = pytest.mark.parametrize(
    ("ccnl", "level"),
    [
        pytest.param(
            "universita-aran",
            "COLLABORATORE",
            marks=pytest.mark.census("universita-aran"),
        ),
        pytest.param(
            "enti-ricerca-aran", "VI", marks=pytest.mark.census("enti-ricerca-aran")
        ),
    ],
)


@_BOTH
@pytest.mark.parametrize(
    ("end", "bank", "notices"),
    [
        (date(2026, 12, 31), ["18"], []),
        (date(2026, 8, 1), ["11"], []),
        (date(2026, 6, 29), [], ["medical_visit_hours_exceeded"]),
        (None, ["18"], ["medical_visit_term_unstated"]),
    ],
)
def test_fixed_term_bank_follows_the_agreed_term(
    ccnl: str, level: str, end: date | None, bank: list[str], notices: list[str]
) -> None:
    """2024 art. 105(1)(e-f) PDF p. 127 and art. 142(1)(e-f) PDF p. 170.

    "Non inferiore a sei mesi continuativi": from 1 January a term ending on
    29 June has no visit hours. To 1 August, 18 x 213 / 365 = 10.50 hours
    rounds up to 11. Without an agreed end the year's 18 hours stay, and a
    notice asks for it without stopping the payslip.
    """
    result = commercio_run(
        MedicalVisitEvent(_DAY, Decimal(2), Decimal(4)),
        ccnl_id=ccnl,
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        contract_type=FixedTerm(
            term_ends_on=end, naspi_exclusion=NaspiExclusion.PUBLIC_ADMINISTRATION
        ),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert _bank(result) == ([Decimal(b) for b in bank], notices)
    assert any(i.blocks for i in result.issues if i.code in notices) is (not bank)


@pytest.mark.parametrize(
    ("ccnl", "level"),
    [
        pytest.param(
            "istruzione-ricerca-aran",
            "ASSISTENTE",
            marks=pytest.mark.census("istruzione-ricerca-aran"),
        ),
        pytest.param(
            "universita-aran",
            "COLLABORATORE",
            marks=pytest.mark.census("universita-aran"),
        ),
        pytest.param(
            "universita-tecnologi-aran",
            "TECNOLOGO",
            marks=pytest.mark.census("universita-tecnologi-aran"),
        ),
        pytest.param(
            "enti-ricerca-aran", "VI", marks=pytest.mark.census("enti-ricerca-aran")
        ),
        pytest.param("afam-aran", "ASSISTENTE", marks=pytest.mark.census("afam-aran")),
    ],
)
def test_part_time_scales_the_bank(ccnl: str, level: str) -> None:
    """Half time halves the 18 yearly hours: 18 x 18/36 = 9.

    2024 arts. 69(7) PDF p. 87, 101(7) p. 120, 130(7) p. 156, 170(7) p. 201.
    """

    def visit(used: str) -> PeriodResult:
        """Ask two more hours of visits on half time.

        Returns:
            The March payslip.
        """
        return commercio_run(
            MedicalVisitEvent(_DAY, Decimal(2), Decimal(used)),
            ccnl_id=ccnl,
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            weekly_hours=WeeklyHours(Decimal(18)),
            full_time_weekly_hours=WeeklyHours(Decimal(36)),
        )

    assert _bank(visit("7")) == ([Decimal(9)], [])
    assert _bank(visit("7.5")) == ([], ["medical_visit_hours_exceeded"])
