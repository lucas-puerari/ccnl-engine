"""Who pays the INPS indemnities of a seasonal worker (D.L. 663/1979 art. 1 c. 6)."""

from __future__ import annotations

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import FixedTerm, NaspiExclusion, Permanent
from italian_payroll_engine.sickness.seasonal.rules import paid_by_inps, payer_notice

_SEASONAL = FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL)
_ORDINARY = FixedTerm(naspi_exclusion=NaspiExclusion.NONE, peak_period=False)
_UNSTATED = FixedTerm(naspi_exclusion=NaspiExclusion.NONE)


@pytest.mark.parametrize(
    ("contract", "advanced", "expected"),
    [
        (Permanent(), None, False),
        (Permanent(), False, False),
        (_SEASONAL, False, True),
        (_SEASONAL, None, None),
        (_SEASONAL, True, False),
        (_ORDINARY, False, False),
        (_ORDINARY, None, False),
        (_UNSTATED, False, None),
        (_UNSTATED, None, False),
        (_UNSTATED, True, False),
    ],
)
def test_inps_pays_a_stated_season_where_the_clause_says_so(
    contract: Permanent | FixedTerm, advanced: bool | None, expected: bool | None
) -> None:
    """Unknown is a stated season without a clause, or a clause without the season."""
    assert paid_by_inps(contract, advanced) is expected


@pytest.mark.parametrize(
    ("advanced", "end", "cause", "fact"),
    [
        (
            None,
            "the clause of this CCNL has not been read",
            IssueCause.RULE,
            None,
        ),
        (
            False,
            "state FixedTerm.naspi_exclusion and peak_period",
            IssueCause.FACT,
            "peak_period",
        ),
    ],
)
def test_an_unknown_payer_has_a_notice(
    advanced: bool | None, end: str, cause: IssueCause, fact: str | None
) -> None:
    """The run asks for the contract when the clause is known."""
    (notice,) = payer_notice(None, advanced, "maternity_leave")
    assert notice.code == "inps_seasonal_payer_unknown"
    assert notice.message == (
        "INPS pays the seasonal workers directly unless the CCNL has the employer "
        "advance the indemnity (D.L. 663/1979 art. 1 c. 6); "
        f"{end}: the employer advances it meanwhile"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert (notice.cause, notice.fact) == (cause, fact)
    assert notice.capability == "maternity_leave"
    assert not notice.blocks


@pytest.mark.parametrize("direct", [True, False])
def test_a_known_payer_has_no_notice(direct: bool) -> None:
    """Nothing to say when the payer is known."""
    assert payer_notice(direct, None, "sickness") == ()
