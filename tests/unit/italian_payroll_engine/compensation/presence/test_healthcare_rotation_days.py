"""Art. 61(c), cached PDF p. 91: daily rotation rates on actual service days."""

from datetime import date

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_art_four_effective_date() -> None:
    """The 8 October 2020 signing gives no daily rate before 9 October 2020."""
    rules = load_ccnl("sanita-privata-aiop-aris").parameters.daily_presence_allowances
    assert len(rules) == 8
    rotation = {rule.code: rule for rule in rules if rule.code.startswith("ROTATION_")}
    assert set(rotation) == {
        "ROTATION_THREE_AUX_DAILY",
        "ROTATION_THREE_HEALTH_TECH_DAILY",
        "ROTATION_TWO_DAILY",
    }
    for rule in rotation.values():
        assert not rule.rate.applies_on(date(2020, 10, 8))
        assert rule.rate.applies_on(date(2020, 10, 9))
