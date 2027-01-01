"""Schema 30 state had no payroll debt to carry."""

from __future__ import annotations

from italian_payroll_engine.balance.persistence.migration.services import (
    _no_net_pay_debt,
)


def test_legacy_obligations_gain_a_zero_balance() -> None:
    """The migration preserves all other obligations and leaves the input alone."""
    fields: dict[str, object] = {"form730": {"$tuple": []}}
    tree = {"fields": {"cash": {"fields": {"obligations": {"fields": fields}}}}}
    assert _no_net_pay_debt(tree) == {
        "fields": {
            "cash": {
                "fields": {
                    "obligations": {
                        "fields": {
                            "form730": {"$tuple": []},
                            "net_pay_debt": {"$decimal": "0"},
                        }
                    }
                }
            }
        }
    }
    assert fields == {"form730": {"$tuple": []}}
