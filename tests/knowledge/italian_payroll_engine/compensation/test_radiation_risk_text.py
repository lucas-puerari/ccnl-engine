"""Radiation risk retained by university Art. 92 p. 64 and research Art. 47 p. 88."""

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("universita-aran", "enti-ricerca-aran")


@pytest.mark.parametrize(
    ("agreement", "level"),
    [("universita-aran", "OPERATORE"), ("enti-ricerca-aran", "VIII")],
)
@pytest.mark.parametrize(
    ("role", "expected"),
    [
        ("radiation_continuous", Decimal("103.29")),
        ("radiation_partial", Decimal("25.82")),
    ],
)
def test_occupational_exposure(
    agreement: str, level: str, role: str, expected: Decimal
) -> None:
    """D.P.R. arts. 20/26: 200,000 or 50,000 lire divided by 1,936.27."""
    result = march_run(
        agreement, level, WorkerCategory.IMPIEGATO, roles=frozenset({role})
    )
    assert [
        item.amount for item in result.pay_items if "RADIATION_" in item.item_id
    ] == [expected]


@pytest.mark.parametrize(
    ("agreement", "level"),
    [("universita-aran", "OPERATORE"), ("enti-ricerca-aran", "VIII")],
)
def test_exposure_unknown_or_absent(agreement: str, level: str) -> None:
    """D.P.R. art. 20/26: unstated employer exposure is not presumed."""
    unknown = march_run(agreement, level, WorkerCategory.IMPIEGATO, roles=None)
    absent = march_run(agreement, level, WorkerCategory.IMPIEGATO, roles=frozenset())
    assert "uncommon_role_unstated" in {issue.code for issue in unknown.issues}
    assert not [
        item
        for result in (unknown, absent)
        for item in result.pay_items
        if "RADIATION_" in item.item_id
    ]


@pytest.mark.parametrize(
    ("agreement", "level"),
    [("universita-aran", "OPERATORE"), ("enti-ricerca-aran", "VIII")],
)
def test_continuous_excludes_partial(agreement: str, level: str) -> None:
    """D.P.R. art. 20/26: the EUR 25.82 partial rate is alternative, not cumulative."""
    result = march_run(
        agreement,
        level,
        WorkerCategory.IMPIEGATO,
        roles=frozenset({"radiation_partial", "radiation_continuous"}),
    )
    assert [
        item.amount for item in result.pay_items if "RADIATION_" in item.item_id
    ] == [Decimal("103.29")]
