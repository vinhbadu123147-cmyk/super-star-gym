from datetime import date
from flask import render_template, request
from GymApp.models import RoleEnum
from GymApp import app
from GymApp.dao.reports_dao import get_report_data
from GymApp.utils import roles_required


@app.route("/reports")
@roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
def reports():
    year = request.args.get(
        "year",
        date.today().year,
        type=int
    )

    data = get_report_data(year)

    return render_template(
        "reports.html",
        year=year,
        member_data=data["member_data"],
        revenue_data=data["revenue_data"],
        active_members=data["active_members"]
    )