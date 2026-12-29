"""2014 art. 25 PDF p. 30: later wood impiegato probation exits.

Wood A April 2024 monthly table EUR 1,965.19: an April 10 exit after
February hire earns five more days to the 15th, 1965.19 / 26 * 5 =
EUR 377.92 (at cent rounding). Stone art. 25 bis does not grant this.
"""

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.probation_exit.rules import (
    owed_clause,
    paid_until,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


def test_wood_impiegato_probation_end() -> None:
    """After two months A receives five more days, B after one month."""
    work = load_ccnl(_ID).work_rules
    assert work is not None
    clause = work.subsector_rules["legno"].probation_exit
    assert clause is not None
    assert work.subsector_rules["lapidei"].probation_exit is None
    assert work.probation_exit is None
    early = EmploymentPeriod(
        date(2024, 2, 1), date(2024, 3, 10), probation_until=date(2024, 7, 31)
    )
    later = EmploymentPeriod(
        date(2024, 2, 1), date(2024, 4, 10), probation_until=date(2024, 7, 31)
    )
    assert (
        owed_clause(clause, early, date(2024, 3, 10), "A", WorkerCategory.IMPIEGATO)
        is None
    )
    selected = owed_clause(
        clause, later, date(2024, 4, 10), "A", WorkerCategory.IMPIEGATO
    )
    assert paid_until(
        selected, later, date(2024, 4, 10), WorkerCategory.IMPIEGATO
    ) == date(2024, 4, 15)
    assert (
        owed_clause(clause, later, date(2024, 4, 10), "A", WorkerCategory.OPERAIO)
        is None
    )
    assert (
        owed_clause(clause, early, date(2024, 3, 10), "B", WorkerCategory.IMPIEGATO)
        is clause
    )
