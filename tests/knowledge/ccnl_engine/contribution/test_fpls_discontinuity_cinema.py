"""Cinema audiovisivi: the FPLS discontinuity regime of the fixed terms.

D.Lgs. 175/2023 art. 7 and INPS circ. 56/2024 pp. 3-7: the employer of a
fixed-term worker of group A or of a group B qualification of D.M. 25 July
2023 owes the IDIS of 1% and the additional NASpI at 1.10% in place of
1.40%, both without the massimale; the renewal increase of 0.5 points
stays and a c. 29 exclusion removes the NASpI only.  Permanent workers keep
their rates (p. 7).

Level 4, November 2026, 20 employees: INPS base 1,939 (whole euro).  One
contribution at the whole rate (worker 9.75667%, employer 30.11333%):

* permanent: 1939 x 39.87% = 773.08, employer 773.08 - 189.18 = 583.90;
* admitted fixed term (impiegato, or any employee of a distribution firm):
  + 1% + 1.10%, 1939 x 41.97% = 813.80, employer 624.62;
* the same with one renewal: + 1% + 1.60%, 1939 x 42.47% = 823.49,
  employer 634.31;
* the same, seasonal (c. 29, no NASpI surcharge): + 1%, 1939 x 40.87% =
  792.47, employer 603.29;
* fixed-term operaio of a dubbing firm, not settled (code 205): + 1.40%,
  1939 x 41.27% = 800.23, employer 611.05, with the narrowed limitation.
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
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)

_LIMITATION = "fpls_fixed_term_rates"


def _run(
    contract: FixedTerm | Permanent, category: WorkerCategory, subsector: str
) -> tuple[Decimal | None, Decimal | None, list[str]]:
    fixed = isinstance(contract, FixedTerm)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 11),
            payment_date=date(2026, 11, 27),
            employment=Employment(
                ccnl_id="cinema-audiovisivi-industria",
                level_code="4",
                contract_type=contract,
                category=category,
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
        [lim.variant for lim in result.limitations],
    )


def _fixed(
    renewals: int = 0, exclusion: NaspiExclusion = NaspiExclusion.NONE
) -> FixedTerm:
    return FixedTerm(renewals=renewals, naspi_exclusion=exclusion)


@pytest.mark.parametrize(
    ("contract", "category", "subsector", "employer", "limited"),
    [
        (Permanent(), WorkerCategory.IMPIEGATO, "produzione", Decimal("583.90"), False),
        (_fixed(), WorkerCategory.IMPIEGATO, "produzione", Decimal("624.62"), False),
        (_fixed(), WorkerCategory.QUADRO, "doppiaggio", Decimal("624.62"), False),
        (
            _fixed(renewals=1),
            WorkerCategory.IMPIEGATO,
            "sviluppo_stampa",
            Decimal("634.31"),
            False,
        ),
        (
            _fixed(exclusion=NaspiExclusion.SEASONAL),
            "impiegato",
            "produzione",
            Decimal("603.29"),
            False,
        ),
        (_fixed(), WorkerCategory.OPERAIO, "distribuzione", Decimal("624.62"), True),
        (_fixed(), WorkerCategory.OPERAIO, "doppiaggio", Decimal("611.05"), True),
        (Permanent(), WorkerCategory.OPERAIO, "doppiaggio", Decimal("583.90"), False),
    ],
)
def test_the_employer_contribution(
    contract: FixedTerm | Permanent,
    category: WorkerCategory,
    subsector: str,
    employer: Decimal,
    *,
    limited: bool,
) -> None:
    """IDIS and 1.10% for the admitted fixed terms only; worker share unchanged."""
    employer_amount, employee_amount, limitations = _run(contract, category, subsector)
    assert employer_amount == employer
    assert employee_amount == Decimal("189.18")
    assert (_LIMITATION in limitations) is limited
