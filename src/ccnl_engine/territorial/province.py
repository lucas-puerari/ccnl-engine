"""Province codes of the place of work."""

from __future__ import annotations

import re

from ccnl_engine.errors import InvalidInputError
from ccnl_engine.validators import require_str

__all__ = ["check_province_code"]

#: ISO 3166-2:IT province code: ``IT-`` and the two-letter sigla.
_PROVINCE_CODE = re.compile(r"IT-[A-Z]{2}")


def check_province_code(code: str | None) -> None:
    """Reject a work province that is not an ISO 3166-2:IT province code.

    Raises:
        InvalidInputError: When ``code`` is given and is not ``IT-`` and two
            upper-case letters (e.g. ``"IT-RG"`` for Ragusa).
    """
    field = "PeriodFacts.work_province"
    require_str(code, field, feature="territorial", optional=True)
    if code is not None and not _PROVINCE_CODE.fullmatch(code):
        msg = (
            "work_province must be an ISO 3166-2:IT province code, 'IT-' and "
            f"the two-letter sigla (e.g. 'IT-RG' for Ragusa); got {code!r}"
        )
        raise InvalidInputError(msg, field=field, feature="territorial")
