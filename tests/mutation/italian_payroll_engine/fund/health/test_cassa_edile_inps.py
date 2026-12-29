"""The sums paid to the Cassa Edile in the INPS base (L. 153/1969 art. 12 c. 6).

Level 2 operaio, Milano, March 2026, 160 hours.  The table funds read the
minimo 1,209.60, the ex contingenza 478.40 and the indennità territoriale
216.00 of the hours: 1,904.00.  Employer: Cassa Edile 1.875% 35.70, MIPI
0.10% 1.90, istruzione professionale 1% 19.04, giovani imprenditori 0.15%
2.86, qualificazione 0.20% 3.81, prepensionamenti 0.20% 3.81; worker: Cassa
Edile 0.375% 7.14.  Sum 74.26, of which 15% (11.139) enters the INPS base
and the worker's 7.14 leaves it: 3.999, 4.00 to the cent.

The INPS base without it: the earnings 2,702.89 (minimo, contingenza, EDR
9.60, ITS, EVR 46.40, mensa 200.00, trasporto 96.40, riposi 94.25 and the
Cassa Edile 18.5% 352.24) less the exempt mensa 5.29 x 20 = 105.80 is
2,597.09, 2,597 to the euro; with it 2,601.09, 2,601.  Worker IVS 9.19%:
238.66 and 239.03.  Sanedil (11.48) is not a Cassa sum and adds nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.facade import BilateralFundEvent
from italian_payroll_engine.fund.health.models import (
    ContractualFund,
    cassa_edile_share,
    check_share,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_repository
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.agreement.models import CCNL

_CCNL = "edilizia-ance"
_MARCH = date(2026, 3, 1)


class _WithoutShare(BundledKnowledgeRepository):
    """The bundle, with Edilizia ANCE stating no Cassa Edile share."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = super().load_ccnl(ccnl_id)
        parameters = ccnl.parameters.model_copy(
            update={"cassa_edile_inps_base_share": None}
        )
        return ccnl.model_copy(update={"parameters": parameters})


_WITHOUT = PayrollEngine(repository=_WithoutShare())


def _run(
    engine: PayrollEngine = ENGINE, events: tuple[BilateralFundEvent, ...] = ()
) -> PeriodResult:
    return engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="2",
                category=WorkerCategory.OPERAIO,
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=frozenset(),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), None),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False,
                headcount=Headcount(10),
            ),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(160)),
                work_province="IT-MI",
                presence_days=20,
                events=events,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _ivs_employee(result: PeriodResult) -> tuple[Decimal, Decimal]:
    (component,) = [
        c for c in result.contribution_breakdown.components if c.name == "ivs_employee"
    ]
    return component.base, component.amount


def _cassa_sums(result: PeriodResult) -> Decimal:
    # The employer and worker shares of the table funds, Sanedil left out.
    codes = {
        f.code for f in bundled_repository().load_ccnl(_CCNL).parameters.health_funds
    }
    return sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.endswith(("_er", "_emp"))
            and i.item_id.split("_2026")[0] not in codes
        ),
        Decimal(0),
    )


def test_the_table_funds_add_fifteen_percent_of_their_sums() -> None:
    """74.26 of Cassa sums less the worker's 7.14: 4.00 more, 2,597 to 2,601."""
    with_share, without = _run(), _run(_WITHOUT)

    assert _cassa_sums(with_share) == Decimal("74.26")
    assert _cassa_sums(without) == Decimal("74.26")
    assert _ivs_employee(without) == (Decimal("2597.00"), Decimal("238.66"))
    assert _ivs_employee(with_share) == (Decimal("2601.00"), Decimal("239.03"))
    assert with_share.contribution_breakdown.employer == Decimal("876.02")


def _tfr(result: PeriodResult) -> Decimal:
    (amount,) = [i.amount for i in result.pay_items if i.item_id.startswith("tfr_")]
    return amount


def test_the_share_is_no_pay() -> None:
    """The gross does not move; the TFR base neither.

    The TFR accrual only loses the 0.50% of L. 297/1982 art. 3 on the 4
    EUR more of INPS base: 183.08 - 0.02 = 183.06.
    """
    with_share, without = _run(), _run(_WITHOUT)

    assert with_share.period_gross == without.period_gross
    assert (_tfr(without), _tfr(with_share)) == (Decimal("183.08"), Decimal("183.06"))


def test_a_stated_cassa_contribution_adds_fifteen_percent() -> None:
    """10.00 of the worker and 30.00 of the employer: 6.00 - 10.00, 2,601.09 - 4.00."""
    event = BilateralFundEvent(
        event_date=date(2026, 3, 31),
        employee_amount=Decimal("10.00"),
        employer_amount=Decimal("30.00"),
    )

    assert _ivs_employee(_run(events=(event,)))[0] == Decimal("2597.00")
    assert _ivs_employee(_run(_WITHOUT, events=(event,)))[0] == Decimal("2597.00")


def _series(*values: str | None) -> TimeSeries:
    return TimeSeries(
        periods=tuple(
            ValidityPeriod(
                valid_from=date(2020 + i, 1, 1),
                valid_until=None if i == len(values) - 1 else date(2021 + i, 1, 1),
                value=None if value is None else Decimal(value),
                gap_kind=None if value is not None else SalaryGapKind.NOT_APPLICABLE,
            )
            for i, value in enumerate(values)
        )
    )


def test_the_bundled_share_is_fifteen_percent() -> None:
    """The statute's 15% from 1998; zero without a Cassa Edile."""
    parameters = bundled_repository().load_ccnl(_CCNL).parameters

    assert cassa_edile_share(parameters.cassa_edile_inps_base_share, _MARCH) == (
        Decimal("0.15")
    )
    assert cassa_edile_share(None, _MARCH) == Decimal(0)
    assert cassa_edile_share(_series("0.5"), _MARCH) == Decimal("0.5")


@pytest.mark.parametrize("value", ["0", "1", "0.15"])
def test_a_share_within_the_bounds_is_kept(value: str) -> None:
    """0 and 1 are shares; a gap period is no value."""
    check_share(_series(value))
    check_share(_series(None, value))
    check_share(None)


@pytest.mark.parametrize("value", ["-0.01", "1.01"])
def test_a_share_outside_the_bounds_is_rejected(value: str) -> None:
    """Below 0 or above 1 is no share, in any period."""
    with pytest.raises(ValueError, match=f"within 0 and 1, not {value}"):
        check_share(_series(value))
    with pytest.raises(ValueError, match="within 0 and 1"):
        check_share(_series("0.15", value))
    parameters = bundled_repository().load_ccnl(_CCNL).parameters
    with pytest.raises(ValidationError, match="within 0 and 1"):
        type(parameters).model_validate(
            parameters.model_dump() | {"cassa_edile_inps_base_share": _series(value)}
        )


def test_the_fund_share_bounds() -> None:
    """A fund takes a share from 0 to 1, none by default."""
    sanedil = bundled_repository().load_ccnl(_CCNL).parameters.health_funds[0]
    data = sanedil.model_dump()

    assert sanedil.inps_base_share == 0
    for value in ("0", "1"):
        fund = ContractualFund.model_validate(data | {"inps_base_share": value})
        assert fund.inps_base_share == Decimal(value)
    for value in ("-0.01", "1.01"):
        with pytest.raises(ValidationError):
            ContractualFund.model_validate(data | {"inps_base_share": value})
