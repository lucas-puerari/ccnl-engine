"""Back pay of a suspended or dismissed public employee who comes back.

- Public health, 2016-2018 art. 69 c. 4, p. 83: "tutti gli assegni che sarebbero
  stati corrisposti [...] escluse le indennità comunque legate alla presenza in
  servizio ovvero alla prestazione di lavoro straordinario".
- Ministries, c84769 art. 65(4), p. 80: the same words; art. 64(8), p. 79: after an
  acquittal, the pay due less the indemnity received.
- Local authorities, 2022-2024 art. 50(8), p. 67: the pay due "se fosse rimasto in
  servizio", less the indemnity received.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ReinstatementBackpayEvent
from italian_payroll_engine.inputs import EmploymentPeriod, IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _january(
    agreement: str, level: str, roles: set[str], paid: str, **elements: str
) -> Decimal:
    """Settle January 2026 in March.

    Returns:
        The gross arrears of the month.
    """
    first, last = date(2026, 1, 1), date(2026, 1, 31)
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 3, 10), first, last, already_paid=Decimal(paid)
        ),
        ccnl_id=agreement,
        level_code=level,
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
        roles=frozenset(roles),
        individual_elements=tuple(
            IndividualElement(code, Decimal(value)) for code, value in elements.items()
        ),
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "contract_renewal_arrears"),
        Decimal(0),
    )


@pytest.mark.census("sanita-aran")
@pytest.mark.parametrize(
    ("roles", "elements", "paid", "due"),
    [
        pytest.param({"infermiere"}, {}, "0", "2479.40", id="nurse"),
        pytest.param({"infermiere"}, {}, "1038.29", "1441.11", id="after-indemnity"),
        pytest.param(
            {"infermiere"}, {"dep": "92.31", "ria": "50"}, "0", "2633.57", id="personal"
        ),
        pytest.param(
            {"infermiere", "rischio_radiologico"},
            {},
            "0",
            "2479.40",
            id="radiological-risk",
        ),
        pytest.param(
            {"infermiere", "polizia_giudiziaria"},
            {},
            "0",
            "2559.40",
            id="judicial-police",
        ),
    ],
)
def test_public_health(
    roles: set[str], elements: dict[str, str], paid: str, due: str
) -> None:
    """Art. 69 c. 4 p. 83 and 2022-2024 Art. 60 cc. 2-4 p. 88.

    The nurse's 2,298.21 plus 2,174.27 / 12 = 2,479.40; less 1,038.29 =
    1,441.11. The DEP and RIA add 142.31 plus 142.31 / 12, for 2,633.57.
    Exposure pay is excluded (2019-2021 Art. 109 c. 1 p. 152). The judicial
    police allowance adds 80 to ordinary pay, not the thirteenth (Art. 111
    c. 1 p. 153, declared reading), for 2,559.40.
    """
    assert _january("sanita-aran", "PROFESSIONISTI", roles, paid, **elements) == (
        Decimal(due)
    )


@pytest.mark.census("sanita-aran")
@pytest.mark.parametrize(
    ("paid", "due"),
    [("0", "29752.79"), ("2174.27", "27578.52")],
    ids=["full-year", "thirteenth-already-settled"],
)
def test_public_health_restores_the_thirteenth(paid: str, due: str) -> None:
    """Art. 68 c. 8 p. 82, Art. 69 c. 4 p. 83 and Art. 60 cc. 2-4 p. 88.

    Twelve nurse months at 2,298.21 = 27,578.52. The thirteenth excludes the
    12-payment profile allowances: 2,076.58 + 76.92 + 20.77 = 2,174.27.
    Gross arrears are 29,752.79, or 27,578.52 if that thirteenth was paid.
    """
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 12, 27),
            date(2026, 1, 1),
            date(2026, 12, 31),
            already_paid=Decimal(paid),
        ),
        month=12,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        roles=frozenset({"infermiere"}),
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
    )
    assert sum(
        i.amount for i in result.pay_items if i.kind == "contract_renewal_arrears"
    ) == Decimal(due)


@pytest.mark.census("funzioni-centrali-aran")
@pytest.mark.parametrize(
    ("elements", "paid", "due"),
    [
        pytest.param({}, "0", "2882.27", id="whole"),
        pytest.param({}, "1114.00", "1768.27", id="after-indemnity"),
        pytest.param({}, "185.67", "2696.60", id="thirteenth-already-settled"),
        pytest.param(
            {"differenziale_stipendiale": "173.08"}, "1200.54", "1869.23", id="personal"
        ),
    ],
)
def test_ministries(elements: dict[str, str], paid: str, due: str) -> None:
    """2016-2018 arts. 64(8), 65(4), 72(5), PDF pp. 79, 80 and 87.

    Restore 2,227.99 + 468.61 = 2,696.60, and 2,227.99/12 = 185.67: total
    2,882.27, or 1,768.27 less the indemnity of 1,114.00. The 12-payment
    agency allowance is not in the thirteenth. With a 173.08 differential,
    restore 2,869.68 + 2,401.07/12 (200.09) - 1,200.54 = 1,869.23.
    """
    roles = {"administration_revenue_agency"}
    assert _january(
        "funzioni-centrali-aran", "FUNZIONARI", roles, paid, **elements
    ) == Decimal(due)


@pytest.mark.census("funzioni-locali-aran")
@pytest.mark.parametrize(
    ("roles", "elements", "paid", "due"),
    [
        pytest.param(set(), {}, "1009.82", "1041.87", id="instructor"),
        pytest.param(
            {"polizia_locale_funzioni_l65"}, {}, "1009.82", "1151.11", id="police"
        ),
        pytest.param(
            set(), {"differenziale": "57.69"}, "1038.66", "1070.72", id="personal"
        ),
    ],
)
def test_local_authorities(
    roles: set[str], elements: dict[str, str], paid: str, due: str
) -> None:
    """An Istruttore: 2,051.69 a month less the indemnity of 1,009.82.

    With the police allowance of 109.24: 2,160.93 - 1,009.82 = 1,151.11. With a
    differential: 2,109.38 - 1,038.66 = 1,070.72.
    """
    assert _january("funzioni-locali-aran", "ISTRUTTORI", roles, paid, **elements) == (
        Decimal(due)
    )
