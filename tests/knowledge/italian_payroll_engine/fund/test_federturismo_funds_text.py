"""Industria turistica: EBIT, FONTUR, Qu.A.S., Quadrifor, income support, Marco Polo.

Text of 14 November 2016 (PDF pages) and renewal of 21 December 2024 (scan).
Level C2 in September 2026: 1,706.59; A1 2,429.72.

- Renewal, p. 10: EBIT "nella misura globale dello 0,40 per cento del
  trattamento economico minimo [...] per quattordici mensilità", half each:
  3.41 at C2, 4.86 at A1.
- Renewal, p. 27, art. 118: FONTUR 12 euro a month, "euro 2,00 a carico
  lavoratore", 15 from January 2027; a fixed term over three months at the
  worker's request, who bears the months of the year not worked.  "all'atto della prima
  iscrizione del lavoratore" 15 euro of the employer.
- Renewal, p. 26, art. 111: an employer that omits them pays "€ 16 lordi per
  ciascun mese" and 0.60% of the minimum: 10.24.
- Renewal, p. 25, art. 101: Qu.A.S. 360 of the employer and 50 of the quadro a
  year, 380 from January 2027; 340 at the first enrolment.
- Art. 102, p. 115: Quadrifor 50 and 25 euro a year.
- Art. 8, pp. 38-40: "0,25 per cento di paga base e contingenza per 14
  mensilità, totalmente a carico delle imprese", 4.27, of the firms of up to
  five employees.
- Art. 119, p. 126: Marco Polo 1.65% of the employer and 0.55% of the worker of
  the pay of the TFR, 28.16 and 9.39; once 11.88 and 3.62 at the enrolment.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.fund.health.default.policies import ON_STATEMENT
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    PensionFundEnrolment,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.federturismo_cases import items, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_ALL = frozenset({"ebit", "fontur", "quas"})


def _funds(
    funds: frozenset[str] | None,
    month: int = 9,
    level: str = "C2",
    year: int = 2026,
) -> dict[str, str]:
    result = run(
        month,
        year=year,
        employment={"level_code": level},
        employer={"contractual_funds": funds},
    )
    period = f"_{year}-{month:02d}-regular"
    return {
        e.entry_id.replace(period, "").removeprefix("allowance_"): str(e.amount)
        for e in result.ledger_entries
        if any(code in e.entry_id for code in ("ebit", "fontur", "quas", "quadrifor"))
        and "solidarity" not in e.entry_id
    }


@pytest.mark.parametrize(
    ("year", "month", "employer"), [(2026, 9, "10.00"), (2027, 1, "13.00")]
)
def test_the_shares_of_the_bilateral_body_and_of_the_health_fund(
    year: int, month: int, employer: str
) -> None:
    """0.20% each; 10 and 2 euro, 13 and 2 from January 2027."""
    assert _funds(_ALL, month, year=year) == {
        "ebit_er": "3.41",
        "ebit_emp": "3.41",
        "fontur_er": employer,
        "fontur_emp": "2.00",
    }


@pytest.mark.parametrize(
    ("year", "month", "employer"), [(2026, 9, "30.00"), (2027, 1, "31.67")]
)
def test_the_quadri_have_the_quas_in_place_of_the_fontur(
    year: int, month: int, employer: str
) -> None:
    """A twelfth of 360 or 380 and of 50."""
    paid = _funds(_ALL, month, "A1", year)
    assert paid == {
        "ebit_er": "4.86",
        "ebit_emp": "4.86",
        "quas_er": employer,
        "quas_emp": "4.17",
    }


@pytest.mark.parametrize(
    ("funds", "expected"),
    [
        (set(), {"ebit_element": "10.24", "fontur_element": "16.00"}),
        (
            {"ebit"},
            {"ebit_er": "3.41", "ebit_emp": "3.41", "fontur_element": "16.00"},
        ),
    ],
)
def test_an_employer_that_omits_a_fund_pays_the_worker(
    funds: set[str], expected: dict[str, str]
) -> None:
    """Art. 111: 0.60% of the minimum and 16 euro."""
    assert _funds(frozenset(funds)) == expected


def test_quadrifor_and_the_income_support_are_posted_when_named() -> None:
    """4.17 and 2.08 at A1; 0.25% of the employer alone."""
    named = _ALL | {"quadrifor", "ebit_sostegno_reddito"}
    quadro = _funds(named, level="A1")
    assert (quadro["quadrifor_er"], quadro["quadrifor_emp"]) == ("4.17", "2.08")
    support = {k: v for k, v in _funds(named).items() if "sostegno" in k}
    assert support == {"ebit_sostegno_reddito_er": "4.27"}


def test_a_firm_that_names_no_fund_is_told_of_the_income_support() -> None:
    """The size of the firm decides it: a notice, not a blocker."""
    result = run(9)
    notices = [i for i in result.issues if i.code == ON_STATEMENT]
    assert [("sostegno_reddito" in i.message, i.blocks) for i in notices] == [
        (True, False)
    ]


@pytest.mark.parametrize(
    ("level", "code", "expected"),
    [("C2", "fontur_er", "25.00"), ("A1", "quas_er", "370.00")],
)
def test_the_first_enrolment_costs_the_employer_a_fee(
    level: str, code: str, expected: str
) -> None:
    """15 + 10 for the FONTUR, 340 + 30 for the first Qu.A.S. of the quadro."""
    result = run(
        9,
        hired=date(2026, 9, 1),
        employment={"level_code": level, "funds_joined_before": frozenset()},
        employer={"contractual_funds": _ALL},
    )
    fund, _ = code.split("_")
    paid = {k: str(a) for k, a in items(result, f"{fund}_").items()}
    assert [a for k, a in paid.items() if k.endswith("_er")] == [expected]


def _term(month: int, *, term: date, opted: bool = True) -> dict[str, str]:
    ended = term if month == term.month else None
    result = run(
        month,
        period=EmploymentPeriod(
            date(2026, 6, 1),
            ended,
            TerminationCause.MUTUAL_AGREEMENT if ended else None,
        ),
        employment={
            "contract_type": FixedTerm(renewals=0, term_ends_on=term),
            "fund_opt_ins": frozenset({"fontur"}) if opted else frozenset(),
        },
        employer={"contractual_funds": _ALL},
    )
    return {
        k.rsplit("_", 1)[-1]: str(a)
        for k, a in items(result, "fontur_").items()
        if not k.endswith("solidarity")
    }


def test_a_fixed_term_joins_the_fontur_at_its_request() -> None:
    """At the end of September the worker bears October to December: 36 + 2."""
    term = date(2026, 9, 30)
    assert _term(7, term=term) == {"er": "10.00", "emp": "2.00"}
    assert _term(9, term=term) == {"er": "10.00", "emp": "38.00"}
    assert _term(7, term=term, opted=False) == {}
    assert _term(7, term=date(2026, 8, 31)) == {}


@pytest.mark.parametrize(
    ("joined", "expected"),
    [
        (date(2026, 9, 10), ("40.04", "13.01")),
        (date(2026, 3, 10), ("28.16", "9.39")),
    ],
)
def test_marco_polo_and_its_fee(joined: date, expected: tuple[str, str]) -> None:
    """28.16 and 9.39 a month; 11.88 and 3.62 more in the month of joining."""
    result = run(
        9,
        employment={
            "pension_fund": PensionFundEnrolment(
                "MARCO_POLO", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=joined
            )
        },
    )

    def total(account: str) -> str:
        shares = (e.amount for e in result.ledger_entries if e.account == account)
        return str(sum(shares, Decimal(0)))

    assert (
        total("pension_fund_employer"),
        total("pension_fund_employee"),
    ) == expected
