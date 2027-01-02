"""The difference for the duties of a higher level: stretches and refusals."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.duties.rules import (
    split_month,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError, UnknownLevelError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    HigherDuties,
    IndividualElement,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ID = "informatica-pmi-unimatica"
_CCNL = bundled_repository().load_ccnl(_ID)
_HIRED = date(2025, 1, 1)


def _request(*duties: HigherDuties, **facts: object) -> PeriodCalculationRequest:
    values = {
        "employer": EmployerProfile(headcount=Headcount(20)),
        "period_id": PeriodId(year=2026, month=3),
        "payment_date": date(2026, 3, 18),
        "ccnl_id": _ID,
        "level_code": "6",
        "category": WorkerCategory.IMPIEGATO,
        "opening_state": PeriodState.zero(),
        "employment_period": EmploymentPeriod(_HIRED),
        "roles": frozenset(),
        "seniority": SeniorityFact(0, date(2026, 3, 1), SenioritySource.PAYSLIP),
        "higher_duties": duties,
        **facts,
    }
    return PeriodCalculationRequest(**values)  # type: ignore[arg-type]


def _run(request: PeriodCalculationRequest) -> PeriodResult:
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _duties(result: PeriodResult) -> Decimal:
    found = (i.amount for i in result.pay_items if "HIGHER_DUTIES" in i.item_id)
    return sum(found, Decimal(0))


def _starts(request: PeriodCalculationRequest, kind: RunKind) -> list[tuple[int, str]]:
    split, _ = split_month(request, _CCNL, kind)
    return [(s.starts_on.day, s.level_code) for s in split.month_segments]


@pytest.mark.census("autoferrotranvieri-internavigatori")
@pytest.mark.parametrize(
    ("replacement", "expected"),
    [(False, "78.18"), (True, "0")],
    ids=["reggenza", "substitution"],
)
def test_reggenza_excludes_substitution(replacement: bool, expected: str) -> None:
    """1,367.15 - 1,288.97 = 78.18 without the EDR, or zero to a substitute."""
    request = _request(
        HigherDuties("110", date(2026, 3, 1), replaces_absent=replacement),
        ccnl_id="autoferrotranvieri-internavigatori",
        level_code="100",
        category=WorkerCategory.OPERAIO,
    )
    assert _duties(_run(request)) == Decimal(expected)


def test_a_promotion_the_seniority_states() -> None:
    """The month is split at the promotion and at the ends of the duties.

    Level 5 from the 18th; the duties of level 4 all month: (2185.72 -
    1941.05) x 12 / 22 + (2185.72 - 2065.18) x 10 / 22 = 133.46 + 54.79.
    """
    promoted = SeniorityFact(
        0,
        date(2026, 3, 1),
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2026, 3, 18), "6"),
    )
    request = _request(
        HigherDuties("4", date(2026, 3, 1)), level_code="5", seniority=promoted
    )

    assert _starts(request, RunKind.REGULAR) == [(1, "6"), (18, "5")]
    assert _duties(_run(request)) == Decimal("188.25")


def test_an_unknown_level_and_an_apprentice() -> None:
    """Neither can be paid the difference."""
    with pytest.raises(UnknownLevelError) as unknown:
        _run(_request(HigherDuties("ZZ", date(2026, 3, 1))))
    assert (unknown.value.level_code, unknown.value.ccnl_id) == ("ZZ", _ID)
    with pytest.raises(InvalidInputError, match="an apprentice") as raised:
        _run(
            _request(
                HigherDuties("5", date(2026, 3, 1)),
                contract_type=Apprentice(
                    months_elapsed=5, track="professionalizzante_36"
                ),
            )
        )
    assert raised.value.field == "Employment.higher_duties"
    assert raised.value.feature == "base_salary"


@pytest.mark.parametrize(
    ("role", "subsector", "levels", "gap"),
    [
        ("oil_industry", "olio_margarina", ("OL8", "OL7"), "0"),
        ("sugar_industry", "saccarifero", ("6", "5"), "3.09"),
    ],
)
def test_cash_above_the_higher_minimum_leaves_only_the_section_premium(
    role: str, subsector: str, levels: tuple[str, str], gap: str
) -> None:
    """Excess actual pay cannot absorb a separate fixed production premium."""
    request = _request(
        HigherDuties(levels[1], date(2026, 3, 1), replaces_absent=False),
        ccnl_id="alimentari-federalimentare",
        level_code=levels[0],
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        roles=frozenset({role}),
        individual_elements=(IndividualElement("duty_cash", Decimal(1000)),),
    )
    assert _duties(_run(request)) == Decimal(gap)


def test_the_ratei_of_an_end_during_the_duties() -> None:
    """The ratei liquidated are on the pay in force on the last day."""
    end = date(2026, 3, 20)
    period = EmploymentPeriod(_HIRED, end)

    def ratei(*duties: HigherDuties) -> Decimal:
        result = _run(_request(*duties, employment_period=period))
        return sum(
            (i.amount for i in result.pay_items if "thirteenth" in i.item_id),
            Decimal(0),
        )

    running = ratei(HigherDuties("5", date(2026, 3, 10), end))
    # Three twelfths of 124.13.
    assert running - ratei() == Decimal("31.03")
    assert ratei(HigherDuties("5", date(2026, 3, 2), date(2026, 3, 13))) == ratei()
