"""The resignation band lengthened by the training of the worker."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.period.inputs import TerminationCause

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.termination.notice.band.models import NoticeBand
    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.services import NoticeTerms
    from italian_payroll_engine.termination.notice.training.models import (
        TrainingExtension,
    )

__all__ = ["by_role", "extended", "extension"]

_MONTH_DAYS = Decimal(30)


def extension(
    extensions: tuple[TrainingExtension, ...],
    terms: NoticeTerms,
    hours: Decimal,
    months_of_service: int,
    received_on: date,
) -> TrainingExtension | None:
    """Return the extension of the worker for ``hours`` of training and a service.

    Returns:
        The first extension of the level, category and roles of ``terms`` in
        force on ``received_on`` whose hours ``hours`` exceed and whose
        ceiling the service does not exceed; ``None`` without one.
    """
    return next(
        (
            e
            for e in extensions
            if e.concerns(terms.level, terms.category, terms.roles or frozenset())
            and hours > e.more_than_hours
            and (e.up_to_months is None or months_of_service <= e.up_to_months)
            and (e.acts_from is None or e.acts_from <= received_on)
        ),
        None,
    )


def extended(band: NoticeBand, added: TrainingExtension) -> NoticeBand:
    """Return ``band`` with the months and days of ``added``.

    Returns:
        The band, its stated indemnity grown by the same months, a day a
        thirtieth.
    """
    indemnity = band.indemnity_months
    if indemnity is not None:
        indemnity += added.months + Decimal(added.days) / _MONTH_DAYS
    return band.model_copy(
        update={
            "months": band.months + added.months,
            "days": band.days + added.days,
            "indemnity_months": indemnity,
        }
    )


def by_role(rules: NoticeRules, terms: NoticeTerms, cause: TerminationCause) -> bool:
    """Return whether the notice of the level for ``cause`` is by role.

    Returns:
        ``True`` when a band of the level is for roles, or on a resignation
        after some training an extension of it is.
    """
    trained = cause is TerminationCause.RESIGNATION and bool(terms.training_hours)
    return any(
        b.roles
        and terms.level in b.levels
        and cause in b.causes
        and (not b.grounds or terms.ground in b.grounds)
        for b in rules.bands
    ) or (
        trained
        and any(e.roles and terms.level in e.levels for e in rules.training_extensions)
    )
