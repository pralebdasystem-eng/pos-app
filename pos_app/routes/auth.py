from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash
from pos_app.db import get_db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db()
        user = db.users.find_one({"username": username})
        
        if user and check_password_hash(user['password'], password):
            session['user'] = username
            session['role'] = user.get('role', 'admin') # Default to admin if missing
            return redirect(url_for('pos.index')) # Changed to pos.index
        
        return render_template('login.html', error="Invalid username or password")
    
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('role', None)
    return redirect(url_for('auth.login'))
