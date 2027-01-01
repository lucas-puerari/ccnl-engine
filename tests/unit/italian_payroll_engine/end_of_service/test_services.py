"""Contributions of a public employee to the end-of-service fund of INPS.

INPS, 'I contributi dei dipendenti pubblici': "ENPAS (TFS) 9,6 7,1 2,5
ENPAS (TFR) 9,6 9,6 -- INADEL (TFS) 6,1 3,6 2,5 INADEL (TFR) 6,1 6,1 --".
DPCM 20 dicembre 1999 art. 1 c. 3: under the TFR "la retribuzione lorda
viene ridotta in misura pari al contributo previdenziale obbligatorio
soppresso", for "l'invarianza della retribuzione netta complessiva".

Funzioni Centrali (ENPAS), Funzionari, January 2026: 2227.99, base 80% =
1782.392 -> 1782.39.

- TFS: worker 2.50% = 44.55975 -> 44.56, administration 7.10% =
  126.54969 -> 126.55; with the CTPS (196.06 and 539.17) and the credit
  (0.35% of 2227.99 = 7.797965 -> 7.80) 248.42 and 665.72.
- TFR at INPS: the gross reduced by 44.56 to 2183.43 (a negative earning,
  the INPS base and the end-of-service base unreduced), administration
  9.60% = 171.10944 -> 171.11; 203.86 and 710.28; the same net, taxable and
  cost of the administration as the TFS (2227.99 + 665.72 = 2183.43 +
  710.28 = 2893.71).
- TFR at the employer: the CTPS and the credit, 203.86 and 539.17, the TFR
  accrued in the company.

Funzioni Locali (INADEL), Istruttori: the tredicesima of 2026, 1928.23,
is part of the base: 1542.584 -> 1542.58, worker 38.5645 -> 38.56,
administration 3.60% = 55.53288 -> 55.53.  ENPAS leaves it out.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.contribution.rate.models import EndOfServiceRates
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.end_of_service.services import (
    END_OF_SERVICE_UNKNOWN,
    LIFE_INSURANCE_UNKNOWN,
    end_of_service_employee_rate,
    end_of_service_issue,
    life_insurance_issue,
    with_enam,
    with_end_of_service,
    with_life_insurance,
    with_public_credit,
)
from italian_payroll_engine.inputs import (
    PublicEndOfService,
)

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput

pytestmark = pytest.mark.legal_scenario


_ENPAS = EndOfServiceRates(
    base_share=Decimal("0.8"),
    tfs_employee_rate=Decimal("0.025"),
    tfs_employer_rate=Decimal("0.071"),
    tfr_employer_rate=Decimal("0.096"),
    thirteenth=False,
)
_EMPTY = ContributionBreakdown(Decimal(0), Decimal(0), ())


def _input(
    *,
    inps: object | None,
    gross: Decimal = Decimal(1000),
    **public: object,
) -> _AmountsInput:
    """Build the facts of a run the end-of-service functions read.

    Returns:
        A stand-in for the amounts input.
    """
    facts: dict[str, object] = {
        "end_of_service": PublicEndOfService.TFS,
        "tfr_only_pay": Decimal(0),
        "tfr_only_lost": Decimal(0),
        "life_insurance": None,
        "enam_stipendio": None,
        **public,
    }
    return cast(
        "_AmountsInput",
        SimpleNamespace(
            rules=SimpleNamespace(inps=inps),
            public=SimpleNamespace(**facts),
            tfr_pay=gross,
            monthly_gross=gross,
            additional_month=False,
        ),
    )


def test_a_run_without_inps_rules_has_no_public_contribution() -> None:
    """Domestic work has no INPS table: no fund, credit, ASV or ENAM."""
    inp = _input(inps=None)
    assert end_of_service_issue(inp) is None
    assert life_insurance_issue(inp) is None
    assert end_of_service_employee_rate(inp) == 0
    assert with_end_of_service(inp, _EMPTY) is _EMPTY
    assert with_public_credit(inp, _EMPTY, Decimal(1000)) == (_EMPTY, Decimal(0))
    assert with_life_insurance(inp, _EMPTY, Decimal(1000)) == (_EMPTY, Decimal(0))
    assert with_enam(inp, _EMPTY) == (_EMPTY, Decimal(0))


@pytest.mark.parametrize(
    ("gross", "only", "rate"),
    [
        ("1000", "0", "0.02"),
        ("1000", "200", "0.016"),
        ("0", "0", "0.02"),
        ("0", "200", "0.02"),
    ],
    ids=["whole-pay", "tfr-only-cash-pay", "nothing-paid", "no-gross"],
)
def test_the_worker_rate_on_the_gross(gross: str, only: str, rate: str) -> None:
    """2.50% of 80% is 2%; with 200 of 1,000 outside the base, 1.6%."""
    inp = _input(
        inps=SimpleNamespace(end_of_service=_ENPAS),
        gross=Decimal(gross),
        tfr_only_pay=Decimal(only),
    )
    assert end_of_service_employee_rate(inp) == Decimal(rate)


@pytest.mark.parametrize(
    ("stated", "issue"),
    [(None, LIFE_INSURANCE_UNKNOWN), (False, None), (True, None)],
)
def test_the_life_insurance_is_missing_only_when_unstated(
    stated: bool | None, issue: object
) -> None:
    """A stated employer, owing it or not, raises no issue."""
    inps = SimpleNamespace(public_life_insurance=object())
    assert life_insurance_issue(_input(inps=inps, life_insurance=stated)) is issue


def test_employee_components_go_before_the_employer_ones() -> None:
    """The TFS shares join their own side of the breakdown."""
    ordinary = tuple(
        ContributionComponent(name, Decimal(1000), Decimal("0.1"), Decimal(100))
        for name in ("ivs_employee", "ivs_employer")
    )
    breakdown = ContributionBreakdown(Decimal(100), Decimal(100), ordinary)
    inp = _input(inps=SimpleNamespace(end_of_service=_ENPAS))

    result = with_end_of_service(inp, breakdown)

    assert [c.name for c in result.components] == [
        "ivs_employee",
        "tfs_employee",
        "ivs_employer",
        "tfs_employer",
    ]
    assert (result.employee, result.employer) == (
        Decimal("120.00"),
        Decimal("156.80"),
    )


def test_an_unstated_regime_is_missing_where_the_fund_has_rates() -> None:
    """A public employee must state TFS or TFR."""
    inps = SimpleNamespace(end_of_service=_ENPAS)

    assert end_of_service_issue(_input(inps=inps, end_of_service=None)) is (
        END_OF_SERVICE_UNKNOWN
    )
    assert end_of_service_issue(_input(inps=inps)) is None


@pytest.mark.parametrize(
    ("regime", "only", "lost", "shares"),
    [
        ("tfr_inps", "0", "0", [("tfr_employer", "1782.39", "171.11")]),
        (
            "tfr_inps",
            "200",
            "50",
            [
                ("tfr_employer", "1662.39", "159.59"),
                ("tfr_only_employer", "150", "10.37"),
            ],
        ),
        ("tfr_employer", "0", "0", []),
    ],
    ids=["at-inps", "with-pay-useful-to-the-tfr-alone", "at-the-employer"],
)
def test_under_the_tfr_the_administration_alone_pays(
    regime: str, only: str, lost: str, shares: list[tuple[str, str, str]]
) -> None:
    """9.60% of 80%; 6.91% on the pay useful to the TFR alone, less what is lost."""
    inp = cast(
        "SimpleNamespace",
        _input(
            inps=SimpleNamespace(end_of_service=_ENPAS),
            gross=Decimal("2227.99"),
            end_of_service=PublicEndOfService(regime),
            tfr_only_pay=Decimal(only),
            tfr_only_lost=Decimal(lost),
        ),
    )
    inp.rules.tfr = SimpleNamespace(public_rate=Decimal("0.0691"))

    result = with_end_of_service(cast("_AmountsInput", inp), _EMPTY)

    assert result.employee == Decimal(0)
    assert [(c.name, c.base, c.amount) for c in result.components] == [
        (name, Decimal(base), Decimal(amount)) for name, base, amount in shares
    ]


def test_the_credit_fund_takes_its_share_of_the_pension_base() -> None:
    """0.35% of 2,227.99 is 7.80, of the worker."""
    inp = _input(
        inps=SimpleNamespace(
            public_credit=SimpleNamespace(employee_rate=Decimal("0.0035"))
        )
    )

    result, rate = with_public_credit(inp, _EMPTY, Decimal("2227.99"))

    assert rate == Decimal("0.0035")
    assert [(c.name, c.amount) for c in result.components] == [
        ("credit_employee", Decimal("7.80"))
    ]
    assert result.employee == Decimal("7.80")


def test_the_life_insurance_is_shared_when_the_employer_owes_it() -> None:
    """0.027% and 0.093% of 2,000: 0.54 and 1.86; nothing when not owed."""
    inps = SimpleNamespace(
        public_life_insurance=SimpleNamespace(
            employee_rate=Decimal("0.00027"), employer_rate=Decimal("0.00093")
        )
    )

    owed = _input(inps=inps, life_insurance=True)
    result, rate = with_life_insurance(owed, _EMPTY, Decimal(2000))

    assert rate == Decimal("0.00027")
    assert (result.employee, result.employer) == (Decimal("0.54"), Decimal("1.86"))
    assert [c.name for c in result.components] == [
        "life_insurance_employee",
        "life_insurance_employer",
    ]
    spared = _input(inps=inps, life_insurance=False)
    assert with_life_insurance(spared, _EMPTY, Decimal(2000)) == (_EMPTY, Decimal(0))


def test_the_enam_is_on_a_share_of_the_stipendio() -> None:
    """1% of 80% of 2,000 is 16.00: 0.8% on the gross."""
    inps = SimpleNamespace(
        public_enam=SimpleNamespace(
            employee_rate=Decimal("0.01"), base_share=Decimal("0.8")
        )
    )

    teacher = _input(inps=inps, enam_stipendio=Decimal(2000))
    result, rate = with_enam(teacher, _EMPTY)

    assert rate == Decimal("0.008")
    assert [(c.name, c.base, c.amount) for c in result.components] == [
        ("enam_employee", Decimal(1600), Decimal(16))
    ]
    assert with_enam(_input(inps=inps), _EMPTY) == (_EMPTY, Decimal(0))
