"""Signed 2022 pp. 70, 173-176: 2S/3S are economic subdivisions.

The 2S award uses the level-2 annual silk EUR 778.82 and photo EUR
863.88; the 3S award uses level-3 EUR 848.02 and EUR 917.37. The
finishing supplement is EUR 8.80 or EUR 9.39 per month respectively.
The destination-company collective superminimi are employer-stated.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.compensation.test_textile_smi_finishing_text import (  # noqa: E501
    _amount,
    _pay,
)

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("level", "silk", "photo", "supplement", "silk_first", "photo_first"),
    [
        ("2S", "64.90", "71.99", "8.80", "12.98", "14.40"),
        ("3S", "70.67", "76.45", "9.39", "14.13", "15.29"),
    ],
)
def test_super_grade_awards_and_supplement(
    level: str,
    silk: str,
    photo: str,
    supplement: str,
    silk_first: str,
    photo_first: str,
) -> None:
    """T 173-176: full = annual / 12; first silk = annual x .2 / 12.

    At 2S: 778.82/12 = 64.90, 863.88/12 = 71.99;
    778.82 x .2/12 = 12.98, 863.88 x .2/12 = 14.40.
    At 3S: 848.02/12 = 70.67, 917.37/12 = 76.45;
    848.02 x .2/12 = 14.13, 917.37 x .2/12 = 15.29.
    Silk's first tier begins in month 13; photo's begins in month 7.
    """
    for role, code in [
        ("silk_award_previous_hire", "SILK_AWARD_PREVIOUS"),
        ("silk_finishing_award_previous_hire", "SILK_FINISH_SILK_AWARD_PREVIOUS"),
    ]:
        assert _amount(_pay(level, role), code) == Decimal(silk)
    assert _amount(
        _pay(level, "photogravure_award_previous_hire"), "PHOTO_AWARD_PREVIOUS"
    ) == Decimal(photo)
    assert _amount(_pay(level, "silk_finishing"), "SILK_FINISH_SUPPLEMENT") == Decimal(
        supplement
    )
    assert _amount(_pay(level), "SILK_FINISH_SUPPLEMENT") == 0
    for role, code in [
        ("silk_award_new_hire", "SILK_AWARD_12"),
        ("silk_finishing_award_new_hire", "SILK_FINISH_SILK_AWARD_12"),
    ]:
        assert _amount(_pay(level, role, hired=date(2025, 3, 1)), code) == Decimal(
            silk_first
        )
        assert _amount(_pay(level, role, hired=date(2025, 4, 1)), code) == 0
    assert _amount(
        _pay(level, "photogravure_award_new_hire", hired=date(2025, 9, 1)),
        "PHOTO_AWARD_6",
    ) == Decimal(photo_first)
    assert (
        _amount(
            _pay(level, "photogravure_award_new_hire", hired=date(2025, 10, 1)),
            "PHOTO_AWARD_6",
        )
        == 0
    )


def test_destination_collective_superminimo_is_employer_stated() -> None:
    """T 175: 848.02/12 = 70.67, plus stated EUR 9 = EUR 79.67."""
    pay = _pay(
        "3S",
        "silk_award_previous_hire",
        elements=(IndividualElement("collective_superminimo", Decimal("9.00")),),
    )
    assert _amount(pay, "SILK_AWARD_PREVIOUS") == Decimal("70.67")
    assert _amount(pay, "collective_superminimo") == Decimal("9.00")
