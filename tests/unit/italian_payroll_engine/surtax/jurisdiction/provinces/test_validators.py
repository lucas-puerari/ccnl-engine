"""A comune and a regione stated together are one domicilio fiscale."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.surtax.jurisdiction.provinces.validators import (
    PROVINCE_REGIONS,
    check_domicile,
)
from italian_payroll_engine.surtax.loaders import load_surtax_rules
from italian_payroll_engine.surtax.table.models import ComunaleEntry, SurtaxBracket

_COMUNALE = load_surtax_rules(2026).comunale
_ALGHERO = "A192"


def test_every_province_has_a_known_region() -> None:
    """110 provinces; Bolzano and Trento are their own surtax regions.

    Three are the provinces of Sardinia instituted again (Gallura, Ogliastra,
    Medio Campidano), beside the 107 of ISTAT.
    """
    assert len(PROVINCE_REGIONS) == 110
    assert {PROVINCE_REGIONS[p] for p in ("OT", "OG", "VS")} == {"IT-88"}
    assert PROVINCE_REGIONS["SS"] == "IT-88"
    assert (PROVINCE_REGIONS["BZ"], PROVINCE_REGIONS["TN"]) == ("IT-BZ", "IT-TN")
    assert {r.provincia for r in _COMUNALE.values()} == set(PROVINCE_REGIONS)


def test_alghero_in_sardinia_is_accepted() -> None:
    """Alghero (SS) lies in Sardegna, IT-88."""
    check_domicile(_COMUNALE, 2026, "IT-88", _ALGHERO)


def test_alghero_in_lombardy_is_rejected() -> None:
    """Two tables of two places: the pair is not a domicile."""
    with pytest.raises(InvalidInputError) as error:
        check_domicile(_COMUNALE, 2026, "IT-25", _ALGHERO)

    assert error.value.field == "PeriodFacts.regione"
    assert error.value.remediation == "use regione='IT-88'"
    assert "domicilio fiscale" in str(error.value)
    assert "A192 (Alghero, SS) lies in region IT-88" in str(error.value)
    assert "2026" in str(error.value)


@pytest.mark.parametrize(
    ("regione", "comune"),
    [
        ("IT-25", None),
        (None, _ALGHERO),
        (None, None),
        # Not in the table of the year: the surtax is unknown, not invalid.
        ("IT-25", "Z999"),
    ],
)
def test_a_single_known_jurisdiction_passes(
    regione: str | None, comune: str | None
) -> None:
    """Only a pair of known codes is checked."""
    check_domicile(_COMUNALE, 2026, regione, comune)


@pytest.mark.parametrize("provincia", [None, "ZZ"])
def test_a_row_without_a_known_province_passes(provincia: str | None) -> None:
    """No province, or one outside the map: nothing to check against."""
    row = ComunaleEntry(
        nome="Senza",
        provincia=provincia,
        brackets=(SurtaxBracket(up_to=None, rate=Decimal("0.008")),),
    )
    check_domicile({"Z998": row}, 2026, "IT-25", "Z998")
