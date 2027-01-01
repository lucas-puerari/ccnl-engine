"""A seasonal apprentice with a term earns no increment of the operai agricoli.

Allegato 10 (PDF p. 124) allows apprentices 'anche a tempo determinato' in
seasonal cycles; art. 54 grants the increments to 'gli operai a tempo
indeterminato'.  Area1, March 2026, 30 months: a permanent apprentice is
paid the 12.50 increment of the biennium, a fixed-term one is not.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Apprentice


def test_the_term_is_a_bool() -> None:
    """A term is stated or not."""
    with pytest.raises(InvalidInputError):
        Apprentice(months_elapsed=1, fixed_term="yes")  # type: ignore[arg-type]
