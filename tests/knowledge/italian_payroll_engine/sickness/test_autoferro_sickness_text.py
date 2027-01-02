"""Autoferrotranvieri: sick pay of permanent, fixed-term, trainee, auxiliary staff.

Accordo of 28 November 2015 (CNEL deposit 1567).  All. 3, pp. 68-70: permanent
staff have the whole pay for 180 days and half up to 540; a serious illness is
paid "nella misura del 100% per i primi 18 mesi e senza retribuzione per gli
ulteriori dodici mesi"; "per i contratti a tempo determinato valgono le norme
di legge" (art. 3 c. 9).  Art. 22 c. 11, p. 39: an apprentice has "50% [...] per
i primi 3 giorni".  Allegato A of 2000, arts. 7 and 8 (kept by All. 3 art. 1
c. 5 and art. 3 c. 10): the auxiliary staff have 100% for three days, 75% from
the 4th to the 20th and 100% after.

September 2026: 30 days, 26 of them payable.  The first three days of a sick
month are 1, 2 and 3 September.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import Apprentice, FixedTerm, WorkerCategory
from tests.knowledge.italian_payroll_engine.autoferro_cases import paid, run

pytestmark = pytest.mark.census("autoferrotranvieri-internavigatori")

_PARTS = ("_abs", "_inps", "_crnz", "_intg")
_END = date(2026, 9, 30)


def _sick(since: date, *, serious: bool = False, **worker: object) -> list[Decimal]:
    """Run a sick September 2026.

    Returns:
        The absence, the INPS indemnity, the waiting days and the top-up.
    """
    episode = SicknessEpisode("s", since, _END, serious_illness=serious)
    result = run(episode, **worker)  # type: ignore[arg-type]
    return [sum(paid(result, f"_evt0{p}"), Decimal(0)) for p in _PARTS]


@pytest.mark.parametrize(
    ("since", "serious", "top_up"),
    [
        (date(2026, 1, 1), False, "1014.80"),
        (date(2026, 1, 1), True, "2046.12"),
        (date(2025, 2, 1), True, "0"),
    ],
    ids=["month-9", "month-9-serious", "month-20-serious"],
)
def test_a_long_illness(since: date, serious: bool, top_up: str) -> None:
    """Parametro 175 and three scatti: 1,965.57 + 80.55 = 2,046.12 a month.

    All. 3 art. 1 c. 7 and art. 4, pp. 69-70: half the reference pay
    after day 180, (2,046.12 - 16.53) / 2 = 1,014.80. Serious illness keeps
    the whole pay to day 540 and nothing from day 541 (26 July 2026).
    """
    amounts = _sick(since, serious=serious)

    assert amounts == [Decimal("2046.12"), Decimal(0), Decimal(0), Decimal(top_up)]


@pytest.mark.parametrize(
    ("dependants", "top_up", "asked"),
    [(None, "1014.80", True), (2, "1014.80", False), (3, "1353.06", False)],
    ids=["unstated", "two", "three"],
)
@pytest.mark.parametrize("subsector", [None, "anav"], ids=["ordinary", "anav"])
def test_two_thirds_with_more_than_two_dependants(
    dependants: int | None, top_up: str, *, asked: bool, subsector: str | None
) -> None:
    """All. 3 art. 1 c. 7 pp. 69-70; All. 4 art. 1 c. 5 p. 78: "due terzi".

    The reference pay omits mensa: 2,046.12 - 16.53 = 2,029.59. In month 9
    the half is 1,014.80 (1,014.795 rounded), and two thirds are 1,353.06.
    The ordinary deduction still includes mensa, 2,046.12 in both cases.
    """
    episode = SicknessEpisode("s", date(2026, 1, 1), _END, dependants=dependants)
    result = run(
        episode, employer=EmployerProfile(headcount=Headcount(80), subsector=subsector)
    )
    notices = [
        i.blocks for i in result.issues if i.code == "sickness_dependants_unstated"
    ]

    assert paid(result, "_evt0_abs") == [Decimal("2046.12")]
    assert paid(result, "_evt0_intg") == [Decimal(top_up)]
    assert notices == ([False] if asked else [])


@pytest.mark.parametrize(
    ("category", "amounts"),
    [
        (WorkerCategory.OPERAIO, ["2046.12", "1023.01", "236.09", "787.02"]),
        (WorkerCategory.IMPIEGATO, ["2046.12", "0", "236.09", "1810.03"]),
    ],
    ids=["operaio", "impiegato"],
)
def test_a_month_of_illness_has_the_whole_pay(
    category: WorkerCategory, amounts: list[str]
) -> None:
    """All. 3 art. 1 c. 5 (p. 68) and All. 4 art. 3 c. 5 (p. 79): 100%.

    The employer pays the difference from INPS ("le integrano per differenza"):
    a day is 2,046.12 / 26 = 78.6969; three waiting days 236.09; INPS 50% of 14
    payable days and 2/3 of 9, thirteen days, 1,023.01 rounded by the day; the
    rest to 2,046.12 is 787.02.  A clerk has no INPS: the employer pays it all.
    """
    found = _sick(date(2026, 9, 1), category=category)

    assert found == [Decimal(a) for a in amounts]
    assert sum(found[1:]) == found[0]


def test_a_fixed_term_operaio_has_the_indemnity_of_the_law() -> None:
    """INPS alone: 78.70 a day, 50% for 14 payable days and 2/3 for 9."""
    permanent = _sick(date(2026, 9, 1))
    fixed = _sick(date(2026, 9, 1), contract_type=FixedTerm(planned_months=24))

    assert permanent[2] == Decimal("236.09")
    assert fixed == [permanent[0], permanent[1], Decimal(0), Decimal(0)]


@pytest.mark.parametrize("category", [WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO])
@pytest.mark.parametrize(
    ("since", "total"),
    [(date(2026, 9, 1), "2046.12"), (date(2026, 8, 1), "1023.06")],
    ids=["first-month", "second-month"],
)
def test_a_fixed_term_clerk_has_the_pay_of_the_1924_law(
    category: WorkerCategory, since: date, total: str
) -> None:
    """R.D.L. 1825/1924 art. 6: whole pay for a month, half for the next two.

    INPS does not insure the clerks of the sector.  From 1 August the whole of
    September is past day 30 (half: 1,023.06).
    """
    amounts = _sick(
        since, category=category, contract_type=FixedTerm(planned_months=24)
    )

    assert amounts[1] == Decimal(0)
    assert amounts[2] + amounts[3] == Decimal(total)


def test_an_apprentice_has_half_the_pay_of_the_waiting_days() -> None:
    """Parametro 140: half the three days, then the whole pay.

    1,677.65 x 3 / 26 = 193.58 and, of the three scatti, 64.38 x 3 / 26 = 7.43:
    half of 201.01 is 100.51 (100.505); without the clause the whole 201.01.
    """
    amounts = _sick(
        date(2026, 9, 1), level="140", contract_type=Apprentice(months_elapsed=10)
    )

    assert amounts[0] == Decimal("1742.03")
    assert amounts[2] == Decimal("100.51")
    assert sum(amounts[1:]) == Decimal("1641.53")


@pytest.mark.parametrize(
    ("headcount", "top_up"), [(25, "0"), (26, "670.04")], ids=["small", "large"]
)
def test_apprentice_sick_pay_at_the_employer_size_boundary(
    headcount: int, top_up: str
) -> None:
    """2015 art. 22 c. 11, p. 39: below 26, "equivalente a quello erogato dall'INPS".

    At parametro 140, 1,742.03 / 26 times (14 x 0.50 + 9 x 0.6666) gives
    870.98 of INPS. Waiting days remain (1,677.65 + 64.38) x 3 / 26 at half
    on the rounded quota, 100.51. At 26 the top-up is 1,742.03 - 201.01 -
    870.98 = 670.04; below 26 the worker instead receives 971.49 in total.
    """
    amounts = _sick(
        date(2026, 9, 1),
        level="140",
        contract_type=Apprentice(months_elapsed=10),
        employer=EmployerProfile(headcount=Headcount(headcount)),
    )

    assert amounts == list(map(Decimal, ("1742.03", "870.98", "100.51", top_up)))


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
def test_the_auxiliary_staff_have_75_per_cent_from_day_4_to_20(
    category: WorkerCategory,
) -> None:
    """100%, 75% and 100%, whoever pays them.

    Parametro 154: 1,790.40 + 70.80 = 1,861.20, over 26 = 71.5846 a day.  Three
    days whole, 14 at 75% (the 4th to the 20th less three Sundays) and nine
    whole are 22.5 days: 1,610.65, INPS included; without this rule 1,861.20.
    """
    amounts = _sick(date(2026, 9, 1), level="154", category=category)

    assert sum(amounts[1:]) == Decimal("1610.65")


def test_an_auxiliary_apprentice_has_the_indemnity_alone() -> None:
    """Allegato A art. 7: the employer owes an apprentice no top-up."""
    amounts = _sick(
        date(2026, 9, 1), level="151", contract_type=Apprentice(months_elapsed=10)
    )

    assert amounts[2:] == [Decimal(0), Decimal(0)]


def test_the_injury_of_the_auxiliary_staff() -> None:
    """Allegato A art. 8: 60%, then 90% and 100% of the net day.

    Parametro 151: 1,835.67 / 26 = 70.6027.  Three waiting days x 60% = 127.09.
    Then 14 days at 90% and 8 whole, 70.6027 x 20.6 = 1,454.41, less the INAIL
    indemnity 1,835.67 x 14 / 12 / 30 x 60% x 26 = 1,113.64 taken to the gross
    of the 9.35667% of contributions, 1,228.59: 225.82.
    """
    result = run(WorkInjuryEvent(date(2026, 9, 1), _END), level="151")

    assert paid(result, "_evt0_crnz") == [Decimal("127.09")]
    assert paid(result, "_evt0_intg") == [Decimal("225.82")]
