from flask import Flask, render_template, request, redirect, url_for, session, send_file
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pdfkit

app = Flask(__name__)
app.secret_key = "secret_key_123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)

# Foydalanuvchi modeli
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True)
    password = db.Column(db.String(120))

# Vazifalar modeli
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    done = db.Column(db.Boolean, default=False)

# Korxona ma'lumotlari modeli
class BusinessData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    industry = db.Column(db.String(100))
    revenue = db.Column(db.String(50))
    employees = db.Column(db.Integer)
    weaknesses = db.Column(db.Text)

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            return redirect(url_for('index'))
        else:
            return "Login yoki parol xato!"
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))

@app.route('/tasks', methods=['GET', 'POST'])
def tasks():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        task_title = request.form.get('title')
        new_task = Task(title=task_title, done=False)
        db.session.add(new_task)
        db.session.commit()
        return redirect(url_for('tasks'))

    task_list = Task.query.all()
    return render_template('tasks.html', tasks=task_list)

@app.route('/tasks/done/<int:task_id>')
def toggle_task(task_id):
    task = Task.query.get(task_id)
    task.done = not task.done
    db.session.commit()
    return redirect(url_for('tasks'))

@app.route('/tasks/delete/<int:task_id>')
def delete_task(task_id):
    task = Task.query.get(task_id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('tasks'))

@app.route('/analyze')
def analyze():
    business = BusinessData.query.first()
    swot = {
        "Strong": ["Yaxshi mahsulotlar", "O'z joyida tanilgan"],
        "Weak": business.weaknesses.split(";") if business and business.weaknesses else [],
        "Opportunities": ["Instagram marketing", "E-commerce sayt ochish"],
        "Threats": ["Raqobatchilar", "Narx pasayishi"]
    }
    return render_template('analyze.html', swot=swot)

@app.route('/roadmap')
def roadmap():
    plan = [
        {"week": "1-hafta", "goal": "Mijozlarning ehtiyojlarini o'rganish"},
        {"week": "2-hafta", "goal": "Targeting audiensia aniqlash"},
        {"week": "3-hafta", "goal": "Instagram sahifasi ochish"},
        {"week": "4-hafta", "goal": "Brend logotipi yangilash"}
    ]
    return render_template('roadmap.html', plan=plan)

@app.route('/report/generate')
def generate_report():
    business = BusinessData.query.first()
    task_list = Task.query.all()
    completed = sum(1 for t in task_list if t.done)
    total = len(task_list)
    percentage = (completed / total * 100) if total > 0 else 0

    html = render_template('report.html', business=business, tasks=task_list, percentage=percentage)
    pdf = pdfkit.from_string(html, False)
    return send_file(pdf, download_name="hisobot.pdf", as_attachment=True, mimetype='application/pdf')

# Dastlabki ma'lumotlar bilan to'ldirish
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin", password="admin123")
        db.session.add(admin)
        db.session.commit()

    if not BusinessData.query.first():
        example_data = BusinessData(
            name="TechStore",
            industry="Elektronika savdosi",
            revenue="5000 USD",
            employees=8,
            weaknesses="Targeting aniqlanmagan; Reklama samarasiz; Mahsulot narxlari raqobatbardosh emas; Ofis muhiti noqulay"
        )
        db.session.add(example_data)
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True)