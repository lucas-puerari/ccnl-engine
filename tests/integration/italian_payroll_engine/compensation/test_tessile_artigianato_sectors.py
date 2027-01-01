"""Tessile-moda artigianato: the other sector tables, levels and quadri, June 2026.

Verbale integrativo of 22 July 2024, column from 1 October 2025: calzaturiero
"4 [...] 1.625,95", lavorazioni a mano "6s [...] 2.036,08" (+ 20.66 of art.
119 = 2056.74), pulitintolavanderie "6 [...] 1.926,25", occhialeria "6 [...]
1.977,64".  Chimica level 3 with two bienni: 2 x 12.91 = 25.82 (art. 67).
Art. 68: an administrative apprentice to level 4 in the first semester earns
70% of 1617.92 = 1132.54; the tessile group 1 pays 70% too, so the track is
told apart in the fourth semester (months 18-23): 80% of 1617.92 = 1294.34
against 75% = 1213.44.  Art. 120: chimica level 7 takes 51.60, an absorbable
superminimo of 40 absorbing 25.80; art. 119: the occhialeria quadro on level
6 takes 20.66.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ART = "tessile-moda-artigianato-confartigianato"


def _run(
    level: str,
    subsector: str | None,
    *,
    hired: date = date(2026, 1, 1),
    contract: Apprentice | None = None,
    roles: frozenset[str] = frozenset(),
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_ART,
        level_code=level,
        employment_period=EmploymentPeriod(hired, None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        roles=roles,
        individual_elements=elements,
        contract_type=Permanent() if contract is None else contract,
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=employment,
            employer=EmployerProfile(headcount=Headcount(8), subsector=subsector),
        )
    )


def _sum(result: PeriodResult, prefix: str) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith(prefix)),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("level", "subsector", "base"),
    [
        ("4", "calzaturiero", "1625.95"),
        ("6S", "calzaturiero", "2059.05"),
        ("6S", "lavorazioni_a_mano", "2056.74"),
        ("1", "lavorazioni_a_mano", "1395.65"),
        ("6", "pulitintolavanderie", "1926.25"),
        ("6S", "pulitintolavanderie", "2062.31"),
        ("6", "occhialeria", "1977.64"),
        ("1", "occhialeria", "1453.57"),
        ("6S", None, "2060.57"),
    ],
)
def test_the_table_of_each_sector(level: str, subsector: str | None, base: str) -> None:
    """The minimo of the sector's table, 6S with the 20.66 of art. 119."""
    result = _run(level, subsector)

    (item,) = (i for i in result.pay_items if i.kind == "base_salary_earning")
    assert item.amount == Decimal(base)


@pytest.mark.parametrize(
    ("level", "subsector"),
    [("6S", "chimica"), ("6S", "occhialeria"), ("6S", "ceramica"), ("3", "ceramica")],
)
def test_a_level_the_table_lacks_is_refused(level: str, subsector: str) -> None:
    """No 6s in chimica, occhialeria and ceramica, no 1-6 in ceramica."""
    with pytest.raises(InvalidInputError, match="not in the table") as exc:
        _run(level, subsector)
    assert exc.value.field == "Employment.level_code"


def test_chimica_levels_take_their_own_increments() -> None:
    """Level 3 of chimica after two bienni: 2 x 12.91, not 2 x 8.26."""
    hired = date(2022, 1, 1)

    assert _sum(_run("3", "chimica", hired=hired), "seniority") == Decimal("25.82")
    assert _sum(_run("3", None, hired=hired), "seniority") == Decimal("16.52")


def _apprentice(track: str | None, months: int) -> Apprentice:
    return Apprentice(months_elapsed=months, track=track)


@pytest.mark.parametrize(
    ("track", "months", "base"),
    [
        ("impiegati_amministrativi", 0, "1132.54"),
        ("impiegati_amministrativi", 18, "1294.34"),
        # Art. 68 p. 94: after training, 1,617.92 x 0.9081 / 0.9416 = 1,560.36.
        ("impiegati_amministrativi", 36, "1560.36"),
        (None, 18, "1213.44"),
    ],
)
def test_the_administrative_track_is_paid_when_named(
    track: str | None, months: int, base: str
) -> None:
    """Level 4 tessile: 70, 70, 75, 80, 85, 90% named, the group otherwise."""
    result = _run("4", None, contract=_apprentice(track, months))

    assert _sum(result, "base_salary") == Decimal(base)


@pytest.mark.parametrize(
    ("level", "subsector", "base"),
    [("5", "chimica", "1474.42"), ("C", "ceramica", "1351.00")],
)
def test_the_administrative_track_in_every_sector(
    level: str, subsector: str, base: str
) -> None:
    """Fourth semester at 80%: chimica 5 of 1843.02, ceramica C of 1688.75."""
    result = _run(
        level, subsector, contract=_apprentice("impiegati_amministrativi", 18)
    )

    assert _sum(result, "base_salary") == Decimal(base)


def test_a_named_track_must_cover_the_level() -> None:
    """Level 1 is not open to apprenticeship."""
    with pytest.raises(OutOfScopeError):
        _run("1", None, contract=_apprentice("impiegati_amministrativi", 0))


def test_the_chimica_quadri_allowance_absorbs_half_of_the_superminimo() -> None:
    """51.60 on level 7; a superminimo of 40 gives 25.80 of it, keeps 14.20."""
    superminimo = IndividualElement(
        code="superminimo",
        monthly=Decimal(40),
        absorbable=True,
        as_of=date(2026, 1, 1),
    )

    plain = _run("7", "chimica")
    absorbed = _run("7", "chimica", elements=(superminimo,))

    assert _sum(plain, "allowance_IND_FUNZIONE_QUADRI_CHIMICA") == Decimal("51.60")
    assert plain.period_gross - _sum(plain, "allowance") == Decimal("2192.96")
    assert absorbed.period_gross - plain.period_gross == Decimal("14.20")


def test_the_occhialeria_quadro_on_level_6_takes_the_art_119_allowance() -> None:
    """20.66 to the quadro, nothing to the impiegato of the same level."""
    quadro = _run("6", "occhialeria", roles=frozenset({"quadro"}))
    impiegato = _run("6", "occhialeria")

    assert _sum(quadro, "allowance_IND_FUNZIONE_QUADRI_OCCHIALERIA") == Decimal("20.66")
    assert quadro.period_gross - impiegato.period_gross == Decimal("20.66")
