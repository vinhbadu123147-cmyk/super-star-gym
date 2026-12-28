from GymApp import db
from GymApp.models import (
    Member,
    MemberPackage,
    WorkoutSchedule,
    Exercise
)


def get_members_by_trainer_id(trainer_id):
    return (
        Member.query
        .join(
            MemberPackage,
            MemberPackage.member_id == Member.id
        )
        .filter(
            MemberPackage.trainer_id == trainer_id,
            MemberPackage.status.in_(["ACTIVE", "PENDING"])
        )
        .distinct()
        .order_by(Member.id)
        .all()
    )


def get_schedules_by_trainer_id(trainer_id):
    return (
        WorkoutSchedule.query
        .filter_by(trainer_id=trainer_id)
        .order_by(
            WorkoutSchedule.workout_date,
            WorkoutSchedule.start_time
        )
        .all()
    )


def get_exercises_for_schedule():
    return Exercise.query.order_by(Exercise.name).all()


def update_workout_schedule(
    schedule_id,
    trainer_id,
    exercise_id,
    sets_count,
    reps_count
):
    schedule = WorkoutSchedule.query.filter_by(
        id=schedule_id,
        trainer_id=trainer_id
    ).first()

    if not schedule:
        return None, "SCHEDULE_NOT_FOUND"

    exercise = Exercise.query.get(exercise_id)

    if not exercise:
        return None, "EXERCISE_NOT_FOUND"

    schedule.exercise_id = exercise.id
    schedule.sets_count = sets_count
    schedule.reps_count = reps_count
    schedule.note = "Trainer đã cập nhật bài tập"

    db.session.commit()

    return schedule, None


def delete_workout_schedule(schedule_id, trainer_id):
    schedule = WorkoutSchedule.query.filter_by(
        id=schedule_id,
        trainer_id=trainer_id
    ).first()

    if not schedule:
        return None, "SCHEDULE_NOT_FOUND"

    db.session.delete(schedule)
    db.session.commit()

    return schedule, None
