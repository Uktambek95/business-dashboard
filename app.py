import io
import os

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(24)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URI", "sqlite:///database.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
csrf = CSRFProtect(app)


# Foydalanuvchi modeli
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# Vazifalar modeli
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    done = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)


# Korxona ma'lumotlari modeli
class BusinessData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    industry = db.Column(db.String(100))
    revenue = db.Column(db.Float, default=0.0)
    employees = db.Column(db.Integer)
    weaknesses = db.Column(db.Text)


def login_required(view):
    """Foydalanuvchi tizimga kirganligini tekshiruvchi dekorator."""
    from functools import wraps

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


@app.route("/")
@login_required
def index():
    return render_template("dashboard.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session["user_id"] = user.id
            return redirect(url_for("index"))
        flash("Login yoki parol xato!", "danger")
        return redirect(url_for("login"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("login"))


@app.route("/tasks", methods=["GET", "POST"])
@login_required
def tasks():
    if request.method == "POST":
        task_title = request.form.get("title", "").strip()
        if not task_title or len(task_title) > 200:
            flash("Vazifa nomi 1-200 belgi orasida bo'lishi kerak!", "warning")
            return redirect(url_for("tasks"))
        new_task = Task(title=task_title, done=False, user_id=session["user_id"])
        db.session.add(new_task)
        db.session.commit()
        return redirect(url_for("tasks"))

    task_list = Task.query.filter_by(user_id=session["user_id"]).all()
    return render_template("tasks.html", tasks=task_list)


@app.route("/tasks/done/<int:task_id>", methods=["POST"])
@login_required
def toggle_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=session["user_id"]).first_or_404()
    task.done = not task.done
    db.session.commit()
    return redirect(url_for("tasks"))


@app.route("/tasks/delete/<int:task_id>", methods=["POST"])
@login_required
def delete_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=session["user_id"]).first_or_404()
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for("tasks"))


@app.route("/analyze")
@login_required
def analyze():
    business = BusinessData.query.first()
    swot = {
        "Strong": ["Yaxshi mahsulotlar", "O'z joyida tanilgan"],
        "Weak": business.weaknesses.split(";") if business and business.weaknesses else [],
        "Opportunities": ["Instagram marketing", "E-commerce sayt ochish"],
        "Threats": ["Raqobatchilar", "Narx pasayishi"],
    }
    return render_template("analyze.html", swot=swot)


@app.route("/roadmap")
@login_required
def roadmap():
    plan = [
        {"week": "1-hafta", "goal": "Mijozlarning ehtiyojlarini o'rganish"},
        {"week": "2-hafta", "goal": "Targeting audiensia aniqlash"},
        {"week": "3-hafta", "goal": "Instagram sahifasi ochish"},
        {"week": "4-hafta", "goal": "Brend logotipi yangilash"},
    ]
    return render_template("roadmap.html", plan=plan)


@app.route("/report/generate")
@login_required
def generate_report():
    import pdfkit

    business = BusinessData.query.first()
    task_list = Task.query.filter_by(user_id=session["user_id"]).all()
    completed = sum(1 for t in task_list if t.done)
    total = len(task_list)
    percentage = (completed / total * 100) if total > 0 else 0

    html = render_template(
        "report.html", business=business, tasks=task_list, percentage=percentage
    )
    try:
        pdf = pdfkit.from_string(html, False)
    except OSError:
        flash(
            "PDF yaratib bo'lmadi. 'wkhtmltopdf' o'rnatilganligini tekshiring.",
            "danger",
        )
        return redirect(url_for("index"))

    return send_file(
        io.BytesIO(pdf),
        download_name="hisobot.pdf",
        as_attachment=True,
        mimetype="application/pdf",
    )


def seed_data():
    """Dastlabki ma'lumotlar bilan to'ldirish."""
    db.create_all()
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin")
        admin.set_password(os.environ.get("ADMIN_PASSWORD", "admin123"))
        db.session.add(admin)
        db.session.commit()

    if not BusinessData.query.first():
        example_data = BusinessData(
            name="TechStore",
            industry="Elektronika savdosi",
            revenue=5000.0,
            employees=8,
            weaknesses=(
                "Targeting aniqlanmagan;Reklama samarasiz;"
                "Mahsulot narxlari raqobatbardosh emas;Ofis muhiti noqulay"
            ),
        )
        db.session.add(example_data)
        db.session.commit()


with app.app_context():
    seed_data()


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "False").lower() == "true"
    app.run(debug=debug)
