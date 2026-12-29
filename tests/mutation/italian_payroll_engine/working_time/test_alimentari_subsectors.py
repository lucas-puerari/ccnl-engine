"""The overtime tables of the Alimentari, by sub-sector and category (Art. 31).

FLAI text of the CCNL 2023-2027, PDF pp. 87-90 (sha256
11792ad3df71999684bae85fea8aaf1e3d492d477043eecc78545b5f41db842c): the
day, weekday night and holiday overtime above 40 hours of each table,
the operai column apart from the impiegati one.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.models import WorkKind
from italian_payroll_engine.working_time.subsector.rules import with_subsector

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.working_time.models import OvertimeBand

_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_CCNL = load_ccnl("alimentari-federalimentare")
#: Tables printing "lavoro effettuato il sabato o il sesto giorno".
_SATURDAY = {"birra_malto": "0.50", "avicoli": "0.65"}


def _rates(subsector: str, category: WorkerCategory) -> dict[WorkKind, Decimal]:
    ccnl, unknown = with_subsector(_CCNL, subsector, category)
    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    found: dict[WorkKind, Decimal] = {}
    for band in supplements.overtime_bands:
        value = band.rate.periods[-1].value
        assert value is not None
        if band.shift_workers:
            continue
        for kind in band.applies_to_kinds:
            assert kind not in found, band.code
            found[kind] = value
    return found


@pytest.mark.parametrize(
    ("subsector", "category", "day", "night", "holiday", "night_holiday"),
    [
        # No festivo notturno row: the greater of holiday and night (Art. 31).
        ("carni", _OPERAIO, "0.45", "0.50", "0.60", "0.60"),
        ("carni", _IMPIEGATO, "0.45", "0.50", "0.60", "0.60"),
        ("vini_liquori", _OPERAIO, "0.45", "0.50", "0.60", "0.60"),
        # Row 9 of the impiegati column: 100%.
        ("vini_liquori", _IMPIEGATO, "0.45", "0.70", "0.90", "1.00"),
        # Row 8, 30%, absorbed by the 45% holiday overtime.
        ("bevande_gassate", _OPERAIO, "0.45", "0.40", "0.45", "0.45"),
        ("molitoria_pastificazione", _IMPIEGATO, "0.45", "0.65", "0.90", "1.00"),
        ("conserve_ittiche", _OPERAIO, "0.45", "0.45", "0.50", "0.50"),
        ("avicoli", _IMPIEGATO, "0.45", "0.65", "0.90", "1.00"),
    ],
)
def test_the_rates_of_the_table_and_column(
    subsector: str,
    category: WorkerCategory,
    day: str,
    night: str,
    holiday: str,
    night_holiday: str,
) -> None:
    """One rate a kind: rows 1, 6 (or the night overtime row), 3, festivo notturno."""
    assert _rates(subsector, category) == {
        WorkKind.WEEKDAY: Decimal(day),
        WorkKind.NIGHT: Decimal(night),
        WorkKind.HOLIDAY: Decimal(holiday),
        WorkKind.NIGHT_HOLIDAY: Decimal(night_holiday),
    }


@pytest.mark.parametrize(
    ("subsector", "category", "kind", "rate"),
    [
        ("birra_malto", _IMPIEGATO, WorkKind.NIGHT, "1.00"),
        ("distillatori", _OPERAIO, WorkKind.WEEKDAY, "0.60"),
        ("distillatori", _IMPIEGATO, WorkKind.WEEKDAY, "0.60"),
    ],
)
def test_the_turnisti_rows(
    subsector: str, category: WorkerCategory, kind: WorkKind, rate: str
) -> None:
    """Birra row 9 (turnisti after a night shift), distillatori row 7 (a turni)."""
    ccnl, _ = with_subsector(_CCNL, subsector, category)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    (band,) = (
        b
        for b in ccnl.work_rules.time_supplements.overtime_bands
        if b.shift_workers and kind in b.applies_to_kinds
    )
    assert band.rate.periods[-1].value == Decimal(rate)


def test_a_dash_leaves_the_rate_to_the_caller() -> None:
    """Distillatori: no night overtime for the impiegati ('-')."""
    assert WorkKind.NIGHT not in _rates("distillatori", _IMPIEGATO)


def test_an_unstated_sub_sector_is_priced_with_the_first_table() -> None:
    """The bands of carni, the first table, are kept; the fact is missing."""
    ccnl, unknown = with_subsector(_CCNL, None, _OPERAIO)

    assert unknown
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    bands = ccnl.work_rules.time_supplements.overtime_bands
    assert {b.code for b in bands} == {
        "OT_DIURNO",
        "OT_NOTTURNO",
        "OT_FESTIVO",
        "OT_FESTIVO_NOTTURNO",
    }


def test_a_sub_sector_of_another_ccnl_is_refused() -> None:
    """Only the codes the bands name are accepted."""
    with pytest.raises(InvalidInputError, match=r"EmployerProfile\.subsector"):
        with_subsector(_CCNL, "tessile", _OPERAIO)


def test_a_ccnl_without_sub_sectors_is_unchanged() -> None:
    """Tabacco names none: the CCNL comes back as it is."""
    tabacco = load_ccnl("tabacco-apti")
    assert with_subsector(tabacco, None, _IMPIEGATO) == (tabacco, False)


def test_a_table_by_category_is_left_out_without_the_category() -> None:
    """Vini-liquori pays operai and impiegati apart: only the common rows stay."""
    ccnl, unknown = with_subsector(_CCNL, "vini_liquori", None)

    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    assert all(not b.categories for b in supplements.overtime_bands)
    assert all(not b.categories for b in supplements.supplement_bands)


def _with_bands(*bands: OvertimeBand) -> CCNL:
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    supplements = rules.time_supplements.model_copy(
        update={"overtime_bands": bands, "supplement_bands": ()}
    )
    work = rules.model_copy(update={"time_supplements": supplements})
    # Isolate the synthetic overtime bands from unrelated award-only subsectors.
    parameters = _CCNL.parameters.model_copy(update={"loyalty_premium": None})
    return _CCNL.model_copy(update={"work_rules": work, "parameters": parameters})


def _band(code: str, **update: object) -> OvertimeBand:
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    (first, *_) = rules.time_supplements.overtime_bands
    return first.model_copy(update={"code": code, **update})


def test_bands_by_category_alone_need_no_sub_sector() -> None:
    """Categories without sub-sectors: the category decides, nothing missing."""
    ccnl = _with_bands(
        _band("OT_O", subsectors=(), categories=(_OPERAIO,)),
        _band("OT_I", subsectors=(), categories=(_IMPIEGATO,)),
    )
    kept, unknown = with_subsector(ccnl, None, _IMPIEGATO)

    assert not unknown
    assert kept.work_rules is not None
    assert kept.work_rules.time_supplements is not None
    assert [b.code for b in kept.work_rules.time_supplements.overtime_bands] == ["OT_I"]


def test_the_first_sub_sector_named_prices_an_unstated_one() -> None:
    """The first code of the first band, not a later one of the same band."""
    ccnl = _with_bands(
        _band("OT_A", subsectors=("alfa", "beta")),
        _band("OT_B", subsectors=("beta",), applies_to_kinds=(WorkKind.NIGHT,)),
    )
    kept, unknown = with_subsector(ccnl, None, _OPERAIO)

    assert unknown
    assert kept.work_rules is not None
    assert kept.work_rules.time_supplements is not None
    assert [b.code for b in kept.work_rules.time_supplements.overtime_bands] == ["OT_A"]


def test_the_error_names_its_field() -> None:
    """The input error points at the field to state."""
    with pytest.raises(InvalidInputError) as raised:
        with_subsector(_CCNL, "tessile", _OPERAIO)

    assert raised.value.field == "EmployerProfile.subsector"
    assert raised.value.feature == "employer_facts"


def _supplements(subsector: str, category: WorkerCategory) -> dict[str, Decimal]:
    ccnl, _ = with_subsector(_CCNL, subsector, category)
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    found: dict[str, Decimal] = {}
    for band in supplements.supplement_bands:
        value = band.rate.periods[-1].value
        assert value is not None
        assert band.work.value not in found, band.code
        found[band.work.value] = value
    return found


@pytest.mark.parametrize(
    ("subsector", "category", "rest", "holiday", "night", "shift", "night_holiday"),
    [
        ("carni", _OPERAIO, "0.50", "0.50", "0.40", "0.30", "0.50"),
        ("vini_liquori", _IMPIEGATO, "0.65", "0.65", "0.50", "0.225", "0.65"),
        ("bevande_gassate", _OPERAIO, "0.40", "0.40", "0.30", "0.21", None),
        ("bevande_gassate", _IMPIEGATO, "0.60", "0.60", "0.45", "0.18", None),
        ("distillatori", _OPERAIO, "0.55", "0.50", "0.55", "0.15", None),
        ("risiera", _IMPIEGATO, "0.56", "0.65", "0.45", "0.165", None),
        ("conserve_ittiche", _OPERAIO, "0.40", "0.40", "0.35", "0.21", None),
        ("avicoli", _IMPIEGATO, "0.65", "0.65", "0.50", "0.30", "0.50"),
    ],
)
def test_the_ordinary_hour_premiums_of_the_table_and_column(
    subsector: str,
    category: WorkerCategory,
    rest: str,
    holiday: str,
    night: str,
    shift: str,
    night_holiday: str | None,
) -> None:
    """Rows 2, 4, 5, night shift (2009 rate), Sunday 10%, night holiday."""
    expected = {
        "rest_day": Decimal(rest),
        "holiday": Decimal(holiday),
        "night": Decimal(night),
        "night_shift": Decimal(shift),
        "sunday": Decimal("0.10"),
    }
    if night_holiday is not None:
        expected["night_holiday"] = Decimal(night_holiday)
    if subsector in _SATURDAY:
        expected["saturday_sixth_day"] = Decimal(_SATURDAY[subsector])
    assert _supplements(subsector, category) == expected


def test_a_ccnl_without_sub_sectors_keeps_its_supplement_bands() -> None:
    """Without a stated sector, the chemical supplement bands stay unchanged."""
    chimica = load_ccnl("chimica-farmaceutica-federchimica")
    ccnl, unknown = with_subsector(chimica, None, _OPERAIO)

    assert ccnl.work_rules is not None
    assert chimica.work_rules is not None
    assert ccnl.work_rules.time_supplements == chimica.work_rules.time_supplements
    assert not unknown
