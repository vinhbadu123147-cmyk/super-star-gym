import os

from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)

app.secret_key = "sdbajsdajksdbbjhr3r2342343"
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+pymysql://root:root@localhost/gymdb?charset=utf8mb4"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USERNAME"] = os.getenv("GYM_MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.getenv("GYM_MAIL_PASSWORD")
app.config["QR_BANK_BIN"] = "970436"
app.config["QR_ACCOUNT_NO"] = "0123456789"
app.config["QR_ACCOUNT_NAME"] = "GYM SUPER STARS"
db = SQLAlchemy(app)
login = LoginManager(app)


@app.after_request
def prevent_private_page_cache(response):
    private_prefixes = (
        "/admin",
        "/staff",
        "/user",
        "/trainer",
        "/members",
        "/member-dt",
        "/payment",
        "/reports"
    )

    if request.path.startswith(private_prefixes):
        response.headers["Cache-Control"] = (
            "no-store, no-cache, must-revalidate, max-age=0"
        )
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

    return response

