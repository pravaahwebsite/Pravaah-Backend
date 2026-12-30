from sqlalchemy import Column, Integer, String, UniqueConstraint

from src.utils.db import Base, key, ref, timestamp


class Log(Base):
    __tablename__ = "logs"
    id = key()
    pass_id = ref("passes")
    user_id = ref("users")
    scanned_by = ref("users")
    type = Column(String, nullable=False)
    day = Column(Integer, nullable=False)
    event = Column(String)
    timestamp = timestamp()
    __table_args__ = (UniqueConstraint("pass_id", "event"),)
