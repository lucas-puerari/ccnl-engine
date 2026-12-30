"""The register links source evidence without copying its detail."""

from __future__ import annotations

from typing import TYPE_CHECKING

from scripts.documentation.contract_page.evidence import tail_section

if TYPE_CHECKING:
    from pathlib import Path


def test_links_are_relative_to_the_repository_data(tmp_path: Path) -> None:
    """Link existing data, indicate missing evidence and include an example."""
    census = "src/italian_payroll_engine/knowledge/census/sample.json"
    example = "docs/examples/agreement/sample/example.py"
    packet = (
        "tests/knowledge/italian_payroll_engine/period/validation_packet/"
        "sample_month.json"
    )
    for path in (census, example, packet):
        file = tmp_path / path
        file.parent.mkdir(parents=True)
        file.touch()

    page = "\n".join(tail_section("sample", tmp_path))

    assert "## Prove { #prove }" in page
    assert f"/blob/main/{census})" in page
    assert "Esame del testo: assente" in page
    assert "### Confronti { #confronti }" in page
    assert (
        f"[month](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/{packet})"
        in page
    )
    assert "Casi di riferimento: nessuno." in page
    assert f'--8<-- "{example}"' in page
    assert "## Esempio in Python" not in tail_section("other", tmp_path)
