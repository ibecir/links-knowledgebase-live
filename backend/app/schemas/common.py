"""Types for values that PostgreSQL would otherwise refuse with an error."""

from typing import Annotated

from pydantic import AfterValidator, Field

# Ids are 32-bit integer columns.
DbId = Annotated[int, Field(ge=0, le=2**31 - 1)]


def _no_nul(value: str) -> str:
    if "\x00" in value:
        raise ValueError("Text cannot contain NUL characters")
    return value


# Text columns cannot store NUL characters.
NoNul = AfterValidator(_no_nul)
