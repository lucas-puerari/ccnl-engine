"""The indemnity of the notice not given, Metalmeccanico Federmeccanica C3.

C3, 2158.26 EUR a month plus five seniority increments of 29.64 (hired 1
January 2016): monthly pay of art. 2121 c.c. 2306.46.  On 10 March 2026,
122 months of service: the band over ten years, 2 months and 15 days of
notice, 2.5 monthly pays (CCNL 2021 Sez. Quarta Tit. VIII Art. 1).

- Dismissed on 10 March, last day 10 March: the notice runs 11 March to 25
  May (76 days), all unworked: 2.5 * 2306.46 * 13 / 12 = 6246.66, the
  rateo of the 13th in (art. 2121 c. 1 c.c.).
- Its employee INPS, 9.19% IVS and 0.30% non-IVS: 6246.66 * 0.0949 =
  592.81; separate taxable 5653.85, at the TFR rate the caller states,
  23%: 1300.39 (art. 19 c. 2 TUIR).
- Dismissed on 31 January, last day 31 January, the TFR computed by the
  engine (fund 20000.00): 120 months, the band up to ten years, 2 monthly
  pays with the 13th: 4997.33; the TFR rate the engine computes, 23%, on
  4997.33 less 474.25 of INPS: 1040.31.
- Dismissed on 1 March, last day 31 March: notice 2 March to 16 May (76
  days), 46 unworked: 6246.66 * 46 / 76 = 3780.87.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


def _alimentari_band(
    level: str,
    cause: TerminationCause,
    months: int,
    subsector: str | None = None,
    roles: frozenset[str] = frozenset(),
    category: WorkerCategory | None = WorkerCategory.IMPIEGATO,
) -> tuple[int, int]:
    work = load_ccnl("alimentari-federalimentare").work_rules
    assert work is not None
    rules = work.notice if subsector is None else work.subsector_rules[subsector].notice
    assert rules is not None
    band = rules.band(level, cause, months, category, roles=roles)
    assert band is not None
    return band.months, band.days


@pytest.mark.parametrize(
    ("level", "cause", "months", "subsector", "roles", "term"),
    [
        # Art. 72: a resignation half the dismissal, 22.5 days rounded down.
        ("3", _R, 50, None, frozenset(), (0, 22)),
        ("2", _R, 90, None, frozenset(), (0, 45)),
        # The intermedi of level 2: 55 days from 4 to 7 years, either cause.
        ("2", _D, 50, None, frozenset({"intermedio"}), (0, 55)),
        ("2", _R, 50, None, frozenset({"intermedio"}), (0, 55)),
        # Birra e malto: level 2 dismissal 75 days, intermedi 70 beyond 6 years.
        ("2", _D, 50, "birra_malto", frozenset(), (0, 75)),
        ("2", _D, 80, "birra_malto", frozenset({"intermedio"}), (0, 70)),
        # Avicoli: 1 month and a half beyond 4 years, half of it on resignation.
        ("2", _D, 60, "avicoli", frozenset(), (1, 15)),
        ("2", _R, 60, "avicoli", frozenset(), (0, 22)),
    ],
)
def test_the_alimentari_notice_tables(
    level: str,
    cause: TerminationCause,
    months: int,
    subsector: str | None,
    roles: frozenset[str],
    term: tuple[int, int],
) -> None:
    """Art. 72 and its notes for the birra e malto and the avicoli (pp. 149-151)."""
    assert _alimentari_band(level, cause, months, subsector, roles) == term
