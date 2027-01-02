"""Private pharmacies, the end of the employment: arts. 7, 72, 79 and 80.

CCNL of 7 September 2021, PDF pp. 10 and 27-29.  Level 4 with three increments:
1,604.70 in an urban pharmacy and 1,564.01 in a subsidised rural one.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import (
    NightShiftEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
    TerminationTFREvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    both,
    pharmacist,
    pharmacy_run,
    total,
)

_END = date(2026, 3, 31)
_HIRED = date(2020, 1, 1)


@both("2806.93", "2735.73")
def test_the_heirs_have_the_notice_indemnity(ccnl: str, amount: Decimal) -> None:
    """Art. 72: the TFR and "l'indennità sostitutiva del preavviso" to the heirs.

    45 days of M + M / 12 + (M - 10.33) / 12: 1,871.29 x 1.5 and 1,823.82 x 1.5.
    """
    worker = replace(
        pharmacist(ccnl, hired=_HIRED),
        employment_period=EmploymentPeriod(_HIRED, _END, TerminationCause.DEATH),
    )
    result = pharmacy_run(worker, 3, NoticeIndemnityEvent(_END))

    assert total(result, "_evt0") == amount
    assert total(result, "tfr_2026") > 0


@both("128.56", "125.17")
def test_a_dismissal_in_probation_owes_the_rest(ccnl: str, amount: Decimal) -> None:
    """Art. 7 c. 3: "senza preavviso ma con la corresponsione delle indennità".

    Hired on 2 March: no notice, a twelfth of the thirteenth and of the ferie, M / 12
    each, and the month.
    """
    hired = date(2026, 3, 2)
    worker = replace(
        pharmacist(ccnl, hired=hired),
        employment_period=EmploymentPeriod(
            hired,
            _END,
            TerminationCause.DISMISSAL,
            just_cause=False,
            probation_until=date(2026, 4, 15),
        ),
    )
    result = pharmacy_run(worker, 3, NoticeIndemnityEvent(_END))

    assert total(result, "_evt0") == 0
    assert total(result, "extra_month_thirteenth") == amount
    assert total(result, "leave_ferie") == amount


@both("13.15", "13.15")
def test_a_tfr_paid_late_has_the_legal_interest(ccnl: str, amount: Decimal) -> None:
    """Art. 80: 5,000.00 paid after 60 days, 5,000 x 1.60% x 60 / 365.

    1.60% is the legal rate of 2026 (decree of 10 December 2025).
    """
    worker = replace(
        pharmacist(ccnl, hired=_HIRED),
        employment_period=EmploymentPeriod(
            _HIRED, _END, TerminationCause.RESIGNATION, just_cause=False
        ),
    )
    severance = TerminationTFREvent(
        _END,
        amount=Decimal(5000),
        separate_tax_rate=Decimal("0.23"),
        official_rate=Decimal("0.016"),
    )
    result = pharmacy_run(worker, 3, severance, paid_on=date(2026, 5, 30))

    assert total(result, "tfr_interest") == amount


@both("1542.75", "1502.06")
def test_overtime_and_some_nights_are_out_of_the_tfr(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 79: out "i compensi per lavoro straordinario" and the night service.

    "sempre che non si tratti di servizio notturno permanente": the worker of every
    night has the premium, 14.27 or 13.89, in the base.
    """
    day = date(2026, 3, 10)
    extra = OvertimeEvent(day, Decimal(10), kind=OvertimeKind.WEEKDAY)
    night = NightShiftEvent(day, hours=Decimal(8), service="doors_open", regular=False)

    def base(*events: OvertimeEvent | NightShiftEvent) -> Decimal:
        result = pharmacy_run(pharmacist(ccnl), 3, *events)
        (tfr,) = (d for d in result.decisions if d.capability == "tfr")
        return Decimal(str(tfr.inputs["base"]))

    assert base(extra) == amount
    assert base(night) == amount
    assert base(replace(night, regular=True)) - amount == total(
        pharmacy_run(pharmacist(ccnl), 3, night), "_evt0"
    )
