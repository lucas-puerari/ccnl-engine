"""Terme Federterme arts. 19, 23-bis, 38, 40, 41, 48, 49 and 69: the pay items.

CCNL of 8 October 2024 (PDF 5032131e3e37):

- art. 40 II (p. 49): "Le ore di effettivo viaggio saranno compensate con la
  normale retribuzione fino ad un massimo di otto ore; [...] eccedenti le otto
  ore, saranno compensate con il 50%"; I: only out of the comune;
- art. 41 III and IV (p. 49): "una mensilità di retribuzione se avente
  familiari a carico e mezza mensilità" without, "ridotte alla metà" with a
  lodging;
- art. 38 (pp. 47-48): 8.52 a month at levels 1 to 3, 5.68 at 4S to 6, "quote
  giornaliere (26 esimi)" in a fraction of a month, out of the TFR;
- art. 23-bis III and V (p. 39): 14.10, 13.55 and 12.45 an hour, all included,
  four hours a day at least;
- art. 49 (p. 58): 7% of the minimo and the contingenza;
- art. 19 V (p. 34): the 45 hours of the discontinuous "con quote orarie di
  retribuzione normale", the premiums past them;
- art. 48 V and VI (p. 57): 90 hours in three years, 150 for the compulsory
  schooling;
- art. 69 V (p. 64): dues not under "l'1% della retribuzione globale di fatto".

In March 2026 level 5 hired in the year is paid 1,464.11: 940.47, 513.32 of
contingenza, 10.32 of EDR; an hour is 1,464.11 / 173.33 = 8.446951.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    StudyPermitEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

_CCNL = "aziende-termali-federterme"
_DAY = date(2026, 3, 10)
_HIRED = EmploymentPeriod(date(2026, 1, 1), None)
_NONE = Decimal(0)
_IMPIEGATO, _QUADRO = WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO


def _worker(
    level: str = "5",
    category: WorkerCategory = WorkerCategory.OPERAIO,
    period: EmploymentPeriod = _HIRED,
    contract: Permanent | FixedTerm | None = None,
    roles: frozenset[str] = frozenset(),
) -> Employment:
    return Employment(
        ccnl_id=_CCNL,
        level_code=level,
        category=category,
        contract_type=contract or Permanent(),
        employment_period=period,
        seniority=SeniorityFact.since(
            period.started_on, SenioritySource.EMPLOYER_RECORDS
        ),
        roles=roles,
        pension_fund=NoPensionFund(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
    )


def _run(
    worker: Employment,
    *events: WorkEvent,
    hours: ContributableHours | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    run = run or PayrollRun.regular(2026, 3)
    return ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=worker,
            employer=EMPLOYER,
            facts=PeriodFacts(events=events, ordinary_hours_worked=hours),
            opening_state=fresh_tax_year(2026),
        )
    )


def _travel(hours: int, at_work: int | None, *, outside: bool = True) -> PeriodResult:
    event = TravelAllowanceEvent(
        _DAY,
        1,
        outside,
        "none",
        travel_hours=Decimal(hours),
        travel_hours_at_work=None if at_work is None else Decimal(at_work),
    )
    return _run(_worker(), event)


def _item(result: PeriodResult) -> TravelAllowanceItem:
    return next(i for i in result.pay_items if isinstance(i, TravelAllowanceItem))


def _tfr(result: PeriodResult) -> Decimal:
    """Return the quota of the month, less the 0.5% of the contribution base.

    Returns:
        A pay out of the TFR base can only lower it, by that 0.5%.
    """
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.TFR_ACCRUAL
        ),
        _NONE,
    )


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("hours", "at_work", "amount"),
    [
        (5, 0, "42.23"),
        (8, 0, "67.58"),
        (10, 0, "76.02"),
        (5, 6, "29.56"),
        (3, 8, "12.67"),
        (3, 9, "12.67"),
    ],
    ids=[
        "five",
        "eight",
        "two-past-eight",
        "six-at-work",
        "eight-at-work",
        "nine-at-work",
    ],
)
def test_the_hours_of_travel_are_paid_in_two_spans(
    hours: int, at_work: int, amount: str
) -> None:
    """Up to 8 hours of the day whole, later at half; taxed, out of the TFR."""
    result, month = _travel(hours, at_work), _run(_worker())
    item = _item(result)

    assert item.amount == item.taxable_amount == Decimal(amount)
    assert result.period_gross == Decimal("1464.11") + Decimal(amount)
    assert _tfr(result) <= _tfr(month)


@pytest.mark.census("aziende-termali-federterme")
def test_the_travel_within_the_comune_is_not_a_trasferta() -> None:
    """Art. 40 I: "fuori della circoscrizione del Comune"."""
    assert _travel(5, 0, outside=False).period_gross == Decimal("1464.11")


def test_the_hours_at_work_must_be_stated() -> None:
    """Without them the span of 8 hours is not known."""
    with pytest.raises(MissingRuleError, match="travel_hours_at_work, 0 for none"):
        _travel(5, None)


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("dependants", "children", "lodging", "amount"),
    [
        (0, 0, "none", "732.06"),
        (1, 0, "none", "1464.11"),
        (0, 1, "none", "1464.11"),
        (0, 0, "one", "366.03"),
        (2, 2, "one", "732.06"),
    ],
    ids=["alone", "spouse", "child", "alone-lodged", "family-lodged"],
)
def test_a_transfer_pays_a_month_or_half(
    dependants: int, children: int, lodging: str, amount: str
) -> None:
    """Half of it is exempt within the yearly cap of art. 51 c. 7 TUIR."""
    event = TravelAllowanceEvent(
        _DAY,
        3,
        True,
        lodging,  # type: ignore[arg-type]
        relocation=True,
        dependants=dependants,
        dependent_children=children,
    )
    result = _run(_worker(), event)
    item = _item(result)

    assert item.amount == Decimal(amount)
    assert abs(item.exempt_amount - Decimal(amount) / 2) <= Decimal("0.01")
    assert _tfr(result) <= _tfr(_run(_worker()))


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("dependants", "amount"), [(0, "832.06"), (1, "1664.11")], ids=["alone", "spouse"]
)
def test_the_month_of_a_transfer_has_the_superminimo(
    dependants: int, amount: str
) -> None:
    """Art. 24 XII: "minimo tabellare, eventuale superminimo": 200 a month."""
    event = TravelAllowanceEvent(
        _DAY, 1, True, "none", relocation=True, dependants=dependants
    )
    agreed = (IndividualElement("superminimo", Decimal(200)),)
    worker = replace(_worker(), individual_elements=agreed)

    assert _item(_run(worker, event)).amount == Decimal(amount)


def _season(level: str, category: WorkerCategory, *, seasonal: bool) -> PeriodResult:
    ended = date(2026, 3, 20)
    contract = FixedTerm(
        renewals=0,
        naspi_exclusion=NaspiExclusion.SEASONAL if seasonal else NaspiExclusion.NONE,
        term_ends_on=ended,
    )
    period = EmploymentPeriod(date(2025, 10, 15), ended)
    return _run(_worker(level, category, period, contract))


def _bonus(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith("season_end")]


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("level", "category", "amounts"),
    [
        ("3", _IMPIEGATO, ["44.57"]),
        ("5", WorkerCategory.OPERAIO, ["29.71"]),
        ("1SB", _QUADRO, []),
    ],
)
def test_the_end_of_a_season_pays_its_bonus(
    level: str, category: WorkerCategory, amounts: list[str]
) -> None:
    """15 October to 20 March: 4 months, 15 and 17 days over 26 = 5.2308.

    8.52 x 5.2308 = 44.57 and 5.68 x 5.2308 = 29.71; no quadro is named.
    """
    paid = _season(level, category, seasonal=True)
    other = _season(level, category, seasonal=False)

    assert _bonus(paid) == [Decimal(a) for a in amounts]
    assert _bonus(other) == []
    assert paid.period_gross - other.period_gross == sum(map(Decimal, amounts))
    assert _tfr(paid) <= _tfr(other)


@pytest.mark.census("aziende-termali-federterme")
def test_the_bonus_waits_for_the_end() -> None:
    """A seasonal worker still in service is not paid it."""
    contract = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL)
    assert _bonus(_run(_worker(contract=contract))) == []


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("level", "gross"),
    [("4S", "126.90"), ("4", "126.90"), ("5", "121.95"), ("6", "112.05")],
)
def test_an_extra_service_is_paid_four_hours_at_least(level: str, gross: str) -> None:
    """Two hours, then five: 9 hours at the rate of the level."""
    contract = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SHORT_SERVICE)
    worker = _worker(level, contract=contract, roles=frozenset({"extra"}))
    services = (Decimal(2), Decimal(5))
    hours = ContributableHours(Decimal(7), services=services)

    assert _run(worker, hours=hours).period_gross == Decimal(gross)


@pytest.mark.census("aziende-termali-federterme")
def test_the_cash_handling_is_seven_per_cent() -> None:
    """Level 4: 7% of 1,056.20 + 514.86 = 109.97, no EDR; none without the role."""
    role = frozenset({"maneggio_denaro"})
    paid = _run(_worker("4", _IMPIEGATO, roles=role))
    month = _run(_worker("4", _IMPIEGATO))

    assert paid.period_gross - month.period_gross == Decimal("109.97")
    assert _tfr(paid) <= _tfr(month)


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("run", "due"),
    [
        (PayrollRun.fourteenth(2026, 6), "112.42"),
        (PayrollRun.thirteenth(2026, 12), "114.87"),
    ],
    ids=["fourteenth", "thirteenth"],
)
def test_the_cash_handling_is_in_the_extra_months(run: PayrollRun, due: str) -> None:
    """Art. 37 I: "pari alla retribuzione mensile di fatto percepita".

    7% of 1,091.20 + 514.86 in June and of 1,126.20 + 514.86 in December.
    Art. 43 II lists the two months whole, so the TFR takes it with them.
    """
    period = EmploymentPeriod(date(2025, 1, 1), None)
    role = frozenset({"maneggio_denaro"})
    paid = _run(_worker("4", _IMPIEGATO, period, roles=role), run=run)
    month = _run(_worker("4", _IMPIEGATO, period), run=run)

    assert paid.period_gross - month.period_gross == Decimal(due)
    assert _tfr(paid) > _tfr(month)


@pytest.mark.census("aziende-termali-federterme")
def test_the_discontinuous_worker_is_paid_forty_five_hours() -> None:
    """45/40 of each element: 1,058.03 + 577.49 + 11.61 = 1,647.13.

    Two hours past the 45: 2 x 8.446951 whole, 40% on 1,453.79 / 173.33.
    """
    worker = replace(_worker(), full_time_weekly_hours=WeeklyHours(Decimal(45)))
    event = OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.WEEKDAY)
    month = _run(worker)

    assert month.period_gross == Decimal("1647.13")
    assert (
        _run(worker, event).period_gross - month.period_gross
        == _run(_worker(), event).period_gross - Decimal("1464.11")
        == Decimal("23.60")
    )


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("kind", "hours"), [("right_to_study", 90), ("compulsory_schooling", 150)]
)
def test_the_study_permits_keep_the_month_whole(kind: str, hours: int) -> None:
    """The hours of the three years are paid, one more is refused."""
    taken = StudyPermitEvent(_DAY, kind, Decimal(hours))  # type: ignore[arg-type]
    over = replace(taken, hours_taken_before=Decimal(1))

    assert _run(_worker(), taken).period_gross == Decimal("1464.11")
    with pytest.raises(InvalidInputError, match=f"{hours - 1} left of the {hours}"):
        _run(_worker(), over)


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("since", "dues"),
    [(date(2026, 3, 1), "14.64"), (date(2026, 4, 1), "0"), (None, "0")],
    ids=["delegation", "from-april", "none"],
)
def test_the_union_dues_need_the_delegation(since: date | None, dues: str) -> None:
    """1% of the whole 1,464.11, EDR included, off the net alone."""
    worker = replace(_worker(), union_dues_from=since)
    result, month = _run(worker), _run(_worker())

    assert result.period_gross == month.period_gross
    assert month.period_net - result.period_net == Decimal(dues)


@pytest.mark.census("aziende-termali-federterme")
def test_the_ratei_of_a_fixed_term_count_in_twenty_sixths() -> None:
    """Art. 37 III (p. 47): "quote giornaliere (26esimi)" of a part month.

    10 January to 20 March 2026: 19 and 17 days from Monday to Saturday and
    February whole, 62 / 26 of a rateo.  Each element is rounded: 940.47 x 62
    / 312 = 186.89, 513.32 x 62 / 312 = 102.01 and, in the thirteenth alone,
    the EDR 10.32 x 62 / 312 = 2.05.  By the 15 days of point II they would be
    three twelfths, 366.03 and 363.45.
    """
    ended = date(2026, 3, 20)
    contract = FixedTerm(
        renewals=0, naspi_exclusion=NaspiExclusion.NONE, term_ends_on=ended
    )
    period = EmploymentPeriod(date(2026, 1, 10), ended)
    result = _run(_worker("5", _IMPIEGATO, period, contract))
    ratei = [i.amount for i in result.pay_items if i.kind == "extra_month_earning"]

    assert ratei == [Decimal("290.95"), Decimal("288.90")]
