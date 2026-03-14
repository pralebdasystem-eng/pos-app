from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash
from bson.objectid import ObjectId
from pos_app.db import get_db
from pos_app.utils import role_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/users', methods=['GET', 'POST'])
@role_required(['admin'])
def users():
    db = get_db()
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if db.users.find_one({"username": username}):
            return render_template('admin_users.html', users=list(db.users.find()), error="User already exists")
            
        db.users.insert_one({
            "username": username,
            "password": generate_password_hash(password)
        })
        return redirect(url_for('admin.users'))
        
    users = list(db.users.find())
    return render_template('admin_users.html', users=users)

@admin_bp.route('/users/delete/<username>', methods=['POST'])
@role_required(['admin'])
def delete_user(username):
    if username == session.get('user'):
         return redirect(url_for('admin.users'))
         
    db = get_db()
    db.users.delete_one({"username": username})
    return redirect(url_for('admin.users'))

@admin_bp.route('/menu', methods=['GET', 'POST'])
@role_required(['admin'])
def menu():
    db = get_db()
    if request.method == 'POST':
        name = request.form['name']
        # Remove dots and commas (e.g. 13.000 -> 13000)
        price_str = request.form['price'].replace('.', '').replace(',', '')
        price = int(price_str)
        category = request.form['category']
        
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                from werkzeug.utils import secure_filename
                import os
                
                filename = secure_filename(file.filename)
                # Ensure unique filename to prevent overwrite
                import time
                unique_filename = f"{int(time.time())}_{filename}"
                
                # Save path
                upload_folder = os.path.join(os.getcwd(), 'pos_app', 'static', 'img', 'menu')
                if not os.path.exists(upload_folder):
                    os.makedirs(upload_folder)
                    
                file.save(os.path.join(upload_folder, unique_filename))
                image_filename = unique_filename
        
        db.menu.insert_one({
            "name": name,
            "price": price,
            "category": category,
            "image": image_filename,
            "is_active": True
        })
        return redirect(url_for('admin.menu'))
    
    menu_items = list(db.menu.find())
    return render_template('admin_menu.html', menu=menu_items)

@admin_bp.route('/menu/archive/<item_id>', methods=['POST'])
@role_required(['admin'])
def archive_menu_item(item_id):
    db = get_db()
    db.menu.update_one({"_id": ObjectId(item_id)}, {"$set": {"is_active": False}})
    return redirect(url_for('admin.menu'))

@admin_bp.route('/menu/restore/<item_id>', methods=['POST'])
@role_required(['admin'])
def restore_menu_item(item_id):
    db = get_db()
    db.menu.update_one({"_id": ObjectId(item_id)}, {"$set": {"is_active": True}})
    return redirect(url_for('admin.menu'))
