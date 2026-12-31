"""Whole-day deductions read from the signed wage clauses."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.absence.policies import resolve_absence
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.support import regular_period

_LATERIZI = "laterizi-industria-f021"
_CEMENTO = "cemento-calce-gesso-industria"
_DAY = date(2026, 3, 9)
_FRIDAY = date(2026, 3, 13)
_CHAIN = MonthlyPayChain(base=Decimal(2000), seniority=Decimal(0), allowances=())
_OPERATOR = WorkerCategory.OPERAIO
_CLERK = WorkerCategory.IMPIEGATO
_HOURS = ("92.49", "462.43")  # 2,000 x 8 or 40 / 173
_WEEK_38 = ("92.31", "461.53")  # 2,000 x 7.6 or 38 / 164.67
_MONTH = ("90.91", "454.55")  # 2,000 x 8 or 40 / 176

# EUR 2,000 monthly and, for the BCC articles, EUR 26,000 listed annual pay.
_CASES = (
    ("alimentaristi-cooperative-e016", None, None, 40, _HOURS),  # Art. 45 A b
    ("alimentari-pmi-unionalimentari", None, None, 40, _HOURS),  # Art. 45 b
    ("ceramica-industria-confindustria", None, None, 40, _HOURS),  # Art. 66
    ("ceramica-sanitaria-stoviglieria-confindustria", None, None, 40, _HOURS),
    ("orafi-argentieri-industria-federorafi", _OPERATOR, None, 40, _HOURS),
    ("vetro-meccanizzato-assovetro", _OPERATOR, None, 40, _HOURS),  # Art. 29 b
    ("vetro-meccanizzato-assovetro", _CLERK, None, 40, _HOURS),  # Art. 28
    # Art. 48: an approved unrecovered permit deducts one 25th per day.
    ("vetro-meccanizzato-assovetro", _CLERK, "unpaid_permit", 40, ("80.00", "400.00")),
    (
        "vetro-meccanizzato-assovetro",
        _OPERATOR,
        "unpaid_permit",
        40,
        ("80.00", "400.00"),
    ),
    # Art. 72 b: same month-hours calculation, with an explicit 174/175 factor.
    (_CEMENTO, _OPERATOR, None, 40, ("90.39", "451.95")),
    (_CEMENTO, _CLERK, None, 40, ("91.43", "457.14")),
    ("orafi-argentieri-industria-federorafi", _CLERK, None, 40, _HOURS),
    ("occhiali-occhialeria-industria", _CLERK, None, 40, _HOURS),  # Art. 44
    ("occhiali-occhialeria-industria", _OPERATOR, None, 40, _MONTH),  # Art. 75 b
    ("laterizi-industria-f021", _OPERATOR, None, 40, _MONTH),  # Art. 78 b
    ("carta-cartone-assocarta", None, None, 40, _HOURS),  # Art. 99
    ("marittimi-industria-armatoriale", None, None, 40, _HOURS),  # Art. 10
    ("panificazione-assipan", None, None, 40, _HOURS),  # Artt. 31 bis and 50
    ("consorzi-di-bonifica-snebi", None, None, 38, _WEEK_38),  # Art. 80
    ("organizzazioni-allevatori-aia", None, None, 38, _WEEK_38),  # Art. 15
    # Art. 35(5): 2,000 / 167 x 38 / 5 per day.
    ("gas-acqua-utilitalia", None, None, 38, ("91.02", "455.09")),
    # Arts. 103 and 114: 26,000 / 12 x 0.9066 / 21.5 per day.
    ("bcc-credito-cooperativo", WorkerCategory.QUADRO, None, 37, ("91.36", "456.81")),
    ("bcc-credito-cooperativo", _CLERK, None, 37, ("91.36", "456.81")),
)


@pytest.mark.parametrize(
    ("slug", "category", "reason", "weekly", "expected"),
    [
        pytest.param(
            *case,
            marks=pytest.mark.census(case[0]),
            id="-".join(str(part) for part in case[:3] if part is not None),
        )
        for case in _CASES
    ],
)
@pytest.mark.parametrize("days", [1, 5], ids=["day", "week"])
def test_day_and_week(
    slug: str,
    category: WorkerCategory | None,
    reason: str | None,
    weekly: int,
    expected: tuple[str, str],
    days: int,
) -> None:
    """Price missed hours or stated workdays by the clause of the agreement."""
    ccnl = with_sickness_variant(load_ccnl(slug), category, Permanent())
    terms = HourlyTerms(
        ccnl=ccnl,
        chain=_CHAIN,
        roles=frozenset(),
        full_time_week_days=5,
        full_time_weekly_hours=Decimal(weekly),
    )
    event = AbsenceEvent(
        _DAY,
        Decimal(weekly) * days / 5,
        working_days=days,
        end_date=_FRIDAY if days == 5 else None,
        reason=reason,
        contract_month_hours=Decimal(176),
        listed_annual_pay=Decimal(26000),
    )
    assert resolve_absence(event, terms).amount == Decimal(expected[days == 5])


@pytest.mark.parametrize(
    "slug",
    [
        "alimentari-pmi-unionalimentari",
        "ceramica-industria-confindustria",
        "ceramica-sanitaria-stoviglieria-confindustria",
    ],
)
@pytest.mark.parametrize(("hours", "expected"), [(8, "92.49"), (40, "462.43")])
def test_confirmed_hourly_path_already_prices_missed_hours(
    slug: str, hours: int, expected: str
) -> None:
    """The bundled rules already price a day or week explicitly stated as hours."""
    terms = HourlyTerms(
        ccnl=load_ccnl(slug),
        chain=_CHAIN,
        full_time_weekly_hours=Decimal(40),
        full_time_week_days=5,
    )
    event = AbsenceEvent(
        _DAY, Decimal(hours), end_date=_FRIDAY if hours == 40 else None
    )
    assert resolve_absence(event, terms).amount == Decimal(expected)


@pytest.mark.census("vetro-meccanizzato-assovetro")
@pytest.mark.parametrize("roles", [None, frozenset({"qualifica_speciale"})])
def test_vetro_group_three_is_not_inferred(roles: frozenset[str] | None) -> None:
    """The group 3 method cannot price group 2 or an unstated role."""
    ccnl = with_sickness_variant(
        load_ccnl("vetro-meccanizzato-assovetro"), _OPERATOR, Permanent()
    )
    terms = HourlyTerms(ccnl=ccnl, chain=_CHAIN, roles=roles)
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        resolve_absence(AbsenceEvent(_DAY, Decimal(8), working_days=1), terms)


@pytest.mark.census(_LATERIZI)
@pytest.mark.parametrize(("days", "expected"), [(1, "94.91"), (5, "474.55")])
def test_laterizi_posts_only_the_unpaid_quota(days: int, expected: str) -> None:
    """Art. 78: EUR 2,088.03 times 8 or 40 scheduled hours over 176."""
    worker = Employment(
        ccnl_id=_LATERIZI,
        level_code="CS",
        category=_OPERATOR,
        contract_type=Permanent(),
    )
    day = AbsenceEvent(
        _DAY, Decimal(8), working_days=1, contract_month_hours=Decimal(176)
    )
    event = (
        day
        if days == 1
        else replace(day, hours=Decimal(40), working_days=5, end_date=_FRIDAY)
    )
    result = regular_period(
        employment=worker,
        month=3,
        events=(event,),
    )
    assert result.unpaid_absence_deduction == Decimal(expected)
