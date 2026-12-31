"""The copy of the CCNL an intermittent worker is paid with (Studi art. 58).

The shares of a whole month: 13th and 14th 2/12, ferie 1/12, permits the
yearly hours over 12 x 170 = 2,040 (72 hours: 0.035294).
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal, localcontext
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hourly.base.rules import percentage_base
from italian_payroll_engine.compensation.hourly.models import (
    HourlyPay,
    PercentageSettlement,
)
from italian_payroll_engine.compensation.intermittent.rules import (
    _month_of,
    _percentage,
    _service_months,
    intermittent_clause,
    with_intermittent_pay,
    yearly_payments,
)
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.leave.permit.models import PermitExtraHours, PermitHours
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_ROLE = frozenset({"lavoro_intermittente"})
_MARCH = date(2026, 3, 1)
_OLD = date(2020, 1, 1)


def _studi() -> CCNL:
    return load_ccnl("studi-professionali-confprofessioni")


def _paid(
    ccnl: CCNL | None = None,
    *,
    hired_on: date | None = _OLD,
    month: date = _MARCH,
) -> CCNL:
    return with_intermittent_pay(ccnl or _studi(), _ROLE, month, 10, hired_on)


def _rates(ccnl: CCNL) -> dict[str, Decimal]:
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    return {p.code: p.rate.value_at(_MARCH) for p in spec.percentages}


def test_the_shares_are_those_of_a_whole_month() -> None:
    """Each with the hours in cash, on the whole pay, in the TFR."""
    ccnl = _studi()
    clause = intermittent_clause(ccnl, _ROLE)
    assert clause is not None
    paid = _paid(ccnl)
    spec = paid.parameters.hourly_pay
    assert spec is not None

    assert _rates(paid) == {
        "RATEI_MENSILITA": Decimal("0.166667"),
        "FERIE": Decimal("0.083333"),
        "PERMESSI": Decimal("0.035294"),
    }
    assert [p.description for p in spec.percentages] == [
        "Ratei delle mensilita aggiuntive",
        "Ferie",
        "Permessi retribuiti",
    ]
    assert spec.every_worker
    assert spec.provenance == clause.provenance
    for share in spec.percentages:
        assert share.whole_pay
        assert share.tfr_relevant
        assert share.settlement is PercentageSettlement.CASH
        assert share.provenance == clause.provenance
        assert share.rate.periods[0].valid_until is None


def test_nothing_accrues_beside_the_hours() -> None:
    """Twelve payments, no leave, no Sunday quota; the availability keeps 14."""
    ccnl = _studi()
    paid = _paid(ccnl)
    twelve = paid.parameters.additional_months
    assert twelve.value_at(_MARCH) == 12
    assert twelve.periods[0].provenance == paid.parameters.hourly_pay.provenance  # type: ignore[union-attr]
    work = paid.work_rules
    assert work is not None
    assert work.leave_rules is None
    assert work.sunday_holidays is None
    assert work.absence_rules is not None
    availability = work.intermittent_availability
    assert availability is not None
    assert availability.monthly_payments == ccnl.parameters.additional_months


@pytest.mark.parametrize(
    ("hired_on", "hours"),
    [
        (date(2025, 4, 1), 52),
        (date(2025, 4, 30), 52),
        (date(2025, 5, 1), 32),
        (date(2024, 4, 1), 62),
        (date(2024, 5, 1), 52),
        (date(2024, 2, 16), 72),
    ],
)
def test_the_new_hires_have_the_share_of_their_seniority(
    hired_on: date, hours: int
) -> None:
    """Art. 91 c. 3 on 31 March 2026: half from 11 months, 3/4 from 23."""
    rate = (Decimal(hours) / 2040).quantize(Decimal("0.000001"))
    assert _rates(_paid(hired_on=hired_on))["PERMESSI"] == rate


def test_a_month_not_completed_does_not_count() -> None:
    """Hired on 31 March 2025, on 28 February 2026 ten months: 32 hours."""
    paid = _paid(hired_on=date(2025, 3, 31), month=date(2026, 2, 1))
    spec = paid.parameters.hourly_pay
    assert spec is not None
    permits = spec.percentages[-1].rate.value_at(date(2026, 2, 1))
    assert permits == Decimal("0.015686")


def test_the_seniority_needs_the_hire() -> None:
    """The message names the fact the caller leaves out."""
    with pytest.raises(MissingRequiredFactError) as error:
        _paid(hired_on=None)
    assert str(error.value).startswith(
        "the permits paid with the hours of an intermittent worker go by the "
        "months since the hire: Employment.employment_period is not stated"
    )
    assert error.value.feature == "base_salary"


def test_without_a_ramp_the_hire_is_not_asked() -> None:
    """The permits whole, or no permit and no availability: two shares."""
    ccnl = _studi()
    work = ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None
    permits = tuple(
        p.model_copy(update={"ramp": None}) for p in work.leave_rules.permits
    )

    def _with(leave: object, availability: object) -> CCNL:
        update = {"leave_rules": leave, "intermittent_availability": availability}
        return ccnl.model_copy(update={"work_rules": work.model_copy(update=update)})

    whole = work.leave_rules.model_copy(update={"permits": permits})
    assert _rates(_paid(_with(whole, None), hired_on=None))["PERMESSI"] == Decimal(
        "0.035294"
    )
    bare = _paid(_with(None, None), hired_on=None)
    assert set(_rates(bare)) == {"RATEI_MENSILITA", "FERIE"}
    assert bare.work_rules is not None
    assert bare.work_rules.intermittent_availability is None
    empty = _paid(ccnl.model_copy(update={"work_rules": None}), hired_on=None)
    assert empty.work_rules is None
    assert set(_rates(empty)) == {"RATEI_MENSILITA", "FERIE"}


def test_another_worker_or_ccnl_is_unchanged() -> None:
    """The role of the clause alone; Commercio has no clause."""
    ccnl = _studi()
    for roles in (None, frozenset[str](), frozenset({"cassiere"})):
        assert intermittent_clause(ccnl, roles) is None
        assert with_intermittent_pay(ccnl, roles, _MARCH, 10, _OLD) is ccnl
    other = load_ccnl("commercio-confcommercio")
    assert intermittent_clause(other, _ROLE) is None
    assert with_intermittent_pay(other, _ROLE, _MARCH, 10, _OLD) is other


def test_the_base_is_the_whole_pay() -> None:
    """The minimo and the seniority; a percentage of its own takes the minimo."""
    spec = _paid().parameters.hourly_pay
    assert spec is not None
    share = spec.percentages[0]
    chain = MonthlyPayChain(Decimal(1700), Decimal(44), ())
    assert percentage_base(chain, share) == Decimal(1744)
    alone = share.model_copy(update={"whole_pay": False})
    assert percentage_base(chain, alone) == Decimal(1700)


def test_an_hourly_pay_is_of_somebody() -> None:
    """Without categories, rates or every worker the clause pays nobody."""
    record = RuleProvenance.model_validate({"status": "missing"})
    assert HourlyPay(every_worker=True, provenance=record).every_worker
    with pytest.raises(ValueError, match="categories, levels, every_worker or rates"):
        HourlyPay(provenance=record)


def test_the_yearly_payments_with_the_ratei_of_the_hours() -> None:
    """Studi: 14 for an intermittent worker, as for one paid by the month."""
    assert yearly_payments(_paid(), _MARCH) == 14
    assert yearly_payments(_studi(), _MARCH) == 14


def test_a_ccnl_without_hourly_shares_keeps_its_payments() -> None:
    """Nothing is paid with the hours: the payments of the CCNL."""
    ccnl = load_ccnl("scuole-materne-fism")
    bare = ccnl.model_copy(
        update={"parameters": ccnl.parameters.model_copy(update={"hourly_pay": None})}
    )

    assert yearly_payments(bare, _MARCH) == 13


def test_the_permits_in_days_are_over_the_days_of_the_month() -> None:
    """FISM: ferie 30 / 26 / 12, four days of art. 65 over 12 x 26, 13th 1/12."""
    ccnl = load_ccnl("scuole-materne-fism")

    assert _rates(_paid(ccnl)) == {
        "RATEI_MENSILITA": Decimal("0.083333"),
        "FERIE": Decimal("0.096154"),
        "PERMESSI": Decimal("0.012821"),
    }


def test_the_permits_in_days_without_a_daily_divisor_are_over_the_hours() -> None:
    """The fallback: four over 12 x 160."""
    ccnl = load_ccnl("scuole-materne-fism")
    work = ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None
    basis = work.leave_rules.termination
    assert basis is not None
    leave = work.leave_rules.model_copy(
        update={"termination": basis.model_copy(update={"ferie_divisor": None})}
    )
    bare = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"leave_rules": leave})}
    )

    assert _rates(_paid(bare))["PERMESSI"] == Decimal("0.002083")
    assert _month_of(LeaveBucket.FERIE, None, Decimal(160)) == 160


def test_permit_rate_holds_the_employer_tier_and_dated_hours() -> None:
    """68 annual hours above headcount 9, plus 8 from March 1: 76/2040."""
    ccnl = _studi()
    work = ccnl.work_rules
    assert work is not None
    leave = work.leave_rules
    assert leave is not None
    rule = leave.permits[0].model_copy(
        update={
            "ramp": None,
            "annual_hours": (
                PermitHours(hours=Decimal(40)),
                PermitHours(hours=Decimal(68), headcount_above=9),
            ),
            "extra_hours": (
                PermitExtraHours(
                    hours=Decimal(8),
                    valid_from=_MARCH,
                    provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
                ),
            ),
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={"leave_rules": leave.model_copy(update={"permits": (rule,)})}
            )
        }
    )
    assert _rates(_paid(ccnl))["PERMESSI"] == Decimal("0.037255")


def test_service_months_count_the_exact_end_but_not_one_day_short() -> None:
    """A 31st-based month qualifies in March but not in February."""
    hire = date(2025, 1, 31)
    assert _service_months(hire, _MARCH) == 14
    assert _service_months(hire, date(2026, 2, 1)) == 12


def test_rate_and_recovered_yearly_payments_round_half_up() -> None:
    """Round .0037505 to .003751 and 12 x .00375 to .05, not .04."""
    ccnl = _paid()
    clause = intermittent_clause(ccnl, _ROLE)
    assert clause is not None
    hourly = ccnl.parameters.hourly_pay
    assert hourly is not None
    with localcontext(rounding=ROUND_HALF_EVEN):
        percent = _percentage(
            "RATEI_MENSILITA", "Test rate", Decimal(".0037505"), _MARCH, clause
        )
        assert percent.rate.value_at(_MARCH) == Decimal(".003751")
        ratei = _percentage(
            "RATEI_MENSILITA", "Test rate", Decimal(".00375"), _MARCH, clause
        )
        for shares, expected in (((ratei,), Decimal("12.05")), ((), Decimal(12))):
            spec = hourly.model_copy(update={"percentages": shares})
            configured = ccnl.model_copy(
                update={
                    "parameters": ccnl.parameters.model_copy(
                        update={"hourly_pay": spec}
                    )
                }
            )
            assert yearly_payments(configured, _MARCH) == expected
