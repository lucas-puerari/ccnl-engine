"""CUAF exemption of the land reclamation consortia (INPS circ. 104/2023 2.c).

Consorzi di bonifica SNEBI, FPLD staff: the employer rate holds the CUAF at
0.68%, 13.60 of employer cost on a base of 2,000.00.  An exempt consortium
pays it less; one that states nothing pays it, with a missing fact.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.contribution.cuaf.models import (
    CuafExemption,
    with_cuaf_exemption,
)
from italian_payroll_engine.contribution.rate.models import InpsRates
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import Permanent

_CCNL = "consorzi-di-bonifica-snebi"


def _rates(**changes: object) -> InpsRates:
    fields: dict[str, object] = {
        "employee_rate": Decimal("0.0919"),
        "employee_ivs_rate": Decimal("0.0919"),
        "employer_rate": Decimal("0.2898"),
        "employer_ivs_rate": Decimal("0.2381"),
        "ceiling": None,
        "employer_rate_by_category": {WorkerCategory.IMPIEGATO: Decimal("0.2676")},
        "cuaf_exemption": CuafExemption(rate=Decimal("0.0068")),
    }
    return InpsRates.model_validate({**fields, **changes})


def test_an_exempt_employer_drops_the_cuaf_from_every_rate() -> None:
    """Employer and category rates lose 0.68%; the worker's do not change."""
    rates = with_cuaf_exemption(_rates(), exempt=True)
    assert rates.employer_rate == Decimal("0.2830")
    assert rates.employer_rate_by_category == {
        WorkerCategory.IMPIEGATO: Decimal("0.2608")
    }
    assert rates.employee_rate == Decimal("0.0919")
    assert rates.cuaf_exemption_open is False
    liable = _rates().employer_rate
    assert (liable - rates.employer_rate) * Decimal("2000.00") == Decimal("13.60")


def test_a_liable_employer_keeps_the_rates() -> None:
    """Not exempt, or a sector without the exemption: nothing changes."""
    assert with_cuaf_exemption(_rates(), exempt=False) == _rates()
    without = _rates(cuaf_exemption=None)
    assert with_cuaf_exemption(without, exempt=True) == without
    assert with_cuaf_exemption(without, exempt=None) == without


def test_an_unknown_exemption_charges_and_flags() -> None:
    """The CUAF is charged and the rates are flagged for the issue."""
    rates = with_cuaf_exemption(_rates(), exempt=None)
    assert rates.employer_rate == Decimal("0.2898")
    assert rates.cuaf_exemption_open is True


def _run(exempt: bool | None) -> tuple[Decimal, frozenset[str]]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="D100",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO,
            ),
            employer=EmployerProfile(headcount=Headcount(50), cuaf_exemption=exempt),
            facts=PeriodFacts(),
        )
    )
    employer = sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("inps_employer")),
        Decimal(0),
    )
    return employer, frozenset(i.code for i in result.issues)


def test_the_consortium_payslip_differs_by_the_cuaf_of_its_base() -> None:
    """January 2026, D100: base 1,534, CUAF 10.44; unknown stays in the trace."""
    exempt, exempt_codes = _run(True)
    liable, _ = _run(False)
    unknown, unknown_codes = _run(None)

    assert liable - exempt == Decimal("10.44")
    assert unknown == liable
    assert "cuaf_exemption_unknown" in unknown_codes
    assert "cuaf_exemption_unknown" not in exempt_codes
