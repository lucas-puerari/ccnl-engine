"""Saldo and acconto of the addizionali withheld in 2026, then the end of work.

The 2025 conguaglio of the previous employer determined (imported as
opening balances, CU 2026 points 22, 27 and 29): regional surtax of 2025
330.00, municipal saldo of 2025 110.00 and municipal acconto of 2026
45.00, for Lombardia and Milano.  They are withheld in 2026:

- the regional surtax and the municipal saldo in at most eleven
  installments from the pay period after the conguaglio, the last on the
  November pay (D.Lgs. 446/1997 art. 50 c. 4; D.Lgs. 360/1998 art. 1 c. 5):
  330 / 11 = 30.00 and 110 / 11 = 10.00 from January;
- the municipal acconto in at most nine installments "a partire dal mese
  di marzo" (art. 1 c. 5): 45 / 9 = 5.00 from March;
- "in caso di cessazione del rapporto l'importo e' trattenuto in unica
  soluzione" (art. 50 c. 4; art. 1 c. 5 for the municipal): the run that
  ends the employment withholds every residual, and the surtax of 2026
  its own conguaglio determines.

Commercio 4th level hired on 1 January 2026, resigning on 30 April.  The
2026 taxable income of four months, from the tables:

- gross: 4 x 1,783.75 (paga base 1,257.46, contingenza 524.22, terzo
  elemento 2.07: Ipotesi di accordo 22 marzo 2024 pp. 64-65, Testo Unico
  30 luglio 2019 art. 199) and on the April run the tredicesima and the
  quattordicesima at 4/12 of each element, 419.15 + 174.74 + 0.69 = 594.58
  each: 8,324.16.  The opening balances imported carry no leave, so the
  April run pays no residual leave and says so with a blocker;
- worker INPS, terziario above 15 employees: 9.19% IVS, one third of the
  0.80% FIS (D.Lgs. 148/2015 art. 33 c. 1; INPS circ. 117/2022 all. 1)
  and 0.30% CIGS, at the whole rate on the base to the euro: 174.06 on
  1,784 in each of January to March, 290.07 on 2,973 in April: 812.25;
- Fondo Est, 2.00 a month of the worker (Testo Unico art. 104), out of
  the income (art. 51 c. 2 lett. a TUIR): 8.00.

8,324.16 - 812.25 - 8.00 = 7,503.91: below 15,000, so Lombardia charges
1.23% (L.R. 10/2003 art. 72 c. 1, MEF table 2026), and below the 23,000
exemption of Milano (0.8%), whose surtax is zero: the acconto withheld in
March is given back.  So it is at the conguaglio of the open-ended year:
14 x 1,783.75 = 24,972.50 less about 9.76% of INPS and 24.00 of Fondo Est
is about 22,510, below 23,000 as well.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from functools import cache

from italian_payroll_engine import CompetenceYearResult, PayrollEngine, PeriodResult
from italian_payroll_engine.inputs import EmploymentPeriod, NaspiCase, TerminationCause
from tests.integration.italian_payroll_engine.surtax.builders import (
    opening_with_2025_surtax,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_D = Decimal
_REGIONAL_2025, _MUNICIPAL_2025, _ADVANCE_2026 = _D(330), _D(110), _D(45)


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(_D("0.01"), rounding=ROUND_HALF_UP)


@cache
def _until(ended_on: date | None) -> CompetenceYearResult:
    ended = (
        EmploymentPeriod(HIRED)
        if ended_on is None
        else EmploymentPeriod(
            HIRED,
            ended_on,
            TerminationCause.RESIGNATION,
            just_cause=False,
            naspi_case=NaspiCase.ORDINARY,
        )
    )
    milano = replace(RESIDENT_ALGHERO, regione="IT-25", comune_belfiore="F205")
    return _ENGINE.calculate_competence_year(
        year(
            commercio_l4(ended), facts=milano, opening_state=opening_with_2025_surtax()
        )
    )


def _surtax(result: PeriodResult) -> dict[str, Decimal]:
    run_id = result.run.run_id if result.run else ""
    return {
        i.item_id.removesuffix(f"_{run_id}"): i.amount
        for i in result.pay_items
        if i.item_id.startswith("surtax_")
    }


def _regular(result: CompetenceYearResult, month: int) -> PeriodResult:
    (found,) = (
        r
        for r in result.period_results
        if r.run and r.run.run_id == f"2026-{month:02d}-regular"
    )
    return found


def test_january_and_february_withhold_the_saldi_but_no_acconto() -> None:
    """30.00 of the regional surtax and 10.00 of the municipal saldo each."""
    for month in (1, 2):
        assert _surtax(_regular(_until(None), month)) == {
            "surtax_regional_balance_2025": _REGIONAL_2025 / 11,
            "surtax_municipal_balance_2025": _MUNICIPAL_2025 / 11,
        }


def test_from_march_the_acconto_joins_the_saldi() -> None:
    """March to November: 30.00 + 10.00 + 5.00."""
    for month in range(3, 12):
        assert _surtax(_regular(_until(None), month)) == {
            "surtax_regional_balance_2025": _REGIONAL_2025 / 11,
            "surtax_municipal_balance_2025": _MUNICIPAL_2025 / 11,
            "surtax_municipal_advance_2026": _ADVANCE_2026 / 9,
        }


def test_the_eleven_and_nine_installments_settle_every_obligation() -> None:
    """Eleven saldo installments and nine acconto installments, none in December."""
    totals: dict[str, Decimal] = {}
    for month in range(1, 13):
        for stem, amount in _surtax(_regular(_until(None), month)).items():
            totals[stem] = totals.get(stem, _D(0)) + amount

    assert totals["surtax_regional_balance_2025"] == _REGIONAL_2025
    assert totals["surtax_municipal_balance_2025"] == _MUNICIPAL_2025
    assert totals["surtax_municipal_advance_2026"] == _ADVANCE_2026


def test_the_end_of_the_employment_withholds_every_residual_at_once() -> None:
    """April, the last run: 330 - 3 x 30 = 240.00 and 110 - 3 x 10 = 80.00.

    The acconto of 2026 is not withheld again: the conguaglio deducts the
    5.00 of March from the municipal surtax of 2026, which is zero below
    the Milano exemption, and gives it back.
    """
    april = _until(date(2026, 4, 30)).period_results[-1]
    surtax = _surtax(april)

    assert surtax["surtax_regional_balance_2025"] == _REGIONAL_2025 - 3 * 30
    assert surtax["surtax_municipal_balance_2025"] == _MUNICIPAL_2025 - 3 * 10
    assert "surtax_municipal_advance_2026" not in surtax
    assert surtax["surtax_refund"] == _ADVANCE_2026 / 9


def test_the_december_conguaglio_gives_the_acconto_back() -> None:
    """Below the Milano exemption the 45.00 withheld from March is refunded."""
    december = _regular(_until(None), 12)

    assert _surtax(december) == {"surtax_refund": _ADVANCE_2026}


def _taxable_of_four_months() -> Decimal:
    month = (_D("1257.46"), _D("524.22"), _D("2.07"))
    ratei = sum((_cent(v * 4 / 12) for v in month), _D(0))
    gross = 4 * sum(month, _D(0)) + 2 * ratei
    rate = _D("0.0919") + _D("0.0080") / 3 + _D("0.0030")
    inps = 3 * _cent(_D(1784) * rate) + _cent(
        (sum(month, _D(0)) + 2 * ratei).quantize(_D(1)) * rate
    )
    return gross - inps - 4 * _D("2.00")


def test_the_end_of_the_employment_withholds_the_2026_regional_surtax() -> None:
    """1.23% of 7,503.91 = 92.30, on the last run, not left to 2027."""
    runs = _until(date(2026, 4, 30)).period_results
    taxable = _taxable_of_four_months()

    assert taxable == _D("7503.91")
    assert sum((r.period_gross for r in runs), _D(0)) == _D("8324.16")
    assert _surtax(runs[-1])["surtax_regional_balance_2026"] == _cent(
        taxable * _D("0.0123")
    )
    assert all("surtax_regional_balance_2026" not in _surtax(r) for r in runs[:-1])
    assert "surtax_municipal_balance_2026" not in _surtax(runs[-1])


def test_imported_balances_without_leave_leave_the_residual_unpaid() -> None:
    """No leave line; a missing fact names the leave balances."""
    april = _until(date(2026, 4, 30)).period_results[-1]

    assert not [i for i in april.pay_items if i.item_id.startswith("leave_")]
    assert ("termination_residual_leave", "leave_balances") in {
        (b.feature, b.detail) for b in april.blockers
    }
