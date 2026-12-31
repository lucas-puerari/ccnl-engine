"""Direct tests of the common injury and sickness comporto."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from italian_payroll_engine.absence.insured.injury.comporto.rules import injury_comporto
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.types import present
from italian_payroll_engine.sickness.counting.rules import with_window_counting
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.previous.rules import used_before
from italian_payroll_engine.sickness.day.rules import _walk
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.term.rules import SicknessTerms


@pytest.mark.parametrize(
    ("aggregate", "kind", "last_full"),
    [
        (True, None, 160),
        (True, SeriousIllnessKind.TUBERCULOSIS_CARE, 280),
        (True, SeriousIllnessKind.SEVERE_DISABILITY, 280),
        (True, SeriousIllnessKind.ONCOLOGICAL, 400),
        (False, SeriousIllnessKind.ONCOLOGICAL, 360),
    ],
)
def test_common_comporto_band_end(
    aggregate: bool, kind: SeriousIllnessKind | None, last_full: int
) -> None:
    """The 48-month pool deducts 80 earlier days; the continuous pool does not."""
    ccnl = with_window_counting(load_ccnl("bancari-abi"), aggregate)
    work = ccnl.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    injury = work.insured_absence.injury.for_worker(
        apprentice=False, seniority_months=0, category=None
    )
    start = date(2026, 1, 1)
    last = start + timedelta(days=last_full - 2)
    span = last, last + timedelta(days=2)
    old = SicknessEpisode(
        "prior", start - timedelta(days=81), start - timedelta(days=2)
    )
    sick = SicknessTerms(
        rules=SickPayRules(
            load_sick_pay_rates(),
            False,
            work.sickness_rules,
            worker=SicknessWorker(),
        ),
        history=SicknessHistory((old,)),
    )
    event = WorkInjuryEvent(start, span[1], serious_illness_kind=kind)
    rules, recorded, _ = injury_comporto(injury, event, span, sick, 3)
    assert rules is not None
    assert [(b.day_from, b.rate) for b in rules.integration_bands] == [
        (last_full - 2, Decimal(1)),
        (last_full, Decimal(0)),
    ]
    assert (recorded is not None) == aggregate
    assert injury_comporto(injury, event, span, SicknessTerms(), 3) == (
        injury,
        None,
        (),
    )


def test_calendar_year_pool_records_injury_without_changing_injury_pay() -> None:
    """A yearly pool also accepts an injury when no integration bands exist."""
    work = load_ccnl("agenzie-viaggio-fiavet").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    start = date(2026, 3, 10)
    sickness = SickPayRules(load_sick_pay_rates(), False, work.sickness_rules)
    event = WorkInjuryEvent(start, start)
    rules, recorded, issues = injury_comporto(
        injury, event, (start, start), SicknessTerms(rules=sickness), 3
    )
    assert rules == injury
    assert not issues
    assert recorded == SicknessEpisode("work-injury:2026-03-10", start, start)


def test_retention_only_injury_does_not_consume_the_inps_sickness_pool() -> None:
    """The replay counts the five sick days but not the five injury days."""
    work = load_ccnl("agenzie-viaggio-fiavet").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.insured_absence is not None
    since = date(2026, 3, 10)
    sickness = SickPayRules(load_sick_pay_rates(), True, work.sickness_rules)
    injury = WorkInjuryEvent(since, date(2026, 3, 14))
    _, record, _ = injury_comporto(
        work.insured_absence.injury,
        injury,
        (since, injury.ended_on),
        SicknessTerms(rules=sickness),
        3,
    )
    assert record is not None
    earlier = SicknessEpisode("earlier", date(2026, 3, 2), date(2026, 3, 6))
    current = SicknessEpisode("current", date(2026, 3, 16), date(2026, 3, 20))
    used = used_before(
        current, current.started_on, SicknessHistory((earlier, record)), sickness, _walk
    )
    assert used.used == {2026: 5}


def test_waiting_shares_keep_the_day_index_and_used_comporto() -> None:
    """Days 2 to 4 keep 75%, 0% and 25%; day 5 is outside the priced span."""
    ccnl = with_window_counting(load_ccnl("bancari-abi"), True)
    work = present(ccnl.work_rules)
    injury = present(present(work.insured_absence).injury).for_worker(apprentice=False)
    injury = injury.model_copy(update={"comporto_extensions": ()})
    terms = SicknessTerms(
        rules=SickPayRules(load_sick_pay_rates(), False, present(work.sickness_rules))
    )
    start, end = date(2026, 1, 1), date(2026, 1, 4)
    episode = SicknessEpisode("work-injury:2026-01-01", start, end)
    treatment = {
        (2, date(2026, 1, 2)): SimpleNamespace(
            beyond_comporto=False, rate=Decimal(1), carenza_rate=Decimal("0.75")
        ),
        (3, date(2026, 1, 3)): SimpleNamespace(
            beyond_comporto=True, rate=Decimal(1), carenza_rate=Decimal("0.75")
        ),
        (4, end): SimpleNamespace(
            beyond_comporto=False, rate=Decimal("0.5"), carenza_rate=Decimal("0.25")
        ),
    }
    year = SimpleNamespace(
        episode=episode,
        history_reach=True,
        day=lambda index, day: treatment[index, day],
    )
    event = WorkInjuryEvent(start, end, serious_illness_kind=SeriousIllnessKind.AIDS)
    with (
        patch.object(SickPayRules, "year", return_value=year),
        patch.object(
            SicknessHistory, "check", autospec=True, side_effect=SicknessHistory.check
        ) as checked,
    ):
        changed, recorded, (issue,) = injury_comporto(
            injury, event, (start, end), terms, 3
        )
    assert recorded == episode
    checked.assert_called_once_with(terms.history, episode, start)
    changed = present(changed)
    assert [(b.day_from, b.rate) for b in changed.integration_bands] == [
        (1, Decimal(1)),
        (2, Decimal(0)),
        (3, Decimal("0.5")),
    ]
    assert changed.waiting_shares == (Decimal("0.75"), Decimal(0), Decimal("0.25"))
    assert (issue.fact, issue.status, issue.blocks) == (
        "sickness_known_from",
        CalculationStatus.PROVISIONAL,
        False,
    )


def test_no_comporto_table_does_not_replace_injury_pay() -> None:
    """Without a sickness table the original injury treatment remains."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    injury = work.insured_absence.injury.for_worker(
        apprentice=False, seniority_months=0, category=None
    )
    start = date(2026, 3, 10)
    sickness = SickPayRules(load_sick_pay_rates(), False, work.sickness_rules)
    no_table = replace(
        sickness, ccnl=sickness.ccnl.model_copy(update={"comporto_bands": ()})
    )
    event = WorkInjuryEvent(start, start, serious_illness_kind=SeriousIllnessKind.AIDS)
    assert injury_comporto(
        injury, event, (start, start), SicknessTerms(rules=no_table), 3
    ) == (injury, None, ())
