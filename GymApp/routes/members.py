from flask import render_template, request

from GymApp import app, dao
from GymApp.models import RoleEnum
from GymApp.utils import roles_required


@app.route("/members", methods=["GET"])
@roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
def load_members():
    members = dao.get_members()
    return render_template("members.html", members=members)

# @app.route("add/members", methods=["POST"])
# @roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
# def add_members():
#     name = request.form.get("name")
#     gender = request.form.get("gender")
#     birth_date = request.form.get("birth_date")
#     phone = request.form.get("phone")
#     email = request.form.get("email")
#     register_date = request.form.get("register_date")