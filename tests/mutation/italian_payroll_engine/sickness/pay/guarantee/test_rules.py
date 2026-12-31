"""The sick pay within the net pay of a cassa integrazione, case by case.

A month of 2,600.00 in 26 days of 100.00; the worker pays 10%.  INPS gives
500.00 for ten days at half, the employer 600.00 and 300.00 of waiting days.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.owed.models import OwedSickPay
from italian_payroll_engine.sickness.pay.guarantee.rules import within_wage_guarantee
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules

_D = Decimal
_CLAUSE = OwedSickPay(wage_guarantee=True)
_CHAIN = MonthlyPayChain(base=_D(2600), seniority=_D(0), allowances=())


def _terms(owed: OwedSickPay | None = _CLAUSE) -> SicknessTerms:
    rules = cast("SickPayRules", SimpleNamespace(ccnl=SimpleNamespace(owed=owed)))
    return SicknessTerms(
        rules=rules,
        quota=DailyQuota(DailyDivisorMethod.BY_26, _D(26)),
        chain=_CHAIN,
        employee_rate=_D("0.10"),
    )


def _segment(first: int, last: int, *, direct: bool) -> SickDaySegment:
    return SickDaySegment(
        first=date(2026, 9, first),
        last=date(2026, 9, last),
        first_index=first,
        kind=SickDayKind.INDEMNIFIED,
        inps_rate=_D("0.5"),
        worker_rate=_D(1),
        inps_direct=direct,
    )


def _pay(*, direct: bool = False) -> EpisodePay:
    """Return ten days at half advanced, and five more INPS pays itself.

    Returns:
        The pay of the episode, the five days of 250.00 only when ``direct``.
    """
    own = (_segment(15, 19, direct=True),) if direct else ()
    return EpisodePay(
        segments=(_segment(4, 14, direct=False), *own),
        units=(_D(10), *(_D(5) for _ in own)),
        inps=_D(500),
        integration=_D(600),
        carenza=_D(300),
    )


def _ill(net: str | None) -> SicknessEpisode:
    return SicknessEpisode(
        "ill",
        date(2026, 9, 1),
        date(2026, 9, 14),
        wage_guarantee_net=None if net is None else _D(net),
    )


@pytest.mark.parametrize(
    ("net", "direct", "integration", "waiting"),
    [
        pytest.param("1040", False, "300", "300", id="part-of-the-top-up"),
        pytest.param("1040", True, "22.22", "300", id="inps-pays-a-part-itself"),
        pytest.param("680", False, "0", "200", id="part-of-the-waiting-days"),
        pytest.param("500", False, "0", "0", id="inps-gives-as-much"),
        pytest.param("100", False, "0", "0", id="inps-gives-more"),
        pytest.param("1310", False, "600", "300", id="as-much-as-the-ccnl"),
        pytest.param("2000", False, "600", "300", id="more-than-the-ccnl"),
    ],
)
def test_the_top_up_stops_at_the_net_pay(
    net: str, direct: bool, integration: str, waiting: str
) -> None:
    """What is missing to the net over 0.90: (1,040 - 500) / 0.90 = 600.00.

    With 250.00 more from INPS 290 / 0.90 = 322.22; (680 - 500) / 0.90 = 200;
    (1,310 - 500) / 0.90 = 900.00, the whole pay of the employer.
    """
    found = within_wage_guarantee(_pay(direct=direct), _ill(net), _terms())

    assert found is not None
    assert (found.integration, found.carenza) == (_D(integration), _D(waiting))
    assert found.inps == _D(500)


def _half(*later: SickDaySegment) -> EpisodePay:
    """Return ten days at half pay, which the INPS half already covers.

    Returns:
        The pay with nothing from the employer, and five days of each of
        ``later``.
    """
    ten = replace(_segment(4, 14, direct=False), worker_rate=_D("0.5"))
    return EpisodePay(
        segments=(ten, *later),
        units=(_D(10), *(_D(5) for _ in later)),
        inps=_D(500),
    )


@pytest.mark.parametrize(
    ("net", "due"),
    [
        pytest.param("680", "200", id="the-net-of-the-colleagues"),
        pytest.param("950", "444.44", id="the-ordinary-pay-at-most"),
        pytest.param("400", "0", id="inps-gives-more"),
    ],
)
def test_the_months_at_half_pay_reach_the_net_too(net: str, due: str) -> None:
    """(680 - 500) / 0.90 = 200.00; at most 1,000.00 - 500 / 0.90 = 444.44."""
    found = within_wage_guarantee(_half(), _ill(net), _terms())

    assert found is not None
    assert (found.integration, found.carenza) == (_D(due), _D(0))


@pytest.mark.parametrize(
    "later",
    [
        pytest.param(
            replace(
                _segment(15, 19, direct=False),
                kind=SickDayKind.BEYOND_COMPORTO,
                worker_rate=_D("0.5"),
            ),
            id="past-the-comporto",
        ),
        pytest.param(
            replace(_segment(15, 19, direct=False), ccnl_rate=_D(0)),
            id="past-the-months-of-sick-pay",
        ),
        pytest.param(
            replace(_segment(15, 19, direct=False), worker_rate=_D(0), inps_rate=_D(0)),
            id="not-paid",
        ),
    ],
)
def test_the_days_out_of_the_limits_count_nothing(later: SickDaySegment) -> None:
    """Neither their pay nor their indemnity: 200.00 and 444.44 again."""
    for net, due in (("680", "200"), ("950", "444.44")):
        found = within_wage_guarantee(_half(later), _ill(net), _terms())
        assert found is not None
        assert found.integration == _D(due)


def test_a_rate_of_the_ccnl_below_the_inps_one_is_a_day_paid() -> None:
    """Five more days at 30% bring 250.00 of INPS: (950 - 750) / 0.90."""
    later = replace(_segment(15, 19, direct=False), ccnl_rate=_D("0.3"))

    found = within_wage_guarantee(_half(later), _ill("950"), _terms())

    assert found is not None
    assert found.integration == _D("222.22")


def test_the_waiting_days_at_half_pay_are_raised_too() -> None:
    """Three waiting days, 150.00 of 300.00: the net of 270 is all the pay."""
    segment = replace(
        _segment(1, 3, direct=False),
        kind=SickDayKind.CARENZA,
        inps_rate=_D(0),
        worker_rate=_D("0.5"),
    )
    pay = EpisodePay(segments=(segment,), units=(_D(3),), carenza=_D(150))

    found = within_wage_guarantee(pay, _ill("270"), _terms())

    assert found is not None
    assert (found.integration, found.carenza) == (_D(150), _D(150))


def test_a_missed_check_is_not_made_up() -> None:
    """The loss of art. 54 stands: nothing over what the check leaves."""
    missed = replace(_ill("680"), missed_check_on=date(2026, 9, 8))

    found = within_wage_guarantee(_half(), missed, _terms())

    assert found is not None
    assert (found.integration, found.carenza) == (_D(0), _D(0))


def test_without_a_cassa_integrazione_nothing_changes() -> None:
    """No net pay stated, or no sick pay at all."""
    pay = _pay()

    assert within_wage_guarantee(pay, _ill(None), _terms(None)) is pay
    assert within_wage_guarantee(None, _ill("1040"), _terms()) is None
    assert within_wage_guarantee(pay, _ill("1040"), SicknessTerms()) is pay
    whole = _terms()
    for lacking in (replace(whole, quota=None), replace(whole, chain=None)):
        assert within_wage_guarantee(pay, _ill("1040"), lacking) is pay


@pytest.mark.parametrize("owed", [None, OwedSickPay()], ids=["no-rule", "silent"])
def test_a_ccnl_without_the_clause_refuses_it(owed: OwedSickPay | None) -> None:
    """Its sick pay in a cassa integrazione is not known."""
    with pytest.raises(MissingRuleError) as raised:
        within_wage_guarantee(_pay(), _ill("1040"), _terms(owed))

    assert str(raised.value) == (
        "no sickness value on 2026-09-01: the CCNL states no sick pay of its own "
        "for a cassa integrazione"
    )
    assert raised.value.feature == "sickness"
    assert raised.value.as_of == date(2026, 9, 1)


_SHARE = OwedSickPay(wage_guarantee_share=_D("0.8"))
_CIG = SicknessEpisode(
    "ill", date(2026, 9, 1), date(2026, 9, 14), in_wage_guarantee=True
)


@pytest.mark.parametrize(
    ("inps_rate", "rate", "integration", "expected"),
    [
        # 1,000.00 of pay, 500.00 of INPS: 800.00 less it.
        pytest.param("0.5", "1", "500", "300", id="half-of-inps"),
        # Nothing of INPS: 800.00.
        pytest.param("0", "1", "1000", "800", id="no-inps"),
        # INPS gives 900.00 of the 800.00.
        pytest.param("0.9", "1", "100", "0", id="inps-gives-more"),
        # 80% of a half, 400.00, all of it above the INPS of 300.00.
        pytest.param("0.3", "0.5", "200", "100", id="half-pay"),
    ],
)
def test_the_share_of_the_sick_pay(
    inps_rate: str, rate: str, integration: str, expected: str
) -> None:
    """Ten days of 100.00, and 300.00 of waiting days at 240.00."""
    segment = replace(
        _segment(4, 14, direct=False),
        inps_rate=_D(inps_rate),
        worker_rate=_D(rate),
    )
    waiting = replace(_segment(1, 3, direct=False), kind=SickDayKind.CARENZA)
    pay = EpisodePay(
        segments=(waiting, segment),
        units=(_D(3), _D(10)),
        inps=_D(1000) * _D(inps_rate),
        integration=_D(integration),
        carenza=_D(300),
    )
    found = within_wage_guarantee(pay, _CIG, _terms(_SHARE))

    assert found is not None
    assert (found.integration, found.carenza) == (_D(expected), _D(240))


@pytest.mark.parametrize(
    "missing", ["no-rules", "no-clause", "net-pay", "quota", "chain"]
)
def test_a_ccnl_without_the_share_refuses_the_cassa(missing: str) -> None:
    """The share needs both its own clause and the quota inputs."""
    full = _terms(_SHARE)
    terms = {
        "no-rules": replace(full, rules=None),
        "no-clause": _terms(None),
        "net-pay": _terms(),
        "quota": replace(full, quota=None),
        "chain": replace(full, chain=None),
    }[missing]
    with pytest.raises(MissingRuleError) as raised:
        within_wage_guarantee(_pay(), _CIG, terms)
    assert (raised.value.as_of, raised.value.feature) == (date(2026, 9, 1), "sickness")


@pytest.mark.parametrize("by_share", [True, False])
def test_calendar_indemnity_is_used_for_each_guaranteed_day(by_share: bool) -> None:
    """The insurer pays 2 x 140 x 50% = 140, not half the 200 quota."""
    first = replace(_segment(4, 4, direct=False), ccnl_rate=_D(".75"))
    last = _segment(5, 5, direct=False)
    pay = EpisodePay(
        segments=(first, last),
        units=(_D(1), _D(1)),
        inps=_D(140),
        integration=_D(35),
        inps_base=_D(140),
    )
    # Share: first day cuts only 75 - 70 = 5; second cuts 20. Net: 27 / .90.
    episode, terms = (_CIG, _terms(_SHARE)) if by_share else (_ill("167"), _terms())
    found = within_wage_guarantee(pay, episode, terms)
    assert found is not None
    assert (found.inps, found.integration) == (_D(140), _D(10 if by_share else 30))
