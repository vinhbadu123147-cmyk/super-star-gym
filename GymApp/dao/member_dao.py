from GymApp import db, app

from GymApp.models import Member


def get_member_by_id(member_id):
    return Member.query.get(member_id)


def get_members():
    return Member.query.all()