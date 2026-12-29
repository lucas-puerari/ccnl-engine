"""The early end of a fixed term in the balneari and the alberghi diurni.

CCNL Pubblici esercizi of 8 February 2018 (PDF pp. 165-166 and 173, page
images).  Arts. 241 c. 1 and 255 c. 1, "Cessazione anticipata dell'attività":
the employer who "per giusta causa, sia costretto a chiudere anticipatamente
l'esercizio o a ridurre il personale" owes "un indennizzo pari alla metà della
retribuzione che essi avrebbero dovuto percepire".  Arts. 242 c. 1 and 256
c. 1, "Risoluzione anticipata del contratto a termine": an unjustified end
owes the pay "dalla data di risoluzione fino al termine stabilito".  Unlike
arts. 96 and 97, no heading reads "in aziende di stagione".

A level 4 hired on 1 June 2026 to 30 September, dismissed on 15 August by an
ordinary business: 1,692.69 x 14 / 12 = 1,974.805 for 1.5 months.

- Unjustified: 2,962.2075, EUR 2,962.21.
- Early closure: half, 1,481.10375, EUR 1,481.10; nothing in the other
  businesses of the CCNL, where art. 96 asks for a seasonal one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)
_ENDED = date(2026, 8, 15)


def _indemnity(subsector: str | None, *, just_cause: bool) -> list[Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 8),
            payment_date=date(2026, 8, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm(renewals=0, term_ends_on=date(2026, 9, 30)),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    _ENDED,
                    TerminationCause.DISMISSAL,
                    just_cause,
                    dismissal_ground=DismissalGround.CLOSURE if just_cause else None,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                subsector=subsector,
                options={"seasonal_business": "ordinary"},
            ),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ENDED),)),
        )
    )
    return [i.amount for i in result.pay_items if i.kind == "fixed_term_indemnity_item"]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("subsector", "expected"),
    [
        ("stabilimenti_balneari", ["1481.10"]),
        ("stabilimenti_balneari_terza_quarta_categoria", ["1478.16"]),
        ("alberghi_diurni", ["1481.10"]),
        (None, []),
    ],
    ids=["balneari", "balneari-low-category", "alberghi-diurni", "other-business"],
)
def test_an_early_closure_owes_half_of_the_pay_left(
    subsector: str | None, expected: list[str]
) -> None:
    """Arts. 241 and 255 c. 1; the low category on 1,689.33, 1,478.16."""
    paid = _indemnity(subsector, just_cause=True)

    assert paid == [Decimal(e) for e in expected]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("subsector", "expected"),
    [("stabilimenti_balneari", "2962.21"), ("alberghi_diurni", "2962.21")],
    ids=["balneari", "alberghi-diurni"],
)
def test_an_unjustified_early_end_owes_the_pay_left(
    subsector: str, expected: str
) -> None:
    """Arts. 242 and 256 c. 1, on any fixed term."""
    assert _indemnity(subsector, just_cause=False) == [Decimal(expected)]
