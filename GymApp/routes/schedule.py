from datetime import date, timedelta

from flask import render_template, request

from GymApp.models import RoleEnum
from GymApp import app, dao
from GymApp.utils import roles_required


@app.route("/admin/schedule")
@roles_required(RoleEnum.ADMIN)
def load_schedule():
    try:
        selected_date = date.fromisoformat(
            request.args.get("week_start", "")
        )
    except ValueError:
        selected_date = date.today()

    week_start = selected_date - timedelta(days=selected_date.weekday())
    week_end = week_start + timedelta(days=6)
    previous_week = week_start - timedelta(days=7)
    next_week = week_start + timedelta(days=7)

    schedules = dao.get_weekly_schedules(week_start)
    grouped_rows = {}

    for schedule in schedules:
        row_key = (schedule.start_time, schedule.end_time)
        row = grouped_rows.setdefault(row_key, {
            "start_time": schedule.start_time,
            "end_time": schedule.end_time,
            "days": [[] for _ in range(7)]
        })
        row["days"][schedule.workout_date.weekday()].append(schedule)

    calendar_rows = sorted(
        grouped_rows.values(),
        key=lambda row: row["start_time"]
    )

    return render_template(
        "admin/schedule.html",
        calendar_rows=calendar_rows,
        week_start=week_start,
        week_end=week_end,
        previous_week=previous_week,
        next_week=next_week
    )
