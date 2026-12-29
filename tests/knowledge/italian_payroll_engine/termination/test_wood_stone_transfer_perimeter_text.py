"""2014 signed CCNL arts. 76 and 79, pages 66-67, and art. 85 page 68."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    DisciplinaryFineEvent,
    NoticeIndemnityEvent,
    TerminationTFREvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PersonalWithholding,
    PersonalWithholdingKind,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    TfrFundBalance,
    WorkerCategory,
)
from italian_payroll_engine.personal_withholding.damage.inputs import DamageClaim
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_FIRM = EmployerProfile(headcount=Headcount(20), subsector="legno")
_END = date(2026, 3, 31)


def test_manual_service_is_settled_before_new_office_employment() -> None:
    """The employer closes the manual tenure and settles its earned TFR."""
    end = date(2026, 1, 31)
    result = commercio_run(
        TerminationTFREvent(end, separate_tax_rate=Decimal("0.23")),
        month=1,
        employer=_FIRM,
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), end, TerminationCause.RESIGNATION
        ),
        tfr_fund=TfrFundBalance(2025, Decimal(0)),
    )
    assert [
        d.amount
        for d in result.decisions
        if d.capability == "termination_tfr" and d.reason_code == "tfr_due"
    ] == [Decimal("133.98")]


def test_half_previous_manual_service_counts_for_office_notice() -> None:
    """At 132 months with 96 manual, 36 + 48 = 84: the middle band."""
    result = commercio_run(
        NoticeIndemnityEvent(_END),
        employer=_FIRM,
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            date(2015, 3, 1), _END, TerminationCause.DISMISSAL, False
        ),
        seniority=SeniorityFact(
            132, _END, SenioritySource.EMPLOYER_RECORDS, operaio_months=96
        ),
    )
    due = next(d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["notice_days"] == "45"
    assert due.amount == Decimal("2748.18")


def test_unreturned_property_is_recovered_at_exit() -> None:
    """The employer attests EUR 150 of unreturned equipment at settlement."""
    charge = PersonalWithholding(
        "unreturned_equipment",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(150),
        Decimal(10),
        whole_at_end=True,
    )
    result = commercio_run(
        employer=_FIRM,
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2020, 1, 1), _END, TerminationCause.RESIGNATION
        ),
        personal_withholdings=(charge,),
    )
    assert [
        d.amount
        for d in result.decisions
        if d.capability == "personal_withholdings" and d.reason_code == "withheld"
    ] == [Decimal(150)]


@pytest.mark.parametrize(("end", "expected"), [(None, "167.26"), (_END, "400")])
def test_damage_instalments_use_normal_pay_and_settle_at_exit(
    end: date | None, expected: str
) -> None:
    """Normal D pay EUR 1672.60, including increments: 10% is EUR 167.26."""
    damage = PersonalWithholding(
        "documented_damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(400),
        damage=DamageClaim(),
        whole_at_end=True,
    )
    result = commercio_run(
        employer=_FIRM,
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2020, 1, 1),
            end,
            TerminationCause.RESIGNATION if end else None,
        ),
        personal_withholdings=(damage,),
    )
    assert [
        d.amount
        for d in result.decisions
        if d.capability == "personal_withholdings" and d.reason_code == "withheld"
    ] == [Decimal(expected)]


def test_stone_has_no_wood_damage_instalment_ceiling() -> None:
    """Art. 79 p. 67 is under wood norms; stone has no such 10% cap."""
    damage = PersonalWithholding(
        "stone_damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(400),
        damage=DamageClaim(),
        whole_at_end=True,
    )
    with pytest.raises(MissingRuleError, match="no sourced measure"):
        commercio_run(
            employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei"),
            ccnl_id=_ID,
            level_code="5",
            category=WorkerCategory.OPERAIO,
            personal_withholdings=(damage,),
        )


def test_office_fine_uses_three_hours_of_normal_pay() -> None:
    """The office cap includes normal pay, unlike the manual base-only cap.

    28.27 of the base and 3 hours of the three steps in force in January.
    """
    result = commercio_run(
        DisciplinaryFineEvent(date(2026, 1, 15), Decimal(50)),
        month=1,
        employer=_FIRM,
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
    )
    assert amounts(result, "disciplinary_fine") == [Decimal("28.84")]
