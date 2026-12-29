"""UNEBA: the minimi, the increments and what the job adds to the month.

CCNL 2023-2025, the text UNEBA publishes (sha256 5d70e03494dc0a1c...), PDF pages.

- Art. 43 (p. 52): Tabella A from 1 October 2024, 1 July 2025 and 1 March 2026.
- Art. 48 (p. 57): "scatti triennali", ten at most.  "per il periodo 01.06.2020
  - 31.12.2022 è stata sospesa l'anzianità", "con esclusione del personale
  neoassunto" of the old art. 80: "tutti gli assunti dopo la sottoscrizione" of
  the CCNL 2017-2019 (sha256 c3e95f87c3de20b0...), 14 February 2020.
- Art. 43 (p. 53): 100.00 a month to the quadri, "un salario accessorio di €
  50,00 mensili lorde per 14 mensilità" for a coordination given in writing;
  "Eventuali erogazioni in atto allo stesso titolo assorbiranno" it.
- Art. 23 (p. 41): "€ 0,50 per ogni giornata di effettivo lavoro di assistenza
  domiciliare" to who is hired "a far data dalla sottoscrizione": the clause is
  the one of the CCNL 2017-2019, so from 14 February 2020 (declared reading).
- Art. 43 (p. 54): the ERMT each institution already pays stays due.
- Art. 45 (p. 56): twelfths, "Le frazioni di mese pari o superiori ai 15 giorni"
  whole; art. 46: the 14th on "i dodici mesi precedenti il 1° luglio".
- Art. 80 (p. 85): from 1 February 2025 the 14th is whole for every worker.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    SecondLevelAgreement,
    SecondLevelElement,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("uneba-uneba")

_CCNL, _HIRED = "uneba-uneba", date(2024, 3, 1)

#: Level, minimo of October 2024, July 2025 and March 2026, one increment.
_TABLE = [
    ("Q", "1957.15", "2023.82", "2057.15", "34.09"),
    ("1", "1840.65", "1903.35", "1934.70", "32.54"),
    ("2", "1735.81", "1794.93", "1824.49", "30.99"),
    ("3S", "1607.64", "1662.40", "1689.78", "29.95"),
    ("3", "1549.40", "1602.17", "1628.56", "28.92"),
    ("4S", "1467.86", "1517.86", "1542.86", "28.41"),
    ("4", "1421.27", "1469.69", "1493.89", "27.89"),
    ("5S", "1397.99", "1445.61", "1469.42", "27.37"),
    ("5", "1363.01", "1409.44", "1432.66", "26.86"),
    ("6S", "1328.08", "1373.32", "1395.94", "26.34"),
    ("6", "1293.12", "1337.17", "1359.20", "25.82"),
]
_LEVELS = [row[0] for row in _TABLE]


def _run(
    level: str = "4S",
    hired: date = _HIRED,
    *,
    month: int = 3,
    run: PayrollRun | None = None,
    employer: EmployerProfile | None = None,
    facts: PeriodFacts | None = None,
    **worker: object,
) -> PeriodResult:
    fields: dict[str, object] = {
        "ccnl_id": _CCNL,
        "level_code": level,
        "employment_period": EmploymentPeriod(hired),
    }
    return commercio_run(
        month=month, run=run, employer=employer, facts=facts, **(fields | worker)
    )


@pytest.mark.parametrize(
    ("level", "october", "july", "march", "_scatto"), _TABLE, ids=_LEVELS
)
def test_the_three_tranches_of_the_minimo(
    level: str, october: str, july: str, march: str, _scatto: str
) -> None:
    """Each column holds from the first day of its month."""
    (rule,) = (lv for lv in load_ccnl(_CCNL).levels if lv.code == level)

    assert rule.base_salary.value_at(date(2025, 6, 30)) == Decimal(october)
    assert rule.base_salary.value_at(date(2026, 2, 28)) == Decimal(july)
    assert amounts(_run(level, month=2), "base_salary") == [Decimal(july)]
    assert amounts(_run(level), "base_salary") == [Decimal(march)]


@pytest.mark.parametrize(
    ("level", "_october", "_july", "_march", "scatto"), _TABLE, ids=_LEVELS
)
def test_the_amount_of_an_increment(
    level: str, _october: str, _july: str, _march: str, scatto: str
) -> None:
    """Hired on 1 March 2023: 36 months, one increment from March 2026."""
    hired = date(2023, 3, 1)

    assert amounts(_run(level, hired), "seniority") == [Decimal(scatto)]
    assert amounts(_run(level, hired, month=2), "seniority") == []


@pytest.mark.parametrize(
    ("hired", "months", "increments"),
    [
        (date(2017, 1, 1), 110 - 31, 2),
        (date(2020, 2, 14), 72 - 31, 1),
        (date(2020, 2, 15), 72, 2),
        (date(2021, 3, 1), 60, 1),
        (date(1985, 1, 1), 494 - 31, 10),
    ],
    ids=["old-hire", "last-day", "day-after", "of-the-tep", "maximum"],
)
def test_the_suspension_of_the_increments(
    hired: date, months: int, increments: int
) -> None:
    """31 months out for who was hired by 14 February 2020, 4S in March 2026."""
    assert min(months // 36, 10) == increments
    assert amounts(_run(hired=hired), "seniority") == [Decimal("28.41") * increments]


def test_the_quadri_allowance() -> None:
    """2,057.15 and 100.00, in the 14th too."""
    assert _run("Q").period_gross == Decimal("2157.15")
    fourteenth = _run("Q", month=6, run=PayrollRun.fourteenth(2026, 6))
    assert fourteenth.period_gross == Decimal("2157.15")


@pytest.mark.parametrize(
    ("paid", "allowance"), [(None, "50.00"), ("41.32", "8.68"), ("60.00", "0.00")]
)
def test_the_coordination_allowance(paid: str | None, allowance: str) -> None:
    """An amount already paid for the same title absorbs it up to its own."""
    in_place = (
        ()
        if paid is None
        else (IndividualElement(code="coordinamento_in_atto", monthly=Decimal(paid)),)
    )
    role = frozenset({"coordinatore"})
    result = _run(roles=role, individual_elements=in_place)

    assert sum(amounts(result, "allowance_COORDINAMENTO_2026")) == Decimal(allowance)
    assert result.period_gross == Decimal("1542.86") + max(
        Decimal(50), Decimal(paid or 0)
    )


def test_the_coordination_allowance_is_in_the_14th_and_the_tfr() -> None:
    """1,592.86 in June; the quota rises by 50 / 13.5 less 0.50%, 3.45."""
    role = frozenset({"coordinatore"})
    fourteenth = _run(roles=role, month=6, run=PayrollRun.fourteenth(2026, 6))

    assert fourteenth.period_gross == Decimal("1592.86")
    assert tfr_quota(_run(roles=role)) - tfr_quota(_run()) == Decimal("3.45")


@pytest.mark.parametrize(
    ("hired", "allowance"),
    [(date(2020, 2, 13), []), (date(2020, 2, 14), [Decimal("11.00")])],
)
def test_the_home_care_allowance_is_of_the_later_hires(
    hired: date, allowance: list[Decimal]
) -> None:
    """Twenty-two days of home care at 0.50."""
    result = _run(
        hired=hired,
        roles=frozenset({"assistenza_domiciliare"}),
        facts=PeriodFacts(presence_days=22),
    )

    assert amounts(result, "allowance_FLESSIBILITA") == allowance


def test_the_days_of_home_care_must_be_stated() -> None:
    """Without the days the run names them; without the roles it is a notice."""
    unknown = _run(roles=frozenset({"assistenza_domiciliare"}))
    unstated = _run(roles=None)

    assert "presence_days_unknown" in {i.code for i in unknown.issues}
    (notice,) = (i for i in unstated.issues if i.code == "uncommon_role_unstated")
    assert not notice.blocks
    assert "assistenza_domiciliare (FLESSIBILITA_DOMICILIARE, 0.50 a day)" in (
        notice.message
    )


def test_the_territorial_element_each_institution_pays() -> None:
    """An ERMT of 20.00 beside the minimo, in the 14th too."""
    employer = EmployerProfile(
        headcount=Headcount(20),
        second_level_elements=(
            SecondLevelElement(
                code="ermt",
                monthly=Decimal(20),
                agreement=SecondLevelAgreement.TERRITORIAL,
                valid_from=date(2024, 10, 1),
            ),
        ),
    )
    fourteenth = PayrollRun.fourteenth(2026, 6)

    assert _run(employer=employer).period_gross == Decimal("1562.86")
    assert _run(employer=employer, month=6, run=fourteenth).period_gross == Decimal(
        "1562.86"
    )


@pytest.mark.parametrize(
    ("hired", "twelfths"),
    [(date(2024, 3, 1), 12), (date(2026, 5, 17), 8), (date(2026, 5, 18), 7)],
    ids=["whole-year", "fifteen-days", "fourteen-days"],
)
def test_the_thirteenth_by_twelfths(hired: date, twelfths: int) -> None:
    """Fifteen days of May are a whole month: 1,542.86 / 12 each."""
    result = _run(hired=hired, month=12, run=PayrollRun.thirteenth(2026, 12))
    due = Decimal("1542.86") * twelfths / 12

    assert abs(result.period_gross - due) < Decimal("0.01")


@pytest.mark.parametrize(
    ("hired", "pay"),
    [(date(2025, 3, 1), "1542.86"), (date(2026, 3, 1), "514.29")],
    ids=["hired-in-the-tep", "four-months"],
)
def test_the_fourteenth_is_whole_from_february_2025(hired: date, pay: str) -> None:
    """The TEP paid 20% of it in the first year; four twelfths from March."""
    result = _run(hired=hired, month=6, run=PayrollRun.fourteenth(2026, 6))

    assert result.period_gross == Decimal(pay)


@pytest.mark.parametrize(
    ("prior", "pay"),
    [(None, "1571.27"), ("500", "1071.27"), ("2000", "0")],
    ids=["unstated", "part", "whole"],
)
def test_the_pay_beyond_the_thirteenth_is_taken_off_the_14th(
    prior: str | None, pay: str
) -> None:
    """In service at the entry of the contract, with an increment: "la differenza"."""
    result = _run(
        hired=date(2022, 9, 1),
        month=6,
        run=PayrollRun.fourteenth(2026, 6),
        prior_extra_month_amount=None if prior is None else Decimal(prior),
    )

    assert result.period_gross == Decimal(pay)
