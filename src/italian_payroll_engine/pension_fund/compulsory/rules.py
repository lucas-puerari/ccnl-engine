"""The firm share of a pension fund, beside a compulsory fund.

Logistica art. 50 c. 2 (p. 63) gives the 1% of the firm to Priamo "per il
personale dipendente non tenuto al versamento al FASC": a worker the FASC
covers may join Priamo with the own share and the TFR, without that of the
firm.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.fund.health.coverage.rules import covers_worker

if TYPE_CHECKING:
    from italian_payroll_engine.pension_fund.rules import PensionFundTerms
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["beside_compulsory"]


def beside_compulsory(ctx: RunContext, terms: PensionFundTerms) -> PensionFundTerms:
    """Return ``terms`` without the firm share a compulsory fund stands for.

    The months of the probation count: the compulsory fund goes back to the
    hire once it is over.

    Returns:
        ``terms`` with an employer rate of zero when a fund of the CCNL
        ``in_place_of`` this one covers the worker, else ``terms``.
    """
    contract = ctx.contract
    level, day = contract.level.code, contract.tctx.competence
    for fund in contract.ccnl.parameters.health_funds:
        whole = fund.model_copy(update={"excludes_probation": False})
        if fund.in_place_of == terms.fund.code and covers_worker(
            whole, ctx.request, ctx.worker_category, level, day
        ):
            return replace(terms, employer_rate=Decimal(0))
    return terms
