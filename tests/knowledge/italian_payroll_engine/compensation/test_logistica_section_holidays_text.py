"""Logistica: a holiday on a day off by the section of the employer.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 60 c. 2 (p. 85, Sezione prima): the holidays "cadenti di sabato, di
  domenica o in altra festività" are paid "un ventiduesimo" of the month;
- art. 71 c. 2 (p. 93, Sezione seconda): "Qualora una delle festività di cui
  ai punti b) e c), coincidesse con la domenica [...] una giornata di
  retribuzione di fatto", which art. 73 c. 5 (p. 94) sets at 1/26; points b)
  and c) are a closed list with the Patrono and without 4 October;
- art. 71 c. 3: due also to those who work on Sunday, "non è dovuto alcun
  compenso nel caso di coincidenza della festività con il giorno di riposo
  compensativo".

In 2026 the 25 April, 15 August and 26 December are Saturdays, 4 October and
1 November Sundays.  The worker hired in 2015 has 5 increments: at 3rd Super
1970.37 + 30.00 (EPA) + 123.95 = 2124.32, a 22nd 96.56 and a 26th 81.70; at C3
1971.61 + 50.00 + 123.95 = 2145.56, 97.53 and 82.52.  The EDR of 2021 is out.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_BOTH = pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
_LEVEL = {_STAFF: "3S", _TRAVEL: "C3"}
_ONE = {_STAFF: Decimal("96.56"), _TRAVEL: Decimal("97.53")}
_TWO = {_STAFF: Decimal("81.70"), _TRAVEL: Decimal("82.52")}
_NIL = Decimal(0)
_HIRED = date(2015, 1, 1)


def _run(
    ccnl: str,
    month: int,
    *,
    legacy: bool | None,
    level: str | None = None,
    hired: date = _HIRED,
    patron: str | None = None,
    rest: Weekday = Weekday.SUNDAY,
    run: PayrollRun | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level or _LEVEL[ccnl],
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                weekly_rest_day=rest,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                legacy_section_applicable=legacy,
                patron_saint_day=patron,
            ),
        )
    )


def _quota(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday")),
        _NIL,
    )


def _section_issues(result: PeriodResult) -> list[str]:
    return [
        i.message
        for i in result.issues
        if i.blocks
        and i.fact == "legacy_section_applicable"
        and i.capability == "sunday_holiday"
    ]


@_BOTH
@pytest.mark.parametrize("month", [4, 8, 12], ids=["april", "august", "december"])
def test_section_two_owes_nothing_for_a_saturday(ccnl: str, month: int) -> None:
    """Art. 71 c. 2 names the Sunday only: a 22nd at section one, else nothing."""
    assert _quota(_run(ccnl, month, legacy=False)) == _ONE[ccnl]
    assert _quota(_run(ccnl, month, legacy=True)) == _NIL


@pytest.mark.parametrize(
    ("legacy", "gross"),
    [(False, Decimal("2230.88")), (True, Decimal("2134.32"))],
    ids=["section-one", "section-two"],
)
def test_the_gross_of_april(legacy: bool, gross: Decimal) -> None:
    """2124.32 + 10.00 (EDR of 2021) = 2134.32, with 96.56 at section one."""
    assert _run(_STAFF, 4, legacy=legacy).period_gross == gross


@_BOTH
def test_section_two_pays_a_sunday_at_a_26th(ccnl: str) -> None:
    """1 November 2026, a Sunday: 2124.32 / 26 = 81.70, 2145.56 / 26 = 82.52."""
    assert _quota(_run(ccnl, 11, legacy=False)) == _ONE[ccnl]
    assert _quota(_run(ccnl, 11, legacy=True)) == _TWO[ccnl]


@_BOTH
def test_4_october_is_not_in_the_list_of_section_two(ccnl: str) -> None:
    """Sunday 4 October 2026: art. 60 takes the holidays of the authority."""
    assert _quota(_run(ccnl, 10, legacy=False)) == _ONE[ccnl]
    assert _quota(_run(ccnl, 10, legacy=True)) == _NIL


@_BOTH
@pytest.mark.parametrize(
    ("patron", "one", "two"),
    [("06-28", True, True), ("06-27", True, False), ("06-02", True, False)],
    ids=["sunday", "saturday", "on-another-holiday"],
)
def test_the_patrono(ccnl: str, patron: str, one: bool, two: bool) -> None:
    """The Patrono is in both lists: section two pays it on a Sunday only.

    On 2 June art. 71 c. 4 sets another day in its place.
    """
    first = _quota(_run(ccnl, 6, legacy=False, patron=patron))
    second = _quota(_run(ccnl, 6, legacy=True, patron=patron))

    assert first == (_ONE[ccnl] if one else _NIL)
    assert second == (_TWO[ccnl] if two else _NIL)


def test_the_compensatory_rest_day() -> None:
    """Art. 71 c. 3: the Sunday is paid, a holiday on the rest day is not.

    6 January 2026 is a Tuesday, the rest day of the second worker.
    """
    sunday = _run(_STAFF, 11, legacy=True, rest=Weekday.WEDNESDAY)
    on_rest_day = _run(_STAFF, 1, legacy=True, rest=Weekday.TUESDAY)

    assert _quota(sunday) == _TWO[_STAFF]
    assert _quota(on_rest_day) == _NIL


@pytest.mark.parametrize(
    ("level", "hired", "quota"),
    [
        ("3S", date(2005, 1, 1), Decimal("81.90")),
        ("Q", date(2026, 1, 1), Decimal("101.02")),
    ],
    ids=["edr-of-2011", "quadro"],
)
def test_the_retribuzione_di_fatto(level: str, hired: date, quota: Decimal) -> None:
    """Art. 74: with the EDR of 5.00, 2129.32 / 26 = 81.90.

    Quadro: (minimo 2528.31 + EPA 46.67 + function allowance 51.65) / 26 =
    2626.63 / 26 = 101.02.
    """
    result = _run(_STAFF, 11, legacy=True, level=level, hired=hired)

    assert _quota(result) == quota


@_BOTH
@pytest.mark.parametrize("month", [4, 11], ids=["saturday", "sunday"])
def test_an_unstated_section_blocks_the_months_that_differ(
    ccnl: str, month: int
) -> None:
    """The run pays the 22nd of art. 60 and names the missing fact."""
    result = _run(ccnl, month, legacy=None)

    assert _quota(result) == _ONE[ccnl]
    (message,) = _section_issues(result)
    assert f"pays {_ONE[ccnl]}, the quota of the section in force" in message


def test_no_issue_without_a_difference() -> None:
    """No quota in June or on the tredicesima, nor when the section is stated."""
    thirteenth = _run(_STAFF, 12, legacy=None, run=PayrollRun.thirteenth(2026, 12))
    hired_after = _run(_STAFF, 4, legacy=None, hired=date(2026, 4, 27))

    assert not _section_issues(_run(_STAFF, 6, legacy=None))
    assert not _section_issues(thirteenth)
    assert not _section_issues(hired_after)
    assert not _section_issues(_run(_STAFF, 4, legacy=False))
    assert not _section_issues(_run(_STAFF, 4, legacy=True))
