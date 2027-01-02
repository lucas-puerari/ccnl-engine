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
        pytest.param({"infermiere"}, {}, "0", "2298.21", id="nurse"),
        pytest.param({"infermiere"}, {}, "1038.29", "1259.92", id="after-indemnity"),
        pytest.param(
            {"infermiere"}, {"dep": "92.31", "ria": "50"}, "0", "2440.52", id="personal"
        ),
        pytest.param(
            {"infermiere", "rischio_radiologico"},
            {},
            "0",
            "2298.21",
            id="radiological-risk",
        ),
        pytest.param(
            {"infermiere", "polizia_giudiziaria"},
            {},
            "0",
            "2378.21",
            id="judicial-police",
        ),
    ],
)
def test_public_health(
    roles: set[str], elements: dict[str, str], paid: str, due: str
) -> None:
    """A nurse: 2,298.21 a month, 50% of the table already paid or not.

    2,298.21 - 1,038.29 = 1,259.92; with a differential and the RIA
    2,298.21 + 92.31 + 50.00 = 2,440.52. The radiological risk allowance is
    due "per tutta la durata del periodo di esposizione" (2019-2021 art. 109
    c. 1, p. 152) and is left out. DECLARED READING: the judicial police one,
    "fissa ed annua" (art. 111 c. 1, p. 153), is restored: 2,378.21.
    """
    assert _january("sanita-aran", "PROFESSIONISTI", roles, paid, **elements) == (
        Decimal(due)
    )


@pytest.mark.census("funzioni-centrali-aran")
@pytest.mark.parametrize(
    ("elements", "paid", "due"),
    [
        pytest.param({}, "0", "2696.60", id="whole"),
        pytest.param({}, "1114.00", "1582.60", id="after-indemnity"),
        pytest.param(
            {"differenziale_stipendiale": "173.08"}, "1200.54", "1669.14", id="personal"
        ),
    ],
)
def test_ministries(elements: dict[str, str], paid: str, due: str) -> None:
    """A Funzionario of the Revenue Agency: 2,227.99 + 468.61 = 2,696.60.

    Less half of the table, 1,114.00: 1,582.60. With a differential the
    indemnity was (2,227.99 + 173.08) / 2 = 1,200.54: 2,869.68 - 1,200.54.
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
