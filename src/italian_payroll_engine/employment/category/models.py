"""Canonical worker category (*categoria legale*, art. 2095 c.c.)."""

from enum import StrEnum

from italian_payroll_engine.errors import InvalidInputError

__all__ = [
    "QUADRO_ROLE",
    "WorkerCategory",
    "parse_worker_category",
    "roles_with_category",
    "stated_category",
]


class WorkerCategory(StrEnum):
    """Legal category of an employee under art. 2095 c.c.

    The single category vocabulary shared by CCNL data (levels, seniority
    rules, employer funds), INPS contribution rules and employment facts.
    Values are the lowercase Italian names used in the bundled JSON.

    Attributes:
        OPERAIO: Manual worker.
        IMPIEGATO: Clerical or technical employee.
        QUADRO: Middle manager (L. 190/1985).
        DIRIGENTE: Executive.
    """

    OPERAIO = "operaio"
    IMPIEGATO = "impiegato"
    QUADRO = "quadro"
    DIRIGENTE = "dirigente"


def parse_worker_category(value: WorkerCategory | str | None) -> WorkerCategory | None:
    """Return ``value`` as a :class:`WorkerCategory`, accepting its string value.

    Args:
        value: A member, its lowercase string value, or ``None``.

    Returns:
        The matching member, or ``None`` when ``value`` is ``None``.

    Raises:
        InvalidInputError: When ``value`` names no known category.
    """
    if value is None:
        return None
    try:
        return WorkerCategory(value)
    except ValueError:
        allowed = ", ".join(repr(c.value) for c in WorkerCategory)
        msg = f"unknown worker category {value!r}; expected one of {allowed}"
        raise InvalidInputError(
            msg, field="Employment.category", feature="worker_category"
        ) from None


#: Role an allowance of the quadri asks for: the category states it.
QUADRO_ROLE = WorkerCategory.QUADRO.value


def roles_with_category(
    roles: frozenset[str] | None, category: WorkerCategory | None
) -> frozenset[str]:
    """Return the roles a worker holds by what the employment states.

    Args:
        roles: The roles stated, ``None`` when they are not.
        category: The category stated on the employment, not the one its
            level fixes: a level reserved to the quadri may also hold a worker
            without the function allowance (Confapi Unionmeccanica, level 9).

    Returns:
        The roles stated, and :data:`QUADRO_ROLE` for a stated quadro.
    """
    held = roles or frozenset()
    return held | {QUADRO_ROLE} if category is WorkerCategory.QUADRO else held


def stated_category(
    value: WorkerCategory | str | None, roles: frozenset[str] | None
) -> WorkerCategory | None:
    """Return the category stated, read with the roles stated next to it.

    Args:
        value: A member, its lowercase string value, or ``None``.
        roles: The roles stated, ``None`` when they are not.

    Returns:
        The category, as :func:`parse_worker_category` reads it.

    Raises:
        InvalidInputError: When ``value`` names no known category, or is not
            the quadro while the roles hold :data:`QUADRO_ROLE`.
    """
    category = parse_worker_category(value)
    if (
        category not in {None, WorkerCategory.QUADRO}
        and roles is not None
        and QUADRO_ROLE in roles
    ):
        msg = (
            f"the role {QUADRO_ROLE!r} contradicts the category "
            f"{category.value!r}: state the category {QUADRO_ROLE!r} for a "
            f"quadro, or leave the role out of Employment.roles"
        )
        raise InvalidInputError(
            msg, field="Employment.roles", feature="worker_category"
        )
    return category
