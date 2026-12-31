"""The payment year selects display citations, not fiscal attribution."""

from __future__ import annotations

from italian_payroll_engine.provenance.statute.citations import income_tax_citation


def test_legacy_citations_are_retained_before_2027() -> None:
    """The migration must not change an earlier payment's reference."""
    assert income_tax_citation("Art. 15 TUIR", 2026) == "Art. 15 TUIR"


def test_article_and_comma_changes_preserve_other_sources() -> None:
    """Both orders, co. and c., and other statutes may appear together."""
    assert income_tax_citation(
        "TUIR art. 51 c. 2 lett. c); Art. 13 co. 1 TUIR; "
        "art. 21 c. 4 TUIR; Art. 15 TUIR; art. 23 c. 3 DPR 600/1973",
        2027,
    ) == (
        "art. 53 c. 2 lett. b) D.Lgs. 117/2026; Art. 13 c. 1 D.Lgs. 117/2026; "
        "art. 23 c. 4 D.Lgs. 117/2026; Art. 14 D.Lgs. 117/2026; "
        "art. 23 c. 3 DPR 600/1973"
    )


def test_unknown_citation_is_not_guessed() -> None:
    """Neither unknown commas nor unsupported articles are relabelled."""
    text = "Art. 51 c. 99 TUIR and Art. 66 TUIR."
    assert income_tax_citation(text, 2027) == text


def test_new_references_are_not_remapped() -> None:
    """Result assembly can see a citation already selected upstream."""
    text = "art. 19 c. 1 lett. b D.Lgs. 117/2026"
    assert income_tax_citation(text, 2028) == text
