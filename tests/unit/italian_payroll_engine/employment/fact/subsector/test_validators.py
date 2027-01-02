"""Missing sector facts, with the rule used in their absence."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.subsector.validators import (
    fund_subsector_issue,
    sector_issue,
    subsector_issue,
    travel_role_issue,
    travel_subsector_issue,
)
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import TaxSector
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.ports import KnowledgeRepository

_DAY = date(2026, 3, 10)


def _context(
    slug: str,
    level: str,
    event: OvertimeEvent | TravelAllowanceEvent | None = None,
    *,
    sector: TaxSector | None = None,
    subsector: str | None = None,
    roles: frozenset[str] | None = None,
    repository: KnowledgeRepository | None = None,
) -> RunContext:
    """Resolve March contract terms with the stated employer and worker facts.

    Returns:
        The run context for checking an issue directly.
    """
    return build_context(
        PeriodCalculationRequest(
            ccnl_id=slug,
            level_code=level,
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            employer=EmployerProfile(
                headcount=Headcount(10), inps_sector=sector, subsector=subsector
            ),
            roles=roles,
            events=() if event is None else (event,),
        ),
        bundled_repository() if repository is None else repository,
        bundled_policies(),
    )


@pytest.mark.parametrize(
    ("slug", "level", "blocks", "default"),
    [
        ("comunicazione-artigianato-confartigianato", "4", True, "artigianato"),
        ("informatica-pmi-unimatica", "5", False, "industria"),
    ],
)
def test_omitting_inps_sector_blocks_only_without_a_contractual_default(
    slug: str,
    level: str,
    blocks: bool,
    default: str,
) -> None:
    """Comunicazione needs the sector; Unimatica defaults to its core industry."""
    issue = sector_issue(_context(slug, level))
    assert issue is not None
    assert issue.code == "inps_sector_unknown"
    assert issue.fact == "inps_sector"
    assert issue.capability == "inps_employer"
    assert issue.blocks is blocks
    assert issue.status is (
        CalculationStatus.INCOMPLETE if blocks else CalculationStatus.PROVISIONAL
    )
    assert f"the amounts shown read {default}" in issue.message
    assert ("the core activity of the CCNL" in issue.message) is not blocks
    assert "state EmployerProfile.inps_sector" in issue.message
    assert sector_issue(_context(slug, level, sector=TaxSector(default))) is None


@pytest.mark.parametrize(
    ("subsector", "multiplier", "blocks"),
    [
        (None, None, True),
        ("doppiaggio", None, False),
        (None, Decimal("1.30"), False),
    ],
)
def test_cinema_needs_the_subsector_only_for_the_banded_overtime_rate(
    subsector: str | None,
    multiplier: Decimal | None,
    blocks: bool,
) -> None:
    """Cinema art. 18: when the rate is unstated the sub-sector chooses the table."""
    event = OvertimeEvent(
        _DAY, Decimal(1), kind=OvertimeKind.WEEKDAY, multiplier=multiplier
    )
    issue = subsector_issue(
        _context("cinema-audiovisivi-industria", "4", event, subsector=subsector)
    )
    if not blocks:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "subsector_unknown"
    assert issue.fact == "subsector"
    assert issue.capability == "overtime"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert "priced with the first table" in issue.message


@pytest.mark.parametrize(
    ("sector", "daily", "notice"),
    [
        (None, None, True),
        ("ferrovie", None, False),
        (None, Decimal(30), False),
    ],
)
def test_railway_travel_without_a_subsector_uses_the_general_rule(
    sector: str | None,
    daily: Decimal | None,
    notice: bool,
) -> None:
    """ASSTRA: the road rule is the non-blocking fallback for an unstated sub-sector."""
    event = TravelAllowanceEvent(
        _DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(13),
        overnight=False,
        daily_amount=daily,
    )
    issue = travel_subsector_issue(
        _context("autoferrotranvieri-internavigatori", "140", event, subsector=sector)
    )
    if not notice:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "travel_subsector_default"
    assert issue.fact == "subsector"
    assert issue.capability == "travel_allowance"
    assert not issue.blocks
    assert issue.blocks is False
    assert issue.status is CalculationStatus.PROVISIONAL
    assert "(anav, ferrovie, navigazione)" in issue.message
    assert "priced with the general rule" in issue.message


def test_explicitly_empty_roles_do_not_trigger_the_travel_fallback_notice() -> None:
    """Commercio distinguishes nobody holding a transport role from unknown roles."""
    trip = TravelAllowanceEvent(
        _DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(14),
    )
    slug = "commercio-confcommercio"
    assert travel_role_issue(_context(slug, "4", trip, roles=frozenset())) is None


def test_sales_operator_diaria_is_agreed_outside_the_ccnl() -> None:
    """Commercio art. 183 excepts OV1 from the regular rule, but not level 4."""
    trip = TravelAllowanceEvent(
        _DAY, days=1, outside_municipality=True, meals_lodging="none"
    )
    slug = "commercio-confcommercio"
    issue = travel_subsector_issue(_context(slug, "OV1", trip))
    assert issue is not None
    assert issue.code == "travel_diaria_agreed"
    assert issue.fact is None
    assert issue.capability == "travel_allowance"
    assert issue.cause is IssueCause.CONDITION
    assert issue.status is CalculationStatus.PROVISIONAL
    assert not issue.blocks
    assert issue.blocks is False
    assert "leaves the diaria of the worker's level to an agreement" in issue.message
    assert issue.message.endswith("TravelAllowanceEvent.daily_amount")
    assert travel_subsector_issue(_context(slug, "4", trip)) is None


@pytest.mark.parametrize(
    ("roles", "expected_code"),
    [
        (frozenset({"operatore_vendita"}), "travel_diaria_agreed"),
        (frozenset(), None),
    ],
)
def test_chemical_industry_diaria_is_agreed_only_for_sales_operators(
    roles: frozenset[str], expected_code: str | None
) -> None:
    """The agreed diaria clause requires the sales role even at a covered level."""
    trip = TravelAllowanceEvent(
        _DAY, days=1, outside_municipality=True, meals_lodging="none"
    )
    ctx = _context(
        "chimica-farmaceutica-federchimica",
        "E4",
        trip,
        subsector="chimica",
        roles=roles,
    )
    issue = travel_subsector_issue(ctx)
    assert (issue.code if issue is not None else None) == expected_code


class _NoWorkRules(BundledKnowledgeRepository):
    """Supply the contract as a dataset without modelled work rules."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Load a contract with no modelled work rules.

        Returns:
            The bundled contract with the optional work rules left unset.
        """
        return super().load_ccnl(ccnl_id).model_copy(update={"work_rules": None})


@pytest.mark.parametrize("validator", [travel_role_issue, travel_subsector_issue])
def test_no_travel_issue_without_work_rules(
    validator: Callable[[RunContext], CalculationIssue | None],
) -> None:
    """Without work rules there is no contractual travel fallback to flag."""
    trip = TravelAllowanceEvent(
        _DAY, days=1, outside_municipality=True, meals_lodging="none"
    )
    ctx = _context("commercio-confcommercio", "4", trip, repository=_NoWorkRules())
    assert validator(ctx) is None


def test_textile_sector_can_leave_the_diaria_to_an_agreement() -> None:
    """The footwear section leaves the amount to agreement; chemicals has a clause."""
    slug = "tessile-moda-artigianato-confartigianato"
    trip = TravelAllowanceEvent(
        _DAY, days=1, outside_municipality=True, meals_lodging="both"
    )
    issue = travel_subsector_issue(_context(slug, "4", trip, subsector="calzaturiero"))
    assert issue is not None
    assert issue.code == "travel_diaria_agreed"
    assert not issue.blocks
    assert "the diaria of the employer's sector to an agreement" in issue.message
    assert (
        travel_subsector_issue(_context(slug, "4", trip, subsector="chimica")) is None
    )


def test_logistics_needs_the_craft_subsector_even_with_craft_inps_classification() -> (
    None
):
    """Logistica Sezione IV: the craft funds differ from those of the main section."""
    slug = "logistica-trasporto-confetra"
    craft = TaxSector.ARTIGIANATO
    issue = fund_subsector_issue(_context(slug, "3S", sector=craft))
    assert issue is not None
    assert issue.code == "fund_subsector_unknown"
    assert issue.fact == "subsector"
    assert issue.blocks
    assert "(ebna, sanarti)" in issue.message
    assert "the funds shown are those of the main sector" in issue.message
    assert (
        fund_subsector_issue(
            _context(slug, "3S", sector=craft, subsector="artigianato")
        )
        is None
    )
    assert (
        fund_subsector_issue(_context(slug, "3S", sector=TaxSector.INDUSTRIA)) is None
    )
