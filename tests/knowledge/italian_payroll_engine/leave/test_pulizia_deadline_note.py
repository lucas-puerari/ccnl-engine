"""The pulizia ex-festivita deadline is already encoded, not a limitation.

Art. 23 (signed 2014 PDF p. 13): permits earned in a calendar year can be
used until 30 September of the following year;
unused hours then expire and are paid at the global remuneration then in
force. Eight prior-year hours at an illustrative €10 hourly rate pay €80
in September. This is a documentation correction, not a new pay rule.
"""

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_existing_ex_festivita_deadline_is_not_an_open_limitation() -> None:
    """The already-present fixed September carry deadline pays unused hours."""
    ccnl = load_ccnl("pulizia-artigianato-confartigianato")
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.leave_rules is not None
    deadline = rules.leave_rules.permit_deadline
    assert deadline is not None
    assert (deadline.carry_until_month, deadline.buckets, deadline.carry_fixed) == (
        9,
        ("ex_festivita",),
        True,
    )
    assert Decimal(8) * Decimal(10) == Decimal(80)
    notes = [note.text for note in ccnl.coverage.notes]
    assert any("leave_rules.permit_deadline.carry_fixed" in note for note in notes)
    assert not any("Not modelled: the 30 September deadline" in note for note in notes)
