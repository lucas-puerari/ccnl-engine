"""UNEBA: the end of the employment, the probation, the notice and the ratei.

CCNL UNEBA 2023-2025, signed text (sha256
5d70e03494dc0a1cdacd1b9f68d0faaf89c87809c41fe9cfa446f76c41f13cbc), PDF pages.
Level 4S from March 2026: 1,542.86 a month, 1,800.00 with the ratei of 13th and
14th.  Hired on 1 March 2024, no increment yet.

- Art. 73 (p. 80): three, two and one month, 25 and 15 days; 15 days more in a
  dismissal from level 4 to 6; the indemnity "comprensiva dei ratei di 13° e 14°
  mensilità", in a resignation too.  The act of 31 March: from 1 April.
  Declared: the 15 days are in the indemnity too, 900.00 at 4S.
- Same article: a fixed-term worker who resigns owes the same terms, here never
  past the end of the contract.
- Art. 17 (p. 25): in the prova no notice, "la retribuzione relativa alle
  giornate di lavoro compiuto, nonché i ratei di ferie, tredicesima e
  quattordicesima mensilità e TFR maturati".  2 to 20 March: 17 days of 26.
- Art. 22 (p. 37): the apprenticeship ends "previo preavviso": 90% of 4S,
  1,388.57, 1,620.00 with the ratei, 40 days.
- Art. 62 (p. 68): a resignation in the protected period of a parent has the
  indemnity of the notice.
- Art. 18 g (pp. 27-28): a fixed term that goes on, 20% for ten days and 40%
  for the others: May, 1,542.86 x (2 + 8.4) / 30.
- Arts. 45, 50 and 55 (pp. 55-62): fifteen days of March are a twelfth of the
  13th; ferie and ROL need more than fifteen (declared for the ROL).
- Art. 46 (p. 56): the 14th "entro il mese di luglio", on the pay of 30 June:
  who leaves on that day has the whole of it in the last payslip, with six
  twelfths of the 13th.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NaspiCase,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("uneba-uneba")

_CCNL, _HIRED, _END = "uneba-uneba", date(2024, 3, 1), date(2026, 3, 31)
_WORKER = Leaver(_CCNL, "4S", _HIRED)
_RESIGNED = TerminationCause.RESIGNATION


@pytest.mark.parametrize(
    ("level", "months", "days", "owed"),
    [
        ("Q", "3", "91", "7550.03"),
        ("1", "3", "91", "6771.45"),
        ("2", "2", "61", "4257.14"),
        ("3S", "1", "30", "1971.41"),
        ("3", "1", "30", "1899.99"),
        ("4S", None, "40", "2400.00"),
        ("5", None, "40", "2228.58"),
        ("6S", None, "30", "1628.60"),
        ("6", None, "30", "1585.73"),
    ],
)
def test_the_notice_of_a_dismissal(
    level: str, months: str | None, days: str, owed: str
) -> None:
    """The month and its ratei, 14/12, for the notice not given."""
    due = decision(
        terminate(Leaver(_CCNL, level, _HIRED), _END), "notice_indemnity_due"
    )

    assert due.inputs["notice_first_day"] == "2026-04-01"
    assert due.inputs["notice_days"] == days
    assert due.amount == Decimal(owed)
    if months is not None:
        assert due.inputs["indemnity_months"] == Decimal(months)


@pytest.mark.parametrize(
    ("level", "days", "owed"),
    [("3S", "30", "1971.41"), ("4S", "25", "1500.00"), ("6S", "15", "814.30")],
)
def test_the_notice_of_a_resignation(level: str, days: str, owed: str) -> None:
    """The shorter terms, withheld with the ratei."""
    result = terminate(Leaver(_CCNL, level, _HIRED), _END, _RESIGNED)
    due = decision(result, "notice_withheld_from_worker")

    assert due.inputs["unworked_days"] == days
    assert due.amount == Decimal(owed)


def test_the_first_day_of_the_notice() -> None:
    """An act of 10 March starts it on the 16th: 40 days to 24 April."""
    due = decision(terminate(_WORKER, date(2026, 3, 10)), "notice_indemnity_due")

    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == "2026-04-24"


@pytest.mark.parametrize(
    ("term", "owed"),
    [(date(2026, 8, 31), "1500.00"), (date(2026, 4, 10), "600.00")],
    ids=["whole", "to-the-term"],
)
def test_who_resigns_from_a_fixed_term(term: date, owed: str) -> None:
    """25 days, or the ten left to the term."""
    contract = FixedTerm(renewals=0, term_ends_on=term)
    worker = Leaver(_CCNL, "4S", _HIRED, contract=contract)
    result = terminate(worker, _END, _RESIGNED)

    assert decision(result, "notice_withheld_from_worker").amount == Decimal(owed)


def test_the_end_of_an_apprenticeship() -> None:
    """The notice of the level from the last day of the training."""
    contract = Apprentice(
        months_elapsed=23,
        track="standard_24",
        training_ends_on=_END,
        hired_on_unemployment_benefit=False,
    )
    worker = Leaver(_CCNL, "4S", date(2024, 4, 1), contract=contract)
    due = decision(terminate(worker, _END), "notice_indemnity_due")

    assert due.inputs["notice_days"] == "40"
    assert due.amount == Decimal("2160.00")


def test_a_resignation_in_the_protected_period() -> None:
    """The indemnity of a dismissal."""
    result = terminate(
        _WORKER, _END, _RESIGNED, naspi_case=NaspiCase.PROTECTED_MATERNITY
    )

    assert decision(result, "notice_indemnity_due").amount == Decimal("2400.00")


def test_an_end_in_the_probation() -> None:
    """17/26 of the month, a twelfth of each institute, the TFR, no notice."""
    worker = Leaver(_CCNL, "4S", date(2026, 3, 2))
    result = terminate(worker, date(2026, 3, 20), probation_until=date(2026, 4, 30))

    assert amounts(result, "base_salary") == [Decimal("1008.79")]
    assert amounts(result, "extra_month_thirteenth") == [Decimal("128.57")]
    assert amounts(result, "extra_month_fourteenth") == [Decimal("128.57")]
    assert amounts(result, "leave_ferie") == [Decimal("128.57")]
    assert tfr_quota(result) == Decimal("99.44")
    assert decision(result, "notice_not_owed_in_probation").amount == 0


def test_a_dismissal_for_a_cause_pays_no_notice() -> None:
    """The ratei and the TFR stay due."""
    result = terminate(_WORKER, _END, just_cause=True)

    assert decision(result, "notice_not_owed").amount == 0
    assert tfr_quota(result) == Decimal("225.14")


@pytest.mark.parametrize(
    ("day", "ferie", "rol", "thirteenth"),
    [(15, [], [], "385.72"), (16, ["128.57"], ["45.20"], "385.72")],
    ids=["15-days", "16-days"],
)
def test_the_fraction_of_the_last_month(
    day: int, ferie: list[str], rol: list[str], thirteenth: str
) -> None:
    """26/12 of a day at 59.34 and 57.66/12 hours at 9.41 for March."""
    result = terminate(_WORKER, date(2026, 3, day), just_cause=True)

    assert amounts(result, "leave_ferie") == [Decimal(amount) for amount in ferie]
    assert amounts(result, "leave_rol") == [Decimal(amount) for amount in rol]
    assert amounts(result, "extra_month_thirteenth") == [Decimal(thirteenth)]


def _overrun() -> PeriodResult:
    return commercio_run(
        month=5,
        ccnl_id=_CCNL,
        level_code="4S",
        employment_period=EmploymentPeriod(date(2025, 9, 1)),
        contract_type=FixedTerm(renewals=0, term_ends_on=date(2026, 4, 30)),
    )


def test_a_fixed_term_that_goes_on() -> None:
    """May, after a term of 30 April."""
    assert amounts(_overrun(), "fixed_term_overrun") == [Decimal("534.86")]


def test_a_fixed_term_has_the_pay_and_the_ratei_of_the_others() -> None:
    """Art. 18 i (p. 28): "lo stesso trattamento economico e normativo"."""
    contract = FixedTerm(renewals=0, term_ends_on=_END)
    ended = terminate(
        Leaver(_CCNL, "4S", date(2026, 1, 1), contract=contract), _END, _RESIGNED
    )

    assert amounts(ended, "base_salary") == [Decimal("1542.86")]
    assert amounts(ended, "extra_month_thirteenth") == [Decimal("385.72")]
    assert amounts(ended, "leave_ferie") == [Decimal("128.57")]


def test_an_end_on_the_last_day_of_the_fourteenth() -> None:
    """The whole 14th and six twelfths of the 13th."""
    result = terminate(_WORKER, date(2026, 6, 30))

    assert amounts(result, "extra_month_fourteenth") == [Decimal("1542.86")]
    assert amounts(result, "extra_month_thirteenth") == [Decimal("771.43")]
