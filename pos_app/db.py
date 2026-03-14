from pymongo import MongoClient
from werkzeug.security import generate_password_hash

import os

def get_db():
    uri = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
    client = MongoClient(uri)
    # Use 'pos_db' as default if no database name is provided in the URI
    db = client.get_database('pos_db' if uri == 'mongodb://localhost:27017/' else None) 
    return db

def init_db():
    db = get_db()
    # Initialize basic data if empty
    if 'tables' not in db.list_collection_names():
        db.tables.insert_many([
            { "_id": i, "label": f"Table {i}", "status": "free", "current_order_id": None }
            for i in range(1, 11)
        ])
    
    if 'menu' not in db.list_collection_names():
        db.menu.insert_many([
            { "name": "Nasi Goreng", "price": 25000, "category": "Food", "is_active": True },
            { "name": "Mie Goreng", "price": 23000, "category": "Food", "is_active": True },
            { "name": "Es Teh", "price": 5000, "category": "Drink", "is_active": True },
            { "name": "Kopi", "price": 10000, "category": "Drink", "is_active": True },
            { "name": "Ayam Bakar", "price": 30000, "category": "Food", "is_active": True }
        ])
    
    # Migration: Ensure all existing items have is_active
    db.menu.update_many({"is_active": {"$exists": False}}, {"$set": {"is_active": True}})

    # Default users with roles
    users = [
        {"username": "admin", "password": generate_password_hash("admin123"), "role": "admin"},
        {"username": "waiter", "password": generate_password_hash("waiter123"), "role": "waiter"},
        {"username": "kitchen", "password": generate_password_hash("kitchen123"), "role": "kitchen"},
        {"username": "cashier", "password": generate_password_hash("cashier123"), "role": "cashier"}
    ]
    
    for user in users:
        # Only set password if user doesn't exist to avoid overwriting changed passwords
        existing = db.users.find_one({"username": user["username"]})
        if not existing:
            db.users.insert_one(user)
        else:
             # Update role if missing
             if "role" not in existing:
                 db.users.update_one({"_id": existing["_id"]}, {"$set": {"role": user["role"]}})
    
    # Migration: Update existing admin if role is missing
    db.users.update_one({"username": "admin", "role": {"$exists": False}}, {"$set": {"role": "admin"}})
    
    print("Database initialized.")

if __name__ == "__main__":
    init_db()
