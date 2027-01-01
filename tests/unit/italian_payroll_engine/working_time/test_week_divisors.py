"""The hourly divisor of the normal week: 168, 182 or 195.

Commercio Confcommercio (Testo Unico 30 July 2019, Art. 211, p. 197) and
Terziario Confesercenti (Art. 211, p. 156): "La quota oraria della
retribuzione, sia normale che di fatto, si ottiene dividendo l'importo
mensile per i seguenti divisori convenzionali: a) 168, per il personale la
cui durata normale di lavoro è di 40 ore settimanali; b) 182, [...] di 42
ore settimanali; c) 195, [...] di 45 ore settimanali."

Two weekday overtime hours on 10 March 2026, level 4 (IV), normale
retribuzione 1,781.68, 15% (art. 149): 2 x 1.15 x 1,781.68 / divisor,
24.39 on 168, 22.52 on 182, 21.01 on 195.  A week of 37 hours has no
divisor of its own: the rate is not derived.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    WeeklyHours,
)
from italian_payroll_engine.working_time.week.rules import with_week_divisor


@pytest.mark.census("impianti-sportivi-sport")
@pytest.mark.parametrize(("week", "divisor"), [(40, 173), (45, 195)])
def test_the_sport_ccnl_divides_by_173_or_195(week: int, divisor: int) -> None:
    """Impianti sportivi Art. 120 (CCNL 2024-2026, p. 90): 173 for 40, 195 for 45."""
    ccnl = with_week_divisor(
        load_ccnl("impianti-sportivi-sport"), WeeklyHours(Decimal(week))
    )
    assert ccnl.parameters.hourly_divisor.value_at(date(2026, 3, 1)) == divisor


def test_fipe_ristorazione_collettiva_divides_the_44_hour_week_by_190() -> None:
    """Same Art. 160; the ruleset derives no hourly base, the divisor is read."""
    ccnl = with_week_divisor(
        load_ccnl("pubblici-esercizi-fipe-angem-ristorazione-collettiva"),
        WeeklyHours(Decimal(44)),
    )
    assert ccnl.parameters.hourly_divisor.value_at(date(2026, 3, 1)) == 190


@pytest.mark.census("autorimesse-ic35")
@pytest.mark.parametrize(("week", "divisor"), [(40, 173), (42, 182), (44, 191)])
def test_autorimesse_divides_by_the_divisor_of_the_role_week(
    week: int, divisor: int
) -> None:
    """Autorimesse Art. 40 (2022 text, p. 86): drivers 42 hours, custodians 44."""
    ccnl = with_week_divisor(load_ccnl("autorimesse-ic35"), WeeklyHours(Decimal(week)))
    assert ccnl.parameters.hourly_divisor.value_at(date(2026, 3, 1)) == divisor


@pytest.mark.parametrize(
    ("week", "divisor"),
    [
        ("38", 165),
        ("38.5", 167),
        ("39", 168),
        ("40", 168),
        ("42", 182),
        ("42.5", 184),
        ("43.5", 184),
        ("44", 184),
    ],
)
def test_the_ancc_divides_by_the_divisor_of_art_187(week: str, divisor: int) -> None:
    """Distribuzione cooperativa Art. 187 c. 2 (2011 official text, p. 201).

    The half-hour weeks: '167 [...] 38 ore e mezza', '184 [...] 42 ore e
    mezzo settimanali e fino a 44 ore'.
    """
    ccnl = with_week_divisor(
        load_ccnl("distribuzione-cooperativa-ancc"), WeeklyHours(Decimal(week))
    )
    assert ccnl.parameters.hourly_divisor.value_at(date(2026, 3, 1)) == divisor


@pytest.mark.parametrize(
    ("week", "hourly_rate"), [("38.5", "7.4038"), ("42.5", "6.7197")]
)
def test_ancc_half_hour_week_hourly_rate(week: str, hourly_rate: str) -> None:
    """Art. 187 half-hour week hourly rates.

    Level 4 March 2026 monthly 1,236.43 / 167 = 7.4038;
    / 184 = 6.7197 per hour, rounded to four decimal places.
    """
    day = date(2026, 3, 1)
    ccnl = with_week_divisor(
        load_ccnl("distribuzione-cooperativa-ancc"), WeeklyHours(Decimal(week))
    )
    monthly = next(
        level for level in ccnl.levels if level.code == "4"
    ).base_salary.value_at(day)
    divisor = ccnl.parameters.hourly_divisor.value_at(day)
    assert (monthly / divisor).quantize(Decimal("0.0001")) == Decimal(hourly_rate)
