STAFF_ROLES = ("admin", "superadmin", "superaccount")
RANKS = {"user": 0, "scanner": 0, "admin": 1, "superadmin": 2, "superaccount": 3}


def can_review_sponsors(user):
    return user.role == "superaccount"


def can_manage_accommodation(user):
    return user.role in {"superadmin", "superaccount"}


def assignable_roles(user):
    if user.role == "superadmin":
        return ["user", "admin"]
    if user.role == "superaccount":
        return ["user", "admin", "superadmin"] + (
            ["superaccount"] if user.is_primary else []
        )
    return []
