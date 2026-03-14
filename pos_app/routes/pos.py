from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify, current_app
from datetime import datetime
from bson.objectid import ObjectId
from werkzeug.utils import secure_filename
import os
import uuid
from pos_app.db import get_db
from pos_app.utils import role_required

pos_bp = Blueprint('pos', __name__)

@pos_bp.route('/')
def index():
    return render_template('index.html')

@pos_bp.route('/tables')
def tables():
    if 'user' not in session: return redirect(url_for('auth.login'))
    db = get_db()
    
    tables_list = list(db.tables.find())
    
    for table in tables_list:
        table['delivery_status'] = None # Default
        if table.get('status') == 'occupied' and table.get('current_order_id'):
            order = db.orders.find_one({"_id": table['current_order_id']})
            if order and order.get('items'):
                items = order['items']
                served_count = sum(1 for item in items if item.get('status') == 'served')
                total_items = len(items)
                
                if served_count == 0:
                     table['delivery_status'] = 'Cooking' # Red
                elif served_count == total_items:
                     table['delivery_status'] = 'All Served' # Green
                else:
                     table['delivery_status'] = 'Partial' # Yellow
            elif order:
                table['delivery_status'] = 'Cooking' # Order created but empty

    # Fetch active takeaway orders
    takeaways = list(db.orders.find({"order_type": "Bawa Pulang", "status": {"$ne": "paid"}}))
    for order in takeaways:
        order['delivery_status'] = None
        if order.get('items'):
            items = order['items']
            served_count = sum(1 for item in items if item.get('status') == 'served')
            total_items = len(items)
            
            if served_count == 0:
                 order['delivery_status'] = 'Cooking'
            elif served_count == total_items:
                 order['delivery_status'] = 'All Served'
            else:
                 order['delivery_status'] = 'Partial'
        else:
            order['delivery_status'] = 'Cooking'

    return render_template('tables.html', tables=tables_list, takeaways=takeaways)

@pos_bp.route('/api/allocate/<int:table_id>', methods=['POST'])
def allocate_table(table_id):
    db = get_db()
    data = request.json
    customer_name = data.get('customer_name', 'Guest')
    order_type = data.get('order_type', 'Makan Ditempat')
    
    # Create a new order for this table
    order_result = db.orders.insert_one({
        "table_id": table_id,
        "customer_name": customer_name,
        "order_type": order_type,
        "items": [],
        "status": "pending",
        "total": 0,
        "created_at": datetime.now()
    })
    
    db.tables.update_one(
        {"_id": table_id},
        {"$set": {"status": "occupied", "current_order_id": order_result.inserted_id}}
    )
    return jsonify({"success": True})

@pos_bp.route('/api/allocate_takeaway', methods=['POST'])
def allocate_takeaway():
    db = get_db()
    data = request.json
    customer_name = data.get('customer_name', 'Guest')
    
    # Generate a virtual table ID starting from 100 for takeaways
    last_takeaway = db.orders.find_one({"order_type": "Bawa Pulang"}, sort=[("table_id", -1)])
    virtual_table_id = last_takeaway.get('table_id', 99) + 1 if last_takeaway and last_takeaway.get('table_id', 0) >= 100 else 100
    
    order_result = db.orders.insert_one({
        "table_id": virtual_table_id,
        "customer_name": customer_name,
        "order_type": "Bawa Pulang",
        "items": [],
        "status": "pending",
        "total": 0,
        "created_at": datetime.now()
    })
    
    return jsonify({"success": True, "order_id": str(order_result.inserted_id), "virtual_table_id": virtual_table_id})

@pos_bp.route('/table/<int:table_id>')
@role_required(['admin', 'waiter'])
def table_menu(table_id):
    db = get_db()
    
    # Filter for takeaway or regular table
    if table_id >= 100:
        # Takeaway logic
        table = {"_id": table_id, "label": f"Bawa Pulang {table_id}", "status": "occupied"}
        current_order = db.orders.find_one({"table_id": table_id, "status": "pending"})
        if current_order:
            table['current_order_id'] = current_order['_id']
    else:
        # Regular table logic
        table = db.tables.find_one({"_id": table_id})
        current_order = None
        if table.get('current_order_id'):
            current_order = db.orders.find_one({"_id": table['current_order_id']})
            
    # Only show active menu items to customers
    menu = list(db.menu.find({"is_active": True}))
    
    return render_template('menu.html', table=table, menu=menu, order=current_order)

@pos_bp.route('/api/order', methods=['POST'])
def add_to_order():
    data = request.json
    table_id = data.get('table_id')
    item_name = data.get('name')
    price = data.get('price')
    
    db = get_db()
    
    # Update order
    if table_id >= 100:
        # Virtual table logic (Takeaway)
        order = db.orders.find_one({"table_id": table_id, "status": "pending"})
        if not order:
            return jsonify({"error": "No active order for this takeaway"}), 400
        order_id = order['_id']
    else:
        # Regular physical table
        table = db.tables.find_one({"_id": table_id})
        if not table or not table.get('current_order_id'):
            return jsonify({"error": "No active order"}), 400
        order_id = table['current_order_id']

    order_id = table['current_order_id']
    
    db.orders.update_one(
        {"_id": order_id},
        {
            "$push": {"items": {"name": item_name, "price": price, "status": "ordered", "is_custom": False}},
            "$inc": {"total": price}
        }
    )
    return jsonify({"success": True})

@pos_bp.route('/api/order_custom', methods=['POST'])
def add_custom_order():
    table_id = int(request.form.get('table_id'))
    name = request.form.get('name', 'Nasi Box Custom')
    description = request.form.get('description', '')
    price = int(request.form.get('price', 0))
    qty = int(request.form.get('qty', 1))
    
    db = get_db()
    if table_id >= 100:
        # Takeaway
        order = db.orders.find_one({"table_id": table_id, "status": "pending"})
        if not order:
            return jsonify({"error": "No active order for this takeaway"}), 400
        order_id = order['_id']
    else:
        table = db.tables.find_one({"_id": table_id})
        if not table or not table.get('current_order_id'):
            return jsonify({"error": "No active order"}), 400
        order_id = table['current_order_id']

    order_id = table['current_order_id']
    
    # Handle Image Upload
    image_file = request.files.get('image')
    image_filename = None
    if image_file and image_file.filename != '':
        # Generate unique filename
        ext = image_file.filename.rsplit('.', 1)[1].lower() if '.' in image_file.filename else 'png'
        image_filename = f"{uuid.uuid4().hex}.{ext}"
        
        # Save to static/img/custom_orders
        upload_folder = os.path.join(current_app.root_path, 'static', 'img', 'custom_orders')
        os.makedirs(upload_folder, exist_ok=True)
        image_file.save(os.path.join(upload_folder, image_filename))
        
    # Add multiple items based on qty
    items_to_add = []
    total_price_increase = price * qty
    
    full_name_with_desc = f"{name} ({description})" if description else name
    
    for _ in range(qty):
        items_to_add.append({
            "name": full_name_with_desc,
            "base_name": name,
            "description": description,
            "price": price,
            "status": "ordered",
            "is_custom": True,
            "image": image_filename
        })
        
    db.orders.update_one(
        {"_id": order_id},
        {
            "$push": {"items": {"$each": items_to_add}},
            "$inc": {"total": total_price_increase}
        }
    )
    return jsonify({"success": True})

@pos_bp.route('/kitchen')
@role_required(['admin', 'kitchen'])
def kitchen():
    db = get_db()
    # Find active orders with pending items
    orders = list(db.orders.find({"status": {"$ne": "paid"}}))
    
    # Group items for display
    for order in orders:
        items = order.get('items', [])
        grouped = {}
        for idx, item in enumerate(items):
            # Group by name AND status
            key = (item['name'], item['status'])
            if key not in grouped:
                grouped[key] = {
                    'name': item['name'], 
                    'status': item['status'], 
                    'count': 0, 
                    'indices': []
                }
            grouped[key]['count'] += 1
            grouped[key]['indices'].append(idx)
        
        # Sort so 'ordered' comes before 'served', and then alphabetically
        # status 'ordered' < 'served' alphabetically? no. o < s. yes.
        # But let's be explicit
        order['grouped_items'] = sorted(
            grouped.values(), 
            key=lambda x: (0 if x['status'] == 'ordered' else 1, x['name'])
        )
        
    return render_template('kitchen.html', orders=orders)

@pos_bp.route('/api/serve/<order_id>/<int:item_index>', methods=['POST'])
def serve_item(order_id, item_index):
    db = get_db()
    key = f"items.{item_index}.status"
    db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": {key: "served"}}
    )
    return jsonify({"success": True})

@pos_bp.route('/bill/<int:table_id>')
@role_required(['admin', 'cashier'])
def bill(table_id):
    db = get_db()
    
    if table_id >= 100:
        # Takeaway logic
        order = db.orders.find_one({"table_id": table_id, "status": "pending"})
        if not order:
            return redirect(url_for('pos.tables'))
            
        table = {"_id": table_id, "label": f"Bawa Pulang {table_id}", "status": "occupied", "current_order_id": order['_id']}
    else:
        table = db.tables.find_one({"_id": table_id})
        if not table.get('current_order_id'):
            return redirect(url_for('pos.tables')) # Changed to pos.tables
            
        order = db.orders.find_one({"_id": table['current_order_id']})
    
    # Group items for receipt (Quantity x Name)
    grouped_items = {}
    for item in order.get('items', []):
        name = item['name']
        price = item['price']
        if name not in grouped_items:
            grouped_items[name] = {'name': name, 'price': price, 'qty': 0, 'total': 0}
        grouped_items[name]['qty'] += 1
        grouped_items[name]['total'] += price
    
    # Convert back to list
    receipt_items = list(grouped_items.values())
    
    # Get cashier name from session
    cashier_name = session.get('user', 'Cashier')

    return render_template('bill.html', table=table, order=order, receipt_items=receipt_items, cashier_name=cashier_name, now=datetime.now())

@pos_bp.route('/api/pay/<int:table_id>', methods=['POST'])
def pay_bill(table_id):
    db = get_db()
    data = request.json or {}
    payment_method = data.get('payment_method', 'cash')
    
    if table_id >= 100:
        # Takeaway payment
        order = db.orders.find_one({"table_id": table_id, "status": "pending"})
        if order:
            db.orders.update_one(
                {"_id": order['_id']}, 
                {"$set": {
                    "status": "paid", 
                    "paid_at": datetime.now(),
                    "payment_method": payment_method
                }}
            )
    else:
        # Table payment
        table = db.tables.find_one({"_id": table_id})
        if table and table.get('current_order_id'):
            order_id = table['current_order_id']
            
            print(f"Paying Order: {order_id} via {payment_method}")
            db.orders.update_one(
                {"_id": order_id}, 
                {"$set": {
                    "status": "paid", 
                    "paid_at": datetime.now(),
                    "payment_method": payment_method
                }}
            )
            
        db.tables.update_one(
            {"_id": table_id},
            {"$set": {"status": "free", "current_order_id": None}}
        )
    return jsonify({"success": True})
