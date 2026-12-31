"""Metalmeccanico artigianato, new article Festività (renewal 19 November 2024).

Operai: "Le festività che coincidono con la domenica saranno retribuite
nella misura di 1/6 dell'orario contrattuale", and 4 November celebrated on
a Sunday likewise (p. 13): a sixth of the 40-hour week, 40 / 6 hours, at the
hourly pay, the monthly pay over 173.  Impiegati: "una quota giornaliera
della retribuzione globale di fatto, pari a 1/26" (p. 14).

On Sunday 1 November 2026 fall both Ognissanti and 4 November, celebrated on
the first Sunday of November: two quotas.  An undeclared category on a
level that admits both reads no clause: the CCNL holidays stay open.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.rules import (
    clause_of,
    hours_divisor,
)
from italian_payroll_engine.compensation.sunday_holiday.services import CAPABILITY
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.results import PeriodResult

_CENT = Decimal("0.01")
_CCNL = "metalmeccanico-artigianato"


def _november(level: str, category: WorkerCategory | None) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10)),
            period_id=PeriodId(2026, 11),
            payment_date=date(2026, 11, 27),
            ccnl_id=_CCNL,
            level_code=level,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            sector=EmploymentSector.PRIVATE,
            weekly_rest_day=Weekday.SUNDAY,
            category=category,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _quota(result: PeriodResult) -> tuple[Decimal, str, Decimal]:
    (decision,) = [d for d in result.decisions if d.capability == CAPABILITY]
    assert decision.amount is not None
    return decision.amount, str(decision.inputs["days"]), result.period_gross


def test_an_operaio_is_paid_a_sixth_of_the_week_each() -> None:
    """2 x monthly / (173 / (40 / 6))."""
    amount, days, gross = _quota(_november("4", WorkerCategory.OPERAIO))
    monthly = gross - amount
    per_day = monthly / (Decimal(173) / (Decimal(40) / 6))

    assert days == "2026-11-01,2026-11-01"
    assert amount == (per_day * 2).quantize(_CENT, rounding=ROUND_HALF_UP)


def test_an_impiegato_is_paid_a_twenty_sixth_each() -> None:
    """2 x monthly / 26 on the impiegato level."""
    amount, _days, gross = _quota(_november("1", None))
    monthly = gross - amount

    assert amount == (monthly / 26 * 2).quantize(_CENT, rounding=ROUND_HALF_UP)


def test_an_unknown_category_reads_no_clause() -> None:
    """Level 4 admits both categories; the notice explains the unread quota."""
    result = _november("4", None)
    (notice,) = (
        i for i in result.issues if i.code == "sunday_holiday_quota_unresolved"
    )
    assert not notice.blocks


def test_the_hours_divisor_of_fixed_hours_and_of_no_hours() -> None:
    """8 hours: 173 / 8; no hours or no divisor in force: none."""
    ccnl = load_ccnl(_CCNL)
    level = ccnl.levels[0]
    clause = ccnl.work_rules.sunday_holidays  # type: ignore[union-attr]
    assert clause is not None

    def ctx(day: date) -> object:
        tctx = SimpleNamespace(competence=day)
        return SimpleNamespace(
            contract=SimpleNamespace(ccnl=ccnl, level=level, tctx=tctx)
        )

    eight = clause.model_copy(update={"hours": Decimal(8)})
    assert hours_divisor(ctx(date(2026, 3, 1)), eight) == Decimal(173) / 8  # type: ignore[arg-type]
    assert hours_divisor(ctx(date(2026, 3, 1)), clause) is None  # type: ignore[arg-type]
    assert hours_divisor(ctx(date(2000, 1, 1)), eight) is None  # type: ignore[arg-type]


def _ctx(
    ccnl: CCNL,
    day: date,
    *,
    category: WorkerCategory | None = None,
    level_divisor: object = None,
) -> object:
    level = ccnl.levels[0].model_copy(update={"hourly_divisor": level_divisor})
    contract = SimpleNamespace(
        ccnl=ccnl, level=level, tctx=SimpleNamespace(competence=day)
    )
    return SimpleNamespace(
        contract=contract,
        worker_category=category,
        request=SimpleNamespace(roles=None, employer=SimpleNamespace(subsector=None)),
    )


def test_the_week_hours_follow_the_stated_week_and_the_level_divisor() -> None:
    """A 39-hour week: 173 / (39 / 6); a level divisor of 169: 169 / (40 / 6)."""
    ccnl = load_ccnl(_CCNL)
    clause = ccnl.work_rules.sunday_holidays.by_category[WorkerCategory.OPERAIO]  # type: ignore[union-attr]
    rules = ccnl.work_rules
    assert rules is not None
    supplements = rules.time_supplements.model_copy(  # type: ignore[union-attr]
        update={"hourly_divisor_weekly_hours": Decimal(39)}
    )
    stated = ccnl.model_copy(
        update={
            "work_rules": rules.model_copy(update={"time_supplements": supplements})
        }
    )
    day = date(2026, 3, 1)
    assert hours_divisor(_ctx(stated, day), clause) == Decimal(173) / (Decimal(39) / 6)  # type: ignore[arg-type]
    series = TimeSeries.model_validate({
        "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "169"}]
    })
    with_level = hours_divisor(_ctx(ccnl, day, level_divisor=series), clause)  # type: ignore[arg-type]
    assert with_level == Decimal(169) / (Decimal(40) / 6)
    both = clause.model_copy(update={"hours": Decimal(8)})
    assert hours_divisor(_ctx(ccnl, day), both) == Decimal(173) / 8  # type: ignore[arg-type]


def test_the_clause_of_a_category() -> None:
    """Listed, unlisted, unknown category; and a CCNL without categories."""
    ccnl = load_ccnl(_CCNL)
    base = ccnl.work_rules.sunday_holidays  # type: ignore[union-attr]
    assert base is not None
    day = date(2026, 3, 1)
    operaio = clause_of(_ctx(ccnl, day, category=WorkerCategory.OPERAIO))  # type: ignore[arg-type]
    assert operaio is base.by_category[WorkerCategory.OPERAIO]
    assert clause_of(_ctx(ccnl, day, category=WorkerCategory.QUADRO)) is base  # type: ignore[arg-type]
    assert clause_of(_ctx(ccnl, day)) is None  # type: ignore[arg-type]
    plain = load_ccnl("lapidei-industria")
    assert clause_of(_ctx(plain, day)) is plain.work_rules.sunday_holidays  # type: ignore[union-attr, arg-type]
