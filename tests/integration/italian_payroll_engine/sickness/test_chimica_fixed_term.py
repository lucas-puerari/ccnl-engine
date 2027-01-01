"""Chimica: the sickness of a fixed-term contract by its planned length.

Art. 40 B-C: a contract of a planned length up to 9 months keeps the job 60
days and pays 30 in full, 30 at half; the length is
``FixedTerm.planned_months``.  The CCNL scales the contract: no notice of
an unscaled fixed-term treatment.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
)
from italian_payroll_engine.sickness.cumulation.handlers import FIXED_TERM
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_HIRED = date(2026, 1, 1)
_EPISODE = SicknessEpisode("S1", date(2026, 3, 2), date(2026, 3, 20))


def _codes(contract: FixedTerm | Permanent) -> set[str]:
    employment = Employment(
        ccnl_id="chimica-farmaceutica-federchimica",
        level_code="D1",
        seniority=new_hire(),
        employment_period=EmploymentPeriod(_HIRED),
        pension_fund=NoPensionFund(),
        contract_type=contract,
    )
    result = regular_period(
        ccnl_id="chimica-farmaceutica-federchimica",
        level_code="D1",
        month=3,
        employment=employment,
        events=(_EPISODE,),
    )
    return {issue.code for issue in result.issues}


def test_a_stated_length_is_scaled() -> None:
    """Nine months planned: the band of the contract, no notice."""
    contract = FixedTerm(
        renewals=0, naspi_exclusion=NaspiExclusion.NONE, planned_months=9
    )
    assert FIXED_TERM not in _codes(contract)


def test_an_unstated_length_is_a_missing_fact() -> None:
    """Without the planned length the sick days cannot be paid."""
    contract = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)
    with pytest.raises(MissingRequiredFactError, match="planned_months"):
        _codes(contract)
