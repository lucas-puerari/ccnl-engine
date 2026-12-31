"""What a CCNL says of the diaria fissa agreed with a worker.

Commercio, protocollo operatori di vendita art. 11: half of the diaria fissa
is pay "ad ogni effetto", and the days not travelled of the period agreed
are paid 2/5 of the diaria.  The norma di interpretazione autentica limits
the half to "l'incidenza di tale elemento nel calcolo della retribuzione
degli istituti riflessi": the tax and INPS treatment of the diaria itself
stays that of the law (art. 51 c. 5 TUIR).

The half and the part above the exemption, which art. 253 keeps in the TFR
base of a continuing diaria (art. 20 of the protocol leaves art. 253 as it
is), are parts of the same amount: the larger of the two enters the base,
never their sum.  In the extra months, the ferie and paid permits, the
sickness, injury, maternity and gender-violence leave, the residual leave and
the notice, months or days without the diaria, the half of its monthly average
is ordinary pay, taxed as such.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms
    from italian_payroll_engine.working_time.travel.agreed.models import AgreedDiaria

__all__ = [
    "AGREED_DIARIA",
    "agreed_clause",
    "at_level",
    "clause_of",
    "monthly_pay_share",
    "paid_share",
    "with_diaria_pay",
]

#: Code of the allowance that carries the pay share of the diaria.
AGREED_DIARIA = "agreed_diaria"
_FEATURE = "travel_allowance"
_FIELD = "PeriodFacts.agreed_diaria_average"
_ZERO = Decimal(0)
_ONE = Decimal(1)


def at_level(
    clause: AgreedDiaria | None, level_code: str | None, held: frozenset[str]
) -> AgreedDiaria | None:
    """Return ``clause`` when it applies to a worker of ``level_code``.

    Returns:
        The clause, ``None`` without one, for another level or for a worker whose
        ``held`` roles lack the one it names.
    """
    if clause is None or level_code not in clause.levels:
        return None
    return clause if clause.role is None or clause.role in held else None


def clause_of(ccnl: CCNL, level_code: str, held: frozenset[str]) -> AgreedDiaria | None:
    """Return what the CCNL says of the diaria agreed at ``level_code``.

    Returns:
        The clause, ``None`` when the worker with the ``held`` roles has no
        agreed diaria.
    """
    work = ccnl.work_rules
    travel = None if work is None else work.travel_allowance
    if travel is None:
        return None
    return at_level(travel.agreed_diaria, level_code, held)


def agreed_clause(
    event: TravelAllowanceEvent, terms: TravelTerms | None
) -> AgreedDiaria | None:
    """Return the clause on the agreed diaria of the worker of the event.

    Returns:
        The clause, ``None`` when the worker's level has no agreed diaria.
    """
    rules = None if terms is None else terms.resolved(event.event_date)
    if terms is None or rules is None or terms.hourly is None:
        return None
    held = terms.roles or frozenset()
    return at_level(rules.agreed_diaria, terms.hourly.level_code, held)


def paid_share(event: TravelAllowanceEvent, terms: TravelTerms | None) -> Decimal:
    """Return the share of the diaria a day of the event is paid.

    Returns:
        The whole diaria, or the share of a day not travelled.

    Raises:
        MissingRuleError: When the event is of days not travelled and the
            CCNL pays none to the worker.
    """
    if not event.not_travelled:
        return _ONE
    clause = agreed_clause(event, terms)
    if clause is None:
        msg = "the CCNL pays no diaria for the days not travelled of the worker"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    return clause.not_travelled_share


def monthly_pay_share(
    ccnl: CCNL, level_code: str, held: frozenset[str], average: Decimal | None
) -> Decimal:
    """Return the part of the average diaria of a month that is pay.

    Returns:
        The pay share of ``average``, unrounded; zero when not stated.

    Raises:
        InvalidInputError: When an average is stated and the level has no
            agreed diaria.
    """
    if average is None:
        return _ZERO
    clause = clause_of(ccnl, level_code, held)
    if clause is None:
        msg = (
            f"level {level_code} of {ccnl.meta.ccnl_id} has no agreed diaria "
            "that is part of the pay"
        )
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
    return clause.pay_share * average


def with_diaria_pay(chain: MonthlyPayChain, amount: Decimal) -> MonthlyPayChain:
    """Return ``chain`` paying ``amount`` of the diaria as an allowance.

    Returns:
        ``chain`` itself for a zero amount.
    """
    if not amount:
        return chain
    added = Allowance(
        code=AGREED_DIARIA,
        description="pay share of the diaria fissa (istituti riflessi)",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=date.min, valid_until=None, value=amount),
            )
        ),
        part_time_proportionable=False,
        apprenticeship_pct_relevant=False,
    )
    return replace(chain, allowances=(*chain.allowances, (added, amount)))
