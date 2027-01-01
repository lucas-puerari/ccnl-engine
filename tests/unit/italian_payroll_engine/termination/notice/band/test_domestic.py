"""Lavoro domestico art. 40: the notice by weekly hours and service.

"per i rapporti non inferiori a 25 ore settimanali: fino a 5 anni [...] 15
giorni di calendario; oltre i 5 anni [...] 30 giorni di calendario. I
suddetti termini saranno ridotti del 50% nel caso di dimissioni [...] Per i
rapporti inferiori alle 25 ore settimanali: fino a 2 anni [...] 8 giorni di
calendario; oltre i 2 anni [...] 15 giorni di calendario."  A household is
not a withholding agent: it withholds no tax on the indemnity.
"""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.termination.notice.band.services import _unstated
from tests.unit.italian_payroll_engine.termination.notice.test_worker import _terms

_NON = "lavoro-domestico-non-convivente"


def test_the_weekly_hours_are_asked() -> None:
    """A CCNL of bands by hours, without the hours: the issue names them."""
    work = load_ccnl(_NON).work_rules
    assert work is not None
    effect = _unstated(_terms(rules=work.notice, level="B"))

    assert effect is not None
    (issue,) = effect.issues
    assert (issue.code, issue.fact) == ("notice_weekly_hours_unknown", "weekly_hours")
