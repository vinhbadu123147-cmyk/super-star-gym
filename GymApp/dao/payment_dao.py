from sqlalchemy import or_

from GymApp.models import Payment, Member


def get_payments(keyword=None):
    query = Payment.query.join(Member, Payment.member_id == Member.id)

    if keyword:
        keyword = keyword.strip()
        if keyword:
            conditions = [
                Member.name.ilike(f"%{keyword}%"),
                Member.phone.ilike(f"%{keyword}%")
            ]

            if keyword.isdigit():
                conditions.append(Payment.id == int(keyword))

            query = query.filter(or_(*conditions))

    return query.order_by(Payment.payment_date.desc()).all()
