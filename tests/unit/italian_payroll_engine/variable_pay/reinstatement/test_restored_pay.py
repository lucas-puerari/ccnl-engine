"""Which allowances and individual elements a past month is restored with."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.repository.ports import BundledKnowledgeRepository
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.reinstatement.handlers import (
    ReinstatementTerms,
    _handle_reinstatement,
    _priced_parts,
    _tfr_share,
    _thirteenth_parts,
)
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_JANUARY = date(2026, 1, 1)
_RUN = date(2026, 3, 1)


def _series(*tranches: tuple[date, int]) -> TimeSeries:
    """Return a series of one amount from each day, the last one open.

    Returns:
        The series.
    """
    ends = [day for day, _ in tranches[1:]]
    return TimeSeries(
        periods=tuple(
            ValidityPeriod(valid_from=day, valid_until=end, value=Decimal(amount))
            for (day, amount), end in zip(tranches, [*ends, None], strict=True)
        )
    )


def _allowance(amount: int = 100, **fields: object) -> Allowance:
    return Allowance.model_validate({
        "code": "POST",
        "description": "Pay of a post",
        "monthly": _series((date(2020, 1, 1), amount)),
        "reinstatement_relevant": True,
        **fields,
    })


def _terms(
    *allowances: Allowance, individual: bool = False, base: int = 1000, **terms: object
) -> ReinstatementTerms:
    """Return the terms of a level paid ``base`` with ``allowances``.

    Returns:
        The terms of the worker.
    """
    contract = BundledKnowledgeRepository().load_ccnl("universita-aran")
    contract = contract.model_copy(update={"reinstatement_individual_pay": individual})
    level = contract.level_by_code("COLLABORATORE").model_copy(
        update={
            "base_salary": _series((date(2020, 1, 1), base)),
            "fixed_allowances": allowances,
        }
    )
    return replace(ReinstatementTerms(contract, level), **terms)  # type: ignore[arg-type]


def _month(*allowances: Allowance, month: date = _JANUARY, **terms: object) -> Decimal:
    """Price one whole month of a level paid 1,000 with ``allowances``.

    Returns:
        The pay restored for the month.
    """
    worker = _terms(*allowances, **terms)  # type: ignore[arg-type]
    event = ReinstatementBackpayEvent(
        date(2026, 3, 10), month, month.replace(day=31), Decimal(0)
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(backpay=worker))
    ((_, amount),), issues = _priced_parts(event, ctx, worker)
    assert not issues
    return amount


def _service(months: int, career: int | None = None) -> SeniorityFact:
    return SeniorityFact(
        months, _JANUARY, SenioritySource.EMPLOYER_RECORDS, career_months=career
    )


@pytest.mark.parametrize(
    ("roles", "relevant", "due"),
    [
        pytest.param({"head"}, True, 1100, id="role-held"),
        pytest.param(set(), True, 1000, id="role-not-held"),
        pytest.param({"head", "part"}, True, 1000, id="role-excluded"),
        pytest.param({"head"}, False, 1000, id="not-restored"),
    ],
)
def test_an_allowance_of_a_role_is_restored_to_who_holds_it(
    roles: set[str], relevant: bool, due: int
) -> None:
    """100 on top of 1,000 for the role, unless the clause leaves it out."""
    allowance = _allowance(
        role="head", excluded_roles=("part",), reinstatement_relevant=relevant
    )
    assert _month(allowance, roles=frozenset(roles)) == due


@pytest.mark.parametrize(
    ("seniority", "career", "due"),
    [
        pytest.param(None, False, 1000, id="service-unknown"),
        pytest.param(_service(59), False, 1000, id="under-the-months"),
        pytest.param(_service(60), False, 1100, id="at-the-months"),
        pytest.param(_service(60, 59), True, 1000, id="career-under"),
        pytest.param(_service(0, 60), True, 1100, id="career-at"),
    ],
)
def test_the_service_is_that_of_the_month(
    seniority: SeniorityFact | None, career: bool, due: int
) -> None:
    """Five years of service, or of career, on the first of the month."""
    allowance = _allowance(service_months_threshold=60, career_service=career)
    assert _month(allowance, seniority=seniority) == due


@pytest.mark.parametrize(("month", "due"), [(1, 1000), (3, 1100)])
def test_a_threshold_can_be_reached_within_the_span(month: int, due: int) -> None:
    """60 months on 1 February: nothing in January, 100 in March."""
    seniority = SeniorityFact(
        60, date(2026, 2, 1), SenioritySource.EMPLOYER_RECORDS, career_months=60
    )
    for career in (False, True):
        allowance = _allowance(service_months_threshold=60, career_service=career)
        first = date(2026, month, 1)
        assert _month(allowance, month=first, seniority=seniority) == due


@pytest.mark.parametrize(
    ("started", "due"), [(None, 1000), (date(2025, 2, 1), 1000), (_JANUARY, 1000)]
)
def test_the_service_in_the_level_is_short(started: date | None, due: int) -> None:
    """Under twelve months in the level, or an unknown start, pay nothing."""
    allowance = _allowance(service_months_threshold=12, level_service=True)
    assert _month(allowance, level_started_on=started) == due


def test_the_service_in_the_level_and_the_category_count() -> None:
    """Twelve months in the level, and the category the allowance is for."""
    allowance = _allowance(
        service_months_threshold=12,
        level_service=True,
        eligible_categories=(WorkerCategory.IMPIEGATO,),
    )
    started = date(2025, 1, 1)
    clerk, worker = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
    assert _month(allowance, level_started_on=started, category=clerk) == 1100
    assert _month(allowance, level_started_on=started, category=worker) == 1000


def test_individual_elements_are_restored_where_the_agreement_says_so() -> None:
    """A personal element of 40 a month is left out by default."""
    element = _allowance(40, individual=True, reinstatement_relevant=False)
    assert _month(element) == 1000
    assert _month(element, individual=True) == 1040


def test_a_part_timer_keeps_whole_what_is_not_proportioned() -> None:
    """Half of 1,000 and of 100, and the whole 30 paid whatever the hours."""
    whole = _allowance(30, code="WHOLE", part_time_proportionable=False)
    assert _month(_allowance(), whole, part_time_ratio=Decimal("0.5")) == 580


@pytest.mark.parametrize(
    ("month", "priced_on", "element", "due"),
    [
        pytest.param(_JANUARY, _RUN, 50, 1150, id="tranche-of-the-run"),
        pytest.param(_JANUARY, None, 50, 1150, id="no-day-of-the-run"),
        pytest.param(date(2025, 12, 1), _RUN, 50, 1080, id="earlier-tranche"),
        pytest.param(date(2025, 12, 1), _RUN, 90, 1090, id="all-absorbed"),
        pytest.param(date(2025, 12, 1), None, 50, 1130, id="earlier-without-a-day"),
    ],
)
def test_an_earlier_tranche_is_net_of_the_element_that_absorbs_it(
    month: date, priced_on: date | None, element: int, due: int
) -> None:
    """The run has already lowered its own tranche of 100, not the earlier 80.

    December 2025 with an element of 50: 80 - 50 = 30 of allowance, then the
    element, 1,080 in all; with one of 90 the allowance is nothing, not less.
    """
    guarantee = _allowance(
        monthly=_series((date(2020, 1, 1), 80), (_JANUARY, 100)),
        absorbed_by_individual_excess=True,
        absorbing_codes=("variable",),
    )
    variable = _allowance(element, code="variable", individual=True)
    other = _allowance(0, code="other", individual=True)
    paid = _month(
        guarantee, variable, other, month=month, individual=True, priced_on=priced_on
    )
    assert paid == due


def test_only_the_named_individual_elements_absorb() -> None:
    """An element of another code, and an allowance of that code, lower nothing."""
    guarantee = _allowance(
        monthly=_series((date(2020, 1, 1), 80), (_JANUARY, 100)),
        absorbed_by_individual_excess=True,
        absorbing_codes=("variable",),
    )
    other = _allowance(50, code="other", individual=True)
    named = _allowance(20, code="variable")
    december = date(2025, 12, 1)
    paid = _month(
        guarantee, other, named, month=december, individual=True, priced_on=_RUN
    )
    assert paid == 1150


def test_the_share_for_the_tfr_leaves_out_what_does_not_count() -> None:
    """Of 1,000 + 100 + 400 at full time, the 400 are out: 1,100 / 1,500."""
    counts = _allowance()
    out = _allowance(400, code="OUT", tfr_relevant=False)
    share = Decimal(1100) / Decimal(1500)
    assert _tfr_share(_terms(counts, out), _JANUARY) == share
    assert _tfr_share(_terms(counts), _JANUARY) == 1


def test_the_share_for_the_tfr_is_taken_at_the_hours_of_the_worker() -> None:
    """Half of 1,000 over that and a whole 500 out of the base: one half."""
    whole = _allowance(
        500, code="WHOLE", tfr_relevant=False, part_time_proportionable=False
    )
    terms = _terms(whole, part_time_ratio=Decimal("0.5"))
    assert _tfr_share(terms, _JANUARY) == Decimal("0.5")


def test_the_share_for_the_tfr_follows_the_month_the_role_and_the_category() -> None:
    """A dated allowance counts from its day, and not for a category left out."""
    dated = _allowance(1000, tfr_relevant_from=_JANUARY)
    assert _tfr_share(_terms(dated), date(2025, 12, 1)) == Decimal("0.5")
    assert _tfr_share(_terms(dated), _JANUARY) == 1
    clerks = _allowance(1000, tfr_excluded_categories=(WorkerCategory.IMPIEGATO,))
    worker = _terms(clerks, category=WorkerCategory.IMPIEGATO)
    assert _tfr_share(worker, _JANUARY) == Decimal("0.5")


def test_a_month_without_pay_or_table_has_the_whole_share() -> None:
    """Nothing to divide, and an allowance without a table adds nothing."""
    assert _tfr_share(_terms(base=0), _JANUARY) == 1
    later = _allowance(monthly=_series((date(2026, 2, 1), 100)), tfr_relevant=False)
    assert _tfr_share(_terms(later), _JANUARY) == 1


def test_only_the_share_of_the_month_enters_the_tfr_base() -> None:
    """A month of 1,000 + 200 out of the base, 300 paid: 900 x 5/6 = 750.

    The whole 900 is taxed and contributed on.
    """
    out = _allowance(200, tfr_relevant=False)
    event = ReinstatementBackpayEvent(
        date(2026, 3, 10), _JANUARY, date(2026, 1, 31), Decimal(300)
    )
    opening = event_context(
        CompetencePeriod(year=2026, month=3),
        date(2026, 3, 27),
        load_policy_resolver(),
        PolicyContext(year=2026, as_of=_RUN),
        fringe_threshold_of(
            load_variable_pay_rules(2026).fringe_benefit, 2026, with_children=False
        ),
    )
    ctx = replace(opening, evt_id="back", backpay=_terms(out))

    effect = _handle_reinstatement(event, ctx)

    assert effect.tfr_delta == Decimal("750.00")
    assert effect.irpef_delta == effect.inps_delta == Decimal(900)


def test_an_allowance_left_out_does_not_stop_the_next_one() -> None:
    """The pay of a role not held comes first; the 100 after it is restored."""
    other = _allowance(70, code="OTHER", role="head")
    assert _month(other, _allowance()) == 1100


def test_thirteenth_uses_year_end_rate_and_fraction_of_restored_service() -> None:
    """December earns 1/12 of 1,095; February earns 1/365 of 2,190.

    January is unpriced, February's 12-payment allowance is out, and its
    365 allowance is taxable but outside the TFR base.
    """
    monthly = _allowance(90, code="TWELVE", months_per_year=12)
    outside = _allowance(365, code="OUT", role="post", tfr_relevant=False)
    terms = _terms(monthly, outside, roles=frozenset({"post"}))
    contract = terms.ccnl.model_copy(
        update={"reinstatement_thirteenth": terms.ccnl.reinstatement_backpay}
    )
    level = terms.level.model_copy(
        update={
            "base_salary": _series((date(2025, 12, 1), 730), (date(2026, 2, 1), 1825))
        }
    )
    terms = replace(terms, ccnl=contract, level=level)
    event = ReinstatementBackpayEvent(
        date(2026, 3, 10), date(2025, 12, 1), date(2026, 2, 1), Decimal(0)
    )
    december, february = date(2025, 12, 1), date(2026, 2, 1)

    extras = _thirteenth_parts(
        event, terms, [(december, Decimal(1185)), (february, Decimal("81.43"))]
    )

    assert extras == {
        december: (Decimal("91.25"), Decimal("60.83")),
        february: (Decimal("6.00"), Decimal("5.00")),
    }


def test_an_allowance_paid_more_times_to_a_role_is_restored_by_the_month() -> None:
    """The payments a year of a role change neither the month nor its share."""
    yearly = _allowance(months_per_year=12, role_months_per_year={"head": 13})
    terms = _terms(yearly, roles=frozenset({"head"}))
    assert _month(yearly, roles=frozenset({"head"})) == 1100
    assert _tfr_share(terms, _JANUARY) == 1
