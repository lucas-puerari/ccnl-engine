"""Taxable income of one run: PdR split, run taxable and annual projection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import contribution_base, money
from italian_payroll_engine.pay_item.services import _ZERO
from italian_payroll_engine.pension_fund.services import projected_adjustment
from italian_payroll_engine.regime.impatriati.rules import impatriati_reduction

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.pension_fund.rules import PensionContribution


@dataclass(frozen=True)
class _PdrSplit:
    """PdR of the run within and beyond the annual cap.

    The PdR enters both net of its employee INPS: the limit "deve essere
    assunto al netto dei contributi previdenziali [...] al lordo della
    ritenuta fiscale [...] e al netto delle trattenute previdenziali
    obbligatorie" (AdE circ. 28/E/2016 par. 1.4, p. 17).

    Attributes:
        eligible: Part taxed at the substitute rate.
        excess: Part beyond the cap, taxed ordinarily.
        substitute_tax: Substitute tax on ``eligible``.
        inps: Employee INPS of the PdR, out of ``eligible`` and ``excess``.
    """

    eligible: Decimal
    excess: Decimal
    substitute_tax: Decimal
    inps: Decimal = _ZERO

    @property
    def net(self) -> Decimal:
        """The PdR net of its employee INPS."""
        return self.eligible + self.excess


@dataclass(frozen=True)
class _Taxable:
    """Taxable income of the run.

    Attributes:
        irpef_base: Event IRPEF base plus the PdR excess.
        period: Taxable income of the run.
        projected: Annual taxable income: the opening YTD, the run and the
            recurring pay of the slots still to come.
        separate: Part of :attr:`period` withheld apart from the pay of the
            period (art. 23 c. 2 lett. b) DPR 600/1973).
        apart_inps: Employee INPS of the pay taxed apart (art. 17 TUIR),
            left out of :attr:`period`.
    """

    irpef_base: Decimal
    period: Decimal
    projected: Decimal
    separate: Decimal = _ZERO
    apart_inps: Decimal = _ZERO


def _inps_share(
    inp: _AmountsInput, inps_employee: Decimal, employee_rate: Decimal, part: Decimal
) -> Decimal:
    """Return the part of the employee INPS of the run that ``part`` owes.

    The INPS of the run is one amount, on its base rounded to the euro, and
    each pay takes its share of it, the additional 1% IVS and the IVS ceiling
    included.  The cents that rounding moves stay on the ordinary pay; a run
    that pays nothing else has none, so its pay takes the whole amount: at
    the rate, a notice of 751.88 would owe 70.98 of the 70.99 of the run and
    leave an ordinary taxable of -0.01.

    Returns:
        ``inps_employee`` when ``part`` is all the INPS base of the run; its
        proportion over that base when it is less; at the rate of the run
        when it is more, an absence having taken the pay below zero; zero
        for a domestic worker, whose contributions go by the hour worked.
    """
    rules = inp.rules.inps
    if rules is None:
        return _ZERO
    base = inp.monthly_gross + inp.event_inps_base
    if part == base:
        return inps_employee
    if _ZERO < part < base:
        rounded = contribution_base(base, whole_euro=rules.base_whole_euro)
        return money(inps_employee * part / (rounded or base))
    return money(part * employee_rate)


def _alone_in_the_run(inp: _AmountsInput, part: Decimal, irpef_base: Decimal) -> bool:
    """Whether ``part``, the pay taxed apart, is all the pay of the run.

    A sum of the firm can be in the INPS base without any pay (15% of a fixed
    contribution to the Cassa Edile): the pay taxed apart still takes the whole
    INPS, or its cents would leave an ordinary taxable below zero.

    Returns:
        True when the base is larger than ``part`` with no ordinary pay in it.
    """
    larger = _ZERO < part < inp.event_inps_base
    return larger and not inp.monthly_gross and not irpef_base


def pdr_split(
    inp: _AmountsInput, inps_employee: Decimal, employee_rate: Decimal
) -> _PdrSplit:
    """Split the PdR of the run, net of its INPS, at what is left of its cap.

    PdR eligibility must be resolved before taxable, because any excess
    beyond the annual cap (L. 199/2025, comma 9) returns to the ordinary
    IRPEF base.  Both the cap and the substitute tax take the PdR net of
    the employee INPS (:class:`_PdrSplit`).

    Returns:
        The eligible and excess parts, the substitute tax and the INPS.
    """
    inps = _inps_share(inp, inps_employee, employee_rate, inp.event_substitute_base)
    net = inp.event_substitute_base - inps
    headroom = max(_ZERO, inp.pdr_rules.max_amount - inp.opening.fringe.pdr)
    eligible = min(net, headroom)
    return _PdrSplit(
        eligible=eligible,
        excess=net - eligible,
        substitute_tax=money(eligible * inp.pdr_rules.flat_tax_rate),
        inps=inps,
    )


def taxable_income(
    inp: _AmountsInput,
    inps_employee: Decimal,
    employee_rate: Decimal,
    pdr: _PdrSplit,
    pension: PensionContribution | None = None,
) -> _Taxable:
    """Return the taxable income of the run and its annual projection.

    The run enters with its actual employee INPS (IVS ceiling and 1%
    addizionale included), less that of the pay taxed apart (art. 19 c. 2
    TUIR: "al netto dei contributi obbligatori"); only the slots still to
    come are projected at the current rate, so the last slot settles on
    the final taxable income.
    Pension fund contributions change the taxable of the run by their
    :attr:`~italian_payroll_engine.pension_fund.rules.PensionContribution\
.taxable_adjustment`, and the projection by the same change on the slots
    still to come, within the deduction cap left.

    Returns:
        The run and projected annual taxable income.
    """
    # Excess PdR beyond the cap is taxed ordinarily; add it back to the IRPEF base.
    irpef_base = inp.event_irpef_base + pdr.excess
    # The employee INPS on what is taxed apart reduces that taxable instead:
    # with a PdR, what its share left of the share of the two together.
    together = inp.event_apart_inps_base
    if pdr.inps:
        together += inp.event_substitute_base
    if inp.rules.inps and _alone_in_the_run(inp, together, irpef_base):
        apart_inps = inps_employee - pdr.inps
    else:
        share = _inps_share(inp, inps_employee, employee_rate, together)
        apart_inps = share - pdr.inps
    # The employee INPS of the PdR is already out of the PdR split, net.
    period_taxable = money(
        inp.monthly_gross - inps_employee + apart_inps + pdr.inps + irpef_base
    )
    if pension is not None:
        period_taxable += pension.taxable_adjustment
    upcoming = inp.upcoming_gross + inp.upcoming_elements
    upcoming_inps = money(upcoming * employee_rate)
    # D.Lgs. 209/2023 art. 5: the impatriati regime takes its share of the
    # income still within the yearly limit out of the taxable.
    cut = upcoming_cut = _ZERO
    if inp.impatriati is not None:
        earnings = inp.opening.earnings
        before = earnings.gross - earnings.inps_employee - earnings.pension_deducted
        year = inp.rules.year
        cut = impatriati_reduction(inp.impatriati, year, period_taxable, before)
        upcoming_cut = impatriati_reduction(
            inp.impatriati, year, upcoming - upcoming_inps, before + period_taxable
        )
    period_taxable -= cut
    # AdE circ. 2/E/2026 par. 1: pay under the substitute tax "non concorre
    # alla formazione del reddito complessivo", so it stays out of the
    # projection the deductions are set on.
    projected = (
        inp.opening.earnings.taxable
        + period_taxable
        + upcoming
        - upcoming_inps
        - inp.upcoming_substitute
        - upcoming_cut
        + projected_adjustment(inp, pension)
    )
    return _Taxable(
        irpef_base=irpef_base,
        period=period_taxable,
        projected=projected,
        separate=_separate(inp, period_taxable, employee_rate, pdr),
        apart_inps=apart_inps,
    )


def _separate(
    inp: _AmountsInput, period_taxable: Decimal, employee_rate: Decimal, pdr: _PdrSplit
) -> Decimal:
    """Return the taxable the run withholds on under art. 23 c. 2 lett. b).

    The lett. b) of art. 23 c. 2 DPR 600/1973 covers "le mensilità
    aggiuntive e ... i compensi della stessa natura": the whole run of a
    tredicesima or quattordicesima, and the premiums of another run (AdE
    circ. 15/E/2007 par. 2.4: "premi trimestrali, semestrali e annuali"),
    the PdR beyond its cap included, net of the employee INPS at the rate
    of the run.

    Returns:
        The lett. b) taxable, between zero and ``period_taxable``.
    """
    if inp.additional_month:
        return max(_ZERO, period_taxable)
    premiums = money(inp.event_separate_base * (1 - employee_rate)) + pdr.excess
    return max(_ZERO, min(period_taxable, premiums))
