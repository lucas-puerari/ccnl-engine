"""Edilizia ANCE impiegati: the minimi, the allowances of a role, the extra months.

Coordinated text of 2025 (PDF 22363708bbe4):

- annex B (p. 111): the monthly minimi of the seven categories;
- art. 47 (p. 44): 25% of the minimo, the ex contingenza and the premio di
  produzione to the staff "con funzioni direttive";
- art. 50 (p. 45): 8% of the minimo and the ex contingenza to who handles money
  "con l'obbligo di farsi carico di eventuali differenze";
- art. 52 (p. 45): 25.82 a month in a tunnel, the percentages of the operai in
  the caissons, 54% of the elements 1 to 5 and 8 of art. 44 down to 10 metres;
- art. 76 (p. 55): 140 to the quadri, "utile ai fini degli artt. [...] 63, 64,
  65, [...] 72";
- arts. 63, 64 and 65 (p. 51): the tredicesima, the premio annuo "dal 1° luglio
  al 30 giugno" and, from twenty years, the premio di fedelta, a month each of
  the elements 1 to 15; a fraction of a month over 15 days counts whole;
- art. 72 (p. 54): the pay of the TFR is "esclusivamente" the one listed: the
  tunnel is there, the caissons and the EDR are not, the extra months are whole.

Level 6 from March 2026, one scatto: 2,011.23 + 12.85 + 529.63 + 10.33 of EDR =
2,564.04.  Each TFR is less the 0.50% of L. 297/1982 on the whole pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("edilizia-ance-impiegati")

_ENGINE = PayrollEngine.bundled()
_HIRED = date(2024, 1, 1)
_MAY = PayrollRun.regular(2026, 5)
_JUNE = PayrollRun.fourteenth(2026, 6)
_DECEMBER = PayrollRun.thirteenth(2026, 12)
_CASH = "cash_handler_with_error_liability"
_DIRECTOR = "direttivo_senza_limitazione_orario"
_TUNNEL, _CAISSON = "lavori_galleria", "cassone_fino_10_metri"


def _run(
    run: PayrollRun = _MAY,
    role: str | None = None,
    *,
    level: str = "6",
    hired: date = _HIRED,
    month: int = 5,
    province: str | None = None,
) -> PeriodResult:
    category = WorkerCategory.QUADRO if role == "quadro" else WorkerCategory.IMPIEGATO
    return _ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="edilizia-ance-impiegati",
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset() if role is None else frozenset({role}),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(work_province=province),
            opening_state=fresh_tax_year(2026),
        )
    )


def _item(result: PeriodResult, prefix: str) -> Decimal:
    items = result.pay_items
    return sum((i.amount for i in items if i.item_id.startswith(prefix)), Decimal(0))


@pytest.mark.parametrize(
    ("level", "february", "march"),
    [
        pytest.param("1", "1067.36", "1117.36", id="1"),
        pytest.param("2", "1248.81", "1307.31", id="2"),
        pytest.param("3", "1387.56", "1452.56", id="3"),
        pytest.param("4", "1494.31", "1564.31", id="4"),
        pytest.param("5", "1601.02", "1676.02", id="5"),
        pytest.param("6", "1921.23", "2011.23", id="6"),
        pytest.param("7", "2134.71", "2234.71", id="7"),
    ],
)
def test_the_minimi_of_annex_b(level: str, february: str, march: str) -> None:
    """The month before and the month of the step of 1 March 2026."""
    paid = [
        _item(_run(PayrollRun.regular(2026, m), level=level, month=m), "base_salary")
        for m in (2, 3)
    ]

    assert paid == [Decimal(february), Decimal(march)]


@pytest.mark.parametrize(
    ("role", "code", "amount", "tfr"),
    [
        pytest.param(None, "CASH", "0", "176.34", id="none"),
        pytest.param(_CASH, "CASH_HANDLING", "203.27", "190.38", id="cash"),
        pytest.param(_DIRECTOR, "DIRETTIVO", "635.22", "220.22", id="director"),
        pytest.param(_TUNNEL, "GALLERIA", "25.82", "178.13", id="tunnel"),
        pytest.param(_CAISSON, "CASSONE_0_10", "1379.00", "169.44", id="caisson"),
    ],
)
def test_the_allowance_of_a_role(
    role: str | None, code: str, amount: str, tfr: str
) -> None:
    """8% and 25% of 2,540.86, 25.82, 54% of 2,553.71; the TFR of the month.

    Without a role 2,553.71 / 13.5 less 12.82 = 176.34.  The caisson adds nothing
    to the quota and 6.90 to the 0.50%: 169.44.
    """
    result = _run(role=role)

    assert _item(result, f"allowance_{code}") == Decimal(amount)
    assert tfr_quota(result) == Decimal(tfr)


@pytest.mark.parametrize(
    ("run", "month"),
    [
        pytest.param(_JUNE, 6, id="premio-annuo"),
        pytest.param(_DECEMBER, 12, id="tredicesima"),
    ],
)
@pytest.mark.parametrize(
    ("role", "gross", "tfr"),
    [
        pytest.param(None, "2564.04", "177.11", id="none"),
        pytest.param(_CASH, "2767.31", "191.15", id="cash"),
        pytest.param(_DIRECTOR, "3199.26", "220.98", id="director"),
        pytest.param(_TUNNEL, "2589.86", "178.89", id="tunnel"),
        pytest.param(_CAISSON, "3943.04", "272.36", id="caisson"),
    ],
)
def test_an_extra_month_is_a_month_whole(
    run: PayrollRun, month: int, role: str | None, gross: str, tfr: str
) -> None:
    """The elements 1 to 15 with the allowance; all of it over 13.5 in the TFR."""
    result = _run(run, role, month=month)

    assert result.period_gross == Decimal(gross)
    assert tfr_quota(result) == Decimal(tfr)


def test_the_quadro_has_the_allowance_in_the_extra_months_and_the_tfr() -> None:
    """2,234.71 + 13.94 + 533.82 + 10.33 + 140: 2,932.80; 2,922.47 in the TFR."""
    month = _run(role="quadro", level="7")
    extra = _run(_JUNE, "quadro", level="7", month=6)

    assert _item(month, "allowance_QUADRI_FUNZIONE") == Decimal("140.00")
    assert month.period_gross == extra.period_gross == Decimal("2932.80")
    assert tfr_quota(month) == Decimal("201.81")


@pytest.mark.parametrize(
    ("run", "month", "hired", "gross"),
    [
        pytest.param(_JUNE, 6, date(2026, 1, 1), "1275.61", id="six-months"),
        pytest.param(_JUNE, 6, date(2026, 1, 17), "1062.99", id="fifteen-days"),
        pytest.param(_DECEMBER, 12, date(2026, 7, 16), "1275.61", id="sixteen-days"),
        pytest.param(_DECEMBER, 12, date(2026, 7, 17), "1062.99", id="15-of-july"),
    ],
)
def test_the_twelfths_of_a_new_hire(
    run: PayrollRun, month: int, hired: date, gross: str
) -> None:
    """2,551.19 a month: six twelfths, five when the first month has 15 days."""
    assert _run(run, hired=hired, month=month).period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("hired", "premium"),
    [
        pytest.param(date(2006, 5, 10), "2818.71", id="twentieth"),
        pytest.param(date(2005, 5, 10), "2818.71", id="twenty-first"),
        pytest.param(date(2006, 6, 1), "0", id="next-month"),
        pytest.param(date(2007, 5, 10), "0", id="nineteenth"),
    ],
)
def test_the_premio_di_fedelta_of_may(hired: date, premium: str) -> None:
    """In the month of the hire from twenty years, the 8% and five scatti in it."""
    result = _run(role=_CASH, hired=hired)

    assert _item(result, "loyalty_premium") == Decimal(premium)
    assert tfr_quota(result) == Decimal("388.63" if premium != "0" else "193.93")


def test_the_sanedil_share_of_art_110_bis() -> None:
    """0.26% of minimo, contingenza, EDR and premio di produzione, and 10% of it.

    Level 6 in Milano, May 2026 (Cassa Edile table of March 2026, p. 3: premio
    di produzione 347.35): 2,011.23 + 529.63 + 10.33 + 347.35 = 2,898.54, x
    0.26% = 7.54, INPS solidarity 0.75; the scatto is not in the base.
    """
    result = _run(province="IT-MI")

    assert (
        _item(result, "sanedil_2026-05-regular_er"),
        _item(result, "sanedil_2026-05-regular_solidarity"),
    ) == (Decimal("7.54"), Decimal("0.75"))
