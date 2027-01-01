"""The card of a contract shows its pay and its clauses in plain Italian."""

from __future__ import annotations

import json
from functools import cache
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest

from scripts.documentation.contract_page import clauses
from scripts.documentation.contract_page.apprentice import apprentice_lines
from scripts.documentation.contract_page.card import card_page
from scripts.documentation.contract_page.clauses import TOPICS, clause_lines
from scripts.documentation.contract_page.generate import DATA_DIR
from scripts.documentation.contract_page.generate import ROOT as _ROOT
from scripts.documentation.contract_page.italian import article, cell, day, euro, month
from scripts.documentation.contract_page.labels import institute_labels
from scripts.documentation.contract_page.pay import (
    minimum_lines,
    seniority_lines,
)
from scripts.documentation.contract_page.terms import (
    expiry_lines,
    leave_lines,
    monthly_lines,
)


@cache
def _data(ccnl_id: str) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(
        (DATA_DIR / f"{ccnl_id}.json").read_text(encoding="utf-8")
    )
    return loaded


def _contract(levels: list[dict[str, Any]], checked: str) -> dict[str, Any]:
    return {
        "meta": {"name": "CCNL di prova"},
        "levels": levels,
        "parameters": {
            "additional_months": {"periods": [{"value": "14"}]},
            "hourly_divisor": {"periods": [{"value": "173.33"}]},
        },
        "verification": {"reviews": [{"date": checked}]},
    }


def _level(code: str, order: int, *amounts: tuple[str, str]) -> dict[str, Any]:
    ends = [start for start, _ in amounts[1:]] + [None]
    return {
        "code": code,
        "order": order,
        "base_salary": {
            "periods": [
                {"valid_from": start, "valid_until": end, "value": value}
                for (start, value), end in zip(amounts, ends, strict=True)
            ]
        },
    }


@pytest.mark.parametrize(
    ("printed", "expected"),
    [
        (euro("1292.46"), "1.292,46 €"),
        (euro(None), "-"),
        (euro("da definire"), "da definire"),
        (day("2026-11-01"), "1° novembre 2026"),
        (day("2024-03-22"), "22 marzo 2024"),
        (day(None), "-"),
        (month("2024-03-22"), "marzo&nbsp;2024"),
        (month(None), "-"),
        (cell("a | b\n c"), "a \\| b c"),
    ],
)
def test_amounts_and_dates_are_italian(printed: str, expected: str) -> None:
    """Separators, months and missing values read as an Italian page."""
    assert printed == expected


@pytest.mark.parametrize(
    ("section", "expected"),
    [
        (
            "Art. 50 (renewal of 28 May 2026, p. 29)",
            "Art. 50 (rinnovo del 28 maggio 2026, p. 29)",
        ),
        ("Verbale of 11 June 2024", "Verbale dell'11 giugno 2024"),
        ("Art. 23 from 1 July 2026", "Art. 23 dal 1° luglio 2026"),
        ("fino to 8 March 2005", "fino all'8 marzo 2005"),
        ("Artt. 3 and 4, signed PDF p. 12", "Artt. 3 e 4, PDF p. 12"),
        ("Art. 60 bis days of unpaid leave after a move", "Art. 60 bis"),
        ("Notice to the workers, p. 40", "p. 40"),
        ("Art. 92 apprentice weather Cassa benefit", "Art. 92"),
        ("Art. 53, p. 131; EBM contribution sheet", "Art. 53, p. 131"),
        ("2019 Art. 65 comma 2, exam e travel paid leave", "2019 Art. 65"),
        ("Allegato I temporary agency training fund 3.868%", "Allegato I"),
        ("p. 33, holiday during ferie", "p. 33"),
        ("2018 hotel bilateral fund", "nel testo"),
        (
            "Apprenticeship Allegato art. 8, p. 226",
            "Allegato apprendistato art. 8, p. 226",
        ),
        ("Art. 3 row b), p. 120", "Art. 3 riga b), p. 120"),
        ("Art. 5; previously Art. 4", "Art. 5; prima Art. 4"),
        ("Art. 88 alloggiamenti", "Art. 88 alloggiamenti"),
        (
            "Sez. IV Tit. III arts. 5 and 10, pp. 114 and 124",
            "Sez. IV Tit. III artt. 5 e 10, pp. 114 e 124",
        ),
        (
            "Sez. IV Tit. III arts. 5 and 10 overtime",
            "Sez. IV Tit. III artt. 5 e 10",
        ),
        ("2018 arts. 69-70 overtime", "2018 artt. 69-70"),
        ("Article 12 night shift, page 7", "Articolo 12, p. 7"),
        ("Page 12", "p. 12"),
        ("Art. 34 death of worker: notice under Civil Code Art. 2122", "Art. 34"),
        ("All. 2 election Art. 6-11", "All. 2, Art. 6-11"),
        ("Art. 4 c. 1 replacing Art. 10 of the 2005 CCNL", "Art. 4"),
        ("Capitolo VII Seta L2 super", "Capitolo VII Seta L2 super"),
        ("p. 33, common replacement of 2022 art. 99 (renewal p. 26)", "p. 33, p. 26"),
        ("p. 26, abrogation of art. 90; pp. 27-36, no clause", "p. 26"),
        ("Art.43 8% six-day Saturday premium", "Art.43"),
        ("2023 Permessi handicap", "2023 Permessi handicap"),
        ("All. 1 Tabelle retributive", "All. 1 Tabelle retributive"),
        ("All. 4 profile 20", "All. 4"),
    ],
)
def test_articles_are_named_in_italian(section: str, expected: str) -> None:
    """Dates and references of the data read in Italian; a sentence is cut."""
    assert article(section) == expected


def test_commercio_minimums_are_those_of_the_signed_table() -> None:
    """Allegato of the renewal of 22 March 2024: level 4, November 2026 on."""
    page = card_page(_data("commercio-confcommercio"), "commercio-confcommercio")
    assert "| Livello | Dal 1° novembre 2026 | Dal 1° febbraio 2027 |" in page
    # 1292.46 + 524.22, the sum in force at the last check.
    assert (
        "| **4** | 1.292,46 € | 1.332,46 € | +40,00 € | 524,22 € | 1.816,68 €"
        " | [Segnala]"
    ) in page
    assert "| Minimo più contingenza ed EDR dal 1° novembre 2026 |" in page
    assert "La paga base del mese è il minimo più contingenza ed EDR." in page
    assert '!!! warning "Bozza"' not in page


def test_closed_limits_are_in_the_register_and_not_on_the_card() -> None:
    """Every closed limit a worker no longer reads stays in the register."""
    for path in sorted(DATA_DIR.glob("*.json")):
        notes = _data(path.stem).get("coverage", {}).get("notes", [])
        closed = [
            note["limitation"]["variant"]
            for note in notes
            if (note.get("limitation") or {}).get("status") == "resolved"
        ]
        if not closed:
            continue
        register = (_ROOT / "docs/contracts/register" / f"{path.stem}.md").read_text(
            encoding="utf-8"
        )
        part = register.split("### Voci chiuse")[1].split("\n### ")[0]
        for variant in closed:
            assert f'"{path.stem}/{variant} · ' in part
    page = card_page(_data("commercio-confcommercio"), "commercio-confcommercio")
    assert "chiuso con" not in page


def test_a_draft_says_so_before_the_amounts() -> None:
    """The warning of a draft stands above its first table."""
    page = card_page(_data("sanita-aran"), "sanita-aran")
    assert page.index('!!! warning "Bozza"') < page.index("## Minimo per livello")


def test_the_report_link_carries_the_facts_of_the_row() -> None:
    """The public form opens with contract, level and amounts filled in."""
    data = _contract([_level("A", 1, ("2026-01-01", "1000.00"))], "2026-06-01")
    row = next(line for line in minimum_lines(data) if line.startswith("| **A**"))
    query = parse_qs(urlparse(row.rsplit("(", 1)[1].removesuffix(") |")).query)
    assert query["ccnl"] == ["CCNL di prova"]
    assert query["level"] == ["A"]
    assert query["shown"] == ["1000.00 from 2026-01-01"]


def test_the_table_keeps_the_amounts_in_force_and_the_next_ones() -> None:
    """Older amounts go away once a later one follows the last check."""
    amounts = (("2024-01-01", "900"), ("2025-01-01", "950"), ("2027-01-01", "990"))
    levels = [_level("B", 1, *amounts), _level("A", 2, *amounts[:2])]
    lines = minimum_lines(_contract(levels, "2026-06-01"))
    assert lines[4] == (
        "| Livello | Dal 1° gennaio 2025 | Dal 1° gennaio 2027"
        " | Aumento dal 1° gennaio 2027 | Errore? |"
    )
    assert "Vale la colonna «Dal …» con la data più recente già passata." in lines
    assert lines[6].startswith("| **A** | 950,00 € | 950,00 € | - |")
    assert lines[7].startswith("| **B** | 950,00 € | 990,00 € | +40,00 € |")


def test_without_a_later_amount_the_last_rise_is_still_shown() -> None:
    """The two latest starts stay when nothing is due after the check."""
    amounts = (("2024-01-01", "900"), ("2025-01-01", "880"))
    lines = minimum_lines(_contract([_level("A", 1, *amounts)], "2026-06-01"))
    assert lines[6].startswith("| **A** | 900,00 € | 880,00 € | -20,00 € |")


def test_seniority_raises_state_their_rule() -> None:
    """Cadence and maximum come before the amounts of each level."""
    lines = seniority_lines({
        "seniority_increments": {
            "cadence_months": 36,
            "maximum_count": 10,
            "amount_by_level": {
                "4": {"periods": [{"valid_from": "2024-04-01", "value": "20.66"}]}
            },
        }
    })
    assert lines[2] == "Uno scatto ogni 36 mesi, al massimo 10."
    assert lines[-2] == "| **4** | 20,66 € | 1° aprile 2024 |"
    assert seniority_lines({}) == []
    data = _data("edilizia-ance")
    assert not seniority_lines(data["parameters"])
    page = card_page(data, "edilizia-ance")
    assert "non dice se il contratto li prevede" in page


def test_apprentice_phases_are_in_words() -> None:
    """A share, lower levels, the midpoint and an open end all read plainly."""
    phases: list[dict[str, Any]] = [
        {"months_from": 0, "months_until": 12, "percentage": "0.725"},
        {"months_from": 12, "months_until": 24, "levels_below": 2},
        {"months_from": 24, "months_until": 30, "levels_below": 1},
        {"months_from": 30, "months_until": 33, "midpoint_to_destination": True},
        {"months_from": 33, "months_until": 36},
        {"months_from": 36, "months_until": None, "levels_below": 0},
    ]
    text = "\n".join(
        apprentice_lines([
            {"name": "standard", "destination_levels": ["4"], "periods": phases},
            {"name": "senza_fasi", "destination_levels": ["2", "3"]},
        ])
    )
    assert '??? note "Per il livello 4"' in text
    assert '??? note "Per i livelli 2, 3: senza fasi"' in text
    assert "| 0 | 12 | 72,5% del livello finale |" in text
    assert "| 12 | 24 | 2 livelli sotto |" in text
    assert "| 24 | 30 | un livello sotto |" in text
    assert "| 30 | 33 | a metà tra il livello di partenza e quello finale |" in text
    assert "| 33 | 36 | non indicata |" in text
    assert "| 36 | fine | come il livello finale |" in text
    assert "Le fasi non sono nei dati." in text
    assert apprentice_lines([]) == []


@pytest.mark.parametrize(
    ("name", "months", "title"),
    [
        ("professionalizzante_18m", 18, ": professionalizzante, 18 mesi"),
        ("professionalizzante_24_mesi", 24, ": professionalizzante, 24 mesi"),
        ("professionalizzante_36", 36, ": professionalizzante, 36 mesi"),
        ("L3-terme-36m", 36, ": L3-terme, 36 mesi"),
        ("apprendistato I4 32mesi", 32, ": apprendistato I4, 32 mesi"),
        ("professionalizzante_2", 36, ": professionalizzante 2"),
        ("professional_level_three", 36, ""),
        ("standard", 36, ""),
    ],
)
def test_apprentice_tracks_are_named_in_words(
    name: str, months: int, title: str
) -> None:
    """Months read as months; a number that is not the length stays."""
    track = {
        "name": name,
        "destination_levels": ["4"],
        "periods": [{"months_from": 0, "months_until": months}],
    }
    assert f'    ??? note "Per il livello 4{title}"' in apprentice_lines([track])


@pytest.mark.parametrize(("amount", "said"), [("51.65", True), (None, False)])
def test_other_fixed_elements_are_mentioned_when_a_level_has_one(
    amount: str | None, said: bool
) -> None:
    """The base pay sentence does not claim the two elements are all."""
    level = _level("A", 1, *_TWO_DATES)
    level["fixed_allowances"] = [
        _fixed("EDR", ("2025-01-01", "10.33")),
        _fixed("IND_FUN", ("2025-01-01", amount)),
    ]
    text = "\n".join(minimum_lines(_contract([level], "2026-06-01")))
    assert ("anche altre voci fisse" in text) is said


def test_the_clause_states_are_explained() -> None:
    """Each word of the last column has its meaning above the tables."""
    text = "\n".join(clause_lines("commercio-confcommercio", {}))
    for state in [*clauses.STATES.values(), "lettura da completare"]:
        assert f"- **{state}:** " in text


def test_every_clause_of_the_census_is_counted_once() -> None:
    """The topics hold all the rows of the contract, in the order of the page."""
    lines = clause_lines("commercio-confcommercio", {})
    heads = [line for line in lines if line.startswith("??? note")]
    names = [head.split('"')[1].split(":")[0] for head in heads]
    assert names == [topic for topic in TOPICS if topic in names]
    counts = [int(head.split(": ")[1].split()[0]) for head in heads]
    assert sum(counts) == 130


def test_a_contract_without_a_census_says_so(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An agreement with a missing census is not shown as empty."""
    # Every bundled agreement now has a census; simulate one without it.
    monkeypatch.setattr(clauses, "load_census", lambda _ccnl_id: None)
    lines = clause_lines("universita-aran", {})
    text = "Il testo non è ancora stato letto clausola per clausola."
    assert f"    {text}" in lines


def test_every_label_has_a_topic_of_the_page() -> None:
    """No clause can fall out of the page for a topic it does not list."""
    assert {entry["topic"] for entry in institute_labels().values()} <= set(TOPICS)


def _open_part(page: str) -> list[str]:
    """Return the headings before the clauses, the part a reader sees open.

    Returns:
        The second-level headings, in the order of the page.
    """
    head = page.split("## Cosa prevede il contratto", maxsplit=1)[0]
    return [line for line in head.splitlines() if line.startswith("## ")]


def test_the_open_part_holds_the_five_topics_in_order() -> None:
    """Pay, raises, monthly payments, ferie and expiry; the rest is closed."""
    page = card_page(_data("commercio-confcommercio"), "commercio-confcommercio")
    assert _open_part(page) == [
        "## Minimo per livello",
        "## Scatti di anzianità",
        "## Mensilità",
        "## Ferie",
        "## Scadenza del contratto",
    ]
    head = page.split("## Cosa prevede il contratto", maxsplit=1)[0]
    for closed in ("Paga oraria", "Fonte dei minimi", "Apprendistato"):
        assert closed not in head
    assert "[Simula un anno]" in head
    rest = page.split("## Cosa prevede il contratto")[1].splitlines()[1:]
    assert all(not line or line.startswith(("??? ", "    ")) for line in rest)


def test_ferie_start_from_the_first_tier_not_from_the_default() -> None:
    """A new hire reads the first tier; an end date is the last day it holds."""
    rules = {
        "default_annual_days": "28",
        "entitlement_tiers": [
            {"service_months_min": 36, "annual_days": "28"},
            {
                "service_months_min": 0,
                "annual_days": "26",
                "valid_until": "2027-01-01",
            },
            {"service_months_min": 0, "annual_days": "45", "role": "radiazioni"},
        ],
    }
    lines = leave_lines({"leave_rules": rules}, "2026-06-01")
    assert "| All'inizio | 26 |" in lines
    assert "| Dopo 3 anni | 28 |" in lines
    assert not any("45" in line for line in lines)
    assert "28 giorni di ferie all'anno, a tempo pieno." in lines
    ended = leave_lines({"leave_rules": rules}, "2027-02-01")
    assert "| All'inizio | 28 |" in ended


def test_ferie_without_a_first_tier_start_from_the_default() -> None:
    """Months that are not whole years stay months; decimals are Italian."""
    rules = {
        "default_annual_days": "22.5",
        "entitlement_tiers": [{"service_months_min": 61, "annual_days": "25"}],
        "week_days_annual_days": [{"days": 6, "annual_days": "27"}],
    }
    lines = leave_lines({"leave_rules": rules}, "2026-06-01")
    assert "| All'inizio | 22,5 |" in lines
    assert "| Dopo 61 mesi | 25 |" in lines
    assert "- Con la settimana di 6 giorni: 27 giorni." in lines


def test_ferie_name_the_groups_that_differ() -> None:
    """Rules of a category show even when the contract has no general ones."""
    work_rules = {
        "leave_rules_by_category": {"impiegato": {"default_annual_days": "22"}},
        "subsector_rules": {
            "concia": {"leave_rules": {"default_annual_days": "21"}},
        },
    }
    lines = leave_lines(work_rules, "2026-06-01")
    assert "- Categoria impiegato: 22 giorni." in lines
    level = {"leave_rules_by_level": {"OV1": {"default_annual_days": "26"}}}
    assert "- Livello OV1: 26 giorni." in leave_lines(level, "2026-06-01")
    assert "- Settore concia: 21 giorni." in lines
    missing = "I giorni di ferie non sono nei dati di questa pagina."
    assert missing not in lines
    assert missing in leave_lines({}, "2026-06-01")


def test_monthly_payments_and_expiry_say_what_the_data_hold() -> None:
    """A category with its own number shows; a missing expiry is not invented."""
    lines = monthly_lines({
        "additional_months": {"periods": [{"value": "14"}]},
        "additional_months_by_category": {
            "operaio": {"periods": [{"value": "12"}]},
            "quadro": {"periods": [{"value": 14}]},
        },
    })
    assert "Per la categoria operaio: 12." in lines
    assert not any("quadro" in line for line in lines)
    assert "tredicesima e la quattordicesima" in lines[2]
    missing = expiry_lines({}, "2026-06-01")
    assert "La data di scadenza non è nei dati di questa pagina." in missing
    dated = expiry_lines({"validity": {"valid_until": "2027-03-31"}}, "2026-06-01")
    assert "Il contratto indica come scadenza il 31 marzo 2027." in dated


@pytest.mark.parametrize(
    ("checked", "passed"),
    [("2027-03-30", False), ("2027-03-31", False), ("2027-04-01", True), (None, False)],
)
def test_an_expiry_before_the_last_check_is_flagged(
    checked: str | None, passed: bool
) -> None:
    """The expiry day still holds; without a check nothing is said of it."""
    lines = expiry_lines({"validity": {"valid_until": "2027-03-31"}}, checked)
    assert ("verifica se il contratto è stato rinnovato" in lines[2]) is passed


def _fixed(code: str, *amounts: tuple[str, str | None]) -> dict[str, Any]:
    ends = [start for start, _ in amounts[1:]] + [None]
    return {
        "code": code,
        "monthly": {
            "periods": [
                {"valid_from": start, "valid_until": end, "value": value}
                for (start, value), end in zip(amounts, ends, strict=True)
            ]
        },
    }


_TWO_DATES = (("2025-01-01", "1000"), ("2027-01-01", "1100"))


@pytest.mark.parametrize(
    ("allowances", "total"),
    [
        ([_fixed("EDR", ("2025-01-01", "10.33"))], "1.010,33 €"),
        (
            [
                _fixed("CONTINGENZA", ("2025-01-01", "500")),
                _fixed("EDR", ("2025-01-01", "10.33")),
            ],
            "1.510,33 €",
        ),
        ([], None),
        ([_fixed("EDR", ("2027-01-01", "10.33"))], None),
        (
            [
                _fixed("CONTINGENZA", ("2025-01-01", "500")),
                _fixed("EDR", ("2025-01-01", None)),
            ],
            None,
        ),
        ([_fixed("EDR", ("2025-01-01", "10"), ("2027-01-01", "11"))], None),
    ],
)
def test_the_sum_shows_only_when_every_part_is_known(
    allowances: list[dict[str, Any]], total: str | None
) -> None:
    """A missing, unknown or later-changing element leaves the sum out."""
    levels = [_level("A", 2, *_TWO_DATES), _level("B", 1, *_TWO_DATES)]
    levels[0]["fixed_allowances"] = [_fixed("EDR", ("2025-01-01", "10.33"))]
    levels[1]["fixed_allowances"] = allowances
    lines = minimum_lines(_contract(levels, "2026-06-01"))
    assert ("Minimo più contingenza ed EDR dal" in lines[4]) is (total is not None)
    if total is not None:
        assert f"| {total} | [Segnala]" in lines[7]


def test_no_sum_without_a_check_or_an_amount_in_force() -> None:
    """The sum needs a real last check and amounts in force on it."""
    level = _level("A", 1, *_TWO_DATES)
    level["fixed_allowances"] = [_fixed("EDR", ("2025-01-01", "10.33"))]
    unchecked = _contract([level], "2026-06-01")
    unchecked["verification"] = {}
    for data in (unchecked, _contract([level], "2024-01-01")):
        assert "Minimo più contingenza" not in minimum_lines(data)[4]


def test_ferie_that_change_read_as_one_block_per_period() -> None:
    """Table and working weeks of each period stand under its dates."""
    tier = {"service_months_min": 0, "annual_days": "26", "valid_until": "2027-01-01"}
    rules = {
        "default_annual_days": "28",
        "entitlement_tiers": [
            tier,
            {"service_months_min": 36, "annual_days": "28"},
            {**tier, "role": "radiazioni", "valid_until": "2028-01-01"},
        ],
        "week_days_annual_days": [
            {
                "days": 6,
                "annual_days": "32",
                "entitlement_tiers": [
                    {"annual_days": "30", "valid_until": "2027-01-01"}
                ],
            }
        ],
    }
    lines = leave_lines({"leave_rules": rules}, "2026-06-01")
    old = lines.index("**Fino al 31 dicembre 2026**")
    new = lines.index("**Dal 1° gennaio 2027**")
    assert "| All'inizio | 26 |" in lines[old:new]
    assert "- Con la settimana di 6 giorni: 30 giorni." in lines[old:new]
    assert "28 giorni di ferie all'anno, a tempo pieno." in lines[new:]
    assert "- Con la settimana di 6 giorni: 32 giorni." in lines[new:]
    assert not any("2028" in line for line in lines)


def test_ferie_with_two_changes_name_the_middle_period() -> None:
    """A period between two changes states both its dates."""
    tiers = [
        {"annual_days": "20", "valid_until": "2027-01-01"},
        {"annual_days": "21", "valid_from": "2027-01-01", "valid_until": "2028-01-01"},
        {"annual_days": "22", "valid_from": "2028-01-01"},
    ]
    rules = {"default_annual_days": "22", "entitlement_tiers": tiers}
    lines = leave_lines({"leave_rules": rules}, "2026-06-01")
    middle = lines.index("**Dal 1° gennaio 2027 fino al 31 dicembre 2027**")
    assert lines[middle + 2] == "21 giorni di ferie all'anno, a tempo pieno."


def test_ferie_of_a_week_and_of_a_rota_show_what_holds_later() -> None:
    """A week keeps its own change of days; a rota states its days."""
    week = {
        "days": 6,
        "annual_days": "32",
        "entitlement_tiers": [
            {"annual_days": "30", "valid_until": "2027-01-01"},
        ],
    }
    rules = {
        "default_annual_days": "28",
        "week_days_annual_days": [week],
        "rota_annual_days": [{"rota": "5+2", "annual_days": "22"}],
    }
    lines = leave_lines({"leave_rules": rules}, "2026-06-01")
    assert "- Con la settimana di 6 giorni: 30 giorni." in lines
    assert "- Con la settimana di 6 giorni: 32 giorni." in lines
    assert "- Con il turno 5 + 2: 22 giorni." in lines


def test_ferie_that_become_permits_do_not_read_as_a_loss() -> None:
    """The metalworkers' extra days turn into hours of permit in 2027."""
    page = card_page(_data("metalmeccanico-federmeccanica"), "x")
    after = page.split("**Dal 1° gennaio 2027**")[1].split("## Scadenza")[0]
    assert "20 giorni di ferie all'anno, a tempo pieno." in after
    assert (
        "I giorni in più per anzianità diventano permessi: 8 ore dopo 10 anni,"
        " 40 ore dopo 18 anni."
    ) in after
