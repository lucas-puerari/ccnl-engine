"""Area comunicazione art. 38 bis: the fixed term of reinsertion.

Signed text of 27 February 2018, PDF p. 40.

- "durata non superiore ai 24 mesi comprensivi di eventuale proroghe e rinnovi";
- "prima metà del periodo: inferiore di due livelli rispetto a quello spettante per
  le mansioni", "seconda metà del periodo: inferiore di un livello";
- the job is kept "fino a 120 giorni nel caso di rapporto di lavoro fino a 12 mesi e
  fino a 150 giorni nel caso di rapporto di lavoro di durata fino a 24 mesi".

March 2026: level 4 has 1,808.56, 5bis 1,654.35, 5 1,581.74, 6 1,489.48.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.errors import (
    InvalidInputError,
    MissingRequiredFactError,
    UnknownLevelError,
)
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.comunicazione_cases import (
    CCNL_ID,
    artisan,
    issues,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_RUN = "_2026-03-regular"
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _term(
    months: int | None = 12, ends: date | None = None, *, entry: bool = True
) -> FixedTerm:
    return FixedTerm(
        renewals=0, planned_months=months, term_ends_on=ends, entry_pay=entry
    )


def _pay(level: str, hired: date, contract: FixedTerm) -> Decimal:
    category = WorkerCategory.QUADRO if level == "1A" else _O
    result = artisan(
        level=level, hired=hired, contract_type=contract, category=category
    )
    return paid(result, f"base_salary{_RUN}")


@pytest.mark.parametrize(
    ("level", "first", "second"),
    [
        ("1A", "2078.20", "2215.27"),
        ("4", "1581.74", "1654.35"),
        ("5", "1489.48", "1489.48"),
        ("6", "1489.48", "1489.48"),
    ],
)
def test_the_two_halves_of_the_term(level: str, first: str, second: str) -> None:
    """Two levels below, then one; level 6 has none below it."""
    started, later = date(2026, 1, 1), date(2025, 9, 1)

    assert _pay(level, started, _term()) == Decimal(first)
    assert _pay(level, later, _term()) == Decimal(second)


@pytest.mark.parametrize(
    ("hired", "contract", "pay"),
    [
        pytest.param(date(2025, 9, 2), _term(), "1654.35", id="up-after-a-sunday"),
        pytest.param(date(2025, 9, 3), _term(), "1651.05", id="up-on-the-third"),
        pytest.param(date(2025, 9, 16), _term(), "1621.34", id="up-on-the-sixteenth"),
        pytest.param(date(2025, 8, 16), _term(15), "1621.34", id="seven-of-fifteen"),
        pytest.param(
            date(2025, 8, 1),
            _term(12, date(2027, 1, 31)),
            "1654.35",
            id="extended-in-the-second-half",
        ),
        pytest.param(date(2025, 8, 1), _term(18), "1581.74", id="eighteen-from-start"),
        pytest.param(date(2024, 12, 1), _term(12), "1654.35", id="past-the-term"),
        pytest.param(date(2025, 9, 16), _term(entry=False), "1808.56", id="ordinary"),
    ],
)
def test_the_day_the_level_goes_up(hired: date, contract: FixedTerm, pay: str) -> None:
    """The month is split on the day; an extension moves nobody back down."""
    assert _pay("4", hired, contract) == Decimal(pay)


@pytest.mark.parametrize("contract", [_term(25), _term(12, date(2028, 1, 1))])
def test_no_term_above_two_years(contract: FixedTerm) -> None:
    """24 months at most, extensions included: 31 December 2027 for this hire."""
    with pytest.raises(InvalidInputError, match="24 months at most"):
        _pay("4", date(2026, 1, 1), contract)
    assert _pay("4", date(2026, 1, 1), _term(24, date(2027, 12, 31))) == Decimal(
        "1581.74"
    )


def test_a_level_the_agreement_does_not_have() -> None:
    """The level of the duties is checked before the lower one is looked for."""
    with pytest.raises(UnknownLevelError, match="9Z"):
        _pay("9Z", date(2026, 1, 1), _term())


def test_the_length_is_asked() -> None:
    """Without the agreed months the half is not known."""
    with pytest.raises(MissingRequiredFactError, match="depends on its length"):
        _pay("4", date(2026, 1, 1), _term(None))


def test_the_month_the_level_goes_up_is_no_promotion() -> None:
    """The increments of a stated service are of the level of each day.

    Two increments: 22.72 at level 5 on 10 of the 22 days, 23.76 at level 5bis on 12.
    The TFR base is the pay of the month.
    """
    result = artisan(
        hired=date(2025, 9, 16),
        contract_type=_term(),
        seniority=SeniorityFact.since(
            date(2021, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )

    assert paid(result, f"seniority{_RUN}") == Decimal("23.29")
    assert result.period_gross == Decimal("1644.63")
    assert paid(result, f"tfr{_RUN}") == Decimal("113.59")


def test_no_increment_matures_within_the_term() -> None:
    """The first biennium ends with the longest term."""
    result = artisan(hired=date(2024, 4, 1), contract_type=_term(24))

    assert paid(result, f"seniority{_RUN}") == 0


def test_the_year_is_the_one_of_a_stated_change_of_level() -> None:
    """Hired on 16 June 2026 for a year: level 5, then 5bis from 16 December.

    The thirteenth is of the level of December, six ratei: 1,690.95 / 2.
    """
    worker = replace(
        commercio_l4(),
        ccnl_id=CCNL_ID,
        level_code="4",
        category=_O,
        employment_period=EmploymentPeriod(date(2026, 6, 16)),
        contract_type=_term(12, date(2027, 6, 15)),
        seniority=None,
    )
    plain = replace(
        worker, level_code="5", contract_type=_term(12, date(2027, 6, 15), entry=False)
    )
    change = EmploymentChange(date(2026, 12, 16), level_code="5bis")
    engine = PayrollEngine.bundled()

    placed = engine.calculate_competence_year(year(worker)).period_results
    stated = engine.calculate_competence_year(
        replace(year(plain), employment_changes=(change,))
    ).period_results

    assert [r.period_gross for r in placed] == [r.period_gross for r in stated]
    assert placed[-1].period_gross == Decimal("845.47")


@pytest.mark.parametrize(
    ("category", "months", "days", "lost", "past"),
    [
        (_O, 12, 120, "0", False),
        (_O, 12, 121, "21.21", True),
        (_O, 24, 150, "0", False),
        (_O, 24, 151, "20.28", True),
        (_I, 12, 120, "0", False),
        (_I, 12, 121, "63.63", True),
        (_I, 24, 150, "0", False),
        (_I, 24, 151, "60.83", True),
    ],
)
def test_the_sick_days_the_job_is_kept_for(
    category: WorkerCategory, months: int, days: int, lost: str, *, past: bool
) -> None:
    """Past the 120th or the 150th day the firm pays nothing more.

    Hired in August 2025: a term of 12 months is in its second half, one of 24 in
    its first.  INPS pays the operai two thirds.  The day over is one of the 17 paid
    by twenty-sixths: 63.63 of 1,654.35, 60.83 of 1,581.74 (a third for an operaio).
    """
    end = date(2026, 3, 20)
    base = InpsSicknessBase(Decimal("1581.74"), Decimal(0))
    episode = SicknessEpisode("s", end - timedelta(days=days - 1), end, inps_base=base)

    result = artisan(
        episode, category=category, hired=date(2025, 8, 1), contract_type=_term(months)
    )

    top_up = paid(result, "_evt0_intg") + paid(result, "_evt0_inps")
    assert paid(result, "_abs") - top_up == Decimal(lost)
    assert ("sickness_beyond_comporto" in issues(result)) is past


@pytest.mark.parametrize("category", [_O, _I])
def test_ninety_days_more_for_a_disabled_worker(category: WorkerCategory) -> None:
    """Renewal of 2024, p. 17: 210 days in a term of twelve months."""
    end = date(2026, 3, 20)
    base = InpsSicknessBase(Decimal("1581.74"), Decimal(0))

    found = [
        "sickness_beyond_comporto"
        in issues(
            artisan(
                SicknessEpisode(
                    "s", end - timedelta(days=days - 1), end, inps_base=base
                ),
                category=category,
                hired=date(2025, 8, 1),
                contract_type=_term(),
                roles=frozenset({"certified_disability"}),
            )
        )
        for days in (210, 211)
    ]

    assert found == [False, True]
