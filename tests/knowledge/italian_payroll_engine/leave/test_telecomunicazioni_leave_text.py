"""Telecomunicazioni: ferie, reduced hours, conto ore and time bank.

Coordinated text of the CCNL of 11 November 2025.  Art. 31 c. 1, PDF p. 84:
"quattro settimane corrispondenti a ventiquattro giorni lavorativi", 25 days
over ten years; c. 6: a twelfth a month, "la frazione di mese superiore a
quindici giorni" being a whole one; c. 8: the ferie left are paid at the end.
Art. 26 c. 9, pp. 74-75: 72 hours a year, eight more with 15 or more shifts a
week; c. 12: the hours not taken go to a "Conto ore individuale per un ulteriore
periodo di 18 mesi" and are then paid "con la retribuzione in atto nel mese di
scadenza".  Art. 28 c. 6, p. 78: four days a year for the abolished holidays.
Banca ore, p. 83: half of the premium at once and the rest as the conto ore.

Level C1: 76.49 a day over 26 and 11.4956 an hour over 173.  Ten hours are
114.96.  Out on 20 June: two days of ferie are 152.98; the June share of the
reduced hours is 6 x 20/30 = 4 hours, 45.98, and of the abolished holidays
32/12 = 2.67 hours, 30.65.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    ArrearsEvent,
    LeaveBucket,
    LeaveTakenEvent,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    PeriodState,
    TerminationCause,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    events_pay,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")


def _accrued(**employment: int | bool | None) -> dict[str, Decimal]:
    result = run_tlc(employment=employment)
    return {
        b.bucket.value: round(b.accrued_twelfths / 12, 2) for b in result.leave_balances
    }


def _opening(bucket: str, year: int, month: int | None = None) -> PeriodState:
    """Return a state with ten hours left of a year.

    Returns:
        The opening state.
    """
    left = LeaveBalance(bucket, year, Decimal(120), Decimal(0), accrual_month=month)  # type: ignore[arg-type]
    zero = PeriodState.zero()
    return replace(zero, accrual=replace(zero.accrual, leave=LeaveAccount((left,))))


def test_a_month_accrues_a_twelfth_of_each_account() -> None:
    """24 days, 72 hours and 32 hours a year."""
    assert _accrued(weekly_shifts=10) == {
        "ferie": Decimal(2),
        "rol": Decimal(6),
        "ex_festivita": Decimal("2.67"),
    }


@pytest.mark.parametrize(
    ("qualifying", "hours"), [(None, "6.67"), (False, "6.00"), (True, "6.67")]
)
def test_fifteen_shifts_a_week_accrue_eighty_hours(
    qualifying: bool | None, hours: str
) -> None:
    """Art. 26 c. 9 p. 75 requires a qualifying roster.

    'comprendendo il turno notturno e/o quelli di sabato e domenica'.
    72 / 12 = 6 hours without a qualifying roster; (72 + 8) / 12 = 6.67 with it.
    Eight hours at 1988.73 / 173 are EUR 91.96 if paid out.
    """
    facts = {"weekly_shifts": 15}
    if qualifying is not None:
        facts["qualifying_shifts"] = qualifying
    result = run_tlc(employment=facts)
    (rol,) = [b for b in result.leave_balances if b.bucket.value == "rol"]
    assert round(rol.accrued_twelfths / 12, 2) == Decimal(hours)
    notices = [
        i for i in result.issues if i.code == "leave_qualifying_rotation_assumed"
    ]
    if qualifying is None:
        (notice,) = notices
        assert not notice.blocks
        assert "Employment.qualifying_shifts" in notice.message
        assert not rol.exact
    else:
        assert not notices
        assert rol.exact


@pytest.mark.parametrize(
    ("hired", "paid"), [(date(2016, 4, 1), "160.84"), (date(2016, 3, 1), "169.59")]
)
def test_twenty_five_days_over_ten_years(hired: date, paid: str) -> None:
    """Art. 31 c. 1 p. 84: 'oltre dieci anni'.

    Ten years end on 1 March 2026 for the second worker: during March the
    service is over ten years. Art. 41 p. 104 adds four or five EUR 25.56
    steps: EUR 2090.97 or 2116.53 monthly. 24 / 12 x 2090.97 / 26 = 160.84;
    25 / 12 x 2116.53 / 26 = 169.59.
    """
    result = run_tlc(hired=hired, ended=date(2026, 3, 31))
    assert cents(result, "leave_ferie") == {"leave_ferie": paid}


def test_five_day_vacation_uses_six_day_units() -> None:
    """Art. 31 c. 1 p. 84: a five-day week's vacation days count for 1.2 each.

    One day uses 1.2 of March's two days; the remaining 0.8 on exit is
    0.8 x EUR 1988.73 / 26 = EUR 61.19, after EUR 91.79 of balance value used.
    """
    used = LeaveTakenEvent(date(2026, 3, 5), LeaveBucket.FERIE, Decimal("1.2"))
    result = run_tlc(
        ended=date(2026, 3, 31),
        events=(used,),
        employment={"full_time_week_days": 5},
    )
    assert cents(result, "leave_ferie") == {"leave_ferie": "61.19"}


def test_exit_recovers_excess_vacation() -> None:
    """Art. 31 c. 6 p. 84: recover the pay of excess vacation at exit.

    Three six-day-account days used less the March twelfth (24 / 12 = 2)
    leaves one to recover: EUR 1988.73 / 26 = EUR 76.49.
    """
    days = LeaveTakenEvent(date(2026, 3, 5), LeaveBucket.FERIE, Decimal(3))
    period = EmploymentPeriod(
        date(2026, 3, 1),
        date(2026, 3, 31),
        TerminationCause.DISMISSAL,
        just_cause=False,
        recover_excess_ferie=True,
    )
    result = run_tlc(period=period, events=(days,))
    assert cents(result, "leave_ferie") == {"leave_ferie": "-76.49"}


def test_noncreditable_absence_recovers_prior_excess_vacation() -> None:
    """Art. 31 c. 6 p. 84: recover excess after a non-creditable absence.

    One reconciled excess day paid in February was EUR 1988.73 / 26 = 76.49;
    on the continuing employment March cash gross is EUR 1912.24.
    """
    recovered = ArrearsEvent(
        date(2026, 3, 5),
        Decimal("76.49"),
        reference_period=PeriodId(2026, 2),
        recover_overpayment=True,
    )
    result = run_tlc(events=(recovered,))
    assert events_pay(result) == ["-76.49"]
    assert result.paid_gross == Decimal("1912.24")


def test_crm_flex_deficit_uses_stated_permit_hours() -> None:
    """CRM Art. 1 B.1 p. 130: use ROL/ex-holiday hours for the certified deficit.

    An eight-hour deficit covered by existing ROL consumes 8 hours, worth
    8 x EUR 1938.73 / 173 = EUR 89.65 at April C1, without cutting pay.
    """
    deficit = LeaveTakenEvent(date(2026, 4, 8), LeaveBucket.ROL, Decimal(8))
    result = run_tlc(
        4,
        level="CRM-C1",
        employer={"subsector": "crm_bpo"},
        opening=_opening("rol", 2025),
        events=(deficit,),
    )
    (used,) = [
        b
        for b in result.leave_balances
        if b.bucket == LeaveBucket.ROL and b.year == 2025
    ]
    assert used.taken_twelfths == 8 * 12
    assert result.paid_gross == Decimal("1938.73")


def test_the_last_payslip_pays_what_is_left() -> None:
    """Out on 20 June, with the accounts of June alone."""
    result = run_tlc(6, ended=date(2026, 6, 20))

    assert cents(result, "leave_ferie", "leave_rol", "leave_ex_festivita") == {
        "leave_ferie": "152.98",
        "leave_rol": "45.98",
        "leave_ex_festivita": "30.65",
    }


@pytest.mark.parametrize(
    ("month", "paid"), [(5, "0.00"), (6, "114.96")], ids=["before", "due"]
)
def test_the_hours_of_2024_are_paid_in_june_2026(month: int, paid: str) -> None:
    """18 months from the end of 2024."""
    result = run_tlc(month, opening=_opening("rol", 2024))

    assert cents(result, "leave_rol") == {"leave_rol": paid}


@pytest.mark.parametrize(
    ("month", "paid"), [(4, "0.00"), (5, "114.96")], ids=["before", "due"]
)
def test_the_banked_hours_of_november_2024_are_paid_in_may_2026(
    month: int, paid: str
) -> None:
    """18 months from the month of the work."""
    result = run_tlc(month, opening=_opening("banca_ore", 2024, 11))

    assert cents(result, "leave_banca_ore") == {"leave_banca_ore": paid}


def test_the_rest_chosen_for_overtime_keeps_half_of_the_premium() -> None:
    """Two hours at 25% and two at 30% of 11.2644, 12.3908: half is 6.20."""
    event = OvertimeEvent(date(2026, 3, 12), Decimal(4), banked=True)
    result = run_tlc(events=(event,))

    assert events_pay(result) == ["6.20"]
    (bank,) = [b for b in result.leave_balances if b.bucket.value == "banca_ore"]
    assert bank.accrued_twelfths == Decimal(48)
