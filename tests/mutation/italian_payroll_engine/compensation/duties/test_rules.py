"""The difference for the duties of a higher level: stretches and refusals."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.duties.rules import (
    clause_of,
    duties_rules,
    split_month,
    terms_day,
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
    [(False, "35.32"), (True, "0")],
    ids=["reggenza", "substitution"],
)
def test_reggenza_excludes_substitution(replacement: bool, expected: str) -> None:
    """Pay 1,367.15 - (1,288.97 + 42.86) = 35.32, or zero to a substitute."""
    request = _request(
        HigherDuties("110", date(2026, 3, 1), replaces_absent=replacement),
        ccnl_id="autoferrotranvieri-internavigatori",
        level_code="100",
        category=WorkerCategory.OPERAIO,
    )
    assert _duties(_run(request)) == Decimal(expected)


def test_the_stretches_of_the_month() -> None:
    """One from each day the duties change inside the employed days."""
    inside = _request(HigherDuties("5", date(2026, 3, 10), date(2026, 3, 20)))
    whole = _request(HigherDuties("5", date(2026, 3, 1), date(2026, 3, 31)))
    before = _request(HigherDuties("5", date(2026, 2, 2), date(2026, 2, 28)))
    last = _request(HigherDuties("5", date(2026, 3, 31)))

    assert _starts(inside, RunKind.REGULAR) == [(1, "6"), (10, "6"), (21, "6")]
    assert _starts(inside, RunKind.TERMINATION) == [(1, "6"), (10, "6"), (21, "6")]
    assert _starts(inside, RunKind.THIRTEENTH) == []
    assert _starts(last, RunKind.REGULAR) == [(1, "6"), (31, "6")]
    assert split_month(whole, _CCNL, RunKind.REGULAR) == (whole, None)
    assert split_month(before, _CCNL, RunKind.REGULAR) == (before, None)


def test_the_end_of_the_employment_is_the_last_day() -> None:
    """Duties that end with the employment split nothing after it."""
    end = date(2026, 3, 20)
    request = _request(
        HigherDuties("5", date(2026, 3, 1), end),
        employment_period=EmploymentPeriod(_HIRED, end),
    )

    assert terms_day(request, RunKind.REGULAR) == end
    assert _starts(request, RunKind.REGULAR) == []


def test_the_day_an_extra_month_reads() -> None:
    """The day of the payment, no later than the end of its month."""
    late = _request(payment_date=date(2026, 4, 2))

    assert terms_day(_request(), RunKind.THIRTEENTH) == date(2026, 3, 18)
    assert terms_day(late, RunKind.THIRTEENTH) == date(2026, 3, 31)
    assert terms_day(_request(), RunKind.REGULAR) == date(2026, 3, 31)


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


def test_the_rule_the_run_read() -> None:
    """The clause is among the rules only when the duties touch the month."""
    march = _request(HigherDuties("5", date(2026, 3, 31)))
    february = _request(HigherDuties("5", date(2026, 2, 1), date(2026, 2, 28)))
    ((path, provenance),) = duties_rules(march, _CCNL)
    clause = clause_of(_CCNL)

    assert clause is not None
    assert path.endswith(":work_rules.higher_duties")
    assert provenance is clause.provenance
    assert duties_rules(february, _CCNL) == ()
    assert clause_of(_CCNL.model_copy(update={"work_rules": None})) is None


def test_an_unknown_level_and_an_apprentice() -> None:
    """Neither can be paid the difference."""
    with pytest.raises(UnknownLevelError):
        _run(_request(HigherDuties("ZZ", date(2026, 3, 1))))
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
    ("role", "gap"), [("oil_industry", "0"), ("sugar_industry", "3.09")]
)
def test_cash_above_the_higher_minimum_leaves_only_the_section_premium(
    role: str, gap: str
) -> None:
    """Excess actual pay cannot absorb a separate fixed production premium."""
    request = _request(
        HigherDuties("5", date(2026, 3, 1), replaces_absent=False),
        ccnl_id="alimentari-federalimentare",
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
