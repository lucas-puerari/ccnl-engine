"""A takeover of the ratei with the public imports only.

Commercio level 4, taken over on 31 March 2026 with one rateo of the June
quattordicesima matured and none paid.  The balances name the ratei with
:class:`ImportedRatei`; the state stored as JSON reads back the same, and
the year resumed on it pays four ratei: one imported, April to June.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from ccnl_engine import PayrollEngine
from ccnl_engine.inputs import (
    ExtraMonthKind,
    ImportedRatei,
    InpsBaseYtd,
    OpeningBalances,
    PaymentId,
    stored_imported_state,
    stored_state_from_json,
    stored_state_to_json,
)
from tests.knowledge.ccnl_engine.builders_configuration import commercio_l4, year

_ENGINE = PayrollEngine.bundled()


def test_the_imported_ratei_survive_storage_and_are_paid() -> None:
    """One rateo imported and three matured after: 594.58, stored or not."""
    balances = OpeningBalances(
        tax_year=2026,
        payments=tuple(
            PaymentId.parse(f"2026-0{m}-regular@2026-0{m}-28") for m in (1, 2, 3)
        ),
        inps_bases=(InpsBaseYtd(2026, Decimal(6000), Decimal(0)),),
        recoveries=(),
        surtax_obligations=(),
        extra_month_windows=(
            ImportedRatei(
                kind=ExtraMonthKind.FOURTEENTH,
                payment_year=2026,
                through=date(2026, 3, 31),
                matured=Decimal(1),
            ),
        ),
    )
    state = _ENGINE.import_opening_balances(balances)
    read = stored_state_from_json(stored_state_to_json(stored_imported_state(state)))
    assert read.state == state

    result = _ENGINE.calculate_competence_year(
        year(commercio_l4(), opening_state=read.state)
    )
    fourteenth = next(
        r
        for r in result.period_results
        if r.run is not None and r.run.run_id == "2026-06-fourteenth"
    )
    assert fourteenth.period_gross == Decimal("594.58")
