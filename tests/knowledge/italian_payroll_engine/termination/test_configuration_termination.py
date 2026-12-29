"""The end of an employment on 31 May 2026: resignation against dismissal.

Commercio 4th level, hired on 1 January 2026, monthly pay 1,783.75 (paga
base 1,257.46, contingenza 524.22, terzo elemento 2.07: Ipotesi di accordo
22 marzo 2024 pp. 64-65, Testo Unico 30 luglio 2019 art. 199), no leave
taken.  Five months of service, January to May:

- the May run is the last: the tredicesima (window January to December)
  and the quattordicesima (July 2025 to June 2026) pay 5 twelfths of each
  element, rounded apart, and no extra-month run follows;
- ferie 26 days a year, 5/12 at 1/26 of the month; ex festivita 32 hours
  a year, 5/12 at 1/168 (Testo Unico: "168, per il personale la cui durata
  normale di lavoro e' di 40 ore settimanali"); no ROL, which a worker hired
  after 1 March 2011 accrues only from 24 months of service;
- only a dismissal owes the NASpI contribution (L. 92/2012 art. 2 c. 31):
  41% of the monthly NASpI maximum of 2026, 1,584.70 (INPS circ. 4/2026
  par. 6), per twelve months of service; 649.73 a year to the cent, 5/12 of
  it with the cent cut off as in the 403.16 of INPS circ. 44/2013 par. 2:
  270.72.  A resignation without just cause owes none.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal
from functools import cache

from italian_payroll_engine import CompetenceYearResult, PayrollEngine, PeriodResult
from italian_payroll_engine.inputs import EmploymentPeriod, NaspiCase, TerminationCause
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_D = Decimal
_MONTHLY = (_D("1257.46"), _D("524.22"), _D("2.07"))
_MONTH = sum(_MONTHLY, _D(0))
_LAST = "2026-05-regular"


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(_D("0.01"), rounding=ROUND_HALF_UP)


@cache
def _ended_by(cause: TerminationCause) -> CompetenceYearResult:
    ended = EmploymentPeriod(
        HIRED,
        date(2026, 5, 31),
        cause,
        just_cause=False,
        naspi_case=NaspiCase.ORDINARY,
    )
    return _ENGINE.calculate_competence_year(year(commercio_l4(ended)))


def _last(cause: TerminationCause) -> PeriodResult:
    return _ended_by(cause).period_results[-1]


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.removesuffix(f"_{_LAST}"): i.amount for i in result.pay_items}


def test_the_runs_stop_with_the_month_of_the_end() -> None:
    """Five regular runs; no tredicesima or quattordicesima run after May."""
    runs = [
        r.run.run_id
        for r in _ended_by(TerminationCause.RESIGNATION).period_results
        if r.run
    ]

    assert runs == [f"2026-{m:02d}-regular" for m in range(1, 6)]


def test_the_last_run_settles_five_twelfths_of_each_extra_month() -> None:
    """523.94 + 218.43 + 0.86 = 743.23 for each extra month."""
    items = _items(_last(TerminationCause.RESIGNATION))

    rateo = sum((_cent(v * 5 / 12) for v in _MONTHLY), _D(0))
    assert rateo == _D("743.23")
    assert items["extra_month_thirteenth"] == rateo
    assert items["extra_month_fourteenth"] == rateo


def test_the_last_run_pays_the_leave_accrued_and_not_taken() -> None:
    """Ferie 26 x 5/12 days at 1/26: 743.23; ex festivita 32 x 5/12 h at 1/168: 141.57.

    No ROL line: the ramp for hires after 1 March 2011 gives none before 24
    months of service.
    """
    items = _items(_last(TerminationCause.RESIGNATION))

    assert items["leave_ferie"] == _cent(_MONTH * 26 * 5 / 12 / 26)
    assert items["leave_ex_festivita"] == _cent(_MONTH * 32 * 5 / 12 / 168)
    assert "leave_rol" not in items


def test_the_last_run_is_the_whole_month_plus_the_settlements() -> None:
    """Gross 1,783.75 + 2 x 743.23 + 743.23 + 141.57 = 4,155.01; payable."""
    last = _last(TerminationCause.RESIGNATION)

    rateo = sum((_cent(v * 5 / 12) for v in _MONTHLY), _D(0))
    leave = _cent(_MONTH * 5 / 12) + _cent(_MONTH * 32 * 5 / 12 / 168)
    assert last.period_gross == _MONTH + 2 * rateo + leave
    assert last.blockers == ()


def test_a_resignation_without_just_cause_owes_no_naspi_contribution() -> None:
    """No ``naspi_dismissal`` line on the last run."""
    assert "naspi_dismissal" not in _items(_last(TerminationCause.RESIGNATION))


def test_a_dismissal_owes_the_naspi_contribution_for_five_months() -> None:
    """41% x 1,584.70 = 649.73 a year; x 5 / 12 = 270.7208, cut to 270.72."""
    last = _last(TerminationCause.DISMISSAL)

    yearly = _cent(_D("0.41") * _D("1584.70"))
    due = (yearly * 5 / 12).quantize(_D("0.01"), rounding=ROUND_DOWN)
    assert due == _D("270.72")
    assert _items(last)["naspi_dismissal"] == due
    assert last.blockers == ()


def test_the_cause_changes_the_employer_cost_only() -> None:
    """Dismissal and resignation pay the same gross and net."""
    resigned, dismissed = (
        _last(TerminationCause.RESIGNATION),
        _last(TerminationCause.DISMISSAL),
    )

    assert dismissed.period_gross == resigned.period_gross
    assert dismissed.period_net == resigned.period_net
    assert (
        dismissed.period_employer_cost - resigned.period_employer_cost
        == (_items(dismissed)["naspi_dismissal"])
    )


def test_a_cause_not_stated_blocks_the_naspi_contribution() -> None:
    """An end without its cause: whether the contribution is due is unknown."""
    ended = EmploymentPeriod(HIRED, date(2026, 5, 31))
    result = _ENGINE.calculate_competence_year(year(commercio_l4(ended)))

    assert "naspi_dismissal" in {b.feature for b in result.period_results[-1].blockers}
