"""The facts a scenario needs: those the run names, those it assumes.

The registry of input defaults (:data:`~.policies.INPUT_DEFAULTS`) says
what each default of a public field stands for.  For one run, a fact is
``missing`` when a blocker of the run names it, and ``assumed`` when the
registry still honours it by its default alone (``pending``), the field is
left to that default and the run decided the capability it feeds.
"""

from __future__ import annotations

import dataclasses
import re
import sys
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

from ccnl_engine.default.models import DefaultPolicy, FactEnforcement
from ccnl_engine.default.policies import INPUT_DEFAULTS

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ccnl_engine.period.inputs import PeriodInput
    from ccnl_engine.period.results import PeriodResult

__all__ = ["RequiredFact", "required_facts"]


@dataclass(frozen=True, slots=True)
class RequiredFact:
    """A fact a run needs, as the caller states it.

    Attributes:
        field: The public field, e.g. ``"PeriodFacts.regione"``.
        fact: The fact in the notation of the blockers, ``"facts.regione"``.
        capability: The capability it feeds.
        enforcement: How a run honours the field left to its default.
        status: ``"missing"`` when a blocker of the run names the fact,
            ``"assumed"`` when the run took the default for it.
        consequence: What leaving the field to its default does.
        options: The values the field takes when it is an enumeration.
    """

    field: str
    fact: str
    capability: str
    enforcement: FactEnforcement
    status: str
    consequence: str
    options: tuple[str, ...] = ()


def _members(root: object) -> Iterator[object]:
    """Walk ``root`` and every dataclass instance it holds, depth first.

    Yields:
        Each dataclass instance once.
    """
    stack, seen = [root], set()
    while stack:
        item = stack.pop()
        if id(item) in seen:
            continue
        seen.add(id(item))
        if dataclasses.is_dataclass(item) and not isinstance(item, type):
            yield item
            stack.extend(getattr(item, f.name) for f in dataclasses.fields(item))
        elif isinstance(item, (tuple, list, frozenset, set)):
            stack.extend(item)


def _defaulted(request: PeriodInput, owner: str, name: str) -> bool:
    """Tell whether an instance of ``owner`` in ``request`` leaves ``name`` default.

    Returns:
        ``True`` when one does; ``False`` when none does or none is held.
    """
    for item in _members(request):
        if type(item).__name__ != owner:
            continue
        # The registry names fields with a default only (its own tests).
        specs = dataclasses.fields(item)  # type: ignore[arg-type]
        spec = next(f for f in specs if f.name == name)
        default = (
            spec.default_factory()
            if spec.default_factory is not dataclasses.MISSING
            else spec.default
        )
        if getattr(item, name) == default:
            return True
    return False


def _options(request: PeriodInput, owner: str, name: str) -> tuple[str, ...]:
    """Return the values of an enumeration field.

    The annotation is read as written, its names looked up in the module of
    the class: an annotation only imported for type checking is not one.

    Returns:
        The values of the enumeration, ``()`` for any other field.
    """
    for item in _members(request):
        if type(item).__name__ != owner:
            continue
        specs = dataclasses.fields(item)  # type: ignore[arg-type]
        spec = next((f for f in specs if f.name == name), None)
        scope = vars(sys.modules[type(item).__module__])
        for token in re.findall(r"\w+", str(None if spec is None else spec.type)):
            kind = scope.get(token)
            if isinstance(kind, type) and issubclass(kind, Enum):
                return tuple(str(member.value) for member in kind)
    return ()


#: The requests of the facade: a field of one is not a field of another.
_REQUESTS = frozenset({"PeriodInput", "CompetenceYearPlan", "TaxYearPlan"})


def required_facts(
    request: PeriodInput, result: PeriodResult
) -> tuple[RequiredFact, ...]:
    """Return the facts ``result`` names as missing and those it assumed.

    Returns:
        One entry per field of the registry the run needs and was not
        given, in registry order; a field of another request (a year plan
        when the request is a period) is not one the caller can fill, and
        is left out, so a fact appears once, on the path of ``request``.
    """
    others = _REQUESTS - {type(request).__name__}
    named = {b.detail for b in result.blockers}
    noticed = {i.fact for i in result.issues if not i.blocks}
    decided = {d.capability for d in result.decisions}
    found: list[RequiredFact] = []
    for path, default in INPUT_DEFAULTS.items():
        if default.policy is not DefaultPolicy.REQUIRES_FACT:
            continue
        fact, capability = default.fact or "", default.capability or ""
        enforcement = default.enforcement or FactEnforcement.PENDING
        owner, _, name = path.partition(".")
        if owner in others:
            continue
        # A blocker names the fact, or its last part (``category``).
        if {fact, fact.rpartition(".")[2], name} & named:
            status = "missing"
        elif (enforcement is FactEnforcement.NOTICED and fact in noticed) or (
            enforcement is FactEnforcement.PENDING
            and capability in decided
            and _defaulted(request, owner, name)
        ):
            status = "assumed"
        else:
            continue
        found.append(
            RequiredFact(
                field=path,
                fact=fact,
                capability=capability,
                enforcement=enforcement,
                status=status,
                consequence=default.reason,
                options=_options(request, owner, name),
            )
        )
    return tuple(found)
