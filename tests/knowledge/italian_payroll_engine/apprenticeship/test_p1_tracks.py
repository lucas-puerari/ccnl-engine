"""Apprenticeship tracks and part-time hours of the first-round CCNLs.

- Sanità privata (CCNL 8 October 2020, p. 31): 85% then 90% of the pay of
  the qualifica, by the length of the contract (18, 24, 36 months).
- Logistica (testo unico p. 75): Tabella B pays the profili artigiani 90%,
  95% and 100%.
- Metalmeccanico artigianato (renewal of 19 November 2024, p. 6): the
  impiegati amministrativi by semester, 70, 70, 75, 80, 85, 90%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _track(slug: str, name: str) -> list[tuple[int, Decimal]]:
    ccnl = load_ccnl(slug)
    (track,) = [t for t in ccnl.apprenticeship if t.name == name]
    periods = [p for p in track.periods if isinstance(p, ApprenticeshipPeriod)]
    assert len(periods) == len(track.periods)
    return [(p.months_from, p.percentage) for p in periods]


@pytest.mark.census("sanita-privata-aiop-aris")
@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Apprendistato professionalizzante 18 mesi", [(0, "0.85"), (9, "0.90")]),
        ("Apprendistato professionalizzante 24 mesi", [(0, "0.85"), (12, "0.90")]),
        ("Apprendistato professionalizzante 36 mesi", [(0, "0.85"), (18, "0.90")]),
    ],
)
def test_sanita_privata_tracks(name: str, expected: list[tuple[int, str]]) -> None:
    """One track per length of the contract."""
    track = _track("sanita-privata-aiop-aris", name)

    assert track == [(m, Decimal(p)) for m, p in expected]


@pytest.mark.census("sanita-privata-aiop-aris")
@pytest.mark.parametrize(
    ("grade", "track", "threshold", "first", "second"),
    [
        ("A2", 18, 9, "1312.70", "1389.92"),
        ("B2", 24, 12, "1418.96", "1502.42"),
        ("B3", 24, 12, "1443.10", "1527.98"),
        ("C1", 24, 12, "1578.57", "1671.43"),
        ("D2", 36, 18, "1772.05", "1876.29"),
        ("D4", 36, 18, "1878.48", "1988.98"),
    ],
    ids=["A2", "B2", "B3", "C1", "D2", "D4"],
)
def test_initial_qualifications_can_be_apprentice_destinations(
    grade: str, track: int, threshold: int, first: str, second: str
) -> None:
    """Art. 23 uses 85/90% of the target qualification's Table 1 grade."""
    for months, expected in ((threshold - 1, first), (threshold, second)):
        result = commercio_run(
            ccnl_id="sanita-privata-aiop-aris",
            level_code=grade,
            contract_type=Apprentice(
                months, track=f"Apprendistato professionalizzante {track} mesi"
            ),
        )
        assert result.period_gross == Decimal(expected)


@pytest.mark.census("sanita-privata-aiop-aris")
@pytest.mark.parametrize(
    ("grade", "track"),
    [
        ("D", 24),
        ("D2", 24),
        ("D4", 24),
        ("B", 36),
        ("B2", 36),
        ("B3", 36),
        ("C", 36),
        ("C1", 36),
    ],
)
def test_sanita_wrong_destination_is_refused(grade: str, track: int) -> None:
    """Art. 23(9), p. 29: B and C take 24 months, D takes 36."""
    with pytest.raises(OutOfScopeError, match="does not cover destination level"):
        commercio_run(
            ccnl_id="sanita-privata-aiop-aris",
            level_code=grade,
            contract_type=Apprentice(
                0, track=f"Apprendistato professionalizzante {track} mesi"
            ),
        )


@pytest.mark.census("sanita-privata-aiop-aris")
@pytest.mark.parametrize(
    ("grade", "track", "elapsed", "expected"),
    [
        ("D", 36, 12, "1660.79"),
        ("D", 36, 18, "1758.48"),
        ("C", 24, 11, "1533.07"),
        ("C", 24, 12, "1623.25"),
    ],
)
def test_sanita_category_track_pay(
    grade: str, track: int, elapsed: int, expected: str
) -> None:
    """Art. 23(9), (14), pp. 29, 31: D 1953.87 x .85/.90; C 1803.61 x .85/.90."""
    result = commercio_run(
        ccnl_id="sanita-privata-aiop-aris",
        level_code=grade,
        contract_type=Apprentice(
            elapsed, track=f"Apprendistato professionalizzante {track} mesi"
        ),
    )
    assert result.period_gross == Decimal(expected)


@pytest.mark.census("sanita-privata-aiop-aris")
@pytest.mark.parametrize(
    ("grade", "reduced", "full"),
    [("A", "1320.71", "1467.45"), ("A2", "1389.92", "1544.35")],
)
@pytest.mark.parametrize("extended", [False, True], ids=["ordinary", "extended"])
def test_category_a_training_ends_at_twelve_months(
    grade: str, reduced: str, full: str, extended: bool
) -> None:
    """Art. 23: 90% of Table 1 up to the training end, then the whole minimum."""
    end = date(2026, 3, 31) if extended else None
    for elapsed, month, expected in (
        (11, 2, reduced),
        (12, 3, reduced if extended else full),
        (13, 4, full),
    ):
        result = commercio_run(
            ccnl_id="sanita-privata-aiop-aris",
            level_code=grade,
            month=month,
            employment_period=EmploymentPeriod(date(2025, 3, 1)),
            contract_type=Apprentice(elapsed, training_ends_on=end),
        )
        assert result.period_gross == Decimal(expected)


@pytest.mark.census("logistica-trasporto-confetra")
def test_logistica_tabella_b() -> None:
    """90%, 95%, then 100%."""
    track = _track("logistica-trasporto-confetra", "profili_artigiani")

    assert [p for _, p in track] == [Decimal("0.90"), Decimal("0.95"), Decimal("1.00")]


def test_artisan_impiegati_by_semester() -> None:
    """Six semesters, then the full pay."""
    track = _track("metalmeccanico-artigianato", "impiegati")

    assert [p for _, p in track] == [
        Decimal(x) for x in ("0.70", "0.75", "0.80", "0.85", "0.90", "1.00")
    ]


@pytest.mark.parametrize(
    "slug",
    [
        "logistica-trasporto-confetra",
        "metalmeccanico-federmeccanica",
    ],
)
def test_part_time_supplementary_rate_is_declared(slug: str) -> None:
    """The higher rate past the yearly limit, or the incidence, stays declared."""
    ccnl = load_ccnl(slug)
    variants = {n.limitation.variant for n in ccnl.coverage.notes if n.limitation}

    assert "part_time_supplementary_rate" in variants
