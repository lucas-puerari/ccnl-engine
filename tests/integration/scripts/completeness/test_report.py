"""The completeness report: per CCNL gaps, census rows and the strict gate."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.census.models import Census
from italian_payroll_engine.agreement.validity.models import ValidityWindow
from italian_payroll_engine.catalog.loaders import list_contracts, load_ccnl
from italian_payroll_engine.limitation.loaders import load_engine_limitations
from italian_payroll_engine.limitation.models import (
    LimitationStatus,
    ModelLimitation,
    MonetaryImpact,
)
from italian_payroll_engine.limitation.search.models import SearchedDocument
from scripts.completeness import report
from scripts.completeness.page import render
from scripts.provenance.evidence.check import snapshot
from scripts.provenance.rules import PayableRule

if TYPE_CHECKING:
    from pathlib import Path

_TEST = "tests/integration/scripts/completeness/test_report.py"
_COMPLETE = report.CcnlCompleteness(
    ccnl_id="x",
    family="commercio",
    readiness="draft",
    census_rows=3,
    open_rows=(),
    census_errors=(),
    weak_rules=0,
    shared_weak_rules=0,
    limitations=(),
    outside_input=(),
    capabilities=(),
)


def _rule(file: str, path: str, status: str) -> PayableRule:
    return PayableRule(file, path, ("base_salary",), status)


def test_weak_rules_are_split_by_the_ccnls_that_read_them() -> None:
    """A CCNL file, a yearly sector file and a common file."""
    weak = report.weakness([
        _rule("agreement/anas.json", "levels[0]", "assumed"),
        _rule("agreement/anas.json", "levels[1]", "verified"),
        _rule("contribution/2027/industria.json", "ivs", "missing"),
        _rule("sector/2027/industria.json", "tfr", "assumed"),
        _rule("irpef/work_deduction/2027.json", "minimum", "assumed"),
    ])

    assert weak.by_ccnl == {"anas": 1}
    assert weak.by_sector == {"industria": 2}
    assert weak.common == 1
    assert "agreement/anas.json#levels[0]" in weak.ids
    assert "agreement/anas.json#levels[1]" not in weak.ids


def test_the_weak_rules_of_a_provincial_table_belong_to_its_family() -> None:
    """A missing element of a table is no weak rule of every CCNL."""
    weak = report.weakness([
        _rule("territorial/edilizia-industria/roma.json", "elements[0:its]", "missing"),
        _rule(
            "territorial/edilizia-industria/milano.json", "elements[0:its]", "verified"
        ),
    ])

    assert weak.by_family == {"edilizia-industria": 1}
    assert weak.common == 0


@pytest.mark.census("*")
def test_a_ccnl_with_nothing_open_is_complete() -> None:
    """A census and no open item: complete."""
    assert _COMPLETE.complete
    assert _COMPLETE.gaps == ()


@pytest.mark.parametrize(
    ("change", "gap"),
    [
        ({"census_rows": None}, "censimento mancante"),
        ({"open_rows": ("a", "b")}, "2 requisiti aperti"),
        ({"census_errors": ("a: no rule r",)}, "1 errore del censimento"),
        ({"weak_rules": 1}, "1 regola debole"),
        ({"shared_weak_rules": 3}, "3 regole condivise deboli"),
        ({"limitations": ("x/a",)}, "1 limite economico"),
        ({"outside_input": ("x/a", "x/b")}, "2 limiti `outside_input`"),
        ({"capabilities": ("inail",)}, "1 funzione non nativa"),
        ({"capabilities": ("inail", "una_tantum")}, "2 funzioni non native"),
    ],
)
def test_each_open_item_is_a_gap(change: dict[str, object], gap: str) -> None:
    """Every kind of open item makes the CCNL incomplete, with its reason."""
    row = replace(_COMPLETE, **change)  # type: ignore[arg-type]

    assert not row.complete
    assert row.gaps == (gap,)


def _census(*rows: dict[str, object]) -> Census:
    return Census.model_validate({
        "schema_version": 1,
        "ccnl_id": "x",
        "requirements": rows,
    })


def _row(row_id: str, **fields: object) -> dict[str, object]:
    return {
        "id": row_id,
        "institute": "sickness",
        "variant": "all",
        "source": {"document_id": "d", "section": "art. 1"},
        "state": "implemented",
        "scenarios": [f"{_TEST}::test_a_ccnl_with_nothing_open_is_complete"],
        **fields,
    }


_EVIDENCE = report.Evidence(
    weakness=report.Weakness(frozenset({"f.json#weak"}), {}, {}, 0),
    rules=frozenset({"f.json#weak", "f.json#strong"}),
    limitations=frozenset({"x/open", "x/closed"}),
    open_limitations=frozenset({"x/open"}),
    collected=frozenset({f"{_TEST}::test_a_ccnl_with_nothing_open_is_complete"}),
)


def test_a_row_is_open_until_its_rule_and_links_are_closed() -> None:
    """Origin, state, scenarios, linked limitations and linked rules decide."""
    census = _census(
        _row("a_done", links={"limitations": ["x/closed"], "rules": ["f.json#strong"]}),
        _row("b_absent", state="absent", remediation="Model it."),
        _row("c_untested", scenarios=[]),
        _row("d_open_limitation", links={"limitations": ["x/open"]}),
        _row("e_weak_rule", links={"rules": ["f.json#weak"]}),
        _row("f_not_applicable", state="not_applicable", scenarios=[]),
        _row(
            "g_seeded",
            origin="seeded",
            source=None,
            remediation="Model it.",
        ),
    )

    open_rows, errors = report.census_state(census, _EVIDENCE)

    assert open_rows == (
        "b_absent",
        "c_untested",
        "d_open_limitation",
        "e_weak_rule",
        "g_seeded",
    )
    assert errors == ()


def test_a_name_the_bundle_does_not_hold_is_an_error() -> None:
    """A scenario, limitation or rule that does not exist is reported."""
    census = _census(
        _row(
            "a",
            scenarios=[f"{_TEST}::test_gone", "reference_case:gone#base_salary"],
            links={"limitations": ["x/gone"], "rules": ["f.json#gone"]},
        )
    )

    _, errors = report.census_state(census, _EVIDENCE)

    assert errors == (
        f"a: no collected test {_TEST}::test_gone",
        "a: no reference case reference_case:gone#base_salary",
        "a: no limitation x/gone",
        "a: no rule f.json#gone",
    )


def test_a_reference_case_is_checked_against_the_census_ccnl() -> None:
    """A case of another CCNL verifies no row of this census."""
    case = "reference_case:concia-unic_b1_2026#base_salary"

    _, errors = report.census_state(_census(_row("a", scenarios=[case])), _EVIDENCE)

    assert errors == (f"a: reference case {case} runs concia-unic, not x",)


def _check_totals(built: report.Report) -> None:
    """Compare the weak rules and the open limitations: each counted once."""
    evidence = snapshot()

    pending = sum(len(evidence.weak_rules.get(path, {})) for path in built.pending)
    every = [lim for s in list_contracts() for lim in load_ccnl(s.ccnl_id).limitations]
    covered = len(report.covered_rules((*load_engine_limitations(), *every)))
    weak = sum(map(len, evidence.weak_rules.values()))
    assert built.weak_rules + pending + covered == weak
    before = sum(
        1
        for lim in (*load_engine_limitations(), *every)
        if report.before_window(lim) and lim.status is LimitationStatus.OPEN
    )
    opened = sum(map(len, evidence.open_limitations.values()))
    assert built.open_limitations + before == opened
    assert len(built.rows) == 137
    assert built.census_errors == ()


_TODAY = date(2026, 11, 16)
_COMPLETE_CCNLS = [
    "acconciatura-estetica-confartigianato",
    "afam-aran",
    "agenti-immobiliari-fiaip",
    "agenzie-marittime-i481",
    "agenzie-viaggio-fiavet",
    "alimentari-federalimentare",
    "alimentari-pmi-unionalimentari",
    "alimentaristi-cooperative-e016",
    "anas",
    "assicurazioni-ania",
    "attivita-minerarie-assorisorse",
    "autoferrotranvieri-internavigatori",
    "autorimesse-ic35",
    "autoscuole-unasca",
    "autostrade-trafori",
    "aziende-termali-federterme",
    "bancari-abi",
    "bcc-credito-cooperativo",
    "calzaturiero-assocalzaturifici",
    "carta-cartone-assocarta",
    "ced-assoced",
    "cemento-calce-gesso-industria",
    "ceramica-industria-confindustria",
    "ceramica-sanitaria-stoviglieria-confindustria",
    "chimica-affini-pmi-unionchimica",
    "chimica-farmaceutica-federchimica",
    "cinema-audiovisivi-industria",
    "commercio-confcommercio",
    "comunicazione-artigianato-confartigianato",
    "concia-unic",
    "consorzi-agrari-assocap",
    "consorzi-di-bonifica-snebi",
    "contoterzismo-caiagromec",
    "cooperative-consorzi-agricoli",
    "cooperative-sociali",
    "dirigenza-funzioni-centrali-aran",
    "dirigenza-funzioni-locali-aran",
    "dirigenza-istruzione-ricerca-aran",
    "dirigenza-sanitaria-area-sanita-aran",
    "dirigenza-sanitaria-medico-veterinaria-aran",
    "distribuzione-cooperativa-ancc",
    "dmo-federdistribuzione",
    "edilizia-ance",
    "edilizia-ance-impiegati",
    "edilizia-artigianato-cna",
    "edilizia-cooperative-ancpl",
    "edilizia-pmi-confapi-aniem",
    "elettrico-elettricita-futura",
    "energia-petrolio-confindustria",
    "enti-ricerca-aran",
    "esercizi-cinematografici-anec",
    "farmacie-municipalizzate-assofarm",
    "farmacie-private-h121",
    "farmacie-rurali-sussidiate-h121",
    "federcasa",
    "fiori-recisi-ancef",
    "formazione-professionale",
    "forze-polizia-ordinamento-civile",
    "funivie-anef",
    "funzioni-centrali-aran",
    "funzioni-locali-aran",
    "gas-acqua-utilitalia",
    "gomma-plastica-federazione-gomma-plastica",
    "grafica-editoria-aieg",
    "igiene-ambientale-utilitalia",
    "impianti-sportivi-sport",
    "impiegati-tecnici-agricoli",
    "industria-turistica-federturismo",
    "informatica-pmi-unimatica",
    "istituzioni-servizi-socio-assistenziali-anaste",
    "istruzione-ricerca-aran",
    "lapidei-industria",
    "laterizi-industria-f021",
    "lavanderie-industriali-assosistema",
    "lavoro-domestico-convivente",
    "lavoro-domestico-convivente-orario-ridotto",
    "lavoro-domestico-non-convivente",
    "legno-arredamento-federlegno",
    "legno-lapidei-artigianato-confartigianato",
    "logistica-trasporto-confetra",
    "logistica-trasporto-confetra-viaggiante",
    "marittimi-industria-armatoriale",
    "materiali-costruzione-lapidei-confapi",
    "metalmeccanica-cooperative",
    "metalmeccanico-artigianato",
    "metalmeccanico-confapi",
    "metalmeccanico-confimi-pmi",
    "metalmeccanico-federmeccanica",
    "noleggio-autobus-conducente-anav",
    "occhiali-occhialeria-industria",
    "ooss-unsic-confsal",
    "operai-agricoli-florovivaisti",
    "orafi-argentieri-industria-federorafi",
    "organizzazioni-allevatori-aia",
    "ortofrutticoli-agrumari",
    "panificazione-artigianato-confartigianato",
    "panificazione-assipan",
    "pelli-cuoio-industria-assopellettieri",
    "portieri-fabbricati-confedilizia",
    "poste-italiane-k700",
    "pubblici-esercizi-fipe-angem",
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
    "pulizia-artigianato-confartigianato",
    "radiotelevisive-radiofonico",
    "radiotelevisive-televisivo",
    "recapito-corrispondenza-fise",
    "rsa-aiop",
    "sanita-aran",
    "sanita-privata-aiop-aris",
    "scuole-materne-fism",
    "scuole-private-agidae",
    "scuole-private-laiche-aninsei",
    "servizi-postali-appalto-fise",
    "sistemazioni-idraulico-forestali-impiegati",
    "sistemazioni-idraulico-forestali-operai",
    "studi-professionali-confprofessioni",
    "tabacco-apti",
    "telecomunicazioni-asstel",
    "terziario-confesercenti",
    "tessile-moda-artigianato-confartigianato",
    "tessile-pmi-uniontessile",
    "tessile-smi",
    "trasporto-aereo-assaeroporti",
    "trasporto-ferroviario-agens",
    "turismo-confesercenti",
    "uneba-uneba",
    "universita-aran",
    "universita-tecnologi-aran",
    "vetro-meccanizzato-assovetro",
    "vigilanza-privata-assiv",
    "vigilanza-privata-assiv-sf",
    "vigilanza-privata-federdat-gpg",
    "vigilanza-privata-federdat-sf",
]


def _check_ccnls(built: report.Report) -> None:
    """129 CCNLs have a survey; the census of 43 files is closed."""
    assert sorted(row.ccnl_id for row in built.complete) == [
        "acconciatura-estetica-confartigianato",
        "agenzie-viaggio-fiavet",
        "autoscuole-unasca",
        "aziende-termali-federterme",
        "bancari-abi",
        "chimica-farmaceutica-federchimica",
        "commercio-confcommercio",
        "comunicazione-artigianato-confartigianato",
        "cooperative-sociali",
        "dmo-federdistribuzione",
        "edilizia-ance",
        "edilizia-ance-impiegati",
        "edilizia-artigianato-cna",
        "edilizia-cooperative-ancpl",
        "edilizia-pmi-confapi-aniem",
        "gomma-plastica-federazione-gomma-plastica",
        "impiegati-tecnici-agricoli",
        "industria-turistica-federturismo",
        "informatica-pmi-unimatica",
        "istituzioni-servizi-socio-assistenziali-anaste",
        "lavoro-domestico-convivente",
        "lavoro-domestico-convivente-orario-ridotto",
        "lavoro-domestico-non-convivente",
        "legno-lapidei-artigianato-confartigianato",
        "logistica-trasporto-confetra",
        "logistica-trasporto-confetra-viaggiante",
        "metalmeccanico-artigianato",
        "metalmeccanico-confapi",
        "metalmeccanico-federmeccanica",
        "multiservizi-cooperative-confapi",
        "operai-agricoli-florovivaisti",
        "portieri-fabbricati-confedilizia",
        "pubblici-esercizi-fipe-angem",
        "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
        "pulizia-artigianato-confartigianato",
        "scuole-materne-fism",
        "studi-professionali-confprofessioni",
        "terziario-confesercenti",
        "tessile-smi",
        "turismo-federalberghi",
        "turismo-federalberghi-alberghi-minori",
        "uneba-uneba",
        "vigilanza-privata-assiv",
    ]
    assert len([row for row in built.rows if "survey missing" in row.gaps]) == 4
    assert sorted(
        row.ccnl_id for row in built.rows if "survey missing" not in row.gaps
    ) == [
        "acconciatura-estetica-confartigianato",
        "afam-aran",
        "agenti-immobiliari-fiaip",
        "agenzie-marittime-i481",
        "agenzie-viaggio-fiavet",
        "alimentari-federalimentare",
        "alimentari-pmi-unionalimentari",
        "alimentaristi-cooperative-e016",
        "anas",
        "assicurazioni-ania",
        "attivita-minerarie-assorisorse",
        "autoferrotranvieri-internavigatori",
        "autorimesse-ic35",
        "autoscuole-unasca",
        "autostrade-trafori",
        "aziende-termali-federterme",
        "bancari-abi",
        "bcc-credito-cooperativo",
        "calzaturiero-assocalzaturifici",
        "carta-cartone-assocarta",
        "ced-assoced",
        "cemento-calce-gesso-industria",
        "ceramica-industria-confindustria",
        "ceramica-sanitaria-stoviglieria-confindustria",
        "chimica-affini-pmi-unionchimica",
        "chimica-farmaceutica-federchimica",
        "cinema-audiovisivi-industria",
        "commercio-confcommercio",
        "comunicazione-artigianato-confartigianato",
        "concia-unic",
        "consorzi-agrari-assocap",
        "consorzi-di-bonifica-snebi",
        "contoterzismo-caiagromec",
        "cooperative-consorzi-agricoli",
        "cooperative-sociali",
        "dirigenza-funzioni-centrali-aran",
        "dirigenza-funzioni-locali-aran",
        "dirigenza-istruzione-ricerca-aran",
        "dirigenza-sanitaria-area-sanita-aran",
        "dirigenza-sanitaria-medico-veterinaria-aran",
        "distribuzione-cooperativa-ancc",
        "dmo-federdistribuzione",
        "edilizia-ance",
        "edilizia-ance-impiegati",
        "edilizia-artigianato-cna",
        "edilizia-cooperative-ancpl",
        "edilizia-pmi-confapi-aniem",
        "elettrico-elettricita-futura",
        "energia-petrolio-confindustria",
        "enti-ricerca-aran",
        "esercizi-cinematografici-anec",
        "farmacie-municipalizzate-assofarm",
        "farmacie-private-h121",
        "farmacie-rurali-sussidiate-h121",
        "federcasa",
        "fiori-recisi-ancef",
        "formazione-professionale",
        "forze-polizia-ordinamento-civile",
        "funivie-anef",
        "funzioni-centrali-aran",
        "funzioni-locali-aran",
        "gas-acqua-utilitalia",
        "gomma-plastica-federazione-gomma-plastica",
        "grafica-editoria-aieg",
        "igiene-ambientale-utilitalia",
        "impianti-sportivi-sport",
        "impiegati-tecnici-agricoli",
        "industria-turistica-federturismo",
        "informatica-pmi-unimatica",
        "istituzioni-servizi-socio-assistenziali-anaste",
        "istruzione-ricerca-aran",
        "lapidei-industria",
        "laterizi-industria-f021",
        "lavanderie-industriali-assosistema",
        "lavoro-domestico-convivente",
        "lavoro-domestico-convivente-orario-ridotto",
        "lavoro-domestico-non-convivente",
        "legno-arredamento-federlegno",
        "legno-lapidei-artigianato-confartigianato",
        "logistica-trasporto-confetra",
        "logistica-trasporto-confetra-viaggiante",
        "marittimi-industria-armatoriale",
        "materiali-costruzione-lapidei-confapi",
        "metalmeccanica-cooperative",
        "metalmeccanico-artigianato",
        "metalmeccanico-confapi",
        "metalmeccanico-confimi-pmi",
        "metalmeccanico-federmeccanica",
        "multiservizi-anip",
        "multiservizi-cooperative-confapi",
        "noleggio-autobus-conducente-anav",
        "occhiali-occhialeria-industria",
        "ooss-unsic-confsal",
        "operai-agricoli-florovivaisti",
        "orafi-argentieri-industria-federorafi",
        "organizzazioni-allevatori-aia",
        "ortofrutticoli-agrumari",
        "panificazione-artigianato-confartigianato",
        "panificazione-assipan",
        "pelli-cuoio-industria-assopellettieri",
        "portieri-fabbricati-confedilizia",
        "poste-italiane-k700",
        "pubblici-esercizi-fipe-angem",
        "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
        "pulizia-artigianato-confartigianato",
        "recapito-corrispondenza-fise",
        "rsa-aiop",
        "sanita-aran",
        "sanita-privata-aiop-aris",
        "scuole-materne-fism",
        "scuole-private-agidae",
        "scuole-private-laiche-aninsei",
        "sistemazioni-idraulico-forestali-impiegati",
        "studi-professionali-confprofessioni",
        "tabacco-apti",
        "telecomunicazioni-asstel",
        "terziario-confesercenti",
        "tessile-moda-artigianato-confartigianato",
        "tessile-pmi-uniontessile",
        "tessile-smi",
        "trasporto-aereo-assaeroporti",
        "trasporto-ferroviario-agens",
        "turismo-confesercenti",
        "turismo-federalberghi",
        "turismo-federalberghi-alberghi-minori",
        "uneba-uneba",
        "universita-aran",
        "universita-tecnologi-aran",
        "vetro-meccanizzato-assovetro",
        "vigilanza-privata-assiv",
        "vigilanza-privata-assiv-sf",
        "vigilanza-privata-federdat-gpg",
        "vigilanza-privata-federdat-sf",
    ]


def _check_page(built: report.Report) -> None:
    """One short row per CCNL in report order, with stable anchors."""
    page = render(built)
    rows = [line for line in page.splitlines() if line.startswith("| [")]

    assert f"**Completi: 43/{len(built.rows)} CCNL**" in page
    assert "completi salvo residui dichiarati: 2." in page
    assert {row.ccnl_id for row in built.complete_except_residuals} == {
        "chimica-affini-pmi-unionchimica",
        "sanita-privata-aiop-aris",
    }
    assert [line.split("]", 1)[0][3:] for line in rows] == [
        row.ccnl_id for row in built.rows
    ]
    assert "[anas](../contracts/register/anas.md#prove) | draft | 4/110 |" in page
    assert "{ #declared-window }" in page
    assert "{ #contracts }" in page
    assert len(page.split()) <= 2800
    assert len(page.split("## Contratti", 1)[0].split()) <= 150


def test_the_report_of_the_bundle() -> None:
    """The whole bundle on 16 November 2026, assessed once: it takes a minute."""
    built = report.build_report(_TODAY)

    _check_totals(built)
    _check_ccnls(built)
    _check_page(built)


_WINDOW = report.Window.of((2027, 2026))


def _small(*rows: report.CcnlCompleteness) -> report.Report:
    return report.Report(rows, 0, 0, 0, _WINDOW)


def test_the_page_distinguishes_a_missing_and_empty_census() -> None:
    """An absent census does not mean that no requirements apply."""
    missing = replace(_COMPLETE, ccnl_id="missing", census_rows=None)
    empty = replace(_COMPLETE, ccnl_id="empty", census_rows=0)

    page = render(_small(missing, empty))

    assert "register/missing.md#prove) | draft | manca | 0 | 0 | 0 |" in page
    assert "register/empty.md#prove) | draft | 0/0 | 0 | 0 | 0 |" in page


def test_strict_fails_on_open_work(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """One open requirement fails ``--strict``; residuals alone do not."""
    declared = replace(_COMPLETE, ccnl_id="y", residuals=("declared",))
    opened = replace(_COMPLETE, ccnl_id="z", open_rows=("open",))
    monkeypatch.setattr(report, "OUTPUT", tmp_path / "completeness.md")

    monkeypatch.setattr(report, "build_report", lambda: _small(_COMPLETE, declared))
    assert report.main(["--strict"]) == 0
    monkeypatch.setattr(
        report, "build_report", lambda: _small(_COMPLETE, declared, opened)
    )
    assert report.main(["--strict"]) == 1
    assert (
        "Complete: 1/3 CCNLs; complete except declared residuals: 1; open: 1."
        in capsys.readouterr().out
    )


def test_check_and_strict_modes(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """``--check`` fails on drift, ``--strict`` only while a CCNL has open work."""
    page = tmp_path / "completeness.md"
    small = _small(replace(_COMPLETE, open_rows=("open",)))
    monkeypatch.setattr(report, "build_report", lambda: small)
    monkeypatch.setattr(report, "OUTPUT", page)
    monkeypatch.setattr(report, "ROOT", tmp_path)

    assert report.main(["--check"]) == 1
    assert report.main([]) == 0
    assert page.is_file()
    assert report.main(["--check"]) == 0
    assert report.main(["--check", "--strict"]) == 1


def test_a_census_error_fails_every_mode(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A dangling name in a census fails even the plain write."""
    broken = _small(replace(_COMPLETE, census_errors=("a: no rule r",)))
    monkeypatch.setattr(report, "build_report", lambda: broken)
    monkeypatch.setattr(report, "OUTPUT", tmp_path / "completeness.md")

    assert report.main([]) == 1


def test_the_window_spans_the_supported_years() -> None:
    """From 1 January of the first year to 31 December of the last."""
    assert report.Window(date(2026, 1, 1), date(2027, 12, 31)) == _WINDOW


@pytest.mark.parametrize(
    ("data", "gaps"),
    [
        (None, ("tabelle retributive mancanti",)),
        (ValidityWindow(date(2025, 1, 1)), ()),
        (ValidityWindow(date(2026, 1, 1), date(2027, 12, 31)), ()),
        (ValidityWindow(date(2026, 3, 1)), ("tabelle dal 2026-03-01",)),
        (
            ValidityWindow(date(2026, 3, 1), date(2027, 6, 30)),
            ("tabelle dal 2026-03-01", "tabelle fino al 2027-06-30"),
        ),
    ],
)
def test_pay_tables_must_cover_the_window(
    data: ValidityWindow | None, gaps: tuple[str, ...]
) -> None:
    """A day of the window without pay tables is a gap."""
    assert report.window_gaps(data, _WINDOW) == gaps


def test_a_renewal_inside_the_window_is_future_data() -> None:
    """Commercio expires on 2027-03-31: due renewal, not a gap."""
    commercio = load_ccnl("commercio-confcommercio")
    federmeccanica = load_ccnl("metalmeccanico-federmeccanica")

    assert report.renewal_due(commercio, _WINDOW) == date(2027, 3, 31)
    assert report.renewal_due(federmeccanica, _WINDOW) is None


def test_the_estimated_yearly_resources_are_pending() -> None:
    """The 2027 fiscal and INPS files, not the estimated CCNL file."""
    pending = report.pending_data()

    assert "sector/2027/industria.json" in pending
    assert "contribution/2027/industria.json" in pending
    assert "agreement/vetro-meccanizzato-assovetro.json" not in pending
    assert not any("2026" in path for path in pending)


def test_the_rules_of_a_pending_file_are_not_weak() -> None:
    """Future data is registered apart from the weak rules."""
    rules = [
        _rule("sector/2027/industria.json", "tfr", "assumed"),
        _rule("irpef/work_deduction/2027.json", "minimum", "assumed"),
    ]

    weak = report.weakness(rules, frozenset({"sector/2027/industria.json"}))

    assert weak.by_sector == {}
    assert weak.common == 1


def test_a_ccnl_with_only_residuals_left_is_not_complete() -> None:
    """No open work, but a declared residual: complete except residuals."""
    row = replace(_COMPLETE, residuals=("x/a",))

    assert not row.complete
    assert row.complete_except_residuals
    assert row.gaps == ()
    assert row.status == "completo salvo 1 residuo dichiarato"


def test_residuals_are_shown_next_to_the_gaps() -> None:
    """Open work and residuals: both counted in the cell."""
    row = replace(_COMPLETE, weak_rules=1, residuals=("x/a", "y"))

    assert not row.complete_except_residuals
    assert row.status == "1 regola debole; 2 residui dichiarati"


def test_an_unsourced_limitation_is_a_residual_not_a_gap() -> None:
    """A declared residual leaves the open limitations for the residual list."""
    commercio = load_ccnl("commercio-confcommercio")
    residual = ModelLimitation(
        id="unsourced_case",
        capability="base_salary",
        variant="unsourced_case",
        summary="no source",
        monetary_impact=MonetaryImpact.YES,
        status=LimitationStatus.UNSOURCED,
        rulesets=("commercio-confcommercio",),
        source="engine",
        remediation="none known",
        searched=(
            SearchedDocument(url="https://x.it/a.pdf", sha256="c" * 64, title="a"),
        ),
    )
    engine = (*load_engine_limitations(), residual)

    met, outside = report.ccnl_limitations(commercio, engine)

    assert "unsourced_case" not in {*met, *outside}
    residuals = report.ccnl_residuals(commercio, engine)
    assert "unsourced_case" in residuals


def test_the_provisional_limitations_are_not_gaps() -> None:
    """The engine limitations of the unpublished year count as future data."""
    commercio = load_ccnl("commercio-confcommercio")
    engine = load_engine_limitations()

    met, outside = report.ccnl_limitations(commercio, engine)

    awaiting = {lim.id for lim in engine if lim.awaited_on(_TODAY)}
    assert {"provisional_ruleset", "provisional_inps_ruleset"} <= awaiting
    assert not awaiting.intersection((*met, *outside))
    assert "disability_permit_tfr" not in met
    assert "una_tantum_readings" not in met
    assert "sickness_cumulation_window" not in {*met, *outside}
    paying, _ = report.ccnl_limitations(
        load_ccnl("legno-arredamento-federlegno"), engine
    )
    assert "una_tantum_readings" not in paying


def test_a_window_gap_makes_a_ccnl_incomplete() -> None:
    """The gap names the first day of the tables."""
    row = replace(_COMPLETE, window_gaps=("tabelle dal 2026-03-01",))

    assert row.gaps == ("tabelle dal 2026-03-01",)


def test_an_awaited_publication_past_its_date_is_open_work_again() -> None:
    """The domestic minimi of 2027 are due by 31 January 2027; past it, a gap."""
    ccnl = load_ccnl("lavoro-domestico-non-convivente")
    engine = load_engine_limitations()
    minimi = "lavoro-domestico-non-convivente/annual_minimi_not_updated"

    before, _ = report.ccnl_limitations(ccnl, engine, date(2027, 1, 31))
    after, _ = report.ccnl_limitations(ccnl, engine, date(2027, 2, 1))

    assert minimi not in before
    assert minimi in after
    assert minimi in report.ccnl_awaiting(ccnl, engine, date(2027, 1, 31))
    assert not report.ccnl_awaiting(ccnl, engine, date(2027, 4, 1))
    assert "base_salary" not in report.non_native(ccnl, (2026, 2027), date(2027, 1, 31))
    assert "base_salary" in report.non_native(ccnl, (2026, 2027), date(2027, 2, 1))


def test_a_residual_covers_only_as_unsourced() -> None:
    """The rules an unsourced limitation covers leave the weak rules."""
    searched = (SearchedDocument(url="https://x.it/a.pdf", sha256="c" * 64, title="a"),)
    base = load_engine_limitations()[0]
    residual = base.model_copy(
        update={
            "status": LimitationStatus.UNSOURCED,
            "searched": searched,
            "covers": ("agreement/x.json#accrual_rule",),
        }
    )

    assert report.covered_rules((base, residual)) == {"agreement/x.json#accrual_rule"}


def test_a_limitation_before_the_window_is_not_open_work() -> None:
    """The Marittimi una tantum of 2024-2025 concerns no run of the window."""
    ccnl = load_ccnl("marittimi-industria-armatoriale")
    (una_tantum,) = [
        lim for lim in ccnl.limitations if lim.variant == "una_tantum_2024_2025"
    ]

    assert report.before_window(una_tantum)
    assert not report.still_open(una_tantum, _TODAY)
    later = una_tantum.model_copy(
        update={
            "applies_when": una_tantum.applies_when.model_copy(
                update={"effective_until": date(2027, 1, 1)}
            )
        }
    )
    assert not report.before_window(later)
    assert report.still_open(later, _TODAY)


@pytest.mark.parametrize(
    ("readiness", "weak_rules", "residuals", "errors"),
    [
        ("ai_verified", 1, (), ["x: ai_verified while not complete"]),
        ("ai_verified", 0, (), []),
        ("human_verified", 0, ("x/a",), []),
        ("draft", 1, (), []),
    ],
    ids=["verified-open", "verified-complete", "residuals-only", "draft"],
)
def test_a_verified_ccnl_must_be_complete(
    readiness: str, weak_rules: int, residuals: tuple[str, ...], errors: list[str]
) -> None:
    """A verified CCNL must be complete, apart from declared residuals."""
    row = replace(
        _COMPLETE, readiness=readiness, weak_rules=weak_rules, residuals=residuals
    )
    found = report.Report(
        rows=(row,),
        weak_rules=0,
        open_limitations=0,
        monetary_limitations=0,
        window=report.Window.of((2026,)),
    ).unready_verified

    assert [e.split(" (")[0] for e in found] == errors
