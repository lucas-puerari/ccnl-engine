"""Domestic 2026 Table B, H and L: BS 737.39 + 97.06 + 30.27 = 864.72.

The signed CCNL minimum table on PDF page 59 (sha256
122ca6a72196a835976abac7fb988dc1502973941d52891a546512347fdc9dcf)
lists monthly BS pay of 737.39, the Table H monthly sitter payment of
97.06 for Table B workers, and the Table L monthly certification payment
of 30.27. Without certification the same month's cash gross is 834.45.
The caller attests both the under-six child and the certification conditions.
"""

from italian_payroll_engine.catalog.loaders import load_ccnl

_SLUG = "lavoro-domestico-convivente-orario-ridotto"


def test_allowances_are_level_local_and_require_attested_roles() -> None:
    """Only B and BS have Table L; only BS has Table H in Table B."""
    agreement = load_ccnl(_SLUG)
    for level, expected in (
        ("B", {"IND_CERTIFICAZIONE_UNI"}),
        ("BS", {"IND_BABYSITTER", "IND_CERTIFICAZIONE_UNI"}),
        ("C", set()),
    ):
        allowances = agreement.level_by_code(level).fixed_allowances
        assert {a.code for a in allowances if a.role is not None} == expected
