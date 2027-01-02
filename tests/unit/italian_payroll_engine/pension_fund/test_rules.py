"""Resolution of the fund terms and the contributions of one run.

Rates from the tabacco bundle: ALIFOND employer 1.50% from 2025-07-01,
employee not less than 1% (art. 47 of the accord of 02/07/2025).  The cap
and solidarity rate are the 2026 values of D.Lgs. 252/2005 art. 8 c. 4 and
art. 16 c. 1: 5 300.00 and 10%.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pension_fund.inputs import (
    PENSION_FEATURE,
    PaidAbsenceCashShares,
    PensionFundEnrolment,
)
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import (
    PensionFundTerms,
    contractual_only,
    contribute,
    resolve_terms,
    upcoming_adjustment,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_RULES = ComplementaryPensionRules(
    deduction_cap=Decimal("5300.00"), solidarity_rate=Decimal("0.10")
)
_DAY = date(2026, 3, 1)
_ENROLMENT = PensionFundEnrolment("ALIFOND", Decimal("0.01"), tfr_to_fund=True)
_TABACCO = load_ccnl("tabacco-apti")
_GRAFICA = load_ccnl("grafica-editoria-aieg")
_IGIENE = load_ccnl("igiene-ambientale-utilitalia")
_PREVIAMBIENTE = PensionFundEnrolment(
    "PREVIAMBIENTE", Decimal("0.013"), tfr_to_fund=True
)


def _terms() -> PensionFundTerms:
    return resolve_terms(_TABACCO, _ENROLMENT, None, _DAY, _RULES, apprentice=False)


def test_paid_absence_carry_preserves_distinct_shares_for_this_run_only() -> None:
    """Carry EUR 10 and 20, but project ordinary 1% and 2% of EUR 2,000."""
    carried = replace(
        _terms(),
        employer_rate=Decimal("0.01"),
        employee_rate=Decimal("0.02"),
        carried_shares=PaidAbsenceCashShares(Decimal(10), Decimal(20)),
    )
    result = contribute(carried, Decimal(500), Decimal(0), Decimal(3))
    assert result.employer == Decimal(13)
    assert result.employee == Decimal(20)
    assert result.solidarity == Decimal("1.30")
    assert upcoming_adjustment(carried, Decimal(2000), Decimal(0)) == Decimal(-40)


class TestResolveTerms:
    """Fund lookup, category, rate in force and statutory rules."""

    def test_rates_in_force(self) -> None:
        """ALIFOND 1.50% employer and 1% employee minimum in 2026."""
        terms = _terms()
        assert terms.employer_rate == Decimal("0.0150")
        assert terms.employee_min_rate == Decimal("0.0100")
        assert terms.tfr_to_fund is True

    def test_no_rate_before_the_series(self) -> None:
        """ALIFOND starts on 2025-01-01 (1.20%): no rate in December 2024."""
        with pytest.raises(InvalidInputError, match="no employer rate"):
            resolve_terms(
                _TABACCO, _ENROLMENT, None, date(2024, 12, 1), _RULES, apprentice=False
            )

    def test_missing_statutory_rules(self) -> None:
        """A tax year without complementary pension rules is rejected."""
        with pytest.raises(InvalidInputError, match="no complementary pension"):
            resolve_terms(_TABACCO, _ENROLMENT, None, _DAY, None, apprentice=False)

    @pytest.mark.parametrize(
        ("apprentice", "expected"),
        [(True, Decimal("0.0105")), (False, Decimal("0.0150"))],
    )
    def test_apprentice_rate(self, *, apprentice: bool, expected: Decimal) -> None:
        """A fund with an apprentice rate charges it to apprentices only."""
        fund = _TABACCO.parameters.employer_funds[0]
        apart = fund.rate.model_copy(
            update={
                "periods": tuple(
                    p.model_copy(update={"value": Decimal("0.0105")})
                    for p in fund.rate.periods
                )
            }
        )
        params = _TABACCO.parameters.model_copy(
            update={
                "employer_funds": (fund.model_copy(update={"apprentice_rate": apart}),)
            }
        )
        ccnl = _TABACCO.model_copy(update={"parameters": params})
        terms = resolve_terms(
            ccnl, _ENROLMENT, None, _DAY, _RULES, apprentice=apprentice
        )
        assert terms.employer_rate == expected

    @pytest.mark.parametrize(
        ("ccnl", "fund_code", "erc_amount", "rate", "unknown"),
        [
            pytest.param(
                _GRAFICA, "BYBLOS", None, Decimal("0.019"), True, id="undeclared"
            ),
            pytest.param(
                _GRAFICA, "BYBLOS", Decimal(0), Decimal("0.019"), False, id="non-holder"
            ),
            pytest.param(
                _GRAFICA, "BYBLOS", Decimal(10), Decimal("0.014"), False, id="holder"
            ),
            pytest.param(
                _TABACCO, "ALIFOND", None, Decimal("0.015"), False, id="no-erc-rule"
            ),
        ],
    )
    def test_erc_rate_and_missing_status(
        self,
        ccnl: CCNL,
        fund_code: str,
        erc_amount: Decimal | None,
        rate: Decimal,
        *,
        unknown: bool,
    ) -> None:
        """Byblos charges 1.4% for ERC holders and 1.9% otherwise."""
        enrolment = PensionFundEnrolment(fund_code, Decimal("0.01"), tfr_to_fund=True)
        terms = resolve_terms(
            ccnl, enrolment, None, _DAY, _RULES, apprentice=False, erc_amount=erc_amount
        )
        assert terms.employer_rate == rate
        assert terms.erc_unknown is unknown

    @pytest.mark.parametrize(
        ("day", "expected"),
        [
            (date(2026, 12, 31), Decimal("22.00")),
            (date(2027, 1, 1), Decimal("30.50")),
        ],
    )
    def test_enrolled_monthly_amount_rises_at_the_start_of_2027(
        self, day: date, expected: Decimal
    ) -> None:
        """Previambiente art. 65 and the renewal: EUR 22 plus 8.50 from 2027."""
        terms = resolve_terms(
            _IGIENE, _PREVIAMBIENTE, None, day, _RULES, apprentice=False
        )
        assert terms.enrolled_monthly == expected

    def test_declared_conventional_base_becomes_the_fund_base(self) -> None:
        """Previambiente uses the conventional base declared at enrolment."""
        enrolment = replace(_PREVIAMBIENTE, conventional_base=Decimal("2077.84"))
        terms = resolve_terms(
            _IGIENE, enrolment, WorkerCategory.QUADRO, _DAY, _RULES, apprentice=False
        )
        assert terms.conventional_base == Decimal("2077.84")

    def test_partial_tfr_share_is_preserved(self) -> None:
        """An enrolment conferring half the TFR must not confer it all."""
        enrolment = replace(_ENROLMENT, tfr_share=Decimal("0.50"))
        terms = resolve_terms(_TABACCO, enrolment, None, _DAY, _RULES, apprentice=False)
        assert terms.tfr_share == Decimal("0.50")

    def test_ccnl_without_funds(self) -> None:
        """A CCNL with no fund rejects every enrolment."""
        bancari = load_ccnl("bancari-abi")
        with pytest.raises(InvalidInputError, match="its funds are \\[\\]"):
            resolve_terms(bancari, _ENROLMENT, None, _DAY, _RULES, apprentice=False)

    @pytest.mark.parametrize(
        ("category", "accepted"),
        [
            (WorkerCategory.QUADRO, True),
            (WorkerCategory.OPERAIO, False),
            (None, False),
        ],
    )
    def test_category_restriction(
        self, category: WorkerCategory | None, *, accepted: bool
    ) -> None:
        """A fund restricted to quadri takes only a declared quadro."""
        fund = _TABACCO.parameters.employer_funds[0].model_copy(
            update={"applies_to_categories": (WorkerCategory.QUADRO,)}
        )
        params = _TABACCO.parameters.model_copy(update={"employer_funds": (fund,)})
        ccnl = _TABACCO.model_copy(update={"parameters": params})
        if accepted:
            assert resolve_terms(
                ccnl, _ENROLMENT, category, _DAY, _RULES, apprentice=False
            )
        else:
            with pytest.raises(InvalidInputError, match="covers the categories"):
                resolve_terms(
                    ccnl, _ENROLMENT, category, _DAY, _RULES, apprentice=False
                )


class TestContribute:
    """Contributions and deduction of a run of base 2000.00."""

    @pytest.mark.parametrize(
        ("employee_base", "employee_fixed", "expected_employee"),
        [
            pytest.param(None, Decimal(0), Decimal("20.00"), id="shared-base"),
            pytest.param(
                Decimal(1000),
                Decimal("2.50"),
                Decimal("12.50"),
                id="separate-base-plus-fixed",
            ),
        ],
    )
    def test_within_the_cap(
        self,
        employee_base: Decimal | None,
        employee_fixed: Decimal,
        expected_employee: Decimal,
    ) -> None:
        """Deduct both shares in full while there is room under the cap."""
        # Employer: 1.5% of 2000. Employee: 1% of their base plus any fixed amount.
        pension = contribute(
            _terms(),
            Decimal("2000.00"),
            Decimal(0),
            employee_base=employee_base,
            employee_fixed=employee_fixed,
        )
        assert (pension.employer, pension.employee) == (
            Decimal("30.00"),
            expected_employee,
        )
        assert pension.solidarity == Decimal("3.00")
        assert pension.deductible == Decimal("30.00") + expected_employee
        assert pension.taxable_adjustment == -expected_employee

    def test_beyond_the_cap(self) -> None:
        """5 280.00 deducted: 20.00 left, the other 30.00 is taxable."""
        pension = contribute(_terms(), Decimal("2000.00"), Decimal("5280.00"))
        assert pension.deductible == Decimal("20.00")
        assert pension.taxable_adjustment == Decimal("10.00")

    def test_cap_already_exceeded(self) -> None:
        """A deducted total above the cap leaves nothing to deduct."""
        pension = contribute(_terms(), Decimal("2000.00"), Decimal("6000.00"))
        assert pension.deductible == 0

    def test_upcoming_slots(self) -> None:
        """Projected 10 000.00 of base: 150.00 employer, 100.00 employee.

        With 5 200.00 deducted, 100.00 of cap is left: the taxable rises by
        150.00 - 100.00 = 50.00.
        """
        change = upcoming_adjustment(_terms(), Decimal("10000.00"), Decimal("5200.00"))
        assert change == Decimal("50.00")


class TestContractual:
    """The contractual contribution joins the employer part."""

    def test_added_to_the_employer_part(self) -> None:
        """30.00 on 2000.00 at 1.50% plus 6.80: 36.80, solidarity 3.68."""
        pension = contribute(_terms(), Decimal("2000.00"), Decimal(0), Decimal("6.80"))
        assert (pension.employer, pension.contractual) == (
            Decimal("36.80"),
            Decimal("6.80"),
        )
        assert pension.solidarity == Decimal("3.68")

    def test_alone_without_enrolment(self) -> None:
        """6.80 alone: no rates, deducted in full within the cap."""
        pension = contractual_only(Decimal("6.80"), _RULES, Decimal(0))
        assert pension.terms is None
        assert pension.base == Decimal(0)
        assert (pension.employer, pension.employee) == (Decimal("6.80"), Decimal(0))
        assert (pension.solidarity, pension.deductible) == (
            Decimal("0.68"),
            Decimal("6.80"),
        )
        assert pension.taxable_adjustment == 0

    def test_alone_needs_the_rules_of_the_year(self) -> None:
        """A tax year without complementary pension rules is rejected."""
        with pytest.raises(InvalidInputError) as caught:
            contractual_only(Decimal("6.80"), None, Decimal(0))
        assert caught.value.feature == PENSION_FEATURE


class TestYoungMember:
    """A fund with a young member rate reads PensionFundEnrolment.young_member."""

    @staticmethod
    def _ccnl() -> CCNL:
        fund = _TABACCO.parameters.employer_funds[0]
        young = fund.rate.model_copy(
            update={
                "periods": tuple(
                    p.model_copy(update={"value": Decimal("0.0220")})
                    for p in fund.rate.periods
                )
            }
        )
        params = _TABACCO.parameters.model_copy(
            update={
                "employer_funds": (
                    fund.model_copy(update={"young_member_rate": young}),
                )
            }
        )
        return _TABACCO.model_copy(update={"parameters": params})

    @pytest.mark.parametrize(
        ("young", "rate", "unknown"),
        [
            (True, Decimal("0.0220"), False),
            (False, Decimal("0.0150"), False),
            (None, Decimal("0.0150"), True),
        ],
    )
    def test_young_member_rate(
        self,
        young: bool | None,
        rate: Decimal,
        unknown: bool,
    ) -> None:
        """2.2% for a young member, the base rate otherwise, flagged unknown."""
        enrolment = PensionFundEnrolment(
            "ALIFOND", Decimal("0.01"), tfr_to_fund=True, young_member=young
        )
        terms = resolve_terms(
            self._ccnl(),
            enrolment,
            None,
            _DAY,
            _RULES,
            apprentice=False,
        )
        assert terms.employer_rate == rate
        assert terms.young_member_unknown is unknown
