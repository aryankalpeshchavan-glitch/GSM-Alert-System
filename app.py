"""
GSM Assignment Alert System - main entry point.

Run with:  python app.py
Then open http://localhost:5000 in the phone's browser (Termux + Android)
to register and sign in with Microsoft.
"""

import uuid

import msal
from flask import Flask, render_template, request, redirect, session, url_for, flash

import config
import database
import auth
import scheduler

app = Flask(__name__)
app.secret_key = config.FLASK_SECRET_KEY

database.init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()

    if not name or not phone:
        flash("Please enter both name and phone number.")
        return redirect(url_for("index"))

    if not phone.startswith("+91") or len(phone) != 13 or not phone[1:].isdigit():
        flash("Phone number must be in the format +91XXXXXXXXXX.")
        return redirect(url_for("index"))

    # stash pending registration details, then send the user to Microsoft login
    session["pending_name"] = name
    session["pending_phone"] = phone

    state = str(uuid.uuid4())
    session["oauth_state"] = state
    return redirect(auth.get_auth_url(state))


@app.route(config.REDIRECT_PATH)
def callback():
    if request.args.get("state") != session.get("oauth_state"):
        flash("Login session expired, please try again.")
        return redirect(url_for("index"))

    code = request.args.get("code")
    if not code:
        flash("Microsoft login was cancelled or failed.")
        return redirect(url_for("index"))

    cache = msal.SerializableTokenCache()
    result = auth.acquire_token_by_auth_code(code, cache)

    if "access_token" not in result:
        flash(f"Login failed: {result.get('error_description', 'unknown error')}")
        return redirect(url_for("index"))

    ms_account_id = result["id_token_claims"]["oid"]
    name = session.get("pending_name")
    phone = session.get("pending_phone")

    if not name or not phone:
        flash("Registration details were lost, please fill the form again.")
        return redirect(url_for("index"))

    database.upsert_user(
        name=name,
        phone_number=phone,
        ms_account_id=ms_account_id,
        token_cache=cache.serialize(),
    )

    session.pop("pending_name", None)
    session.pop("pending_phone", None)
    session.pop("oauth_state", None)

    return render_template("success.html", name=name, phone=phone)


if __name__ == "__main__":
    scheduler.start_scheduler()
    app.run(host=config.HOST, port=config.PORT, debug=False, use_reloader=False)
