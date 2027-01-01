"""Price the work of the run with the supplement rates the employer states."""

from __future__ import annotations

from calendar import monthrange
from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.models import TimeSupplements
from italian_payroll_engine.working_time.supplement.employer.inputs import RateUnit
from italian_payroll_engine.working_time.supplement.models import SupplementBand

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.working_time.supplement.employer.inputs import (
        SecondLevelRate,
    )

__all__ = ["with_second_level_rates"]

#: A day priced by another rate, or after the end of the agreement.
_REPLACED = SalaryGapKind.NOT_APPLICABLE


def _end(rate: SecondLevelRate) -> date | None:
    """Return the first day after ``rate``.

    Returns:
        The day after ``valid_until``, its last one; ``None`` while open.
    """
    return None if rate.valid_until is None else rate.valid_until + timedelta(days=1)


def _series(rate: SecondLevelRate) -> TimeSeries:
    """Return the value of ``rate`` by day.

    Returns:
        The rate on its days, ``not_applicable`` after the last one.
    """
    end = _end(rate)
    paid = ValidityPeriod(valid_from=rate.valid_from, valid_until=end, value=rate.rate)
    if end is None:
        return TimeSeries(periods=(paid,))
    after = ValidityPeriod(valid_from=end, valid_until=None, gap_kind=_REPLACED)
    return TimeSeries(periods=(paid, after))


def _band(rate: SecondLevelRate) -> SupplementBand:
    agreement = f"{rate.agreement.value} agreement"
    document = SourceDocument(
        document_id=f"employer-{rate.agreement.value}-agreement",
        title=f"The employer's {agreement} (EmployerProfile.second_level_rates)",
        kind=SourceKind.ALTRO,
    )
    return SupplementBand(
        code=f"EMPLOYER_{rate.work.value.upper()}",
        description=f"{rate.work.value} supplement of the {agreement}",
        work=rate.work,
        rate=_series(rate),
        fixed_per_hour=rate.unit is RateUnit.PER_HOUR,
        per_shift=rate.unit is RateUnit.PER_SHIFT,
        hours_paid_apart=rate.hours_paid_apart,
        provenance=RuleProvenance(
            status=ProvenanceStatus.DERIVED,
            location=SourceLocation(source_document=document, section=agreement),
            transformation="A rate the employer states for its agreement.",
        ),
    )


def _without(series: TimeSeries, first: date, after: date | None) -> TimeSeries:
    """Return ``series`` with no value from ``first`` to the day before ``after``.

    Returns:
        The same periods outside the days taken out, ``not_applicable`` in them.
    """
    periods: list[ValidityPeriod] = []
    for period in series.periods:
        end = period.valid_until
        cuts = [
            day
            for day in (first, after)
            if day is not None
            and period.valid_from < day
            and (end is None or day < end)
        ]
        starts, stops = (period.valid_from, *cuts), (*cuts, end)
        for start, stop in zip(starts, stops, strict=True):
            if first <= start and (after is None or start < after):
                gap = ValidityPeriod(
                    valid_from=start, valid_until=stop, gap_kind=_REPLACED
                )
                periods.append(gap)
            else:
                kept = {"valid_from": start, "valid_until": stop}
                periods.append(period.model_copy(update=kept))
    return TimeSeries(periods=tuple(periods))


def _paid_in(band: SupplementBand, days: tuple[date, ...]) -> bool:
    """Return whether ``band`` prices any of ``days``.

    Returns:
        ``True`` when its series has a value on one of them.
    """
    periods = (band.rate.period_at(day) for day in days)
    return any(p is not None and not p.is_gap for p in periods)


def with_second_level_rates(
    ccnl: CCNL, level_code: str, rates: tuple[SecondLevelRate, ...], day: date
) -> CCNL:
    """Return the CCNL with the employer's rates in place of its bands of the work.

    Each day of the month is priced on its own: a rate that starts or ends
    inside the month leaves the other days to the CCNL. On a day two rates
    price, the one that names the level wins, then the one that starts later.

    Args:
        ccnl: The CCNL of the run.
        level_code: Level of the worker.
        rates: The rates of the employer's agreements.
        day: A day of the competence month.

    Returns:
        ``ccnl`` unchanged when no rate applies in the month; else a copy
        whose supplement bands of each priced work are the employer's on the
        days of their agreement.
    """
    last = monthrange(day.year, day.month)[1]
    days = tuple(day.replace(day=d) for d in range(1, last + 1))
    paid = sorted(
        (r for r in rates if any(r.applies_to(level_code, d) for d in days)),
        key=lambda r: (bool(r.levels), r.valid_from),
    )
    work = ccnl.work_rules
    if not paid or work is None:
        return ccnl
    supplements = work.time_supplements or TimeSupplements()
    bands = supplements.supplement_bands
    for rate in paid:
        left = (
            b
            if b.work is not rate.work
            else b.model_copy(
                update={"rate": _without(b.rate, rate.valid_from, _end(rate))}
            )
            for b in bands
        )
        bands = (
            *(b for b in left if b.work is not rate.work or _paid_in(b, days)),
            _band(rate),
        )
    changed = supplements.model_copy(update={"supplement_bands": bands})
    rules = work.model_copy(update={"time_supplements": changed})
    return ccnl.model_copy(update={"work_rules": rules})
