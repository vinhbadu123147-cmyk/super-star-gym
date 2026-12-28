from flask import render_template, request

from GymApp.models import RoleEnum
from GymApp import app, dao
from GymApp.utils import roles_required


@app.route("/payment")
@roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
def load_payment():
    keyword = request.args.get("q", "").strip()
    payments = dao.get_payments(keyword)
    return render_template(
        "payment.html",
        payments=payments,
        keyword=keyword
    )
