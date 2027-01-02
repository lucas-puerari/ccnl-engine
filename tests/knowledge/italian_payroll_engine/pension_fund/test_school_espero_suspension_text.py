"""The named pay of the school Espero cash shares and their suspension."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PaidAbsenceCashShares,
    PensionFundEnrolment,
    PublicEndOfService,
    WeeklyHours,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"
_ACCOUNTS = frozenset({"pension_fund_employee", "pension_fund_employer"})


def _school(
    *events: WorkEvent,
    month: int,
    suspended: bool,
    carried: PaidAbsenceCashShares | None = None,
    hours: int = 18,
) -> PeriodResult:
    """Calculate an enrolled secondary teacher's regular payroll.

    Returns:
        The payroll with the stated effective collection status.
    """
    return commercio_run(
        *events,
        ccnl_id=_ID,
        level_code="DOCENTE_SECONDARIA",
        month=month,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        pension_fund=PensionFundEnrolment(
            "ESPERO",
            Decimal("0.01"),
            True,
            cash_suspended=suspended,
            paid_absence_cash_shares=carried,
        ),
        public_end_of_service=PublicEndOfService.TFR_INPS,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(18)),
    )


def _cash_shares(result: PeriodResult) -> dict[str, Decimal]:
    """Return the nonzero employer and employee ledger shares.

    Returns:
        The cash amount keyed by side's ledger account.
    """
    return {
        entry.account: entry.amount
        for entry in result.ledger_entries
        if entry.account in _ACCOUNTS and entry.amount
    }


@pytest.mark.parametrize(
    ("level", "role", "last", "unpaid", "each"),
    [
        ("COLLABORATORE_SCOLASTICO", None, None, False, "15.15"),
        ("FUNZIONARIO_ED_ESPERTO", "dsga", None, False, "22.11"),
        ("COLLABORATORE_SCOLASTICO", None, date(2026, 3, 31), False, "18.93"),
        ("COLLABORATORE_SCOLASTICO", None, None, True, "13.63"),
    ],
    ids=["ata", "dsga", "exit", "three-unpaid-days"],
)
def test_cash_shares_count_only_the_named_pay(
    level: str, role: str | None, last: date | None, unpaid: bool, each: str
) -> None:
    """2001 accord art. 11(2) p. 481: "posizione stipendiale", IIS, thirteenth.

    - ATA: 1% of the EUR 1,514.59 table pay; the CIA of EUR 88.80 is in the
      TFR base alone (2007 art. 82 c. 3 p. 74): 15.15 each, not 16.03.
    - DSGA: 1% of EUR 2,210.71, neither the CIA nor the DSGA allowance.
    - Exit on 31 March: 1,514.59 and three twelfths of it, 378.65: 18.93.
    - Three unpaid days: 27/30 of 1,514.59 = 1,363.13: 13.63.
    """
    events = (
        (
            AbsenceEvent(
                date(2026, 3, 2),
                Decimal(18),
                end_date=date(2026, 3, 4),
                no_pay_due=True,
                working_days=3,
            ),
        )
        if unpaid
        else ()
    )
    result = commercio_run(
        *events,
        ccnl_id=_ID,
        level_code=level,
        roles=frozenset({role} if role else ()),
        employment_period=EmploymentPeriod(date(2026, 1, 1), last),
        pension_fund=PensionFundEnrolment("ESPERO", Decimal("0.01"), True),
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )
    assert _cash_shares(result) == dict.fromkeys(_ACCOUNTS, Decimal(each))


@pytest.mark.parametrize(
    ("month", "suspended", "each"),
    [(2, False, "23.11"), (3, True, "0"), (4, False, "23.11")],
)
def test_member_election_stops_and_resumption_restores_both_shares(
    month: int, suspended: bool, each: str
) -> None:
    """Art. 14(3) p. 482: 1% of (2,105.59 + 205.10) gives 23.11 each.

    The confirmed March election stops both amounts; April collections
    resume with the original rate. The choice leaves TFR with the fund.
    """
    result = _school(month=month, suspended=suspended)
    expected = {} if suspended else dict.fromkeys(_ACCOUNTS, Decimal(each))
    assert _cash_shares(result) == expected
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.inputs["tfr_to_fund"] == "notional"
    assert decision.reason_code == (
        "cash_contributions_suspended" if suspended else "enrolled"
    )


def test_unpaid_suspension_stops_both_cash_shares_even_with_residual_pay() -> None:
    """Art. 13(3) p. 482: on EUR 100 residual gross, EUR 1 each becomes zero."""
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(78),
        end_date=date(2026, 3, 31),
        no_pay_due=True,
        suspends_accrual=True,
    )
    arrears = ArrearsEvent(
        date(2026, 3, 10), Decimal(100), reference_period=PeriodId(2026, 2)
    )
    before = _school(leave, arrears, month=3, suspended=False)
    stopped = _school(leave, arrears, month=3, suspended=True)
    assert (
        before.unpaid_absence_deduction
        == stopped.unpaid_absence_deduction
        == Decimal("2310.69")
    )
    assert _cash_shares(before) == dict.fromkeys(_ACCOUNTS, Decimal(1))
    assert _cash_shares(stopped) == {}


def test_qualifying_paid_sickness_carries_both_previous_shares() -> None:
    """Art. 11(3) p. 481: keep February's full-time EUR 23.11 each.

    In March the new half-time base gives 1% of EUR 1,155.35 = EUR 11.55,
    but confirmed qualifying paid sickness keeps February's cash shares.
    """
    sickness = SicknessEpisode(
        "illness",
        date(2026, 3, 1),
        date(2026, 3, 10),
        hospital_stays=(),
        serious_illness=False,
        short_absence_exempt=False,
    )
    current = _school(sickness, month=3, suspended=False, hours=9)
    carried = _school(
        sickness,
        month=3,
        suspended=False,
        carried=PaidAbsenceCashShares(Decimal("23.11"), Decimal("23.11")),
        hours=9,
    )
    assert _cash_shares(current) == dict.fromkeys(_ACCOUNTS, Decimal("11.55"))
    assert _cash_shares(carried) == dict.fromkeys(_ACCOUNTS, Decimal("23.11"))
    (decision,) = [
        d for d in carried.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.reason_code == "paid_absence_cash_carried"


def test_exit_ends_matching_but_does_not_transfer_member_assets() -> None:
    """Art. 14(1)-(4) p. 482: 1% of EUR 2,310.69 + 526.40 = EUR 28.37.

    The final month includes three twelfths of EUR 2,105.59.

    By the later adjustment the employment and eligibility have ended.
    No new share is due, and no member-position transfer is a payroll item.
    """
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 31))
    final = commercio_run(
        ccnl_id=_ID,
        level_code="DOCENTE_SECONDARIA",
        employment_period=period,
        pension_fund=PensionFundEnrolment("ESPERO", Decimal("0.01"), True),
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )
    after_exit = commercio_run(
        ccnl_id=_ID,
        level_code="DOCENTE_SECONDARIA",
        month=4,
        run=PayrollRun.adjustment(2026, 4),
        employment_period=period,
        pension_fund=NoPensionFund(),
        opening=final.closing_state,
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )
    assert _cash_shares(final) == dict.fromkeys(_ACCOUNTS, Decimal("28.37"))
    assert _cash_shares(after_exit) == {}
    (decision,) = [
        d for d in after_exit.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.reason_code == "not_enrolled"
    assert all(
        entry.account != "pension_fund_tfr" for entry in after_exit.ledger_entries
    )
