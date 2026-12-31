"""The region of the domicilio fiscale, from the comune when not stated.

A comune lies in one region (D.Lgs. 446/1997 art. 50 c. 2): the MEF list
of the municipal surtax names the province of each comune, and the
province its region (:data:`~.provinces.PROVINCE_REGIONS`, Trento and
Bolzano apart).  A run that states the comune but not the region takes
it from there, before anything reads it.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.surtax.jurisdiction.provinces.validators import (
    PROVINCE_REGIONS,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["with_domicile_region"]


def with_domicile_region(
    request: PeriodCalculationRequest, repo: KnowledgeRepository
) -> PeriodCalculationRequest:
    """Return ``request`` with the region of its comune when it states none.

    The municipal table of the payment's year is read, then that of the
    competence year.

    Returns:
        ``request`` unchanged when it states the region, no comune, or a
        comune neither table maps to a province of a known region; else
        with ``regione`` set.
    """
    comune = request.comune_belfiore
    if request.regione is not None or comune is None:
        return request
    for year in dict.fromkeys((request.payment_date.year, request.period_id.year)):
        rules = repo.load_surtax_rules(year)
        entry = None if rules is None else rules.comunale.get(comune)
        region = None if entry is None else PROVINCE_REGIONS.get(entry.provincia or "")
        if region is not None:
            return replace(request, regione=region)
    return request
