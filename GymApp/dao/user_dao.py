from GymApp import db, app
import hashlib

from GymApp.models import User, RoleEnum


def get_user_by_id(user_id):
    return User.query.get(user_id)


def get_user():
    return User.query.get(1)


def get_user_by_username(username):
    return User.query.filter_by(username=username).first()


def add_user(name, username, password, role):
    if role is None or role == RoleEnum.ADMIN:
        return None

    password = hashlib.md5(password.encode("utf-8")).hexdigest()

    u = User(
        name=name,
        username=username,
        password=password,
        role=role
    )

    db.session.add(u)
    db.session.commit()

    return u


def auth_user(username, password):
    password = hashlib.md5(password.encode("utf-8")).hexdigest()

    return User.query.filter(
        User.username == username,
        User.password == password
    ).first()