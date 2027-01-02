"""AFAM 2005 art. 13 cc. 3-4, printed pp. 12-13.

At EUR 100 daily fixed pay, the first 30 sick days pay EUR 100 each,
the following 60 pay EUR 50 each and day 91 pays zero. Art. 10 c. 8,
p. 10 describes a November to October academic cycle. A sick day on
November 1 after 30 sick days in October pays EUR 100, not EUR 50.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.events import MedicalVisitEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("afam-aran")


def _pay(
    day: date,
    prior: SicknessEpisode | None = None,
    *,
    role: str = "academic_year_or_didactic_appointment",
) -> Decimal:
    """Price one sick day.

    Returns:
        The contractual pay on a EUR 100 daily base.
    """
    ccnl = with_sickness_variant(
        load_ccnl("afam-aran"),
        None,
        FixedTerm(),
        roles=frozenset({role}),
    )
    work = ccnl.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    rules = SickPayRules(
        inps=InpsSickPayRates(
            carenza_days=3,
            bands=[SickPayBand(day_from=4, day_to=600, rate=Decimal("0.5"))],
            annual_max_days=600,
            coverage=(SickPayCoverage(covered=True, source="test: no INPS cover"),),
        ),
        inps_cover=False,
        ccnl=work.sickness_rules,
        worker=SicknessWorker(fixed_term=True),
    )
    episode = SicknessEpisode("current", day, day)
    history = SicknessHistory((prior,)) if prior is not None else SicknessHistory()
    return sum(
        (
            part.worker_rate * Decimal(100)
            for part in classify_days(episode, (day, day), history, rules)
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("days", "expected"),
    [(29, "100"), (30, "50"), (89, "50"), (90, "0")],
)
def test_paid_month_boundaries(days: int, expected: str) -> None:
    """Art. 13 c. 4, pp. 12-13: EUR 100, 50 and zero at day 30/31/91."""
    day = date(2026, 10, 31)
    prior = SicknessEpisode(
        "earlier", day - timedelta(days=days), day - timedelta(days=1)
    )
    assert _pay(day, prior) == Decimal(expected)


@pytest.mark.parametrize(("days", "expected"), [(0, 50), (29, 50), (30, 0)])
def test_short_appointment_pays_half_through_day_thirty(
    days: int, expected: int
) -> None:
    """2010 Art. 7 p. 6: EUR 100 x 50% = EUR 50 until the annual limit."""
    day = date(2026, 10, 31)
    prior = (
        SicknessEpisode("earlier", day - timedelta(days=days + 1), date(2026, 10, 29))
        if days
        else None
    )
    assert _pay(day, prior, role="short_fixed_term_appointment") == expected


def test_short_appointment_pays_only_through_contract_end() -> None:
    """2010 Art. 7 p. 6: EUR 1,698.52 / 30 x 50%, rounded daily, x 5."""
    started, ended = date(2026, 2, 1), date(2026, 3, 6)
    result = commercio_run(
        SicknessEpisode("sick", date(2026, 3, 2), date(2026, 3, 11)),
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        category=WorkerCategory.IMPIEGATO,
        contract_type=FixedTerm(term_ends_on=ended),
        employment_period=EmploymentPeriod(started, ended),
        roles=frozenset({"short_fixed_term_appointment"}),
    )
    assert sum(
        i.amount for i in result.pay_items if i.kind == "sickness_item"
    ) == Decimal("141.55")


@pytest.mark.parametrize(
    ("role", "restored"),
    [
        ("academic_year_or_didactic_appointment", "1009.35"),
        ("short_fixed_term_appointment", "504.68"),
    ],
)
def test_ordinary_sickness_does_not_restore_professional_pay(
    role: str, restored: str
) -> None:
    """2005 arts. 11(8)(a) and 13(1,4) pp. 11-13; 2010 art. 7 p. 6.

    €2,523.41 * 12/30 = €1,009.364 before rounding (half is €504.682).
    The engine rounds the waiting and integration segments separately.
    No part of the €231.28 RPD is restored on either side of day 10.
    """
    result = commercio_run(
        SicknessEpisode("sick", date(2026, 3, 11), date(2026, 3, 22)),
        ccnl_id="afam-aran",
        level_code="DOCENTE_PRIMA_FASCIA",
        contract_type=FixedTerm(term_ends_on=date(2026, 10, 31)),
        employment_period=EmploymentPeriod(date(2025, 11, 1), date(2026, 10, 31)),
        roles=frozenset({role}),
    )
    assert sum(
        i.amount for i in result.pay_items if i.kind == "sickness_item"
    ) == Decimal(restored)


_ROLES = ("academic_year_or_didactic_appointment", "short_fixed_term_appointment")
_SICK_DAYS = tuple(date(2026, 3, d) for d in range(11, 23))


@pytest.mark.parametrize("role", _ROLES)
@pytest.mark.parametrize(
    "episode",
    [
        pytest.param(
            SicknessEpisode("s", _SICK_DAYS[0], _SICK_DAYS[-1], service_cause=True),
            id="service-cause",
        ),
        pytest.param(
            SicknessEpisode(
                "s",
                _SICK_DAYS[0],
                _SICK_DAYS[-1],
                serious_illness=True,
                excluded_comporto_days=_SICK_DAYS,
            ),
            id="therapy",
        ),
    ],
)
def test_service_cause_and_therapies_keep_the_whole_pay(
    role: str, episode: SicknessEpisode
) -> None:
    """2005 arts. 15(2-3) p. 15, 11(9) p. 11 and 13(1) p. 12.

    "Spetta l'intera retribuzione", RPD included, also on the appointment
    paid at half: (2,523.41 + 231.28) x 12/30 = EUR 1,101.88; the separate
    waiting and integration segments give back exactly what the days deduct.
    """
    result = commercio_run(
        episode,
        ccnl_id="afam-aran",
        level_code="DOCENTE_PRIMA_FASCIA",
        contract_type=FixedTerm(term_ends_on=date(2026, 10, 31)),
        employment_period=EmploymentPeriod(date(2025, 11, 1), date(2026, 10, 31)),
        roles=frozenset({role}),
    )
    paid = sum(i.amount for i in result.pay_items if i.kind == "sickness_item")
    assert paid == result.unpaid_absence_deduction
    assert abs(paid - Decimal("1101.88")) <= Decimal("0.01")


@pytest.mark.parametrize(("role", "deducted"), [(_ROLES[0], "0"), (_ROLES[1], "9.77")])
def test_technical_staff_have_the_visit_hours(role: str, deducted: str) -> None:
    """2024 art. 170(1-4) PDF pp. 200-201 through 2005 art. 13(1) p. 12.

    Visits follow sick pay: whole in the first month of the academic
    appointment, half on the short one. Operator 2026, D2 PDF p. 32:
    18,285.99 / 12 = 1,523.83; / 156 x 2 hours x 50% = EUR 9.77.
    Teachers are not in art. 170: no leave is priced for them.
    """

    def visit(level: str) -> PeriodResult:
        """Ask two hours after sixteen used.

        Returns:
            The March payslip.
        """
        return commercio_run(
            MedicalVisitEvent(date(2026, 3, 10), Decimal(2), Decimal(16)),
            ccnl_id="afam-aran",
            level_code=level,
            contract_type=FixedTerm(term_ends_on=date(2026, 10, 31)),
            employment_period=EmploymentPeriod(date(2025, 11, 1), date(2026, 10, 31)),
            roles=frozenset({role}),
        )

    result = visit("OPERATORE")
    assert result.unpaid_absence_deduction == Decimal(deducted)
    assert not any(i.blocks for i in result.issues if i.capability == "sickness")
    assert [
        i.code
        for i in visit("DOCENTE_PRIMA_FASCIA").issues
        if i.code.startswith("medical_visit_")
    ] == ["medical_visit_rule_unavailable"]


def test_academic_year_restarts_paid_month() -> None:
    """Art. 13 c. 4, p. 13: November 1 restores EUR 100 after October."""
    prior = SicknessEpisode("earlier", date(2026, 10, 2), date(2026, 10, 31))
    assert _pay(date(2026, 11, 1), prior) == Decimal(100)
    assert _pay(
        date(2026, 10, 31),
        SicknessEpisode("earlier", date(2026, 10, 1), date(2026, 10, 30)),
    ) == Decimal(50)
