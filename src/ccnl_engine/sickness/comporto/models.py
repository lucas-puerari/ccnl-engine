"""Comporto rules of a CCNL: the sick days the job is kept for."""

import itertools
from collections.abc import Sequence
from datetime import date, timedelta

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.sickness.window.rules import months_after, window_start

__all__ = [
    "ApprenticeWindow",
    "ComportoBand",
    "ComportoExclusions",
    "ComportoWindow",
    "HospitalComportoRule",
    "ProlongedBand",
    "ProlongedComporto",
    "check_windows",
    "window_of",
    "window_of_illness",
]


class HospitalComportoRule(BaseModel):
    """Hospital stays left out of the comporto count.

    Concia art. 60 B: "non saranno tenuti in considerazione i periodi di
    ricovero ospedaliero di durata superiore a 5 giorni [...] continuativi
    di calendario fino ad un massimo di 60 complessivi".

    Attributes:
        more_than_days: A stay counts when it lasts more than these
            consecutive days.
        max_days: Days of such stays left out at most, over the window.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    more_than_days: int = Field(ge=0)
    max_days: int = Field(ge=1)


class ComportoExclusions(BaseModel):
    """Days a comporto window leaves out of its count, up to a maximum each.

    Igiene ambientale art. 43 B c. 3: the hospital stays, day hospital
    included, "non si computano [...] fino ad un massimo complessivo di 120
    giorni di calendario nel medesimo arco temporale"; c. 4: for a serious
    illness, the stays and the days of its therapies up to 300.

    Attributes:
        hospital_max_days: Days of the hospital stays of an illness that is
            not serious left out at most over the window, whatever their
            length.
        serious_max_days: Days of the hospital stays and of the therapy days
            (``SicknessEpisode.excluded_comporto_days``) of a serious illness
            (``SicknessEpisode.serious_illness``) left out at most; its stays
            count here, not against ``hospital_max_days``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hospital_max_days: int = Field(ge=1)
    serious_max_days: int = Field(ge=1)


class ApprenticeWindow(BaseModel):
    """The comporto of an apprentice over the window of the other workers.

    Igiene ambientale art. 14 c. 14: 240 days, "i periodi di franchigia per
    ricovero ospedaliero e/o day hospital sono pari rispettivamente a 80 e
    200 giorni".

    Attributes:
        comporto_days: Sick days the job of an apprentice is kept for.
        exclusions: The capped exclusions of an apprentice, if any.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    comporto_days: int = Field(ge=1)
    exclusions: ComportoExclusions | None = None


class ProlongedBand(BaseModel):
    """The comporto prolungato of the workers of one seniority band.

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            band applies.
        comporto_days: Calendar days of sickness the job is kept for.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    comporto_days: int = Field(ge=1)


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

    def days_of(self, months: int) -> int:
        """Return the comporto prolungato of ``months`` of seniority.

        Returns:
            The days of the highest band the seniority reaches.
        """
        reached = [b for b in self.bands if b.seniority_months_from <= months]
        return (reached[-1] if reached else self.bands[0]).comporto_days


class ComportoBand(BaseModel):
    """Comporto of one illness for the workers of one seniority band.

    ABI Art. 66 c. 1: "l'impresa conserva il posto e l'intero trattamento
    economico [...] per" 6, 8, 12, 15, 18, 22 months by seniority up to 5,
    10, 15, 20, 25 years and over.

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            band applies; ``0`` for the first.
        comporto_days: Sick days of the illness and the relapses it
            continues the job is kept for; a day past them is outside what
            the CCNL integrates.
        serious_comporto_days: Extended limit for a documented serious
            illness (ABI Art. 66 c. 4 or Studi Art. 120).
        oncological_comporto_days: Different oncological limit when the
            agreement distinguishes it from other serious diagnoses (ABI).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    comporto_days: int = Field(ge=1)
    serious_comporto_days: int | None = Field(default=None, ge=1)
    oncological_comporto_days: int | None = Field(default=None, ge=1)


class ComportoWindow(ComportoBand):
    """Comporto summed over the sick days of the months that end on the day.

    A per-episode CCNL may pay each illness on its own and still end the
    job past a total of sick days over a window: Edilizia ANCE Art. 26,
    "Nel caso di più malattie o ricadute nella stessa malattia, l'operaio
    ha diritto alla conservazione del posto per un periodo massimo
    complessivo di nove mesi nell'arco di 20 mesi consecutivi", 12 months
    in 24 above three and a half years of seniority.

    Attributes:
        window_months: Months ending on the day whose sick days are summed,
            against the ``comporto_days`` of the band.
        hospital_excluded: Whether the days of the hospital stays the
            episodes state are left out of the sum (Federcasa art. 51 c. 3:
            "Ai soli fini del presente comma vanno esclusi i periodi di
            degenza ospedaliera"); the comporto of one illness still counts
            them.
        window_days: Days counted back from the day, that day included, in
            place of ``window_months`` when the CCNL counts days (Studi art.
            121: "un periodo di 365 giorni partendo a ritroso dell'ultimo
            evento morboso"); ``None`` uses the months.
        serious_window_months: Months of the window of a serious illness,
            when the CCNL counts it over its own (Legno-lapidei artigianato
            art. 49, renewal 2022: "12 mesi in un periodo di 24 mesi
            consecutivi" against 18); ``None`` uses ``window_months``.
        anchored: Whether the window opens on the first day of the first
            episode and the next one on the first episode after it ends (ANAS
            art. 48 c. 2: "entro l'arco massimo di 48 mesi consecutivi. I
            termini si computano dal primo giorno del primo periodo di
            assenza"), instead of ending on the day.
        exclusions: Days left out of the sum up to a maximum each
            (Igiene ambientale art. 43 B cc. 3-4), if any.
        apprentice: The comporto of an apprentice
            (``SicknessWorker.apprentice``) over the same window, if the CCNL
            sets its own.
    """

    window_months: int = Field(ge=1)
    hospital_excluded: bool = False
    window_days: int | None = Field(default=None, ge=1)
    serious_window_months: int | None = Field(default=None, ge=1)
    anchored: bool = False
    exclusions: ComportoExclusions | None = None
    apprentice: ApprenticeWindow | None = None

    def first_day(self, day: date, starts: Sequence[date] = ()) -> date:
        """Return the first day of the window that holds ``day``.

        Args:
            day: The sick day.
            starts: First days of the episodes, for an anchored window.

        Returns:
            For an anchored window with ``starts``, the first episode start
            of the arc that holds ``day``; else ``window_days - 1`` days
            before ``day`` when the window counts days, else the start of
            the ``window_months`` ending on it.
        """
        known = sorted(s for s in starts if s <= day)
        if self.anchored and known:
            first = known[0]
            while day >= (end := months_after(first, self.window_months)):
                first = next(s for s in known if s >= end)
            return first
        if self.window_days is not None:
            return day - timedelta(days=self.window_days - 1)
        return window_start(day, 0, self.window_months)


def check_windows(windows: Sequence[ComportoBand]) -> None:
    """Check that bands or ``windows`` start at 0 months and increase.

    Raises:
        ValueError: When they do not.
    """
    starts = [w.seniority_months_from for w in windows]
    increasing = all(b > a for a, b in itertools.pairwise(starts))
    if starts and (starts[0] != 0 or not increasing):
        msg = f"comporto windows must start at 0 months and increase; got {starts}"
        raise ValueError(msg)


def window_of[Band: ComportoBand](windows: Sequence[Band], months: int) -> Band | None:
    """Return the band or window of a seniority of ``months`` completed months.

    Returns:
        The last one whose start is at most ``months``, ``None`` without
        any.
    """
    held = [w for w in windows if w.seniority_months_from <= months]
    return held[-1] if held else None


def window_of_illness(
    windows: Sequence[ComportoWindow], months: int, *, serious: bool
) -> ComportoWindow | None:
    """Return the window of a seniority of ``months`` and of the illness.

    Returns:
        The window of :func:`window_of`, over its ``serious_window_months``
        for a serious illness that has them; ``None`` without any.
    """
    found = window_of(windows, months)
    if found is None or not serious or found.serious_window_months is None:
        return found
    return found.model_copy(update={"window_months": found.serious_window_months})
