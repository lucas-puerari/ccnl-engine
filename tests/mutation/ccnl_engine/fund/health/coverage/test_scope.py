"""The employers and the contracts a contractual fund is for."""

from __future__ import annotations

from typing import Literal

import pytest

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.agreement.facade import TaxSector
from ccnl_engine.fund.health.coverage.models import FundScope
from ccnl_engine.inputs import Apprentice, Permanent


class _Fund(FundScope):
    rate_base: Literal["minimum", "listed_pay"] = "minimum"
    excludes_probation: bool = False


def _employer(
    sector: TaxSector | None = None,
    *,
    legacy: bool | None = None,
    subsector: str | None = None,
) -> EmployerProfile:
    return EmployerProfile(
        headcount=Headcount(20),
        inps_sector=sector,
        legacy_section_applicable=legacy,
        subsector=subsector,
    )


def test_a_fund_without_limits_is_for_everyone() -> None:
    """Any sector, section and contract."""
    fund = _Fund()

    assert fund.in_scope(_employer(), Permanent())
    assert fund.in_scope(
        _employer(TaxSector.INDUSTRIA, legacy=True, subsector="a"), Apprentice(1)
    )


def test_the_sector_must_be_stated_and_be_one_of_the_fund() -> None:
    """An unstated sector owes none."""
    fund = _Fund(inps_sectors=frozenset({TaxSector.TERZIARIO}))

    assert fund.in_scope(_employer(TaxSector.TERZIARIO), Permanent())
    assert not fund.in_scope(_employer(TaxSector.INDUSTRIA), Permanent())
    assert not fund.in_scope(_employer(), Permanent())


def test_the_legacy_section_is_left_out_when_stated() -> None:
    """An unstated section is the main one."""
    fund = _Fund(legacy_section_excluded=True)

    assert not fund.in_scope(_employer(legacy=True), Permanent())
    assert fund.in_scope(_employer(legacy=False), Permanent())
    assert fund.in_scope(_employer(), Permanent())


def test_the_apprentices_are_left_out_alone() -> None:
    """A permanent worker stays."""
    fund = _Fund(apprentices_excluded=True)

    assert not fund.in_scope(_employer(), Apprentice(1))
    assert fund.in_scope(_employer(), Permanent())


def test_the_subsectors_still_hold() -> None:
    """The limit of the sub-sectors is one of the scope."""
    fund = _Fund(excluded_subsectors=frozenset({"a"}))

    assert not fund.in_scope(_employer(subsector="a"), Permanent())
    assert fund.in_scope(_employer(subsector="b"), Permanent())


def test_a_scope_that_does_not_hold_together_is_refused() -> None:
    """The unlisted allowances need the listed pay, the arrears the probation."""
    codes = frozenset({"EDR"})

    with pytest.raises(ValueError, match="needs a rate_base of listed_pay"):
        _Fund(unlisted_allowances=codes)
    with pytest.raises(ValueError, match="probation_arrears needs excludes_probation"):
        _Fund(probation_arrears=True)
    listed = _Fund(unlisted_allowances=codes, rate_base="listed_pay")
    assert listed.unlisted_allowances == codes
    assert _Fund(probation_arrears=True, excludes_probation=True).probation_arrears
