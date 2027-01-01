"""The review plan groups the CCNLs by sector and orders them."""

from __future__ import annotations

from scripts.documentation.review_plan.generate import (
    FIRST_ROUND,
    PAGE,
    Agreement,
    agreements,
    build_page,
    main,
)


def _agreement(slug: str, sector: str, workers_: int, weak: int) -> Agreement:
    return Agreement(slug, sector, workers_, "draft", None, None, False, weak, 0, 0)


def test_groups_follow_workers_then_weak_rules() -> None:
    """The larger group first; within it, the larger CCNL first."""
    page = build_page([
        _agreement("a", "small", 10, 9),
        _agreement("b", "big", 100, 0),
        _agreement("c", "big", 50, 5),
    ])

    assert page.index("## big") < page.index("## small")
    assert page.index("`b`") < page.index("`c`")


def test_the_bundled_plan_has_every_ccnl_and_every_anchor() -> None:
    """137 CCNLs in eight groups, the ten of the first round as anchors."""
    items = agreements()
    page = build_page(items)

    assert len(items) == 137
    assert len({a.sector for a in items}) == 10
    assert {a.slug for a in items} >= FIRST_ROUND
    assert page.count("(riferimento)") == len(FIRST_ROUND)


def test_the_page_speaks_to_maintainers_with_italian_states() -> None:
    """One introduction, and the states named as on the other pages."""
    page = build_page([_agreement("a", "small", 10, 0)])

    assert page.count("Questa pagina serve a chi mantiene i dati.") == 1
    assert page.count("ricondotte per prime alla fonte") == 1
    assert "| 📝 Bozza |" in page
    assert "| draft |" not in page


def test_the_committed_page_is_up_to_date() -> None:
    """Regenerate with the script after any change of the bundle."""
    assert PAGE.read_text(encoding="utf-8") == build_page(agreements())
    assert main(["--check"]) == 0
