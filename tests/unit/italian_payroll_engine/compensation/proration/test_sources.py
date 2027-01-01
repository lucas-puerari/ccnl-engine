"""The rules, the sources and the notices a proration carries.

Each case reads the clause by its name and provenance, or an exit whose
probation is not stated, of a worker paid by the day, by the hour divisor or by
the hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.probation_exit.rules import clause_pay_end
from italian_payroll_engine.compensation.proration.results import RULE_MISSING
from italian_payroll_engine.compensation.proration.services import (
    _daily_basis,
    _month_quota,
    run_proration,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.proration.results import RunProration
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_AUTOSCUOLE = load_ccnl("autoscuole-unasca")
_EDILIZIA = load_ccnl("edilizia-ance")
_FIPE = load_ccnl("pubblici-esercizi-fipe-angem")
_LAPIDEI = load_ccnl("lapidei-industria")
_SINCE_2010 = EmploymentPeriod(date(2010, 1, 1))
_CHAIN = MonthlyPayChain(
    base=Decimal("1509.81"), seniority=Decimal("0.00"), allowances=()
)


def _prorate(
    ccnl: CCNL,
    period: EmploymentPeriod,
    month: tuple[int, int],
    category: WorkerCategory | None = None,
    **fields: Any,  # noqa: ANN401
) -> RunProration:
    """Return the proration of the regular run of ``month``.

    Returns:
        That of a worker of level 4 with the fields stated.
    """
    values: dict[str, Any] = {
        "employment_period": period,
        "period_id": SimpleNamespace(year=month[0], month=month[1]),
        "work_pattern": None,
        "weekly_rest_day": Weekday.SUNDAY,
        "roles": None,
        "level_code": "4",
        "service_percentage_pay": None,
        "home_work": None,
        "ordinary_hours_worked": None,
        "weekly_hours": None,
        "full_time_weekly_hours": None,
        "full_time_week_days": None,
        "rota": None,
        "hourly_pay_elements": None,
        "paid_holiday_days": None,
        "events": (),
        "employer": EmployerProfile(headcount=Headcount(50)),
        **fields,
    }
    request = cast("Any", SimpleNamespace(**values))
    return run_proration(request, ccnl, RunKind.REGULAR, category)


def _names(proration: RunProration) -> list[str]:
    return [name for name, _ in proration.rules]


def _renamed(ccnl: CCNL) -> CCNL:
    """Return ``ccnl`` with a ruleset that has an id of its own.

    Returns:
        The agreement whose rules are named after ``rules/own``.
    """
    assert ccnl.ruleset is not None
    ruleset = ccnl.ruleset.model_copy(update={"id": "rules/own"})
    return ccnl.model_copy(update={"ruleset": ruleset})


def _bare(ccnl: CCNL) -> CCNL:
    return ccnl.model_copy(update={"ruleset": None})


@pytest.mark.parametrize("method", list(DailyDivisorMethod))
@pytest.mark.parametrize("week_days", [5, 6])
def test_first_scheduled_day_after_holiday_pays_the_month(
    method: DailyDivisorMethod, week_days: int
) -> None:
    """May 1 is a holiday; May 2 is missed only in the six-day week.

    From May 4, count 20 weekdays, 24 Mon-Sat days and 27 commercial days.
    For six days the factors stay 20/22, 24/25, 24/26, 27/30, 160/173
    and 20/21 respectively. For five days only 27/30 stays: 1,358.83.
    """
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    work = present(ccnl.work_rules)
    rules = present(work.absence_rules).model_copy(
        update={"daily_divisor_method": method, "daily_hours": Decimal(8)}
    )
    ccnl = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"absence_rules": rules})}
    )
    run = _prorate(
        ccnl,
        EmploymentPeriod(date(2026, 5, 4)),
        (2026, 5),
        full_time_week_days=week_days,
    )
    quotas = {
        DailyDivisorMethod.BY_22: (20, 22),
        DailyDivisorMethod.BY_25: (24, 25),
        DailyDivisorMethod.BY_26: (24, 26),
        DailyDivisorMethod.BY_30: (27, 30),
        DailyDivisorMethod.BY_HOURLY: (160, 173),
        DailyDivisorMethod.BY_MONTH_HOURS: (20, 21),
    }
    units, divisor = quotas[method]
    covered = week_days == 5 and method is not DailyDivisorMethod.BY_30
    expected = (
        _CHAIN.base
        if covered
        else (_CHAIN.base * units / divisor).quantize(Decimal("0.01"))
    )
    assert run.apply(_CHAIN).base == expected
    assert run.span == (date(2026, 5, 4), date(2026, 5, 31))
    assert run.schedule_covered is covered


def test_agreement_half_month_clause_takes_precedence() -> None:
    """May 4 hire, Minerarie operaio: 23/25 of 1,509.81 is 1,389.03."""
    run = _prorate(
        load_ccnl("attivita-minerarie-assorisorse"),
        EmploymentPeriod(date(2026, 5, 4)),
        (2026, 5),
        WorkerCategory.OPERAIO,
    )
    assert run.apply(_CHAIN).base == Decimal("1389.03")
    assert not run.schedule_covered


def test_patron_saint_is_not_a_missed_working_day() -> None:
    """Feb 3 hire: only Feb 2 would be missed, but it is the patron holiday."""
    run = _prorate(
        load_ccnl("aziende-termali-federterme"),
        EmploymentPeriod(date(2026, 2, 3)),
        (2026, 2),
        employer=EmployerProfile(headcount=Headcount(50), patron_saint_day="02-02"),
    )
    assert run.apply(_CHAIN).base == Decimal("1509.81")
    assert run.schedule_covered


def test_a_hire_is_not_an_exit_in_probation() -> None:
    """Hired on 15 June: the clause of the exit is not read."""
    proration = _prorate(_AUTOSCUOLE, EmploymentPeriod(date(2026, 6, 15)), (2026, 6))
    assert _names(proration) == ["ccnl/autoscuole-unasca:work_rules.absence_rules"]
    assert proration.paid_until is None
    assert proration.issue() is None


def test_an_early_exit_carries_the_notice_of_the_probation() -> None:
    """Hired on 4 May, gone on 10 June: the probation is not stated."""
    period = EmploymentPeriod(date(2026, 5, 4), date(2026, 6, 10))
    notice = _prorate(_AUTOSCUOLE, period, (2026, 6)).issue()
    assert notice is not None
    assert (notice.code, notice.fact, notice.blocks) == (
        "probation_exit_unknown",
        "probation_until",
        False,
    )


def test_an_exit_in_the_second_half_pays_the_whole_month() -> None:
    """Gone on 20 February 2026: 20 weekdays of the month, 1509.81 all the same."""
    period = EmploymentPeriod(
        date(2026, 1, 7), date(2026, 2, 20), probation_until=date(2026, 5, 6)
    )
    proration = _prorate(_AUTOSCUOLE, period, (2026, 2))
    assert proration.paid_until == date(2026, 2, 28)
    assert proration.apply(_CHAIN).base == Decimal("1509.81")


def test_an_exit_in_probation_names_the_day_paid_to() -> None:
    """Autoscuole art. 5 c. 5: an end on 10 June is paid to the 15th."""
    period = EmploymentPeriod(
        date(2026, 5, 4), date(2026, 6, 10), probation_until=date(2026, 8, 3)
    )
    proration = _prorate(_AUTOSCUOLE, period, (2026, 6))

    assert proration.span == (date(2026, 6, 1), date(2026, 6, 10))
    assert proration.paid_until == date(2026, 6, 15)
    assert proration.inputs()["paid_until"] == "2026-06-15"
    assert proration.inputs()["employed_until"] == "2026-06-10"
    assert proration.inputs()["payable_days"] == "11"
    assert _names(proration) == [
        "ccnl/autoscuole-unasca:work_rules.absence_rules",
        "ccnl/autoscuole-unasca:work_rules.probation_exit",
    ]
    assert proration.issue() is None


def _hour_divided() -> CCNL:
    """Return the Lapidei, paid by the hour divisor, with the clause of Autoscuole.

    Returns:
        The agreement with a probation exit.
    """
    assert _AUTOSCUOLE.work_rules is not None
    assert _LAPIDEI.work_rules is not None
    clause = _AUTOSCUOLE.work_rules.probation_exit
    rules = _LAPIDEI.work_rules.model_copy(update={"probation_exit": clause})
    return _LAPIDEI.model_copy(update={"work_rules": rules})


@pytest.mark.parametrize(
    ("hire", "end", "pay_end", "amount"),
    [
        (date(2026, 5, 5), date(2026, 5, 29), date(2026, 5, 31), "1303.93"),
        (date(2026, 6, 1), date(2026, 7, 30), date(2026, 7, 31), "1509.81"),
        (date(2026, 5, 4), date(2026, 6, 10), date(2026, 6, 15), "549.02"),
    ],
)
def test_only_a_different_probation_quota_needs_the_fact(
    hire: date, end: date, pay_end: date, amount: str
) -> None:
    """May: 19/22 either way; July: 22/22 capped; June: 8/22 or 11/22."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employer=EmployerProfile(headcount=Headcount(50)),
            roles=None,
            level_code="4",
            employment_period=EmploymentPeriod(hire, end),
            weekly_rest_day=Weekday.SUNDAY,
        ),
    )
    clause = present(present(_AUTOSCUOLE.work_rules).probation_exit)
    assert clause_pay_end(clause, end) == pay_end
    whole_month = clause.model_copy(update={"whole_month": True})
    assert clause_pay_end(whole_month, end).day == (30 if end.month == 6 else 31)
    span = (max(hire, end.replace(day=1)), end)
    result = _daily_basis(request, _AUTOSCUOLE, span, None)
    assert result.apply(_CHAIN).base == Decimal(amount)
    assert (result.notice is not None) is (end.month == 6)


def test_a_whole_hourly_probation_month_needs_no_hour_divisor() -> None:
    """June 1 to 30 is a full 30/30, not 22 weekdays times daily hours."""
    ccnl = _hour_divided()
    quota, cited = _month_quota(
        cast("PeriodCalculationRequest", SimpleNamespace()),
        ccnl,
        present(present(ccnl.work_rules).absence_rules),
        "ccnl/lapidei-industria",
        (date(2026, 6, 1), date(2026, 6, 30)),
        half_month=False,
        probation=True,
    )
    assert present(quota).units == present(quota).divisor == Decimal(30)
    assert not cited


def test_the_hour_divisor_keeps_the_source_and_the_exit() -> None:
    """Gone on 10 June 2026: paid to the 15th, or the notice."""
    ccnl = _hour_divided()
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None
    provenance = ccnl.work_rules.absence_rules.provenance
    assert provenance is not None
    hired, left = date(2026, 5, 4), date(2026, 6, 10)
    stated = EmploymentPeriod(hired, left, probation_until=date(2026, 8, 3))

    paid = _prorate(ccnl, stated, (2026, 6))
    assert paid.paid_until == date(2026, 6, 15)
    assert paid.source == provenance.location
    assert paid.notice is None
    notice = _prorate(ccnl, EmploymentPeriod(hired, left), (2026, 6)).notice
    assert notice is not None
    assert notice.code == "probation_exit_unknown"


def test_the_hour_divisor_is_that_of_the_first_day_employed() -> None:
    """The series starts on 31 December 2022; the hire is of the 10th."""
    period = EmploymentPeriod(date(2022, 12, 10))
    proration = _prorate(_LAPIDEI, period, (2022, 12))
    assert proration.rules[-1] == (
        "ccnl/lapidei-industria:hourly_divisor",
        None,
    )


def test_a_part_month_without_work_rules_has_no_rule() -> None:
    """Nothing to read: the pay is undetermined."""
    ccnl = _AUTOSCUOLE.model_copy(update={"work_rules": None})
    proration = _prorate(ccnl, EmploymentPeriod(date(2026, 6, 15)), (2026, 6))
    assert proration.reason == RULE_MISSING


def test_an_absence_rule_without_provenance_has_no_source() -> None:
    """The days are prorated all the same."""
    assert _AUTOSCUOLE.work_rules is not None
    rules = _AUTOSCUOLE.work_rules.absence_rules
    assert rules is not None
    bare = rules.model_copy(update={"provenance": None})
    work_rules = _AUTOSCUOLE.work_rules.model_copy(update={"absence_rules": bare})
    ccnl = _AUTOSCUOLE.model_copy(update={"work_rules": work_rules})
    proration = _prorate(ccnl, EmploymentPeriod(date(2026, 6, 15)), (2026, 6))
    assert proration.proration is not None
    assert proration.source is None


@pytest.mark.parametrize(
    ("rename", "name"),
    [(_renamed, "rules/own"), (_bare, "ccnl/{}")],
    ids=["ruleset", "no-ruleset"],
)
def test_the_rules_take_the_name_of_the_ruleset(rename: Any, name: str) -> None:  # noqa: ANN401
    """By the day, by the hour with a holiday, by the service percentage."""
    hired = EmploymentPeriod(date(2026, 6, 15))
    by_day = _prorate(rename(_AUTOSCUOLE), hired, (2026, 6))
    assert _names(by_day)[0] == (
        f"{name.format('autoscuole-unasca')}:work_rules.absence_rules"
    )
    by_hour = _prorate(
        rename(_EDILIZIA),
        _SINCE_2010,
        (2026, 6),
        WorkerCategory.OPERAIO,
        ordinary_hours_worked=ContributableHours(Decimal(160)),
        paid_holiday_days=SimpleNamespace(value=Decimal(1)),
    )
    prefix = name.format("edilizia-ance")
    assert _names(by_hour) == [
        f"{prefix}:hourly_pay",
        f"{prefix}:hourly_divisor[2025-02-01]",
        f"{prefix}:hourly_pay.holiday_hours",
    ]
    percentage = _prorate(
        rename(_FIPE),
        _SINCE_2010,
        (2026, 6),
        roles=frozenset({"percentualista"}),
        service_percentage_pay=Decimal(1000),
        home_work=None,
    )
    assert _names(percentage)[0] == (
        f"{name.format('pubblici-esercizi-fipe-angem')}:service_percentage"
    )


def test_an_absence_of_a_worker_paid_by_the_hour_is_refused() -> None:
    """The message names the fact that already leaves the hours out."""
    absence = AbsenceEvent(date(2026, 6, 10), Decimal(8))
    with pytest.raises(InvalidInputError) as error:
        _prorate(
            _EDILIZIA,
            _SINCE_2010,
            (2026, 6),
            WorkerCategory.OPERAIO,
            ordinary_hours_worked=ContributableHours(Decimal(152)),
            events=(absence,),
        )
    assert "already excluded from PeriodFacts.ordinary_hours_worked, an" in str(
        error.value
    )


def test_a_month_before_the_divisor_names_the_agreement_and_the_pay() -> None:
    """No hourly divisor in 1990."""
    with pytest.raises(MissingRuleError) as error:
        _prorate(
            _EDILIZIA,
            EmploymentPeriod(date(1980, 1, 1)),
            (1990, 6),
            WorkerCategory.OPERAIO,
        )
    assert (error.value.ruleset, error.value.feature) == (
        "edilizia-ance",
        "base_salary",
    )


def test_a_rate_by_role_cites_its_period_and_the_minimum() -> None:
    """An extra of level 4 of the FIPE, June 2026: one service of three hours."""
    hourly_pay = _FIPE.parameters.hourly_pay
    assert hourly_pay is not None
    (rate,) = (r for r in hourly_pay.rates if (r.role, r.level) == ("extra", "4"))
    period = rate.rate.period_at(date(2026, 6, 1))
    assert period is not None
    assert period.provenance is not None
    assert _FIPE.ruleset is not None

    proration = _prorate(
        _FIPE,
        _SINCE_2010,
        (2026, 6),
        roles=frozenset({"extra"}),
        ordinary_hours_worked=ContributableHours(Decimal(3), (Decimal(3),)),
    )

    assert proration.rules[0] == (
        f"{_FIPE.ruleset.id}:hourly_pay.rates[extra,4]",
        period.provenance,
    )
    assert proration.source == period.provenance.location
    assert _names(proration)[-1] == (
        f"{_FIPE.ruleset.id}:hourly_pay.minimum_service_hours"
    )
    assert proration.hourly is not None
    assert (proration.hourly.hours, proration.hourly.rate) == (
        Decimal(4),
        period.value,
    )


@pytest.mark.parametrize(
    ("contract", "until"),
    [(Permanent(), date(2026, 3, 15)), (Apprentice(months_elapsed=1), None)],
    ids=["permanent", "apprentice"],
)
def test_a_clause_that_leaves_the_apprentices_out(
    contract: Permanent | Apprentice, until: date | None
) -> None:
    """Pulizia artigianato art. 58 point 4: the hours worked, up to 10 March."""
    period = EmploymentPeriod(
        date(2026, 2, 2),
        date(2026, 3, 10),
        TerminationCause.DISMISSAL,
        probation_until=date(2026, 3, 31),
    )
    ccnl = load_ccnl("pulizia-artigianato-confartigianato")

    proration = _prorate(
        ccnl, period, (2026, 3), level_code="2", contract_type=contract
    )

    assert proration.paid_until == until
