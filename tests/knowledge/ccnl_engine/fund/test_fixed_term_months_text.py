"""The fixed terms the health funds and Prevedi cover, clause by clause.

At least the months ("pari o superiore", "almeno", "non inferiore a"):

- Alimentari art. 74 quater (PDF p. 157): "durata del rapporto pari o
  superiore a nove mesi nell'arco dell'anno solare";
- Unionchimica, accordo of 25 October 2018 (p. 9): "di durata non inferiore
  a 6 mesi a decorrere dalla data di assunzione";
- Igiene ambientale art. 65 (p. 165): "a tempo determinato almeno pari a 12
  mesi";
- Metalmeccanica cooperative art. 16 (p. 115): "di durata non inferiore a 5
  mesi";
- Ortofrutticoli art. 23 (PDF p. 16): "di durata di almeno 5 mesi".

More than the months:

- CED art. 266 (p. 151): "con durata superiore a 12 mesi";
- Pelli art. 106 (PDF p. 155): "pari o superiore a 12 mesi con decorrenza dal
  13mo mese": a term of exactly 12 months has no month to pay;
- Prevedi (CNCE vademecum): "superiore a tre mesi".

The end of a term is its last day of work: 1 January to 31 December is twelve
months.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_START = date(2026, 1, 1)


def _posts(slug: str, fund: str, funds: frozenset[str] | None, ended: date) -> bool:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=slug,
                level_code=load_ccnl(slug).levels[2].code,
                contract_type=FixedTerm(renewals=0),
                employment_period=EmploymentPeriod(_START, ended),
                seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
        )
    )
    return any(i.item_id == f"{fund}_2026-03-regular_er" for i in result.pay_items)


@pytest.mark.parametrize(
    ("slug", "fund", "stated", "last"),
    [
        ("alimentari-federalimentare", "fasa", True, date(2026, 9, 30)),
        ("chimica-affini-pmi-unionchimica", "enfea_salute", True, date(2026, 6, 30)),
        ("igiene-ambientale-utilitalia", "fasda", False, date(2026, 12, 31)),
        ("metalmeccanica-cooperative", "dircoop", False, date(2026, 5, 31)),
        ("ortofrutticoli-agrumari", "fondo_est", False, date(2026, 5, 31)),
    ],
)
def test_a_term_of_the_months_is_covered(
    slug: str, fund: str, last: date, *, stated: bool
) -> None:
    """The exact months are covered, a day less is not."""
    funds = frozenset({fund, "enfea"}) if stated else None

    assert _posts(slug, fund, funds, last)
    assert not _posts(slug, fund, funds, last - timedelta(days=1))


@pytest.mark.parametrize(
    ("slug", "fund", "stated", "last"),
    [
        ("ced-assoced", "easi", True, date(2026, 12, 31)),
        (
            "pelli-cuoio-industria-assopellettieri",
            "sanimoda",
            False,
            date(2026, 12, 31),
        ),
    ],
)
def test_a_term_of_exactly_the_months_is_left_out(
    slug: str, fund: str, last: date, *, stated: bool
) -> None:
    """The exact months are not covered, a day more is."""
    funds = frozenset({"ebce", "easi"}) if stated else None

    assert not _posts(slug, fund, funds, last)
    assert _posts(slug, fund, funds, last + timedelta(days=1))


@pytest.mark.parametrize(
    "slug", ["edilizia-ance-impiegati", "edilizia-ance", "edilizia-artigianato-cna"]
)
def test_the_prevedi_minimum_is_of_three_months(slug: str) -> None:
    """The clause of more than three months, read by ``short_fixed_term``."""
    contribution = load_ccnl(slug).parameters.contractual_fund_contribution
    assert contribution is not None
    assert contribution.minimum_fixed_term_months == 3
