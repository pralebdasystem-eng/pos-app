import requests
import re
from datetime import datetime

BASE_URL = "http://localhost:5000"

def run_test():
    print("Testing Sales Reporting...")
    session = requests.Session()
    
    # 1. Login Logic
    print("1. Logging in as Admin...")
    r = session.post(f"{BASE_URL}/login", data={"username": "admin", "password": "admin123"})
    if "RestoPOS" not in r.text:
        print("   Fail: Login failed")
        return

    # 2. Create and Pay for an Order (to ensure we have data for today)
    print("2. Creating and Paying for a Test Order...")
    # Allocate table 2 (assuming free)
    session.post(f"{BASE_URL}/api/allocate/2", json={"customer_name": "Report Tester"})
    
    # Order item
    r = session.post(f"{BASE_URL}/api/order", json={
        "table_id": 2,
        "name": "Report Food",
        "price": 50000
    })
    
    # Pay
    r = session.post(f"{BASE_URL}/api/pay/2")
    if r.json().get("success"):
        print("   Pass: Order paid")
    else:
        print(f"   Fail: Payment failed {r.text}")
        return

    # 3. Check Report View
    print("3. Checking Report Page Filter...")
    today = datetime.now().strftime('%Y-%m-%d')
    r = session.post(f"{BASE_URL}/admin/reports", data={
        "start_date": today,
        "end_date": today
    })
    
    if "Report Food" in r.text and "Report Tester" in r.text:
        print("   Pass: Order found in report table")
    else:
        print("   Fail: Order not found in report")
        # print(r.text) # Debug

    if "Total Revenue: Rp 50.000" in r.text: # Assuming format_price works
         print("   Pass: Total revenue correct")
    else:
         print("   Fail: Total revenue incorrect (or formatting issue)")

    # 4. Check CSV Export
    print("4. Checking CSV Export...")
    r = session.get(f"{BASE_URL}/admin/reports/export?start_date={today}&end_date={today}")
    
    if r.headers['Content-Type'] == 'text/csv':
        print("   Pass: Content-Type is CSV")
    else:
        print(f"   Fail: Content-Type is {r.headers.get('Content-Type')}")

    content = r.text
    if "Report Tester" in content and "Report Food" in content:
        print("   Pass: CSV contains order data")
    else:
        print("   Fail: CSV content missing data")

if __name__ == "__main__":
    run_test()
