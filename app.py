from flask import session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, jsonify, request, render_template, redirect, url_for
import json
import os

app = Flask(__name__)
app.secret_key = 'replace-with-a-secure-random-value'  # Required for sessions
DATA_FILE = 'tasks.json'
USERS_FILE = 'users.json'

def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def get_user(username):
    users = load_users()
    return next((u for u in users if u['username'] == username), None)

def load_tasks():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_tasks(tasks):
    with open(DATA_FILE, 'w') as f:
        json.dump(tasks, f, indent=4)

# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        users = load_users()
        username = request.form['username']
        password = request.form['password']
        if get_user(username):
            flash('Username already exists!')
            return redirect(url_for('register'))
        hashed_pw = generate_password_hash(password)
        users.append({'username': username, 'password': hashed_pw})
        save_users(users)
        flash('Registered successfully! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        users = load_users()
        username = request.form['username']
        password = request.form['password']
        user = get_user(username)
        if user and check_password_hash(user['password'], password):
            session['username'] = username
            flash('Logged in!')
            return redirect(url_for('index'))
        flash('Invalid credentials.')
        return redirect(url_for('login'))
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('Logged out!')
    return redirect(url_for('login'))


@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    tasks = load_tasks()
    all_tasks = load_tasks()
    # Filter tasks by logged-in user
    user_tasks = [t for t in all_tasks if t.get('user') == session['username']]
    if tasks:
        completed_count = sum(1 for t in tasks if t.get('completed'))
        percent_complete = int((completed_count / len(tasks)) * 100)
    else:
        percent_complete = 0
    return render_template('index.html', tasks=tasks, percent_complete=percent_complete)


@app.route('/add', methods=['POST'])
def add_task():
    tasks = load_tasks()
    task_data = request.form
    task = {
        'description': task_data['description'],
        'due_date': task_data.get('due_date', ''),
        'priority': task_data.get('priority', 'Medium'),  # existing
        'category': task_data.get('category', 'Uncategorized'),  # new
        'completed': False,
        'user': session['username']
    }
    tasks.append(task)
    save_tasks(tasks)
    return redirect(url_for('index'))

@app.route('/toggle/<int:task_id>')
def toggle_task(task_id):
    tasks = load_tasks()
    if 0 <= task_id < len(tasks):
        tasks[task_id]['completed'] = not tasks[task_id]['completed']
        save_tasks(tasks)
    return redirect(url_for('index'))

@app.route('/delete/<int:task_id>')
def delete_task(task_id):
    tasks = load_tasks()
    if 0 <= task_id < len(tasks):
        tasks.pop(task_id)
        save_tasks(tasks)
    return redirect(url_for('index'))

@app.route('/edit/<int:task_id>', methods=['POST'])
def edit_task(task_id):
    tasks = load_tasks()
    if 0 <= task_id < len(tasks):
        tasks[task_id]['description'] = request.form['description']
        tasks[task_id]['due_date'] = request.form['due_date']
        save_tasks(tasks)
    return redirect(url_for('index'))



if __name__ == '__main__':
    app.run(debug=True)
