"""The percentages a sick or injury day of a worker paid by the hour earns.

A chain of 1,730.00 over 173 hours is 10.00 an hour; a normal day is 40
hours over 5 days, 8 hours.  The Cassa Edile clause of the artigianato CCNL
accrues 18.5% gross and 14.2% net in sickness, 18.5% and 14.2% on the
injury day and the three days after it, 7.4% and 5.7% on days 4 to 90, 4.6%
and 3.6% from day 91; its riposi annui clause pays 4.95% on days 1 to 3 of
an illness of at most 6 days, 4.95% on the injury day and 2.97% on the
three days after it.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hourly.absence.models import (
    AbsenceBand,
    AbsencePercentage,
)
from italian_payroll_engine.compensation.hourly.absence.rules import (
    AbsenceTerms,
    absence_amounts,
    absence_terms,
    span_days,
)
from italian_payroll_engine.compensation.hourly.models import HourlyPercentage
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.inputs import (
    ContributableHours,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_MARCH = date(2026, 3, 1)
_MONDAY = date(2026, 3, 9)


def _clauses() -> dict[str, HourlyPercentage]:
    spec = load_ccnl("edilizia-artigianato-cna").parameters.hourly_pay
    assert spec is not None
    return {p.code: p for p in spec.percentages}


def _terms(weekly: Decimal | None = None, week_days: int | None = None) -> AbsenceTerms:
    clauses = _clauses()
    pairs = []
    for code in ("RIPOSI_ANNUI", "CASSA_EDILE"):
        clause = clauses[code]
        assert clause.absence is not None
        pairs.append((clause, clause.absence))
    return AbsenceTerms(
        percentages=tuple(pairs),
        chain=MonthlyPayChain(
            base=Decimal("1730.00"), seniority=Decimal(0), allowances=()
        ),
        divisor=Decimal(173),
        weekly_hours=weekly,
        week_days=week_days,
        holidays=load_national_holidays(),
        rule="ccnl/edilizia-artigianato-cna",
        rule_version="2026.1",
        day=_MONDAY,
    )


def _request(
    ccnl_id: str = "edilizia-artigianato-cna", level: str = "3"
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        ccnl_id=ccnl_id,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        employer=EmployerProfile(headcount=Headcount(10)),
        ordinary_hours_worked=ContributableHours(Decimal(8)),
    )


def _context(request: PeriodCalculationRequest | None = None) -> RunContext:
    return build_context(
        request or _request(), bundled_repository(), bundled_policies()
    )


def _summary(
    amounts: tuple[object, ...],
) -> list[tuple[str, int, Decimal, Decimal, Decimal]]:
    return [
        (a.percentage.code, a.band, a.hours, a.amount, a.accrual)  # type: ignore[attr-defined]
        for a in amounts
    ]


def test_no_terms_earn_nothing() -> None:
    """A run not paid by the hour, or without the clause, values nothing."""
    assert absence_amounts(None, "sickness", ((_MONDAY, 1),), 1) == ()


def test_a_week_of_sickness_earns_the_cassa_on_five_days() -> None:
    """Days 1-7 from a Monday: 40 hours, 400.00; 74.00 gross, 56.80 net."""
    days = span_days(_MONDAY, _MONDAY + timedelta(days=6), _MONDAY, 1)

    amounts = absence_amounts(_terms(), "sickness", days, 7)

    assert _summary(amounts) == [
        ("CASSA_EDILE", 0, Decimal(40), Decimal("74.00"), Decimal("56.80"))
    ]
    assert amounts[0].base == Decimal("400.00")
    assert amounts[0].rate == Decimal("0.185")
    assert amounts[0].net_rate == Decimal("0.142")


def test_a_day_a_missed_check_takes_counts_for_its_share() -> None:
    """One day lost and one kept by half of five: 28 hours, 280.00; 51.80, 39.76."""
    days = span_days(_MONDAY, _MONDAY + timedelta(days=6), _MONDAY, 1)
    kept = {_MONDAY: Decimal(0), _MONDAY + timedelta(days=1): Decimal("0.5")}

    amounts = absence_amounts(_terms(), "sickness", days, 7, kept)

    assert _summary(amounts) == [
        ("CASSA_EDILE", 0, Decimal(28), Decimal("51.80"), Decimal("39.76"))
    ]


@pytest.mark.parametrize(
    ("length", "riposi"),
    [(6, Decimal("11.88")), (7, None)],
    ids=["six_days", "seven_days"],
)
def test_the_riposi_of_a_short_illness(length: int, riposi: Decimal | None) -> None:
    """Days 1-3 of an illness of at most 6 days: 24 hours x 10 x 4.95%."""
    days = span_days(_MONDAY, _MONDAY + timedelta(days=length - 1), _MONDAY, 1)

    amounts = absence_amounts(_terms(), "sickness", days, length)

    found = [a for a in amounts if a.percentage.code == "RIPOSI_ANNUI"]
    assert [a.amount for a in found] == ([] if riposi is None else [riposi])
    if riposi is not None:
        assert found[0].hours == Decimal(24)
        assert found[0].net_rate is None
        assert found[0].accrual == Decimal(0)


def test_injury_bands_split_on_the_fourth_day() -> None:
    """Injury on a Monday, days 0-4 to Friday: 4 days at 18.5%, one at 7.4%.

    Riposi: 8 hours at 4.95% = 3.96, 24 hours at 2.97% = 7.13.  Cassa:
    320.00 x 18.5% = 59.20 (net 45.44); 80.00 x 7.4% = 5.92 (net 4.56).
    """
    days = span_days(_MONDAY, _MONDAY + timedelta(days=4), _MONDAY, 0)

    amounts = absence_amounts(_terms(), "injury", days, 5)

    assert _summary(amounts) == [
        ("RIPOSI_ANNUI", 0, Decimal(8), Decimal("3.96"), Decimal(0)),
        ("RIPOSI_ANNUI", 1, Decimal(24), Decimal("7.13"), Decimal(0)),
        ("CASSA_EDILE", 0, Decimal(32), Decimal("59.20"), Decimal("45.44")),
        ("CASSA_EDILE", 1, Decimal(8), Decimal("5.92"), Decimal("4.56")),
    ]


def test_injury_from_the_ninety_first_day() -> None:
    """Day 90 on a Monday at 7.4%, day 91 on the Tuesday at 4.6% (net 3.6%)."""
    days = ((_MONDAY, 90), (_MONDAY + timedelta(days=1), 91))

    amounts = absence_amounts(_terms(), "injury", days, 120)

    assert _summary(amounts) == [
        ("CASSA_EDILE", 1, Decimal(8), Decimal("5.92"), Decimal("4.56")),
        ("CASSA_EDILE", 2, Decimal(8), Decimal("3.68"), Decimal("2.88")),
    ]


def test_stated_week_sets_the_normal_day() -> None:
    """36 hours over 6 days: Saturday is a working day of 6 hours."""
    days = span_days(_MONDAY, _MONDAY + timedelta(days=6), _MONDAY, 1)

    amounts = absence_amounts(_terms(Decimal(36), 6), "sickness", days, 7)

    assert [(a.hours, a.amount) for a in amounts] == [(Decimal(36), Decimal("66.60"))]


@pytest.mark.parametrize(
    ("level", "weekly", "week_days", "hours_per_day"),
    [
        ("1", None, None, Decimal(8)),
        ("D1", None, None, Decimal("9.6")),
        ("D1", WeeklyHours(Decimal(36)), 6, Decimal(6)),
    ],
    ids=["clause_week", "level_week", "stated_week"],
)
def test_absence_terms_use_the_worker_schedule(
    level: str,
    weekly: WeeklyHours | None,
    week_days: int | None,
    hours_per_day: Decimal,
) -> None:
    """Use 40/5 by default, ANCE art. 6's 48/5 at D1, or the stated 36/6."""
    request = replace(
        _request("edilizia-ance", level),
        weekly_hours=weekly,
        full_time_week_days=week_days,
    )

    terms = absence_terms(_context(request))

    assert terms is not None
    clause = next(c for p, c in terms.percentages if p.code == "CASSA_EDILE")
    assert terms.daily_hours(clause) == hours_per_day


@pytest.mark.parametrize(
    ("contract", "roles", "codes"),
    [
        (
            FixedTerm(qualifying_years=2),
            frozenset({"armamento_ferroviario"}),
            ("RIPOSI_ANNUI", "CASSA_EDILE"),
        ),
        (
            FixedTerm(qualifying_years=1),
            frozenset({"armamento_ferroviario"}),
            ("CASSA_EDILE",),
        ),
        (FixedTerm(qualifying_years=2), frozenset(), ("RIPOSI_ANNUI",)),
        (Permanent(), frozenset(), ()),
    ],
    ids=["both_due", "below_qualifying_years", "without_role", "neither_due"],
)
def test_absence_terms_keep_only_clauses_due_to_the_worker(
    contract: FixedTerm | Permanent,
    roles: frozenset[str],
    codes: tuple[str, ...],
) -> None:
    """A two-year fixed-term gate and a role gate independently limit clauses."""
    ctx = _context(replace(_request(), contract_type=contract, roles=roles))
    ccnl = ctx.contract.ccnl
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    clauses = _clauses()
    riposi = clauses["RIPOSI_ANNUI"].model_copy(update={"fixed_term_years": 2})
    cassa = clauses["CASSA_EDILE"].model_copy(update={"role": "armamento_ferroviario"})
    parameters = ccnl.parameters.model_copy(
        update={"hourly_pay": spec.model_copy(update={"percentages": (riposi, cassa)})}
    )
    contract_ctx = replace(
        ctx.contract, ccnl=ccnl.model_copy(update={"parameters": parameters})
    )

    terms = absence_terms(replace(ctx, contract=contract_ctx))

    if not codes:
        assert terms is None
    else:
        assert terms is not None
        assert tuple(p.code for p, _ in terms.percentages) == codes


@pytest.mark.parametrize(
    ("identified", "rule", "version"),
    [
        (True, "ccnl/edilizia-artigianato-cna/company-rules", "2026.2"),
        (False, "ccnl/edilizia-artigianato-cna", "2026"),
    ],
    ids=["ruleset", "competence_year_fallback"],
)
def test_absence_terms_identify_the_rules_used(
    identified: bool, rule: str, version: str
) -> None:
    """Record the ruleset identity, or the agreement ID and competence year."""
    ctx = _context()
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    ruleset = (
        ccnl.ruleset.model_copy(
            update={"id": "ccnl/edilizia-artigianato-cna/company-rules"}
        )
        if identified
        else None
    )
    contract = replace(ctx.contract, ccnl=ccnl.model_copy(update={"ruleset": ruleset}))

    terms = absence_terms(replace(ctx, contract=contract))

    assert terms is not None
    assert (terms.rule, terms.rule_version) == (rule, version)


def test_absence_uses_hourly_allowance_in_force_at_competence() -> None:
    """The March run uses EUR 2/hour, not the EUR 3 in force on the sick day.

    One day: 8 x (1730/173 + 2) = 96; Cassa Edile accrues 18.5% gross.
    """
    allowance = Allowance(
        code="site_pay",
        description="Territorial hourly allowance",
        territorial=True,
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=_MARCH, valid_until=None, value=Decimal(0)),
            )
        ),
        hourly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=_MARCH, valid_until=_MONDAY, value=Decimal(2)
                ),
                ValidityPeriod(valid_from=_MONDAY, valid_until=None, value=Decimal(3)),
            )
        ),
    )
    ctx = _context()
    chain = MonthlyPayChain(Decimal(1730), Decimal(0), ((allowance, Decimal(0)),))
    terms = absence_terms(replace(ctx, full_time_chain=chain))

    (cassa,) = absence_amounts(terms, "sickness", ((_MONDAY, 7),), 7)

    assert cassa.amount == Decimal("17.76")


def test_absence_terms_hourly_tfr_excludes_the_edr() -> None:
    """CNA level 3 operaio: base and Contingenza plus riposi and Cassa, no EDR."""
    ordinary_hour = (Decimal("1426.72") + Decimal("517.85")) / 173
    expected = (
        ordinary_hour
        + ordinary_hour * Decimal("0.0495")
        + ordinary_hour * Decimal("0.185")
    )

    terms = absence_terms(_context())

    assert terms is not None
    assert terms.tfr_hour == expected


def test_a_national_holiday_is_no_normal_day() -> None:
    """Tuesday 2 June 2026 is the Festa della Repubblica: 4 days of 5."""
    monday = date(2026, 6, 1)
    days = span_days(monday, monday + timedelta(days=4), monday, 10)

    amounts = absence_amounts(_terms(), "sickness", days, 20)

    assert [a.hours for a in amounts] == [Decimal(32)]


def test_span_days_index_from_the_start() -> None:
    """The first day of the span counts from the start of the absence."""
    assert span_days(date(2026, 3, 11), date(2026, 3, 12), _MONDAY, 0) == (
        (date(2026, 3, 11), 2),
        (date(2026, 3, 12), 3),
    )


@pytest.mark.parametrize(
    ("index", "length", "holds"),
    [(0, 1, False), (1, 6, True), (3, 6, True), (4, 6, False), (2, 7, False)],
    ids=["before", "first", "last", "past", "too_long"],
)
def test_band_holds(index: int, length: int, holds: bool) -> None:
    """Days 1-3 of an illness of at most 6 days."""
    band = AbsenceBand(
        day_from=1, day_until=4, rate=Decimal("0.0495"), max_episode_days=6
    )

    assert band.holds(index, length) is holds


@pytest.mark.parametrize(
    ("max_days", "holds"), [(6, False), (None, True)], ids=["capped", "open"]
)
def test_an_absence_without_length(max_days: int | None, holds: bool) -> None:
    """An injury has no length: only a band without a cap holds its days."""
    band = AbsenceBand(day_from=0, rate=Decimal("0.0495"), max_episode_days=max_days)

    assert band.holds(1, None) is holds


def test_open_band_holds_any_later_day() -> None:
    """A band without an end holds every later day of any absence."""
    band = AbsenceBand(day_from=91, rate=Decimal("0.046"))

    assert band.holds(10_000, 10_000)
    assert not band.holds(90, 10_000)


@pytest.mark.parametrize(
    ("fields", "match"),
    [
        ({"day_from": 4, "day_until": 4}, "ends after it starts"),
        ({"day_from": 0, "net_rate": Decimal("0.2")}, "nets no more"),
    ],
    ids=["empty", "net_above_rate"],
)
def test_band_rejects(fields: dict[str, object], match: str) -> None:
    """A band ends after it starts and nets no more than its rate."""
    with pytest.raises(ValidationError, match=match):
        AbsenceBand.model_validate({"rate": Decimal("0.185"), **fields})


def test_band_accepts_a_net_equal_to_its_rate() -> None:
    """The net rate may equal the rate."""
    band = AbsenceBand(day_from=0, rate=Decimal("0.1"), net_rate=Decimal("0.1"))

    assert band.net_rate == band.rate


def test_clause_needs_a_band() -> None:
    """An absence clause without any band is rejected."""
    clause = _clauses()["CASSA_EDILE"].absence
    assert clause is not None

    with pytest.raises(ValidationError, match="needs a band"):
        AbsencePercentage.model_validate(
            clause.model_dump() | {"sickness": (), "injury": ()}
        )


def test_clause_lists_sickness_then_injury_bands() -> None:
    """The bands of a clause: sickness first."""
    clause = _clauses()["CASSA_EDILE"].absence
    assert clause is not None

    assert clause.bands == clause.sickness + clause.injury
    assert len(clause.bands) == 4


@pytest.mark.parametrize(
    ("code", "net"),
    [("RIPOSI_ANNUI", Decimal("0.01")), ("CASSA_EDILE", None)],
    ids=["cash_with_net", "cassa_without_net"],
)
def test_percentage_rejects_a_net_against_its_settlement(
    code: str, net: Decimal | None
) -> None:
    """A band of a cash clause nets nothing; one of a Cassa clause does."""
    clause = _clauses()[code]
    absence = clause.absence
    assert absence is not None
    band = absence.bands[0].model_copy(update={"net_rate": net})
    data = clause.model_dump()
    data["absence"]["sickness"] = (band.model_dump(),)

    with pytest.raises(ValidationError, match="net_rate is set for cassa_edile"):
        HourlyPercentage.model_validate(data)


def test_a_day_on_trial_is_held_by_the_bands_owed_in_the_probation() -> None:
    """Three waiting days, the first two on trial: 24 hours of 4.95%, 8 of 18.5%."""
    days = span_days(_MONDAY, _MONDAY + timedelta(days=2), _MONDAY, 1)
    terms = replace(
        _terms(), on_trial=frozenset({_MONDAY, _MONDAY + timedelta(days=1)})
    )
    riposi, cassa = absence_amounts(terms, "sickness", days, 3)
    assert (riposi.hours, riposi.amount) == (Decimal(24), Decimal("11.88"))
    assert (cassa.hours, cassa.amount) == (Decimal(8), Decimal("14.80"))
    assert not AbsenceBand(day_from=1, rate=Decimal(1)).in_probation
