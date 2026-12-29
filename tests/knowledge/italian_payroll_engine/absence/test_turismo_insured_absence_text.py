"""Turismo Federalberghi, signed CCNL, PDF 47f71f5f3f9e.

Art. 179, p. 153: "Durante l'astensione obbligatoria, la lavoratrice ha diritto,
per un periodo di cinque mesi, ad un'integrazione dell'indennità a carico
dell'INPS ... in modo da raggiungere complessivamente la misura del cento
per cento della retribuzione giornaliera netta" (scan, OCR corrected).
The renewal of 5 July 2024 (page image, p. 54) keeps those words.  Five months
are of the calendar: a leave from 1 March to 31 July 2026, 153 days, is topped
up to its last day.  Level 4 paid 1,400 before the leave: July, target
1,695.69; INPS 80% of 1,400 x 14 / 12 / 30 for 31 days = 1,350.22, grossed up
by the worker's 9.757% = 1,496.20; the employer owes 199.49, where 150 days
gave 28 / 31 of it, 180.18.
Arts. 170 and 172, p. 149: "Il datore di lavoro è tenuto ad assicurare
presso l'INAIL il personale soggetto all'obbligo assicurativo contro gli
infortuni sul lavoro" (scan, OCR corrected).
Art. 170(3), p. 149: "una indennità pari al sessanta per cento della normale
retribuzione giornaliera per i tre giorni successivi" (scan, OCR corrected).
Art. 228, p. 183: sickness bands are 75% from day 4, 100% from day 21;
the maximum duration is 180 days (scan, OCR corrected).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.models import CCNL
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run


def _work() -> CCNL:
    return load_ccnl("turismo-federalberghi")


@pytest.mark.census("turismo-federalberghi")
def test_five_months_maternity_reaches_full_net_pay() -> None:
    """Five months' maternity reach 100% of daily net pay."""
    work = _work().work_rules
    if work is None or work.insured_absence is None:
        pytest.fail("missing insured absence")
    maternity = work.insured_absence.maternity
    if maternity is None:
        pytest.fail("missing maternity")
    assert maternity.integration_rate == Decimal(1)
    assert maternity.net_basis
    assert maternity.integration_months == 5


@pytest.mark.parametrize(
    ("ccnl", "due"),
    [
        ("turismo-federalberghi", "199.49"),
        ("turismo-federalberghi-alberghi-minori", "192.78"),
    ],
)
def test_the_last_days_of_the_fifth_month_are_topped_up(ccnl: str, due: str) -> None:
    """Art. 179 c. 1: 29 to 31 July, the days 151 to 153 of the leave."""
    leave = MaternityLeaveEvent(
        date(2026, 3, 1),
        date(2026, 7, 31),
        maternity_base_pay=InpsSicknessBase(Decimal(1400), recurring_annual=Decimal(0)),
    )
    result = run(
        "regular",
        7,
        ccnl=ccnl,
        events=(leave,),
        employment={"category": WorkerCategory.IMPIEGATO},
    )

    assert amount(result, "_evt0_intg") == Decimal(due)


@pytest.mark.census("turismo-federalberghi")
def test_injury_is_insured_and_permanent_workers_receive_advance() -> None:
    """INAIL insures injuries; advances are limited to permanent staff."""
    work = _work().work_rules
    if work is None or work.insured_absence is None:
        pytest.fail("missing insured absence")
    injury = work.insured_absence.injury
    if injury is None:
        pytest.fail("missing injury")
    assert injury.inail_indemnity
    assert injury.advanced_permanent_only


@pytest.mark.census("turismo-federalberghi")
def test_sickness_pays_75_then_100_percent_for_180_days() -> None:
    """Sickness pays 75% from day 4 and 100% from day 21, up to 180 days."""
    work = _work().work_rules
    if work is None or work.sickness_rules is None:
        pytest.fail("missing sickness rules")
    assert [
        (b.day_from, b.integration_rate) for b in work.sickness_rules.day_bands
    ] == [(4, Decimal(".75")), (21, Decimal(1))]
    assert work.sickness_rules.max_duration_days == 180


@pytest.mark.census("turismo-federalberghi")
def test_first_three_injury_days_pay_60_percent() -> None:
    """The three days after an injury carry 60% of normal daily pay."""
    work = _work().work_rules
    if work is None or work.insured_absence is None:
        pytest.fail("missing insured absence")
    injury = work.insured_absence.injury
    if injury is None:
        pytest.fail("missing injury")
    assert injury.carenza_rate == Decimal(".60")


def _part(first: date, last: date, whole: date | None = None) -> MaternityLeaveEvent:
    return MaternityLeaveEvent(
        first,
        last,
        maternity_base_pay=InpsSicknessBase(Decimal(1400), recurring_annual=Decimal(0)),
        first_day_of_leave=whole,
    )


def _top_ups(month: int, *leaves: MaternityLeaveEvent) -> tuple[Decimal, bool]:
    result = run(
        "regular",
        month,
        events=leaves,
        employment={"category": WorkerCategory.IMPIEGATO},
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]
    asked = any(i.code == "maternity_first_day_assumed" for i in result.issues)
    return sum(paid, Decimal(0)), asked


@pytest.mark.census("turismo-federalberghi")
def test_a_leave_split_around_the_birth_has_five_months_once() -> None:
    """Born on 10 May: the part after it counts from 1 March, to 31 July.

    July is the one of the leave in one event, 199.49, with nothing to ask;
    August, an extension ordered by the labour inspectorate, has no top-up.
    """
    first = date(2026, 3, 1)
    after = _part(date(2026, 5, 11), date(2026, 7, 31), first)
    extension = _part(date(2026, 8, 1), date(2026, 8, 31), first)

    assert _top_ups(7, after) == (Decimal("199.49"), False)
    assert _top_ups(8, extension) == (Decimal(0), False)


@pytest.mark.census("turismo-federalberghi")
def test_a_part_that_does_not_say_so_is_asked_for_the_first_day() -> None:
    """The same extension alone is topped up as a new leave, with a notice."""
    alone = _part(date(2026, 8, 1), date(2026, 8, 31))
    assert _top_ups(8, alone) == (Decimal("199.49"), True)


@pytest.mark.census("turismo-federalberghi")
def test_the_month_of_the_birth_holds_the_two_parts() -> None:
    """May in two events is May in one, but for a cent of rounding."""
    first = date(2026, 3, 1)
    whole, _ = _top_ups(5, _part(first, date(2026, 7, 31)))
    parts, asked = _top_ups(
        5,
        _part(first, date(2026, 5, 10), first),
        _part(date(2026, 5, 11), date(2026, 7, 31), first),
    )
    assert abs(whole - parts) <= Decimal("0.01")
    assert not asked
