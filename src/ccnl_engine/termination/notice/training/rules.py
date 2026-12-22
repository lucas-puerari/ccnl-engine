"""The resignation band lengthened by the training of the worker."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.termination.notice.band.models import NoticeBand
    from ccnl_engine.termination.notice.training.models import TrainingExtension

__all__ = ["extended", "extension"]

_MONTH_DAYS = Decimal(30)


def extension(
    extensions: tuple[TrainingExtension, ...],
    level: str,
    category: WorkerCategory | None,
    hours: Decimal,
    months_of_service: int,
    received_on: date,
) -> TrainingExtension | None:
    """Return the extension of the worker for ``hours`` of training and a service.

    Returns:
        The first extension of the level and category in force on ``received_on`` whose
        hours ``hours`` exceed and whose ceiling the service does not
        exceed; ``None`` without one.
    """
    return next(
        (
            e
            for e in extensions
            if e.concerns(level, category)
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
