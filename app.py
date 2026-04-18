from flask import Flask, render_template, request, redirect, url_for, session, flash
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.secret_key = 'replace-with-your-own-secret-key'

# configure your MongoDB connection here (local or Atlas URI)
client = MongoClient("mongodb://localhost:27017/")
db = client['auth_demo']   # database name
users_col = db['users']   # collection for user credentials


@app.route('/')
def index():
    if 'username' in session:
        return f"<h1>Welcome, {session['username']}!</h1><p><a href='/logout'>Logout</a></p>"
    return redirect(url_for('auth'))


@app.route('/auth')
def auth():
    # serve the HTML form stored in templates/auth.html
    return render_template('auth.html')


@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('reg_username')
    password = request.form.get('reg_password')

    if users_col.find_one({'username': username}):
        flash('Username already exists')
        return redirect(url_for('auth'))

    hashed = generate_password_hash(password)
    users_col.insert_one({'username': username, 'password': hashed})
    flash('Registration successful. Please log in.')
    return redirect(url_for('auth'))


@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('login_username')
    password = request.form.get('login_password')

    user = users_col.find_one({'username': username})
    if user and check_password_hash(user['password'], password):
        session['username'] = username
        return redirect(url_for('index'))

    flash('Invalid username or password')
    return redirect(url_for('auth'))


@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('auth'))


if __name__ == '__main__':
    # run the development server
    app.run(debug=True)