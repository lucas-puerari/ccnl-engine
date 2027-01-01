"""Edilizia ANCE Art. 17: the holidays of the operai on a Sunday are hours.

'Il trattamento economico per le festività di cui al punto 3) è dovuto anche
nel caso in cui tali festività coincidano con il sabato o la domenica': the
8 holiday hours the run states pay them; no daily quota is paid apart and
no limitation is recorded.  25 April 2027 is a Sunday.
"""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_the_clause_lists_the_holidays_of_point_3() -> None:
    """Eleven national holidays and the patron saint."""
    rules = load_ccnl("edilizia-ance").work_rules
    assert rules is not None
    assert rules.sunday_holidays is not None

    assert len(rules.sunday_holidays.holidays) == 12
    assert rules.sunday_holidays.divisor is None
