"""Translate a certified initial job profile into its contractual pay grade."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_PREFIX = "profile:"
_FIELD = "Employment.level_code"
_FEATURE = "base_salary"


class ProfileGrade(BaseModel):
    """The grade, legal category and pay roles of a documented job profile.

    The employer certifies the profile, including professional credentials and
    type of establishment. A profile that has bed bands also uses the licensed
    beds of the worker's establishment. Bounds are inclusive.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    level: str
    category: WorkerCategory
    from_day: date
    minimum_beds: int | None = Field(default=None, ge=1)
    maximum_beds: int | None = Field(default=None, ge=1)
    pay_roles: frozenset[str] = frozenset()
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _bounds(self) -> Self:
        """Check the inclusive bed bounds.

        Returns:
            The profile-grade rule.

        Raises:
            ValueError: When minimum beds exceeds maximum beds.
        """
        low, high = self.minimum_beds, self.maximum_beds
        if low is not None and high is not None and low > high:
            msg = "a profile's minimum beds cannot exceed its maximum"
            raise ValueError(msg)
        return self

    def includes(self, day: date, beds: int | None) -> bool:
        """Check the date and applicable size band of a declared profile.

        Returns:
            Whether the date and beds select this particular grade.
        """
        low, high = self.minimum_beds, self.maximum_beds
        if day < self.from_day:
            return False
        if beds is None:
            return low is None and high is None
        return (low is None or beds >= low) and (high is None or beds <= high)


def with_entry_profile(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> PeriodCalculationRequest:
    """Resolve an explicitly selected entry profile before pricing pay.

    Returns:
        The request with its contractual grade and legal category, or the
        original request when it states the grade directly.

    Raises:
        InvalidInputError: When the classification cannot be selected exactly.
    """
    if not request.level_code.startswith(_PREFIX):
        return request
    key = request.level_code.removeprefix(_PREFIX)
    month = request.period_id
    day = date(month.year, month.month, 1)
    beds = request.employer.licensed_beds
    bands = ccnl.parameters.entry_profiles.get(key, ())
    matches = [grade for grade in bands if grade.includes(day, beds)]
    if (
        beds is None
        and not matches
        and any(
            grade.from_day <= day and (grade.minimum_beds or grade.maximum_beds)
            for grade in bands
        )
    ):
        msg = "this contractual profile requires the establishment's licensed beds"
        raise InvalidInputError(
            msg, field="EmployerProfile.licensed_beds", feature=_FEATURE
        )
    if len(matches) != 1:
        msg = "state an in-force contractual profile and its licensed beds if required"
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
    (grade,) = matches
    if request.category is not None and request.category is not grade.category:
        msg = "the declared legal category contradicts the certified profile"
        raise InvalidInputError(msg, field="Employment.category", feature=_FEATURE)
    roles = (
        (request.roles or frozenset()) | grade.pay_roles
        if grade.pay_roles
        else request.roles
    )
    return replace(
        request, level_code=grade.level, category=grade.category, roles=roles
    )
