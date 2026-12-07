"""Smart Mass: a small Flask app that calculates BMI and keeps a history."""

import uuid

from flask import Flask, redirect, render_template, request, url_for

import bmi
import db

# CSS and JS live in public/. Vercel serves that folder directly;
# locally Flask serves it, so /style.css works in both places.
app = Flask(__name__, static_folder="public", static_url_path="")
db.init_db()

COOKIE_NAME = "sm_uid"
ONE_YEAR = 60 * 60 * 24 * 365


def get_user_id():
    """Each browser gets a random ID in a cookie, so it only sees its own history."""
    return request.cookies.get(COOKIE_NAME) or str(uuid.uuid4())


def render_page(user_id, **context):
    """Render the page and make sure the browser keeps its ID cookie."""
    context.setdefault("form", {"units": "metric"})
    html = render_template("index.html", history=db.get_history(user_id), **context)
    response = app.make_response(html)
    response.set_cookie(COOKIE_NAME, user_id, max_age=ONE_YEAR, httponly=True, samesite="Lax")
    return response


@app.get("/")
def index():
    return render_page(get_user_id())


@app.post("/calculate")
def calculate():
    user_id = get_user_id()
    data, errors = bmi.validate(request.form)
    if errors:
        return render_page(user_id, errors=errors, form=request.form), 400

    result = bmi.analyse(data["age"], data["height_cm"], data["weight_kg"], data["units"])
    db.save_record(user_id, data["age"], data["height_cm"], data["weight_kg"],
                   result["bmi"], result["category"])
    return render_page(user_id, result=result, form=request.form)


@app.post("/history/clear")
def clear_history():
    db.clear_history(get_user_id())
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
