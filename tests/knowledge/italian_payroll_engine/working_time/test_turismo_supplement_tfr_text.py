"""Turismo Federalberghi: overtime and premiums in the TFR base.

Art. 196 cc. 2 and 5 (CCNL of 20 February 2010, pp. 162-163) send the TFR to
L. 297/1982 and name no pay left out, so art. 2120 c. 2 c.c. decides: every
sum "a titolo non occasionale" is in.  Art. 70 c. 5 (p. 97) settles the TFR of
the supplementary hours with the flat 30%; art. 76 c. 1 (p. 99) keeps the pay
of the flexible and elastic clauses out of "ogni altro istituto".

Level 4, September 2026: 1,695.69 a month, 1,695.69 / 172 = 9.858663 an hour.

- Night, 25%: 6 hours are 9.858663 x 6 x 0.25 = 14.79; ten nights 147.90.
- Ten overtime hours by day, 30%: 9.858663 x 10 x 1.30 = 128.16.
- TFR of the month alone: 1,695.69 / 13.5 = 125.61.  With the nights in the
  base: 1,843.59 / 13.5 = 136.56.  With the overtime: 1,823.85 / 13.5 =
  135.10.
- The 0.50% of L. 297/1982 art. 3 c. 15 is on the INPS base, rounded to the
  euro, whatever the TFR base: 1,844 x 0.005 = 9.22; 1,824 x 0.005 = 9.12.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census(
    "turismo-federalberghi", "turismo-federalberghi-alberghi-minori"
)

_HIRED = date(2025, 1, 1)
_DAY = date(2026, 9, 7)
_UNSTATED = "supplement_regularity_unstated"
_EMPLOYMENT = partial(
    Employment,
    ccnl_id="turismo-federalberghi",
    level_code="4",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(_HIRED),
    seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
    tfr_treasury_fund=False,
)
_EMPLOYER = EmployerProfile(headcount=Headcount(20))
_FUND = PensionFundEnrolment("FONTE", Decimal("0.0055"), tfr_to_fund=True)


def _nights(*, regular: bool | None) -> tuple[NightShiftEvent, ...]:
    return tuple(
        NightShiftEvent(date(2026, 9, day), hours=Decimal(6), regular=regular)
        for day in (7, 8, 9, 10, 11, 21, 22, 23, 24, 25)
    )


def _run(
    *events: NightShiftEvent | OvertimeEvent,
    fund: PensionFundEnrolment | None = None,
    roles: frozenset[str] = frozenset(),
    ccnl: str = "turismo-federalberghi",
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 9),
            payment_date=date(2026, 9, 27),
            employment=_EMPLOYMENT(
                ccnl_id=ccnl, roles=roles, pension_fund=fund or NoPensionFund()
            ),
            employer=_EMPLOYER,
            facts=PeriodFacts(events=events),
        )
    )


def _tfr(result: PeriodResult) -> tuple[Decimal, Decimal, Decimal]:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    inputs = decision.inputs
    quota, deducted = inputs["quota"], inputs["additional_ivs_deduction"]
    assert isinstance(quota, Decimal)
    assert isinstance(deducted, Decimal)
    assert decision.amount is not None
    return quota, deducted, decision.amount


def _amount(result: PeriodResult, prefix: str) -> Decimal:
    (item,) = (i for i in result.pay_items if i.item_id.startswith(prefix))
    return item.amount


def _codes(result: PeriodResult) -> list[str]:
    return [i.code for i in result.issues if i.code.startswith("supplement_")]


@pytest.mark.parametrize(
    ("regular", "quota", "accrued"),
    [
        pytest.param(True, "136.56", "127.34", id="permanent-nights"),
        pytest.param(False, "125.61", "116.39", id="occasional-nights"),
    ],
)
def test_the_nights_are_in_the_tfr_when_regular(
    regular: bool,
    quota: str,
    accrued: str,
) -> None:
    """136.56 - 9.22 = 127.34 with the nights; 125.61 - 9.22 = 116.39 without."""
    result = _run(*_nights(regular=regular))

    assert _tfr(result) == (Decimal(quota), Decimal("9.22"), Decimal(accrued))
    assert not _codes(result)


def test_the_small_hotels_have_the_same_rule() -> None:
    """Art. 222 (p. 182) lowers the paga base by 6.71 and nothing else.

    1,695.69 - 6.71 = 1,688.98; a night is 1,688.98 / 172 x 6 x 0.25 =
    14.73, ten 147.30; (1,688.98 + 147.30) / 13.5 = 136.02, less 1,836 x
    0.005 = 9.18: 126.84.
    """
    small = "turismo-federalberghi-alberghi-minori"
    result = _run(*_nights(regular=True), ccnl=small)

    assert _tfr(result) == (Decimal("136.02"), Decimal("9.18"), Decimal("126.84"))


def test_unstated_nights_stay_out_with_one_notice() -> None:
    """The ten nights give one notice, of 147.90, that blocks nothing."""
    result = _run(*_nights(regular=None))

    assert _tfr(result)[2] == Decimal("116.39")
    (notice,) = (i for i in result.issues if i.code == _UNSTATED)
    assert "147.90" in notice.message
    assert "NightShiftEvent.regular" in notice.message
    assert not notice.blocks
    assert _UNSTATED not in {b.detail for b in result.blockers}


def test_the_night_staff_needs_no_fact() -> None:
    """Art. 216 c. 2: 12% to the staff of a night qualifica, in the TFR.

    9.858663 x 6 x 0.12 = 7.10 a night, 71.00; (1,695.69 + 71.00) / 13.5 =
    130.87, less 1,767 x 0.005 = 8.84 (8.835): 122.03.
    """
    result = _run(*_nights(regular=None), roles=frozenset({"qualifica_notturna"}))

    assert _tfr(result) == (Decimal("130.87"), Decimal("8.84"), Decimal("122.03"))
    assert not _codes(result)


def test_regular_overtime_is_in_the_tfr() -> None:
    """135.10 - 9.12 = 125.98 when not occasional, 116.49 with a notice else."""
    regular = _run(OvertimeEvent(_DAY, Decimal(10), non_occasional=True))
    unstated = _run(OvertimeEvent(_DAY, Decimal(10)))

    assert _tfr(regular) == (Decimal("135.10"), Decimal("9.12"), Decimal("125.98"))
    assert _tfr(unstated)[2] == Decimal("116.49")
    assert _codes(unstated) == [_UNSTATED]


@pytest.mark.parametrize(
    "kind",
    [
        pytest.param(OvertimeKind.SUPPLEMENTARY, id="art-70"),
        pytest.param(OvertimeKind.ELASTIC_PLACEMENT, id="art-74"),
        pytest.param(OvertimeKind.ELASTIC_INCREASE, id="art-75"),
    ],
)
def test_the_part_time_hours_stay_out(kind: OvertimeKind) -> None:
    """The CCNL keeps them out, regular or not: the quota is the month's."""
    result = _run(OvertimeEvent(_DAY, Decimal(10), kind=kind, non_occasional=True))

    assert _tfr(result)[0] == Decimal("125.61")
    assert not _codes(result)


def test_the_pension_fund_takes_the_same_base() -> None:
    """Art. 162 c. 4 (p. 143): 0.55% of the TFR base from each side.

    "0,55% [...] della retribuzione utile per il computo del TFR a carico
    del lavoratore", and the same "a carico del datore di lavoro".

    1,695.69 x 0.0055 = 9.33; with regular nights 1,843.59 x 0.0055 = 10.14.
    The 0.81 more lowers the taxable pay: 23% is 0.19, and the art. 13 TUIR
    deduction rises by a cent, so the IRPEF falls by 0.20 and the net by 0.61.
    The whole TFR, 127.34, goes to the fund.
    """
    before = _run(*_nights(regular=False), fund=_FUND)
    after = _run(*_nights(regular=True), fund=_FUND)

    for side in ("pension_fund_employee", "pension_fund_employer"):
        assert _amount(before, side) == Decimal("9.33")
        assert _amount(after, side) == Decimal("10.14")
    assert _amount(before, "irpef") - _amount(after, "irpef") == Decimal("0.20")
    assert before.period_net - after.period_net == Decimal("0.61")
    assert _tfr(after)[2] == Decimal("127.34")
    to_fund = [
        e.amount for e in after.ledger_entries if e.account.value == "pension_fund_tfr"
    ]
    assert to_fund == [Decimal("127.34")]


def test_the_year_adds_up_the_months() -> None:
    """Regular nights in September raise the TFR of the year by 10.95.

    127.34 - 116.39 = 10.95 in the one month that has them; the employer cost
    of the year rises by the same sum.
    """

    def year(*, regular: bool) -> tuple[Decimal, Decimal]:
        result = PayrollEngine.bundled().calculate_competence_year(
            CompetenceYearPlan(
                year=2026,
                employment=_EMPLOYMENT(roles=frozenset(), pension_fund=NoPensionFund()),
                employer=_EMPLOYER,
                periods={9: PeriodFacts(events=_nights(regular=regular))},
                payment_day=27,
            )
        )
        accrued = sum((_tfr(r)[2] for r in result.period_results), Decimal(0))
        return accrued, result.annual_employer_cost

    (more, cost), (less, low) = year(regular=True), year(regular=False)
    assert more - less == Decimal("10.95")
    assert cost - low == Decimal("10.95")
