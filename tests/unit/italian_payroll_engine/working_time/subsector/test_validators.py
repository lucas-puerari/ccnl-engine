"""The sub-sectors a CCNL holds, those that left it and any other."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from italian_payroll_engine.agreement.metadata.models import OtherSubsector
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.subsector.validators import check_subsector

_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_META = SimpleNamespace(
    ccnl_id="hotels",
    other_subsectors=(
        OtherSubsector(subsectors=("travel",), ccnl_id="agencies", provenance=_SOURCE),
        OtherSubsector(subsectors=("bar", "sea"), ccnl_id="bars", provenance=_SOURCE),
    ),
)
_KNOWN = frozenset({"open_air", "beach"})


@pytest.mark.parametrize("subsector", [None, "open_air", "beach"])
def test_a_subsector_of_the_ccnl_or_none_passes(subsector: str | None) -> None:
    """No sub-sector is the main one."""
    check_subsector(_META, subsector, _KNOWN)  # type: ignore[arg-type]


_LEFT = (
    "EmployerProfile.subsector 'sea' is not a sub-sector of hotels; a business "
    "that stands alone in it is under the CCNL bars, one annexed to an employer "
    "of this CCNL states none"
)
_UNKNOWN = (
    "EmployerProfile.subsector 'mines' is not a sub-sector of hotels; "
    "expected one of ['beach', 'open_air']"
)


@pytest.mark.parametrize(
    ("subsector", "message"),
    [("sea", _LEFT), ("mines", _UNKNOWN)],
    ids=["left", "unknown"],
)
def test_any_other_is_refused(subsector: str, message: str) -> None:
    """One that left the CCNL is refused with the CCNL that governs it."""
    with pytest.raises(InvalidInputError) as refused:
        check_subsector(_META, subsector, _KNOWN)  # type: ignore[arg-type]

    assert str(refused.value) == message
    assert refused.value.field == "EmployerProfile.subsector"
    assert refused.value.feature == "employer_facts"
