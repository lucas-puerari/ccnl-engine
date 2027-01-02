"""D.L. 112/2008 art. 71(1): first-ten-day cut of public accessory pay.

One March 2026 day, in EUR (round the full quota and the cut separately):
- Health, Art. 92: 87.60 - 103.29 / 26 = 83.63 (radiological risk);
  86.71 - 80.00 / 26 = 83.63 (judicial police);
  95.17 - 300.00 / 26 = 83.63 (bilingual, B2), the day being the sum of the
  rounded quotas 79.87 + 0.80 + 2.96 + 11.54.
- Nurse, Art. 92: (2,076.58 + 20.77 + 76.92 + 87.79 + 36.15) / 26
  = 88.40. Nursing and specific professional allowances remain basic.
- Local, Art. 74: 78.91 - 32.06 / 26 = 77.68 (compartment allowance).
- Central, Art. 46: 2,227.99 / 30 = 74.27 (tabular pay only).
- Local executive: (3,846.60 + 38.47) / 30 = 129.50 (no accessory).
- Central and education executives: (3,846.60 or 3,846.59 + 1,116.55
  + 38.47) / 30 = 166.72 (retain fixed position and the renewal advance).
- Health executives, Art. 60: including 1,804.70 director exclusivity,
  the rounded quota is 256.63 - 858.23 / 26 = 223.62;
  physician executive with fixed position/exclusivity: 343.49 - 33.01
  = 310.48. The direction allowance is accessory in both.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import IndividualElement
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from _pytest.mark.structures import ParameterSet

    from italian_payroll_engine.period.results import PeriodResult

_MONDAY = date(2026, 3, 2)
_HEALTH = "sanita-aran"


def _sum(result: PeriodResult, kind: str, event: int = 0) -> Decimal:
    """Select the postings for one event (including split segments).

    Returns:
        The total amount posted for the selected kind.
    """
    return sum(
        (
            i.amount
            for i in result.pay_items
            if i.kind == kind and f"_evt{event}_" in i.item_id
        ),
        Decimal(0),
    )


def _radiology(*episodes: SicknessEpisode) -> PeriodResult:
    """Use a health professional exposed to radiation.

    Returns:
        The March run with the specified certificates.
    """
    return commercio_run(
        *episodes,
        ccnl_id=_HEALTH,
        level_code="PROFESSIONISTI",
        roles=frozenset({"rischio_radiologico"}),
    )


def _case(
    agreement: str, level: str, roles: tuple[str, ...], full: str, basic: str
) -> ParameterSet:
    """Keep the census scenario id stable and tied to the agreement.

    Returns:
        The parameters and census mark for one scenario.
    """
    return pytest.param(
        agreement,
        level,
        roles,
        full,
        basic,
        id=f"{agreement}-{roles[0]}" if agreement == _HEALTH else agreement,
        marks=pytest.mark.census(agreement),
    )


@pytest.mark.parametrize(
    ("agreement", "level", "roles", "full", "basic"),
    [
        _case(_HEALTH, "PROFESSIONISTI", ("rischio_radiologico",), "87.60", "83.63"),
        _case(_HEALTH, "PROFESSIONISTI", ("polizia_giudiziaria",), "86.71", "83.63"),
        _case(_HEALTH, "PROFESSIONISTI", ("bilingual_regional_b2",), "95.17", "83.63"),
        _case(_HEALTH, "PROFESSIONISTI", ("infermiere",), "88.40", "88.40"),
        _case("funzioni-locali-aran", "ISTRUTTORI", (), "78.91", "77.68"),
        _case("funzioni-centrali-aran", "FUNZIONARI", (), "74.27", "74.27"),
        _case("dirigenza-funzioni-locali-aran", "DIRIGENTE", (), "129.50", "129.50"),
        _case(
            "dirigenza-funzioni-centrali-aran", "SECONDA_FASCIA", (), "166.72", "166.72"
        ),
        _case(
            "dirigenza-istruzione-ricerca-aran",
            "SECONDA_FASCIA",
            (),
            "166.72",
            "166.72",
        ),
        _case(
            "dirigenza-sanitaria-area-sanita-aran",
            "DIRIGENTE",
            ("direttore_sc",),
            "256.63",
            "223.62",
        ),
        _case(
            "dirigenza-sanitaria-medico-veterinaria-aran",
            "DIRIGENTE",
            ("direttore_sc", "incarico_sc_chirurgica"),
            "343.49",
            "310.48",
        ),
    ],
)
def test_only_documented_accessory_pay_is_cut(
    agreement: str, level: str, roles: tuple[str, ...], full: str, basic: str
) -> None:
    """Check the full quota and the actual replacement pay separately."""
    rules = load_ccnl(agreement).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.first_days_without_accessory_pay == 10
    result = commercio_run(
        SicknessEpisode("ordinary", _MONDAY, _MONDAY),
        ccnl_id=agreement,
        level_code=level,
        roles=frozenset(roles),
    )
    assert _sum(result, "absence_deduction") == Decimal(full)
    assert _sum(result, "sickness_item") == Decimal(basic)


@pytest.mark.census("sanita-aran")
@pytest.mark.parametrize(
    ("role", "full", "basic"),
    [
        ("rischio_radiologico", "788.39", "752.63"),
        ("polizia_giudiziaria", "780.33", "752.64"),
    ],
)
def test_ten_calendar_days_cut_nine_pay_units(role: str, full: str, basic: str) -> None:
    """The Sunday counts toward ten but is not a pay unit in this roster.

    Cut the accessory quota in two segments (3 and 6 units, divisor 26):
    radiological risk loses 11.92 + 23.84; judicial police loses 9.23 + 18.46.
    """
    result = commercio_run(
        SicknessEpisode("ordinary", _MONDAY, date(2026, 3, 11)),
        ccnl_id=_HEALTH,
        level_code="PROFESSIONISTI",
        roles=frozenset({role}),
    )
    assert _sum(result, "absence_deduction") == Decimal(full)
    assert _sum(result, "sickness_item") == Decimal(basic)


@pytest.mark.census("sanita-aran")
def test_relapse_shares_the_ten_days_but_a_new_illness_restarts_them() -> None:
    """The relapse pays two cut days plus two full days: 350.39 - 7.95.

    Eight calendar days first (seven pay units), then four linked days.
    Only the linked days at indices 9 and 10 lose 103.29 * 2 / 26 = 7.95.
    The later new illness loses 103.29 / 26 = 3.97 on its first day.
    """
    result = _radiology(
        SicknessEpisode("first", _MONDAY, date(2026, 3, 9)),
        SicknessEpisode(
            "linked", date(2026, 3, 10), date(2026, 3, 13), relapse_of="first"
        ),
        SicknessEpisode("new", date(2026, 3, 16), date(2026, 3, 16)),
    )
    assert _sum(result, "absence_deduction", 1) == Decimal("350.39")
    assert _sum(result, "sickness_item", 1) == Decimal("342.44")
    assert _sum(result, "sickness_item", 2) == Decimal("83.63")


@pytest.mark.census("sanita-aran")
def test_convalescence_keeps_accessory_but_the_next_ordinary_day_does_not() -> None:
    """One hospital plus two recovery days: 3 * 2,277.56 / 26 = 262.81.

    The fourth day takes the reconciled full quota remainder of 87.58
    (350.39 - 262.81), less 3.97, so total 346.42.
    """
    result = _radiology(
        SicknessEpisode(
            "hospital",
            _MONDAY,
            date(2026, 3, 5),
            hospital_stays=((_MONDAY, _MONDAY),),
            convalescence=((date(2026, 3, 3), date(2026, 3, 4)),),
        ),
    )
    assert _sum(result, "sickness_item") == Decimal("346.42")


@pytest.mark.census("sanita-aran")
@pytest.mark.parametrize(
    "episode",
    [
        SicknessEpisode("service", _MONDAY, _MONDAY, service_cause=True),
        SicknessEpisode("therapy", _MONDAY, _MONDAY, excluded_comporto_days=(_MONDAY,)),
    ],
)
def test_protected_first_day_keeps_fixed_accessory(episode: SicknessEpisode) -> None:
    """Qualified service cause or therapy keeps the whole EUR 87.60 quota."""
    assert _sum(_radiology(episode), "sickness_item") == Decimal("87.60")


@pytest.mark.census("sanita-aran")
@pytest.mark.parametrize(
    ("level", "roles", "withheld", "kept"),
    [
        ("PROFESSIONISTI", {"incarico_medio"}, "97.50", "92.50"),
        ("ELEVATA_QUALIFICAZIONE", set(), "146.71", "141.71"),
    ],
    ids=["medium", "elevated-qualification"],
)
def test_the_variable_part_of_the_assignment_is_accessory(
    level: str, roles: set[str], withheld: str, kept: str
) -> None:
    """2019-2021 Arts. 92 and 93 c. 1 b, PDF pp. 136-137: "di parte variabile".

    130.00 a month of variable part, 130 / 26 = 5.00 a day, is not due on an
    ordinary first day; the fixed part is fundamental pay and stays.
    Medium assignment: (2,076.58 + 20.77 + 307.69 + 130.00) / 26 = 97.50.
    Elevated qualification: (2,886.21 + 28.86 + 769.23 + 130.00) / 26, the sum
    of 111.01 + 1.11 + 29.59 + 5.00 = 146.71.
    """
    result = commercio_run(
        SicknessEpisode("ordinary", _MONDAY, _MONDAY),
        ccnl_id=_HEALTH,
        level_code=level,
        roles=frozenset(roles),
        individual_elements=(IndividualElement("assignment_variable", Decimal(130)),),
    )
    assert _sum(result, "absence_deduction") == Decimal(withheld)
    assert _sum(result, "sickness_item") == Decimal(kept)


@pytest.mark.parametrize(
    ("agreement", "level", "roles", "full", "basic"),
    [
        _case(
            "dirigenza-sanitaria-medico-veterinaria-aran",
            "DIRIGENTE",
            ("direttore_sc", "incarico_sc_chirurgica"),
            "353.49",
            "310.48",
        ),
        _case(
            "dirigenza-sanitaria-area-sanita-aran",
            "DIRIGENTE",
            ("direttore_sc", "incarico_sc_medica"),
            "326.72",
            "283.71",
        ),
    ],
)
def test_variable_position_supplied_by_caller_is_accessory(
    agreement: str, level: str, roles: tuple[str, ...], full: str, basic: str
) -> None:
    """Art. 60(1)(b), pp. 96-97: 260 / 26 = 10 is cut in the first ten days.

    Medical: 343.49 + 10 = 353.49. Health manager of a complex structure:
    3,846.60 + 38.47 + 124.19 + 1,562.46 + 1,804.70 + 858.23 = 8,234.65,
    so (8,234.65 + 260) / 26 = 326.72. Cut 858.23 / 26 = 33.01 for the
    direction and 10.00 for the variable position: 310.48 and 283.71.
    """
    result = commercio_run(
        SicknessEpisode("ordinary", _MONDAY, _MONDAY),
        ccnl_id=agreement,
        level_code=level,
        roles=frozenset(roles),
        individual_elements=(IndividualElement("posizione_variabile", Decimal(260)),),
    )
    assert _sum(result, "absence_deduction") == Decimal(full)
    assert _sum(result, "sickness_item") == Decimal(basic)
