"""FIPE apprentices of the first and third level and of the seasonal cycles.

CCNL of 8 February 2018, signed scan (sha256 32a2831b6ff1...):

- art. 75 c. 1 (PDF p. 77): the hours at the employer beyond the training
  plan of a first-level apprentice are paid "1° anno: 50%; 2° anno: 50%;
  3° anno: 65%; 4° anno: 70%" of "quella corrisposta ai lavoratori
  qualificati di pari livello", "fermo restando quanto previsto dall'art.
  43, comma 7" D.Lgs. 81/2015: training at the employer 10%, school hours
  unpaid;
- art. 75 c. 3: the third-level apprentice takes "quanto previsto per
  l'apprendistato professionalizzante all'articolo 68" (80, 85, 90, 95%);
- art. 68 c. 1 (PDF p. 74): 95% "per la quarta annualità dei percorsi di
  apprendistato in cicli stagionali"; art. 74 (PDF p. 76): the seasons are
  several fixed-term contracts, the last starting within 48 months of the
  first hire.  The year of the seasonal path counts from the first hire,
  the gaps between seasons included (worker-favourable reading).

March 2026, totals of June 2025 (accordo integrativo 26 June 2024, p. 1):
level 1 2,053.87, level 4 1,652.69, level 5 1,543.86.  Hours of the month
40 at school, 20 of training at the employer, 100 of work (160):

- first level, level 4, month 26 (third year, 65%):
  (100 x 0.65 + 20 x 0.10) / 160 = 0.41875; 1,652.69 x 0.41875 = 692.06;
- third level, level 1, month 13 (second year, 85%):
  (100 x 0.85 + 20 x 0.10) / 160 = 0.54375; 2,053.87 x 0.54375 = 1,116.79;
- seasonal, level 5, second season (month 14 from the first hire): 85%,
  1,312.28; fourth season (month 40): 95%, 1,466.67.  The months of this
  track are calendar months of the path, not months of service: the
  fourth annualità pays 95% whatever the service the seasons added up to.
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
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_FIPE = "pubblici-esercizi-fipe-angem"
_HIRED = date(2025, 1, 1)
_HOURS = DualHours(Decimal(40), Decimal(20), Decimal(100))
_SEASONAL = "professionalizzante_stagionale"


def _base_salary(level: str, apprentice: Apprentice) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_FIPE,
                level_code=level,
                contract_type=apprentice,
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return next(
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
    )


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("level", "programme", "months", "pay"),
    [
        ("4", ApprenticeshipProgramme.FIRST_LEVEL, 26, "692.06"),
        ("1", ApprenticeshipProgramme.THIRD_LEVEL, 13, "1116.79"),
    ],
    ids=["first-level-third-year", "third-level-second-year"],
)
def test_the_dual_apprentice_weighs_the_hours_of_art_75(
    level: str, programme: ApprenticeshipProgramme, months: int, pay: str
) -> None:
    """The work hours at the rate of the year, training at 10%, school unpaid."""
    apprentice = Apprentice(months, programme=programme, hours=_HOURS)

    assert _base_salary(level, apprentice) == Decimal(pay)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("months", "pay"),
    [(14, "1312.28"), (40, "1466.67")],
    ids=["second-season", "fourth-season"],
)
def test_the_seasonal_path_pays_by_the_year_of_art_74(months: int, pay: str) -> None:
    """85% in the second annualità, 95% in the fourth (art. 68 c. 1)."""
    apprentice = Apprentice(months, track=_SEASONAL, fixed_term=True)

    assert _base_salary("5", apprentice) == Decimal(pay)
