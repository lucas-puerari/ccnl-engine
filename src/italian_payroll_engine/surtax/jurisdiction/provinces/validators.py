"""Province of a municipality to its region, for the domicilio fiscale.

The MEF list of the addizionale comunale names the province of each
municipality (column ``PR``, the sigla automobilistica); the bundled
municipal table of the tax year keeps it as ``ComunaleEntry.provincia``.
This map takes a province to the region code of
:data:`~italian_payroll_engine.surtax.jurisdiction.types.REGION_CODES` (``IT-BZ`` and
``IT-TN`` for the autonomous provinces), so a comune and a regione stated
together can be checked against each other.

Source: ISTAT, Elenco dei codici e delle denominazioni delle unità
territoriali (Elenco-comuni-italiani.csv, retrieved 2026-12-11, sha256
57eaf945182fc64fa05f80f1a5fb2a84cff55ebde2af6e3947a731776e7809e0), columns
"Sigla automobilistica" and "Denominazione Regione": 107 provinces.  The MEF
list of 2026 retrieved on 28 December 2026 also names the provinces Sardinia
instituted again (L.R. 12 April 2021 n. 7): ``OT``, ``OG`` and ``VS``.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.surtax.table.models import ComunaleEntry

__all__ = ["PROVINCE_REGIONS", "check_domicile"]

#: Sigla of a province to the region code of its domicile.
PROVINCE_REGIONS: Mapping[str, str] = MappingProxyType({
    "AG": "IT-82",
    "AL": "IT-21",
    "AN": "IT-57",
    "AO": "IT-23",
    "AP": "IT-57",
    "AQ": "IT-65",
    "AR": "IT-52",
    "AT": "IT-21",
    "AV": "IT-72",
    "BA": "IT-75",
    "BG": "IT-25",
    "BI": "IT-21",
    "BL": "IT-34",
    "BN": "IT-72",
    "BO": "IT-45",
    "BR": "IT-75",
    "BS": "IT-25",
    "BT": "IT-75",
    "BZ": "IT-BZ",
    "CA": "IT-88",
    "CB": "IT-67",
    "CE": "IT-72",
    "CH": "IT-65",
    "CL": "IT-82",
    "CN": "IT-21",
    "CO": "IT-25",
    "CR": "IT-25",
    "CS": "IT-78",
    "CT": "IT-82",
    "CZ": "IT-78",
    "EN": "IT-82",
    "FC": "IT-45",
    "FE": "IT-45",
    "FG": "IT-75",
    "FI": "IT-52",
    "FM": "IT-57",
    "FR": "IT-62",
    "GE": "IT-42",
    "GO": "IT-36",
    "GR": "IT-52",
    "IM": "IT-42",
    "IS": "IT-67",
    "KR": "IT-78",
    "LC": "IT-25",
    "LE": "IT-75",
    "LI": "IT-52",
    "LO": "IT-25",
    "LT": "IT-62",
    "LU": "IT-52",
    "MB": "IT-25",
    "MC": "IT-57",
    "ME": "IT-82",
    "MI": "IT-25",
    "MN": "IT-25",
    "MO": "IT-45",
    "MS": "IT-52",
    "MT": "IT-77",
    "NA": "IT-72",
    "NO": "IT-21",
    "NU": "IT-88",
    "OG": "IT-88",
    "OR": "IT-88",
    "OT": "IT-88",
    "PA": "IT-82",
    "PC": "IT-45",
    "PD": "IT-34",
    "PE": "IT-65",
    "PG": "IT-55",
    "PI": "IT-52",
    "PN": "IT-36",
    "PO": "IT-52",
    "PR": "IT-45",
    "PT": "IT-52",
    "PU": "IT-57",
    "PV": "IT-25",
    "PZ": "IT-77",
    "RA": "IT-45",
    "RC": "IT-78",
    "RE": "IT-45",
    "RG": "IT-82",
    "RI": "IT-62",
    "RM": "IT-62",
    "RN": "IT-45",
    "RO": "IT-34",
    "SA": "IT-72",
    "SI": "IT-52",
    "SO": "IT-25",
    "SP": "IT-42",
    "SR": "IT-82",
    "SS": "IT-88",
    "SU": "IT-88",
    "SV": "IT-42",
    "TA": "IT-75",
    "TE": "IT-65",
    "TN": "IT-TN",
    "TO": "IT-21",
    "TP": "IT-82",
    "TR": "IT-55",
    "TS": "IT-36",
    "TV": "IT-34",
    "UD": "IT-36",
    "VA": "IT-25",
    "VB": "IT-21",
    "VC": "IT-21",
    "VE": "IT-34",
    "VI": "IT-34",
    "VR": "IT-34",
    "VS": "IT-88",
    "VT": "IT-62",
    "VV": "IT-78",
})


def check_domicile(
    comunale: Mapping[str, ComunaleEntry],
    year: int,
    regione: str | None,
    comune_belfiore: str | None,
) -> None:
    """Reject a comune and a regione that are not one domicilio fiscale.

    The two surtaxes are due where the worker is domiciled for tax purposes
    (D.Lgs. 446/1997 art. 50 c. 2, D.Lgs. 360/1998 art. 1 c. 4): a comune
    lies in one region.  Only a pair can be checked: a single code, a
    comune missing from the table of ``year`` or a row without its province
    passes.

    Args:
        comunale: Municipal table of the tax year.
        year: The tax year, named in the error.
        regione: Region code stated, or ``None``.
        comune_belfiore: Belfiore code stated, or ``None``.

    Raises:
        InvalidInputError: When the comune lies in another region in the
            MEF list of ``year``.
    """
    if regione is None or comune_belfiore is None:
        return
    entry = comunale.get(comune_belfiore)
    if entry is None or entry.provincia is None:
        return
    expected = PROVINCE_REGIONS.get(entry.provincia)
    if expected is None or expected == regione:
        return
    msg = (
        f"the domicilio fiscale is one place: comune {comune_belfiore} "
        f"({entry.nome}, {entry.provincia}) lies in region {expected} in the "
        f"{year} MEF list, not in regione {regione}; state the region of the "
        "comune, or only one of the two"
    )
    raise InvalidInputError(
        msg,
        field="PeriodFacts.regione",
        feature="addizionale_regionale",
        remediation=f"use regione={expected!r}",
    )
