"""Fail when two test functions are copies of each other.

The rule of ``tests/README.md``: a behaviour of a module is asserted once.
Two tests are copies when they have the same signature, which is:

- the body without its docstring, the decorators and the arguments;
- the definitions of every module-level name they use, followed through
  helpers, constants, fixtures and ``from tests... import``; a name of another
  package counts by its full import path;
- for a method, the bases and decorators of its class, the class members it
  uses and the setup of the class.

So the same text over a different constant or another builder is not a copy.
The check reads the source only and does not import any test.

Usage::

    python scripts/quality/test_tree/duplicate/check.py

The script uses the standard library only.
"""

from __future__ import annotations

import ast
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Final, NamedTuple

__all__ = [
    "ROOT",
    "copies",
    "main",
]

ROOT: Final = Path(__file__).resolve().parents[4]
_TESTS: Final = "tests"
#: Marks that label a test and do not change what it does.
_LABEL_MARKS: Final = frozenset({"census", "legal_scenario"})
_SETUP_PREFIXES: Final = ("setup", "teardown")

_Function = ast.FunctionDef | ast.AsyncFunctionDef


class _Imported(NamedTuple):
    """A name bound by ``from <module> import <name>`` of the test package."""

    module: str
    name: str


#: What a name is bound to: a statement, a test import or an outside path.
_Binding = ast.stmt | _Imported | str


@dataclass(frozen=True)
class _Module:
    """The names one test module binds.

    Attributes:
        name: Dotted module name, ``tests.unit.x.test_y``.
        names: The bindings of each module-level name.
        tree: The parsed source.
        always: Names that apply to every test of the module without being
            named: autouse fixtures and the marks that are not labels.
    """

    name: str
    names: dict[str, list[_Binding]]
    tree: ast.Module
    always: tuple[str, ...]


class _Reference(NamedTuple):
    """One name to resolve: in a module, or as a member of a class of it."""

    module: str
    name: str
    owner: ast.ClassDef | None = None


@dataclass
class _Scan:
    """What one piece of code refers to.

    Attributes:
        names: Names read, arguments and ``usefixtures`` fixtures.
        members: Attributes read on ``self``, ``cls`` or the class itself.
        imports: Bindings of the imports written inside the code.
    """

    names: set[str] = field(default_factory=set)
    members: set[str] = field(default_factory=set)
    imports: dict[str, list[_Binding]] = field(default_factory=dict)


def _called(node: ast.expr) -> str:
    """Return the last name of a decorator or mark, called or not.

    Returns:
        ``"fixture"`` for ``@pytest.fixture(autouse=True)``; else ``""``.
    """
    target = node.func if isinstance(node, ast.Call) else node
    if isinstance(target, ast.Attribute):
        return target.attr
    return target.id if isinstance(target, ast.Name) else ""


def _is_autouse(node: ast.stmt) -> bool:
    """Whether a statement defines an autouse fixture.

    Returns:
        True for a function decorated with ``fixture(autouse=True)``.
    """
    return isinstance(node, _Function) and any(
        isinstance(decorator, ast.Call)
        and _called(decorator) == "fixture"
        and any(keyword.arg == "autouse" for keyword in decorator.keywords)
        for decorator in node.decorator_list
    )


def _changes_behaviour(mark: ast.expr) -> bool:
    """Whether a ``pytestmark`` entry does more than label the tests.

    Returns:
        False for the label marks of the repository.
    """
    return _called(mark) not in _LABEL_MARKS


def _marks(value: ast.expr) -> str:
    """Return the dump of the ``pytestmark`` entries that change behaviour.

    Returns:
        The dumps, empty when every entry is a label.
    """
    entries = value.elts if isinstance(value, ast.List | ast.Tuple) else [value]
    return "".join(ast.dump(e) for e in entries if _changes_behaviour(e))


def _absolute(module: str, node: ast.ImportFrom) -> str:
    """Resolve the module of a ``from`` import, relative ones included.

    Returns:
        The dotted name of the imported module.
    """
    if not node.level:
        return node.module or ""
    parts = module.split(".")[: -node.level]
    return ".".join([*parts, node.module] if node.module else parts)


def _import_bindings(
    module: str, node: ast.Import | ast.ImportFrom
) -> dict[str, _Binding]:
    """Return the names one import statement binds.

    Returns:
        Each local name with a test import or an outside dotted path.
    """
    if isinstance(node, ast.Import):
        return {a.asname or a.name.split(".")[0]: a.name for a in node.names}
    source = _absolute(module, node)
    local = source.split(".")[0] == _TESTS
    return {
        a.asname or a.name: _Imported(source, a.name) if local else f"{source}.{a.name}"
        for a in node.names
    }


def _targets(node: ast.stmt) -> list[str]:
    """Return the names an assignment or a definition binds.

    Returns:
        The bound names, empty for any other statement.
    """
    if isinstance(node, _Function | ast.ClassDef):
        return [node.name]
    if isinstance(node, ast.Assign):
        targets = node.targets
    elif isinstance(node, ast.AnnAssign | ast.AugAssign):
        targets = [node.target]
    else:
        return []
    return [
        n.id
        for target in targets
        for n in ast.walk(target)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
    ]


def _statements(body: list[ast.stmt]) -> list[ast.stmt]:
    """Flatten the module-level ``if``, ``try`` and ``with`` blocks.

    Returns:
        The statements that run at module level, in source order.
    """
    found: list[ast.stmt] = []
    for node in body:
        if isinstance(node, ast.If | ast.Try | ast.With):
            inner = [c for c in ast.iter_child_nodes(node) if isinstance(c, ast.stmt)]
            found += _statements(inner)
        else:
            found.append(node)
    return found


def _module(name: str, source: str) -> _Module:
    """Parse one test module and index its names.

    Returns:
        The index of the module.
    """
    tree = ast.parse(source)
    names: defaultdict[str, list[_Binding]] = defaultdict(list)
    always: list[str] = []
    for node in _statements(tree.body):
        if isinstance(node, ast.Import | ast.ImportFrom):
            for local, binding in _import_bindings(name, node).items():
                names[local].append(binding)
            continue
        for target in _targets(node):
            names[target].append(node)
            if _is_autouse(node) or target == "pytestmark":
                always.append(target)
    return _Module(name, dict(names), tree, tuple(always))


def _fixture_names(node: ast.AST) -> list[str]:
    """Return the fixtures a node names without reading them.

    Returns:
        The argument names of a function, or the ``usefixtures`` strings.
    """
    if isinstance(node, ast.arguments):
        args = [*node.posonlyargs, *node.args, *node.kwonlyargs]
        return [a.arg for a in args]
    if isinstance(node, ast.Call) and _called(node) == "usefixtures":
        return [str(a.value) for a in node.args if isinstance(a, ast.Constant)]
    return []


def _scan(module: str, node: ast.AST, owner: ast.ClassDef | None) -> _Scan:
    """Collect what a piece of code refers to.

    Returns:
        The names, class members and local imports of the code.
    """
    found = _Scan()
    receivers = {"self", "cls", owner.name} if owner else set()
    for child in ast.walk(node):
        if isinstance(child, ast.Name):
            found.names.add(child.id)
        elif isinstance(child, ast.Attribute):
            if isinstance(child.value, ast.Name) and child.value.id in receivers:
                found.members.add(child.attr)
        elif isinstance(child, ast.Import | ast.ImportFrom):
            for local, binding in _import_bindings(module, child).items():
                found.imports.setdefault(local, []).append(binding)
        else:
            found.names.update(_fixture_names(child))
    return found


def _without_docstring(node: _Function) -> str:
    """Dump the decorators, arguments and body of a function.

    Returns:
        The dump, without the name and the docstring.
    """
    body = node.body
    first = body[0]
    if (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    ):
        body = body[1:]
    parts: list[ast.AST] = [*node.decorator_list, node.args, *body]
    return type(node).__name__ + "".join(ast.dump(part) for part in parts)


def _members(owner: ast.ClassDef) -> dict[str, list[ast.stmt]]:
    """Index the members of a class that are not tests.

    Returns:
        The statements binding each member name.
    """
    found: defaultdict[str, list[ast.stmt]] = defaultdict(list)
    for node in owner.body:
        for name in _targets(node):
            if not name.startswith("test"):
                found[name].append(node)
    return dict(found)


class _Suite:
    """The test modules of one repository, read on demand."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.load = cache(self._load)
        self.dump = cache(ast.dump)

    def _load(self, name: str) -> _Module | None:
        """Read a module of the test package.

        Returns:
            The module, or None when no file holds it.
        """
        base = self.root.joinpath(*name.split("."))
        for path in (base.with_suffix(".py"), base / "__init__.py"):
            if path.is_file():
                return _module(name, path.read_text(encoding="utf-8"))
        return None

    def _conftest_of(self, module: str, name: str) -> str | None:
        """Find the nearest ``conftest.py`` that binds a name.

        Returns:
            The dotted name of that conftest, or None.
        """
        parts = module.split(".")[:-1]
        while parts:
            candidate = ".".join([*parts, "conftest"])
            loaded = self.load(candidate)
            if candidate != module and loaded and name in loaded.names:
                return candidate
            parts = parts[:-1]
        return None

    def _bindings(
        self, ref: _Reference, local: dict[str, list[_Binding]]
    ) -> tuple[str, list[_Binding]]:
        """Return where a reference is bound and to what.

        Returns:
            The module holding the bindings, and the bindings.
        """
        if ref.owner:
            return ref.module, [*_members(ref.owner).get(ref.name, [])]
        module = self.load(ref.module)
        if ref.name in local:
            return ref.module, local[ref.name]
        if module and ref.name in module.names:
            return ref.module, module.names[ref.name]
        conftest = self._conftest_of(ref.module, ref.name)
        if conftest is None:
            return ref.module, []
        return conftest, self._bindings(_Reference(conftest, ref.name), {})[1]

    @staticmethod
    def _references(
        module: str, node: ast.AST, owner: ast.ClassDef | None
    ) -> tuple[list[_Reference], dict[str, list[_Binding]]]:
        """List what a piece of code refers to, as references to resolve.

        Returns:
            The references and the bindings of the imports inside the code.
        """
        scan = _scan(module, node, owner)
        names = scan.names | set(scan.imports)
        found = [_Reference(module, name) for name in names]
        if owner:
            own = _members(owner)
            used = (scan.members | scan.names) & own.keys()
            found += [_Reference(module, name, owner) for name in used]
        return found, scan.imports

    def _implicit(
        self, module: _Module, owner: ast.ClassDef | None
    ) -> list[_Reference]:
        """List what applies to a test without being named by it.

        Returns:
            Autouse fixtures, marks and the setup of the class.
        """
        found = [_Reference(module.name, name) for name in module.always]
        found += [
            _Reference(conftest, name)
            for conftest, loaded in self._conftests(module.name)
            for name in loaded.always
        ]
        if owner:
            found += [
                _Reference(module.name, name, owner)
                for name, nodes in _members(owner).items()
                if name.startswith(_SETUP_PREFIXES) or any(map(_is_autouse, nodes))
            ]
        return found

    def _conftests(self, module: str) -> list[tuple[str, _Module]]:
        """Return the ``conftest.py`` files above a module.

        Returns:
            Dotted name and index of each, nearest first.
        """
        parts = module.split(".")[:-1]
        names = [".".join([*parts[:i], "conftest"]) for i in range(len(parts), 0, -1)]
        return [(n, loaded) for n in names if (loaded := self.load(n))]

    def _definitions(
        self, start: list[_Reference], local: dict[str, list[_Binding]]
    ) -> frozenset[tuple[str, str]]:
        """Follow references until every definition they reach is collected.

        Returns:
            Each name with the dump or outside path it stands for.
        """
        pending, seen = list(start), set(start)
        found: set[tuple[str, str]] = set()
        while pending:
            ref = pending.pop()
            # The imports written inside a test bind the names of the test only.
            where, bindings = self._bindings(ref, local if ref in start else {})
            for binding in bindings:
                text, more = self._expand(ref, where, binding)
                if text:
                    found.add((ref.name, text))
                pending += [r for r in more if r not in seen]
                seen.update(more)
        return frozenset(found)

    def _expand(
        self, ref: _Reference, where: str, binding: _Binding
    ) -> tuple[str, list[_Reference]]:
        """Turn one binding into its text and the references it makes.

        Returns:
            The text for the signature, empty when the binding only leads on.
        """
        if isinstance(binding, str):
            return binding, []
        if isinstance(binding, _Imported):
            target = self.load(binding.module)
            if target and binding.name in target.names:
                return "", [_Reference(binding.module, binding.name)]
            return f"{binding.module}.{binding.name}", []
        if ref.name == "pytestmark" and isinstance(binding, ast.Assign):
            return _marks(binding.value), self._references(where, binding, None)[0]
        return self.dump(binding), self._references(where, binding, ref.owner)[0]

    def signature(
        self, module: _Module, test: _Function, owner: ast.ClassDef | None
    ) -> tuple[str, str, frozenset[tuple[str, str]]]:
        """Return what makes a test what it is.

        Returns:
            Its own code, the shape of its class and the definitions it uses.
        """
        references, local = self._references(module.name, test, owner)
        shape = ""
        if owner:
            parts = [*owner.bases, *owner.keywords, *owner.decorator_list]
            shape = "".join(ast.dump(part) for part in parts)
            for part in parts:
                references += self._references(module.name, part, None)[0]
        references += self._implicit(module, owner)
        definitions = self._definitions(references, local)
        return _without_docstring(test), shape, definitions


def _tests(
    body: list[ast.stmt], owner: ast.ClassDef | None = None
) -> list[tuple[str, _Function, ast.ClassDef | None]]:
    """List the test functions and methods of a module.

    Returns:
        The qualified name, node and class of each test.
    """
    found: list[tuple[str, _Function, ast.ClassDef | None]] = []
    for node in body:
        if isinstance(node, ast.ClassDef):
            prefix = f"{node.name}::"
            found += [(prefix + n, t, c) for n, t, c in _tests(node.body, node)]
        elif isinstance(node, _Function) and node.name.startswith("test"):
            found.append((node.name, node, owner))
    return found


def copies(root: Path = ROOT) -> list[list[str]]:
    """Return the groups of tests under ``root`` that are copies.

    Returns:
        One sorted list of ``<path>::<test>`` per group, the groups sorted.
    """
    suite = _Suite(root)
    groups: defaultdict[object, list[str]] = defaultdict(list)
    for path in sorted((root / _TESTS).rglob("test_*.py")):
        relative = path.relative_to(root)
        module = suite.load(".".join(relative.with_suffix("").parts))
        assert module is not None  # the file was just listed
        for name, test, owner in _tests(module.tree.body):
            key = suite.signature(module, test, owner)
            groups[key].append(f"{relative.as_posix()}::{name}")
    return sorted(sorted(group) for group in groups.values() if len(group) > 1)


def main(root: Path = ROOT) -> int:
    """Print the groups of copied tests.

    Returns:
        1 when any is found, else 0.
    """
    found = copies(root)
    for group in found:
        print("copies of one test, keep one of:")
        for test in group:
            print(f"  {test}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
