"""Direct tests of the common injury and sickness comporto."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.comporto.rules import injury_comporto
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.catalog.loaders import load_ccnl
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
