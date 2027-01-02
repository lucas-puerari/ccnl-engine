"""The Veneto table of CCNL panificazione artigianato, priced by hand.

Operaio of a Veneto bakery: the ERT of CCRL Veneto 26/1/2026 art. 32 A
(p. 22) by level and the E.R.R. of 0.44 a month (art. 32 B, p. 23); in
2025 the amounts of CCRL 25/7/2022 art. 29 (p. 19) extended by the verbale
of 17/12/2024.  A province outside Veneto owes neither and raises no issue;
no province leaves the run provisional with a notice, never a blocker.
"""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import (
    NoPensionFund,
    PeriodState,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.results import result_to_json
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.territorial.loaders import load_territorial_tables
from italian_payroll_engine.territorial.rules import with_territorial_elements
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

_ENGINE = PayrollEngine.bundled()


def _ferie(days: int) -> LeaveTakenEvent:
    return LeaveTakenEvent(date(2026, 3, 9), "ferie", Decimal(days))  # type: ignore[arg-type]


_CCNL = "panificazione-artigianato-confartigianato"
_VENETO = frozenset({"IT-BL", "IT-PD", "IT-RO", "IT-TV", "IT-VE", "IT-VI", "IT-VR"})
_ERT = {
    "A1S": "23.53",
    "A1": "19.64",
    "A2": "16.42",
    "A3": "12.54",
    "A4": "10.43",
    "B1": "14.43",
    "B2": "7.65",
    "B3S": "6.43",
    "B3": "6.21",
    "B4": "5.00",
}
_ERT_FOOD = {
    "1S": "144.30",
    "1": "115.44",
    "2": "94.35",
    "3A": "81.03",
    "3": "68.82",
    "4": "61.05",
    "5": "53.28",
    "6": "42.18",
}


def _run(
    province: str | None,
    level: str = "A2",
    month: tuple[int, int] = (2026, 3),
    *,
    events: tuple[WorkEvent, ...] = (),
    weekly_hours: int | None = None,
) -> PeriodResult:
    year, number = month
    hours = None if weekly_hours is None else WeeklyHours(Decimal(weekly_hours))
    full = None if weekly_hours is None else WeeklyHours(Decimal(40))
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, number),
            payment_date=date(year, number, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                category=(
                    WorkerCategory.QUADRO if level == "A1S" else WorkerCategory.OPERAIO
                ),
                seniority=new_hire(year),
                roles=frozenset(),
                tfr_fund=no_tfr_fund(year),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                weekly_hours=hours,
                full_time_weekly_hours=full,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(work_province=province, events=events),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _territorial(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id: item.amount
        for item in result.pay_items
        if item.item_id.startswith(("allowance_ert_", "allowance_err_"))
    }


def _territorial_issues(result: PeriodResult) -> list[tuple[str, str]]:
    return [
        (i.code, i.status.value)
        for i in result.issues
        if i.capability == "territorial_supplement"
    ]


def _territorial_blockers(result: PeriodResult) -> set[tuple[str, str]]:
    return {
        (b.code.value, b.detail)
        for b in result.blockers
        if b.feature == "territorial_supplement"
    }


@pytest.mark.parametrize(("level", "ert"), sorted(_ERT.items()))
def test_a_verona_worker_is_paid_the_ert_of_the_level(level: str, ert: str) -> None:
    """March 2026, Verona: the ERT of art. 32 A and the E.R.R. of art. 32 B."""
    result = _run("IT-VR", level)
    assert _territorial(result) == {
        "allowance_ert_veneto_2026-03-regular": Decimal(ert),
        "allowance_err_veneto_2026-03-regular": Decimal("0.44"),
    }
    assert _territorial_issues(result) == []
    assert _territorial_blockers(result) == set()


def test_the_2022_amounts_are_paid_in_2025() -> None:
    """June 2025, Padova: the art. 29 amount extended by the verbale of 2024.

    The bundle has no tax tables of 2025 for the sector: the transformer
    alone, on the bundled CCNL and table.
    """
    ccnl = load_ccnl(_CCNL)
    outcome = with_territorial_elements(
        ccnl,
        load_territorial_tables("panificazione-artigianato"),
        "IT-PD",
        WorkerCategory.QUADRO,
        "A1S",
        date(2025, 6, 1),
    )
    assert (outcome.gap, outcome.unpriced) == (None, ())
    paid = {
        a.code: a.monthly.value_at(date(2025, 6, 1))
        for a in outcome.ccnl.level_by_code("A1S").fixed_allowances
        if a.code.endswith("_veneto")
    }
    assert paid == {"ert_veneto": Decimal("23.53"), "err_veneto": Decimal("0.44")}


def test_a_milano_worker_owes_no_veneto_element_and_no_issue() -> None:
    """Outside Veneto: same pay as before the table, no provincial issue."""
    milano, verona = _run("IT-MI"), _run("IT-VR")
    assert _territorial(milano) == {}
    assert _territorial_issues(milano) == []
    assert _territorial_blockers(milano) == set()
    assert milano.assurance.calculation is verona.assurance.calculation
    gross = {i.item_id: i.amount for i in milano.pay_items}
    assert gross["base_salary_2026-03-regular"] == Decimal("1883.17")


def test_no_province_leaves_the_run_provisional() -> None:
    """No province: the Veneto elements left out, a notice that does not block."""
    result = _run(None)
    assert _territorial(result) == {}
    (issue,) = [i for i in result.issues if i.capability == "territorial_supplement"]
    assert issue.code == "work_province_unknown"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "work_province"
    assert issue.cause is IssueCause.FACT
    assert issue.message == (
        "the CCNL pays the elements of the panificazione-artigianato tables "
        "(err_veneto, ert_veneto) "
        "to a worker whose place of work is in IT-BL, IT-PD, IT-RO, IT-TV, "
        "IT-VE, IT-VI, IT-VR; the province of work is not stated, so the "
        "amounts shown leave them out and hold elsewhere: state "
        "PeriodFacts.work_province"
    )
    assert issue.blocks is False
    assert issue in result.notices
    assert {i.code for i in result.notices} == {"subsector_default", issue.code}
    assert _territorial_blockers(result) == set()
    milano = _run("IT-MI")
    assert set(result.blockers) == set(milano.blockers)
    assert result.is_payable is milano.is_payable
    notices = json.loads(result_to_json(result))["derived"]["notices"]["$tuple"]
    (notice,) = [n for n in notices if '"work_province_unknown"' in json.dumps(n)]
    assert '"blocks": false' in json.dumps(notice)


def test_three_days_of_ferie_take_three_26ths() -> None:
    """Verona A2, 3 days of ferie: 16.42 - 3 x 16.42 / 26 = 14.5254, 14.53."""
    result = _run("IT-VR", events=(_ferie(3),))
    assert _territorial(result) == {
        "allowance_ert_veneto_2026-03-regular": Decimal("14.53"),
        "allowance_err_veneto_2026-03-regular": Decimal("0.44"),
    }
    ids = {lim.id for lim in result.limitations}
    assert not any(i.endswith("territorial_worked_hours") for i in ids)


def test_an_injury_counts_as_worked() -> None:
    """An INAIL injury of five days: the ERT whole."""
    injury = WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13))
    result = _run("IT-VR", events=(injury,))
    ert = _territorial(result)["allowance_ert_veneto_2026-03-regular"]
    assert ert == Decimal("16.42")


def test_a_part_time_worker_loses_the_days_after_the_proration() -> None:
    """Half time, 3 days of ferie: 16.42 x 23/26 = 14.53, then x 20/40 = 7.27."""
    result = _run("IT-VR", events=(_ferie(3),), weekly_hours=20)
    ert = _territorial(result)["allowance_ert_veneto_2026-03-regular"]
    assert ert == Decimal("7.27")
    whole = _territorial(_run("IT-VR", weekly_hours=20))
    assert whole["allowance_ert_veneto_2026-03-regular"] == Decimal("8.21")


def _rol(hours: int) -> LeaveTakenEvent:
    return LeaveTakenEvent(date(2026, 3, 10), "rol", Decimal(hours))  # type: ignore[arg-type]


def _ert(result: PeriodResult) -> Decimal:
    return _territorial(result)["allowance_ert_veneto_2026-03-regular"]


def test_four_hours_of_rol_take_a_share_of_a_day() -> None:
    """40 h a week: 4 / (40/6) = 0.6 day, 16.42 x 25.4/26 = 16.04.

    Without stated hours the day is the divisor over 26 (173/26): 0.6012
    day, 16.0403, the same 16.04.
    """
    stated = _run("IT-VR", events=(_rol(4),), weekly_hours=40)
    assert _ert(stated) == Decimal("16.04")
    assert _ert(_run("IT-VR", events=(_rol(4),))) == Decimal("16.04")


def test_a_part_timer_reads_hours_on_its_own_day() -> None:
    """20 h a week, a day of 20/6 h.

    Two hours: 0.6 day, 16.42 x 25.4/26 = 16.04, half time 8.02.  Four
    hours fill the day, at most one: 16.42 x 25/26 = 15.79, half 7.90.
    """
    two = _run("IT-VR", events=(_rol(2),), weekly_hours=20)
    assert _ert(two) == Decimal("8.02")
    four = _run("IT-VR", events=(_rol(4),), weekly_hours=20)
    assert _ert(four) == Decimal("7.90")


def test_overlapping_sickness_counts_each_date_once() -> None:
    """An episode 9-11 March and ferie on 10 and 11: three days, 14.53."""
    episode = SicknessEpisode(
        episode_id="s1", started_on=date(2026, 3, 9), ended_on=date(2026, 3, 11)
    )
    ferie = LeaveTakenEvent(date(2026, 3, 10), "ferie", Decimal(2))  # type: ignore[arg-type]
    result = _run("IT-VR", events=(episode, ferie))
    assert _ert(result) == Decimal("14.53")


def test_ferie_outside_veneto_change_no_territorial_element() -> None:
    """Ferie in Milano: no ERT to reduce."""
    assert _territorial(_run("IT-MI", events=(_ferie(3),))) == {}


def test_the_table_of_the_family_is_bundled() -> None:
    """One Veneto table: the ERT per level, the E.R.R. flat, both open-ended."""
    (table,) = load_territorial_tables("panificazione-artigianato")
    assert table.provinces == _VENETO
    assert table.checked_on == date(2026, 12, 6)
    ert, err = table.elements
    assert (ert.code, err.code) == ("ert_veneto", "err_veneto")
    assert (ert.kind, err.kind) == ("monthly_allowance", "monthly_allowance")
    assert (ert.tfr_relevant, err.tfr_relevant) == (False, False)
    assert (ert.extra_months, err.extra_months) == (False, False)
    assert (ert.apprenticeship_pct_relevant, err.apprenticeship_pct_relevant) == (
        True,
        False,
    )
    assert (ert.absence_day_divisor, err.absence_day_divisor) == (26, None)
    assert ert.categories is None
    assert err.categories is None
    assert ert.amount_by_level is not None
    march = date(2026, 3, 1)
    by_level = ert.amount_by_level.items()
    amounts = {code: str(s.value_at(march)) for code, s in by_level}
    assert amounts == _ERT | _ERT_FOOD
    a1s = ert.amount_by_level["A1S"]
    assert [p.valid_from for p in a1s.periods] == [
        date(2022, 7, 1),
        date(2025, 1, 1),
        date(2026, 1, 1),
    ]
    assert a1s.periods[-1].valid_until is None
    assert a1s.period_at(date(2022, 6, 30)) is None
    assert err.value is not None
    assert err.value.periods[0].valid_from == date(2021, 1, 1)
    assert err.value.periods[-1].valid_until is None
    assert {str(p.value) for p in err.value.periods} == {"0.44"}
