"""Logistica, a month of a leave without pay.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 21 c. 4 (p. 43), family leave: "non ha diritto a retribuzione alcuna";
- art. 26 c. 3 (p. 47), leave of a worker treated for alcoholism: "non
  decorrerà retribuzione";
- art. 31 c. 1 (p. 49), licence withdrawn: the post is kept for six months
  "senza percepire retribuzione alcuna";
- art. 54 c. 2 (p. 65), leave of a worker treated for addiction: "senza
  corresponsione della retribuzione";
- art. 78 cc. 2-3 (p. 96, Sezione seconda), leave "per comprovate e riconosciute
  necessità personali e familiari": the leaves of the article "non comportano
  retribuzione, né maturazione di alcun effetto contrattuale".

A holiday on a day off is paid a further day (art. 60 c. 2) also in the absences
of c. 3, up to the "permessi per giustificati motivi"; it names no aspettativa,
and arts. 26, 54, 63 A c. 9 and 78 owe no pay.  Art. 26 is of the Capitolo II,
common to the sections; the transitional rule of art. 54 extends that article to
the Sezione seconda.

15 August 2026 is a Saturday: C3 2,021.61 / 22 = 91.89, 3rd Super 2,000.37 / 22
= 90.93.  1 November is a Sunday: Sezione seconda, 77.75 and 76.94 at 1/26.

July 2026, hired in 2025.  C3: 1,971.61 of minimo, 50.00 of EPA and 10.04 of
the EDR of 2021, 2,031.65.  3rd Super: 2,010.37, the 10.00 of the EDR in it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_START = date(2025, 1, 1)
_CCNLS = ("logistica-trasporto-confetra", "logistica-trasporto-confetra-viaggiante")
_JULY = (date(2026, 7, 1), date(2026, 7, 31), 23)
_AUGUST = (date(2026, 8, 1), date(2026, 8, 31), 21)
_NOVEMBER = (date(2026, 11, 1), date(2026, 11, 30), 21)
_UNPAID = ("drug_rehabilitation", "alcohol_rehabilitation", "leave_after_comporto")
_NEED = "personal_or_family_leave"
_UNSTATED = "holiday_absence_reason_unstated"
_DAY = {"3S": Decimal("90.93"), "C3": Decimal("91.89")}
_DAY_TWO = {"3S": Decimal("76.94"), "C3": Decimal("77.75")}
_EDR = {"3S": Decimal("10.00"), "C3": Decimal("10.04")}
_TFR_TWO = {"3S": Decimal("6.00"), "C3": Decimal("6.06")}
_PAY = {"3S": Decimal("2010.37"), "C3": Decimal("2031.65")}


_BOTH = pytest.mark.parametrize(
    ("ccnl_id", "level"),
    [
        ("logistica-trasporto-confetra", "3S"),
        ("logistica-trasporto-confetra-viaggiante", "C3"),
    ],
)


def _leave(
    ccnl_id: str,
    level: str,
    span: tuple[date, date, int],
    reason: str | None = None,
    *,
    legacy: bool = False,
    suspends: bool | None = True,
) -> PeriodResult:
    """Run a month spent whole in a leave without pay.

    Returns:
        The result of the run.
    """
    first, last, days = span
    leave = AbsenceEvent(
        first,
        Decimal(8 * days),
        end_date=last,
        working_days=days,
        suspends_accrual=suspends,
        no_pay_due=True,
        reason=reason,
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, first.month),
            payment_date=last,
            facts=PeriodFacts(events=(leave,)),
            employment=Employment(
                ccnl_id=ccnl_id,
                roles=frozenset(),
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_START, None),
                seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
        )
    )


def _holiday(result: PeriodResult) -> Decimal:
    amounts = (i.amount for i in result.pay_items if "sunday_holiday" in i.item_id)
    return sum(amounts, Decimal(0))


def _paid(result: PeriodResult) -> Decimal:
    return result.period_gross - result.unpaid_absence_deduction


def _accrued(result: PeriodResult) -> tuple[Decimal, Decimal, Decimal]:
    """Return the TFR of the run, its twelfths of ferie and the ratei of the 13th.

    Returns:
        The three amounts.
    """
    items = result.pay_items
    tfr = (i.amount for i in items if i.kind == "tfr_accrual_item")
    accrual = result.closing_state.accrual
    ferie = (
        b.accrued_twelfths for b in accrual.leave.balances if b.bucket.value == "ferie"
    )
    windows = (
        w.matured for w in accrual.extra_month_windows if w.kind.value == "thirteenth"
    )
    zero = Decimal(0)
    return sum(tfr, zero), sum(ferie, zero), sum(windows, zero)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@_BOTH
def test_a_month_of_the_leave_pays_nothing(ccnl_id: str, level: str) -> None:
    """The whole month is deducted, the EDR of 2021 included."""
    result = _leave(ccnl_id, level, _JULY)

    assert result.period_gross == result.unpaid_absence_deduction == _PAY[level]
    assert result.period_net == Decimal(0)


@pytest.mark.parametrize("reason", _UNPAID)
@_BOTH
def test_the_leave_of_a_treatment_owes_no_holiday(
    ccnl_id: str, level: str, reason: str
) -> None:
    """Arts. 26, 54 and 63 A c. 9: nothing for 15 August, nor the EDR of 2021."""
    result = _leave(ccnl_id, level, _AUGUST, reason)

    assert _holiday(result) == Decimal(0)
    assert result.period_gross == result.unpaid_absence_deduction == _PAY[level]
    assert _UNSTATED not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("reason", "asked"), [(None, True), ("family_leave", False), (_NEED, False)]
)
@_BOTH
def test_another_leave_keeps_the_holiday(
    ccnl_id: str, level: str, reason: str | None, asked: bool
) -> None:
    """Arts. 20 and 21: 91.89 and 90.93; a leave without a reason has a notice.

    Art. 78 is of the Sezione seconda alone: its reason changes nothing here.
    """
    result = _leave(ccnl_id, level, _AUGUST, reason)

    assert _holiday(result) == _DAY[level]
    notices = [i.blocks for i in result.issues if i.code == _UNSTATED]
    assert notices == ([False] if asked else [])


@pytest.mark.parametrize(
    ("reason", "paid"),
    [
        ("drug_rehabilitation", False),
        ("alcohol_rehabilitation", False),
        ("leave_after_comporto", False),
        ("family_leave", True),
        (_NEED, False),
    ],
)
@_BOTH
def test_the_leaves_of_the_section_two(
    ccnl_id: str, level: str, reason: str, paid: bool
) -> None:
    """1 November 2026: a twenty-sixth, but nothing in the four aspettative."""
    result = _leave(ccnl_id, level, _NOVEMBER, reason, legacy=True)

    assert _holiday(result) == (_DAY_TWO[level] if paid else Decimal(0))


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_the_leaves_that_stop_the_seniority(ccnl_id: str) -> None:
    """Four reasons in both sections; the leave of art. 78 c. 2 in the second."""
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    assert rules.legacy_section_absence_rules is not None
    general, two = (
        {r.reason: (r.suspends_accrual, r.tfr_accrues) for r in clause.reasons}
        for clause in (rules.absence_rules, rules.legacy_section_absence_rules)
    )

    assert {**general, _NEED: (True, False)} == two
    assert two == {
        **dict.fromkeys((*_UNPAID, _NEED), (True, False)),
        "suspension_after_leave": (True, True),
    }


@_BOTH
def test_a_leave_for_personal_needs_has_no_effect(ccnl_id: str, level: str) -> None:
    """Art. 78 cc. 2-3, November 2026, all of it in the leave.

    Without the reason 1 November is paid beside the EDR of 2021: 76.94 + 10.00 =
    86.94, and 77.75 + 10.04 = 87.79.  Their TFR is 86.94 / 13.5 = 6.44 less
    0.50% of 87 = 0.44, 6.00; and 6.50 - 0.44 = 6.06.  With the reason: no pay, no
    TFR, no ferie and no rateo of the thirteenth, ten in place of eleven.
    """
    unstated = _leave(ccnl_id, level, _NOVEMBER, legacy=True, suspends=None)
    stated = _leave(ccnl_id, level, _NOVEMBER, _NEED, legacy=True, suspends=None)

    assert _paid(unstated) == _DAY_TWO[level] + _EDR[level]
    assert _accrued(unstated) == (_TFR_TWO[level], Decimal(22), Decimal(11))
    assert _UNSTATED in {i.code for i in unstated.issues}
    assert _paid(stated) == stated.period_net == Decimal(0)
    assert _accrued(stated) == (Decimal(0), Decimal(0), Decimal(10))
    assert _UNSTATED not in {i.code for i in stated.issues}


@_BOTH
def test_the_end_of_the_leave_asks_for_the_seniority(ccnl_id: str, level: str) -> None:
    """To 20 November: a notice, so the increments do not count the leave."""
    span = (date(2026, 11, 1), date(2026, 11, 20), 15)
    result = _leave(ccnl_id, level, span, _NEED, legacy=True)

    assert [i.blocks for i in result.issues if i.code == "leave_in_seniority"] == [
        False
    ]
