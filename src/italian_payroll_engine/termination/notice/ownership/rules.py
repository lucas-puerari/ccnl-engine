"""The notice of the employer doubled after a change of owner."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.band.models import NoticeBand
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["after_ownership_change"]


def after_ownership_change(
    band: NoticeBand, event: NoticeIndemnityEvent, terms: NoticeTerms
) -> NoticeBand:
    """Return the band of the employer soon after a change of owner.

    READINGS.  The act is the one received within the months of the clause.
    The notice doubled is the one the employer owes: the note to the article
    says it protects "il lavoratore sul piano del mantenimento del rapporto di
    lavoro", so a resignation keeps the plain notice.

    Returns:
        ``band`` with twice its months and days; ``band`` itself without a
        clause or a stated change, for another level, past the months and for
        a ground whose own notice stands.
    """
    rule = None if terms.rules is None else terms.rules.ownership_doubling
    changed = event.ownership_changed_on
    if rule is None or changed is None or terms.level not in rule.levels:
        return band
    if set(band.grounds) & set(rule.except_grounds):
        return band
    if event.received_on > day_after_months(changed, rule.within_months):
        return band
    return band.model_copy(update={"months": band.months * 2, "days": band.days * 2})
