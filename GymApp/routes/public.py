from flask import render_template

from GymApp import app, dao
from GymApp.models import RoleEnum
from GymApp.utils import roles_required


@app.route("/")
def index():
    packages=dao.get_package()
    return render_template("index.html", packages=packages)


@app.route("/trainers")
def load_trainers():
    trainers = dao.get_trainers()
    return render_template("trainers.html", trainers=trainers)


@app.route("/register")
def register():
    return render_template("register.html")
