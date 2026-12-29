"""The public error contract: bad input fails early, nothing leaks untyped.

An integration catches :class:`~italian_payroll_engine.PayrollEngineError`.  Input the
engine cannot use must be rejected when it is built, with
:class:`~italian_payroll_engine.InvalidInputError`; a calculation either returns a
result or raises a typed engine error, never a bare ``ValueError`` or
``AttributeError``; a feature the catalog declares computed must not be
refused as out of scope.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    DataIntegrityError,
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    MissingRuleError,
    OutOfScopeError,
    PayrollEngine,
    PayrollEngineError,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.events import FringeEvent, InpsSicknessBase
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.results import BlockerCode, CalculationDecision
from tests.integration.italian_payroll_engine.sickness.builders import (
    C3_MONTHLY,
    metalmeccanico_c3,
    sickness_episode,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import (
    SeniorityGapRepository,
    new_hire,
)

_ENGINE = PayrollEngine.bundled()
_EMPLOYER = EmployerProfile(headcount=Headcount(50))


def _regular(
    employment: Employment, month: int, facts: PeriodFacts | None = None
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=employment,
            employer=_EMPLOYER,
            facts=facts or PeriodFacts(),
        )
    )


def _grafica_e(month: int, months_of_service: int | None) -> Employment:
    """Grafica editoria AIEG, level E, seniority known on the run month.

    The base pay of every month of 2026 is in the bundle; the seniority
    amount series starts on 1 July 2026 and the months before are a gap
    the data declares ``missing``.

    Returns:
        The employment, with ``months_of_service`` as of the run month.
    """
    return Employment(
        ccnl_id="grafica-editoria-aieg",
        level_code="E",
        seniority=(
            None
            if months_of_service is None
            else SeniorityFact(
                months_of_service, date(2026, month, 1), SenioritySource.PAYSLIP
            )
        ),
        contract_type=Permanent(),
    )


def _seniority_decision(result: PeriodResult) -> CalculationDecision:
    (decision,) = [d for d in result.decisions if d.capability == "seniority"]
    return decision


def test_rule_series_not_yet_valid_without_seniority_is_a_missing_fact() -> None:
    """Level E in June 2026, seniority not given.

    No increment is counted without the fact, so the missing amount series
    is never read: the run returns a result whose seniority is a missing
    fact, not payable.
    """
    result = _regular(_grafica_e(6, None), month=6)

    decision = _seniority_decision(result)
    assert decision.reason_code == "required_fact_missing"
    assert decision.amount is None
    assert (BlockerCode.MISSING_FACT, "seniority", "seniority") in {
        (b.code, b.feature, b.detail) for b in result.blockers
    }
    assert result.is_payable is False


def test_rule_series_not_yet_valid_with_zero_increments_is_computed() -> None:
    """Level E in June 2026, no month of service: no increment is due.

    Zero increments pay zero whatever the amount of one increment, so the
    run does not read the series and confirms a zero seniority.
    """
    result = _regular(_grafica_e(6, 0), month=6)

    decision = _seniority_decision(result)
    assert decision.reason_code == "zero_confirmed"
    assert decision.amount == Decimal(0)


def test_increments_due_where_the_series_is_missing_raise_a_typed_error() -> None:
    """Level E in June 2026, ten years of service: five increments due.

    With their amount before July 2026 declared missing, the run raises
    :class:`MissingRuleError` naming the CCNL, the feature, the date, the
    declared gap and the first date the amount is known.
    """
    engine = PayrollEngine(repository=SeniorityGapRepository())
    with pytest.raises(MissingRuleError) as raised:
        engine.calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 6),
                payment_date=date(2026, 6, 27),
                employment=_grafica_e(6, 120),
                employer=_EMPLOYER,
            )
        )

    error = raised.value
    assert isinstance(error, PayrollEngineError)
    assert error.code == "missing_rule"
    assert error.ruleset == "grafica-editoria-aieg"
    assert error.feature == "seniority"
    assert error.as_of == date(2026, 6, 1)
    assert error.gap_kind == "missing"
    assert error.remediation is not None
    assert "2026-07-01" in error.remediation


@pytest.mark.parametrize("month", [6, 7])
def test_increments_of_the_bundle_are_paid_either_side_of_july(month: int) -> None:
    """Level E in June and July 2026, ten years of service: five increments.

    Source: CCNL 19 January 2021, Parte seconda Art. 9, level E 10.33 EUR
    a biennium, at most five; the July 2026 table of kitech.it repeats it.
    Ten years (120 months) mature 1 + (120 - 24) // 24 = 5 increments:
    5 x 10.33 = 51.65 EUR.
    """
    result = _regular(_grafica_e(month, 120), month=month)

    decision = _seniority_decision(result)
    assert decision.reason_code == "increments_applied"
    assert decision.amount == Decimal("51.65")


def test_run_before_the_first_tranche_raises_a_typed_error() -> None:
    """Università, tecnologi, January 2026.

    The bundle has the tecnologi pay tables from 25 February 2026: a run of January
    has no base salary and raises :class:`MissingRuleError`, not a bare
    ``ValueError``.
    """
    employment = Employment(
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        seniority=None,
        contract_type=Permanent(),
    )

    with pytest.raises(MissingRuleError) as raised:
        _regular(employment, month=1)

    error = raised.value
    assert error.ruleset == "universita-tecnologi-aran"
    assert error.feature == "base_salary"
    assert error.as_of == date(2026, 1, 1)
    assert error.gap_kind is None
    assert error.remediation is not None
    assert "2026-02-25" in error.remediation


def test_period_facts_reject_an_event_that_is_not_a_work_event() -> None:
    """An object that is not a work event is rejected with its position."""
    with pytest.raises(InvalidInputError) as raised:
        PeriodFacts(events=(object(),))  # type: ignore[arg-type]

    assert raised.value.field == "PeriodFacts.events[0]"
    assert raised.value.remediation is not None


def test_employment_rejects_a_role_that_is_not_a_string() -> None:
    """A role code that is not a string is rejected, not ignored."""
    with pytest.raises(InvalidInputError) as raised:
        Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            roles=frozenset({1}),  # type: ignore[arg-type]
            contract_type=Permanent(),
        )

    assert raised.value.field == "Employment.roles[1]"


def test_sickness_after_earlier_sick_days_is_computed() -> None:
    """The catalog declares sickness computed, after earlier sick days too.

    Metalmeccanico C3 operaio, 2158.26 EUR a month, daily quota by 26:
    83.01 EUR a day.  Ten sick days from Monday 2 February 2026 (eight of
    them Monday to Saturday); the March episode, Monday 9 to Friday 13, is a
    relapse of it, so its days are days 11 to 15 of one episode: no waiting
    period, INPS 50% (days 4-20), CCNL integration to 100%.

    The February episode states the pay of January, the month before it:
    2158.26 over 27 days worked or paid; the relapse takes that base.

    By hand: five days 2158.26 * 5 / 26 = 415.05 deducted and paid back;
    RMGG 2158.26 / 27 + 2158.26 / 12 / 25 = 87.1298 (INPS circ.
    134368/1981 point 11.3), INPS 5 * 0.50 * 87.1298 = 217.82.  The
    CCNL integrates the net, so the INPS counts for 217.82 / (1 - 0.0949) =
    240.66 and the employer pays 415.05 - 240.66 = 174.39.
    """
    hired = date(2024, 1, 1)
    employment = replace(
        metalmeccanico_c3(WorkerCategory.OPERAIO),
        employment_period=EmploymentPeriod(hired, probation_until=date(2024, 1, 31)),
    )
    february = sickness_episode(
        "2026-02-02",
        date(2026, 2, 2),
        date(2026, 2, 11),
        inps_base=InpsSicknessBase(C3_MONTHLY, Decimal(0), paid_days=27),
    )
    first = _regular(employment, 2, PeriodFacts(events=(february,)))
    relapse = sickness_episode(
        "2026-03-09", date(2026, 3, 9), date(2026, 3, 13), relapse_of="2026-02-02"
    )

    result = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=employment,
            employer=_EMPLOYER,
            facts=PeriodFacts(events=(relapse,)),
            opening_state=first.closing_state,
        )
    )

    amounts = {
        item.kind: item.amount for item in result.pay_items if "_evt" in item.item_id
    }
    assert amounts == {
        "absence_deduction": Decimal("415.05"),
        "sickness_inps_item": Decimal("217.82"),
        "sickness_item": Decimal("174.39"),
    }
    (decision,) = (d for d in result.decisions if d.capability == "sickness")
    assert decision.reason_code == "sickness_episode_paid"


def test_sickness_for_a_whole_month_is_computed() -> None:
    """Metalmeccanico C3 operaio, sick from 1 to 31 July 2026.

    The episode is lawful input (art. 2110 c.c.): it suspends the pay of the
    whole month, 27 working days by 26, so the run deducts that pay, rounded
    once, and no more.
    """
    episode = sickness_episode("2026-07-01", date(2026, 7, 1), date(2026, 7, 31))
    result = _regular(
        metalmeccanico_c3(WorkerCategory.OPERAIO), 7, PeriodFacts(events=(episode,))
    )
    (base,) = (i for i in result.pay_items if i.kind == "base_salary_earning")
    assert result.unpaid_absence_deduction == base.amount
    assert result.paid_gross == result.period_gross - base.amount


def test_negative_net_is_out_of_scope_not_a_data_integrity_error() -> None:
    """Commercio level 7, 20 hours of 40 a week, March 2026, 20,000 EUR fringe.

    The fringe benefit enters the INPS base (art. 51 c. 3 TUIR, art. 12
    L. 153/1969) and the employee share is withheld "sulla retribuzione
    corrisposta al lavoratore stesso alla scadenza del periodo di paga cui
    il contributo si riferisce" (L. 218/1952 art. 19,
    https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1952-04-04;218~art19).
    The share on a 20,000 EUR fringe exceeds the part-time monthly pay, so
    the pay cannot cover it.  IRPEF is capped and carried;
    the INPS share is not, and carrying it is not modelled: the run is
    refused as out of scope, never as a corrupt bundle.
    """
    employment = Employment(
        ccnl_id="commercio-confcommercio",
        level_code="7",
        seniority=new_hire(),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        contract_type=Permanent(),
    )
    fringe = FringeEvent(date(2026, 3, 10), Decimal(20_000))
    with pytest.raises(OutOfScopeError, match=r"net pay of the run is -") as exc:
        _regular(employment, 3, PeriodFacts(events=(fringe,)))
    assert not isinstance(exc.value, DataIntegrityError)
    assert exc.value.code == "out_of_scope"
    assert exc.value.reason == "negative_net"
