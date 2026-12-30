from .body import Body
from .types import Text


class Group(Body):
    event_id: Text
    team_name: Text
