"""The documents read for a declared residual: the evidence of the search."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["SearchedDocument"]


class SearchedDocument(BaseModel):
    """A document read without finding the source of a declared residual.

    Attributes:
        url: Where the document was downloaded from.
        sha256: Lowercase hex sha256 of the file read.
        title: What the document is, for a human reader.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    url: str = Field(pattern=r"^https?://")
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    title: str = Field(min_length=1)
