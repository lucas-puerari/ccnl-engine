"""The sub-sectors a CCNL holds, those that left it and any other."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.metadata.models import OtherSubsector
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.subsector.validators import (
    check_section_role,
    check_subsector,
    own_levels_text,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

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


_OIL = SimpleNamespace(section_role="oil_role")
_RULES = {"poultry": SimpleNamespace(section_role=None), "oil": _OIL}


def _ccnl(rules: object = _RULES) -> CCNL:
    return cast(
        "CCNL",
        SimpleNamespace(
            meta=SimpleNamespace(ccnl_id="food"),
            work_rules=None
            if rules is None
            else SimpleNamespace(subsector_rules=rules),
            levels=(
                SimpleNamespace(code="1", subsectors=()),
                SimpleNamespace(code="OL1", subsectors=("oil",)),
                SimpleNamespace(code="OL2", subsectors=("oil",)),
            ),
        ),
    )


@pytest.mark.parametrize(
    ("subsector", "text"),
    [("oil", ", whose levels are ['OL1', 'OL2']"), ("poultry", ""), (None, "")],
)
def test_the_levels_of_a_subsector_end_a_message(
    subsector: str | None, text: str
) -> None:
    """Only the levels that exist in it alone are named."""
    assert own_levels_text(_ccnl(), subsector) == text


@pytest.mark.parametrize("subsector", [None, "poultry"])
def test_a_section_role_needs_its_subsector(subsector: str | None) -> None:
    """The general scale is never paid to a worker of the section."""
    with pytest.raises(InvalidInputError) as refused:
        check_section_role(
            _ccnl(), subsector, frozenset({"oil_role", "driver"}), higher_duties=False
        )

    assert str(refused.value) == (
        "the role 'oil_role' of food is of the sub-sector 'oil', whose levels are "
        f"['OL1', 'OL2']: state EmployerProfile.subsector 'oil', not {subsector!r}"
    )
    assert refused.value.field == "EmployerProfile.subsector"
    assert refused.value.feature == "employer_facts"


@pytest.mark.parametrize("roles", [None, frozenset[str](), frozenset({"driver"})])
def test_higher_duties_of_a_section_need_its_role(roles: frozenset[str] | None) -> None:
    """The role selects the clause of the section."""
    with pytest.raises(InvalidInputError) as refused:
        check_section_role(_ccnl(), "oil", roles, higher_duties=True)

    assert str(refused.value) == (
        "the higher duties of the sub-sector 'oil' have a clause of their own: state "
        "the role 'oil_role' in Employment.roles"
    )
    assert refused.value.field == "Employment.roles"
    assert refused.value.feature == "higher_duties"


@pytest.mark.parametrize(
    ("subsector", "roles", "higher_duties"),
    [
        ("oil", {"oil_role"}, True),
        ("oil", {"oil_role"}, False),
        ("oil", set(), False),
        ("poultry", {"driver"}, True),
        (None, set(), True),
    ],
)
def test_a_role_and_a_subsector_that_go_together_pass(
    subsector: str | None, roles: set[str], higher_duties: bool
) -> None:
    """So does a worker of another sub-sector, with its own roles."""
    check_section_role(
        _ccnl(), subsector, frozenset(roles), higher_duties=higher_duties
    )


def test_an_agreement_without_work_rules_has_no_section_role() -> None:
    """Nothing is checked."""
    check_section_role(_ccnl(None), None, frozenset({"oil_role"}), higher_duties=True)
