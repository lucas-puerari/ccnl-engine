"""A Turismo rest extension counts for the ratei alone.

Art. 114 bis c. 5 (renewal of 18 January 2014, pp. 15-16): "si terrà conto
della maggiore durata del rapporto ai soli fini del calcolo dei ratei di
ferie, tredicesima e quattordicesima mensilità, con esclusione del
trattamento di fine rapporto e di ogni altro istituto".  September 2026 has
26 working days (Monday to Saturday), October 1-3 three.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.rest_extension.ratei.rules import (
    extension_credit,
    extension_days,
    extension_term,
    month_working,
    permit_service,
)
from ccnl_engine.compensation.rest_extension.ratei.services import (
    RateiOnlyExclusion,
    ratei_only_exclusion,
)
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.inputs import EmploymentPeriod, FixedTerm, Permanent
from ccnl_engine.pay_item.facade import (
    CompetencePeriod,
    ExtraMonthEarning,
    OneOffEarning,
)

_HIRED = date(2026, 6, 1)
_TERM = date(2026, 9, 30)
_TURISMO = load_ccnl("turismo-federalberghi")


def _period(end: date) -> EmploymentPeriod:
    return EmploymentPeriod(_HIRED, end, TerminationCause.MUTUAL_AGREEMENT)


def _term(term: date = _TERM) -> FixedTerm:
    return FixedTerm(renewals=0, term_ends_on=term)


def test_the_extended_term_of_turismo() -> None:
    """The term of a fixed term ended past it, under the clause."""
    assert extension_term(_TURISMO, _term(), _period(date(2026, 10, 3))) == _TERM


@pytest.mark.parametrize(
    ("ccnl", "contract", "end"),
    [
        ("pubblici-esercizi-fipe-angem", _term(), date(2026, 10, 3)),
        ("turismo-federalberghi", _term(), _TERM),
        ("turismo-federalberghi", Permanent(), date(2026, 10, 3)),
        ("no-rules", _term(), date(2026, 10, 3)),
    ],
    ids=["fipe", "not-extended", "permanent", "no-rules"],
)
def test_no_term_without_the_clause_or_the_extension(
    ccnl: str, contract: object, end: date
) -> None:
    """FIPE art. 127 keeps the TFR; an unextended or permanent contract has none."""
    loaded = (
        _TURISMO.model_copy(update={"work_rules": None})
        if ccnl == "no-rules"
        else load_ccnl(ccnl)
    )
    assert extension_term(loaded, contract, _period(end)) is None


def test_the_days_of_the_extension() -> None:
    """1, 2 and 3 October."""
    assert extension_days(_TERM, _period(date(2026, 10, 3))) == {
        date(2026, 10, 1),
        date(2026, 10, 2),
        date(2026, 10, 3),
    }


@pytest.mark.parametrize(
    ("term", "end", "month", "working"),
    [
        (_TERM, date(2026, 10, 3), date(2026, 10, 1), (3, 0)),
        (date(2026, 9, 28), date(2026, 10, 3), date(2026, 9, 1), (26, 24)),
        (_TERM, date(2026, 10, 3), date(2026, 9, 1), (26, 26)),
    ],
    ids=["october", "september-split", "september-whole"],
)
def test_the_working_days_with_and_without_the_extension(
    term: date, end: date, month: date, working: tuple[int, int]
) -> None:
    """Monday to Saturday, up to the last day and up to the term."""
    assert month_working(month.year, month.month, term, _period(end)) == working


@pytest.mark.parametrize(
    ("term", "end", "credit"),
    [
        (_TERM, date(2026, 10, 3), Decimal(3) / 26),
        (date(2026, 9, 28), date(2026, 10, 3), Decimal(2) / 26 + Decimal(3) / 26),
        (date(2026, 12, 30), date(2027, 1, 2), Decimal(2) / 26),
        (date(2026, 7, 30), date(2026, 7, 31), Decimal(0)),
    ],
    ids=["october", "two-months", "new-year-december-whole", "july-whole"],
)
def test_the_months_of_ratei_the_extension_adds(
    term: date, end: date, credit: Decimal
) -> None:
    """Each month by 26ths, a whole month at most."""
    assert extension_credit(term, _period(end)) == credit


def test_the_permits_do_not_accrue_on_the_extension() -> None:
    """The extension days are suspended for the permits of art. 111."""
    service = permit_service(
        _TURISMO,
        _term(),
        _period(date(2026, 10, 3)),
        date(2026, 10, 1),
        frozenset(),
        known=True,
    )
    assert service is not None
    assert (service.served, service.working, service.days) == (0, 0, 31)
    assert service.known is True
    assert (
        permit_service(
            _TURISMO, _term(), _period(_TERM), date(2026, 9, 1), frozenset(), known=True
        )
        is None
    )


def _ctx(end: date, month: date, contract: object | None = None) -> SimpleNamespace:
    return SimpleNamespace(
        request=SimpleNamespace(
            contract_type=_term() if contract is None else contract,
            employment_period=_period(end),
        ),
        contract=SimpleNamespace(ccnl=_TURISMO, tctx=SimpleNamespace(competence=month)),
        tfr_pay=Decimal("195.66"),
    )


def _extra(amount: str, months: str) -> ExtraMonthEarning:
    return ExtraMonthEarning(
        item_id="extra_month_thirteenth_x",
        competence_period=_competence(),
        payment_date=date(2026, 10, 27),
        quantity=Decimal(months) / 12,
        amount=Decimal(amount),
        month_number=13,
        source="ratei",
    )


def _competence() -> CompetencePeriod:
    return CompetencePeriod(year=2026, month=10)


def test_the_tfr_base_leaves_out_the_extension() -> None:
    """195.66 of the days, 16.30 of the 13th and 16.30 of the ferie."""
    ferie = OneOffEarning(
        item_id="leave_ferie_x",
        competence_period=_competence(),
        payment_date=date(2026, 10, 27),
        quantity=Decimal("0.25"),
        amount=Decimal("16.30"),
        source="ferie",
    )
    other = OneOffEarning(
        item_id="leave_rol_x",
        competence_period=_competence(),
        payment_date=date(2026, 10, 27),
        quantity=Decimal(1),
        amount=Decimal("9.86"),
        source="rol",
    )
    months = str(Decimal(4) + Decimal(3) / 26)
    items = (_extra("581.53", months), ferie, other)
    exclusion = ratei_only_exclusion(
        _ctx(date(2026, 10, 3), date(2026, 10, 1)),  # type: ignore[arg-type]
        items,
    )
    assert exclusion.tfr_excluded == Decimal("195.66") + Decimal("16.30") * 2
    assert (exclusion.items, exclusion.entries) == ((), ())


def test_a_settlement_shorter_than_the_extension_is_left_out_whole() -> None:
    """Never more than the item: a 13th of 1/26 of a month."""
    items = (_extra("5.00", str(Decimal(1) / 26)),)
    exclusion = ratei_only_exclusion(
        _ctx(date(2026, 10, 3), date(2026, 10, 1)),  # type: ignore[arg-type]
        items,
    )
    assert exclusion.tfr_excluded == Decimal("195.66") + Decimal("5.00")


def test_a_month_without_working_days_excludes_no_pay() -> None:
    """1 November 2026 is a Sunday: no working day to share the pay by."""
    exclusion = ratei_only_exclusion(
        _ctx(date(2026, 11, 1), date(2026, 11, 1), _term(date(2026, 10, 31))),  # type: ignore[arg-type]
        (),
    )
    assert exclusion.tfr_excluded == 0


def test_no_extension_excludes_nothing() -> None:
    """A contract ended at its term keeps its TFR base."""
    exclusion = ratei_only_exclusion(_ctx(_TERM, date(2026, 9, 1)), ())  # type: ignore[arg-type]
    assert exclusion == RateiOnlyExclusion()


@dataclass(frozen=True)
class _Totals:
    tfr_base: Decimal
    inps_base: Decimal


def test_the_exclusion_lowers_the_tfr_base() -> None:
    """Only the TFR base of the totals moves."""
    totals = _Totals(Decimal(1000), Decimal(1000))
    moved = RateiOnlyExclusion(Decimal("10.50")).added_to(totals)  # type: ignore[arg-type]
    assert (moved.tfr_base, moved.inps_base) == (Decimal("989.50"), Decimal(1000))
