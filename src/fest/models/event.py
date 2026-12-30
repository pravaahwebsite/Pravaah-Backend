from sqlalchemy import Boolean, Column, String, UniqueConstraint

from src.utils.db import Base, key, ref


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (UniqueConstraint("user_id", "name"),)
    id = key()
    user_id = ref("users")
    name = Column(String, nullable=False)
    is_selected = Column(Boolean, nullable=False)
