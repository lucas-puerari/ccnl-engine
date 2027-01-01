"""What an employment accepts as the name of its contract."""

from __future__ import annotations

from dataclasses import replace
from functools import partial

from tests.knowledge.italian_payroll_engine.builders_configuration import commercio_l4
from tests.mutation.italian_payroll_engine.refusals import assert_refused


def test_a_name_that_is_neither_a_slug_nor_a_code_is_refused() -> None:
    """The error gives an example of each."""
    assert_refused(
        partial(replace, commercio_l4(), ccnl_id="Commercio Terziario"),
        "Employment.ccnl_id must be a CCNL slug such as "
        "'metalmeccanico-federmeccanica' or a CNEL code such as 'E042'; got "
        "'Commercio Terziario'",
        "Employment.ccnl_id",
        "employment_facts",
    )
