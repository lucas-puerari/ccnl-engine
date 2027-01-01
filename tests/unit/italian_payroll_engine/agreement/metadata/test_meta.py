"""What the metadata of a CCNL may state for its sector."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.metadata.models import CCNLMeta
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl


def _meta(**changes: object) -> CCNLMeta:
    """Return the metadata of a private agreement, some facts changed.

    Returns:
        The validated metadata.
    """
    meta = load_ccnl("commercio-confcommercio").meta
    fields = {name: getattr(meta, name) for name in CCNLMeta.model_fields}
    return CCNLMeta.model_validate({**fields, **changes})


def _refusal(**changes: object) -> str:
    with pytest.raises(ValidationError) as caught:
        _meta(**changes)
    (error,) = caught.value.errors()
    assert error["type"] == "value_error"
    return error["msg"]


def test_a_family_outside_the_catalog_is_refused() -> None:
    """The error names the unknown family."""
    family = _meta().family

    message = _refusal(family=family.model_copy(update={"id": "no-such-family"}))

    assert "['no-such-family']" in message


@pytest.mark.parametrize("value", [True, False])
def test_public_funds_are_for_the_public_administrations(value: bool) -> None:
    """A private employer enrols nobody, and stating so is wrong too."""
    assert "public funds" in _refusal(public_life_insurance=value)
    public = _meta(
        tax_sector=TaxSector.PUBBLICA_AMMINISTRAZIONE,
        inps_sectors=None,
        public_life_insurance=value,
    )
    assert public.public_life_insurance is value


def test_the_inps_sectors_include_the_tax_sector() -> None:
    """The default sector of a run must be one of those listed."""
    own = _meta().tax_sector
    others = tuple(sector for sector in TaxSector if sector is not own)[:2]

    assert "must include the tax_sector" in _refusal(inps_sectors=others)
    assert _meta(inps_sectors=(own, others[0])).inps_sectors == frozenset({
        own,
        others[0],
    })
