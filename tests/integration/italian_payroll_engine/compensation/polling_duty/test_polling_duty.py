"""Electoral duty on rest days and holidays: a daily quota each, or a rest.

L. 69/1992 art. 1: "specifiche quote retributive, in aggiunta alla ordinaria
retribuzione mensile, ovvero [...] riposi compensativi, per i giorni festivi
o non lavorativi".  Commercio art. 214 (2026 text, PDF p. 226): the daily
quota is the monthly pay over 26 "in tutti i casi", art. 90 (p. 95) the same
for a part-time worker's own monthly pay.  A level 4 of March 2026: 1,257.46
+ 524.22 + 2.07 = 1,783.75 a month, 68.61 a day.
"""

from __future__ import annotations

from dataclasses import replace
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.polling_duty.handlers import (
    DUTY_PAID,
    DUTY_RESTED,
    REST_UNSTATED,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import PollingDutyEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2026, 1, 1)
_PAY = Decimal("1783.75")
#: Saturday and Sunday of a poll in March.
_SATURDAY, _SUNDAY = date(2026, 3, 21), date(2026, 3, 22)
_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(_HIRED, None),
    seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
    pension_fund=NoPensionFund(),
    roles=frozenset(),
)


def _run(
    *events: object, employment: Employment = _EMPLOYMENT, month: int = 3
) -> PeriodResult:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=employment,
            employer=EmployerProfile(
                headcount=Headcount(20), provincial_pay_element=False
            ),
            facts=PeriodFacts(events=events),  # type: ignore[arg-type]
        )
    )
    assert isinstance(result, PeriodResult)
    return result


def _duty(result: PeriodResult) -> CalculationDecision:
    (decision,) = [d for d in result.decisions if d.capability == "polling_duty"]
    return decision


def _account(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


@pytest.mark.census("commercio-confcommercio")
def test_two_days_are_paid_two_daily_quotas_on_top_of_the_month() -> None:
    """2 x 1,783.75 / 26 = 137.2115, 137.21 (not 2 x 68.61 = 137.22)."""
    paid = _run(PollingDutyEvent((_SATURDAY, _SUNDAY), compensatory_rest=False))
    decision = _duty(paid)

    assert paid.period_gross == _PAY + Decimal("137.21")
    assert decision.amount == Decimal("137.21")
    assert decision.reason_code == DUTY_PAID
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule == "law/polling-duty:l69-1992-art1"
    assert decision.rule_version == "2026"
    assert decision.inputs == {
        "days": "2026-03-21,2026-03-22",
        "monthly": _PAY,
        "divisor": Decimal(26),
    }


@pytest.mark.census("commercio-confcommercio")
def test_the_quota_is_ordinary_pay_in_the_inps_irpef_and_tfr_bases() -> None:
    """One day, 68.61: 1,852.36 of pay in every base.

    TFR: 1,852.36 / 13.5 = 137.21 less 0.50% of 1,852.36 = 9.26, 127.95;
    without the day 132.13 - 8.92 = 123.21.
    """
    plain = _run()
    paid = _run(PollingDutyEvent((_SUNDAY,), compensatory_rest=False))
    tfr = AccountKind.TFR_ACCRUAL

    assert paid.period_gross == Decimal("1852.36")
    assert _account(plain, tfr) == Decimal("123.21")
    assert _account(paid, tfr) == Decimal("127.95")
    for account in (AccountKind.EMPLOYEE_CONTRIBUTIONS, AccountKind.ORDINARY_TAX):
        assert abs(_account(paid, account)) > abs(_account(plain, account))
    assert _account(paid, AccountKind.SUBSTITUTE_TAX) == 0
    (item,) = [i for i in paid.pay_items if i.kind == "one_off_earning"]
    assert item.item_id.endswith("_polling_duty")
    assert (item.quantity, item.amount) == (Decimal(1), Decimal("68.61"))
    assert item.source == (
        "electoral duty on rest days or holidays: 2026-03-22 (L. 69/1992 art. 1)"
    )
    (entry,) = [e for e in paid.ledger_entries if e.source_item_id == item.item_id]
    assert entry.entry_id == f"cash_{item.item_id}"
    assert (entry.account, entry.amount) == (
        AccountKind.CASH_EARNINGS,
        Decimal("68.61"),
    )
    assert entry.pay_item_kind == "one_off_earning"
    assert entry.policy_decision_id == "it/earning/ordinary"


@pytest.mark.census("commercio-confcommercio")
def test_a_compensatory_rest_pays_and_deducts_nothing() -> None:
    """The rest is taken on a paid working day: the month is unchanged."""
    plain = _run()
    rested = _run(PollingDutyEvent((_SATURDAY, _SUNDAY), compensatory_rest=True))
    decision = _duty(rested)

    assert (rested.period_gross, rested.period_net) == (_PAY, plain.period_net)
    assert (decision.reason_code, decision.amount) == (DUTY_RESTED, Decimal(0))
    assert decision.inputs == {"days": "2026-03-21,2026-03-22"}


@pytest.mark.census("commercio-confcommercio")
def test_an_unstated_choice_blocks_and_pays_nothing() -> None:
    """Neither pay nor rest is guessed: the missing fact is reported."""
    result = _run(PollingDutyEvent((_SATURDAY, _SUNDAY)))
    (issue,) = [i for i in result.issues if i.code == REST_UNSTATED]

    assert result.period_gross == _PAY
    assert issue.fact == "compensatory_rest"
    assert issue.capability == "polling_duty"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert issue.message == (
        "whether the electoral duty of 2026-03-21,2026-03-22 is paid or given back "
        "as rest is not stated (PollingDutyEvent.compensatory_rest): nothing is paid"
    )


@pytest.mark.census("commercio-confcommercio")
def test_a_part_timer_is_paid_a_26th_of_the_part_time_pay() -> None:
    """20 of 40 hours: 891.88 a month, 891.88 / 26 = 34.30 (art. 90)."""
    part_time = replace(
        _EMPLOYMENT,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    event = PollingDutyEvent((_SUNDAY,), compensatory_rest=False)

    assert _duty(_run(event, employment=part_time)).amount == Decimal("34.30")


def test_a_partly_employed_month_does_not_reduce_the_quota() -> None:
    """Hired on 16 March: the day is still a 26th of the whole month."""
    hired = date(2026, 3, 16)
    late = replace(
        _EMPLOYMENT,
        employment_period=EmploymentPeriod(hired, None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    event = PollingDutyEvent((_SUNDAY,), compensatory_rest=False)

    assert _duty(_run(event, employment=late)).amount == Decimal("68.61")


@pytest.mark.census("commercio-confcommercio")
def test_a_holiday_on_a_sunday_keeps_its_own_quota() -> None:
    """1 November 2026, a Sunday: the holiday and the duty are paid apart.

    From November the base is 1,292.46: 1,818.75 / 26 = 69.95 for the duty.
    Art. 154 pays two quotas on that Sunday, Ognissanti and the 4 November
    celebrated on it: 2 x 1,818.75 / 26 = 139.90, with or without the duty.
    """
    result = _run(
        PollingDutyEvent((date(2026, 11, 1),), compensatory_rest=False), month=11
    )
    (holiday,) = [d for d in result.decisions if d.capability == "sunday_holiday"]

    assert _duty(result).amount == Decimal("69.95")
    assert holiday.amount == Decimal("139.90")
    assert result.period_gross == Decimal("2028.60")


@pytest.mark.parametrize(
    ("ccnl_id", "level", "divisor"),
    [
        # Absence rule by the day, not Commercio's.
        ("metalmeccanico-federmeccanica", "C3", Decimal(26)),
        # Absences by the hour: the divisor of the holidays on a Sunday.
        ("chimica-farmaceutica-federchimica", None, Decimal(25)),
        # A quota of the hours of the month and no holiday divisor.
        ("tessile-pmi-uniontessile", None, None),
    ],
)
def test_the_divisor_is_the_one_of_the_ccnl(
    ccnl_id: str, level: str | None, divisor: Decimal | None
) -> None:
    """The mechanism is the law's: every CCNL with a daily quota pays it."""
    ccnl = load_ccnl(ccnl_id)
    employment = replace(
        _EMPLOYMENT, ccnl_id=ccnl_id, level_code=level or ccnl.levels[0].code
    )
    event = PollingDutyEvent((_SUNDAY,), compensatory_rest=False)
    if divisor is None:
        with pytest.raises(MissingRuleError) as caught:
            _run(event, employment=employment)
        assert caught.value.feature == "polling_duty"
        return
    decision = _duty(_run(event, employment=employment))
    assert decision.inputs["divisor"] == divisor
    assert decision.amount
