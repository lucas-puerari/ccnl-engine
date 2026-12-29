"""Hand checks against signed Art. 16 c. 5 (2020 p. 42) and Art. 4 C (R25 p. 26)."""

from decimal import Decimal


def test_under_sixteen_calendar_leave_is_for_every_adolescent() -> None:
    """Thirty calendar days for every adolescent under sixteen.

    «Per gli adolescenti che non hanno compiuto i 16 anni ...
    30 giorni di calendario». Art. 2 c. 10 separately says
    «per gli apprendisti di età inferiore a 16 anni».
    Thirty *working* days is a competing conversion, not the signed entitlement.
    """
    minimum = Decimal("1614.73")
    daily = minimum * 8 / 173
    five_day_equivalent = Decimal(30) * 5 / 7
    extra_over_four_weeks = (five_day_equivalent - 20) * daily
    alternative_extra = (Decimal(30) - 20) * daily
    assert round(extra_over_four_weeks, 2) == Decimal("106.67")
    assert round(alternative_extra, 2) == Decimal("746.70")
    assert round(alternative_extra - extra_over_four_weeks, 2) == Decimal("640.03")


def test_small_firm_forklift_date_is_a_declared_competing_reading() -> None:
    """Specific forklift date versus small-firm deferral.

    R25: «Per le aziende ... fino a 30 ... 1° giugno 2028»;
    then «A partire dal 1° gennaio 2027 ... carrellista ... dopo dodici mesi».
    The express later date is read as a special rule, including small employers.
    """
    h, g = Decimal("1796.11"), Decimal("1883.45")
    h_substitute, g_substitute = Decimal(33), Decimal(35)
    assert g - h == Decimal("87.34")
    assert (g + g_substitute) - (h + h_substitute) == Decimal("89.34")
