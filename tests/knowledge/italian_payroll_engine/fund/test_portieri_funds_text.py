"""Proprietari di fabbricati: assistance contribution and health fund.

Agreement of 30 October 2025, PDF pages.

- Art. 6 cc. 2 and 6, pp. 16-17: 0.40% of the worker and 0.40% + 1.30% of the
  employer for profiles A, C and D, 0.40% each for profiles B, "sulla
  retribuzione mensile lorda per 13 mensilità", the pay "di cui all'imponibile
  previdenziale, omnicomprensiva di tutti gli elementi retributivi".
- Art. 113 c. 2, p. 71: 6.00 euro a month of the employer, a further 6.00
  "a far data dall'1.2.2027", with the 10% solidarity contribution of the law.

Hired in January 2020, two increments of 10.00.  The INPS minimum of the month
is 1,511: the contribution stays on the pay.

- A3 1,379.32: 23.45 and 5.52; the 13th the same.
- B4 1,370.02: 5.48 each.
- C4 1,512.61 + 26.66 = 1,539.27: 26.17 and 6.16.
- D1 1,459.90: 24.82 and 5.84.
- A3 with an hour of overtime at 11.50 and two at 12.00, 35.50: 1,414.82,
  24.05 and 5.66.
- A3 ill from 2 to 20 March, seventeen days of 53.0508 at 65%: 1,379.32 -
  901.86 + 586.21 = 1,063.67: 18.08 and 4.25.
- B4 ill on the same days on the INPS indemnity alone, which is not in the base:
  1,370.02 - 17 x 52.6931 = 474.24: 1.90 each; ill the whole month, nothing.
- A3 dismissed on 31 March: three twelfths of the 13th and the two installments
  of the one-off still due, 1,379.32 + 344.83 + 1,000.00 = 2,724.15: 46.31 and
  10.90, the TFR out of it.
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
from italian_payroll_engine.events import OvertimeEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_ID = "portieri-fabbricati-confedilizia"
_FUNDS = frozenset({"assistenza_contrattuale", "fondo_sanitario_portieri"})
_EMPLOYER = EmployerProfile(headcount=Headcount(1), contractual_funds=_FUNDS)
_OPERAIO = WorkerCategory.OPERAIO
_OVERTIME = OvertimeEvent(
    date(2026, 3, 10), Decimal(3), Decimal(10), daily_hours_before=Decimal(8)
)
#: A rest day given in place of the pay of 19 March, a former festivity.
_REST_DAY = PeriodFacts(holidays_as_permit=("03-19",))
_ILL = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 20))


def _shares(result: PeriodResult) -> list[str]:
    return [str(a) for a in amounts(result, "assistenza_contrattuale")]


@pytest.mark.parametrize(
    ("level", "category", "shares"),
    [
        ("A3", _OPERAIO, ["23.45", "5.52"]),
        ("B4", _OPERAIO, ["5.57", "5.57"]),
        ("C4", WorkerCategory.IMPIEGATO, ["26.17", "6.16"]),
        ("D1", _OPERAIO, ["24.82", "5.84"]),
    ],
)
def test_the_assistance_contribution_by_profile(
    level: str, category: WorkerCategory, shares: list[str]
) -> None:
    """The employer's and the worker's share of March 2026, on the pay."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code=level,
        category=category,
        employer=_EMPLOYER,
        facts=_REST_DAY,
    )

    assert _shares(result) == shares


@pytest.mark.parametrize(
    ("event", "shares"),
    [(_OVERTIME, ["24.05", "5.66"]), (_ILL, ["18.08", "4.25"])],
    ids=["overtime", "sickness"],
)
def test_the_contribution_follows_the_pay_in_the_inps_base(
    event: OvertimeEvent | SicknessEpisode, shares: list[str]
) -> None:
    """The overtime is in it, the days of sickness count what they pay."""
    result = commercio_run(
        event,
        ccnl_id=_ID,
        level_code="A3",
        category=_OPERAIO,
        employer=_EMPLOYER,
        facts=None if event is _ILL else _REST_DAY,
    )

    assert _shares(result) == shares


@pytest.mark.parametrize(
    ("first", "last", "shares"), [(2, 20, ["1.77", "1.77"]), (1, 31, [])]
)
def test_the_indemnity_of_inps_is_not_in_the_base(
    first: int, last: int, shares: list[str]
) -> None:
    """A profile B has the INPS indemnity alone (art. 108 c. 2)."""
    ill = SicknessEpisode("s", date(2026, 3, first), date(2026, 3, last))
    result = commercio_run(
        ill, ccnl_id=_ID, level_code="B4", category=_OPERAIO, employer=_EMPLOYER
    )

    assert _shares(result) == shares


def test_the_base_is_the_pay_where_inps_takes_the_minimum() -> None:
    """INPS on 1,511.00, the contribution on 1,379.32 (art. 6 c. 6)."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code="A3",
        category=_OPERAIO,
        employer=_EMPLOYER,
        facts=_REST_DAY,
    )
    (inps,) = [d.inputs for d in result.decisions if d.capability == "inps_employee"]

    assert inps["actual_base"] == Decimal("1379.32")
    assert inps["base"] == Decimal("1511.00")
    assert _shares(result) == ["23.45", "5.52"]


def test_the_thirteenth_owes_the_contribution_and_not_the_health_fund() -> None:
    """Art. 6 c. 2: "per 13 mensilità"; art. 113: "mensili"."""
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id=_ID,
        level_code="A3",
        category=_OPERAIO,
        employer=_EMPLOYER,
    )

    assert _shares(result) == ["23.45", "5.52"]
    assert amounts(result, "fondo_sanitario") == []


def test_the_last_month_counts_the_ratei_and_the_one_off_not_the_tfr() -> None:
    """The ratei, the one-off and the leave left are in it, the TFR is not.

    The leave is the ferie of March, 114.94, and 5 hours of permit, 35.37.
    """
    end = EmploymentPeriod(
        date(2020, 1, 1), date(2026, 3, 31), ended_by=TerminationCause.DISMISSAL
    )
    result = commercio_run(
        ccnl_id=_ID,
        level_code="A3",
        category=_OPERAIO,
        employer=_EMPLOYER,
        employment_period=end,
        facts=_REST_DAY,
    )

    assert _shares(result) == ["48.87", "11.50"]


@pytest.mark.parametrize(
    ("year", "month", "shares"),
    [
        (2026, 12, ["6.00", "0.60"]),
        (2027, 1, ["6.00", "0.60"]),
        (2027, 2, ["12.00", "1.20"]),
    ],
)
def test_the_health_fund_doubles_in_february_2027(
    year: int, month: int, shares: list[str]
) -> None:
    """The employer pays 6.00, then 12.00, with 10% of solidarity."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="B5",
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=_EMPLOYER,
        )
    )

    assert [str(a) for a in amounts(result, "fondo_sanitario")] == shares


def test_the_funds_are_owed_by_whoever_applies_the_agreement() -> None:
    """Art. 11 c. 3: the Cassa is "obbligatoria" and nothing replaces it."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code="A3",
        category=_OPERAIO,
        employer=EmployerProfile(headcount=Headcount(1)),
        facts=_REST_DAY,
    )

    assert _shares(result) == ["23.45", "5.52"]
    assert "contractual_funds_unknown" not in {i.code for i in result.issues}
