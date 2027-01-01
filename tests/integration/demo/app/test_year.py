"""The demo computes a whole competence year and shows what it computed."""

from __future__ import annotations

import importlib.util
import json
import sys
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    import types

_APP_PY = Path(__file__).resolve().parents[4] / "demo" / "app.py"
_STANDARD = {
    "ccnl": "metalmeccanico-federmeccanica",
    "level": "C1",
    "contract": "permanent",
    "headcount": 200,
    "seniority_months": 0,
}
_COMMERCIO = {
    "ccnl": "commercio-confcommercio",
    "level": "4",
    "contract": "permanent",
    "headcount": 50,
}


@pytest.fixture(scope="module")
def demo_app() -> types.ModuleType:
    """Load demo/app.py without adding demo/ to sys.path permanently.

    Returns:
        The loaded demo app module.
    """
    spec = importlib.util.spec_from_file_location("_test_demo_app_year", _APP_PY)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["_test_demo_app_year"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def _in_2026(demo_app: types.ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """Compute 2026 whatever the current year, for what is true of 2026 alone."""
    monkeypatch.setattr(demo_app, "_DEFAULT_YEAR", 2026)


def _year(demo_app: types.ModuleType, **params: object) -> dict[str, Any]:
    payload: dict[str, Any] = json.loads(demo_app.compute_salary(json.dumps(params)))
    assert "error" not in payload, payload
    return payload


def test_annual_figures_are_the_sum_of_the_runs(demo_app: types.ModuleType) -> None:
    """Net and employer cost reconcile with the gross and the year's ledger.

    The annual gross is not a month times the number of monthly payments.
    """
    year = _year(demo_app, **_STANDARD)
    accounts = year["accounts"]

    assert year["runs"] == 13
    assert year["annual_gross"] != pytest.approx(year["monthly_gross"] * year["runs"])
    assert year["annual_net"] == pytest.approx(
        year["annual_gross"]
        - accounts["employee_contributions"]
        - accounts["bilateral_fund_employee"]
        - accounts["pension_fund_employee"]
        - accounts["ordinary_tax"]
        - accounts["surtax"]
        + accounts["credits"],
        abs=0.01,
    )
    assert year["annual_employer_cost"] == pytest.approx(
        year["annual_gross"]
        + accounts["employer_contributions"]
        + accounts["non_cash_benefits"]
        + accounts["bilateral_fund_employer"]
        + accounts["pension_fund_employer"]
        + accounts["tfr_accrual"],
        abs=0.01,
    )
    assert year["net_average"] == pytest.approx(year["annual_net"] / 13)


def test_irpef_figures_come_from_the_engine(demo_app: types.ModuleType) -> None:
    """The taxable income and the IRPEF of the breakdown are not placeholders."""
    year = _year(demo_app, **_STANDARD)
    irpef = year["irpef"]

    assert irpef["taxable_income"] > 0
    assert irpef["irpef_gross"] - irpef["work_deduction"] - irpef[
        "ulteriore_detrazione"
    ] == pytest.approx(year["accounts"]["ordinary_tax"], abs=0.01)


def test_part_time_scales_the_pay(demo_app: types.ModuleType) -> None:
    """60% of full time pays 60% of the monthly gross."""
    full = _year(demo_app, **_COMMERCIO)
    part = _year(demo_app, **_COMMERCIO, part_time_pct=60)

    assert part["monthly_gross"] == pytest.approx(full["monthly_gross"] * 0.6, abs=0.05)


def test_part_time_keeps_decimal_hours(demo_app: types.ModuleType) -> None:
    """75% of a 38-hour week is 28.5 hours: the pay and the summary keep it."""
    full = _year(demo_app, **_COMMERCIO, full_time_hours=38)
    part = _year(demo_app, **_COMMERCIO, full_time_hours=38, part_time_pct=75)
    code = json.loads(
        demo_app.scenario_snippet(
            json.dumps({**_COMMERCIO, "full_time_hours": 38, "part_time_pct": 75})
        )
    )["code"]

    assert (part["part_time_pct"], part["weekly_hours"]) == (75, "28.5")
    assert part["monthly_gross"] == pytest.approx(
        full["monthly_gross"] * 0.75, abs=0.05
    )
    assert 'weekly_hours=WeeklyHours(Decimal("28.5"))' in code
    assert 'full_time_weekly_hours=WeeklyHours(Decimal("38"))' in code


def test_stated_seniority_adds_increments(demo_app: types.ModuleType) -> None:
    """Months of service enter the pay and clear the missing seniority fact."""
    unknown = _year(demo_app, **_COMMERCIO)
    stated = _year(demo_app, **_COMMERCIO, seniority_months=72)

    assert stated["monthly_gross"] > unknown["monthly_gross"]
    assert {"category": "seniority"}.items() <= stated["trace"][1].items()
    details = {b["detail"] for b in unknown["blockers"] if b["code"] == "missing_fact"}
    assert "seniority" in details
    assert "seniority" not in {
        b["detail"] for b in stated["blockers"] if b["code"] == "missing_fact"
    }


def test_trace_adds_up_to_the_monthly_gross(demo_app: types.ModuleType) -> None:
    """The earnings of the reference month sum to its gross."""
    year = _year(demo_app, **_COMMERCIO, seniority_months=72)
    *earnings, gross = year["trace"]

    assert gross == {"category": "gross", "code": "", "amount": year["monthly_gross"]}
    assert sum(step["amount"] for step in earnings) == pytest.approx(gross["amount"])


@pytest.mark.parametrize(
    ("params", "readiness"),
    [
        (_STANDARD, "ai_verified"),
        (_COMMERCIO, "ai_verified"),
        ({**_COMMERCIO, "ccnl": "concia-unic", "level": "D2"}, "draft"),
        (
            {
                **_COMMERCIO,
                "ccnl": "fiori-recisi-ancef",
                "level": "1",
            },
            "draft",
        ),
    ],
)
def test_readiness_is_the_ruleset_used(
    demo_app: types.ModuleType,
    params: dict[str, object],
    readiness: str,
) -> None:
    """The reliability message reads the CCNL ruleset of the run."""
    ruleset = _year(demo_app, **params)["ruleset"]

    assert ruleset == {"readiness": readiness}


def test_sources_link_only_public_addresses(demo_app: types.ModuleType) -> None:
    """A source without an HTTP address has no link."""
    for ccnl, level in (
        ("sistemazioni-idraulico-forestali-operai", None),
        ("sistemazioni-idraulico-forestali-impiegati", None),
    ):
        level_code = level or json.loads(demo_app.load_ccnl_levels(ccnl))[0]["code"]
        sources = _year(
            demo_app, ccnl=ccnl, level=level_code, contract="permanent", headcount=10
        )["sources"]
        assert sources
        assert all(
            s["url"] is None or s["url"].startswith(("http://", "https://"))
            for s in sources
        )
        assert any(s["url"] is None for s in sources)


@pytest.mark.parametrize(
    "params",
    [
        {**_STANDARD, "contract": "freelance"},
        {**_STANDARD, "level": "ZZ"},
        {**_STANDARD, "ccnl": "no-such-ccnl"},
    ],
)
def test_an_invalid_scenario_returns_an_error(
    demo_app: types.ModuleType, params: dict[str, object]
) -> None:
    """compute_salary never raises across the Pyodide boundary."""
    result = json.loads(demo_app.compute_salary(json.dumps(params)))
    if params["contract"] == "freelance":
        assert result == {"error_code": "unsupported_contract"}
    else:
        assert "error" in result


def test_apprentice_tracks_of_a_level(demo_app: types.ModuleType) -> None:
    """Metalmeccanico C1 has two tracks: the scenario must name one."""
    tracks = json.loads(
        demo_app.load_level_tracks("metalmeccanico-federmeccanica", "C1")
    )
    apprentice = {**_STANDARD, "contract": "apprentice", "apprentice_months": 18}

    assert {t["name"] for t in tracks} == {
        "professionalizzante_36",
        "professionalizzante_30",
    }
    assert not any(t["named"] for t in tracks)
    assert "error" in json.loads(demo_app.compute_salary(json.dumps(apprentice)))
    assert _year(demo_app, **apprentice, track="professionalizzante_36")["runs"] == 13


def test_a_comune_names_its_region(demo_app: types.ModuleType) -> None:
    """Alghero lies in Sardegna: the form proposes it with the comune."""
    comuni = {c["code"]: c for c in json.loads(demo_app.list_comuni())}

    assert comuni["A192"]["region"] == "IT-88"
    assert comuni["F205"]["region"] == "IT-25"


def test_the_place_of_work_selects_the_territorial_elements(
    demo_app: types.ModuleType,
) -> None:
    """Panificazione A1S: Vicenza adds ERT and E.R.R., Firenze and none do not."""
    base = {
        "ccnl": "panificazione-artigianato-confartigianato",
        "level": "A1S",
        "contract": "permanent",
        "headcount": 10,
    }
    territory = json.loads(
        demo_app.load_ccnl_territory("panificazione-artigianato-confartigianato")
    )
    vicenza = _year(demo_app, **base, work_province="IT-VI")
    firenze = _year(demo_app, **base, work_province="IT-FI")
    unknown = _year(demo_app, **base)

    assert "IT-VI" in territory["provinces"]
    assert territory["every_province"] is False
    assert vicenza["monthly_gross"] > firenze["monthly_gross"]
    assert firenze["monthly_gross"] == unknown["monthly_gross"]
    assert (vicenza["territorial_notice"], firenze["territorial_notice"]) == (
        None,
        None,
    )
    assert "ert_veneto" in unknown["territorial_notice"]
    assert {p["code"] for p in json.loads(demo_app.list_provinces())} >= {
        "IT-VI",
        "IT-FI",
    }
    assert (
        json.loads(demo_app.load_ccnl_territory("commercio-confcommercio"))["family"]
        is None
    )


@pytest.mark.usefixtures("_in_2026")
def test_levels_follow_the_months_in_force(demo_app: types.ModuleType) -> None:
    """Pelli level 1 ceased before 2026; Vigilanza F is in force in January."""
    pelli = json.loads(
        demo_app.load_ccnl_levels("pelli-cuoio-industria-assopellettieri")
    )
    vigilanza = {
        lv["code"]: lv["months"]
        for lv in json.loads(demo_app.load_ccnl_levels("vigilanza-privata-federdat-sf"))
    }

    assert "1" not in {lv["code"] for lv in pelli}
    assert 1 in vigilanza["F"]
    assert 12 not in vigilanza["F"]


@pytest.mark.usefixtures("_in_2026")
def test_a_level_ceasing_in_the_year_names_its_months(
    demo_app: types.ModuleType,
) -> None:
    """A year of Vigilanza F reaches December, where F is no longer in force."""
    payload = json.loads(
        demo_app.compute_salary(
            json.dumps({
                "ccnl": "vigilanza-privata-federdat-sf",
                "level": "F",
                "contract": "permanent",
                "headcount": 50,
            })
        )
    )

    assert 12 in payload["level_months_out_of_force"]
    assert 1 not in payload["level_months_out_of_force"]
    assert "non è in vigore nei mesi" in payload["error"]


@pytest.mark.parametrize("level", ["L2", "L3", "L4"])
def test_a_track_to_name_is_asked_for_even_alone(
    demo_app: types.ModuleType, level: str
) -> None:
    """AGIDAE L2-L4: the only track must be named; once named, the year runs."""
    tracks = json.loads(demo_app.load_level_tracks("scuole-private-agidae", level))
    apprentice = {
        **_STANDARD,
        "ccnl": "scuole-private-agidae",
        "level": level,
        "contract": "apprentice",
        "apprentice_months": 0,
        "headcount": 50,
    }

    assert tracks == [{"name": "area_prima_ata_36", "named": True}]
    assert "error" in json.loads(demo_app.compute_salary(json.dumps(apprentice)))
    named = json.loads(
        demo_app.compute_salary(
            json.dumps({**apprentice, "track": "area_prima_ata_36"})
        )
    )
    assert "error" not in named


def test_a_level_names_the_category_it_fixes(demo_app: types.ModuleType) -> None:
    """Acconciatura level 4 is operaio: the form shows it and offers no other."""
    levels = {
        lv["code"]: lv
        for lv in json.loads(
            demo_app.load_ccnl_levels("acconciatura-estetica-confartigianato")
        )
    }
    assert levels["4"]["category"] == "operaio"
    open_level = json.loads(demo_app.load_ccnl_levels("metalmeccanico-federmeccanica"))
    assert {lv["code"]: lv["category"] for lv in open_level}["C1"] is None


def test_the_tracks_of_a_level_reserved_to_a_subsector(
    demo_app: types.ModuleType,
) -> None:
    """Tessile artigianato 5s is reserved to chimica and vetro.

    Its tracks are read in the sub-sector chosen, not in the ordinary
    classification, where the level is not.
    """
    ccnl = "tessile-moda-artigianato-confartigianato"
    level = next(
        lv for lv in json.loads(demo_app.load_ccnl_levels(ccnl)) if lv["code"] == "5s"
    )
    assert level["subsectors"] == ["chimica", "vetro"]
    assert json.loads(demo_app.load_level_tracks(ccnl, "5s")) == []
    tracks = json.loads(demo_app.load_level_tracks(ccnl, "5s", "chimica"))
    assert {t["name"] for t in tracks} >= {"gruppo_1_chimica"}
    assert any(t["named"] for t in tracks)


def test_a_part_time_percentage_with_a_decimal(demo_app: types.ModuleType) -> None:
    """62.5% of 40 hours is 25 hours, with no rounding to a whole percentage."""
    result = _year(demo_app, **{**_STANDARD, "part_time_pct": 62.5})
    assert Decimal(result["weekly_hours"]) == Decimal(25)


def test_the_trace_of_a_month_that_settles_leave_adds_up(
    demo_app: types.ModuleType,
) -> None:
    """Logistica viaggiante pays unused leave in December, in its own step."""
    *steps, gross = _year(
        demo_app,
        ccnl="logistica-trasporto-confetra-viaggiante",
        level="L110",
        contract="permanent",
        headcount=50,
    )["trace"]

    assert "other" in {step["category"] for step in steps}
    assert sum(step["amount"] for step in steps) == pytest.approx(gross["amount"])


def test_the_surtax_of_the_year_is_due_in_the_next(
    demo_app: types.ModuleType,
) -> None:
    """The residence gives the surtax to withhold; the net of the year keeps it."""
    unknown = _year(demo_app, **_STANDARD)
    region = _year(demo_app, **_STANDARD, regione="IT-25")
    milano = _year(demo_app, **_STANDARD, regione="IT-25", comune="F205")

    assert unknown["surtax_due"] == {"regional": None, "municipal": None}
    assert region["surtax_due"]["regional"] > 0
    assert region["surtax_due"]["municipal"] is None
    assert milano["surtax_due"]["municipal"] > 0
    assert milano["annual_net"] == unknown["annual_net"]


@pytest.mark.usefixtures("_in_2026")
def test_an_exempt_worker_owes_no_municipal_surtax(
    demo_app: types.ModuleType,
) -> None:
    """Roma exempts a low income: zero is known, not missing."""
    due = _year(
        demo_app, **_COMMERCIO, part_time_pct=60, regione="IT-62", comune="H501"
    )["surtax_due"]

    assert due["municipal"] == 0
    assert due["regional"] > 0


def test_a_source_is_listed_once_and_by_name(demo_app: types.ModuleType) -> None:
    """Metalmeccanico cites one PDF twice, once titled by its address."""
    sources = _year(demo_app, **_STANDARD)["sources"]
    urls = [s["url"] for s in sources]

    assert len(urls) == len(set(urls))
    assert not any(s["title"].startswith("http") for s in sources)


@pytest.mark.parametrize(
    ("ccnl", "household", "hours"),
    [
        ("metalmeccanico-federmeccanica", False, 40),
        ("lavoro-domestico-non-convivente", True, 40),
        ("lavoro-domestico-convivente-orario-ridotto", True, 30),
    ],
)
def test_the_form_follows_the_ccnl(
    demo_app: types.ModuleType, ccnl: str, household: bool, hours: int
) -> None:
    """A family is asked no size; the week proposed is one the CCNL pays."""
    assert json.loads(demo_app.load_ccnl_form(ccnl)) == {
        "household": household,
        "full_time_hours": hours,
    }
    level = json.loads(demo_app.load_ccnl_levels(ccnl))[0]["code"]
    year = _year(
        demo_app,
        ccnl=ccnl,
        level=level,
        contract="permanent",
        headcount=1,
        full_time_hours=hours,
    )
    assert year["annual_net"] > 0


def test_a_source_titled_by_its_address_is_named_by_file(
    demo_app: types.ModuleType,
) -> None:
    """The file and the site, or the site when the address ends there."""
    assert (
        demo_app._file_name("https://www.site.it/a/CCNL%202026.pdf")
        == "CCNL 2026.pdf (site.it)"
    )
    assert demo_app._file_name("https://www.site.it/") == "site.it"


@pytest.mark.usefixtures("_in_2026")
def test_a_year_with_months_not_computed_names_them(
    demo_app: types.ModuleType,
) -> None:
    """The pay tables of the Tecnologi start in March: the totals are partial."""
    partial = _year(
        demo_app,
        ccnl="universita-tecnologi-aran",
        level="TECNOLOGO",
        contract="permanent",
        headcount=50,
    )
    whole = _year(demo_app, **_STANDARD)

    assert partial["months_not_computed"] == [1, 2]
    assert partial["runs"] == 11
    assert whole["months_not_computed"] == []
