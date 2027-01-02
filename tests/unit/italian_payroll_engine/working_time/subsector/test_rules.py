"""The levels that exist only for one sub-sector of the employer."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.category_months.rules import subsector_months
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.subsector.models import SubsectorRules
from italian_payroll_engine.working_time.subsector.rules import (
    _with_levels,
    _with_sector_rules,
    _work_subsectors,
    subsectors_of,
    with_subsector,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_PMI = load_ccnl("tessile-pmi-uniontessile")
_ART = load_ccnl("tessile-moda-artigianato-confartigianato")


def test_the_subsectors_of_the_levels_are_accepted() -> None:
    """The sub-sectors of the levels join those of the pay tables."""
    assert subsectors_of(_PMI) == {
        "calzature",
        "pelli_cuoio",
        "occhiali",
        "giocattoli",
        "penne",
    }
    assert subsectors_of(_ART) == {
        "calzaturiero",
        "ceramica",
        "chimica",
        "concia",
        "lavorazioni_a_mano",
        "occhialeria",
        "pulitintolavanderie",
        "tessile_abbigliamento",
        "vetro",
    }


def test_the_subsector_of_a_reduced_share_is_accepted() -> None:
    """Fondo Est names the school canteens for their part time alone."""
    canteens = load_ccnl("pubblici-esercizi-fipe-angem-ristorazione-collettiva")

    assert subsectors_of(canteens) == {"ristorazione_scolastica"}


@pytest.mark.census("metalmeccanico-confapi")
def test_the_subsectors_of_the_extra_permits_are_accepted() -> None:
    """Confapi art. 21 gives 8 hours to ten sub-sectors; art. 24 is the steel."""
    confapi = load_ccnl("metalmeccanico-confapi")
    assert confapi.work_rules is not None
    assert confapi.work_rules.leave_rules is not None
    (permits,) = confapi.work_rules.leave_rules.permits
    named = {code for extra in permits.extra_hours for code in extra.subsectors}

    assert len(named - {"steel"}) == 10
    assert subsectors_of(confapi) == {*named, "steel", "general"}

    left_out = permits.model_copy(
        update={
            "annual_hours": permits.annual_hours[:1],
            "extra_hours": tuple(
                e for e in permits.extra_hours if e.excluded_subsectors
            ),
        }
    )
    leave = confapi.work_rules.leave_rules.model_copy(update={"permits": (left_out,)})
    rules = confapi.work_rules.model_copy(
        update={"leave_rules": leave, "subsector_rules": {}}
    )
    only = confapi.model_copy(update={"work_rules": rules})
    assert subsectors_of(only) == {"steel"}


def test_the_subsectors_of_the_funds_are_accepted() -> None:
    """The funds of one sub-sector and those that leave it out both name it."""
    logistica = load_ccnl("logistica-trasporto-confetra")
    funds = logistica.parameters.health_funds
    named = {f.code for f in funds if f.subsectors}
    left_out = {f.code for f in funds if f.excluded_subsectors}

    assert (named, left_out) == ({"ebna", "sanarti"}, {"sanilog", "ebilog"})
    assert subsectors_of(logistica) == {"artigianato", "cooperazione_soci"}
    for kept in (named, left_out):
        only = logistica.model_copy(
            update={
                "parameters": logistica.parameters.model_copy(
                    update={"health_funds": [f for f in funds if f.code in kept]}
                )
            }
        )
        assert subsectors_of(only) == {"artigianato", "cooperazione_soci"}


@pytest.mark.parametrize(
    ("subsector", "codes"),
    [
        (None, ["1", "2", "3", "4", "5", "6", "6S"]),
        ("chimica", ["1", "2", "3", "4", "5", "5s", "6", "6S", "7"]),
        (
            "ceramica",
            ["1", "2", "3", "4", "5", "6", "6S", "G", "F", "E", "D", "C", "B", "A"],
        ),
    ],
)
def test_a_run_keeps_the_levels_of_its_subsector(
    subsector: str | None, codes: list[str]
) -> None:
    """The levels of another sub-sector are dropped from the run."""
    level = {None: "4", "chimica": "5s", "ceramica": "A"}[subsector]
    ccnl, unknown = with_subsector(_ART, subsector, None, level_code=level)
    assert [lv.code for lv in ccnl.levels] == codes
    assert not unknown


def test_a_subsector_level_is_paid_the_table_of_the_stated_subsector() -> None:
    """4s from January 2026: giocattoli 2,042.84, occhiali 2,066.31."""
    for subsector, value in (("giocattoli", "2042.84"), ("occhiali", "2066.31")):
        ccnl, _ = with_subsector(_PMI, subsector, None, level_code="4s")
        assert ccnl.level_by_code("4s").base_salary.periods[2].value == Decimal(value)


def test_a_subsector_level_without_a_subsector_names_the_employer_field() -> None:
    """4s needs EmployerProfile.subsector."""
    with pytest.raises(
        InvalidInputError, match="exists only for the sub-sectors"
    ) as exc:
        with_subsector(_PMI, None, None, level_code="4s")
    assert exc.value.field == "EmployerProfile.subsector"
    assert exc.value.feature == "employer_facts"


def test_a_subsector_level_of_another_subsector_names_the_level_field() -> None:
    """The ceramica level A is no level of a chimica employer."""
    with pytest.raises(InvalidInputError, match="not for 'chimica'") as exc:
        with_subsector(_ART, "chimica", None, level_code="A")
    assert exc.value.field == "Employment.level_code"
    assert exc.value.feature == "employer_facts"


def test_an_unknown_level_is_left_to_the_level_lookup() -> None:
    """A code no level has is not checked here."""
    ccnl, _ = with_subsector(_PMI, "calzature", None, level_code="99")
    assert "4s" not in {lv.code for lv in ccnl.levels}


def test_without_subsector_levels_the_ccnl_is_unchanged() -> None:
    """No sub-sector level and no table of the run: the same CCNL."""
    tabacco = load_ccnl("tabacco-apti")
    assert with_subsector(tabacco, None, None, level_code="4A") == (tabacco, False)


def _works(ccnl: CCNL) -> dict[str, Decimal | None]:
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    return {
        b.work.value: b.rate.periods[0].value
        for b in rules.time_supplements.supplement_bands
    }


def test_a_run_of_no_subsector_is_of_the_main_sector() -> None:
    """Tessile-moda artigianato has rules of its own: no chimica band, not unknown.

    Night 33% (art. 43 p. 77) and teams 1.05% (art. 46 p. 80), not 30% and 3%.
    """
    ccnl, unknown = with_subsector(_ART, None, None, level_code="4")
    works = _works(ccnl)
    assert not unknown
    assert works.get("night_holiday") == Decimal("0.50")
    assert works.get("night") == Decimal("0.33")
    assert works.get("day_shift") == Decimal("0.0105")


@pytest.mark.parametrize(
    ("subsector", "night"), [("chimica", "0.30"), ("ceramica", "0.30")]
)
def test_a_run_of_a_subsector_takes_its_bands(subsector: str, night: str) -> None:
    """Art. 43: each sector its own night work."""
    level = "5s" if subsector == "chimica" else "A"
    ccnl, unknown = with_subsector(_ART, subsector, None, level_code=level)
    assert not unknown
    assert _works(ccnl)["night"] == Decimal(night)


def test_without_a_main_sector_the_first_subsector_prices_the_run() -> None:
    """Alimentari has bands of its sub-sectors only: unknown, the first one."""
    ccnl, unknown = with_subsector(
        load_ccnl("alimentari-federalimentare"), None, None, level_code="3"
    )
    assert unknown
    assert ccnl.work_rules is not None


@pytest.mark.parametrize(
    ("subsector", "months"), [("lubrificanti", "14"), ("abrasivi", "13"), (None, "13")]
)
def test_a_sub_sector_pays_its_own_monthly_payments(
    subsector: str | None, months: str
) -> None:
    """Chimica Capitolo XIV art. 21: the Lubrificanti e GPL pay fourteen months."""
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    level = "D" if subsector == "lubrificanti" else "D1"
    found, _ = with_subsector(
        ccnl, subsector, WorkerCategory.IMPIEGATO, level_code=level
    )
    as_of = date(2026, 3, 1)

    assert found.parameters.additional_months.value_at(as_of) == Decimal(months)
    assert subsector_months(ccnl, subsector).parameters.additional_months.value_at(
        as_of
    ) == Decimal(months)


def test_a_level_the_table_of_the_subsector_leaves_out_is_refused() -> None:
    """The message names the level, the CCNL, the sub-sector and its levels."""
    level = next(lv for lv in _ART.levels if lv.absent_subsectors)
    absent = level.absent_subsectors[0]
    own = [lv.code for lv in _ART.levels if absent in lv.subsectors]
    assert own

    with pytest.raises(InvalidInputError) as exc:
        with_subsector(_ART, absent, None, level_code=level.code)

    assert str(exc.value) == (
        f"level {level.code!r} of {_ART.meta.ccnl_id} is not in the table "
        f"of the sub-sector {absent!r}, whose levels are {own}"
    )
    assert exc.value.field == "Employment.level_code"
    assert exc.value.feature == "employer_facts"


def test_an_unknown_subsector_is_an_employer_fact() -> None:
    """A code the CCNL does not name is refused on the employer's field."""
    with pytest.raises(InvalidInputError, match="expected one of") as exc:
        with_subsector(_PMI, "vini", None)

    assert exc.value.field == "EmployerProfile.subsector"
    assert exc.value.feature == "employer_facts"


@pytest.mark.parametrize("mode", ["no_supplements", "no_lower", "lower"])
def test_work_subsectors_reads_the_lower_role_week(mode: str) -> None:
    """The lower-week clause can name the only work sub-sector."""
    work = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert work is not None
    supplements = work.time_supplements
    assert supplements is not None
    week = supplements.role_week
    assert week is not None
    work = type(work)(
        time_supplements=None
        if mode == "no_supplements"
        else supplements.model_copy(
            update={
                "overtime_bands": (),
                "supplement_bands": (),
                "role_week": week
                if mode == "lower"
                else week.model_copy(update={"lower": None}),
            },
        )
    )
    assert _work_subsectors(work) == ({"concia"} if mode == "lower" else set())


@pytest.mark.parametrize("key", [None, "", "craft"])
def test_sector_rules_select_overrides_and_keep_identity_without_them(
    key: str | None,
) -> None:
    """Use named or default overrides and keep identity when none matches."""
    work = _ART.work_rules
    assert work is not None
    default = key is not None and not key
    own = _ART.parameters.seniority_increments_by_subsector["chimica"]
    months = _ART.parameters.additional_months.model_copy(
        update={
            "periods": (
                _ART.parameters.additional_months.periods[-1].model_copy(
                    update={"value": Decimal(14)}
                ),
            )
        }
    )
    ccnl = _ART.model_copy(
        update={
            "apprenticeship": (),
            "parameters": _ART.parameters.model_copy(
                update={
                    "seniority_increments_by_subsector": {key: own}
                    if key is not None
                    else {},
                }
            ),
            "work_rules": work.model_copy(
                update={
                    "subsector_rules": {
                        "": SubsectorRules(additional_months=months),
                    }
                    if default
                    else {}
                }
            ),
        }
    )
    found = _with_sector_rules(ccnl, key or None, None)
    if key is None:
        assert found is ccnl
    else:
        assert found.parameters.seniority_increments.amount_by_level["6"].value_at(
            date(2026, 3, 10)
        ) == Decimal("17.04")
        if default:
            assert found.parameters.additional_months.periods[-1].value == Decimal(14)


def test_subsectors_of_includes_metadata_without_work_rules() -> None:
    """The main code and the codes set apart exist even without pricing rules."""
    ccnl = load_ccnl("chimica-affini-pmi-unionchimica").model_copy(
        update={"work_rules": None}
    )
    assert subsectors_of(ccnl) == {"chimica", "concia"}


@pytest.mark.parametrize("work_rules", [False, True])
def test_with_subsector_keeps_ccnl_without_time_supplements(work_rules: bool) -> None:
    """Both absent work rules and an empty work section are no-ops."""
    work = _ART.work_rules
    assert work is not None
    ccnl = _ART.model_copy(
        update={
            "work_rules": type(work)() if work_rules else None,
            "apprenticeship": (),
            "levels": (_ART.level_by_code("4"),),
        }
    )
    found, unknown = with_subsector(ccnl, None, None)
    assert found is ccnl
    assert unknown is False


@pytest.mark.parametrize(("sector", "amount"), [(None, "2000"), ("craft", "2200")])
def test_with_levels_preserves_default_and_selects_sector_table(
    sector: str | None, amount: str
) -> None:
    """Select the 2200 table only for craft, otherwise keep the 2000 table."""
    level = _ART.level_by_code("4")
    period = level.base_salary.periods[-1]
    plain = level.base_salary.model_copy(
        update={"periods": (period.model_copy(update={"value": Decimal(2000)}),)}
    )
    craft = plain.model_copy(
        update={"periods": (period.model_copy(update={"value": Decimal(2200)}),)}
    )
    level = level.model_copy(
        update={"base_salary": plain, "base_salary_by_subsector": {"craft": craft}}
    )
    ccnl = _ART.model_copy(update={"levels": (level,)})
    result = _with_levels(ccnl, sector)
    assert result.level_by_code("4").base_salary.value_at(period.valid_from) == Decimal(
        amount
    )
    if sector is None:
        assert result is ccnl
