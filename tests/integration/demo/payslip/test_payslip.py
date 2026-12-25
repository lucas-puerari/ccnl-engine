"""The payslip reading of the demo: typed fields only, nothing personal sent.

The fixtures are synthetic payslips of three layouts, with an invented
name, tax code, IBAN and employer: the reading must find the contract
facts and totals, and the case sent must hold none of the personal data,
whatever the reading found.  The ``.pdf`` beside each ``.txt`` is the same
text as a PDF (``cupsfilter -m application/pdf name.txt > name.pdf``), to
try the page in a browser.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    import types

_DEMO = Path(__file__).resolve().parents[4] / "demo"
_FIXTURES = Path(__file__).resolve().parent / "fixtures"
_CATALOG = [
    {
        "id": "commercio-confcommercio",
        "name": "Terziario, distribuzione e servizi - Confcommercio",
    },
    {
        "id": "metalmeccanico-federmeccanica",
        "name": "Metalmeccanica industria Federmeccanica",
    },
    {"id": "terziario-confesercenti", "name": "Terziario Confesercenti"},
]
_LISTS = {
    "ccnl": [c["id"] for c in _CATALOG],
    "level": ["4", "5", "C3"],
    "region": ["IT-25", "IT-88"],
}
#: The invented personal data of the fixtures.
_PERSONAL = (
    "ROSSI",
    "MARIO",
    "BIANCHI",
    "LUCIA",
    "VERDI",
    "ANNA",
    "RSSMRA80A01H501U",
    "BNCLCU85M41F205Z",
    "IT60X0542811101000000123456",
    "ESEMPIO",
    "01234567890",
    "Garibaldi",
    "Alghero",
    "2024-09-15",
    "01/01/2025",
)
#: A sent value is a number, a year-month, a code or an element code:amount.
_TYPED = re.compile(
    r"-?\d+\.\d{2}|-?\d+\.\d{4}|20\d\d-\d\d|[a-z0-9_-]+|[A-Z0-9]{1,6}|IT-\d\d"
    r"|([a-z_]+:-?\d+\.\d{2};?)+|[0-9a-f]{32}"
)


@pytest.fixture(scope="module")
def payslip() -> types.ModuleType:
    """Load demo/payslip.py as the page does, outside sys.path.

    Returns:
        The module.
    """
    spec = importlib.util.spec_from_file_location(
        "_test_demo_payslip", _DEMO / "payslip.py"
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _reading(
    payslip: types.ModuleType, text: str, catalog: list[dict[str, str]]
) -> dict[str, Any]:
    reading: dict[str, Any] = payslip.read_payslip(payslip.rows_of_text(text), catalog)
    return reading


def _read(payslip: types.ModuleType, name: str) -> dict[str, Any]:
    text = (_FIXTURES / f"{name}.txt").read_text(encoding="utf-8")
    return _reading(payslip, text, _CATALOG)


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        (
            "zucchetti_commercio",
            {
                "ccnl": "commercio-confcommercio",
                "level": "4",
                "competence": "2026-01",
                "category": "impiegato",
                "contract": "permanent",
                "gross": "1783.75",
                "employee_contributions": "174.06",
                "irpef": "73.88",
                "net": "1532.92",
            },
        ),
        (
            "teamsystem_federmeccanica",
            {
                "ccnl": "metalmeccanico-federmeccanica",
                "level": "C3",
                "competence": "2026-03",
                "region": "IT-25",
                "seniority_months": "14",
                "regional_surtax": "12.00",
                "net": "1756.59",
            },
        ),
        (
            "pagheopen_commercio_parttime",
            {
                "level": "5",
                "contract": "apprentice",
                "part_time": "0.5",
                "seniority_months": "18",
                "net": "569.76",
            },
        ),
    ],
)
def test_the_reading_finds_the_facts_and_totals(
    payslip: types.ModuleType, name: str, expected: dict[str, str]
) -> None:
    """Each layout gives the contract facts and the totals."""
    fields = _read(payslip, name)["fields"]
    assert {key: fields.get(key) for key in expected} == expected


def test_the_reading_names_the_personal_data_it_drops(
    payslip: types.ModuleType,
) -> None:
    """The summary lists the kinds dropped, never their values."""
    reading = _read(payslip, "zucchetti_commercio")
    assert {"tax_code", "iban", "name", "employer", "address", "hire_date"} <= set(
        reading["discarded"]
    )
    assert not any(value in json.dumps(reading["discarded"]) for value in _PERSONAL)


@pytest.mark.parametrize(
    "name",
    [
        "zucchetti_commercio",
        "teamsystem_federmeccanica",
        "pagheopen_commercio_parttime",
    ],
)
def test_the_case_holds_typed_values_only(payslip: types.ModuleType, name: str) -> None:
    """No personal value, and every value a number, a year-month or a code."""
    reading = _read(payslip, name)
    fields = {**reading["fields"], "elements": reading["elements"]}
    case = payslip.payload(fields, _LISTS)
    sent = json.dumps(case)
    assert not any(value in sent for value in _PERSONAL)
    assert all(_TYPED.fullmatch(value) for value in case.values()), case


def test_text_in_a_field_never_reaches_the_case(payslip: types.ModuleType) -> None:
    """A misread field holding a name is sent as ``other`` or not at all."""
    case = payslip.payload(
        {
            "ccnl": "ROSSI MARIO",
            "level": "Via Roma 1",
            "category": "MARIO",
            "region": "Alghero",
            "competence": "Rossi 2026",
            "gross": "ROSSI",
            "net": "1,5e3",
            "elements": [{"code": "MARIO", "amount": "10"}],
        },
        _LISTS,
    )
    assert (
        case["ccnl"] == case["level"] == case["category"] == case["region"] == "other"
    )
    assert "competence" not in case
    assert "gross" not in case
    assert "net" not in case
    assert case["elements"] == "other:10.00"


def test_the_case_carries_a_version_and_a_random_id(payslip: types.ModuleType) -> None:
    """Two sends of the same fields get two ids, so a retry is told apart."""
    first = payslip.payload({}, _LISTS)
    second = payslip.payload({}, _LISTS)
    assert first["schema"] == "1"
    assert first["case_id"] != second["case_id"]


def test_the_engine_runs_on_the_case(payslip: types.ModuleType) -> None:
    """Commercio level 4 of January 2026: the engine compares four totals.

    The case lacks the funds the employer pays, its headcount and the
    worker's family: the engine names them among its blockers, and its gross
    differs by the 2.07 of an element those facts decide.
    """
    reading = _read(payslip, "zucchetti_commercio")
    case = payslip.payload(reading["fields"], _LISTS)
    result = json.loads(payslip.compare_payslip(json.dumps(case)))
    totals = {row["total"]: row for row in result["totals"]}
    assert {"gross", "employee_contributions", "net", "tax"} == set(totals)
    assert abs(float(totals["gross"]["delta"])) < 5
    assert result["blockers"]
    assert {a["field"] for a in result["assumptions"]} >= {"headcount", "payment_day"}


def test_a_case_without_its_facts_is_not_run(payslip: types.ModuleType) -> None:
    """No CCNL, level or month: nothing to compare."""
    result = json.loads(payslip.compare_payslip(json.dumps({"ccnl": "other"})))
    assert result == {"error": "missing_facts"}


def test_a_sensitive_element_is_dropped_not_sent(payslip: types.ModuleType) -> None:
    """Sickness, union dues and a garnishment reveal art. 9 data: dropped whole."""
    text = (
        "CCNL Terziario Confcommercio\nLivello 4\nGennaio 2026\n"
        "Paga base 1.257,46\nIndennita malattia INPS 120,00\n"
        "Trattenuta sindacale 12,00\nPignoramento 150,00\n"
        "Totale competenze 1.377,46\nNetto del mese 1.000,00\n"
    )
    reading = _reading(payslip, text, _CATALOG)
    assert reading["elements"] == [{"code": "base_salary", "amount": "1257.46"}]
    assert "sensitive_element" in reading["discarded"]
    case = payslip.payload(
        {**reading["fields"], "elements": reading["elements"]}, _LISTS
    )
    assert case["elements"] == "base_salary:1257.46"


def test_the_software_is_shown_but_not_sent(payslip: types.ModuleType) -> None:
    """The payroll software helps the reading; it is not needed by a case."""
    reading = _read(payslip, "zucchetti_commercio")
    assert reading["fields"]["software"] == "zucchetti"
    assert "software" not in payslip.payload(reading["fields"], _LISTS)


def test_the_spacing_of_pdfjs_and_the_whole_catalog(payslip: types.ModuleType) -> None:
    """pdf.js joins words with runs of spaces; the rarest shared word decides."""
    from ccnl_engine import PayrollEngine  # noqa: PLC0415

    catalog = [
        {"id": c.ccnl_id, "name": c.name}
        for c in PayrollEngine.bundled().list_contracts()
    ]
    text = (_FIXTURES / "teamsystem_federmeccanica.txt").read_text(encoding="utf-8")
    reading = _reading(payslip, text.replace(" ", "  "), catalog)
    assert reading["fields"]["ccnl"] == "metalmeccanico-federmeccanica"
    assert reading["fields"]["seniority_months"] == "14"
    assert {"name", "employer", "vat_number", "hire_date"} <= set(reading["discarded"])


def test_a_case_the_engine_refuses_is_an_answer(payslip: types.ModuleType) -> None:
    """A part-time share of 0 names the error, it does not raise."""
    reading = _read(payslip, "zucchetti_commercio")
    case = payslip.payload({**reading["fields"], "part_time": "0"}, _LISTS)
    result = json.loads(payslip.compare_payslip(json.dumps(case)))
    assert result["error"] == "InvalidInputError"
    assert result["detail"]


_HEAD = "CCNL Terziario Confcommercio\nLivello 4\nPeriodo di retribuzione: marzo 2026\n"


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        (
            "Totale competenze 2.000,00   Netto a pagare 1.500,00",
            {"gross": "2000.00", "net": "1500.00"},
        ),
        (
            "Netto a pagare 1.500,00   Totale competenze 2.000,00",
            {"gross": "2000.00", "net": "1500.00"},
        ),
        (
            "Addizionale regionale 11,00   Addizionale comunale 3,50",
            {"regional_surtax": "11.00", "municipal_surtax": "3.50"},
        ),
        (
            "Totale competenze 2.000,00   Progressivo annuo 24.000,00",
            {"gross": "2000.00"},
        ),
        (
            "Netto IRPEF 250,00\nNetto a pagare 1.500,00",
            {"net": "1500.00"},
        ),
    ],
    ids=["same-row", "inverted", "surtaxes", "progressive", "generic-first"],
)
def test_each_total_takes_the_amount_after_its_own_label(
    payslip: types.ModuleType, rows: str, expected: dict[str, str]
) -> None:
    """Two totals on one row keep their own amount; a full label wins."""
    fields = _reading(payslip, _HEAD + rows, _CATALOG)["fields"]
    assert {name: fields.get(name) for name in expected} == expected


def test_two_amounts_for_one_total_are_left_to_the_visitor(
    payslip: types.ModuleType,
) -> None:
    """Two rows of the same label with different amounts: nothing is guessed."""
    reading = _reading(
        payslip, _HEAD + "Netto a pagare 1.500,00\nNetto a pagare 1.450,00\n", _CATALOG
    )
    assert "net" not in reading["fields"]
    assert "net" in reading["missing"]


@pytest.mark.parametrize(
    "rows",
    [
        "Periodo marzo 2026\nConguaglio gennaio 2026",
        "Conguaglio gennaio 2026\nPeriodo marzo 2026",
        "Arretrati dicembre 2025\nMese di competenza 03/2026",
        "Periodo di paga: marzo 2026\nProgressivi gennaio 2026",
    ],
    ids=["period-first", "conguaglio-first", "arrears-numeric", "progressives"],
)
def test_the_competence_is_the_month_of_the_period_row(
    payslip: types.ModuleType, rows: str
) -> None:
    """A conguaglio, arrears or the progressives never name the month paid."""
    reading = _reading(payslip, "Livello 4\n" + rows, _CATALOG)
    assert reading["fields"]["competence"] == "2026-03"
    assert "2026" in reading["sources"]["competence"]
    assert "03" in reading["sources"]["competence"] or "marzo" in (
        reading["sources"]["competence"].lower()
    )


def test_two_period_months_are_left_to_the_visitor(
    payslip: types.ModuleType,
) -> None:
    """Two rows with the period label and different months: not guessed."""
    reading = _reading(
        payslip, "Periodo dicembre 2025\nPeriodo gennaio 2026\n", _CATALOG
    )
    assert "competence" not in reading["fields"]
    assert "competence" in reading["missing"]


def test_the_comparison_names_what_it_assumes(payslip: types.ModuleType) -> None:
    """Read facts are ``payslip``, a zero included; the others ``assumed``."""
    case = {"contract": "apprentice", "seniority_months": "0"}
    facts = {f["field"]: f for f in payslip._assumptions(case)}
    assert facts["headcount"] == {
        "field": "headcount",
        "value": "15",
        "source": "assumed",
    }
    assert facts["seniority_months"]["source"] == "payslip"
    assert facts["part_time"] == {
        "field": "part_time",
        "value": "1",
        "source": "assumed",
    }
    assert facts["apprentice_months"]["source"] == "seniority_months"
    assert "apprentice_months" not in {
        f["field"] for f in payslip._assumptions({"contract": "permanent"})
    }


def test_a_fractional_part_time_keeps_its_four_places(
    payslip: types.ModuleType,
) -> None:
    """M29: 62,50% reads as 0.625 and reaches the engine as 25 hours of 40."""
    reading = _reading(payslip, "Part-time 62,50%", [])
    assert reading["fields"]["part_time"] == "0.625"
    assert payslip.payload({"part_time": "0,625"}, _LISTS)["part_time"] == "0.6250"
    assert payslip.payload({"part_time": "0.625"}, _LISTS)["part_time"] == "0.6250"


@pytest.mark.parametrize(
    ("hired", "months"),
    [
        ("01/03/2024", "24"),
        ("15/03/2024", "23"),
        ("31/03/2024", "23"),
        ("15/03/2026", "0"),
    ],
)
def test_the_months_of_service_are_those_on_the_first_of_the_month(
    payslip: types.ModuleType, hired: str, months: str
) -> None:
    """M30: a March 2026 payslip counts the months completed on 1 March."""
    reading = _reading(payslip, f"Mese 03/2026\nAssunzione {hired}", [])
    assert reading["fields"]["seniority_months"] == months
    assert "hire_date" in reading["discarded"]
    assert hired not in json.dumps(payslip.payload(reading["fields"], _LISTS))


def test_an_ambiguous_ccnl_is_left_to_confirm(payslip: types.ModuleType) -> None:
    """M31: a generic name is a tie whatever the catalog order; a specific line wins."""
    catalog = [
        {
            "id": "metalmeccanico-federmeccanica",
            "name": "Metalmeccanico Federmeccanica",
        },
        {"id": "metalmeccanico-artigianato", "name": "Metalmeccanico Artigianato"},
    ]
    for entries in (catalog, catalog[::-1]):
        generic = _reading(payslip, "CCNL Metalmeccanico", entries)
        assert "ccnl" not in generic["fields"]
        assert "ccnl" in generic["missing"]
        specific = _reading(
            payslip, "CCNL Metalmeccanico\nContratto Federmeccanica", entries
        )
        assert specific["fields"]["ccnl"] == "metalmeccanico-federmeccanica"


@pytest.mark.parametrize("share", ["1.00", "0.00"])
def test_a_case_without_totals_is_incomplete_before_the_engine(
    payslip: types.ModuleType, share: str
) -> None:
    """M32: no totals is ``no_totals`` even when the engine would refuse the share."""
    case = {
        "ccnl": "metalmeccanico-federmeccanica",
        "level": "C3",
        "competence": "2026-03",
        "part_time": share,
    }
    result = json.loads(payslip.compare_payslip(json.dumps(case)))
    assert result == {"error": "no_totals"}


def test_a_value_below_its_label_is_read_by_column(payslip: types.ModuleType) -> None:
    """Payroll software prints rows of labels and the values below them."""
    reading = _read(payslip, "columns_commercio")
    fields = reading["fields"]

    assert {name: fields.get(name) for name in fields if name != "software"} == {
        "ccnl": "commercio-confcommercio",
        "level": "4",
        "category": "impiegato",
        "competence": "2026-02",
        "part_time": "0.75",
        "days_worked": "19",
        "hours_worked": "102.00",
        "seniority_months": "23",
        "gross": "1459.43",
        "inps_base": "1459.43",
        "employee_contributions": "138.31",
        "irpef_taxable": "1321.12",
        "irpef": "82.40",
        "net": "1239.00",
    }
    assert reading["missing"] == []
    assert reading["sources"]["net"] == "NETTO IN BUSTA 1.239,00"


def test_a_quantity_or_the_calendar_is_no_pay_item(payslip: types.ModuleType) -> None:
    """32,000 hours of leave pay nothing; the sick days are dropped."""
    reading = _read(payslip, "columns_commercio")

    assert reading["elements"] == [{"code": "base_salary", "amount": "1337.81"}]
    assert "sensitive_element" in reading["discarded"]


def test_an_empty_column_never_takes_the_value_of_another(
    payslip: types.ModuleType,
) -> None:
    """A label with nothing below it stays for the visitor."""
    rows = "TOTALE COMPETENZE   NETTO IN BUSTA\n         1.459,43\nTFR   ALTRO\n"
    reading = _reading(payslip, rows, _CATALOG)
    assert reading["fields"]["gross"] == "1459.43"
    assert "net" in reading["missing"]

    empty = "NETTO IN BUSTA\nTOTALE COMPETENZE\n1.459,43\n"
    reading = _reading(payslip, empty, _CATALOG)
    assert "net" in reading["missing"]


@pytest.mark.parametrize(
    ("row", "level"),
    [
        ("OPERAIO EDILE 2° LIVELLO", "2"),
        ("2^ livello", "2"),
        ("Livello: 4S", "4S"),
        ("Liv. C3 Impiegata", "C3"),
        ("Livello IV", "IV"),
        ("Livello ore settimanali", None),
        ("Livello", None),
        ("Livello 1.257,46", None),
    ],
)
def test_the_level_is_never_a_word(
    payslip: types.ModuleType, row: str, level: str | None
) -> None:
    """The number may stand before its label; ELLO and ORE are no levels."""
    assert _reading(payslip, row, _CATALOG)["fields"].get("level") == level


@pytest.mark.parametrize(
    ("raw", "codes", "code"),
    [
        ("4", ["4", "4S"], "4"),
        ("04", ["4", "5"], "4"),
        ("4", ["III", "IV"], "IV"),
        ("IV", ["3", "4"], "4"),
        ("4SUPER", ["4", "4S"], "4S"),
        ("QUADRO", ["1", "Q"], "Q"),
        ("QUADRO", ["Q1", "Q2"], None),
        ("9", ["1", "2"], None),
    ],
)
def test_a_level_takes_the_code_of_its_ccnl(
    payslip: types.ModuleType, raw: str, codes: list[str], code: str | None
) -> None:
    """Roman and arabic, a zero in front and words in full are one level."""
    assert json.loads(payslip.match_level_json(raw, json.dumps(codes))) == code


def test_the_words_of_a_pdf_become_rows_and_cells(payslip: types.ModuleType) -> None:
    """Words a space apart are one cell; a false bold counts once."""
    words = [
        [1, 100.4, 30, 45, 8, "NETTO"],
        [1, 100.0, 47, 53, 8, "IN"],
        [1, 100.0, 55, 80, 8, "BUSTA"],
        [1, 100.0, 55.2, 80.2, 8, "BUSTA"],
        [1, 100.0, 10, 20, 8, "A"],
        [1, 112.0, 60, 80, 8, "1.050"],
        [1, 112.0, 80, 90, 8, ",00"],
        [2, 100.0, 60, 80, 8, "9,00"],
    ]
    rows = payslip.rows_of_words([tuple(word) for word in words])

    assert [[cell.text for cell in row.cells] for row in rows] == [
        ["A", "NETTO IN BUSTA"],
        ["1.050,00"],
        ["9,00"],
    ]
    reading = json.loads(payslip.read_payslip_json(json.dumps(words), "[]"))
    assert reading["fields"]["net"] == "1050.00"


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        ("Netto del mese 38,09-", {"net": "-38.09"}),
        ("Accantonamento netto 14,20% Netto in busta 1.646,99", {"net": "1646.99"}),
        ("Netto a pagare 1.500,0000", {"net": None}),
    ],
    ids=["minus-after", "percentage", "four-decimals"],
)
def test_an_amount_has_two_decimals_and_its_sign(
    payslip: types.ModuleType, rows: str, expected: dict[str, str | None]
) -> None:
    """A rate or a percentage is no amount; a minus may follow the digits."""
    fields = _reading(payslip, rows, _CATALOG)["fields"]
    assert {name: fields.get(name) for name in expected} == expected


def test_two_categories_or_a_blank_label_state_none(payslip: types.ModuleType) -> None:
    """A heading that names every category or "mesi apprendistato" is no fact."""
    text = "QUALIFICA OPERAIO IMPIEGATO QUADRO\nMESI APPRENDISTATO\n"
    fields = _reading(payslip, text, _CATALOG)["fields"]
    assert "category" not in fields
    assert "contract" not in fields


def test_104_in_an_amount_is_no_health_data(payslip: types.ModuleType) -> None:
    """104,20 is an amount; the permits of L. 104 are dropped."""
    text = "Straordinari 104,20\nPermessi L.104 80,00\nPermessi L. 104/92 1.104,00\n"
    reading = _reading(payslip, text, _CATALOG)
    assert reading["elements"] == [{"code": "overtime", "amount": "104.20"}]


def test_an_abbreviated_ccnl_is_recognised(payslip: types.ModuleType) -> None:
    """STUDI PROF. names the professional studios, not the driving schools."""
    catalog = [
        {"id": "autoscuole", "name": "autoscuole, scuole nautiche e studi"},
        {"id": "studi-professionali", "name": "studi e attività professionali"},
        {"id": "ced", "name": "CED, professioni digitali"},
    ]
    text = "CONTRATTO DI LAVORO\nSTUDI PROF. 5gg settimanali\n"
    assert _reading(payslip, text, catalog)["fields"]["ccnl"] == "studi-professionali"
