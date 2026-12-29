"""The contract generator refuses untranslated census institutes."""

from __future__ import annotations

import pytest

from scripts.documentation.contract_page.generate import DATA_DIR
from scripts.documentation.contract_page.labels import (
    institute_labels,
    require_labels,
    validate_census_labels,
)


def test_missing_label_reports_institute_name() -> None:
    """An unknown institute cannot silently appear under a generic caption."""
    with pytest.raises(ValueError, match="missing_institute"):
        require_labels({"missing_institute"}, {})


def test_missing_topic_reports_institute_name() -> None:
    """A label without its assigned topic is incomplete."""
    with pytest.raises(ValueError, match="base_salary"):
        require_labels({"base_salary"}, {"base_salary": {"label": "Minimo"}})


def test_every_bundled_census_has_a_label() -> None:
    """Validate the census labels used by the generator for all contracts."""
    assert len(institute_labels()) > 1000
    for path in DATA_DIR.glob("*.json"):
        validate_census_labels(path.stem)
