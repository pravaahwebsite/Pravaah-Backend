from sqlalchemy import Column, String

from src.utils.db import Base, key, ref


class Team(Base):
    __tablename__ = "teams"
    id = key()
    event_id = ref("events")
    team_name = Column(String, nullable=False)
    team_code = Column(String, unique=True, nullable=False)
    leader = ref("users")
    payment_id = ref("payments", nullable=True)
