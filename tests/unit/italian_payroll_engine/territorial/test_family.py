"""The territorial family a CCNL declares for its provincial tables."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl


def _meta(**update: object) -> dict[str, object]:
    meta = load_ccnl("edilizia-ance").meta.model_dump(mode="json")
    return {**meta, **update}


def test_the_ance_ccnls_read_the_edilizia_industria_tables() -> None:
    """Operai and impiegati of the ANCE CCNL read one family; others none."""
    assert load_ccnl("edilizia-ance").meta.territorial_family == "edilizia-industria"
    impiegati = load_ccnl("edilizia-ance-impiegati").meta
    assert impiegati.territorial_family == "edilizia-industria"
    crafts = load_ccnl("edilizia-artigianato-cna").meta
    assert crafts.territorial_family == "edilizia-artigianato"
    assert load_ccnl("legno-arredamento-federlegno").meta.territorial_family is None


def test_a_kebab_case_family_is_accepted() -> None:
    """A family is a lower-case slug like the folder name."""
    meta_type = type(load_ccnl("edilizia-ance").meta)
    meta = meta_type.model_validate(_meta(territorial_family="edilizia-industria"))
    assert meta.territorial_family == "edilizia-industria"


@pytest.mark.parametrize("family", ["Edilizia", "edilizia_industria", "-edilizia", ""])
def test_a_malformed_family_is_rejected(family: str) -> None:
    """Upper case, underscores and empty slugs are not folder names."""
    meta_type = type(load_ccnl("edilizia-ance").meta)
    with pytest.raises(ValidationError):
        meta_type.model_validate(_meta(territorial_family=family))
