from flask import render_template, request, redirect, flash
from flask_login import current_user

from GymApp import app, dao
from GymApp.models import RoleEnum
from GymApp.utils import roles_required


@app.route("/trainer/members")
@roles_required(RoleEnum.TRAINER)
def trainer_members():
    trainer = current_user.trainer
    members = []

    if trainer:
        members = dao.get_members_by_trainer_id(trainer.id)

    return render_template(
        "trainer/members.html",
        members=members
    )


@app.route("/trainer/schedules")
@roles_required(RoleEnum.TRAINER)
def trainer_schedules():
    trainer = current_user.trainer
    schedules = []

    if trainer:
        schedules = dao.get_schedules_by_trainer_id(
            trainer.id
        )

    exercises = dao.get_exercises_for_schedule()

    return render_template(
        "trainer/schedules.html",
        schedules=schedules,
        exercises=exercises
    )


@app.route(
    "/trainer/schedules/<int:schedule_id>/update",
    methods=["POST"]
)
@roles_required(RoleEnum.TRAINER)
def update_trainer_schedule(schedule_id):
    trainer = current_user.trainer

    if not trainer:
        flash("Tài khoản chưa có hồ sơ huấn luyện viên!", "danger")
        return redirect("/trainer/schedules")

    exercise_id = request.form.get(
        "exercise_id",
        type=int
    )

    sets_count = request.form.get(
        "sets_count",
        type=int
    )

    reps_count = request.form.get(
        "reps_count",
        type=int
    )

    if not exercise_id or not sets_count or not reps_count:
        flash(
            "Vui lòng chọn bài tập và nhập số hiệp, số lần hợp lệ!",
            "danger"
        )
        return redirect("/trainer/schedules")

    if sets_count < 1 or reps_count < 1:
        flash(
            "Số hiệp và số lần phải lớn hơn 0!",
            "danger"
        )
        return redirect("/trainer/schedules")

    _, error = dao.update_workout_schedule(
        schedule_id=schedule_id,
        trainer_id=trainer.id,
        exercise_id=exercise_id,
        sets_count=sets_count,
        reps_count=reps_count
    )

    if error:
        flash("Không tìm thấy lịch tập hoặc bài tập!", "danger")
    else:
        flash("Đã cập nhật lịch tập!", "success")

    return redirect("/trainer/schedules")


@app.route(
    "/trainer/schedules/<int:schedule_id>/delete",
    methods=["POST"]
)
@roles_required(RoleEnum.TRAINER)
def delete_trainer_schedule(schedule_id):
    trainer = current_user.trainer

    if not trainer:
        flash("Tài khoản chưa có hồ sơ huấn luyện viên!", "danger")
        return redirect("/trainer/schedules")

    _, error = dao.delete_workout_schedule(
        schedule_id=schedule_id,
        trainer_id=trainer.id
    )

    if error:
        flash("Không tìm thấy lịch tập!", "danger")
    else:
        flash("Đã xóa lịch tập!", "success")

    return redirect("/trainer/schedules")
