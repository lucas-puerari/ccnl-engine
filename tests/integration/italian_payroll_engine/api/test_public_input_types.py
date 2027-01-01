"""Every type a caller must build for a public input is public.

The annotations of the public input classes are followed field by field: a
dataclass, model or enum they name must be exported by a public module, or
stand in the exceptions below with the reason.
"""

from __future__ import annotations

import ast
import dataclasses
import enum
import importlib
import inspect
import typing

from pydantic import BaseModel

#: Modules whose names a caller may import.
_PUBLIC_MODULES = (
    "italian_payroll_engine",
    "italian_payroll_engine.inputs",
    "italian_payroll_engine.events",
    "italian_payroll_engine.results",
    "italian_payroll_engine.catalog",
    "italian_payroll_engine.repository.ports",
)
#: Classes of the package root a caller builds; the rest are results and errors.
_ROOT_INPUTS = (
    "CompetenceYearPlan",
    "EmployerProfile",
    "Employment",
    "Headcount",
    "PayrollRun",
    "PeriodFacts",
    "PeriodInput",
    "TaxYearPlan",
)
_STATE = (
    "Part of PeriodState: the engine returns it in a closing state or from "
    "import_opening_balances(); a caller does not build it."
)
#: Types left internal, by name, each with why.
_EXCEPTIONS: dict[str, str] = dict.fromkeys(
    (
        "EarningsYtd",
        "EmploymentAccrualState",
        "EmploymentObligations",
        "ExtraMonthWindow",
        "FringeYtd",
        "LeaveAccount",
        "RegimeCapAccount",
        "SommaEsenteAccount",
        "TaxCashState",
        "TaxYtd",
        "TerminationState",
        "TrattamentoAccount",
        "UlterioreDetrazioneAccount",
        "WithheldToDate",
        "WithholdingShortfall",
    ),
    _STATE,
)


def _module_names(module_name: str) -> dict[str, object]:
    """Return what the annotations of a module can name.

    Imports under ``TYPE_CHECKING`` are made too.

    Returns:
        The names of the module and of everything it imports.
    """
    module = importlib.import_module(module_name)
    names: dict[str, object] = {}
    for node in ast.walk(ast.parse(inspect.getsource(module))):
        if isinstance(node, ast.ImportFrom) and node.module and not node.level:
            if node.module == "_typeshed":  # exists for type checkers only
                continue
            source = importlib.import_module(node.module)
            for alias in node.names:
                names[alias.asname or alias.name] = (
                    getattr(source, alias.name)
                    if hasattr(source, alias.name)
                    else importlib.import_module(f"{node.module}.{alias.name}")
                )
    return names | vars(module)


def _annotations(cls: type) -> list[object]:
    """Return the type of every constructor field of a class.

    Returns:
        The resolved annotations; empty for a class without fields.
    """
    if issubclass(cls, BaseModel):
        return [field.annotation for field in cls.model_fields.values()]
    if not dataclasses.is_dataclass(cls):
        return []
    names: dict[str, object] = {}
    for base in reversed(cls.__mro__[:-1]):
        names |= _module_names(base.__module__)
    hints = typing.get_type_hints(cls, globalns=names, localns=names)
    return [hints[field.name] for field in dataclasses.fields(cls) if field.init]


def _engine_types(annotation: object) -> list[type]:
    """Return the classes of the engine an annotation names.

    Returns:
        The classes, through unions, containers and type aliases.
    """
    if isinstance(annotation, typing.TypeAliasType):
        return _engine_types(annotation.__value__)
    found = [cls for arg in typing.get_args(annotation) for cls in _engine_types(arg)]
    origin = typing.get_origin(annotation) or annotation
    if isinstance(origin, typing.TypeAliasType):
        return found + _engine_types(origin.__value__)
    if isinstance(origin, type) and origin.__module__.startswith(
        "italian_payroll_engine"
    ):
        found.append(origin)
    return found


def _roots() -> list[type]:
    inputs = importlib.import_module("italian_payroll_engine.inputs")
    events = importlib.import_module("italian_payroll_engine.events")
    root = importlib.import_module("italian_payroll_engine")
    named = [
        *(getattr(inputs, name) for name in inputs.__all__),
        *(getattr(events, name) for name in events.__all__),
        *(getattr(root, name) for name in _ROOT_INPUTS),
    ]
    return [cls for item in named for cls in _engine_types(item)]


def _is_built_by_value(cls: type) -> bool:
    return (
        dataclasses.is_dataclass(cls)
        or issubclass(cls, BaseModel)
        or issubclass(cls, enum.Enum)
    )


def test_every_type_of_a_public_input_is_public() -> None:
    """A caller imports what an input field takes from a public module."""
    public = [
        getattr(module, name)
        for module in map(importlib.import_module, _PUBLIC_MODULES)
        for name in module.__all__
    ]
    public_ids = {id(item) for item in public}
    pending = _roots()
    seen: set[type] = set()
    missing: dict[str, str] = {}
    while pending:
        cls = pending.pop()
        if cls in seen:
            continue
        seen.add(cls)
        for annotation in _annotations(cls):
            for used in _engine_types(annotation):
                if id(used) not in public_ids and _is_built_by_value(used):
                    missing[used.__name__] = f"{cls.__name__} takes it"
                pending.append(used)
    assert sorted(missing) == sorted(_EXCEPTIONS), missing
