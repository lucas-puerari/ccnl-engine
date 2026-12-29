"""Typed documentary inventory, separate from the bundle's seeded census.

Each survey is a reviewed reading of the signed text, not an inference from
capabilities, limitations or the generated census. Missing files stay missing.
"""

from __future__ import annotations

import json
from datetime import date  # noqa: TC003 - Pydantic evaluates this at runtime.
from pathlib import Path
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.census.models import (
    Census,
    Requirement,
    RuleState,
)

DIRECTORY = Path(__file__).with_name("surveys")


class SignedText(BaseModel):
    """The signed edition examined, identified by its source bytes."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    url: str = Field(pattern=r"^https://")
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    version: str = Field(min_length=1)
    signed_on: date


class Quoted(BaseModel):
    """Where a clause stands in a surveyed text, to check it again.

    ``text`` is the index of the edition in ``Survey.texts``, ``page`` the
    page of its PDF and ``quote`` a verbatim passage of that page:
    :mod:`scripts.completeness.quotes` finds it again in the text, so the
    reading can be repeated for a clause the engine does not read yet.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)
    text: int = Field(default=0, ge=0)
    page: int | None = Field(default=None, ge=1)
    quote: str = ""


class Institute(Quoted):
    """Applicable institute/variant and its clause; ids link census rows."""

    id: str = Field(min_length=1)
    variant: str = Field(min_length=1)
    clause: str = Field(min_length=1)
    requirement_ids: tuple[str, ...] = ()


class Exclusion(Quoted):
    """Out-of-scope institute with a clause and a concrete reason."""

    institute: str = Field(min_length=1)
    clause: str = Field(min_length=1)
    reason: str = Field(min_length=1)


class Survey(BaseModel):
    """Reviewed perimeter of one CCNL; empty censuses require an explicit check."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    ccnl_id: str = Field(min_length=1)
    texts: tuple[SignedText, ...] = Field(min_length=1)
    institutes: tuple[Institute, ...] = ()
    exclusions: tuple[Exclusion, ...] = ()
    perimeter_verified: bool = False
    perimeter_reason: str = ""

    @model_validator(mode="after")
    def valid_perimeter(self) -> Self:
        """Reject ambiguous or unreasoned verification.

        Returns:
            The validated survey.

        Raises:
            ValueError: When the perimeter, the institute and variant keys or
                the text of a quoted clause are invalid.
        """
        if self.perimeter_verified and not self.perimeter_reason.strip():
            msg = "perimeter verification requires a reason"
            raise ValueError(msg)
        keys = [(row.id, row.variant) for row in self.institutes]
        if len(set(keys)) != len(keys):
            msg = "duplicate survey institute and variant"
            raise ValueError(msg)
        quoted = (*self.institutes, *self.exclusions)
        if any(row.text >= len(self.texts) for row in quoted):
            msg = "a quoted clause names a text the survey does not list"
            raise ValueError(msg)
        return self


def load_survey(ccnl_id: str) -> Survey | None:
    """Read the reviewed inventory.

    Returns:
        The survey, or None when no reading was recorded.

    Raises:
        ValueError: When the survey belongs to another CCNL.
    """
    path = DIRECTORY / f"{ccnl_id}.json"
    if not path.exists():
        return None
    survey = Survey.model_validate(json.loads(path.read_text(encoding="utf-8")))
    if survey.ccnl_id != ccnl_id:
        msg = f"survey {path}: wrong CCNL id"
        raise ValueError(msg)
    return survey


def _institute_gaps(
    institute: Institute, rows: dict[str, Requirement]
) -> tuple[list[str], set[str]]:
    """Return missing mappings/scenarios and matched row ids for one institute.

    A row needs a scenario unless it is ``not_applicable``: the contract
    excludes the variant and the row states where, like an exclusion.

    Returns:
        The errors and the matching requirement ids.
    """
    gaps: list[str] = []
    matched: set[str] = set()
    if not institute.requirement_ids:
        gaps.append(f"survey {institute.id}: no requirement")
    for row_id in institute.requirement_ids:
        row = rows.get(row_id)
        if row is None or (row.institute, row.variant) != (
            institute.id,
            institute.variant,
        ):
            gaps.append(f"survey {institute.id}: no matching requirement {row_id}")
            continue
        matched.add(row_id)
        # A not_applicable row is an exclusion with its reason, nothing to run.
        if not row.scenarios and row.state is not RuleState.NOT_APPLICABLE:
            gaps.append(f"survey {institute.id}: no scenario {row_id}")
    return gaps, matched


def survey_gaps(survey: Survey | None, census: object) -> tuple[str, ...]:
    """Check every surveyed institute against its census and scenarios.

    Returns:
        Reasons a survey does not warrant completeness.
    """
    if survey is None:
        return ("survey missing",)
    if not isinstance(census, Census):
        return ("survey has no census",)
    gaps: list[str] = []
    if not survey.perimeter_verified:
        gaps.append("survey perimeter not verified")
    rows = {row.id: row for row in census.requirements}
    mapped: set[str] = set()
    for institute in survey.institutes:
        errors, matches = _institute_gaps(institute, rows)
        gaps.extend(errors)
        mapped.update(matches)
    gaps.extend(f"census {row_id}: not surveyed" for row_id in rows.keys() - mapped)
    if not rows and not survey.perimeter_verified:
        gaps.append("empty census: perimeter not verified")
    return tuple(sorted(gaps))
