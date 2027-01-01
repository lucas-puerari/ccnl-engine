"""Sickness episodes paid by the runs of the months they touch.

Metalmeccanico C3 operaio (INPS sector industria, so INPS covers the
worker): 2158.26 EUR a month to May 2026 and 2211.43 from June, daily
quota by 26 = 83.01 EUR, CCNL integration and carenza at 100%.  With a
seniority under three years (CCNL Federmeccanica, Sez. Quarta Titolo VI
Art. 2) the first 122 days of the treatment chain are paid in full and the
later ones at 80%, and the comporto breve is 183 days over three years.  The
integration reaches the net pay: the INPS share, free of contributions, counts
for itself / 0.9051 (the worker's rate is 9.49%).
INPS: carenza days 1-3, 50% on days 4-20, 66.66% on days 21-180.  Every
amount below is computed by hand from those rules, amounts rounded half up
to the cent.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.assurance.models import BlockerCode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import DataIntegrityError, InvalidInputError
from italian_payroll_engine.event.facade import SickLeaveEvent
from italian_payroll_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.issue.handlers import (
    episode_window_notices,
)
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from tests.integration.italian_payroll_engine.sickness.builders import (
    sickness_episode,
)
from tests.knowledge.italian_payroll_engine.contribution.oracles import (
    contribution_base,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.sickness.indemnity.models import InpsSickPayRates

_FEB_TO_MAR = sickness_episode("2026-02-20", date(2026, 2, 20), date(2026, 3, 13))
_MARCH = sickness_episode("2026-03-09", date(2026, 3, 9), date(2026, 3, 13))


def _req(
    month: int,
    *events: object,
    opening: PeriodState | None = None,
    slug: str = "metalmeccanico-federmeccanica",
    level: str = "C3",
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=month),
        payment_date=date(2026, month, 27),
        ccnl_id=slug,
        level_code=level,
        seniority=new_hire(),
        opening_state=opening or PeriodState.zero(),
        events=events,  # type: ignore[arg-type]
        category=category,
    )


def _sick(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id.rsplit("_", 1)[1]: item.amount
        for item in result.pay_items
        if "_evt" in item.item_id
    }


def _decision(result: PeriodResult) -> CalculationDecision:
    (decision,) = (d for d in result.decisions if d.capability == "sickness")
    return decision


class TestMultiPeriodEpisode:
    """One episode from Friday 20 February to Friday 13 March 2026."""

    def test_february_pays_carenza_and_the_first_band(self) -> None:
        """20-22 Feb carenza (2 payable days), 23-28 Feb INPS 50% (6 days).

        Carenza 2158.26 * 2 / 26 = 166.02; band 2158.26 * 6 / 26 = 498.06,
        INPS 249.03, employer 498.06 - 275.14 = 222.92; deduction 664.08.
        """
        result = calculate_period(
            _req(2, _FEB_TO_MAR), repo=bundled_repository(), resolver=bundled_policies()
        )
        assert _sick(result) == {
            "abs": Decimal("664.08"),
            "inps": Decimal("249.03"),
            "intg": Decimal("222.92"),
            "crnz": Decimal("166.02"),
        }
        assert result.closing_state.accrual.sickness_episodes == (
            _FEB_TO_MAR.through(date(2026, 2, 28)),
        )

    def test_march_continues_the_day_count(self) -> None:
        """1-11 Mar are days 10-20 (9 payable), 12-13 Mar days 21-22.

        9 days: 747.09, INPS 373.545 -> 373.55, employer 747.09 - 412.72 =
        334.37; 2 days: 166.02, INPS 166.02 * 0.6666 = 110.67, employer
        166.02 - 122.27 = 43.75; together 378.12.
        """
        february = calculate_period(
            _req(2, _FEB_TO_MAR), repo=bundled_repository(), resolver=bundled_policies()
        )
        march = calculate_period(
            _req(3, _FEB_TO_MAR, opening=february.closing_state),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert _sick(march) == {
            "abs": Decimal("913.11"),
            "inps": Decimal("484.22"),
            "intg": Decimal("378.12"),
        }
        decision = _decision(march)
        # The episode states no INPS base: the share above is on the CCNL
        # quota and the run lacks the fact, as it lacks the end of the
        # probation, after which the CCNL pay is due.
        assert decision.reason_code == "sickness_probation_unknown"
        # INPS 484.22 and the employer 378.12.
        assert decision.amount == Decimal("862.34")
        assert ("missing_fact", "inps_base") in {
            (b.code, b.detail) for b in march.blockers
        }

    def test_inps_indemnity_stays_out_of_the_contribution_base(self) -> None:
        """The month less the days off, plus what the employer pays for them."""
        result = calculate_period(
            _req(2, _FEB_TO_MAR), repo=bundled_repository(), resolver=bundled_policies()
        )
        assert result.closing_state.accrual.inps_base(2026).own == contribution_base(
            Decimal("2158.26")
            - Decimal("664.08")
            + Decimal("166.02")
            + Decimal("222.92")
        )


class TestHireMonth:
    """Hired on Wednesday 4 March 2026: 24 of 26 payable days."""

    def test_sick_days_use_the_same_quota_as_the_hire(self) -> None:
        """9-11 Mar carenza 249.03; 12-13 Mar 166.02 - 83.01 / 0.9051 = 74.31."""
        request = replace(
            _req(3, _MARCH),
            employment_period=EmploymentPeriod(started_on=date(2026, 3, 4)),
        )
        result = calculate_period(
            request, repo=bundled_repository(), resolver=bundled_policies()
        )
        assert _sick(result) == {
            "abs": Decimal("415.05"),
            "inps": Decimal("83.01"),
            "intg": Decimal("74.31"),
            "crnz": Decimal("249.03"),
        }
        base = sum(
            i.amount for i in result.pay_items if i.kind == "base_salary_earning"
        )
        assert base == Decimal("1992.24")

    def test_days_before_the_hire_are_rejected(self) -> None:
        """An episode before the first employed day cannot be paid."""
        request = replace(
            _req(3, _MARCH),
            employment_period=EmploymentPeriod(started_on=date(2026, 3, 16)),
        )
        with pytest.raises(InvalidInputError, match="within the employment"):
            calculate_period(
                request, repo=bundled_repository(), resolver=bundled_policies()
            )


class TestRejectedRuns:
    """Only the run that posts the monthly pay pays sick days."""

    def test_adjustment_run_rejects_an_episode(self) -> None:
        """An adjustment run posts no monthly pay."""
        run = PayrollRun(run_kind=RunKind.ADJUSTMENT, month=3, year=2026)
        with pytest.raises(InvalidInputError, match="posts the monthly pay"):
            calculate_period(
                replace(_req(3, _MARCH), run=run),
                repo=bundled_repository(),
                resolver=bundled_policies(),
            )

    def test_episode_passed_twice_is_rejected(self) -> None:
        """The same episode twice in one run would pay its days twice."""
        with pytest.raises(InvalidInputError, match="already paid through"):
            calculate_period(
                _req(3, _MARCH, _MARCH),
                repo=bundled_repository(),
                resolver=bundled_policies(),
            )

    def test_episode_outside_the_period_is_rejected(self) -> None:
        """An April episode does not touch March."""
        april = sickness_episode("a", date(2026, 4, 1), date(2026, 4, 3))
        with pytest.raises(InvalidInputError, match="does not touch period"):
            calculate_period(
                _req(3, april), repo=bundled_repository(), resolver=bundled_policies()
            )


class TestMissingRulesAndFacts:
    """A missing rule posts nothing; a missing fact is provisional."""

    def test_ccnl_without_sickness_rule_is_incomplete(self) -> None:
        """A CCNL that defines no sickness rule posts nothing."""

        class _NoSickness(BundledKnowledgeRepository):
            def load_ccnl(self, ccnl_id: str) -> CCNL:
                ccnl = load_ccnl(ccnl_id)
                assert ccnl.work_rules is not None
                rules = ccnl.work_rules.model_copy(update={"sickness_rules": None})
                return ccnl.model_copy(update={"work_rules": rules})

        result = calculate_period(
            _req(3, _MARCH), repo=_NoSickness(), resolver=bundled_policies()
        )
        assert _sick(result) == {}
        decision = _decision(result)
        assert decision.reason_code == "sickness_rule_missing"
        assert decision.amount is None

    def test_ccnl_without_daily_quota_is_incomplete(self) -> None:
        """Without the absence rule there is no daily quota."""

        class _NoAbsence(BundledKnowledgeRepository):
            def load_ccnl(self, ccnl_id: str) -> CCNL:
                ccnl = load_ccnl(ccnl_id)
                assert ccnl.work_rules is not None
                rules = ccnl.work_rules.model_copy(update={"absence_rules": None})
                return ccnl.model_copy(update={"work_rules": rules})

        result = calculate_period(
            _req(3, _MARCH), repo=_NoAbsence(), resolver=bundled_policies()
        )
        assert _decision(result).reason_code == "sickness_daily_quota_missing"
        assert _sick(result) == {}

    def test_unknown_category_names_the_fact(self) -> None:
        """C3 does not fix the category: INPS cover is unknown."""
        result = calculate_period(
            _req(3, _MARCH, category=None),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        issue = next(
            i for i in result.issues if i.code == "sickness_inps_cover_unknown"
        )
        assert issue.fact == "category"
        assert _sick(result)["intg"] == Decimal("166.02")

    def test_days_past_the_comporto_have_no_ccnl_pay(self) -> None:
        """Sick from 1 January: only 1 October is within the comporto.

        One continuous illness reaches the comporto prolungato, 274 days up
        to three years of seniority.  January to September are 273 days, so 1
        October (Thursday) is day 274, past the 122 full-pay days and past
        the 180 INPS days: 2211.43 / 26 = 85.06, at 80% 68.05 paid by the
        employer.  From 2 October the comporto is past: the days are
        deducted too, the whole month, 2211.43, and only INPS could pay them
        (art. 2110 c.c.), here nothing, past its 180 days of the year.
        """
        long = sickness_episode("a", date(2026, 1, 1), date(2026, 10, 31))
        result = calculate_period(
            _req(10, long), repo=bundled_repository(), resolver=bundled_policies()
        )
        assert _decision(result).reason_code == "sickness_beyond_comporto"
        assert _sick(result) == {"abs": Decimal("2211.43"), "intg": Decimal("68.05")}
        (issue,) = (i for i in result.issues if i.code == "sickness_beyond_comporto")
        assert issue.status.value == "provisional"


class _ByTheHour(BundledKnowledgeRepository):
    """The medical managers with days of 7.6 hours, or of no stated hours."""

    def __init__(self, daily_hours: Decimal | None) -> None:
        super().__init__()
        self._daily_hours = daily_hours

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        assert ccnl.work_rules is not None
        assert ccnl.work_rules.absence_rules is not None
        absence = ccnl.work_rules.absence_rules.model_copy(
            update={
                "daily_divisor_method": DailyDivisorMethod.BY_HOURLY,
                "daily_hours": self._daily_hours,
            }
        )
        rules = ccnl.work_rules.model_copy(update={"absence_rules": absence})
        return ccnl.model_copy(update={"work_rules": rules})


def _by_the_hour(daily_hours: Decimal | None) -> PeriodResult:
    request = _req(
        3,
        _MARCH,
        slug="dirigenza-sanitaria-medico-veterinaria-aran",
        level="DIRIGENTE",
        category=None,
    )
    return calculate_period(
        request, repo=_ByTheHour(daily_hours), resolver=bundled_policies()
    )


def test_hourly_quota_counts_hours() -> None:
    """Days of 7.6 hours, by_hourly.

    Carenza 9-11 March: 3 * 7.6 = 22.8 hours; 12-13 March: 15.2 hours.
    """
    inputs = _decision(_by_the_hour(Decimal("7.6"))).inputs
    assert inputs["divisor_method"] == "by_hourly"
    assert inputs["inps_cover"] == "false"
    segments = str(inputs["segments"])
    assert "carenza:index=1:units=22.8:" in segments
    assert "indemnified:index=4:units=15.2:" in segments


def test_hourly_quota_without_daily_hours_is_missing() -> None:
    """A by_hourly rule without the hours of a day sets no quota."""
    decision = _decision(_by_the_hour(None))
    assert decision.reason_code == "sickness_daily_quota_missing"


class _OneTwentyFifth(BundledKnowledgeRepository):
    """Concia with a quota of 1/25 in place of its rule."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        assert ccnl.work_rules is not None
        assert ccnl.work_rules.sickness_rules is not None
        sickness = ccnl.work_rules.sickness_rules.model_copy(
            update={"daily_divisor_method": DailyDivisorMethod.BY_25}
        )
        rules = ccnl.work_rules.model_copy(update={"sickness_rules": sickness})
        return ccnl.model_copy(update={"work_rules": rules})


def test_a_quota_of_one_25th_counts_the_mondays_to_saturdays() -> None:
    """A quota of 1/25: carenza 9-11 March, then 12-13 March, each a 25th."""
    request = _req(3, _MARCH, slug="concia-unic", level="D2")
    inputs = _decision(
        calculate_period(request, repo=_OneTwentyFifth(), resolver=bundled_policies())
    ).inputs
    assert inputs["divisor_method"] == "by_25"
    segments = str(inputs["segments"])
    assert "carenza:index=1:units=3:" in segments
    assert "indemnified:index=4:units=2:" in segments


def test_month_hours_quota_counts_the_working_days_of_the_month() -> None:
    """Pelli (``by_month_hours``, letter F): March 2026 has 22 working days.

    Carenza 9-11 March: 3 days; 12-13 March: 2 days, each 1/22 of the pay.
    """
    request = _req(3, _MARCH, slug="pelli-cuoio-industria-assopellettieri", level="4")
    inputs = _decision(
        calculate_period(
            request, repo=bundled_repository(), resolver=bundled_policies()
        )
    ).inputs
    assert inputs["divisor_method"] == "by_month_hours"
    segments = str(inputs["segments"])
    assert "carenza:index=1:units=3:" in segments
    assert "indemnified:index=4:units=2:" in segments


class _InpsRegime(BundledKnowledgeRepository):
    """Commercio with its sickness rule moved to the named INPS regime."""

    def __init__(self, regime: str) -> None:
        self._regime = regime

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        assert ccnl.work_rules is not None
        assert ccnl.work_rules.sickness_rules is not None
        sickness = ccnl.work_rules.sickness_rules.model_copy(
            update={"inps_regime": self._regime}
        )
        rules = ccnl.work_rules.model_copy(update={"sickness_rules": sickness})
        return ccnl.model_copy(update={"work_rules": rules})


def test_a_regime_pays_its_inps_rate_on_every_day() -> None:
    """Pubblici esercizi: INPS pays 80% from day 4."""
    request = _req(
        3,
        _MARCH,
        slug="commercio-confcommercio",
        level="4",
        category=WorkerCategory.IMPIEGATO,
    )
    result = calculate_period(
        request, repo=_InpsRegime("pubblici_esercizi"), resolver=bundled_policies()
    )
    segments = str(_decision(result).inputs["segments"])
    assert "indemnified:index=4:units=2:inps=0.80:" in segments


def test_a_regime_reports_its_own_provenance() -> None:
    """The record of the regime, not of the general bands, reaches the evidence."""

    class _MissingRegime(_InpsRegime):
        def load_sick_pay_rates(self) -> InpsSickPayRates:
            rates = super().load_sick_pay_rates()
            record = RuleProvenance(status=ProvenanceStatus.MISSING)
            regimes = tuple(
                r.model_copy(update={"provenance": record}) for r in rates.regimes
            )
            return rates.model_copy(update={"regimes": regimes})

    request = _req(
        3,
        _MARCH,
        slug="commercio-confcommercio",
        level="4",
        category=WorkerCategory.IMPIEGATO,
    )
    result = calculate_period(
        request, repo=_MissingRegime("pubblici_esercizi"), resolver=bundled_policies()
    )
    assert result.capability_report.rule_sources["sickness"] is ProvenanceStatus.MISSING


def test_an_unknown_regime_is_a_data_error() -> None:
    """A CCNL naming a regime the table lacks is rejected."""
    request = _req(
        3,
        _MARCH,
        slug="commercio-confcommercio",
        level="4",
        category=WorkerCategory.IMPIEGATO,
    )
    with pytest.raises(DataIntegrityError, match="marittimi_imbarcati"):
        calculate_period(
            request,
            repo=_InpsRegime("marittimi_imbarcati"),
            resolver=bundled_policies(),
        )


class _CarenzaPastFiveDays(BundledKnowledgeRepository):
    """Commercio paying the carenza only when the sickness lasts over 5 days."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        assert ccnl.work_rules is not None
        assert ccnl.work_rules.sickness_rules is not None
        sickness = ccnl.work_rules.sickness_rules.model_copy(
            update={"carenza_min_days": 5}
        )
        rules = ccnl.work_rules.model_copy(update={"sickness_rules": sickness})
        return ccnl.model_copy(update={"work_rules": rules})


@pytest.mark.parametrize(
    ("ended_on", "paid"),
    [
        pytest.param(date(2026, 3, 13), False, id="five-days"),
        pytest.param(date(2026, 3, 14), True, id="six-days"),
    ],
)
def test_carenza_paid_only_past_the_minimum_length(ended_on: date, paid: bool) -> None:
    """Pubblici esercizi Art. 190: the carenza only if the sickness tops 5 days."""
    episode = sickness_episode("short", date(2026, 3, 9), ended_on)
    request = _req(
        3,
        episode,
        slug="commercio-confcommercio",
        level="4",
        category=WorkerCategory.IMPIEGATO,
    )
    inputs = _decision(
        calculate_period(
            request, repo=_CarenzaPastFiveDays(), resolver=bundled_policies()
        )
    ).inputs
    assert (inputs["carenza_pay"] != Decimal("0.00")) is paid
    assert "carenza:index=1:units=3:" in str(inputs["segments"])


def _after_january_and_february() -> PeriodState:
    january = sickness_episode("j", date(2026, 1, 12), date(2026, 1, 14))
    february = sickness_episode("f", date(2026, 2, 2), date(2026, 2, 4))
    return replace(
        PeriodState.zero(),
        accrual=replace(
            PeriodState.zero().accrual, sickness_episodes=(january, february)
        ),
    )


@pytest.mark.parametrize(
    ("slug", "level", "limited"),
    [
        ("energia-petrolio-confindustria", "5-0", False),
        ("commercio-confcommercio", "4", False),
        ("farmacie-private-h121", "2", False),
        ("edilizia-ance", "1", False),
        ("marittimi-industria-armatoriale", "IV", False),
    ],
)
def test_bundled_cumulation_does_not_need_a_fallback_notice(
    slug: str, level: str, limited: bool
) -> None:
    """A March relapse chain after an unrelated January episode.

    Commercio (Art. 186) and Farmacie private (Art. 43) count it over the
    calendar year, Edilizia ANCE (Art. 26: 9 months in 20) and Marittimi
    (Art. 26: 330 days in three years) over windows of months, with tiers
    of the episode.
    """
    relapse = sickness_episode("m", date(2026, 3, 2), date(2026, 3, 3), "f")
    request = _req(
        3, relapse, opening=_after_january_and_february(), slug=slug, level=level
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    found = "sickness_earlier_episodes_not_counted" in {i.code for i in result.issues}
    assert found is limited


@pytest.mark.parametrize(
    ("windows", "relapse", "limited"),
    [((), None, True), ((), "j", False), (("window",), None, False)],
    ids=["per-episode", "relapse", "windows"],
)
def test_a_per_episode_fallback_explains_which_episodes_are_not_counted(
    windows: tuple[str, ...], relapse: str | None, limited: bool
) -> None:
    """An earlier episode outside the relapse chain raises only a notice.

    No bundled CCNL counts its comporto on the episode alone any more: the
    rule is checked on terms built for it.
    """
    january = SicknessEpisode("j", date(2026, 1, 5), date(2026, 1, 9))
    march = SicknessEpisode("m", date(2026, 3, 2), date(2026, 3, 3), relapse_of=relapse)
    ccnl = SimpleNamespace(
        comporto_calendar_year=False,
        comporto_windows=windows,
        comporto_by_equity=False,
        comporto_per_illness=False,
    )
    terms = SimpleNamespace(
        rules=SimpleNamespace(ccnl=ccnl),
        history=SicknessHistory((january, march)),
    )
    found = episode_window_notices(march, None, terms)  # type: ignore[arg-type]
    assert bool(found) is limited
    assert all(not issue.blocks for issue in found)


@pytest.mark.parametrize(
    ("slug", "level", "category"),
    [
        ("metalmeccanico-federmeccanica", "C3", WorkerCategory.OPERAIO),
        ("alimentari-federalimentare", "6", WorkerCategory.OPERAIO),
        ("poste-italiane-k700", "C", WorkerCategory.OPERAIO),
        ("orafi-argentieri-industria-federorafi", "3", WorkerCategory.OPERAIO),
        ("trasporto-aereo-assaeroporti", "5", WorkerCategory.OPERAIO),
        ("esercizi-cinematografici-anec", "2", WorkerCategory.IMPIEGATO),
        ("autoferrotranvieri-internavigatori", "140", WorkerCategory.OPERAIO),
        ("trasporto-ferroviario-agens", "D2", WorkerCategory.IMPIEGATO),
        ("bcc-credito-cooperativo", "3AP1", WorkerCategory.IMPIEGATO),
    ],
)
def test_a_ccnl_counting_every_episode_has_no_window_limitation(
    slug: str, level: str, category: WorkerCategory
) -> None:
    """Federmeccanica and the CCNLs with a window count the earlier episodes.

    Federmeccanica: 18 and 25 days of work separate the three episodes,
    fewer than 61, so the chain holds 3 + 3 + 2 days on 3 March.
    Federalimentare (Art. 47): every sick day of the 17 months before;
    Poste (Art. 41): of the 48 months before; Orafi (Art. 35): of the
    three years before; Esercizi cinematografici (Art. 64): of the 36
    months before; Autoferrotranvieri (A.N. 19.9.2005 art. 1): of the 42
    months; Mobilità/Area AF (Art. 31): of the 36; BCC (Art. 55): of the
    18 months before.
    """
    relapse = sickness_episode("m", date(2026, 3, 2), date(2026, 3, 3), "f")
    result = calculate_period(
        _req(
            3,
            relapse,
            opening=_after_january_and_february(),
            slug=slug,
            level=level,
            category=category,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert "sickness_cumulation_window" not in {lim.id for lim in result.limitations}
    assert _decision(result).inputs["chain_days"] == Decimal(3 + 3 + 2)


def test_sick_pay_override_is_not_payable() -> None:
    """An amount the caller computed overrides the engine and blocks."""
    override = SickLeaveEvent(date(2026, 3, 9), Decimal("100.00"))
    result = calculate_period(
        _req(3, override), repo=bundled_repository(), resolver=bundled_policies()
    )
    assert (BlockerCode.CALLER_SUPPLIED_RULE, "sickness") in {
        (b.code, b.feature) for b in result.blockers
    }
    assert not result.is_payable


def test_indemnity_bands_report_their_provenance() -> None:
    """The INPS bands record reaches the evidence of the sickness capability."""

    class _MissingBands(BundledKnowledgeRepository):
        def load_sick_pay_rates(self) -> InpsSickPayRates:
            rates = super().load_sick_pay_rates()
            record = RuleProvenance(status=ProvenanceStatus.MISSING)
            return rates.model_copy(update={"bands_provenance": record})

    bundled = calculate_period(
        _req(3, _MARCH), repo=bundled_repository(), resolver=bundled_policies()
    )
    result = calculate_period(
        _req(3, _MARCH), repo=_MissingBands(), resolver=bundled_policies()
    )
    sources = result.capability_report.rule_sources
    assert (
        bundled.capability_report.rule_sources["sickness"] is ProvenanceStatus.DERIVED
    )
    assert sources["sickness"] is ProvenanceStatus.MISSING


class TestCommercioNetBasis:
    """Commercio level 4 impiegato, sick from Monday 2 to Friday 13 March 2026.

    Art. 187: carenza 2-4 March at 100%, then 75% of the net daily pay.
    The indemnified days are worth 548.21 (753.79 of sick pay less the
    205.58 of carenza); INPS pays 50%, 274.11, free of contributions.  At an
    employer of 50 the worker pays 9.75667% to INPS, so the INPS share is
    worth 274.11 / 0.9024333 = 303.75 of gross pay, and the company tops it
    up to 75% of 548.21 = 411.16: 411.16 - 303.75 = 107.41.
    """

    _EPISODE = sickness_episode("c", date(2026, 3, 2), date(2026, 3, 13))

    def _run(self, **kwargs: object) -> PeriodResult:
        request = _req(
            3,
            self._EPISODE,
            slug="commercio-confcommercio",
            level="4",
            category=WorkerCategory.IMPIEGATO,
        )
        return calculate_period(
            replace(request, **kwargs),  # type: ignore[arg-type]
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

    def test_integration_tops_up_the_grossed_up_indemnity(self) -> None:
        """Carenza 205.58, INPS 274.11, company integration 107.41."""
        assert _sick(self._run()) == {
            "abs": Decimal("753.79"),
            "crnz": Decimal("205.58"),
            "inps": Decimal("274.11"),
            "intg": Decimal("107.41"),
        }

    def test_apprentice_takes_art_54_not_the_integration(self) -> None:
        """Art. 187 excludes apprentices; Art. 54 pays them the carenza.

        "Le indennità a carico del datore di lavoro non sono dovute [...] né
        agli apprendisti": no integration, the 60% carenza of Art. 54 only.
        """
        result = self._run(
            contract_type=Apprentice(months_elapsed=6, track="livelli_2_5")
        )
        assert set(_sick(result)) == {"abs", "crnz", "inps"}


def test_a_carenza_left_on_a_sunday_does_not_stop_the_month() -> None:
    """Fri 30 Jan to Fri 6 Feb 2026: February keeps only Sunday 1 of the carenza.

    That day has no payable unit by 26; the five days of 2-6 February are
    still paid: 2158.26 * 5 / 26 = 415.05 deducted, INPS 50% 207.53 and the
    employer 415.05 - 207.53 / 0.9051 = 185.76.
    """
    episode = sickness_episode("2026-01-30", date(2026, 1, 30), date(2026, 2, 6))

    assert _sick(
        calculate_period(
            _req(2, episode), repo=bundled_repository(), resolver=bundled_policies()
        )
    ) == {
        "abs": Decimal("415.05"),
        "inps": Decimal("207.53"),
        "intg": Decimal("185.76"),
    }


def test_a_worker_paid_by_the_hour_has_no_sick_hours_deducted() -> None:
    """An operaio edile is paid the hours worked: the sick ones are not deducted."""
    result = calculate_period(
        _req(3, _MARCH, slug="edilizia-ance", level="1"),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    sick = _sick(result)

    assert "abs" not in sick
    assert sick["inps"] > Decimal(0)


def _turismo_carenza(ended_on: date) -> Decimal:
    episode = sickness_episode("short", date(2026, 3, 9), ended_on)
    request = _req(
        3,
        episode,
        slug="turismo-federalberghi",
        level="4",
        category=WorkerCategory.IMPIEGATO,
    )
    inputs = _decision(
        calculate_period(
            request, repo=bundled_repository(), resolver=bundled_policies()
        )
    ).inputs
    return Decimal(str(inputs["carenza_pay"]))


def test_first_carenza_day_paid_only_past_three_days() -> None:
    """Turismo art. 228 c.5: the first waiting day is the worker's up to 3 days."""
    three_days = _turismo_carenza(date(2026, 3, 11))
    four_days = _turismo_carenza(date(2026, 3, 12))
    assert four_days > 0
    assert three_days == (four_days * 2 / 3).quantize(Decimal("0.01"))


class TestCommercioApprentice:
    """Commercio apprentice of level 4 (track livelli_2_5, month 6), March 2026.

    Art. 54: 60% of the gross pay on the three days of carenza of the first
    six events of the year and on each day of a hospital stay, from the end
    of the probation; no other employer treatment.  The run pays 1539.69 a
    month: the episode of Monday 2 to Friday 13 March has 11 payable days by
    26, 651.41.  Carenza 2-4 March: 3 days, 177.66 * 60% = 106.60.  INPS
    pays 50% of the 8 days left, 473.75 * 50% = 236.88.
    """

    _EPISODE = sickness_episode("c", date(2026, 3, 2), date(2026, 3, 13))
    _HIRED = EmploymentPeriod(
        started_on=date(2025, 9, 1), probation_until=date(2025, 10, 15)
    )

    def _run(self, episode: object, period: EmploymentPeriod | None) -> PeriodResult:
        request = _req(
            3,
            episode,
            slug="commercio-confcommercio",
            level="4",
            category=WorkerCategory.IMPIEGATO,
        )
        return calculate_period(
            replace(
                request,
                contract_type=Apprentice(months_elapsed=6, track="livelli_2_5"),
                employment_period=period,
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

    @staticmethod
    def _codes(result: PeriodResult) -> set[str]:
        return {issue.code for issue in result.issues if issue.fact is not None}

    def test_the_carenza_is_paid_at_sixty_percent(self) -> None:
        """No stay: carenza 106.60 and the INPS share, no integration."""
        episode = replace(self._EPISODE, hospital_stays=())
        result = self._run(episode, self._HIRED)
        assert _sick(result) == {
            "abs": Decimal("651.41"),
            "crnz": Decimal("106.60"),
            "inps": Decimal("236.88"),
        }
        assert not self._codes(result) & {
            "sickness_hospital_stays_unknown",
            "sickness_probation_unknown",
        }

    def test_a_hospital_stay_adds_sixty_percent_to_the_inps_share(self) -> None:
        """Stay 3-10 March: 5 payable INPS days (5-7, 9-10), 296.09 * 60%.

        296.09 = 651.41 - 177.66 - the 3 payable days of 11-13 March
        (177.66): integration 177.66.  The carenza days of the stay keep 60%.
        """
        stay = ((date(2026, 3, 3), date(2026, 3, 10)),)
        result = self._run(replace(self._EPISODE, hospital_stays=stay), self._HIRED)
        assert _sick(result) == {
            "abs": Decimal("651.41"),
            "crnz": Decimal("106.60"),
            "inps": Decimal("236.88"),
            "intg": Decimal("177.66"),
        }

    def test_the_days_of_the_probation_have_the_inps_share_alone(self) -> None:
        """Probation to 5 March: the carenza of 2-4 March is not paid."""
        period = EmploymentPeriod(
            started_on=date(2026, 2, 1), probation_until=date(2026, 3, 5)
        )
        episode = replace(
            self._EPISODE, hospital_stays=((date(2026, 3, 2), date(2026, 3, 5)),)
        )
        assert _sick(self._run(episode, period)) == {
            "abs": Decimal("651.41"),
            "inps": Decimal("236.88"),
        }

    def test_unstated_stays_and_probation_are_missing_facts(self) -> None:
        """Paid meanwhile without a stay and as past the probation."""
        result = self._run(self._EPISODE, None)
        assert _sick(result)["crnz"] == Decimal("106.60")
        assert "intg" not in _sick(result)
        assert {
            "sickness_hospital_stays_unknown",
            "sickness_probation_unknown",
        } <= self._codes(result)


def test_the_abi_comporto_of_each_illness_has_no_window_limitation() -> None:
    """ABI Art. 66 c. 1 keeps the job for each illness and its relapses.

    The 48-month summed counting is the alternative of c. 2: without it an
    unrelated January episode is no window limitation.
    """
    relapse = sickness_episode("m", date(2026, 3, 2), date(2026, 3, 3), "f")
    result = calculate_period(
        _req(
            3,
            relapse,
            opening=_after_january_and_february(),
            slug="bancari-abi",
            level="3A1",
            category=WorkerCategory.IMPIEGATO,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert "sickness_cumulation_window" not in {lim.id for lim in result.limitations}


def test_the_agricultural_comporto_left_to_equity_counts_one_episode() -> None:
    """Operai agricoli arts. 61-62: 180 days, no window, none in the law.

    Art. 2110 c. 2 c.c. leaves the period to equity; the maintainer decision
    of 2026-12-05 counts it over the episode and its relapses, so the path
    records neither the equity residual nor the window limitation.
    """
    relapse = sickness_episode("m", date(2026, 3, 2), date(2026, 3, 3), "f")
    result = calculate_period(
        _req(
            3,
            relapse,
            opening=_after_january_and_february(),
            slug="operai-agricoli-florovivaisti",
            level="Area2",
            category=WorkerCategory.OPERAIO,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    found = {lim.id for lim in result.limitations}
    assert "sickness_cumulation_equity" not in found
    assert "sickness_cumulation_window" not in found


def test_a_holiday_that_goes_by_the_category_asks_for_it() -> None:
    """Terme art. 30: the patron saint of an operaio tops up a waiting day."""
    spells = (("a", 2, 3), ("b", 9, 10), ("c", 23, 27))
    episodes = tuple(
        SicknessEpisode(
            name,
            date(2026, 3, first),
            date(2026, 3, last),
            short_absence_exempt=False,
        )
        for name, first, last in spells
    )
    result = commercio_run(
        *episodes,
        ccnl_id="aziende-termali-federterme",
        level_code="5",
        employer=EmployerProfile(headcount=Headcount(20), patron_saint_day="03-24"),
        full_time_week_days=5,
    )

    assert "absence_holiday_category_unknown" in {i.code for i in result.issues}
