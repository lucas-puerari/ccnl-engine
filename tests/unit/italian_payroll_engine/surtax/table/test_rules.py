"""Regional surtax of the 2026 conguaglio on the MEF 2026 tables.

Commercio L4, employed since 2020 and computed by the engine for 2026, no
municipality except where a test checks the status of the whole run: a run
without ``comune_belfiore`` is incomplete (``residence_unknown``), so the
Veneto status test places the worker in Vicenza (L840), whose 2026 row has
2026 rates and no exemption for a category of income.  The expected
amounts are computed below from the MEF Dipartimento delle Finanze pages
retrieved on 27 September 2026, on the annual taxable income the
conguaglio reports:

- Lombardia, https://www1.finanze.gov.it/finanze2/dipartimentopolitichefiscali/
  fiscalitalocale/addregirpef/addregirpef.php?reg=10&anno=2026: 1.23% up to
  15,000, 1.58% up to 28,000, 1.72% up to 50,000, 1.73% above (L.R. 10/2003
  art. 72 c. 1);
- Veneto, ``...addregirpef.php?reg=21&anno=2026``: 1.23% aliquota unica;
  0.9% for a taxpayer with a disability or with a dependent family member
  with a disability, up to 50,000 (L.R. 19/2005 art. 1 c. 5).  The engine
  does not apply that rate: with a dependent child declared the result is
  provisional and names the provision.

Both surtaxes are due only when net IRPEF is due (D.Lgs. 446/1997 art. 50
c. 2); the IRPEF oracle confirms it is.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import IssueCause
from italian_payroll_engine.results import CalculationStatus
from italian_payroll_engine.surtax.table.rules import SurtaxTable

pytestmark = pytest.mark.legal_scenario


@pytest.mark.parametrize(
    ("name", "reason", "amount", "status", "code"),
    [
        (
            "Municipality",
            "prior_year_rates_applied",
            Decimal(80),
            CalculationStatus.PROVISIONAL,
            "municipal_surtax_prior_year_rates",
        ),
        (
            None,
            "table_unknown",
            None,
            CalculationStatus.INCOMPLETE,
            "municipal_surtax_table_unknown",
        ),
    ],
)
def test_table_issues_keep_the_jurisdiction_capability(
    name: str | None,
    reason: str,
    amount: Decimal | None,
    status: CalculationStatus,
    code: str,
) -> None:
    """The municipality's provisional or missing amount carries its own blocker."""
    table = SurtaxTable(
        "addizionale_comunale",
        "municipal_surtax_table_unknown",
        "L840",
        name,
        None,
        2026,
        Decimal(10_000),
    )
    decision = table.decide(
        reason, amount, CalculationStatus.PROVISIONAL, rates_year="2024"
    )
    assert (decision.inputs["tax_year"], decision.amount, decision.status) == (
        "2026",
        amount,
        status,
    )
    extra = table.provisional_issue(
        "specific_exemption_unknown", "Exemption is not modeled."
    )
    assert (extra.capability, extra.status) == (
        "addizionale_comunale",
        CalculationStatus.PROVISIONAL,
    )
    issue, *rest = table.issues_of(decision, extra)
    assert (issue.code, issue.capability, issue.status, issue.cause) == (
        code,
        "addizionale_comunale",
        status,
        IssueCause.RULE,
    )
    assert rest == ([] if amount is None else [extra])
