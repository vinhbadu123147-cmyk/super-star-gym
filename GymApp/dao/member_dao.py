from GymApp import db, app
from calendar import monthrange
from datetime import date, datetime, time
from GymApp.models import Member, Trainer, MemberPackage, WorkoutSchedule


def get_member_by_id(member_id):
    return Member.query.get(member_id)


def get_members():
    return Member.query.all()


def save_schedule_selection(
    member_package_id,
    workout_date,
    start_time,
    end_time
):
    member_package = MemberPackage.query.get(
        member_package_id
    )

    if not member_package:
        return None, "PACKAGE_REQUEST_NOT_FOUND"

    if not member_package.trainer_id:
        return None, "TRAINER_NOT_FOUND"

    if isinstance(start_time, str):
        start_time = time.fromisoformat(start_time)

    if isinstance(end_time, str):
        end_time = time.fromisoformat(end_time)

    schedule = WorkoutSchedule(
        member_id=member_package.member_id,
        trainer_id=member_package.trainer_id,
        exercise_id=None,
        workout_date=workout_date,
        start_time=start_time,
        end_time=end_time,
        sets_count=None,
        reps_count=None,
        status="SCHEDULED",
        note="Chờ huấn luyện viên chọn bài tập"
    )

    db.session.add(schedule)
    db.session.commit()

    return schedule, None


def get_schedule_selection(member_package_id):
    member_package = MemberPackage.query.get(
        member_package_id
    )

    if not member_package:
        return None

    schedule = WorkoutSchedule.query.filter_by(
        member_id=member_package.member_id,
        trainer_id=member_package.trainer_id,
        exercise_id=None,
        status="SCHEDULED"
    ).order_by(
        WorkoutSchedule.id.desc()
    ).first()

    if not schedule:
        return None

    return {
        "workout_date": schedule.workout_date.isoformat(),
        "start_time": schedule.start_time.strftime("%H:%M"),
        "end_time": schedule.end_time.strftime("%H:%M")
    }
from GymApp import db
from GymApp.models import (
    Member,
    Package,
    MemberPackage,
    Payment,
    PaymentDetail
)
from GymApp.utils import send_package_confirmation_email


def add_months(start_date, months):
    month = start_date.month - 1 + months
    year = start_date.year + month // 12
    month = month % 12 + 1

    day = min(
        start_date.day,
        monthrange(year, month)[1]
    )

    return date(year, month, day)


def register_package(
    member_id,
    package_id,
    payment_method,
    trainer_id=None
):
    payment_method = payment_method.upper()

    if payment_method not in ["ONLINE", "OFFLINE"]:
        return None, "INVALID_PAYMENT_METHOD"

    member = Member.query.get(member_id)
    package = Package.query.get(package_id)

    if not member:
        return None, "MEMBER_NOT_FOUND"

    if not package or not package.active:
        return None, "PACKAGE_NOT_FOUND"

    trainer = None

    if trainer_id:
        trainer = Trainer.query.filter_by(
            id=trainer_id,
            active=True
        ).first()

        if not trainer:
            return None, "TRAINER_NOT_FOUND"

    is_offline = payment_method == "OFFLINE"

    start_date = date.today() if is_offline else None

    end_date = (
        add_months(start_date, package.duration_months)
        if is_offline
        else None
    )

    member_package = MemberPackage(
        member_id=member.id,
        package_id=package.id,
        trainer_id=trainer.id if trainer else None,
        start_date=start_date,
        end_date=end_date,
        status="ACTIVE" if is_offline else "PENDING",
        payment_method=payment_method
    )

    db.session.add(member_package)
    db.session.flush()

    payment = Payment(
        member_id=member.id,
        total_amount=package.price,
        status="PAID" if is_offline else "PENDING",
        payment_method=payment_method
    )

    db.session.add(payment)
    db.session.flush()

    payment_detail = PaymentDetail(
        payment_id=payment.id,
        member_package_id=member_package.id,
        amount=package.price
    )

    db.session.add(payment_detail)
    db.session.commit()

    return member_package, None


def confirm_package_registration(
    member_package_id,
    confirmed_by_id
):
    member_package = MemberPackage.query.get(
        member_package_id
    )

    if not member_package:
        return None, "REGISTRATION_NOT_FOUND"

    if member_package.status != "PENDING":
        return None, "REGISTRATION_ALREADY_PROCESSED"

    payment_detail = PaymentDetail.query.filter_by(
        member_package_id=member_package.id
    ).first()

    if not payment_detail:
        return None, "PAYMENT_NOT_FOUND"

    payment = payment_detail.payment
    package = member_package.package
    member = member_package.member

    start_date = date.today()
    end_date = add_months(
        start_date,
        package.duration_months
    )

    member_package.start_date = start_date
    member_package.end_date = end_date
    member_package.status = "ACTIVE"

    payment.status = "PAID"

    db.session.commit()

    send_package_confirmation_email(
        email=member.email,
        name=member.name,
        package_name=package.name,
        start_date=start_date,
        end_date=end_date
    )

    return member_package, None
