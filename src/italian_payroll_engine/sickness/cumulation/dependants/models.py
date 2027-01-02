"""The reduced sick pay of a worker with several dependants."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["DependantsRate"]


class DependantsRate(BaseModel):
    """A higher reduced rate for more than a number of dependants.

    Autoferrotranvieri, 19 September 2005 art. 1 c. 7: half the pay "se solo o
    con una o due persone a carico" and "due terzi [...] se le persone a
    carico superano le due".

    Attributes:
        more_than: Dependants the worker must exceed (2).
        rate: Rate of the reduced days of such a worker.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    more_than: int = Field(ge=0)
    rate: Decimal = Field(gt=Decimal(0), le=Decimal(1))
