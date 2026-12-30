from .body import Body
from .types import Text


class Selection(Body):
    name: Text
    is_selected: bool = True
