from .profile import Profile


class Public(Profile):
    id: str
    username: str
    email: str
    role: str
    is_primary: bool
    phone: str | None = None
    college: str | None = None
    gender: str | None = None
