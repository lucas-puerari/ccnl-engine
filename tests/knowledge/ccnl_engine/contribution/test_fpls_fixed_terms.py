"""FPLS fixed terms: the discontinuity regime and the sickness ceiling.

D.Lgs. 175/2023 art. 7 and INPS circ. 56/2024 pp. 3-8: the employer of a
fixed-term FPLS worker owes the IDIS of 1% and the additional NASpI at
1.10% in place of 1.40%, both without the massimale; the renewal increase
of 0.5 points stays and a c. 29 exclusion removes the NASpI only.  By
maintainer decision of 2026-12-06 every fixed term of Cinema audiovisivi
and of the two Radiotelevisive sectors owes it (the circular's code list
excludes only racecourses, gaming, betting and sport).  Permanent workers
keep their rates (p. 7).

November 2026, 20 employees, one contribution at the whole rate (worker
9.75667%, employer 30.11333%, fixed term + 1% + 1.10%):

* Cinema level 4, base 1,939: permanent 1939 x 39.87% = 773.08, employer
  773.08 - 189.18 = 583.90; fixed term 1939 x 41.97% = 813.80, employer
  624.62; one renewal (+ 1.60%) 1939 x 42.47% = 823.49, employer 634.31;
  seasonal (IDIS only) 1939 x 40.87% = 792.47, employer 603.29.
* Cinema level 4 with a superminimo of 1,500, base 3,554, above 120 x 26
  (INPS circ. 6/2026 p. 11): fixed term 1491.61 - 346.75 = 1144.86, and the
  sickness and maternity ceiling not recovered is flagged.
* A thirteenth of a fixed term has no FPLS days: above one day of 120 it
  is flagged.
* Radiofonico level 3, base 1,601: permanent 638.32 - 156.20 = 482.12;
  fixed term 671.94 - 156.20 = 515.74.
* Televisivo level 3, base 1,681: permanent 670.21 - 164.01 = 506.20;
  fixed term 705.52 - 164.01 = 541.51.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)

_CINEMA = "cinema-audiovisivi-industria"
_CEILING = "fpls_fixed_term_minor_ceiling"
_CLOSED = "fpls_fixed_term_rates"


def _run(
    ccnl_id: str,
    level: str,
    contract: FixedTerm | Permanent,
    category: WorkerCategory | None = None,
    subsector: str | None = None,
    superminimo: int = 0,
    run: PayrollRun | None = None,
) -> tuple[Decimal | None, Decimal | None, frozenset[str]]:
    fixed = isinstance(contract, FixedTerm)
    elements = (
        (IndividualElement("superminimo", Decimal(superminimo)),) if superminimo else ()
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, 11),
            payment_date=date(2026, 11, 27) if run is None else date(2026, 12, 18),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                contract_type=contract,
                category=category,
                individual_elements=elements,
                employment_period=EmploymentPeriod(
                    date(2026, 1, 1), date(2026, 12, 31) if fixed else None
                ),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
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


_OPERAIO = WorkerCategory.OPERAIO
_IMPIEGATO = WorkerCategory.IMPIEGATO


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
        _CINEMA, "4", contract, category, subsector
    )
    assert employer_amount == employer
    assert employee_amount == Decimal("189.18")
    assert not limitations & {_CLOSED, _CEILING}


@pytest.mark.parametrize(
    ("contract", "employer", "flagged"),
    [
        (_fixed(), Decimal("1144.86"), True),
        (Permanent(), Decimal("1070.23"), False),
    ],
)
def test_a_fixed_term_above_the_daily_ceiling_is_flagged(
    contract: FixedTerm | Permanent, employer: Decimal, *, flagged: bool
) -> None:
    """3,554 is above 120 x 26: the ceiling not recovered concerns the run."""
    employer_amount, employee_amount, limitations = _run(
        _CINEMA, "4", contract, _IMPIEGATO, "produzione", superminimo=1500
    )
    assert (employer_amount, employee_amount) == (employer, Decimal("346.75"))
    assert (_CEILING in limitations) is flagged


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
    employer_amount, employee_amount, limitations = _run(ccnl_id, "3", contract)
    assert (employer_amount, employee_amount) == (Decimal(employer), Decimal(employee))
    assert _CEILING not in limitations


def test_a_run_of_unknown_days_is_flagged_above_one_day() -> None:
    """A thirteenth has no FPLS days: one day of 120 is the threshold."""
    _, _, limitations = _run(
        _CINEMA,
        "4",
        _fixed(),
        _IMPIEGATO,
        "produzione",
        run=PayrollRun.thirteenth(2026, 12),
    )
    assert _CEILING in limitations
