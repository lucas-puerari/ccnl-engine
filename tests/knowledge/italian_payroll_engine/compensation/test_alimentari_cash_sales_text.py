"""Cash handling and the sales staff of the Alimentari.

CCNL of 1 March 2024 (sha256
11792ad3df71999684bae85fea8aaf1e3d492d477043eecc78545b5f41db842c, PDF pages):
Art. 56 (p. 126), Annex 5 (p. 297) and the protocol of the viaggiatori o
piazzisti, Arts. 6, 10 and 13 (pp. 168-174), whose I category is level 2 and
whose II category is level 3.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
    PayrollRun,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.pay_item.facade import NoticeIndemnityItem
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_ID = "alimentari-federalimentare"
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_SALES = ("sales_representative", "travelling_salesperson")
_MARCH = PayrollRun.regular(2026, 3)
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("level", "category", "subsector", "role", "run", "amount"),
    [
        ("3", _I, "carni", "maneggio_denaro", _MARCH, ["146.19"]),
        ("3", _I, "carni", "maneggio_denaro", _THIRTEENTH, ["146.19"]),
        ("3", _O, "carni", "maneggio_denaro", _MARCH, []),
        ("3", _O, "avicoli", "maneggio_denaro_avicoli", _MARCH, ["146.19"]),
        ("2", _I, "carni", "maneggio_denaro_vendita", _MARCH, ["163.69"]),
        ("3", _I, "carni", "maneggio_denaro_vendita", _MARCH, ["135.75"]),
        ("2", _I, "carni", "maneggio_denaro_vendita", _THIRTEENTH, []),
        ("5", _O, "saccarifero", "maneggio_denaro", _MARCH, ["92.14"]),
    ],
    ids=[
        "clerk",
        "clerk-thirteenth",
        "operaio",
        "poultry-operaio",
        "sales-first-category",
        "sales-second-category",
        "sales-thirteenth",
        "sugar",
    ],
)
def test_the_cash_handling_allowance(
    level: str,
    category: WorkerCategory,
    subsector: str,
    role: str,
    run: PayrollRun,
    amount: list[str],
) -> None:
    """7% of minimo and contingenza for the clerks, 6.5% in sales, 5% in sugar.

    Level 3: 1566.16 + 522.32 = 2088.48, 7% is 146.19 and 6.5% is 135.75.
    Level 2: 1987.80 + 530.51 = 2518.31, 6.5% is 163.69, "per dodici
    mensilità".  Sugar level 5 (p. 220): 1325.21 + 517.65 = 1842.86, 5% is
    92.14, the fixed production premium left out (p. 212).
    """
    result = commercio_run(
        run=run,
        payment_date=date(2026, run.month, 27),
        ccnl_id=_ID,
        level_code=level,
        category=category,
        roles=frozenset({role}),
        employer=EmployerProfile(
            headcount=Headcount(50), subsector=subsector, second_level_premium=True
        ),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [i.amount for i in result.pay_items if "MANEGGIO_DENARO" in i.item_id] == [
        Decimal(a) for a in amount
    ]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("category", "amount"), [(_O, "26.50"), (_I, "39.76")], ids=["operaio", "impiegato"]
)
def test_the_zone_increase_of_the_sugar_industry(
    category: WorkerCategory, amount: str
) -> None:
    """Punto 26, pp. 230-231: 2% and 3% of the minimo of level 5, 1325.21."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code="5",
        category=category,
        roles=frozenset({"sugar_zone_genova_milano_roma"}),
        employer=EmployerProfile(
            headcount=Headcount(50), subsector="saccarifero", second_level_premium=True
        ),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [
        i.amount for i in result.pay_items if "MAGGIORAZIONE_ZONA" in i.item_id
    ] == [Decimal(amount)]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize("role", _SALES)
@pytest.mark.parametrize(
    ("months", "earlier_days", "rate", "beyond"),
    [
        (60, 151, "1", False),
        (60, 152, "0.50", False),
        (60, 242, "0.50", False),
        (60, 243, None, True),
        (84, 182, "1", False),
        (84, 183, "0.50", False),
        (84, 364, "0.50", False),
        (84, 365, None, True),
    ],
)
def test_the_sickness_pay_of_the_sales_staff(
    role: str, months: int, earlier_days: int, rate: str | None, beyond: bool
) -> None:
    """Art. 10, p. 171: 5 whole and 3 half months to six years, then 6 and 6.

    A month is a twelfth of 365 days: 152, 243 and 183 days.
    """
    rules = load_ccnl(_ID).work_rules
    assert rules is not None
    sick = rules.sickness_rules_by_role[role]
    assert sick.cumulation is not None
    new = SicknessEpisode("new", date(2026, 3, 2), date(2026, 3, 11))
    last = date(2026, 2, 27)
    earlier = SicknessEpisode(
        "earlier", date.fromordinal(last.toordinal() - earlier_days + 1), last
    )
    worker = SicknessWorker(
        seniority=SeniorityFact(months, new.started_on, SenioritySource.PAYSLIP)
    )
    treatment = CumulativeTreatment(sick, sick.cumulation, new, (earlier,), worker)
    day = treatment.day(1, new.started_on)
    assert day.beyond_comporto is beyond
    if rate is not None:
        assert day.rate == Decimal(rate)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize("role", _SALES)
@pytest.mark.parametrize("subsector", [None, "birra_malto", "avicoli", "saccarifero"])
def test_the_notice_of_the_sales_staff(role: str, subsector: str | None) -> None:
    """Sales Art. 13, pp. 172-173: "hanno raggiunto i cinque anni ... e non i dieci".

    Category II dismissal at each anniversary: 30 and 60 days. At level 3
    base only, 1,566.16 x 30/30 and x 60/30 give 1,566.16 and 3,132.32.
    Resignation terms are "ridotti alla metà"; the existing half-day rounding
    is unchanged.
    """
    rules = load_ccnl(_ID).work_rules
    assert rules is not None
    notice = (
        rules.notice if subsector is None else rules.subsector_rules[subsector].notice
    )
    assert notice is not None
    table = {
        ("2", TerminationCause.DISMISSAL): ((1, 0), (0, 45), (2, 15)),
        ("2", TerminationCause.RESIGNATION): ((0, 15), (0, 22), (1, 7)),
        ("3", TerminationCause.DISMISSAL): ((0, 15), (0, 30), (0, 60)),
        ("3", TerminationCause.RESIGNATION): ((0, 7), (0, 15), (0, 30)),
    }
    for (level, cause), terms in table.items():
        override = notice.level_override(level, frozenset({role}))
        assert override is not None
        found = [
            notice.band(override.table_level, cause, months, _I, part_month=part)
            for months, part in ((59, True), (60, False), (119, True), (120, False))
        ]
        assert [(b.months or 0, b.days or 0) for b in found if b] == [
            terms[0],
            terms[1],
            terms[1],
            terms[2],
        ], (level, cause)
        assert notice.level_override(level, frozenset()) is None


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("roles", "integration"),
    [(frozenset[str](), "2637.04"), (frozenset({_SALES[0]}), "1318.52")],
    ids=["clerk", "sales"],
)
def test_a_month_of_sickness_past_the_fifth(
    roles: frozenset[str], integration: str
) -> None:
    """Art. 10, p. 171: sick from 1 October, half pay from the 153rd day.

    The 153rd day is Monday 2 March.  Level 2 earns 1987.80 + 530.51 + 10.33 +
    108.40 = 2637.04 a month: the clerk is within the 186 days of Art. 47, the
    salesman of the first category gets half, 1318.52.
    """
    hired = date(2025, 4, 1)
    result = commercio_run(
        SicknessEpisode("long", date(2025, 10, 1), date(2026, 3, 31)),
        ccnl_id=_ID,
        level_code="2",
        category=_I,
        roles=roles,
        employer=EmployerProfile(
            headcount=Headcount(50), subsector="carni", second_level_premium=True
        ),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    assert [
        d.inputs["employer_integration"]
        for d in result.decisions
        if "employer_integration" in d.inputs
    ][:1] == [Decimal(integration)]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("level", "hired", "step_adjustment", "amount"),
    [
        ("2", date(2025, 4, 1), 0, "3066.65"),
        ("3", date(2025, 4, 1), 0, "1270.14"),
        ("3", date(2021, 3, 31), -60, "2540.28"),
        ("3", date(2016, 3, 31), -120, "5080.56"),
    ],
    ids=["first", "second", "five-year-anniversary", "ten-year-anniversary"],
)
def test_the_indemnity_of_a_salesman_without_notice(
    level: str, hired: date, step_adjustment: int, amount: str
) -> None:
    """Sales Art. 13, p. 173: "hanno raggiunto" five or ten years, 30 or 60 days.

    There is no EDR or IAR in the 14th (Art. 5). Level 2 at 30 days:
    (2637.04 x 14 - 10.33 - 108.40) / 360 x 30 = 3066.65. Level 3 before
    any pay increments: 1566.16 + 522.32 + 10.33 + 85.41 = 2184.22.
    (2184.22 x 14 - 10.33 - 85.41) / 360 x 15, 30 or 60 gives 1270.14,
    2540.28 or 5080.56. Step service is held at zero for the anniversary cases
    to isolate the notice term.
    """
    ended = date(2026, 3, 31)
    result = commercio_run(
        NoticeIndemnityEvent(ended),
        payment_date=ended,
        ccnl_id=_ID,
        level_code=level,
        category=_I,
        roles=frozenset({_SALES[1]}),
        employer=EmployerProfile(
            headcount=Headcount(50), subsector="carni", second_level_premium=True
        ),
        employment_period=EmploymentPeriod(
            hired, ended, TerminationCause.DISMISSAL, just_cause=False
        ),
        seniority=SeniorityFact(
            0,
            hired,
            SenioritySource.EMPLOYER_RECORDS,
            step_months_adjustment=step_adjustment,
        ),
    )
    assert [
        i.amount for i in result.pay_items if isinstance(i, NoticeIndemnityItem)
    ] == [Decimal(amount)]
