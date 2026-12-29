"""The runs a competence year plan keys its facts and dates by.

:attr:`~italian_payroll_engine.year.competence.inputs.CompetenceYearPlan.periods` and
``payment_dates`` take a month 1-12 for its regular run, or a run id of the
year such as ``"2026-12-thirteenth"``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.collection.validators import mapping_of
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.validators import reject

if TYPE_CHECKING:
    from italian_payroll_engine.collection.validators import Item

__all__ = ["run_key", "runs_keyed"]

_FEATURE = "competence_year_plan"
_OWNER = "CompetenceYearPlan"


def _any_key(value: object, _path: str) -> object:
    return value


def run_key(year: int, key: object, path: str) -> str:
    """Return the run id a key names.

    A key that is neither a month 1-12 nor a run id of ``year`` is rejected
    with ``InvalidInputError``.

    Returns:
        The run id: the regular run of a month number, or the key itself.
    """
    if isinstance(key, int) and not isinstance(key, bool) and 1 <= key <= 12:
        return str(PayrollRunId(year=year, month=key, kind=RunKind.REGULAR))
    try:
        run_id = PayrollRunId.parse(key) if isinstance(key, str) else None
    except InvalidInputError:
        run_id = None
    if run_id is None or run_id.year != year:
        reject(
            path,
            f"keyed by a month 1-12 or a run id of {year} such as "
            f"'{year}-12-thirteenth'",
            key,
            feature=_FEATURE,
        )
    return str(run_id)


def runs_keyed[V](year: int, entries: object, name: str, item: Item[V]) -> dict[str, V]:
    """Return ``entries`` keyed by run id.

    Returns:
        One entry per run, keyed by its run id.

    Raises:
        InvalidInputError: When ``entries`` is not a mapping, a key is not a
            month or a run id of ``year``, two keys name the same run, or a
            value is rejected by ``item``.
    """
    path = f"{_OWNER}.{name}"
    validated = mapping_of(entries, path, _any_key, item, feature=_FEATURE)
    normalized: dict[str, V] = {}
    for key, value in validated.items():
        run_id = run_key(year, key, f"{path}[{key!r}]")
        if run_id in normalized:
            msg = (
                f"{name} names run {run_id!r} twice (by month and by run id); "
                "supply it once"
            )
            raise InvalidInputError(msg, field=f"{path}[{key!r}]", feature=_FEATURE)
        normalized[run_id] = value
    return normalized
