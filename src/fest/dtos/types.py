from typing import Annotated, Literal

from pydantic import Field

Text = Annotated[str, Field(min_length=1, max_length=120)]
Day = Literal[1, 2, 3]
PassDay = Literal[0, 1, 2, 3]
