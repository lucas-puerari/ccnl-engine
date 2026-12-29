"""Cash allowances and the roles of the worker, by the job lists of the CCNLs.

A run that does not state the roles stops for an allowance of a role.  Where
no job of the level takes or pays money, the allowance for handling cash gives
a notice instead, with the role and the amount of June 2026:

- Autoscuole 3: 987.04 x 5% = 49.35;
- Terme 4: (1091.20 + 514.86) x 7% = 112.42;
- Pulizia artigianato 5: 1304.97 x 3% = 39.15, and x 5% = 65.25;
- Commercio, Confesercenti and DMO, seventh level: 873.22 x 5% = 43.66;
- Logistica 3S: (1970.37 + 30.00) x 5% = 100.02, and x 4% = 80.01;
- Consorzi agrari 5: 55.00;
- Cooperative sociali C1: 30.99;
- Edilizia ANCE 4: (1564.31 + 521.25) x 8% = 166.84;
- Multiservizi 2: 779.21 x 3% = 23.38;
- Assaeroporti 8: (936.03 + 513.95) x 10% = 145.00.

The block stays at the levels whose list names such a job: the "cassiere
comune" of the fourth level of Commercio, who sells tickets in Multiservizi.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)
_BLOCK, _NOTICE = "roles_unknown", "uncommon_role_unstated"


def _run(ccnl: str, level: str, roles: frozenset[str] | None = None) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )


def _messages(result: PeriodResult, code: str) -> str:
    return " ".join(i.message for i in result.issues if i.code == code)


@pytest.mark.parametrize(
    ("ccnl", "level", "amounts"),
    [
        ("autoscuole-unasca", "3", ("49.35",)),
        ("aziende-termali-federterme", "4", ("112.42",)),
        ("pulizia-artigianato-confartigianato", "5", ("39.15", "65.25")),
        ("commercio-confcommercio", "7", ("43.66",)),
        ("terziario-confesercenti", "VII", ("43.66",)),
        ("dmo-federdistribuzione", "VII", ("43.66",)),
        ("logistica-trasporto-confetra", "3S", ("100.02", "80.01")),
        ("consorzi-agrari-assocap", "5", ("55.00",)),
    ],
    ids=lambda value: value if isinstance(value, str) else "",
)
def test_a_level_without_a_cash_job_has_a_notice(
    ccnl: str, level: str, amounts: tuple[str, ...]
) -> None:
    """The amount is named, not paid, and the run does not stop for the roles."""
    unstated = _run(ccnl, level)
    notice = _messages(unstated, _NOTICE)
    assert all(f", {amount} a month)" in notice for amount in amounts)
    assert not _messages(unstated, _BLOCK)
    assert unstated.period_gross == _run(ccnl, level, frozenset()).period_gross


@pytest.mark.parametrize(
    ("ccnl", "level", "code", "amount"),
    [
        ("cooperative-sociali", "C1", "IND_CASSA", "30.99"),
        ("edilizia-ance-impiegati", "4", "CASH_HANDLING", "166.84"),
        ("multiservizi-anip", "2", "CASH_HANDLING", "23.38"),
        ("trasporto-aereo-assaeroporti", "8", "IND_MANEGGIO_DENARO", "145.00"),
    ],
    ids=lambda value: value if isinstance(value, str) else "",
)
def test_the_other_roles_of_the_level_still_stop_the_run(
    ccnl: str, level: str, code: str, amount: str
) -> None:
    """The cash allowance leaves the block, which names the others alone."""
    unstated = _run(ccnl, level)
    assert f"({code}, {amount} a month)" in _messages(unstated, _NOTICE)
    block = _messages(unstated, _BLOCK)
    assert block
    assert code not in block


@pytest.mark.parametrize(
    ("ccnl", "level", "code"),
    [
        ("commercio-confcommercio", "4", "IND_CASSA"),
        ("commercio-confcommercio", "5", "IND_CASSA"),
        ("commercio-confcommercio", "6", "IND_CASSA"),
        ("terziario-confesercenti", "IV", "IND_CASSA"),
        ("dmo-federdistribuzione", "IV", "IND_CASSA"),
        ("logistica-trasporto-confetra", "2", "INDENNITA_CASSA"),
        ("consorzi-agrari-assocap", "4", "IND_CASSA"),
        ("edilizia-ance-impiegati", "3", "CASH_HANDLING"),
        ("multiservizi-anip", "3", "CASH_HANDLING"),
        ("trasporto-aereo-assaeroporti", "6", "IND_MANEGGIO_DENARO"),
        ("logistica-trasporto-confetra-viaggiante", "C3", "MANEGGIO_DENARO"),
        ("alimentaristi-cooperative-e016", "3", "VP_MANEGGIO_DENARO"),
    ],
    ids=lambda value: value,
)
def test_a_level_with_a_cash_job_still_stops(ccnl: str, level: str, code: str) -> None:
    """The job is common there: the run asks for the roles, as before."""
    unstated = _run(ccnl, level)
    assert code in _messages(unstated, _BLOCK)
    assert code not in _messages(unstated, _NOTICE)
