from pos_app.db import get_db
from datetime import datetime

db = get_db()
print("--- All Paid Orders ---")
for order in db.orders.find({"status": "paid"}):
    paid_at = order.get('paid_at')
    name = order.get('customer_name', 'Unknown')
    print(f"ID: {order['_id']}, Name: {name}, Paid At: {paid_at}")
