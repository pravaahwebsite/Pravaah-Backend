def profile(body, user, db):
    for k, v in body.model_dump().items():
        setattr(user, k, v)
    db.commit()
    return user
