"""Differentials, position pay and guarantee of the local authorities.

2019-2021 Table A, PDF p. 122: a differential is 550, 650, 750 or 1,600 a
year, paid on thirteen months (2025-2027 Art. 18(1), p. 24). The position
pay and the RIA are on thirteen months too: the thirteenth is the monthly
pay of Art. 74(2)(c), p. 95, without the compartment allowance.

2026, tabellare and compartment allowance: Operatori 1,724.21 + 22.68,
Operatori esperti 1,796.60 + 27.52, Istruttori 2,019.63 + 32.06,
Funzionari 2,192.02 + 36.33.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("funzioni-locali-aran")

_AGREEMENT = "funzioni-locali-aran"


def _elements(held: dict[str, str]) -> tuple[IndividualElement, ...]:
    """Return the elements of ``held``, on thirteen months.

    Returns:
        One element for each code.
    """
    return tuple(IndividualElement(k, Decimal(v)) for k, v in held.items())


@pytest.mark.parametrize(
    ("level", "held", "month", "thirteenth"),
    [
        # Table A, p. 122: 550/13, 650/13, 750/13 and 1,600/13.
        ("OPERATORI", {"differenziale": "42.31"}, "1789.20", "1766.52"),
        ("OPERATORI_ESPERTI", {"differenziale": "50.00"}, "1874.12", "1846.60"),
        ("ISTRUTTORI", {"differenziale": "57.69"}, "2109.38", "2077.32"),
        ("FUNZIONARI_EQ", {"differenziale": "123.08"}, "2351.43", "2315.10"),
        # Art. 78(3)(b) and (4), p. 98: 1,300 kept and one new, 100 + 57.69.
        (
            "ISTRUTTORI",
            {"posizioni_ante_2023": "100.00", "differenziale": "57.69"},
            "2209.38",
            "2177.32",
        ),
        # Art. 73(1)(b), p. 94.
        ("ISTRUTTORI", {"ria": "40.00"}, "2091.69", "2059.63"),
        # Arts. 92(1), p. 113, and 96(1), p. 116: (750 + 350)/13.
        ("ISTRUTTORI", {"differenziale": "84.62"}, "2136.31", "2104.25"),
        ("ISTRUTTORI", {"differenziale_coordinamento": "84.62"}, "2136.31", "2104.25"),
        # Art. 102(1), p. 119: (1,600 + 200)/13 and (750 + 150)/13.
        ("FUNZIONARI_EQ", {"differenziale": "138.46"}, "2366.81", "2330.48"),
        ("ISTRUTTORI", {"differenziale": "69.23"}, "2120.92", "2088.86"),
        # 2022-2024 Art. 16(2-3), p. 26: 13,000/13 and 3,000/13.
        ("FUNZIONARI_EQ", {"posizione_eq": "1000.00"}, "3228.35", "3192.02"),
        ("OPERATORI_ESPERTI", {"posizione_eq": "230.77"}, "2054.89", "2027.37"),
        # Art. 19(4), p. 30: the area stays Istruttori, 5,000/13.
        ("ISTRUTTORI", {"posizione_eq": "384.62"}, "2436.31", "2404.25"),
        # Art. 18(5), p. 29: two authorities, then 30% of 1,000 more.
        (
            "FUNZIONARI_EQ",
            {"posizione_eq": "600.00", "posizione_eq_ente_utilizzatore": "400.00"},
            "3228.35",
            "3192.02",
        ),
        (
            "FUNZIONARI_EQ",
            {"posizione_eq": "1000.00", "maggiorazione_posizione_eq": "300.00"},
            "3528.35",
            "3492.02",
        ),
    ],
    ids=[
        "differential-operator",
        "differential-expert",
        "differential-instructor",
        "differential-functionary",
        "legacy-and-new",
        "ria",
        "educator",
        "police-coordinator",
        "licensed-functionary",
        "licensed-instructor",
        "eq-ordinary",
        "eq-lower-area",
        "eq-instructor",
        "eq-shared",
        "eq-shared-supplement",
    ],
)
def test_personal_pay_of_the_month_and_of_the_thirteenth(
    level: str, held: dict[str, str], month: str, thirteenth: str
) -> None:
    """Table plus the elements; the compartment allowance only in the month.

    Arts. 101-102, p. 119: when the duties require a professional qualification,
    registration is not necessary for the increment. State (1,600 + 200) / 13
    = 138.46 rather than 123.08 for Funzionari, or (750 + 150) / 13 = 69.23
    rather than 57.69 for Istruttori, after the employer confirms eligibility.
    """
    march = commercio_run(
        ccnl_id=_AGREEMENT, level_code=level, individual_elements=_elements(held)
    )
    extra = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code=level,
        individual_elements=_elements(held),
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
    )
    assert gross_before_public_tfr(march) == Decimal(month)
    assert gross_before_public_tfr(extra) == Decimal(thirteenth)


def test_position_pay_follows_the_part_time_hours() -> None:
    """2022-2024 Art. 19(7), p. 31: 1,000 at 18 hours of 36 is 500."""
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="FUNZIONARI_EQ",
        individual_elements=_elements({"posizione_eq": "1000.00"}),
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert amounts(result, "allowance_posizione_eq") == [Decimal("500.00")]


def test_position_pay_ends_with_the_appointment() -> None:
    """2025-2027 Art. 21(5), p. 29: revoked on 30 April, May is 2,228.35."""
    april, may = (
        commercio_run(
            ccnl_id=_AGREEMENT,
            level_code="FUNZIONARI_EQ",
            individual_elements=_elements(held),
            month=month,
        )
        for month, held in ((4, {"posizione_eq": "1000.00"}), (5, {}))
    )
    assert gross_before_public_tfr(april) == Decimal("3228.35")
    assert gross_before_public_tfr(may) == Decimal("2228.35")


@pytest.mark.parametrize(
    ("guarantee", "month"),
    [("175.00", "2262.92"), ("87.50", "2175.42"), ("140.00", "2227.92")],
    ids=["whole", "half-detachment", "before-2025"],
)
def test_guarantee_of_a_worker_on_union_detachment(guarantee: str, month: str) -> None:
    """2025-2027 Art. 12, pp. 20-21, from 1 January 2027: 2,087.92 and a share.

    70% of 3,000 over 12 is 175; half of it on a half detachment (c. 6);
    70% of the 2,400 average of the authority for an older one (c. 5). The
    items it stands for are not in the thirteenth: 2,055.86 alone.
    """
    held = (
        IndividualElement(
            "elemento_garanzia",
            Decimal(guarantee),
            extra_months=False,
            tfr_relevant=False,
        ),
    )
    march = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        individual_elements=held,
        run=PayrollRun.regular(2027, 3),
        payment_date=date(2027, 3, 27),
    )
    extra = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        individual_elements=held,
        month=12,
        run=PayrollRun.thirteenth(2027, 12),
        payment_date=date(2027, 12, 15),
    )
    assert gross_before_public_tfr(march) == Decimal(month)
    assert gross_before_public_tfr(extra) == Decimal("2055.86")
