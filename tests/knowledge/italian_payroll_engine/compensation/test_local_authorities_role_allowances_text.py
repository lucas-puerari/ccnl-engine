"""Police and education allowances of the local authorities, by hand.

2019-2021 Art. 99(1), PDF p. 117 (police) and Art. 94, pp. 113-114
(education) add EUR 200 a year, from 1 April 2023, to amounts of older
agreements they name one by one:

- police with the duties of Art. 5 L. 65/1986: 1,570,000 lire (1995
  Art. 37(1)(b), p. 62) = 810.84, + 25 x 12 (2004 Art. 16, p. 9) =
  1,110.84, + 200 = 1,310.84; the others 480.30 + 300 + 200 = 980.30;
- educators and teachers: 900,000 (1995 Art. 37(1)(c-d)) + 660,000 lire
  (2001 Art. 6, p. 4) = 805.67, + 200 = 1,005.67;
- nursery educators: 120,000 lire in the ten school months (2000
  Art. 31(7), p. 46) = 61.97;
- kindergarten teachers: 200,000 lire in the same months (1995
  Art. 37(2), p. 63) = 103.29.

March 2026 Istruttore: 2,019.63 tabellare, 32.06 compartment allowance.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    IndividualElement,
    PublicEndOfService,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("funzioni-locali-aran")

_AGREEMENT = "funzioni-locali-aran"
_POLICE = frozenset({"polizia_locale_funzioni_l65"})
_TEACHER = frozenset({"personale_educativo_docente"})
_NURSERY = _TEACHER | {"educatore_nido_mese_scolastico"}
_KINDERGARTEN = _TEACHER | {"insegnante_materna_mese_scolastico"}


@pytest.mark.parametrize(
    ("roles", "gross"),
    [
        (_POLICE, "2160.93"),
        (frozenset({"polizia_locale_senza_funzioni_l65"}), "2133.38"),
        (_TEACHER, "2135.50"),
        (_NURSERY, "2197.47"),
        (_KINDERGARTEN, "2238.79"),
    ],
    ids=[
        "police-l65",
        "police-other",
        "teacher",
        "nursery-school-month",
        "kindergarten-school-month",
    ],
)
def test_role_allowance_is_paid_every_month(roles: frozenset[str], gross: str) -> None:
    """2,051.69 plus 109.24, 81.69, 83.81, 83.81 + 61.97 or 83.81 + 103.29."""
    result = commercio_run(ccnl_id=_AGREEMENT, level_code="ISTRUTTORI", roles=roles)
    assert gross_before_public_tfr(result) == Decimal(gross)


@pytest.mark.parametrize("roles", [_POLICE, _TEACHER], ids=["police-l65", "teacher"])
def test_role_allowances_stay_out_of_the_thirteenth(roles: frozenset[str]) -> None:
    """2019-2021 Arts. 74(2)(c) and 75(2), p. 95: the tabellare alone here."""
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        roles=roles,
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
    )
    assert gross_before_public_tfr(result) == Decimal("2019.63")


def test_police_allowance_is_withheld_in_the_first_ten_days_of_sickness() -> None:
    """2022-2024 Art. 36(11), p. 51: one day keeps 2,019.63/26 = 77.68.

    The whole day is (2,051.69 + 109.24)/26 = 83.11.
    """
    day = date(2026, 3, 2)
    result = commercio_run(
        SicknessEpisode("one-day", day, day),
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        roles=_POLICE,
    )
    kinds = {i.kind: i.amount for i in result.pay_items}
    assert kinds["absence_deduction"] == Decimal("83.11")
    assert kinds["sickness_item"] == Decimal("77.68")


def test_police_allowance_enters_the_supplementary_hour_without_a_rateo() -> None:
    """2022-2024 Art. 55(5), p. 77: four hours on the "globale di fatto".

    (2,019.63 x 13/12 + 32.06 + 109.24) / 156 x 1.15 x 4 = 68.68.
    """
    result = commercio_run(
        OvertimeEvent(
            date(2026, 3, 10),
            hours=Decimal(4),
            kind=OvertimeKind.SUPPLEMENTARY,
            supplementary_hours_before=Decimal(4),
            agreed_monthly_hours=Decimal(80),
        ),
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        roles=_POLICE,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    paid = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert sum(paid) == Decimal("68.68")


@pytest.mark.parametrize(
    ("roles", "base"),
    [
        (_POLICE, "1703.10"),
        (_TEACHER, "1682.75"),
        (_NURSERY, "1682.75"),
        (_KINDERGARTEN, "1682.75"),
    ],
    ids=["police-l65", "teacher", "nursery-school-month", "kindergarten-school-month"],
)
def test_role_allowances_of_the_end_of_service_base(
    roles: frozenset[str], base: str
) -> None:
    """2000 Art. 49(1)(h-i), pp. 58-59: 80% of 2,128.87 or of 2,103.44.

    The base is the tabellare plus 109.24 or 83.81.

    The two allowances of the school months are out by their own clauses.
    """
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        roles=roles,
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )
    (component,) = (
        c for c in result.contribution_breakdown.components if c.name == "tfr_employer"
    )
    assert component.base == Decimal(base)


def test_reduced_teaching_week_cuts_only_the_enhanced_time_allowance() -> None:
    """Art. 86(4-5), p. 107: 25 hours of 30 leave 103.29 x 25/30 = 86.08."""
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        roles=_TEACHER,
        individual_elements=(
            IndividualElement(
                "tempo_potenziato_ridotto",
                Decimal("86.08"),
                extra_months=False,
                tfr_relevant=False,
            ),
        ),
    )
    assert amounts(result, "allowance_tempo_potenziato_ridotto") == [Decimal("86.08")]
    assert gross_before_public_tfr(result) == Decimal("2221.58")
