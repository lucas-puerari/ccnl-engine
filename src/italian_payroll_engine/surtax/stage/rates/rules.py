"""Whether the municipal rates of a row are provisional for the tax year.

A row whose rates are of an earlier year stays provisional until the list
it comes from is closed for the tax year: its record is then not
``assumed``, and the earlier rates are those in force.  The same holds for
its exemption threshold, which may cancel the surtax.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus

if TYPE_CHECKING:
    from italian_payroll_engine.surtax.models import SurtaxRules
    from italian_payroll_engine.surtax.table.models import ComunaleEntry

__all__ = ["rates_status"]


def rates_status(entry: ComunaleEntry, surtax: SurtaxRules) -> tuple[int | None, bool]:
    """Return the year of the rates of ``entry`` and whether they are provisional.

    Returns:
        The year of the rates (the year before for advance rates, ``None``
        when the row does not say) and ``True`` when that year precedes the
        tax year and no closed list carries the rates into it.
    """
    rates_year = entry.rates_year
    record = entry.provenance
    carried = record is not None and record.status is not ProvenanceStatus.ASSUMED
    in_force = (
        rates_year is not None and not surtax.comunale_rates_are_advance and carried
    )
    if surtax.comunale_rates_are_advance:
        rates_year = surtax.year - 1
    provisional = rates_year is not None and rates_year < surtax.year and not in_force
    return rates_year, provisional
