"""The somma esente of the worked examples of circolare AdE 4/E of 2025.

Source: Agenzia delle Entrate, circolare n. 4/E del 16 maggio 2025, par. 1.2
(https://www.agenziaentrate.gov.it/portale/documents/20143/8410823/Circolare+lavoro+dipendente+LB2025+DD+IRPEF+n.+4+del+16+maggio+2025.pdf/36979eaa-9fc5-a4ec-a7aa-136497c53f91,
sha256 fcee6be65b11257f3bd0984eac487e7b85216901234772e75623be98c3993cbe).

Esempio 1, p. 10: reddito complessivo 6,000 EUR, an employment of 62 days
with 2,000 EUR: "Il reddito annuale teorico è pari a 11.744,19 euro
[(2.000:62) x 365]. La somma spettante è pari a 106 euro".  The bracketed
formula gives 11,774.19, a misprint of one digit; both are in the
8,501-15,000 band, so the 106 EUR stands.

Esempio 2, p. 11: reddito complessivo 6,000 EUR, two employments of 62 and
30 days with 2,000 and 1,000 EUR: "Il reddito annuale teorico è pari a
11.902,17 euro [(2.000 + 1.000):(62 + 30) x 365]. La somma spettante è pari a
159 euro, determinata applicando la percentuale relativa ai redditi da 8.501
euro a 15.000 euro (5,3 per cento) al reddito di lavoro dipendente
effettivamente percepito nell'anno (3.000 euro)".

The bands of L. 207/2024 art. 1 c. 4-5 are the same in the 2026 bundle the
examples run on: the 2025 law made them structural.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.tax_credit.rules import somma_esente
from italian_payroll_engine.tax_credit.somma_esente.loaders import (
    load_somma_esente_rules,
)

_D = Decimal
_RULES = load_somma_esente_rules(2026)


@pytest.mark.parametrize(
    ("income", "days", "external", "expected"),
    [
        pytest.param(_D(2000), 62, _D(4000), _D(106), id="esempio-1"),
        pytest.param(_D(3000), 92, _D(3000), _D(159), id="esempio-2"),
    ],
)
def test_somma_esente_matches_the_circular(
    income: Decimal, days: int, external: Decimal, expected: Decimal
) -> None:
    """5.3% of the income actually earned, the band read on the annualised one."""
    assert somma_esente(income, _RULES, days, external) == expected
