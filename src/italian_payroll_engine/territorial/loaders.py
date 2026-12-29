"""Load the provincial tables of a family from the bundle."""

from __future__ import annotations

import functools
import json
from typing import TYPE_CHECKING

from pydantic import ValidationError

from italian_payroll_engine.bundle.loaders import read_resource, resources
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.territorial.models import TerritorialTable

if TYPE_CHECKING:
    from collections.abc import Iterable

__all__ = ["DATASET", "load_territorial_tables", "parse_tables"]

#: Dataset of the manifest that holds the tables, one folder per family.
DATASET = "territorial"


def parse_tables(
    family: str, documents: Iterable[tuple[str, object]]
) -> tuple[TerritorialTable, ...]:
    """Validate the tables of ``family`` read from ``documents``.

    Args:
        family: Family of the folder the documents were read from.
        documents: Path and parsed JSON of each file of the folder.

    Returns:
        The tables, in the order of the documents.

    Raises:
        DataIntegrityError: When a document is not a table, belongs to
            another family, or covers a province another table covers.
    """
    tables: list[TerritorialTable] = []
    covered: dict[str, str] = {}
    for path, document in documents:
        try:
            table = TerritorialTable.model_validate(document)
        except ValidationError as exc:
            msg = f"{path}: not a valid territorial table: {exc}"
            raise DataIntegrityError(msg) from exc
        if table.family != family:
            msg = f"{path}: family {table.family!r} in the folder of {family!r}"
            raise DataIntegrityError(msg)
        for province in sorted(table.provinces):
            if province in covered:
                msg = (
                    f"{path}: {province} of family {family!r} is already "
                    f"covered by {covered[province]}"
                )
                raise DataIntegrityError(msg)
            covered[province] = path
        tables.append(table)
    return tuple(tables)


@functools.cache
def load_territorial_tables(family: str) -> tuple[TerritorialTable, ...]:
    """Return the bundled tables of ``family``.

    Returns:
        The tables of ``knowledge/territorial/<family>/``, in path order;
        empty when the bundle holds none.  A file that does not match the
        manifest or is not a valid table (:func:`parse_tables`) raises
        :class:`~italian_payroll_engine.errors.DataIntegrityError`.
    """
    prefix = f"{DATASET}/{family}/"
    paths = tuple(r.path for r in resources(DATASET) if r.path.startswith(prefix))
    return parse_tables(
        family, ((path, json.loads(read_resource(path))) for path in paths)
    )
