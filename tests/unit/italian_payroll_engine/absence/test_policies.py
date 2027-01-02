"""Deduction of an unpaid absence at the quota of the CCNL absence rule."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest

from italian_payroll_engine.absence import policies
from italian_payroll_engine.absence.decision.rules import absence_decision
from italian_payroll_engine.absence.models import AbsenceRules, DailyDivisorMethod
from italian_payroll_engine.absence.paid.models import AbsenceReason
from italian_payroll_engine.absence.policies import resolve_absence
from italian_payroll_engine.absence.tfr.rules import tfr_beside_deduction
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.models import (
    HourlyBaseMethod,
    IndividualElementsRule,
    IndividualInBase,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.allowance.models import Allowance

_COMMERCIO = load_ccnl("commercio-confcommercio")
_DAY = date(2026, 3, 16)
_CHAIN = MonthlyPayChain(base=Decimal("1680.00"), seniority=Decimal(0), allowances=())


def _with_method(method: DailyDivisorMethod) -> CCNL:
    rules = _COMMERCIO.work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    absence = rules.absence_rules.model_copy(update={"daily_divisor_method": method})
    work = rules.model_copy(update={"absence_rules": absence})
    return _COMMERCIO.model_copy(update={"work_rules": work})


def _terms(ccnl: CCNL = _COMMERCIO, **changes: object) -> HourlyTerms:
    values: dict[str, object] = {"ccnl": ccnl, "chain": _CHAIN}
    values.update(changes)
    return HourlyTerms(**values)  # type: ignore[arg-type]


def _absence(working_days: int | None = None) -> AbsenceEvent:
    last = _DAY + timedelta(days=(working_days or 1) - 1)
    return AbsenceEvent(_DAY, Decimal(4), end_date=last, working_days=working_days)


def test_an_hourly_rule_deducts_the_hours() -> None:
    """by_hourly: 4 h x 1680 / 168."""
    quota = resolve_absence(
        _absence(), _terms(_with_method(DailyDivisorMethod.BY_HOURLY))
    )

    assert quota.amount == Decimal("40.00")
    assert quota.divisor == Decimal(168)


@pytest.mark.parametrize("part_time", [False, True])
def test_a_daily_rule_deducts_hours_at_the_hourly_quota(part_time: bool) -> None:
    """by_26 without working_days: 4 h x 1680 / 168."""
    ccnl = _with_method(DailyDivisorMethod.BY_26)

    terms = _terms(ccnl, part_time=part_time, month_chain=_CHAIN)
    quota = resolve_absence(_absence(), terms)

    assert (quota.amount, quota.divisor, quota.units) == (
        Decimal("40.00"),
        Decimal(168),
        Decimal(4),
    )
    assert quota.method is DailyDivisorMethod.BY_26


def test_the_hourly_quota_leaves_stated_days_at_the_daily_quota() -> None:
    """Stated working days keep the 26th: 1 day x 1680 / 26."""
    ccnl = _with_method(DailyDivisorMethod.BY_26)

    quota = resolve_absence(_absence(working_days=1), _terms(ccnl))

    assert (quota.amount, quota.divisor) == (Decimal("64.62"), Decimal(26))


_HALF = MonthlyPayChain(base=Decimal("840.00"), seniority=Decimal(0), allowances=())


def test_a_part_time_day_is_a_26th_of_the_pay_at_its_hours() -> None:
    """Half the hours: 840 / 26 = 32.31, not 1,680 / 26 = 64.62."""
    quota = resolve_absence(_absence(1), _terms(part_time=True, month_chain=_HALF))

    assert (quota.amount, quota.divisor) == (Decimal("32.31"), Decimal(26))


def test_the_day_of_a_vertical_part_time_is_not_a_26th() -> None:
    """Fewer days than the 26 of the month: the caller states the rate."""
    terms = _terms(part_time=True, vertical=True, month_chain=_HALF)
    with pytest.raises(
        MissingRuleError, match="the day of a vertical part time is"
    ) as rejected:
        resolve_absence(_absence(1), terms)
    assert (rejected.value.as_of, rejected.value.feature) == (_DAY, "absence")
    remediation = rejected.value.remediation or ""
    assert "AbsenceEvent.hourly_rate" in remediation
    assert "no_pay_due=True" in remediation


def test_a_full_timer_on_a_pattern_keeps_the_26th() -> None:
    """The pattern matters to a part-timer alone: 1,680 / 26."""
    quota = resolve_absence(_absence(1), _terms(vertical=True, month_chain=_HALF))

    assert quota.amount == Decimal("64.62")


@pytest.mark.parametrize(
    ("working_days", "expected"), [(None, "38.18"), (1, "38.18"), (2, "76.36")]
)
def test_the_month_hours_of_a_part_timer(
    working_days: int | None, expected: str
) -> None:
    """March 2026 has 22 Mondays to Fridays, 176 hours at full time.

    An absence of 4 hours: 1,680 x 4 / 176 = 38.18, at the full-time pay.  The
    day of 4 hours of a part-timer at half time: 840 / 22 = 38.18, the same; two
    days 76.36.
    """
    terms = _terms(
        _with_method(DailyDivisorMethod.BY_MONTH_HOURS),
        part_time=True,
        month_chain=_HALF,
        full_time_weekly_hours=Decimal(40),
    )

    assert resolve_absence(_absence(working_days), terms).amount == Decimal(expected)


def test_a_25th_deducts_each_stated_working_day() -> None:
    """by_25: one working day of 1680 / 25."""
    quota = resolve_absence(_absence(1), _terms(_with_method(DailyDivisorMethod.BY_25)))

    assert quota.amount == Decimal("67.20")
    assert quota.divisor == Decimal(25)


def test_a_day_of_the_month_hours_is_a_weekday_of_the_month() -> None:
    """by_month_hours: one day of 1680 over the 22 weekdays of March 2026."""
    terms = _terms(_with_method(DailyDivisorMethod.BY_MONTH_HOURS))

    quota = resolve_absence(_absence(1), terms)

    assert (quota.amount, quota.divisor) == (Decimal("76.36"), Decimal(22))
    assert quota.method is DailyDivisorMethod.BY_MONTH_HOURS


def test_a_ccnl_without_work_rules_has_no_verified_rule() -> None:
    """No absence rule: status none."""
    bare = _COMMERCIO.model_copy(update={"work_rules": None})

    with pytest.raises(MissingRuleError, match="status none") as rejected:
        resolve_absence(_absence(1), _terms(bare))
    assert (rejected.value.as_of, rejected.value.feature) == (_DAY, "absence")


_BOARD = next(
    a
    for a in load_ccnl("lavoro-domestico-convivente").levels[0].fixed_allowances
    if a.code == "vitto_alloggio"
)
_HOUSE = _BOARD.model_copy(update={"code": "casa", "in_global_pay": False})


def _housed(ccnl: CCNL, *allowances: Allowance) -> HourlyTerms:
    """Return terms with 1040 a month and 260 for each of ``allowances``.

    Returns:
        The terms, the pay of the run at half the board and lodging.
    """
    values = tuple((a, Decimal(260)) for a in allowances)
    chain = replace(_CHAIN, base=Decimal(1040), allowances=values)
    half = tuple((a, v / 2) for a, v in values)
    return _terms(ccnl, chain=chain, pay_chain=replace(chain, allowances=half))


def test_a_benefit_in_kind_is_not_taken_off_the_cash() -> None:
    """by_26, two days: 1040 x 2 / 26 = 80 of cash, not 1300 x 2 / 26 = 100."""
    terms = _housed(_with_method(DailyDivisorMethod.BY_26), _BOARD)
    quota = resolve_absence(_absence(2), terms)

    assert quota.amount == Decimal("80.00")
    assert quota.base.monthly == Decimal(1040)
    assert quota.base.rate == Decimal(1040) / quota.base.divisor
    assert dict(quota.base.components) == {"base_salary": 1040, "seniority": 0}


@pytest.mark.parametrize(
    ("method", "days", "allowances", "value"),
    [
        (DailyDivisorMethod.BY_26, 2, (_BOARD,), "10.00"),
        (DailyDivisorMethod.BY_26, 3, (_BOARD, _HOUSE), "15.00"),
        (DailyDivisorMethod.BY_30, 1, (_BOARD,), "4.33"),
        (DailyDivisorMethod.BY_26, 2, (_HOUSE,), "0"),
        (DailyDivisorMethod.BY_26, None, (_BOARD,), "0"),
        (DailyDivisorMethod.BY_HOURLY, 2, (_BOARD,), "0"),
    ],
)
def test_the_value_in_kind_of_the_days_leaves(
    method: DailyDivisorMethod,
    days: int | None,
    allowances: tuple[Allowance, ...],
    value: str,
) -> None:
    """The run's 130 of board: 130 x 2 / 26 = 10, 130 / 30 = 4.33.

    A benefit outside the global pay, an absence of hours and a CCNL that
    divides the month by hours take nothing off.
    """
    terms = _housed(_with_method(method), *allowances)

    absence = _absence(days)
    assert tfr_beside_deduction(absence, absence, terms) == Decimal(value)


def test_no_rule_takes_no_value_in_kind_off() -> None:
    """Terms without a CCNL state no daily quota."""
    absence = _absence(2)
    assert tfr_beside_deduction(absence, absence, HourlyTerms()) == Decimal(0)


_ALLOWANCES = {a.code: a for level in _COMMERCIO.levels for a in level.fixed_allowances}


def _with_base(excluded: tuple[str, ...] | None, method: HourlyBaseMethod) -> CCNL:
    """Return Commercio with premiums on ``method`` and an absence base of its own.

    Returns:
        The CCNL, whose premiums leave the IND_CASSA out.
    """
    ccnl = _with_method(DailyDivisorMethod.BY_26)
    work = ccnl.work_rules
    assert work is not None
    assert work.absence_rules is not None
    assert work.time_supplements is not None
    supplements = work.time_supplements.model_copy(
        update={"hourly_base_method": method, "hourly_base_excluded": ("IND_CASSA",)}
    )
    absence = work.absence_rules.model_copy(update={"base_excluded": excluded})
    rules = work.model_copy(
        update={"absence_rules": absence, "time_supplements": supplements}
    )
    return ccnl.model_copy(update={"work_rules": rules})


@pytest.mark.parametrize(
    ("method", "excluded", "amount", "left_in"),
    [
        ("gross_incl_allowances", None, "65.00", {"seniority", "IND_FUNZIONE"}),
        ("minimo_tabellare", None, "60.00", set()),
        (
            "gross_incl_allowances",
            (),
            "67.00",
            {"seniority", "IND_FUNZIONE", "IND_CASSA"},
        ),
        ("minimo_tabellare", (), "67.00", {"seniority", "IND_FUNZIONE", "IND_CASSA"}),
        (
            "minimo_tabellare",
            ("IND_FUNZIONE",),
            "64.00",
            {"seniority", "IND_CASSA"},
        ),
        ("minimo_tabellare", ("IND_CASSA", "seniority"), "63.00", {"IND_FUNZIONE"}),
    ],
)
def test_the_clause_of_the_absence_may_name_its_own_pay(
    method: str, excluded: tuple[str, ...] | None, amount: str, left_in: set[str]
) -> None:
    """One day over 26: base 1560, seniority 52, IND_FUNZIONE 78, IND_CASSA 52.

    60 + 2 + 3 + 2 = 67 with every element.  Without a base of its own the
    absence takes the pay of the premiums; with one, what it does not exclude,
    whatever the premiums count.
    """
    ccnl = _with_base(excluded, HourlyBaseMethod(method))
    chain = replace(
        _CHAIN,
        base=Decimal(1560),
        seniority=Decimal(52),
        allowances=(
            (_ALLOWANCES["IND_FUNZIONE"], Decimal(78)),
            (_ALLOWANCES["IND_CASSA"], Decimal(52)),
        ),
    )
    terms = _terms(ccnl, chain=chain)
    quota = resolve_absence(_absence(1), terms)

    assert quota.amount == Decimal(amount)
    assert {code for code, v in quota.base.components if v} == {"base_salary", *left_in}
    path = ":work_rules." + (
        "time_supplements.hourly_base_method"
        if excluded is None
        else "absence_rules.base_excluded"
    )
    decision = absence_decision(quota, terms, -quota.amount)
    assert decision.inputs["hourly_base_rule"] == f"ccnl{path}"


def test_a_benefit_in_kind_stays_out_of_a_base_of_its_own() -> None:
    """1040 x 2 / 26 = 80, whatever the clause excludes."""
    ccnl = _with_base((), HourlyBaseMethod.GROSS_INCL_ALLOWANCES)

    assert resolve_absence(_absence(2), _housed(ccnl, _BOARD)).amount == Decimal(80)


@pytest.mark.parametrize(
    ("reason", "amount"),
    [("strike", "60"), ("lateness", "65"), (None, "65")],
    ids=["strike", "another-reason", "no-reason"],
)
def test_a_strike_may_keep_the_pay_of_the_hour(reason: str | None, amount: str) -> None:
    """1560 / 26 for the strike, with IND_FUNZIONE and IND_CASSA for the rest."""
    ccnl = _with_base((), HourlyBaseMethod.MINIMO_TABELLARE)
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.absence_rules
    assert rules is not None
    assert rules.provenance is not None
    strike = AbsenceReason(
        reason="strike", hourly_base=True, provenance=rules.provenance
    )
    work = ccnl.work_rules.model_copy(
        update={"absence_rules": rules.model_copy(update={"reasons": (strike,)})}
    )
    chain = replace(
        _CHAIN,
        base=Decimal(1560),
        seniority=Decimal(0),
        allowances=(
            (_ALLOWANCES["IND_FUNZIONE"], Decimal(78)),
            (_ALLOWANCES["IND_CASSA"], Decimal(52)),
        ),
    )
    terms = _terms(ccnl.model_copy(update={"work_rules": work}), chain=chain)

    quota = resolve_absence(replace(_absence(1), reason=reason), terms)

    assert quota.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("hours_change", "expected"),
    [((), None), (((_DAY, Decimal(1)),), Decimal(840) / 26)],
)
def test_daily_cap_follows_the_hours_in_force(
    hours_change: tuple[tuple[date, Decimal], ...], expected: Decimal | None
) -> None:
    """The dated full-time hours permit EUR 840 / 26 even with a vertical pattern."""
    terms = _terms(
        part_time=True, vertical=True, month_chain=_HALF, hours_changes=hours_change
    )
    rules = present(policies.stated_rules(terms))
    assert policies.day_limit(_absence(), terms, rules) == expected


def test_derived_hourly_fallback_passes_the_event_context() -> None:
    """EUR 1680 / 168 gives EUR 10 an hour; 168 monthly hours give a 7.75-hour day."""
    work = present(_COMMERCIO.work_rules)
    absence = present(work.absence_rules)
    provenance = present(absence.provenance).model_copy(
        update={"status": ProvenanceStatus.DERIVED}
    )
    work = work.model_copy(
        update={"absence_rules": absence.model_copy(update={"provenance": provenance})}
    )
    terms = _terms(_COMMERCIO.model_copy(update={"work_rules": work}))
    event = _absence()
    with (
        patch.object(
            HourlyTerms, "base", autospec=True, side_effect=HourlyTerms.base
        ) as hourly,
        patch.object(
            policies, "verified_rules", wraps=policies.verified_rules
        ) as verified,
    ):
        rules = policies.applied_rules(event, terms)
        assert isinstance(rules, AbsenceRules)
        assert present(rules.daily_hours).quantize(Decimal("0.01")) == Decimal("7.75")
        assert policies.pay_divided(event, terms, rules).rate == Decimal(10)
        verified.assert_called_once_with(terms, _DAY)
        assert [call.args[1:4] for call in hourly.call_args_list] == [
            (_DAY, "AbsenceEvent.hourly_rate", "absence"),
            (_DAY, "AbsenceEvent.hourly_rate", "absence"),
        ]


def _personal(code: str) -> Allowance:
    return next(iter(_ALLOWANCES.values())).model_copy(
        update={"code": code, "individual": True}
    )


def _with_codes(strike_codes: tuple[str, ...] | None) -> CCNL:
    """Limit the hourly base to the element ``kept``, and strike on that base.

    Returns:
        The agreement of the tests with the two clauses.
    """
    work = present(_with_base((), HourlyBaseMethod.MINIMO_TABELLARE).work_rules)
    rules, hours = present(work.absence_rules), present(work.time_supplements)
    source = present(rules.provenance)
    strike = AbsenceReason(
        reason="strike",
        hourly_base=True,
        individual_codes=strike_codes,
        provenance=source,
    )
    elements = IndividualElementsRule(
        in_hourly_base=IndividualInBase.INCLUDED, codes=("kept",), provenance=source
    )
    return _with_base((), HourlyBaseMethod.MINIMO_TABELLARE).model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "absence_rules": rules.model_copy(update={"reasons": (strike,)}),
                    "time_supplements": hours.model_copy(
                        update={
                            "hourly_base_method": HourlyBaseMethod.MINIMO_TABELLARE,
                            "individual_elements": elements,
                        }
                    ),
                }
            )
        }
    )


@pytest.mark.parametrize(
    ("codes", "held", "amount"),
    [
        (("kept", "ria"), {"kept": 26, "ria": 52, "duty": 78}, "63"),
        (None, {"kept": 26, "ria": 52, "duty": 78}, "61"),
        ((), {"kept": 26, "ria": 52, "duty": 78}, "60"),
        (("kept", "ria"), {}, "60"),
    ],
    ids=["the-codes-of-the-strike", "those-of-the-base", "none", "no-element"],
)
def test_a_strike_holds_the_elements_its_clause_names(
    codes: tuple[str, ...] | None, held: dict[str, int], amount: str
) -> None:
    """(1560 + 26 + 52) / 26 is 63; the codes of the base alone give 61."""
    chain = replace(
        _CHAIN,
        base=Decimal(1560),
        seniority=Decimal(0),
        allowances=tuple(
            (_personal(code), Decimal(value)) for code, value in held.items()
        ),
    )
    terms = _terms(_with_codes(codes), chain=chain)

    strike = resolve_absence(replace(_absence(1), reason="strike"), terms)

    assert strike.amount == Decimal(amount)
