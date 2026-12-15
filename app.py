import os
import re
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from services_data import (
    SERVICES,
    PRICING_TABLE,
    REVIEWS,
    BOOKINGS_MOCK,
    ADMINS,
    SUBSCRIBERS,
)

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "aquashine-carwash-secret-2026")

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
PHONE_RE = re.compile(r"^\+?380\d{9}$")


def login_required(view_func):
    """Обмежує доступ до закритих сторінок адміністратора."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "admin_user" not in session:
            flash("Будь ласка, увійдіть у систему для доступу до панелі записів.", "error")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped


@app.route("/")
def index():
    return render_template(
        "index.html",
        services=SERVICES,
        pricing_table=PRICING_TABLE,
        reviews=REVIEWS,
    )


@app.route("/subscribe", methods=["POST"])
def subscribe():
    email = request.form.get("email", "").strip().lower()
    if not email:
        flash("Введіть адресу електронної пошти.", "error")
    elif len(email) > 120 or not EMAIL_RE.match(email):
        flash("Некоректний формат email (приклад: name@example.com).", "error")
    else:
        if email not in SUBSCRIBERS:
            SUBSCRIBERS.append(email)
        session["subscribed_email"] = email
        flash(f"Підписку для {email} успішно оформлено!", "success")
    return redirect(url_for("index") + "#footer-subscribe")


@app.route("/unsubscribe", methods=["POST"])
def unsubscribe():
    email = session.pop("subscribed_email", None)
    if email and email in SUBSCRIBERS:
        SUBSCRIBERS.remove(email)
    flash("Підписку на розсилку акцій скасовано.", "success")
    return redirect(url_for("index") + "#footer-subscribe")


@app.route("/booking", methods=["GET", "POST"])
def booking():
    errors = {}
    form_data = {
        "service_id": "1",
        "car_type": "Середнє авто",
        "car_model": "",
        "date": "2026-12-15",
        "time": "10:30",
        "client_name": "",
        "phone": "",
    }

    if request.method == "POST":
        service_id = request.form.get("service_id", "1").strip()
        car_type = request.form.get("car_type", "").strip()
        car_model = request.form.get("car_model", "").strip()
        date_val = request.form.get("date", "").strip()
        time_val = request.form.get("time", "").strip()
        client_name = request.form.get("client_name", "").strip()
        phone_raw = request.form.get("phone", "").strip()
        phone_clean = re.sub(r"[\s\-\(\)]", "", phone_raw)

        form_data = {
            "service_id": service_id,
            "car_type": car_type,
            "car_model": car_model,
            "date": date_val,
            "time": time_val,
            "client_name": client_name,
            "phone": phone_raw,
        }

        if len(car_model) < 2 or len(car_model) > 50:
            errors["car_model"] = "Вкажіть марку та модель авто (від 2 до 50 символів)."
        if not date_val:
            errors["date"] = "Оберіть бажану дату візиту."
        if len(client_name) < 3 or len(client_name) > 60:
            errors["client_name"] = "Введіть ім'я та прізвище (від 3 до 60 символів)."
        if not PHONE_RE.match(phone_clean):
            errors["phone"] = "Введіть номер у форматі +380XXXXXXXXX."

        selected_service = next(
            (s for s in SERVICES if str(s["id"]) == service_id), SERVICES[0]
        )
        extra_map = {"Мале авто": 0, "Середнє авто": 150, "Велике авто": 300}
        total_price = selected_service["price_from"] + extra_map.get(car_type, 0)

        if not errors:
            next_id = max((b["id"] for b in BOOKINGS_MOCK), default=100) + 1
            BOOKINGS_MOCK.insert(
                0,
                {
                    "id": next_id,
                    "client_name": client_name,
                    "phone": phone_clean,
                    "car_model": car_model,
                    "car_type": car_type,
                    "service": selected_service["title"],
                    "date": date_val,
                    "time": time_val,
                    "total_price": total_price,
                    "status": "Новий",
                },
            )
            flash(
                f"Запис #{next_id} успішно створено! Вартість послуги: {total_price} грн.",
                "success",
            )
            return redirect(url_for("booking"))

    return render_template(
        "booking.html",
        services=SERVICES,
        errors=errors,
        form_data=form_data,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if "admin_user" in session:
        return redirect(url_for("admin"))

    errors = {}
    username = ""

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username:
            errors["username"] = "Введіть логін адміністратора."
        elif len(username) < 3:
            errors["username"] = "Логін має містити щонайменше 3 символи."

        if not password:
            errors["password"] = "Введіть код доступу (пароль)."
        elif len(password) < 6:
            errors["password"] = "Пароль має містити щонайменше 6 символів."

        if not errors:
            if ADMINS.get(username) == password:
                session["admin_user"] = username
                flash(f"Вітаємо, {username}! Сесію адміністратора розпочато.", "success")
                return redirect(url_for("admin"))
            errors["form"] = "Невірний логін або пароль адміністратора."

    return render_template("login.html", errors=errors, username=username)


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("admin_user", None)
    flash("Ви вийшли з облікового запису адміністратора.", "success")
    return redirect(url_for("login"))


@app.route("/admin", methods=["GET", "POST"])
@login_required
def admin():
    errors = {}
    form_data = {
        "client_name": "",
        "phone": "",
        "car_model": "",
        "car_type": "Середнє авто",
        "service": "Стандартна мийка",
        "date": "2026-12-16",
        "time": "12:00",
    }

    if request.method == "POST":
        action = request.form.get("action", "create")
        if action == "delete":
            booking_id = int(request.form.get("booking_id", 0))
            BOOKINGS_MOCK[:] = [b for b in BOOKINGS_MOCK if b["id"] != booking_id]
            flash(f"Запис #{booking_id} видалено із журналу.", "success")
            return redirect(url_for("admin"))

        client_name = request.form.get("client_name", "").strip()
        phone_raw = request.form.get("phone", "").strip()
        phone_clean = re.sub(r"[\s\-\(\)]", "", phone_raw)
        car_model = request.form.get("car_model", "").strip()
        car_type = request.form.get("car_type", "Середнє авто").strip()
        service_title = request.form.get("service", "Стандартна мийка").strip()
        date_val = request.form.get("date", "").strip()
        time_val = request.form.get("time", "12:00").strip()

        form_data = {
            "client_name": client_name,
            "phone": phone_raw,
            "car_model": car_model,
            "car_type": car_type,
            "service": service_title,
            "date": date_val,
            "time": time_val,
        }

        if len(client_name) < 3 or len(client_name) > 60:
            errors["client_name"] = "Ім'я клієнта має бути від 3 до 60 символів."
        if not PHONE_RE.match(phone_clean):
            errors["phone"] = "Формат телефону: +380XXXXXXXXX."
        if len(car_model) < 2 or len(car_model) > 50:
            errors["car_model"] = "Модель авто має бути від 2 до 50 символів."

        if not errors:
            next_id = max((b["id"] for b in BOOKINGS_MOCK), default=100) + 1
            BOOKINGS_MOCK.insert(
                0,
                {
                    "id": next_id,
                    "client_name": client_name,
                    "phone": phone_clean,
                    "car_model": car_model,
                    "car_type": car_type,
                    "service": service_title,
                    "date": date_val,
                    "time": time_val,
                    "total_price": 800,
                    "status": f"Додав: {session['admin_user']}",
                },
            )
            flash(f"Новий запис #{next_id} додано адміністратором.", "success")
            return redirect(url_for("admin"))

    return render_template(
        "admin.html",
        admin_user=session["admin_user"],
        bookings=BOOKINGS_MOCK,
        services=SERVICES,
        errors=errors,
        form_data=form_data,
    )


if __name__ == "__main__":
    app.run(debug=True)
