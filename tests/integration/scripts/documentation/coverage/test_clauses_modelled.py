"""The coverage index reports surveyed clauses separately from readiness."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING

from scripts.documentation.coverage import loaders

if TYPE_CHECKING:
    import pytest


def test_surveyed_clauses_count_only_closed_requirements(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The numerator counts closed rows and the denominator counts all rows."""
    census = SimpleNamespace(
        requirements=[
            SimpleNamespace(open=False),
            SimpleNamespace(open=True),
            SimpleNamespace(open=False),
        ]
    )
    monkeypatch.setattr(loaders, "load_census", lambda _id: census)
    monkeypatch.setattr(loaders, "load_survey", lambda _id: object())
    assert loaders.clauses_modelled("example") == "2 of 3"


def test_clauses_without_a_survey_are_not_counted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Even a census alone cannot establish that the text was surveyed."""
    monkeypatch.setattr(loaders, "load_census", lambda _id: object())
    monkeypatch.setattr(loaders, "load_survey", lambda _id: None)
    assert loaders.clauses_modelled("example") == "not surveyed"
    monkeypatch.setattr(loaders, "load_census", lambda _id: None)
    monkeypatch.setattr(loaders, "load_survey", lambda _id: object())
    assert loaders.clauses_modelled("example") == "not surveyed"
