"""The 2026 municipal list as it stood before it closed on 20 December.

The bundled list was retrieved after the closing, so the rates it holds are
final.  The rows of a list still open are provisional: a comune without a
delibera of the year carries the rates of the year before with an ``assumed``
record.  These copies of the bundled table keep that path of the engine
under test, as it will run on the list of the next year.
"""

from __future__ import annotations

from functools import cache
from typing import TYPE_CHECKING

from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.surtax.loaders import load_surtax_rules

if TYPE_CHECKING:
    from italian_payroll_engine.surtax.models import SurtaxRules

_CARRIED = RuleProvenance(
    status=ProvenanceStatus.ASSUMED,
    transformation="The rates of 2025 stay in force until the 2026 list closes.",
)


@cache
def open_list(code: str) -> SurtaxRules:
    """Return the 2026 tables with the row of one comune carried from 2025.

    Args:
        code: Belfiore code of the comune.

    Returns:
        The rules, the same object at every call as the bundle gives.
    """
    rules = load_surtax_rules(2026)
    carried = rules.comunale[code].model_copy(
        update={"rates_year": 2025, "provenance": _CARRIED}
    )
    return rules.model_copy(update={"comunale": {**rules.comunale, code: carried}})


class OpenListRepository(BundledKnowledgeRepository):
    """The bundled repository with one comune still without a 2026 delibera."""

    def __init__(self, code: str) -> None:
        """Keep the comune whose row is carried.

        Args:
            code: Belfiore code of the comune.
        """
        self._code = code

    def load_surtax_rules(self, year: int) -> SurtaxRules:
        """Return the surtax tables, those of 2026 with the row carried.

        Returns:
            The rules of ``year``.
        """
        if year == 2026:
            return open_list(self._code)
        return super().load_surtax_rules(year)
