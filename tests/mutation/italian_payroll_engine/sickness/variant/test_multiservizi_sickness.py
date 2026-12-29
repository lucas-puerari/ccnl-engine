"""CNEL 105782 art. 51 (pp. 67-68), replaced by CNEL 139292 pp. 22-24."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, classify_days
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: insured"),),
)


def _rules(category: WorkerCategory) -> SickPayRules:
    agreement = with_sickness_variant(
        load_ccnl("multiservizi-anip"), category, Permanent()
    )
    assert agreement.work_rules is not None
    rule = agreement.work_rules.sickness_rules
    assert rule is not None
    return SickPayRules(inps=_INPS, inps_cover=True, ccnl=rule)


@pytest.mark.parametrize(
    ("category", "integration", "net_basis"),
    [
        (WorkerCategory.OPERAIO, Decimal("44.44"), True),
        (WorkerCategory.IMPIEGATO, Decimal("50.00"), False),
    ],
)
def test_four_day_episode_by_category(
    category: WorkerCategory, integration: Decimal, net_basis: bool
) -> None:
    """EUR 2600/26 = 100/day: 3 waiting days = 300, day 4 INPS = 50.

    Operai: net target 100 minus INPS grossed up at 10% (55.56) = 44.44.
    Impiegati: gross target 100 minus INPS 50 = 50.00. Before both
    categories used the gross default and paid 50.00 integration.
    """
    rules = _rules(category)
    assert rules.ccnl.net_basis is net_basis
    episode = SicknessEpisode("ill", date(2026, 3, 2), date(2026, 3, 5))
    paid = episode_pay(
        episode,
        (episode.started_on, episode.ended_on),
        SicknessTerms(
            rules=rules,
            quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
            chain=MonthlyPayChain(Decimal(2600), Decimal(0), ()),
            employee_rate=Decimal("0.10"),
        ),
    )
    assert paid is not None
    assert paid.absence == Decimal("400.00")
    assert paid.carenza == Decimal("300.00")
    assert paid.inps == Decimal("50.00")
    assert paid.integration == integration


@pytest.mark.parametrize(
    ("category", "last_full", "first_half", "last_half"),
    [
        (WorkerCategory.OPERAIO, 180, 181, 270),
        (WorkerCategory.IMPIEGATO, 150, 151, 365),
    ],
)
def test_episode_band_boundaries(
    category: WorkerCategory, last_full: int, first_half: int, last_half: int
) -> None:
    """A EUR 100 gross daily quota: full = EUR 100, half = EUR 50.

    The rolling 36-month window keeps the job for 365 days independently
    of the end of the operai integration at day 270.
    """
    rules = _rules(category)
    first = date(2026, 1, 1)
    episode = SicknessEpisode("ill", first, first + timedelta(days=365))
    for index, rate in (
        (last_full, 1),
        (first_half, Decimal("0.5")),
        (last_half, Decimal("0.5")),
    ):
        day = first + timedelta(days=index - 1)
        segments = classify_days(episode, (day, day), SicknessHistory(), rules)
        assert len(segments) == 1
        assert segments[0].worker_rate == rate
    day = first + timedelta(days=last_half)
    segments = classify_days(episode, (day, day), SicknessHistory(), rules)
    assert segments[0].worker_rate == 0
    if category is WorkerCategory.OPERAIO:
        assert segments[0].kind is not SickDayKind.BEYOND_COMPORTO
        last_day = first + timedelta(days=364)
        assert (
            classify_days(episode, (last_day, last_day), SicknessHistory(), rules)[
                0
            ].kind
            is not SickDayKind.BEYOND_COMPORTO
        )
    beyond_day = first + timedelta(days=365)
    assert (
        classify_days(episode, (beyond_day, beyond_day), SicknessHistory(), rules)[
            0
        ].kind
        is SickDayKind.BEYOND_COMPORTO
    )
    assert rules.ccnl.comporto_windows[0].comporto_days == 365


def test_the_quadri_have_the_rule_of_the_impiegati() -> None:
    """Art. 10, Quadri, point 7: the rule itself, with its own source."""
    quadro = _rules(WorkerCategory.QUADRO).ccnl
    impiegato = _rules(WorkerCategory.IMPIEGATO).ccnl
    source = {"provenance": impiegato.provenance}
    assert quadro.model_copy(update=source) == impiegato
    assert quadro.provenance is not None
    assert quadro.provenance.location is not None
    assert quadro.provenance.location.page == "20"


def test_the_operai_band_past_day_180_is_of_the_gross_pay() -> None:
    """Art. 51 b: '50% della retribuzione globale', not of the net one.

    A synthetic INPS share of 25% from day 181 (30 June): the 50% band
    takes 25 a paid day on the gross basis, 22.22 if the share were grossed
    up at 10%; the 17 paid days to 19 July differ by 425 / 0.9 - 425 = 47.22.
    """
    inps = InpsSickPayRates(
        carenza_days=3,
        bands=[
            SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5")),
            SickPayBand(day_from=181, day_to=300, rate=Decimal("0.25")),
        ],
        annual_max_days=300,
        coverage=(SickPayCoverage(covered=True, source="test: insured"),),
    )
    rule = _rules(WorkerCategory.OPERAIO).ccnl
    net = rule.model_copy(
        update={
            "day_bands": tuple(
                b.model_copy(update={"gross_basis": False}) for b in rule.day_bands
            )
        }
    )
    episode = SicknessEpisode("long", date(2026, 1, 1), date(2026, 7, 19))
    paid = []
    for ccnl in (rule, net):
        pay = episode_pay(
            episode,
            (date(2026, 6, 30), date(2026, 7, 19)),
            SicknessTerms(
                rules=SickPayRules(inps=inps, inps_cover=True, ccnl=ccnl),
                quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
                chain=MonthlyPayChain(Decimal(2600), Decimal(0), ()),
                employee_rate=Decimal("0.10"),
            ),
        )
        assert pay is not None
        paid.append(pay.integration)
    assert paid == [Decimal("425.00"), Decimal("377.78")]
