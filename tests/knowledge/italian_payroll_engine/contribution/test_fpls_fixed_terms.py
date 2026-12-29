"""FPLS fixed terms: the discontinuity regime and the sickness ceiling.

D.Lgs. 175/2023 art. 7 and INPS circ. 56/2024 pp. 3-8: the employer of a
fixed-term FPLS worker owes the IDIS of 1% and the additional NASpI at
1.10% in place of 1.40%, both without the massimale; the renewal increase
of 0.5 points stays and a c. 29 exclusion removes the NASpI only.  By
maintainer decision of 2026-12-06 every fixed term of Cinema audiovisivi
and of the two Radiotelevisive sectors owes it (the circular's code list
excludes only racecourses, gaming, betting and sport).  Permanent workers
keep their rates (p. 7).

INPS circ. 6/2026 p. 11: the sickness (2.22%) and maternity (0.46%)
contributions of a fixed term fall on 120 euro a day; by maintainer
decision of 2026-12-06 the run charges the net of the recovery, on 120 x
26 x (employed days / calendar days of the month), each credit to cents.

20 employees, one contribution at the whole rate (worker 9.75667%,
employer 30.11333%, fixed term + 1% + 1.10%):

* Cinema level 4, November, base 1,939: permanent 1939 x 39.87% = 773.08,
  employer 773.08 - 189.18 = 583.90; fixed term 1939 x 41.97% = 813.80,
  employer 624.62; one renewal (+ 1.60%) 1939 x 42.47% = 823.49, employer
  634.31; seasonal (IDIS only) 1939 x 40.87% = 792.47, employer 603.29.
* Superminimo 1,500, November, base 3,554 above 120 x 26 = 3,120: 1491.61
  - 346.75 = 1144.86, less 434 x 2.22% = 9.63 and 434 x 0.46% = 2.00:
  1133.23 (permanent 1416.98 - 346.75 = 1070.23).
* The same hired on 16 November, base 1,650: 26 x 15/30 = 13 days, ceiling
  1,560; 692.51 - 160.99 = 531.52, less 90 x 2.22% = 2.00 and 90 x 0.46% =
  0.41: 529.11 (permanent 657.86 - 160.99 = 496.87).
* Its thirteenth paid in December, base 3,300, 26 days, ceiling 3,120:
  1385.01 - 321.97 = 1063.04, less 180 x 2.22% = 4.00 and 180 x 0.46% =
  0.83: 1058.21 (permanent 1315.71 - 321.97 = 993.74).
* Radiofonico level 3, base 1,601: permanent 638.32 - 156.20 = 482.12;
  fixed term 671.94 - 156.20 = 515.74.
* Televisivo level 3, base 1,681: permanent 670.21 - 164.01 = 506.20;
  fixed term 705.52 - 164.01 = 541.51.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)

_CINEMA = "cinema-audiovisivi-industria"
_CLOSED = frozenset({"fpls_fixed_term_rates", "fpls_fixed_term_minor_ceiling"})
_OPERAIO = WorkerCategory.OPERAIO
_IMPIEGATO = WorkerCategory.IMPIEGATO
_NOVEMBER = PayrollRun.regular(2026, 11)


@dataclass(frozen=True)
class _Case:
    ccnl_id: str = _CINEMA
    level: str = "4"
    category: WorkerCategory | None = _IMPIEGATO
    subsector: str | None = "produzione"
    superminimo: int = 0
    hired_on: date = date(2026, 1, 1)
    run: PayrollRun = _NOVEMBER
    payment_date: date = date(2026, 11, 27)


def _run(
    case: _Case, contract: FixedTerm | Permanent
) -> tuple[Decimal | None, Decimal | None, frozenset[str]]:
    fixed = isinstance(contract, FixedTerm)
    elements = (
        (IndividualElement("superminimo", Decimal(case.superminimo)),)
        if case.superminimo
        else ()
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=case.run,
            payment_date=case.payment_date,
            employment=Employment(
                ccnl_id=case.ccnl_id,
                level_code=case.level,
                contract_type=contract,
                category=case.category,
                individual_elements=elements,
                employment_period=EmploymentPeriod(
                    case.hired_on, date(2026, 12, 31) if fixed else None
                ),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=case.subsector),
        )
    )
    decisions = {d.capability: d for d in result.decisions}
    return (
        decisions["inps_employer"].amount,
        decisions["inps_employee"].amount,
        frozenset(lim.variant for lim in result.limitations),
    )


def _fixed(
    renewals: int = 0, exclusion: NaspiExclusion = NaspiExclusion.NONE
) -> FixedTerm:
    return FixedTerm(renewals=renewals, naspi_exclusion=exclusion)


@pytest.mark.parametrize(
    ("contract", "category", "subsector", "employer"),
    [
        (Permanent(), _IMPIEGATO, "produzione", Decimal("583.90")),
        (Permanent(), _OPERAIO, "doppiaggio", Decimal("583.90")),
        (_fixed(), _IMPIEGATO, "produzione", Decimal("624.62")),
        (_fixed(), _OPERAIO, "doppiaggio", Decimal("624.62")),
        (_fixed(), _OPERAIO, "distribuzione", Decimal("624.62")),
        (_fixed(), None, "distribuzione", Decimal("624.62")),
        (_fixed(renewals=1), _IMPIEGATO, "sviluppo_stampa", Decimal("634.31")),
        (
            _fixed(exclusion=NaspiExclusion.SEASONAL),
            _OPERAIO,
            "produzione",
            Decimal("603.29"),
        ),
    ],
)
def test_cinema_fixed_terms_owe_the_regime(
    contract: FixedTerm | Permanent,
    category: WorkerCategory | None,
    subsector: str,
    employer: Decimal,
) -> None:
    """Every fixed term, whatever the category; worker share unchanged."""
    employer_amount, employee_amount, limitations = _run(
        _Case(category=category, subsector=subsector), contract
    )
    assert employer_amount == employer
    assert employee_amount == Decimal("189.18")
    assert not limitations & _CLOSED


_ABOVE = _Case(superminimo=1500)
_PARTIAL = _Case(superminimo=1500, hired_on=date(2026, 11, 16))
_THIRTEENTH = _Case(
    superminimo=1500,
    run=PayrollRun.thirteenth(2026, 12),
    payment_date=date(2026, 12, 18),
)


@pytest.mark.parametrize(
    ("case", "contract", "employer", "employee"),
    [
        (_ABOVE, _fixed(), "1133.23", "346.75"),
        (_ABOVE, Permanent(), "1070.23", "346.75"),
        (_PARTIAL, _fixed(), "529.11", "160.99"),
        (_PARTIAL, Permanent(), "496.87", "160.99"),
        (_THIRTEENTH, _fixed(), "1058.21", "321.97"),
        (_THIRTEENTH, Permanent(), "993.74", "321.97"),
    ],
)
def test_a_fixed_term_above_the_daily_ceiling_pays_the_net(
    case: _Case, contract: FixedTerm | Permanent, employer: str, employee: str
) -> None:
    """Sickness and maternity stop at 120 a FPLS day; permanent unchanged."""
    employer_amount, employee_amount, limitations = _run(case, contract)
    assert (employer_amount, employee_amount) == (Decimal(employer), Decimal(employee))
    assert not limitations & _CLOSED


def test_cinema_exhibition_fixed_terms_owe_the_regime() -> None:
    """Esercizi cinematografici: FPLS sector, every fixed term + 1% + 1.10%.

    Level 3, November 2026: the gross 1,405.55 + the Sunday quota of 1
    November 54.06 is below the FPLS minimum 58.13 x 26 = 1,511.38, whole
    euro 1,511.  Worker 1,511 x 9.75667% = 147.42; permanent 1,511 x 39.87%
    = 602.44 - 147.42 = 455.02; fixed term 1,511 x 41.97% = 634.17 - 147.42
    = 486.75.
    """
    case = _Case(
        ccnl_id="esercizi-cinematografici-anec",
        level="3",
        category=None,
        subsector=None,
    )
    permanent = _run(case, Permanent())
    fixed = _run(case, _fixed())
    assert permanent[:2] == (Decimal("455.02"), Decimal("147.42"))
    assert fixed[:2] == (Decimal("486.75"), Decimal("147.42"))
    assert "fpls_rates_approximated" not in fixed[2]


@pytest.mark.parametrize(
    ("ccnl_id", "contract", "employer", "employee"),
    [
        ("radiotelevisive-radiofonico", Permanent(), "482.12", "156.20"),
        ("radiotelevisive-radiofonico", _fixed(), "515.74", "156.20"),
        ("radiotelevisive-televisivo", Permanent(), "506.20", "164.01"),
        ("radiotelevisive-televisivo", _fixed(), "541.51", "164.01"),
    ],
)
def test_radiotelevisive_fixed_terms_owe_the_regime(
    ccnl_id: str, contract: FixedTerm | Permanent, employer: str, employee: str
) -> None:
    """Fixed terms + 1% + 1.10%; permanent workers unchanged."""
    case = _Case(ccnl_id=ccnl_id, level="3", category=None, subsector=None)
    employer_amount, employee_amount, limitations = _run(case, contract)
    assert (employer_amount, employee_amount) == (Decimal(employer), Decimal(employee))
    assert not limitations & _CLOSED
