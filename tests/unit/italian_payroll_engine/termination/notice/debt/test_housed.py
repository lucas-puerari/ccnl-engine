"""The reading a run names when it withholds the notice of a housed worker.

Lavoro domestico art. 40: c. 1 halves "i suddetti termini" on a resignation,
c. 3 sets 30 and 60 days for a worker with a dwelling of the employer.  Level
BS live-in with board and lodging: 1253.19 x 13 / 12 = 1357.62 a month.
"""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.termination.notice.protection.rules import (
    halved_housed_notice,
)

_CCNL = "lavoro-domestico-convivente"


def test_the_halved_notice_keeps_the_rest_of_the_rules() -> None:
    """15 and 30 days in place of 30 and 60, for the bands of a dwelling alone."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.notice is not None
    rules = work.notice

    assert halved_housed_notice(rules) is None
    housed = rules.model_copy(update={"bands": rules.housed_bands})
    halved = halved_housed_notice(housed)
    assert halved is not None
    assert [b.days for b in halved.bands] == [15, 30]
    assert [b.up_to_months for b in halved.bands] == [12, None]
    assert halved.provenance == rules.provenance
