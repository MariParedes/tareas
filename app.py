from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from models import get_db_connection, create_tables
from config import Config
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.config.from_object(Config)

create_tables()

# -------- Decorador de login --------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# -------- Ruta principal / --------
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

# -------- Registro --------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor()
        hashed_password = generate_password_hash(password)
        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                (username, hashed_password, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            )
            conn.commit()
            flash("Usuario registrado correctamente", "success")
            return redirect(url_for('login'))
        except:
            flash("El usuario ya existe", "danger")
        finally:
            conn.close()
    return render_template('register.html')

# -------- Login --------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
        else:
            flash("Usuario o contraseña incorrectos", "danger")
    return render_template('login.html')

# -------- Logout --------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# -------- Dashboard --------
@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    conn = get_db_connection()
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        conn.execute(
            "INSERT INTO tasks (title, description, user_id, created_at) VALUES (?, ?, ?, ?)",
            (title, description, session['user_id'], datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        )
        conn.commit()
        flash("Tarea creada", "success")
    tasks = conn.execute("SELECT * FROM tasks WHERE user_id = ?", (session['user_id'],)).fetchall()
    conn.close()
    return render_template('dashboard.html', tasks=tasks)

# -------- Completar tarea --------
@app.route('/task/<int:task_id>/complete')
@login_required
def complete_task(task_id):
    conn = get_db_connection()
    conn.execute("UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('dashboard'))

# -------- Eliminar tarea --------
@app.route('/task/<int:task_id>/delete')
@login_required
def delete_task(task_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.secret_key = Config.SECRET_KEY
    app.run(debug=True)
