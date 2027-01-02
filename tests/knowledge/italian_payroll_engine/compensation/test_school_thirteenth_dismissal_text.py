"""Final education ratei under the signed agreements and L. 656/1964."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import march_run


def _final_ratei(
    agreement: str, level: str, cause: TerminationCause, disciplinary: bool | None
) -> tuple[Decimal, int]:
    """Close a January to March 2026 employment for the stated cause.

    Returns:
        The thirteenth paid and the number of notices on the unstated reason.
    """
    result = march_run(
        agreement,
        level,
        WorkerCategory.IMPIEGATO,
        period=EmploymentPeriod(
            date(2026, 1, 1),
            date(2026, 3, 31),
            ended_by=cause,
            disciplinary_dismissal=disciplinary,
        ),
    )
    notices = [
        i for i in result.issues if i.code == "thirteenth_disciplinary_reason_unstated"
    ]
    assert all(not issue.blocks for issue in notices)
    paid = (i.amount for i in result.pay_items if i.kind == "extra_month_earning")
    return sum(paid, Decimal(0)), len(notices)


@pytest.mark.census("istruzione-ricerca-aran")
@pytest.mark.parametrize(
    ("cause", "disciplinary", "expected"),
    [
        (TerminationCause.DISMISSAL, True, "0.00"),
        (TerminationCause.DISMISSAL, False, "526.40"),
        (TerminationCause.DISMISSAL, None, "526.40"),
        (TerminationCause.RESIGNATION, None, "526.40"),
    ],
)
def test_school_final_ratei(
    cause: TerminationCause, disciplinary: bool | None, expected: str
) -> None:
    """CCNL 2007 art. 80(4-5), PDF pp. 73-74: 2,105.59 x 3/12 = 526.40.

    No ratei on disciplinary dismissal; resignation remains payable
    (L. 656/1964 art. 10, GU 198 of 13 August 1964).
    """
    assert _final_ratei(
        "istruzione-ricerca-aran", "DOCENTE_SECONDARIA", cause, disciplinary
    ) == (
        Decimal(expected),
        int(cause is TerminationCause.DISMISSAL and disciplinary is None),
    )


@pytest.mark.parametrize(
    ("agreement", "level", "whole"),
    [
        pytest.param(
            "afam-aran",
            "DOCENTE_PRIMA_FASCIA",
            "653.49",
            marks=pytest.mark.census("afam-aran"),
        ),
        pytest.param(
            "universita-aran",
            "COLLABORATORE",
            "487.50",
            marks=pytest.mark.census("universita-aran"),
        ),
    ],
)
def test_afam_and_university_final_ratei(
    agreement: str, level: str, whole: str
) -> None:
    """AFAM 2005 art. 67(5) PDF p. 54; university 2008 art. 93(1)(g) PDF p. 65.

    The latter keeps D.Lgs.C.P.S. 263/1946 art. 7(3): neither pays ratei to
    staff dismissed for disciplinary reasons. Otherwise three twelfths of the
    2026 tabellare (2025-27 D2 p. 33 and B2 p. 22): AFAM teacher with eight
    years 31,367.65 / 12 x 3/12 = 653.49; Collaboratore 23,399.88 / 48 = 487.50.
    """
    due = Decimal(whole)
    dismissal, resignation = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
    assert _final_ratei(agreement, level, dismissal, disciplinary=True) == (
        Decimal(0),
        0,
    )
    assert _final_ratei(agreement, level, dismissal, disciplinary=False) == (due, 0)
    assert _final_ratei(agreement, level, dismissal, disciplinary=None) == (due, 1)
    assert _final_ratei(agreement, level, resignation, disciplinary=None) == (due, 0)


@pytest.mark.parametrize(
    ("agreement", "level", "whole"),
    [
        pytest.param(
            "enti-ricerca-aran",
            "III",
            "870.63",
            marks=pytest.mark.census("enti-ricerca-aran"),
        ),
        pytest.param(
            "universita-tecnologi-aran",
            "TECNOLOGO",
            "805.45",
            marks=pytest.mark.census("universita-tecnologi-aran"),
        ),
    ],
)
def test_no_signed_forfeiture_for_research_and_technologists(
    agreement: str, level: str, whole: str
) -> None:
    """No clause read in their texts takes the ratei away: declared reading.

    Eight years of service. 2025-27 C4 PDF p. 28, level III 8 to 12:
    40,298.69 / 12 = 3,358.22, x 3/12 = 839.56; the 124.26 of C6 is due for
    thirteen months, x 3/12 = 31.07; together 870.63.
    B2 PDF p. 22, technologist 6 to 11: 38,661.40 / 12 x 3/12 = 805.45.
    """
    assert _final_ratei(
        agreement, level, TerminationCause.DISMISSAL, disciplinary=True
    ) == (Decimal(whole), 0)
