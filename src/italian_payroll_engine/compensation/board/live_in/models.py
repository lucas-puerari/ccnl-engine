"""The shares of the pay a CCNL values the board of a live-in worker at.

Commercio art. 233 (2026 text, PDF p. 237): "In caso di carenza di norme
locali, il valore del vitto e dell'alloggio è stabilito nelle seguenti
misure": board and lodging half of the retribuzione di fatto of art. 212,
board of two meals a third, board of one meal a quarter, lodging a fifth.
The bundle holds each share as the divisor of the pay (2, 3, 4, 5), so a
third is exact.
"""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries

__all__ = ["LiveInBoardShares"]


class LiveInBoardShares(BaseModel):
    """Divisors of the monthly pay that value the board of a live-in worker.

    Attributes:
        board_and_lodging: Divisor of the board with lodging.
        two_meals: Divisor of the board of two meals a day.
        one_meal: Divisor of the board of one meal a day.
        lodging: Divisor of the lodging.

    Raises:
        ValueError: When a divisor is not above zero.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    board_and_lodging: TimeSeries
    two_meals: TimeSeries
    one_meal: TimeSeries
    lodging: TimeSeries

    @model_validator(mode="after")
    def _check_divisors(self) -> Self:
        series = (self.board_and_lodging, self.two_meals, self.one_meal, self.lodging)
        for divisors in series:
            for period in divisors.periods:
                if period.value is not None and period.value <= 0:
                    msg = f"live-in board divisor {period.value} is not above zero"
                    raise ValueError(msg)
        return self
