"""The fixed monthly pay of the Comparto Sanità, item by item, from the texts.

CCNL 2.11.2022 (sha256
c9f57cf60c3ae2cacbfea57dd856ba13d4e9d197a4bc1c58f9b3d37aa5785722, "A") and CCNL
27.10.2025 (sha256
44703973da37ba07c1c1455795c18e710a596de00a28d59bbc462662f678235d, "B"), PDF pages.

- Tabellare of a year over 12 (B Tabella 2a, p. 107);
- advance of 2025-2027, 0.60% of it from April 2025 and 1% from July (L. 207/2024
  art. 1 c. 128; B art. 2 c. 6, p. 7), 13 payments;
- professionisti: base assignment 1,000 / 13 = 76.92 (B arts. 22 c. 1 a and 23 c.
  8, pp. 30 and 35), or the fixed part of a medium, 4,000 / 13 = 307.69, or high
  one, 9,501 / 13 = 730.85;
- elevata qualificazione: fixed part of the position 10,000 / 13 = 769.23 (A art.
  26 c. 5, p. 39);
- qualification allowance (A Tabella K, p. 171), 13 payments;
- professionale specifica (A Tabella J, p. 171), a year over 12: nurse 433.82 / 12
  = 36.15, radiology technician 1,239.50 / 12 = 103.29; 12 payments;
- nursing or tutela del malato (B Tabelle 3 and 4, p. 108), 12 payments.

A nurse in March 2026: 2,076.58 + 20.77 + 76.92 + 36.15 + 87.79 = 2,298.21, all of
it in the common base; the 13th is 2,076.58 + 20.77 + 76.92.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.sanita_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("sanita-aran")

BASE = {
    "SUPPORTO": "1701.59",
    "OPERATORI": "1795.45",
    "ASSISTENTI": "1913.48",
    "PROFESSIONISTI": "2076.58",
    "ELEVATA_QUALIFICAZIONE": "2886.21",
}
ADVANCE = {
    "SUPPORTO": "17.02",
    "OPERATORI": "17.95",
    "ASSISTENTI": "19.13",
    "PROFESSIONISTI": "20.77",
    "ELEVATA_QUALIFICAZIONE": "28.86",
}


def _item(result: PeriodResult, code: str) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith(code)), Decimal(0)
    )


def _allowance(result: PeriodResult, code: str) -> Decimal:
    return _item(result, f"allowance_{code}_")


@pytest.mark.parametrize("level", sorted(BASE))
def test_the_tabellare_of_the_five_areas(level: str) -> None:
    """The month is the year of Tabella 2a over 12."""
    result = run(3, level=level, roles=frozenset())

    assert _item(result, "base_salary") == Decimal(BASE[level])


@pytest.mark.parametrize("level", sorted(ADVANCE))
def test_the_advance_of_the_renewal(level: str) -> None:
    """1% of the tabellare from July 2025, in the 13th too."""
    for result in (
        run(3, level=level, roles=frozenset()),
        run(12, level=level, roles=frozenset(), thirteenth=True),
    ):
        paid = _allowance(result, "ANTICIPAZIONE_2025_2027")
        assert paid == Decimal(ADVANCE[level])


def test_a_nurse_item_by_item() -> None:
    """March 2026 and the 13th of a nurse with the base assignment.

    2,298.21 x .80 x .061 = 112.15 to INPS, rather than a 170.24
    employer-held accrual (2,298.21 / 13.5).
    """
    month = run(3)
    extra = run(12, thirteenth=True)
    fixed = Decimal("2076.58") + Decimal("20.77") + Decimal("76.92")

    assert gross_before_public_tfr(month) == Decimal("2298.21")
    assert gross_before_public_tfr(month) == fixed + Decimal("36.15") + Decimal("87.79")
    assert _item(month, "tfr_") == 0
    parts = {p.name: p.amount for p in month.contribution_breakdown.components}
    assert parts["tfr_employer"] == Decimal("112.15")
    assert gross_before_public_tfr(extra) == fixed


@pytest.mark.parametrize(
    ("level", "role", "month", "in_thirteenth"),
    [
        pytest.param("PROFESSIONISTI", None, "76.92", "76.92", id="base"),
        pytest.param("PROFESSIONISTI", "incarico_medio", "307.69", "307.69", id="mid"),
        pytest.param(
            "PROFESSIONISTI", "incarico_elevato", "730.85", "730.85", id="high"
        ),
        pytest.param("ASSISTENTI", None, "0", "0", id="assistenti-none"),
        pytest.param("ASSISTENTI", "incarico_base", "71.54", "71.54", id="assistenti"),
        pytest.param(
            "ASSISTENTI", "incarico_medio", "138.46", "138.46", id="assistenti-mid"
        ),
        pytest.param(
            "ASSISTENTI", "incarico_elevato", "230.77", "230.77", id="assistenti-high"
        ),
        pytest.param("OPERATORI", "incarico_base", "53.85", "53.85", id="operatori"),
        pytest.param(
            "OPERATORI", "incarico_medio", "115.38", "115.38", id="operatori-mid"
        ),
        pytest.param(
            "OPERATORI", "incarico_elevato", "153.85", "153.85", id="operatori-high"
        ),
    ],
)
def test_the_function_allowance(
    level: str, role: str | None, month: str, in_thirteenth: str
) -> None:
    """The amount of the year over 13; the professionisti have one always."""
    roles = frozenset() if role is None else frozenset({role})
    regular = run(3, level=level, roles=roles)
    extra = run(12, level=level, roles=roles, thirteenth=True)

    assert _allowance(regular, "IND_FUNZIONE") == Decimal(month)
    assert _allowance(extra, "IND_FUNZIONE") == Decimal(in_thirteenth)


@pytest.mark.parametrize(
    ("role", "expected"),
    [
        pytest.param(None, "769.23", id="position"),
        pytest.param("senza_incarico_di_posizione", "0", id="on-probation"),
    ],
)
def test_the_fixed_part_of_the_position(role: str | None, expected: str) -> None:
    """10,000 a year over 13, once the position is given."""
    roles = frozenset() if role is None else frozenset({role})
    result = run(3, level="ELEVATA_QUALIFICAZIONE", roles=roles)

    assert _allowance(result, "IND_POSIZIONE") == Decimal(expected)


@pytest.mark.parametrize(
    ("level", "expected"),
    [("ASSISTENTI", "71.53"), ("OPERATORI", "9.55"), ("SUPPORTO", "9.55")],
    ids=["assistenti", "operatori", "supporto"],
)
def test_the_qualification_allowance(level: str, expected: str) -> None:
    """Tabella K, 13 payments."""
    regular = run(3, level=level, roles=frozenset())
    extra = run(12, level=level, roles=frozenset(), thirteenth=True)

    code = "IND_QUALIFICAZIONE_PROFESSIONALE"
    assert _allowance(regular, code) == Decimal(expected)
    assert _allowance(extra, code) == Decimal(expected)


@pytest.mark.parametrize(
    ("level", "role", "expected"),
    [
        pytest.param("PROFESSIONISTI", "infermiere", "36.15", id="nurse"),
        pytest.param("PROFESSIONISTI", "ostetrica", "36.15", id="midwife"),
        pytest.param("PROFESSIONISTI", "assistente_sanitario", "36.15", id="health"),
        pytest.param("PROFESSIONISTI", "tecnico_radiologia", "103.29", id="radiology"),
        pytest.param("PROFESSIONISTI", "fisioterapista", "0", id="not-listed"),
        pytest.param("ELEVATA_QUALIFICAZIONE", "infermiere", "36.15", id="eq-nurse"),
        pytest.param("ASSISTENTI", "infermiere", "63.70", id="general-nurse-senior"),
        pytest.param("OPERATORI", "infermiere", "63.70", id="general-nurse"),
        pytest.param("ASSISTENTI", "puericultrice", "53.37", id="childcare-senior"),
        pytest.param("OPERATORI", "puericultrice", "53.37", id="childcare"),
        pytest.param("ASSISTENTI", "massaggiatore_senior", "43.04", id="masseur-sr"),
        pytest.param("OPERATORI", "massaggiatore", "43.04", id="masseur"),
        pytest.param(
            "ASSISTENTI", "operatore_tecnico_coordinatore", "40.28", id="coordinator"
        ),
        pytest.param("SUPPORTO", "coadiutore_amministrativo", "33.57", id="clerk"),
        pytest.param("SUPPORTO", "operatore_tecnico", "33.57", id="technical"),
        pytest.param(
            "SUPPORTO", "operatore_tecnico_addetto_assistenza", "33.57", id="ota"
        ),
        pytest.param("SUPPORTO", "ausiliario_specializzato", "23.24", id="auxiliary"),
    ],
)
def test_the_specific_allowance(level: str, role: str, expected: str) -> None:
    """Tabella J over 12, out of the 13th (B art. 60 c. 2, p. 88)."""
    regular = run(3, level=level, roles=frozenset({role}))
    extra = run(12, level=level, roles=frozenset({role}), thirteenth=True)

    assert _allowance(regular, "IND_PROFESSIONALE_SPECIFICA") == Decimal(expected)
    assert _allowance(extra, "IND_PROFESSIONALE_SPECIFICA") == 0


@pytest.mark.parametrize(
    ("level", "role", "nursing", "tutela"),
    [
        pytest.param("PROFESSIONISTI", "infermiere", "87.79", "0", id="nurse"),
        pytest.param("ASSISTENTI", "puericultrice", "78.27", "0", id="childcare-sr"),
        pytest.param("OPERATORI", "infermiere", "73.41", "0", id="general-nurse"),
        pytest.param("OPERATORI", "puericultrice", "73.41", "0", id="childcare"),
        pytest.param(
            "PROFESSIONISTI", "tecnico_radiologia", "0", "51.97", id="radiology"
        ),
        pytest.param(
            "PROFESSIONISTI", "assistente_sanitario", "0", "51.97", id="health"
        ),
        pytest.param("PROFESSIONISTI", "ostetrica", "0", "87.79", id="midwife"),
        pytest.param("OPERATORI", "oss", "0", "43.51", id="oss"),
        pytest.param(
            "ELEVATA_QUALIFICAZIONE", "infermiere", "87.79", "0", id="eq-nurse"
        ),
    ],
)
def test_the_nursing_and_tutela_allowances(
    level: str, role: str, nursing: str, tutela: str
) -> None:
    """Tabelle 3 and 4 from 2025, one or the other."""
    result = run(3, level=level, roles=frozenset({role}))

    assert _allowance(result, "IND_SPECIFICITA_INFERMIERISTICA") == Decimal(nursing)
    assert _allowance(result, "IND_TUTELA_MALATO") == Decimal(tutela)


@pytest.mark.parametrize(
    ("roles", "code", "expected"),
    [
        pytest.param(
            {"infermiere", "rischio_radiologico"},
            "IND_RISCHIO_RADIOLOGICO",
            "103.29",
            id="radiation",
        ),
        pytest.param(
            {"tecnico_radiologia", "rischio_radiologico"},
            "IND_RISCHIO_RADIOLOGICO",
            "0",
            id="radiation-technician",
        ),
        pytest.param(
            {"professionista_tutela_malato", "polizia_giudiziaria"},
            "IND_POLIZIA_GIUDIZIARIA",
            "80.00",
            id="police",
        ),
    ],
)
def test_the_accessory_allowances(roles: set[str], code: str, expected: str) -> None:
    """A arts. 109 and 111 (pp. 152-153): 12 payments, out of the TFR base."""
    result = run(3, roles=frozenset(roles))
    without = run(
        3, roles=frozenset(roles - {"rischio_radiologico", "polizia_giudiziaria"})
    )

    assert _allowance(result, code) == Decimal(expected)
    assert _item(result, "tfr_") == _item(without, "tfr_")
    assert _allowance(run(12, roles=frozenset(roles), thirteenth=True), code) == 0


def test_a_part_timer_has_the_base_assignment_in_proportion() -> None:
    """Half time (B art. 22 c. 3, pp. 30-31): 76.92 / 2 = 38.46."""
    assert _allowance(run(3, week=(18, 36)), "IND_FUNZIONE") == Decimal("38.46")


def test_unstated_roles_leave_the_net_incomplete() -> None:
    """The base assignment is paid, and the run asks for the roles."""
    result = run(3, roles=None)

    assert _allowance(result, "IND_FUNZIONE") == Decimal("76.92")
    assert "roles_unknown" in {issue.code for issue in result.issues}
