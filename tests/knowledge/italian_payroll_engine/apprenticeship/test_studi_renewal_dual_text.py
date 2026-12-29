"""Studi renewal Annex B Tables 1, 4 and 5, pp. 18-19; arts. 29 D, 31 C, 32 C, pp. 8-10.

The transitional paragraph 2 on p. 20 keeps the previous percentage for
contracts begun before signature. December 2026 tabular pay is EUR 1,502.19
at level 5, EUR 1,878.26 at level 2, EUR 1,614.12 at level 4.
A December 3 hire is paid for 25/26 contractual days and a December 4
hire for 24/26. The new first-level pay is 1,502.19 * .65 *
(80/160 + 40/160 * .15) * 24/26 = EUR 484.46. The old level 5
first-level pay is 1,502.19 * .45 * 25/26 = EUR 649.99.
DECLARED READING: art. 29 D, p. 8 says "fase del percorso". The 15%
training rate applies to phase pay: EUR 484.46; applying it to the full
level pay instead gives 1,502.19 * (.65 * 80/160 + .15 * 40/160)
* 24/26 = EUR 502.66. The other reading favours the worker.
At level 2 the new third-level pay is 1,878.26 * .65 * .5375 * 24/26
= EUR 605.74, then 1,878.26 * .80 * .5375 * 24/26 = EUR 745.52
in the second half of a 16-month placement. The old third-level first
year is round(1,878.26 * .40, 2) * 25/26 = EUR 722.40. For professionalising,
1,614.12 * .70 is rounded first to EUR 1,129.88, then prorated by
25/26 or 24/26: EUR 1,086.42 and EUR 1,042.97 respectively.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
    EmploymentPeriod,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_HOURS = DualHours(Decimal(40), Decimal(40), Decimal(80))


def _pay(level: str, started: date, apprentice: Apprentice) -> Decimal:
    return commercio_run(
        ccnl_id="studi-professionali-confprofessioni",
        level_code=level,
        month=12,
        employment_period=EmploymentPeriod(started),
        contract_type=apprentice,
    ).period_gross


def test_first_level_old_and_new_cohorts() -> None:
    """The signed-before percentage survives until the old contract ends."""
    assert _pay(
        "5",
        date(2026, 12, 3),
        Apprentice(0, programme=ApprenticeshipProgramme.FIRST_LEVEL),
    ) == Decimal("649.99")
    assert _pay(
        "5",
        date(2026, 12, 4),
        Apprentice(0, programme=ApprenticeshipProgramme.FIRST_LEVEL, hours=_HOURS),
    ) == Decimal("484.46")


def test_third_level_old_and_new_cohorts() -> None:
    """Table 4 applies to a new third-level contract, not the old one."""
    assert _pay(
        "2",
        date(2026, 12, 3),
        Apprentice(0, programme=ApprenticeshipProgramme.THIRD_LEVEL),
    ) == Decimal("722.40")
    assert _pay(
        "2",
        date(2026, 12, 4),
        Apprentice(0, programme=ApprenticeshipProgramme.THIRD_LEVEL, hours=_HOURS),
    ) == Decimal("605.74")


@pytest.mark.parametrize(
    ("programme", "level", "elapsed", "expected"),
    [
        (ApprenticeshipProgramme.FIRST_LEVEL, "5", 12, "558.99"),
        (ApprenticeshipProgramme.FIRST_LEVEL, "5", 24, "596.25"),
        (ApprenticeshipProgramme.THIRD_LEVEL, "2", 12, "745.52"),
        (ApprenticeshipProgramme.THIRD_LEVEL, "2", 24, "838.72"),
    ],
)
def test_renewal_phase_boundaries(
    programme: ApprenticeshipProgramme, level: str, elapsed: int, expected: str
) -> None:
    """Tables 1 and 4: from month 13 and 25 the work rate rises.

    At level 5, EUR 1,502.19 * .5375 * .75 or .80 * 24/26 gives
    EUR 558.99 or 596.25; at level 2, EUR 1,878.26 * .5375 * .80
    or .90 * 24/26 gives EUR 745.52 or 838.72.
    """
    assert _pay(
        level,
        date(2026, 12, 4),
        Apprentice(elapsed, programme=programme, hours=_HOURS),
    ) == Decimal(expected)


def test_short_practical_placement_halves() -> None:
    """Table 5: 16 months split at month 8, not at month 12."""
    assert _pay(
        "2",
        date(2026, 12, 4),
        Apprentice(
            7,
            track="praticantato_breve_2026",
            programme=ApprenticeshipProgramme.THIRD_LEVEL,
            programme_months=16,
            hours=_HOURS,
        ),
    ) == Decimal("605.74")
    assert _pay(
        "2",
        date(2026, 12, 4),
        Apprentice(
            8,
            track="praticantato_breve_2026",
            programme=ApprenticeshipProgramme.THIRD_LEVEL,
            programme_months=16,
            hours=_HOURS,
        ),
    ) == Decimal("745.52")


def test_named_track_cannot_override_the_contract_cohort() -> None:
    """The transitional paragraph 2 bars old pay on a newly signed contract."""
    with pytest.raises(InvalidInputError):
        _pay(
            "5",
            date(2026, 12, 4),
            Apprentice(
                0,
                track="qualifica_diploma",
                programme=ApprenticeshipProgramme.FIRST_LEVEL,
            ),
        )
    with pytest.raises(InvalidInputError):
        _pay(
            "5",
            date(2026, 12, 3),
            Apprentice(
                0,
                track="qualifica_diploma_2026",
                programme=ApprenticeshipProgramme.FIRST_LEVEL,
                hours=_HOURS,
            ),
        )


def test_unnamed_professionalising_is_unchanged_across_signature() -> None:
    """Professionalising 70% of the level 5 minimo is not selected by dual tracks."""
    # Professionalising is available at level 4, not level 5.
    assert _pay("4", date(2026, 12, 3), Apprentice(0)) == Decimal("1086.42")
    assert _pay("4", date(2026, 12, 4), Apprentice(0)) == Decimal("1042.97")
