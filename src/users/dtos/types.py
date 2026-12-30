from typing import Annotated

from pydantic import Field

Username = Annotated[str, Field(pattern="^[A-Za-z0-9_]{3,32}$")]
