"""Comporto rules of a CCNL: the sick days the job is kept for."""

from __future__ import annotations

import itertools
from collections.abc import Sequence
from datetime import date, timedelta
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.integration.contract.models import (
    ContractShareComporto,
)
from italian_payroll_engine.sickness.window.rules import (
    day_after_months,
    months_after,
    window_start,
)

__all__ = [
    "ApprenticeWindow",
    "ComportoBand",
    "ComportoCases",
    "ComportoExclusions",
    "ComportoWindow",
    "HospitalComportoRule",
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
        per_event: Whether ``max_days`` is of each continuous sickness
            event (the episodes with no day of work between them) instead
            of the window (Chimica art. 31 B, renewal of 2025: "Nel caso di
            unico evento morboso continuativo [...] fino a un massimo di 40
            giorni complessivi").
        once_from_onset: Use the first eligible event in the rolling window,
            with ``max_days`` measured from onset rather than pooled.
        therapy_from_onset_days: Longer onset span for stated therapy dates.
        pay_as_other_days: Whether the clause pays a day of a stay as any
            other day of the count, so that a stay changes the pay past the
            comporto alone (Unionchimica art. 45 B: the whole pay, 2/3 and a
            half by the days of illness, then "qualora il periodo di
            conservazione del posto [...] venisse superato per cause di
            degenze ospedaliere [...] 50%").
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    more_than_days: int = Field(ge=0)
    max_days: int = Field(ge=1)
    per_event: bool = False
    once_from_onset: bool = False
    therapy_from_onset_days: int | None = Field(default=None, ge=1)
    pay_as_other_days: bool = False
    provenance: RuleProvenance | None = None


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
        vertical_agreed_share: Share of the working days agreed in the 365
            days that end on the sick day, the comporto of a vertical or
            mixed part time in place of ``comporto_days`` (Commercio Art.
            89: "la metà delle giornate lavorative concordate"); ``None``
            for none.
        comporto_months: The comporto of one illness in calendar months, from
            its first day, in place of ``comporto_days`` (Commercio protocol
            2 art. 9: "fino ad un massimo di mesi 10"): the CCNL states no
            sum of several illnesses, and none is made.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    comporto_days: int | None = Field(default=None, ge=1)
    serious_comporto_days: int | None = Field(default=None, ge=1)
    oncological_comporto_days: int | None = Field(default=None, ge=1)
    vertical_agreed_share: Decimal | None = Field(default=None, gt=0, le=1)
    comporto_months: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def _one_length(self) -> Self:
        if (self.comporto_days is None) is (self.comporto_months is None):
            msg = "a comporto band states either comporto_days or comporto_months"
            raise ValueError(msg)
        return self

    def days_from(self, first: date) -> int:
        """Return the comporto of an illness that starts on ``first``, in days.

        Returns:
            ``comporto_days``, or the days of the calendar months.
        """
        if self.comporto_days is not None:
            return self.comporto_days
        return (day_after_months(first, self.comporto_months or 0) - first).days


class ComportoCases(BaseModel):
    """Cases a comporto leaves out whatever their length.

    Logistica, cooperative section art. 63 A cc. 12-13 (p. 100): the diseases
    of INPS circular 95/2016, the hospital stays, "certificati di
    convalescenza post ospedaliera nella misura massima di 7 (sette) giorni"
    and the illnesses of a certified disability
    (``SicknessEpisode.excluded_comporto_days``).

    Attributes:
        convalescence_max_days: Days of each convalescence after a stay left
            out, from its first one.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    convalescence_max_days: int = Field(ge=0)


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
            when the CCNL counts it over its own (Legno-lapidei art. 49: "12
            mesi in un periodo di 24" against 18); ``None`` uses the other.
        anchored: Whether the window opens on the first day of the first
            episode and the next one on the first sick day after it ends (ANAS
            art. 48 c. 2: "entro l'arco massimo di 48 mesi consecutivi. I
            termini si computano dal primo giorno del primo periodo di
            assenza"), instead of ending on the day: the day the arc ends on
            when an illness runs over it, its earlier days left in the arc
            before (maintainer decision of 2026-12-06, general criterion:
            worker-favourable reading; the texts are silent).
        calendar_years: Whether the window is of whole calendar years, the last
            that of the day (FISM art. 69: "nel periodo di 3 anni solari").
        cases_left_out: Whole cases left out of the sum, if any.
        exclusions: Days left out of the sum up to a maximum each
            (Igiene ambientale art. 43 B cc. 3-4), if any.
        apprentice: The comporto of an apprentice
            (``SicknessWorker.apprentice``) over the same window, if the CCNL
            sets its own.
        fixed_term_share: The comporto of a fixed-term contract at most, as a
            part of its planned length, if the CCNL sets one.
        seniority_after_months: Select this band on the day after the stated
            anniversary, rather than at its start ("oltre cinque anni").
    """

    comporto_days: int = Field(ge=1)
    window_months: int = Field(ge=1)
    hospital_excluded: bool = False
    window_days: int | None = Field(default=None, ge=1)
    serious_window_months: int | None = Field(default=None, ge=1)
    anchored: bool = False
    calendar_years: bool = False
    cases_left_out: ComportoCases | None = None
    exclusions: ComportoExclusions | None = None
    apprentice: ApprenticeWindow | None = None
    fixed_term_share: ContractShareComporto | None = None
    seniority_after_months: int | None = Field(default=None, ge=1)

    def first_day(self, day: date, spans: Sequence[tuple[date, date]] = ()) -> date:
        """Return the first day of the window that holds ``day``.

        Args:
            day: The sick day.
            spans: First and last days of the episodes, for an anchored
                window.

        Returns:
            For an anchored window with ``spans``, the first sick day of the
            arc that holds ``day``; else ``window_days - 1`` days before
            ``day`` when the window counts days, or 1 January of its first
            calendar year, else the start of the ``window_months`` ending on it.
        """
        known = sorted(span for span in spans if span[0] <= day)
        if self.anchored and known:
            first = known[0][0]
            while day >= (end := months_after(first, self.window_months)):
                later = (max(start, end) for start, last in known if last >= end)
                first = min(later, default=day)
            return first
        if self.calendar_years:
            return date(day.year + 1 - self.window_months // 12, 1, 1)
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
