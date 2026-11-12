from flask import Flask, render_template, request, redirect, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.urandom(32)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def database():
    conn = sqlite3.connect('instagram.db')
    conn.row_factory = sqlite3.Row
    return conn

def create_database():
    conn = database()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

create_database()

posts = []

@app.route('/')
def home():
    return render_template(
        'index.html',
        posts=posts,
        username=session.get('username')
    )

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or len(username) > 30 or len(password) < 8:
            return 'Invalid username or password.'

        conn = database()
        try:
            conn.execute(
                'INSERT INTO users (username, password) VALUES (?, ?)',
                (username, generate_password_hash(password))
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return 'Username already exists.'

        conn.close()
        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        conn = database()
        user = conn.execute(
            'SELECT * FROM users WHERE username = ?',
            (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session.clear()
            session['username'] = user['username']
            return redirect('/')

        return 'Incorrect username or password.'

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/upload', methods=['POST'])
def upload():
    if 'username' not in session:
        return redirect('/login')

    photo = request.files.get('photo')

    if photo and photo.filename:
        filename = secure_filename(photo.filename)
        if filename:
            photo.save(os.path.join(UPLOAD_FOLDER, filename))
            posts.append(filename)

    return redirect('/')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)
@app.route('/profile')
def profile():
    if 'username' not in session:
        return redirect('/login')

    return render_template(
        'profile.html',
        profile_username=session['username']
    )
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)
