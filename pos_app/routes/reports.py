from flask import Blueprint, render_template, request, redirect, url_for, Response
from datetime import datetime
import csv
import io
from pos_app.db import get_db
from pos_app.utils import role_required

reports_bp = Blueprint('reports', __name__, url_prefix='/admin/reports')

@reports_bp.route('', methods=['GET', 'POST'])
@role_required(['admin'])
def index():
    db = get_db()
    orders = []
    total_revenue = 0
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')

    if request.method == 'POST' and start_date and end_date:
        # Create date objects (start of day to end of day)
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d').replace(hour=23, minute=59, second=59)
        
        query = {
            "status": "paid",
            "paid_at": {"$gte": start, "$lte": end}
        }
        orders = list(db.orders.find(query).sort("paid_at", -1))
        total_revenue = sum(order.get('total', 0) for order in orders)
    
    return render_template('admin_reports.html', orders=orders, total_revenue=total_revenue, start_date=start_date, end_date=end_date)

@reports_bp.route('/export')
@role_required(['admin'])
def export():
    db = get_db()
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if not start_date or not end_date:
        return redirect(url_for('reports.index'))

    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d').replace(hour=23, minute=59, second=59)
    
    query = {
        "status": "paid",
        "paid_at": {"$gte": start, "$lte": end}
    }
    orders = list(db.orders.find(query).sort("paid_at", -1))
    
    # Generate CSV
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Date', 'Customer Name', 'Items', 'Method', 'Total'])
    
    for order in orders:
        items_str = ", ".join([f"{item['name']} (x1)" for item in order.get('items', [])])
        paid_at = order.get('paid_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
        payment_method = order.get('payment_method', 'cash')
        cw.writerow([paid_at, order.get('customer_name', '-'), items_str, payment_method, order.get('total', 0)])
        
    output = si.getvalue()
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename=sales_report_{start_date}_{end_date}.csv"}
    )
