from sqlalchemy import BigInteger, Column, String

from src.utils.db import Base


class RevokedToken(Base):
    __tablename__ = "revoked_auth_tokens"

    digest = Column(String(64), primary_key=True)
    expires_at = Column(BigInteger, nullable=False, index=True)
