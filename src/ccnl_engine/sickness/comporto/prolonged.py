"""The comporto prolungato some sickness histories reach."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["ProlongedBand", "ProlongedComporto"]


class ProlongedBand(BaseModel):
    """The comporto prolungato of the workers of one seniority band.

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            band applies.
        comporto_days: Calendar days of sickness the job is kept for.
        full_pay_days: Full-pay days of the pay count in the comporto
            prolungato, when the CCNL raises them (Unionmeccanica-Confapi
            art. 55 point 3: 3, 4.5 and 6 months); ``None`` keeps the band's.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    comporto_days: int = Field(ge=1)
    full_pay_days: int | None = Field(default=None, ge=1)


class ProlongedComporto(BaseModel):
    """A longer comporto that some sickness histories reach.

    Federmeccanica Sez. Quarta Titolo VI art. 2 and Confimi art. 48: the
    comporto prolungato applies to one continuous illness, interrupted by
    at most one return of no more than ``single_return_days``; when at least
    two illnesses lasted each ``long_illness_days`` or more; and when an
    illness of ``long_illness_days`` or more is running as the comporto
    breve ends.  The illnesses are those of the window of the cumulation.

    Attributes:
        bands: Seniority bands, in increasing seniority; the first starts
            at 0 months.
        long_illness_days: Continuous days that make an illness long.
        single_return_days: Days of the one return that keeps an illness
            continuous.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[ProlongedBand, ...] = Field(min_length=1)
    long_illness_days: int = Field(ge=1)
    single_return_days: int = Field(ge=1)

    def limit(self, past: list[int], current: int, gap: int | None, months: int) -> int:
        """Return the comporto prolungato a history reaches, else zero.

        Args:
            past: Days of each earlier illness of the window, in order.
            current: Days of the illness running.
            gap: Days between the last earlier illness and the running one.
            months: Completed months of seniority.

        Returns:
            :meth:`days_of` the seniority for one continuous illness (no
            earlier one, or one return of at most ``single_return_days``),
            two long illnesses, or a long running one; zero otherwise.
        """
        long = self.long_illness_days
        longs = sum(1 for days in (*past, current) if days >= long)
        single = len(past) == 1 and gap is not None and gap <= self.single_return_days
        if not past or single or longs >= 2 or current >= long:
            return self.days_of(months)
        return 0

    def full_pay_of(self, months: int) -> int | None:
        """Return the full-pay days of the comporto prolungato at ``months``.

        Returns:
            The ``full_pay_days`` of the highest band the seniority reaches.
        """
        return self._band(months).full_pay_days

    def _band(self, months: int) -> ProlongedBand:
        reached = [b for b in self.bands if b.seniority_months_from <= months]
        return reached[-1] if reached else self.bands[0]

    def days_of(self, months: int) -> int:
        """Return the comporto prolungato of ``months`` of seniority.

        Returns:
            The days of the highest band the seniority reaches.
        """
        return self._band(months).comporto_days
