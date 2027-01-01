"""Hand oracle: the Autorimesse trasferta, of the personale viaggiante only.

CCNL ANIASA 2025-2027, art. 22 (PDF pp. 48-49): the personale viaggiante
gets "per il pernottamento: € 55,00 per ogni pasto: € 30,00" in Italy and
"€ 75,00" and "€ 35,00" abroad; with board and lodging "convenzionato alla
pari con il trattamento di vitto e alloggio dei viaggiatori", in place of
those, 5.50 / 6.50 / 8.50 in Italy and 7.00 / 8.50 / 11.00 abroad for 8-12,
12-18 and 18-24 hours away; nothing for a service of up to 6 hours.  The
altro personale is refunded its costs: no allowance.  March 2026.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.working_time.travel.quota.models import TravelQuotas


def test_the_quotas_abroad_come_in_pairs() -> None:
    """A meal abroad without the overnight stay abroad is not a rule."""
    series = TimeSeries.model_validate({
        "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "35"}]
    })
    with pytest.raises(ValidationError, match="both the meal and the overnight"):
        TravelQuotas(meal=series, overnight=series, abroad_meal=series)
