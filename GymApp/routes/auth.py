from flask import render_template, request, redirect, jsonify
from flask_login import current_user, login_user, logout_user

from GymApp import app, login, dao
from GymApp.models import RoleEnum
from GymApp.utils import roles_required


@app.route("/login", methods=['get', 'post'])
def login_my_user():

    if current_user.is_authenticated:
        return redirect("/")

    err_msg = None
    if request.method.__eq__("POST"):
        username = request.form.get("username")
        password = request.form.get("password")

        user = dao.auth_user(username, password)

        if user is None:
            err_msg = "Tài khoản hoặc mật khẩu không đúng"
        elif not user.active:
            err_msg = "Tài khoản đã bị khóa"
        else:
            login_user(user)

            if user.role == RoleEnum.ADMIN:
                return redirect("/admin")
            elif user.role == RoleEnum.STAFF:
                return redirect("/staff")
            elif user.role == RoleEnum.USER:
                return redirect("/user")
            elif user.role == RoleEnum.TRAINER:
                return redirect("/trainer")

    return render_template("login.html", err_msg=err_msg)


@app.route("/add/user", methods=["POST"])
def add_users():
    name = request.form.get("name")
    username = request.form.get("username")
    password = request.form.get("password")
    role = request.form.get("role")

    if not name or not username or not password or role != "USER" or not role:
        return jsonify({
            "message": "Vui lòng nhập đầy đủ thông tin!"
        })

    user = dao.add_user(name, username, password, role)

    return jsonify({
        "message": "Tạo tài khoảnh thành công!",
        "user_id": user.id
    })


@app.route("/add/staff", methods=["POST"])
@roles_required(RoleEnum.ADMIN)
def add_staff():
    name = request.form.get("name")
    username = request.form.get("username")
    password = request.form.get("password")
    role = request.form.get("role")

    if not name or not username or not password or role != "STAFF" or not role:
        return jsonify({
            "message": "Vui lòng nhập đầy đủ thông tin!"
        })

    user = dao.add_user(name, username, password, role)

    return jsonify({
        "message": "Tạo tài khoảnh thành công!",
        "user_id": user.id
    })


@app.route("/logout")
def logout_my_user():
    logout_user()
    return redirect("/")


@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)