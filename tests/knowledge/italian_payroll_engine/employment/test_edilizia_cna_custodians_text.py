"""Building crafts: the minimi of the custodi and of the workers paid with them.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF p. 33,
Art. 8 A: "custodi, guardiani, portinai, fattorini, uscieri ed inservienti [...] per i
quali valgono i minimi di paga base oraria di cui alla lettera b) della medesima
tabella": no signed text after 2004 prints the lettera b).
"""

from __future__ import annotations

import pytest

from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_ID = "edilizia-artigianato-cna/minimi_letter_b_custodians"
_FIRST = "edilizia-artigianato-cna 1 operaio"


def _held(worker: str) -> tuple[bool, bool]:
    result = building_payslip(worker, hours=173)
    stopped = any(b.detail == _ID for b in result.assurance.blockers)
    return result.is_payable, stopped


@pytest.mark.parametrize(
    "role",
    ["custode", "fattorino", "guardiano", "inserviente", "portinaio", "usciere"],
)
def test_the_minimi_of_the_custodians_are_not_held(role: str) -> None:
    """The run of one of them is not payable."""
    assert _held(f"{_FIRST} {role}") == (False, True)


@pytest.mark.parametrize("role", ["", " caposquadra"], ids=["none", "other"])
def test_the_run_of_another_operaio_is_not_held(role: str) -> None:
    """A plain level 1 is paid as level 1."""
    assert not _held(f"{_FIRST}{role}")[1]
