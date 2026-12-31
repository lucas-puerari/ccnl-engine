"""The una tantum of three renewals, for the months their contract was vacant.

Autostrade e trafori, renewal of 26 June 2026 (pp. 49-50, page images; sha256
17fb36b98ed7359b9b46111225a4cc30936fb97e8e62e6cbffbad71341bdddd7): "Ai
lavoratori a tempo indeterminato in forza al 26 giugno 2026 [...] a integrale
copertura del periodo 1/7/2025-30/6/2026", with the pay of July 2026, level C
700,00, twelfths of the months with more than 15 days; "Per il personale a
tempo parziale [...] nella misura del 60%. Tale misura è elevata al 70%
quando la durata mensile [...] risulti superiore ad 80 ore".  A
table for each of the five sezioni speciali, with a dash in that of sezione 5
for the levels C+, C, C1 and D.

Pulizia artigianato, renewal of 17 December 2025 (pp. 6-7, page images; sha256
4bef34edad3ebf73772735fb48819b75fdfaf991eb9c53640e492c4f48ca0416): 104,00 for
2025 to the workers in force on the day of signature, 52,00 in February and
52,00 in June 2026; "Agli apprendisti [...] nella misura del 70%"; "verrà
riconosciuto al lavoratore anche in caso di dimissioni o licenziamento".

CED Assoced, renewal of 28 July 2025 (p. 29; sha256
e197c24e9028d8f0924893d9bab708107b1ffb015d963ee06c8c2ddbe87a772e): 120,00 for
the quadri and levels 1 and 2, 80,00 for the others, for April to August 2025,
with the pay of September 2025, "in forza alla data di decorrenza" (art. 273,
p. 50: 1 September 2025).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.rules import una_tantum_events
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    WeeklyHours,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_AUTOSTRADE = "autostrade-trafori"
_PULIZIA = "pulizia-artigianato-confartigianato"
_CED = "ced-assoced"
_ALWAYS = EmploymentPeriod(date(2020, 1, 1))
_NONE_LOST = Decimal(0)
_BIENNIUM = PriorYearTaxFacts(net_income_biennio=(Decimal(24000), Decimal(24000)))


def _paid(
    ccnl_id: str,
    level: str,
    month: tuple[int, int],
    period: EmploymentPeriod = _ALWAYS,
    contract: Permanent | Apprentice | FixedTerm | None = None,
    hours: str = "40",
    lost: Decimal | None = _NONE_LOST,
    section: str | None = "sezione_1",
) -> list[tuple[int, Decimal]]:
    """Return what the regular run of ``month`` pays.

    Returns:
        The year each sum refers to and the sum.
    """
    year, number = month
    request = SimpleNamespace(
        period_id=PeriodId(year=year, month=number),
        payment_date=date(year, number, 27),
        level_code=level,
        employment_period=period,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        contract_type=contract or Permanent(),
        category=None,
        prior_year=PriorYearTaxFacts(),
        una_tantum_reduced_months=lost,
        employer=SimpleNamespace(subsector=section),
        una_tantum_advance=None,
    )
    events, _ = una_tantum_events(
        cast("PeriodCalculationRequest", request), load_ccnl(ccnl_id), RunKind.REGULAR
    )
    return [
        (event.reference_period.year, event.amount)
        for event in events
        if event.reference_period is not None
    ]


def _total(*args: object, **kwargs: object) -> Decimal:
    sums = _paid(*args, **kwargs)  # type: ignore[arg-type]
    return sum((amount for _, amount in sums), Decimal(0))


def _july(
    period: EmploymentPeriod = _ALWAYS,
    contract: Permanent | Apprentice | FixedTerm | None = None,
    hours: str = "40",
    lost: Decimal | None = _NONE_LOST,
) -> Decimal:
    """Return what Autostrade level C is paid in July 2026.

    Returns:
        The whole sum.
    """
    return _total(_AUTOSTRADE, "C", (2026, 7), period, contract, hours, lost)


@pytest.mark.census("autostrade-trafori")
@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("D", "472.97"),
        ("C1", "638.51"),
        ("C", "700.00"),
        ("C+", "733.11"),
        ("B1", "799.32"),
        ("B1+", "832.43"),
        ("B", "875.00"),
        ("B+", "908.11"),
        ("A1", "993.24"),
        ("A", "1111.49"),
        ("AQ", "1111.49"),
    ],
)
def test_autostrade_pays_the_table_in_july_2026(level: str, amount: str) -> None:
    """Sezione 1, twelve months served; AQ on the row of A."""
    assert _total(_AUTOSTRADE, level, (2026, 7)) == Decimal(amount)


_LEVELS = ("AQ", "A", "A1", "B+", "B", "B1+", "B1", "C+", "C", "C1", "D")


@pytest.mark.census("autostrade-trafori")
@pytest.mark.parametrize(
    ("section", "row"),
    [
        (
            "sezione_2",
            "583.65 533.24 481.67 461.61 410.86 371.41 350.19 339.58 313.05 289.18",
        ),
        (
            "sezione_3",
            "752.25 677.53 611.68 586.07 538.16 500.92 455.80 433.24 391.41 351.41",
        ),
        (
            "sezione_4",
            "723.03 628.82 589.59 574.33 545.92 523.84 493.07 477.68 450.69 388.62",
        ),
        ("sezione_5", "762.18 685.95 603.65 571.63 550.19 533.52 0 0 0 0"),
    ],
    ids=["2", "3", "4", "5"],
)
def test_autostrade_pays_the_table_of_the_section(section: str, row: str) -> None:
    """From A to D, AQ on the row of A; a dash in sezione 5 pays nothing."""
    amounts = [Decimal(value) for value in row.split()]
    paid = [_total(_AUTOSTRADE, v, (2026, 7), section=section) for v in _LEVELS]
    assert paid == [amounts[0], *amounts]


@pytest.mark.census("autostrade-trafori")
def test_autostrade_pays_a_part_time_and_a_hire_of_another_section() -> None:
    """Sezione 3, level C: 433.24 x 70% = 303.27; seven months of 12, 252.72."""
    month = (2026, 7)
    half = _total(_AUTOSTRADE, "C", month, hours="20", section="sezione_3")
    hired = EmploymentPeriod(date(2025, 12, 15))
    late = _total(_AUTOSTRADE, "C", month, hired, section="sezione_3")
    assert (half, late) == (Decimal("303.27"), Decimal("252.72"))


@pytest.mark.census("autostrade-trafori")
@pytest.mark.parametrize(
    ("hours", "amount"),
    [
        # 10 h: 43.33 hours a month, 700 x 60%.
        ("10", "420.00"),
        # 18.4 h: 79.73 hours a month, still 60%.
        ("18.4", "420.00"),
        # 18.5 h: 80.17 hours a month, 70%.
        ("18.5", "490.00"),
        ("36", "490.00"),
    ],
)
def test_autostrade_pays_a_part_time_60_or_70_percent(hours: str, amount: str) -> None:
    """Flat shares, 70% above 80 hours a month."""
    assert _july(hours=hours) == Decimal(amount)


@pytest.mark.census("autostrade-trafori")
def test_autostrade_counts_the_months_of_service() -> None:
    """Hired 15 December 2025: 17 days of December, 7 of 12 months, 408.33.

    A hire of 17 December has 15 days, not more: 6 months, 350.00.  Two
    months of unpaid leave leave 10 of 12: 700 x 10 / 12 = 583.33.
    """
    assert _july(EmploymentPeriod(date(2025, 12, 15))) == Decimal("408.33")
    assert _july(EmploymentPeriod(date(2025, 12, 17))) == Decimal("350.00")
    assert _july(lost=Decimal(2)) == Decimal("583.33")


@pytest.mark.census("autostrade-trafori")
def test_autostrade_asks_for_a_permanent_worker_in_force_on_the_signature() -> None:
    """A fixed term and a leaver of 25 June take nothing, an apprentice all."""
    assert _july(contract=FixedTerm(renewals=0)) == 0
    assert _july(contract=Apprentice(months_elapsed=6)) == Decimal("700.00")
    left = EmploymentPeriod(date(2020, 1, 1), date(2026, 6, 25))
    assert _total(_AUTOSTRADE, "C", (2026, 6), left) == 0
    left = EmploymentPeriod(date(2020, 1, 1), date(2026, 6, 28))
    assert _total(_AUTOSTRADE, "C", (2026, 6), left) == Decimal("700.00")


@pytest.mark.census("autostrade-trafori")
def test_autostrade_taxes_the_half_of_2025_apart() -> None:
    """July to December 2025 and January to June 2026: 350.00 each."""
    assert _paid(_AUTOSTRADE, "C", (2026, 7)) == [
        (2025, Decimal("350.00")),
        (2026, Decimal("350.00")),
    ]


@pytest.mark.census("pulizia-artigianato-confartigianato")
@pytest.mark.parametrize("month", [2, 6])
@pytest.mark.parametrize("level", ["1", "2", "3S", "3", "4", "5", "6"])
def test_pulizia_pays_52_in_february_and_june_2026(level: str, month: int) -> None:
    """The same sum at every level, all of 2025."""
    assert _paid(_PULIZIA, level, (2026, month)) == [(2025, Decimal("52.00"))]


@pytest.mark.census("pulizia-artigianato-confartigianato")
def test_pulizia_pays_an_apprentice_70_percent() -> None:
    """52.00 x 70% = 36.40."""
    apprentice = Apprentice(months_elapsed=14)
    assert _total(_PULIZIA, "5", (2026, 2), contract=apprentice) == Decimal("36.40")


@pytest.mark.census("pulizia-artigianato-confartigianato")
def test_pulizia_counts_the_months_of_2025() -> None:
    """Hired 1 July 2025 half of it, 26.00; a year at half time as well.

    Hired on 18 December, the day after the signature: nothing.
    """
    hired = EmploymentPeriod(date(2025, 7, 1))
    assert _total(_PULIZIA, "5", (2026, 2), hired) == Decimal("26.00")
    half = _total(_PULIZIA, "5", (2026, 2), hours="20", lost=Decimal(6))
    assert half == Decimal("26.00")
    late = EmploymentPeriod(date(2025, 12, 18))
    assert _total(_PULIZIA, "5", (2026, 2), late) == 0


@pytest.mark.census("pulizia-artigianato-confartigianato")
@pytest.mark.parametrize(
    ("ended", "sums"),
    [
        # Before the signature: nothing.
        (date(2025, 12, 16), []),
        # In December 2025: both, income of 2025 paid in 2025.
        (date(2025, 12, 29), [(2025, "52.00"), (2025, "52.00")]),
        (date(2026, 1, 20), [(2025, "52.00"), (2025, "52.00")]),
        (date(2026, 2, 10), [(2025, "52.00"), (2025, "52.00")]),
        # After February: the second alone.
        (date(2026, 3, 20), [(2025, "52.00")]),
        (date(2026, 7, 10), []),
    ],
    ids=["before", "december", "january", "february", "march", "july"],
)
def test_pulizia_pays_a_leaver_what_is_left(
    ended: date, sums: list[tuple[int, str]]
) -> None:
    """The last pay carries the installments not paid yet."""
    period = EmploymentPeriod(date(2020, 1, 1), ended)
    paid = _paid(_PULIZIA, "5", (ended.year, ended.month), period)
    assert paid == [(year, Decimal(amount)) for year, amount in sums]


@pytest.mark.census("ced-assoced")
@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("QDIR", "120.00"),
        ("Q", "120.00"),
        ("1", "120.00"),
        ("2", "120.00"),
        ("3S", "80.00"),
        ("3", "80.00"),
        ("4", "80.00"),
        ("5", "80.00"),
        ("6", "80.00"),
    ],
)
def test_ced_pays_the_two_sums_in_september_2025(level: str, amount: str) -> None:
    """Five months of 2025 paid in 2025: income of the run."""
    assert _paid(_CED, level, (2025, 9)) == [(2025, Decimal(amount))]


@pytest.mark.census("ced-assoced")
def test_ced_counts_five_months_and_what_was_lost() -> None:
    """Hired 1 June: 3 of 5 months, 72.00; one month of leave: 96.00.

    Half time over the period loses 2.5 months: 60.00.  Hired on 1
    September, no month; gone on 31 August, not in force on the day of
    effect; months lost not stated, nothing.
    """
    month = (2025, 9)
    assert _total(_CED, "2", month, EmploymentPeriod(date(2025, 6, 1))) == 72
    assert _total(_CED, "2", month, lost=Decimal(1)) == 96
    assert _total(_CED, "2", month, hours="20", lost=Decimal("2.5")) == 60
    assert _total(_CED, "2", month, EmploymentPeriod(date(2025, 9, 1))) == 0
    gone = EmploymentPeriod(date(2020, 1, 1), date(2025, 8, 31))
    assert _total(_CED, "2", month, gone) == 0
    assert _total(_CED, "2", month, lost=None) == 0


@pytest.mark.census("ced-assoced")
def test_ced_pays_an_apprentice_on_the_level_of_inquadramento() -> None:
    """Destination level 2, first half two levels below, second half one."""
    for months in (6, 30):
        apprentice = Apprentice(months_elapsed=months, track="professionalizzante_36")
        assert _total(_CED, "2", (2025, 9), contract=apprentice) == 80


def _run(
    ccnl_id: str,
    level: str,
    month: int,
    lost: Decimal | None,
    section: str | None = None,
    contract: Permanent | FixedTerm | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                contract_type=contract or Permanent(),
                employment_period=_ALWAYS,
                pension_fund=NoPensionFund(),
                una_tantum_reduced_months=lost,
            ),
            prior_year=_BIENNIUM,
            employer=EmployerProfile(headcount=Headcount(20), subsector=section),
        )
    )


def _inputs(result: PeriodResult, capability: str) -> list[dict[str, object]]:
    return [dict(d.inputs) for d in result.decisions if d.capability == capability]


@pytest.mark.census("autostrade-trafori")
def test_autostrade_enters_the_inps_base_and_not_the_tfr() -> None:
    """Level C: 700.00 more of gross and of INPS base, the TFR base still.

    The part of 2025 is taxed at 23%, the rate on 24,000, the half of the
    income of the two years before: (350 - 33.21 of INPS) x 23% = 72.86.  The
    part of 2026 is taxed with the run, neither at 5%.
    """
    without = _run(_AUTOSTRADE, "C", 7, None, "sezione_1")
    paid = _run(_AUTOSTRADE, "C", 7, _NONE_LOST, "sezione_1")

    assert paid.period_gross - without.period_gross == Decimal("700.00")
    bases = [_inputs(r, "inps_employee")[0]["actual_base"] for r in (without, paid)]
    assert Decimal(str(bases[1])) - Decimal(str(bases[0])) == Decimal("700.00")
    tfr = [_inputs(r, "tfr")[0]["base"] for r in (without, paid)]
    assert tfr[0] == tfr[1]
    taxes = {
        d.reason_code: d.amount
        for d in paid.decisions
        if d.capability == "contract_renewal_arrears"
    }
    assert taxes == {
        "separate_taxation": Decimal("72.86"),
        "ordinary_taxation": Decimal("350.00"),
    }


@pytest.mark.census("pulizia-artigianato-confartigianato")
def test_pulizia_is_taxed_apart_and_asks_for_the_months_lost() -> None:
    """(52 - 5.13 of INPS) x 23% = 10.78 in February; unstated months block the net."""
    without = _run(_PULIZIA, "5", 2, None)
    paid = _run(_PULIZIA, "5", 2, _NONE_LOST)

    assert paid.period_gross - without.period_gross == Decimal("52.00")
    assert [
        (d.reason_code, d.amount)
        for d in paid.decisions
        if d.capability == "contract_renewal_arrears"
    ] == [("separate_taxation", Decimal("10.78"))]
    asked = {b.detail for b in without.blockers if b.code == "missing_fact"}
    assert "una_tantum_reduced_months" in asked
    assert "una_tantum_reduced_months" not in {b.detail for b in paid.blockers}


def _asked(result: PeriodResult) -> set[str | None]:
    return {b.detail for b in result.blockers if b.code == "missing_fact"}


def _una_tantum(result: PeriodResult) -> list[tuple[str, Decimal | None]]:
    return [
        (d.reason_code, d.amount)
        for d in result.decisions
        if d.capability == "una_tantum"
    ]


@pytest.mark.census("autostrade-trafori")
def test_autostrade_asks_for_the_section_in_july_2026_alone() -> None:
    """Not stated: nothing paid and the section asked, in July and no more."""
    july = _run(_AUTOSTRADE, "C", 7, _NONE_LOST)

    assert _una_tantum(july) == [("una_tantum_subsector_missing", Decimal(0))]
    assert "subsector" in _asked(july)
    (issue,) = (i for i in july.issues if i.code == "una_tantum_subsector_unknown")
    assert "sezione_1, sezione_2, sezione_3, sezione_4, sezione_5" in issue.message
    for month in (6, 8):
        other = _run(_AUTOSTRADE, "C", month, None)
        assert _una_tantum(other) == []
        assert "subsector" not in _asked(other)


def _limited(result: PeriodResult) -> list[str]:
    return [b.detail for b in result.blockers if b.code == "open_limitation"]


@pytest.mark.parametrize(
    "section", ["sezione_2", "sezione_3", "sezione_4", "sezione_5"]
)
@pytest.mark.parametrize("month", [7, 8])
@pytest.mark.parametrize("lost", [None, _NONE_LOST])
def test_autostrade_sections_two_to_five_are_not_payable(
    section: str, month: int, lost: Decimal | None
) -> None:
    """Paid at the minimi of sezione 1: a limitation blocks every month.

    Level C of sezione 2 has 926.90 + 522.02 = 1,448.92 a month (renewal of
    26 June 2026, p. 23) against 2,593.63 paid.  The fact asked for in July
    does not hide it.
    """
    result = _run(_AUTOSTRADE, "C", month, lost, section)

    assert _limited(result) == [
        "autostrade-trafori/sections_two_to_five_paid_as_section_one"
    ]
    assert not result.is_payable
    asks = month == 7 and lost is None and section != "sezione_5"
    assert ("una_tantum_reduced_months" in _asked(result)) is asks


@pytest.mark.parametrize("section", ["sezione_1", None])
def test_autostrade_section_one_and_not_stated_have_no_limitation(
    section: str | None,
) -> None:
    """The minimi are those of sezione 1; not stated, July asks for it."""
    july = _run(_AUTOSTRADE, "C", 7, _NONE_LOST, section)

    assert _limited(july) == []
    assert ("subsector" in _asked(july)) is (section is None)


def test_autostrade_warns_about_the_section_one_default() -> None:
    """The notice does not change August pay or add a blocker."""
    unstated = _run(_AUTOSTRADE, "C", 8, None)
    ordinary = _run(_AUTOSTRADE, "C", 8, None, "sezione_1")
    alternate = _run(_AUTOSTRADE, "C", 8, None, "sezione_2")

    (notice,) = (i for i in unstated.issues if i.code == "limitation_scope_unknown")
    assert notice.fact == "subsector"
    assert not notice.blocks
    assert "EmployerProfile.subsector" in notice.message
    assert "those of sezione 1" in notice.message
    assert unstated.period_gross == ordinary.period_gross == alternate.period_gross
    assert unstated.period_gross == Decimal("2579.22")
    assert unstated.period_net == ordinary.period_net == Decimal("2008.49")
    assert (
        unstated.period_employer_cost
        == ordinary.period_employer_cost
        == Decimal("3564.08")
    )
    assert unstated.blockers == ordinary.blockers
    assert _limited(alternate)
    assert all(
        i.code != notice.code for result in (ordinary, alternate) for i in result.issues
    )


@pytest.mark.census("autostrade-trafori")
def test_autostrade_asks_nothing_when_nothing_can_be_owed() -> None:
    """A fixed term in any section; a level C of sezione 5, a dash."""
    term = _run(_AUTOSTRADE, "C", 7, None, contract=FixedTerm(renewals=0))
    dash = _run(_AUTOSTRADE, "C", 7, None, "sezione_5")

    for result in (term, dash):
        assert not {"subsector", "una_tantum_reduced_months"} & _asked(result)
        assert sum(a or 0 for _, a in _una_tantum(result)) == 0
