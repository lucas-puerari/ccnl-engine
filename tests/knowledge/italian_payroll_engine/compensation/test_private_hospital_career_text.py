"""Private hospital passage months under Arts. 23, 48 and 52, pp. 31 and 71-87."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_CCNL = "sanita-privata-aiop-aris"
_MARCH = date(2026, 3, 1)
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


@pytest.mark.parametrize(
    ("grade", "profile", "months", "old", "new"),
    [
        ("A", "category_a_same_qualification", 24, "1467.45", "1506.44"),
        ("A1", "category_a_same_qualification", 36, "1506.44", "1544.35"),
        ("A", "category_a_same_qualification", 36, "1506.44", "1544.35"),
        ("D", "assigned_clinical_coordinator", 240, "2101.08", "2180.26"),
        ("D", "assigned_clinical_coordinator", 300, "2180.26", "2261.56"),
        ("D", "assigned_clinical_coordinator", 360, "2261.56", "2345.38"),
        ("B", "office_order_or_cook", 60, "1579.86", "1624.54"),
        ("B3", "legacy_educator_or_teacher", 60, "1697.76", "1733.54"),
        ("B4", "legacy_educator_or_teacher_with_diploma", 180, "1733.54", "1803.61"),
        ("C", "concept_administration", 60, "1803.61", "1857.14"),
        ("B2", "oss", 36, "1669.36", "1697.76"),
        ("D", "health_professional", 180, "1953.87", "2022.94"),
        ("D1", "health_professional", 240, "2022.94", "2084.77"),
        ("D2", "health_professional", 300, "2084.77", "2147.12"),
        ("DS", "specialist_coordinator", 240, "2101.08", "2180.26"),
        ("DS1", "specialist_coordinator", 300, "2180.26", "2261.56"),
        ("DS2", "specialist_coordinator", 360, "2261.56", "2345.38"),
        ("D", "assigned_clinical_coordinator", 24, "1953.87", "2101.08"),
    ],
    ids=[
        "A1-two-years",
        "A2-three-years",
        "A-direct-A2",
        "D-direct-DS1",
        "D-direct-DS2",
        "D-direct-DS3",
        "office-cook",
        "educator-five",
        "educator-fifteen",
        "administration",
        "oss",
        "health-D1",
        "health-D2",
        "health-D3",
        "DS1",
        "DS2",
        "DS3",
        "coordination",
    ],
)
def test_an_anniversary_on_the_first_changes_the_following_month(
    grade: str, profile: str, months: int, old: str, new: str
) -> None:
    """Table 1 p. 104: March uses the old monthly rate, April the new rate.

    The qualifying service threshold is first reached on March 1 itself;
    it was one month short on February 28. Total service does not select pay.
    """
    credit = SeniorityFact(
        400, _MARCH, SenioritySource.EMPLOYER_RECORDS, career_months=months
    )
    role = frozenset({f"career_{profile}"})
    march = commercio_run(ccnl_id=_CCNL, level_code=grade, seniority=credit, roles=role)
    april = commercio_run(
        ccnl_id=_CCNL, level_code=grade, seniority=credit, roles=role, month=4
    )
    other = commercio_run(ccnl_id=_CCNL, level_code=grade, seniority=credit, month=4)
    assert march.period_gross == Decimal(old)
    unqualified = {
        "A": "1467.45" if months == 36 else old,
        "D": "1953.87",
    }
    assert other.period_gross == Decimal(unqualified.get(grade, old))
    assert april.period_gross == Decimal(new)


@pytest.mark.parametrize(
    ("grade", "months", "before", "after"),
    [
        pytest.param("D1", 24, "2152.05", "2309.37", id="D1-letter-c"),
        pytest.param("D2", 24, "2213.88", "2390.67", id="D2-letter-c"),
        pytest.param("D3", 24, "2276.23", "2474.49", id="D3-letter-c"),
        pytest.param("DS", 240, "2230.19", "2309.37", id="DS-to-DS1"),
        pytest.param("DS", 300, "2309.37", "2390.67", id="DS-to-DS2"),
        pytest.param("DS", 360, "2390.67", "2474.49", id="DS-to-DS3"),
        pytest.param("D1", 300, "2309.37", "2390.67", id="D1-to-DS2"),
        pytest.param("D1", 360, "2390.67", "2474.49", id="D1-to-DS3"),
        pytest.param("D2", 240, "2390.67", "2390.67", id="D2-keeps-DS2"),
        pytest.param("D2", 360, "2390.67", "2474.49", id="D2-to-DS3"),
        pytest.param("D3", 300, "2474.49", "2474.49", id="D3-keeps-DS3"),
        pytest.param("DS1", 24, "2309.37", "2309.37", id="DS1-no-demotion"),
        pytest.param("DS1", 300, "2309.37", "2390.67", id="DS1-to-DS2"),
        pytest.param("DS1", 360, "2390.67", "2474.49", id="DS1-to-DS3"),
        pytest.param("DS2", 240, "2390.67", "2390.67", id="DS2-no-demotion"),
        pytest.param("DS2", 360, "2390.67", "2474.49", id="DS2-to-DS3"),
    ],
)
def test_assigned_coordinator_keeps_highest_position(
    grade: str, months: int, before: str, after: str
) -> None:
    """Art. 52(b)/(c): DS1 to DS3 minima 2180.26/2261.56/2345.38 plus 129.11."""
    credit = SeniorityFact(
        400, _MARCH, SenioritySource.EMPLOYER_RECORDS, career_months=months
    )
    roles = frozenset({
        "career_assigned_clinical_coordinator",
        "healthcare_coordinator",
    })
    march = commercio_run(
        ccnl_id=_CCNL, level_code=grade, seniority=credit, roles=roles
    )
    april = commercio_run(
        ccnl_id=_CCNL, level_code=grade, seniority=credit, roles=roles, month=4
    )
    assert march.period_gross == Decimal(before)
    assert april.period_gross == Decimal(after)


def test_only_certified_oss_service_counts_after_training() -> None:
    """Art. 23 p. 31: 47 total months minus 12 training = 35, not 36.

    After certification at February 28, March stays at B2 1,669.36;
    in April the 36th credited month is complete and B3 pays 1,697.76.
    """
    credit = SeniorityFact(
        47,
        date(2026, 2, 28),
        SenioritySource.EMPLOYER_RECORDS,
        career_months=35,
        apprenticeship_months=12,
    )
    role = frozenset({"career_oss"})
    march = commercio_run(ccnl_id=_CCNL, level_code="B2", seniority=credit, roles=role)
    april = commercio_run(
        ccnl_id=_CCNL, level_code="B2", seniority=credit, roles=role, month=4
    )
    assert march.period_gross == Decimal("1669.36")
    assert april.period_gross == Decimal("1697.76")


def test_only_post_2018_service_counts_for_the_l19_educator() -> None:
    """Art. 52 p. 81: January 2018 to February 2026 cannot reach 15 years.

    The employee's 240 total months would pay at least D1, but 97 eligible
    completed months on February 28 retain the D minimum of 1,953.87.
    """
    credit = SeniorityFact(
        240, date(2026, 2, 28), SenioritySource.EMPLOYER_RECORDS, career_months=97
    )
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        seniority=credit,
        roles=frozenset({"career_social_pedagogical_educator"}),
    )
    assert result.period_gross == Decimal("1953.87")


def test_legacy_technical_service_is_declared_after_weighting() -> None:
    """Art. 52 pp. 81-82: 19 prior years give 15+4/2, plus two later years.

    This technical worker with interrupted qualifying service has 19 credited
    years. March is D1 at 2,022.94. Counting all 21 years would pay D2 2,084.77.
    """
    credit = SeniorityFact(
        252, date(2026, 2, 28), SenioritySource.EMPLOYER_RECORDS, career_months=228
    )
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        seniority=credit,
        roles=frozenset({"career_health_professional"}),
    )
    assert result.period_gross == Decimal("2022.94")
