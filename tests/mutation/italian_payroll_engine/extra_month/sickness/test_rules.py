"""The days of a sickness that accrue no tredicesima, lavoro domestico.

Art. 39 c. 3 and art. 27 cc. 4-6: 10 days up to six months of seniority, 45
from six months, 180 over two years, half as long again for an oncological
illness, over the 365 days that end on the sick day.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.extra_month.qualification.services import non_accruing_days
from italian_payroll_engine.extra_month.sickness.rules import late_sickness_days
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource, WorkPattern
from italian_payroll_engine.sickness.cumulation.extended.rules import disability_unknown
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.types import present

_DOMESTIC = load_ccnl("lavoro-domestico-convivente")
_WORK = present(_DOMESTIC.work_rules)
_RULES = present(_WORK.sickness_rules)
_DAY = date(2026, 1, 1)


def _ill(start: date, days: int, name: str = "A") -> SicknessEpisode:
    return SicknessEpisode(name, start, start + timedelta(days=days - 1))


def _months(months: int) -> SeniorityFact:
    return SeniorityFact(months, _DAY, SenioritySource.PAYSLIP)


_NEW = SicknessWorker(seniority=_months(0))


def test_extra_months_stop_only_in_shared_unpaid_bank() -> None:
    """The extension does not accrue; neither absence alone nor day 241 qualifies."""
    ccnl = load_ccnl("panificazione-assipan")
    illness = _ill(_DAY, 242)
    oncology = replace(illness, serious_illness_kind=SeriousIllnessKind.ONCOLOGICAL)
    assert not late_sickness_days([illness], (), ccnl, _NEW)
    expected = {_DAY + timedelta(days=n) for n in range(180, 240)}
    assert late_sickness_days([oncology], (), ccnl, _NEW) == expected
    rules = present(present(ccnl.work_rules).sickness_rules)
    cumulation = present(rules.cumulation)
    date_in_extension = min(expected)
    ordinary = CumulativeTreatment(rules, cumulation, illness, (), _NEW)
    diagnosed = replace(ordinary, episode=oncology)
    assert disability_unknown(ordinary, date_in_extension)
    assert not disability_unknown(diagnosed, date_in_extension)
    assert (
        late_sickness_days([oncology], (), ccnl, replace(_NEW, disabled=True))
        == expected
    )


@pytest.mark.parametrize(
    ("months", "days", "serious"),
    [
        (0, 10, False),
        (5, 10, False),
        (6, 45, False),
        (23, 45, False),
        (24, 180, False),
        (None, 180, False),
        (0, 15, True),
        (6, 68, True),
        (24, 270, True),
        (None, 270, True),
    ],
)
def test_the_days_past_the_comporto_accrue_nothing(
    months: int | None, days: int, serious: bool
) -> None:
    """The last day of the comporto still accrues, the next one does not."""
    worker = SicknessWorker(seniority=None if months is None else _months(months))
    inside = replace(_ill(_DAY, days), serious_illness=serious)
    past = replace(_ill(_DAY, days + 2), serious_illness=serious)

    assert late_sickness_days([inside], (), _DOMESTIC, worker) == frozenset()
    late = {_DAY + timedelta(days=days), _DAY + timedelta(days=days + 1)}
    assert late_sickness_days([past], (), _DOMESTIC, worker) == late
    assert non_accruing_days([past], _DOMESTIC, worker) == late
    assert non_accruing_days([], _DOMESTIC, worker, [past]) == late


def test_the_sickness_of_a_year_counts_together() -> None:
    """Six days, six more in March: the 11th and the 12th are late.

    The order of the events does not matter, and a recorded episode counts as
    one of the run.
    """
    first, second = _ill(_DAY, 6), _ill(date(2026, 3, 1), 6, "B")
    late = {date(2026, 3, 5), date(2026, 3, 6)}

    assert late_sickness_days([second, first], (), _DOMESTIC, _NEW) == late
    assert late_sickness_days([second], [first], _DOMESTIC, _NEW) == late


def test_a_sickness_out_of_the_year_no_longer_counts() -> None:
    """The 365 days that end on the day: 1 January 2025 is out on 1 January 2026."""
    seniority = SeniorityFact(6, date(2025, 1, 1), SenioritySource.PAYSLIP)
    worker = SicknessWorker(seniority=seniority)
    first = _ill(date(2025, 1, 1), 45)
    inside, out = _ill(date(2025, 12, 31), 1, "B"), _ill(_DAY, 1, "B")

    assert late_sickness_days([first, inside], (), _DOMESTIC, worker) == {
        date(2025, 12, 31)
    }
    assert late_sickness_days([first, out], (), _DOMESTIC, worker) == frozenset()


@pytest.mark.parametrize("known", [True, False])
def test_an_episode_of_two_months_counts_once(known: bool) -> None:
    """Recorded up to 31 January and stated to 4 February: its last end holds."""
    cut, whole = _ill(date(2026, 1, 25), 7), _ill(date(2026, 1, 25), 11)
    events, recorded = ([whole], [cut]) if known else ([whole, cut], [])

    assert late_sickness_days(events, recorded, _DOMESTIC, _NEW) == {date(2026, 2, 4)}


def test_an_injury_is_not_a_sickness() -> None:
    """The days of an injury count on their own."""
    injury = WorkInjuryEvent(_DAY, _DAY + timedelta(days=9))
    ill = _ill(date(2026, 2, 1), 10)

    assert late_sickness_days([injury, ill], (), _DOMESTIC, _NEW) == frozenset()


def test_a_contract_without_the_clause_accrues_throughout() -> None:
    """No contract, work rules, sickness rules, count or clause: none is late."""
    ill = _ill(_DAY, 300)
    count = present(_RULES.cumulation).model_copy(
        update={"extra_months_within_comporto": False}
    )
    sickness = (
        None,
        _RULES.model_copy(update={"cumulation": None}),
        _RULES.model_copy(update={"cumulation": count}),
    )
    works = [_WORK.model_copy(update={"sickness_rules": rules}) for rules in sickness]

    assert late_sickness_days([ill], (), None) == frozenset()
    for work in (None, *works):
        ccnl = _DOMESTIC.model_copy(update={"work_rules": work})
        assert late_sickness_days([ill], (), ccnl) == frozenset()


_UNIMATICA = load_ccnl("informatica-pmi-unimatica")
_THREE_DAYS = SicknessWorker(
    work_pattern=WorkPattern((Decimal(8),) * 3 + (Decimal(0),) * 4),
    week_days=5,
    hours_share=Decimal("0.6"),
)


@pytest.mark.parametrize(
    ("worker", "first"),
    [
        pytest.param(SicknessWorker(), date(2027, 4, 1), id="permanent"),
        pytest.param(SicknessWorker(disabled=True), date(2027, 4, 1), id="disabled"),
        pytest.param(
            SicknessWorker(fixed_term=True, contract_months=24),
            date(2026, 9, 28),
            id="fixed-term-of-24-months",
        ),
        pytest.param(
            SicknessWorker(fixed_term=True), date(2027, 4, 1), id="length-not-stated"
        ),
        pytest.param(_THREE_DAYS, date(2027, 6, 30), id="three-days-a-week"),
    ],
)
def test_the_first_late_day_by_the_facts_of_the_worker(
    worker: SicknessWorker, first: date
) -> None:
    """Informatica Unimatica: 90 days left out, then 365, 180, or 195 agreed days."""
    ill = replace(
        _ill(_DAY, 730),
        hospital_stays=(),
        serious_illness=False,
        excluded_comporto_days=(),
    )

    assert min(late_sickness_days([ill], (), _UNIMATICA, worker)) == first
