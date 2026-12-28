from datetime import date, time
from urllib.parse import quote

from flask import render_template, request, flash, redirect, current_app
from flask_login import current_user

from GymApp import app, dao
from GymApp.models import RoleEnum, WorkoutSchedule, MemberPackage
from GymApp.utils import roles_required


@app.route("/user/member-dt", methods=["GET"])
@roles_required(RoleEnum.USER)
def load_memberdt():
    member = current_user.member
    return render_template("user/member-details.html", member=member)


@app.route("/user/packages", methods=["GET"])
@roles_required(RoleEnum.USER)
def user_packages():
    member = current_user.member

    if not member:
        flash("Tài khoản chưa có thông tin hội viên!", "danger")
        return redirect("/user")

    member_packages = sorted(
        member.member_packages,
        key=lambda item: item.id,
        reverse=True
    )

    current_package = next(
        (
            item for item in member_packages
            if item.status == "ACTIVE"
        ),
        member_packages[0] if member_packages else None
    )

    return render_template(
        "user/packages.html",
        member=member,
        member_packages=member_packages,
        current_package=current_package
    )


@app.route(
    "/user/schedule/<int:member_package_id>",
    methods=["GET", "POST"]
)
@roles_required(RoleEnum.USER)
def user_schedule(member_package_id):
    time_slots = [
        ("08:00", "09:00"),
        ("09:00", "10:00"),
        ("14:00", "15:00"),
        ("15:00", "16:00"),
        ("19:00", "20:00")
    ]

    member = current_user.member

    if not member:
        flash("Tài khoản chưa có thông tin hội viên!", "danger")
        return redirect("/user")

    current_package = MemberPackage.query.filter_by(
        id=member_package_id,
        member_id=member.id
    ).first()

    if not current_package:
        flash("Không tìm thấy gói tập!", "danger")
        return redirect("/user/packages")

    trainer = current_package.trainer
    schedule_query = WorkoutSchedule.query.filter_by(member_id=member.id)

    if trainer:
        schedule_query = schedule_query.filter_by(trainer_id=trainer.id)

    member_schedules = schedule_query.order_by(
        WorkoutSchedule.workout_date,
        WorkoutSchedule.start_time
    ).all()

    selected_date = None
    selected_start_time = None
    selected_end_time = None
    occupied_schedules = []
    date_available = None

    saved_schedule = dao.get_schedule_selection(current_package.id)

    if saved_schedule:
        try:
            selected_date = date.fromisoformat(saved_schedule["workout_date"])
            selected_start_time = saved_schedule["start_time"]
            selected_end_time = saved_schedule["end_time"]
        except (KeyError, ValueError):
            saved_schedule = None

    if request.method == "POST":
        selected_date_text = request.form.get("workout_date", "")
        selected_time_slot = request.form.get("time_slot", "")

        try:
            selected_date = date.fromisoformat(selected_date_text)
            if selected_date < date.today():
                raise ValueError
        except ValueError:
            flash("Ngày tập không hợp lệ hoặc đã qua!", "danger")
            selected_date = None

        if selected_date and "|" in selected_time_slot:
            selected_start_time, selected_end_time = selected_time_slot.split(
                "|", 1
            )
        else:
            selected_start_time = None
            selected_end_time = None

        valid_slot = (
            selected_start_time,
            selected_end_time
        ) in time_slots

        if selected_date and not valid_slot:
            flash("Vui lòng chọn khung giờ tập!", "danger")

        if trainer and selected_date and valid_slot:
            start_time = time.fromisoformat(selected_start_time)
            end_time = time.fromisoformat(selected_end_time)

            occupied_schedules = WorkoutSchedule.query.filter_by(
                trainer_id=trainer.id,
                workout_date=selected_date,
                start_time=start_time,
                end_time=end_time,
                status="SCHEDULED"
            ).order_by(WorkoutSchedule.start_time).all()

            date_available = len(occupied_schedules) == 0

            if date_available:
                _, error = dao.save_schedule_selection(
                    member_package_id=current_package.id,
                    workout_date=selected_date,
                    start_time=selected_start_time,
                    end_time=selected_end_time
                )

                if error:
                    flash("Không thể lưu lịch tập!", "danger")
                else:
                    flash("Đã lưu ngày và giờ tập vào hệ thống!", "success")
                    return redirect(
                        f"/user/schedule/{current_package.id}"
                    )

    booked_slots = set()

    if trainer and selected_date:
        schedules = WorkoutSchedule.query.filter_by(
            trainer_id=trainer.id,
            workout_date=selected_date,
            status="SCHEDULED"
        ).all()

        booked_slots = {
            (
                item.start_time.strftime("%H:%M"),
                item.end_time.strftime("%H:%M")
            )
            for item in schedules
        }

    slot_rows = [
        {
            "start": start,
            "end": end,
            "available": (start, end) not in booked_slots
        }
        for start, end in time_slots
    ]

    return render_template(
        "user/schedule.html",
        member=member,
        trainer=trainer,
        current_package=current_package,
        selected_date=selected_date,
        selected_start_time=selected_start_time,
        selected_end_time=selected_end_time,
        occupied_schedules=occupied_schedules,
        date_available=date_available,
        current_date=date.today(),
        slot_rows=slot_rows,
        member_schedules=member_schedules
    )


@app.route(
    "/user/register_package",
    methods=["GET", "POST"]
)
@roles_required(RoleEnum.USER)
def user_register_package():
    packages = dao.get_package()
    trainers = dao.get_trainers()

    if request.method == "GET":
        return render_template(
            "user/register_package.html",
            packages=packages,
            trainers=trainers
        )

    package_id = request.form.get("package_id", type=int)
    trainer_id = request.form.get("trainer_id", type=int)

    if not package_id:
        flash("Vui lòng chọn gói tập!", "danger")
        return render_template(
            "user/register_package.html",
            packages=packages,
            trainers=trainers
        )

    if not current_user.member:
        flash("Tài khoản chưa có thông tin hội viên!", "danger")
        return redirect("/user")

    member_package, error = dao.register_package(
        member_id=current_user.member.id,
        package_id=package_id,
        trainer_id=trainer_id,
        payment_method="ONLINE"
    )

    if error:
        flash("Không thể tạo yêu cầu đăng ký!", "danger")
        return render_template(
            "user/register_package.html",
            packages=packages,
            trainers=trainers
        )

    package = member_package.package
    payment_code = f"GYM{member_package.id}"

    bank_bin = current_app.config["QR_BANK_BIN"]
    account_no = current_app.config["QR_ACCOUNT_NO"]
    account_name = current_app.config["QR_ACCOUNT_NAME"]
    qr_url = (
        f"https://img.vietqr.io/image/"
        f"{bank_bin}-{account_no}-compact2.png"
        f"?amount={int(package.price)}"
        f"&addInfo={quote(payment_code)}"
        f"&accountName={quote(account_name)}"
    )

    return render_template(
        "user/register_package.html",
        packages=packages,
        trainers=trainers,
        qr_url=qr_url,
        payment_code=payment_code,
        package=package,
        member_package=member_package
    )
