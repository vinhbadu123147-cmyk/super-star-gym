from GymApp import app

from GymApp.routes import (
    auth,
    admin,
    dashboards,
    public,
    payment,
    schedule,
    staff,
    trainer,
    reports,
    user
)


if __name__ == '__main__':
    app.run(debug=True)
