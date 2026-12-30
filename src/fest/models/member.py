from src.utils.db import Base, ref


class Member(Base):
    __tablename__ = "team_members"
    team_id = ref("teams", primary_key=True)
    user_id = ref("users", primary_key=True)
