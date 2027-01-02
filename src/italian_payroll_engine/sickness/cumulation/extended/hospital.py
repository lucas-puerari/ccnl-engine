"""Job-protection extension for a certified hospital relapse at the ordinary limit."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment


class HospitalRelapseProtection(BaseModel):
    """Extra job-protection days, independent of the ordinary sick-pay clock."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    extra_days: int = Field(gt=0)
    provenance: RuleProvenance


def relapse_protection(treatment: CumulativeTreatment, day: date, limit: int) -> int:
    """Check whether a certified prolonged stay straddles the ordinary limit.

    The ongoing episode must be a relapse, and its serious-illness fact must
    certify that the prolonged stay qualifies. The stay cannot start after
    the ordinary protection has already run out. Once earned, the extension
    survives the end of the stay; a later unpaid leave is a separate approval.

    Returns:
        The extra job-protection days, or zero without a qualifying stay.
    """
    rule, episode = treatment.cumulation.hospital_relapse, treatment.episode
    if (
        rule is None
        or episode.relapse_of is None
        or episode.serious_illness is not True
    ):
        return 0
    for start, end in episode.hospital_stays or ():
        if start > day:
            break
        if (
            treatment.comporto_count(start - timedelta(days=1))
            < limit
            <= treatment.comporto_count(min(day, end))
        ):
            return rule.extra_days
    return 0
