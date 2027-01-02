"""Telecomunicazioni: sick pay of a fixed-term worker and in the probation.

Coordinated text of the CCNL of 11 November 2025, art. 16 c. 8, PDF p. 26: "la
conservazione del posto per i lavoratori assenti con contratto a termine è
limitata a un periodo massimo pari a un quarto della durata del contratto".  A
contract of twelve months, of 30 days each, keeps the job and the company pay
for 90 days: an illness of 2 January 2026 is paid up to 1 April.  Level C1: the
month is 1,988.73, a day 76.49.

DECLARED READING: art. 36 c. 10, p. 96, gives the company pay to the worker
"assunto a tempo indeterminato"; who has a fixed term has it too while the job
is kept.

Art. 36 c. 10, p. 96: the treatment is of the "lavoratore non in prova".  INPS
pays by law whom it insures, in the probation too: operai, and impiegati outside
the industria.  Its list of who is not insured names the "impiegati
dell'industria" and the "quadri (industria e artigianato)" (source in
knowledge/sickness/indemnity/rates.json).  Level B1, 2 to 20 March: 17 days of
65.50 taken off, 1,113.49.  After the three waiting days 16 days at 50%: on a
base of 1,800.00 with its thirteenth, 65.00 a day, 520.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    TaxSector,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    events_pay,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")


@pytest.mark.parametrize(
    ("month", "paid"),
    [
        (3, ["1988.73", "1988.73"]),
        (4, ["1988.73", "76.49"]),
        (5, ["1988.73"]),
    ],
    ids=["within-the-quarter", "one-day-left", "past-the-quarter"],
)
def test_a_fixed_term_worker_is_paid_for_a_quarter_of_the_contract(
    month: int, paid: list[str]
) -> None:
    """The month taken off, then the company pay: whole, one day, none."""
    episode = SicknessEpisode("s", date(2026, 1, 2), date(2026, 6, 30))
    result = run_tlc(
        month,
        period=EmploymentPeriod(date(2026, 1, 1), date(2026, 12, 31)),
        employment={"contract_type": FixedTerm(renewals=0, planned_months=12)},
        employer={"inps_sector": TaxSector.INDUSTRIA},
        events=(episode,),
    )

    assert events_pay(result) == paid


@pytest.mark.parametrize(
    ("sector", "paid"),
    [
        (TaxSector.INDUSTRIA, ["1113.49"]),
        (TaxSector.TERZIARIO, ["1113.49", "520.00"]),
    ],
    ids=["not-insured-in-industria", "insured-in-terziario"],
)
def test_inps_pays_the_clerk_it_insures_in_the_probation(
    sector: TaxSector, paid: list[str]
) -> None:
    """Nothing from the company; INPS by the sector of the employer."""
    base = InpsSicknessBase(Decimal(1800), Decimal(0))
    episode = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 20), inps_base=base)
    result = run_tlc(
        level="B1",
        period=EmploymentPeriod(date(2026, 1, 1), probation_until=date(2026, 6, 30)),
        employer={"inps_sector": sector},
        events=(episode,),
    )

    assert events_pay(result) == paid


def test_inps_pays_the_operaio_the_same_in_and_after_the_probation() -> None:
    """Half of fourteen days of 65.50, 458.50.

    After it the company adds the other half and the three waiting days, 196.50.
    """
    episode = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 20))
    paid = [
        events_pay(
            run_tlc(
                level="B1",
                period=EmploymentPeriod(date(2026, 1, 1), probation_until=until),
                employment={"category": WorkerCategory.OPERAIO},
                employer={"inps_sector": TaxSector.INDUSTRIA},
                events=(episode,),
            )
        )
        for until in (date(2026, 6, 30), date(2026, 2, 28))
    ]

    assert paid == [["1113.49", "458.50"], ["1113.49", "458.50", "458.49", "196.50"]]
