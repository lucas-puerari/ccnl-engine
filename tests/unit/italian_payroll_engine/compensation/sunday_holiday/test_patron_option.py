"""Logistica Confetra art. 60 c. 7: the patron saint holiday, or permits."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.coincidence.rules import (
    patron_holiday,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employer.option.models import PATRON_PERMITS
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_SLUG = "logistica-trasporto-confetra-viaggiante"
_DECLARED = load_ccnl(_SLUG).parameters.employer_options


class _NoDefault(BundledKnowledgeRepository):
    """The bundle with the patron option of Logistica left without a default."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        params = ccnl.parameters
        option = params.employer_options[PATRON_PERMITS]
        open_option = option.model_copy(update={"default": None})
        options = {**params.employer_options, PATRON_PERMITS: open_option}
        update = {"employer_options": options}
        return ccnl.model_copy(update={"parameters": params.model_copy(update=update)})


def test_the_patron_holiday_of_the_employer() -> None:
    """The stated day, unless the option replaces it or leaves it open."""
    open_option = _NoDefault().load_ccnl(_SLUG).parameters.employer_options

    def employer(options: dict[str, str]) -> EmployerProfile:
        return EmployerProfile(
            headcount=Headcount(5), patron_saint_day="06-29", options=options
        )

    assert patron_holiday(_DECLARED, employer({})) == "06-29"
    assert patron_holiday(_DECLARED, employer({PATRON_PERMITS: "permits"})) is None
    assert patron_holiday({}, employer({})) == "06-29"
    assert patron_holiday(open_option, employer({})) is None
    assert patron_holiday(open_option, employer({PATRON_PERMITS: "holiday"})) == (
        "06-29"
    )
