from datetime import date
from sqlalchemy import func

from GymApp import db
from GymApp.models import Member, MemberPackage, Payment


def get_report_data(year):
    member_data = []

    for month in range(1, 13):
        total = Member.query.filter(
            func.year(Member.register_date) == year,
            func.month(Member.register_date) == month
        ).count()

        member_data.append(total)

    revenue_data = []

    for month in range(1, 13):
        total = db.session.query(
            func.coalesce(func.sum(Payment.total_amount), 0)
        ).filter(
            Payment.status == "PAID",
            func.year(Payment.payment_date) == year,
            func.month(Payment.payment_date) == month
        ).scalar()

        revenue_data.append(float(total))

    today = date.today()

    active_members = db.session.query(
        func.count(func.distinct(MemberPackage.member_id))
    ).filter(
        MemberPackage.status == "ACTIVE",
        MemberPackage.start_date <= today,
        MemberPackage.end_date >= today
    ).scalar() or 0

    return {
        "member_data": member_data,
        "revenue_data": revenue_data,
        "active_members": active_members
    }