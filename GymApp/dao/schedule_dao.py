from datetime import timedelta

from GymApp.models import WorkoutSchedule


def get_weekly_schedules(week_start):
    week_end = week_start + timedelta(days=7)

    return (
        WorkoutSchedule.query
        .filter(
            WorkoutSchedule.workout_date >= week_start,
            WorkoutSchedule.workout_date < week_end
        )
        .order_by(
            WorkoutSchedule.start_time,
            WorkoutSchedule.workout_date
        )
        .all()
    )
