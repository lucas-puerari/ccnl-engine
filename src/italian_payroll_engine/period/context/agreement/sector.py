"""Select the INPS sector the employer is classified in.

INPS classifies an employer by the activity it carries out (art. 49 L.
88/1989), whatever CCNL it applies.  A CCNL whose employers belong to more
than one sector lists them; for any other of the industria, the terziario or
the artigianato, the firm INPS puts in the industria or in the terziario
states it, and a run without a stated sector does not change.
"""

from __future__ import annotations

from italian_payroll_engine.agreement.facade import CCNL, TaxSector
from italian_payroll_engine.errors import InvalidInputError

#: Sectors of a private firm INPS tells apart by its activity alone.
_BY_ACTIVITY = frozenset({TaxSector.INDUSTRIA, TaxSector.TERZIARIO})


def _own_sectors(ccnl: CCNL) -> frozenset[TaxSector]:
    """Return the sectors an employer may state for a CCNL that lists none.

    A firm that enters the artigianato owes its bilateral wage-integration
    fund, which the CCNL would have to hold; one with a fund of its own
    activity (Studi professionali, Poste) or under the CIGO of the building
    crafts is not of another sector.

    Returns:
        The sector of the CCNL, with industria and terziario where only the
        activity of the firm tells them apart.
    """
    meta, fund = ccnl.meta, ccnl.parameters.solidarity_fund
    own = frozenset({meta.tax_sector})
    if meta.cigo_activity_default is not None:
        return own
    if meta.tax_sector is TaxSector.ARTIGIANATO:
        return own | _BY_ACTIVITY
    if meta.tax_sector in _BY_ACTIVITY and fund is None:
        return _BY_ACTIVITY
    return own


def with_employer_sector(
    ccnl: CCNL, stated: TaxSector | None
) -> tuple[CCNL, tuple[TaxSector, ...]]:
    """Return the CCNL read in the INPS sector of the employer.

    A CCNL applied by employers of more than one INPS sector
    (``CCNLMeta.inps_sectors``), or by one INPS classifies apart from the
    others by its activity, is read in the sector the employer states,
    so every rule that follows the sector (INPS rates, sickness cover, the
    Fondo Tesoreria) follows the classification of the employer.  The fund
    of the artisan firms (FSBA) is not owed outside the artigianato.

    Returns:
        The CCNL, with ``tax_sector`` the stated sector, and the sectors
        left open when the CCNL lists several and none is stated.

    Raises:
        InvalidInputError: When an employer of the CCNL cannot be classified
            in the stated sector.
    """
    meta = ccnl.meta
    if stated is None:
        return ccnl, tuple(sorted(meta.inps_sectors or ()))
    allowed = meta.inps_sectors or _own_sectors(ccnl)
    if stated not in allowed:
        msg = (
            f"EmployerProfile.inps_sector is {stated}, but the employers of "
            f"{meta.ccnl_id} are classified in {', '.join(sorted(allowed))}"
        )
        raise InvalidInputError(
            msg,
            field="EmployerProfile.inps_sector",
            feature="inps_employer",
            ruleset=meta.ccnl_id,
        )
    if stated is meta.tax_sector:
        return ccnl, ()
    sector_meta = meta.model_copy(update={"tax_sector": stated})
    update: dict[str, object] = {"meta": sector_meta}
    if meta.inps_sectors is None:
        update["parameters"] = ccnl.parameters.model_copy(
            update={"solidarity_fund": None}
        )
    return ccnl.model_copy(update=update), ()
