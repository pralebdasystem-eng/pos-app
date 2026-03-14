from functools import wraps
from flask import session, render_template, redirect, url_for, request

def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'role' not in session or session['role'] not in allowed_roles:
                return render_template('index.html', error="Unauthorized Access")
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def format_price(value):
    if value is None: 
        return "0"
    return "{:,.0f}".format(value).replace(',', '.')
