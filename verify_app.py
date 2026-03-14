import requests
import time
import sys
import re

BASE_URL = "http://localhost:5000"

def run_test():
    session = requests.Session()
    
    # Wait for server to start
    print("Waiting for server...")
    for i in range(10):
        try:
            requests.get(BASE_URL)
            break
        except:
            time.sleep(1)
    
    print("1. Checking Homepage (Should Redirect/Fail if not logged in)...")
    try:
        r = session.get(BASE_URL + "/")
        # Should be redirect or login page
        if "/login" in r.url or "Login" in r.text:
            print("   Pass (Redirected to Login)")
        else:
            print(f"   Fail: Accessed without login? {r.url}")
            return
    except requests.exceptions.ConnectionError:
        print("   Fail: Could not connect to server.")
        return

    print("1b. Logging In...")
    r = session.post(f"{BASE_URL}/login", data={"username": "admin", "password": "admin123"})
    if r.status_code == 200 and "RestoPOS" in r.text and "Logout" in r.text:
         print("   Pass")
    else:
        print(f"   Fail: Login failed. {r.text[:100]}...")
        return

    print("2. Allocation Table 1 with Customer Name...")
    r = session.post(f"{BASE_URL}/api/allocate/1", json={"customer_name": "Budi Santoso"})
    if r.json().get("success"):
        print("   Pass")
    else:
        print(f"   Fail: {r.text}")

    print("2a. Checking Menu Page Rendering...")
    r = session.get(f"{BASE_URL}/table/1")
    if r.status_code == 200:
        print("   Pass")
    else:
        print(f"   Fail: Menu page error {r.status_code}")

    print("2b. Verifying Bill shows Customer Name...")
    # We need to create an order first? allocate creates the order.
    # Let's check the bill page content for the name
    r = session.get(f"{BASE_URL}/bill/1")
    if "Budi Santoso" in r.text:
         print("   Pass")
    else:
         print(f"   Fail: Customer name not found on bill. Content len: {len(r.text)}")

    print("3. Adding Order (Nasi Goreng)...")
    r = session.post(f"{BASE_URL}/api/order", json={
        "table_id": 1,
        "name": "Nasi Goreng",
        "price": 25000
    })
    if r.json().get("success"):
        print("   Pass")
    else:
        print(f"   Fail: {r.text}")

    print("4. Checking Kitchen View...")
    r = session.get(f"{BASE_URL}/kitchen")
    if "Nasi Goreng" in r.text:
        print("   Pass")
    else:
        print("   Fail: Item not found in kitchen")

    print("4b. Checking Bill Printing & Styling...")
    r = session.get(f"{BASE_URL}/bill/1")
    if "RUMAH MAKAN SAUNG SIMBAH" in r.text:
        print("   Pass (Branding)")
    else:
         print("   Fail (Branding)")
         
    if "Print Bill" in r.text:
         print("   Pass (Button)")
    else:
         print("   Fail (Button)")

    print("4a. Serving Item & Checking Delivery Status...")
    # First check initial status (Cooking)
    r = session.get(f"{BASE_URL}/tables")
    if "Cooking" in r.text:
         print("   Pass (Initial Status: Cooking)")
    else:
         print("   Fail (Initial Status NOT Cooking)")

    # Get Order ID from Bill Page (Menu page might not have it)
    r = session.get(f"{BASE_URL}/bill/1")
    match = re.search(r'Order ID: ([a-f0-9]{24})', r.text)
    if match:
        order_id = match.group(1)
        # Serve the first item (index 0)
        r = session.post(f"{BASE_URL}/api/serve/{order_id}/0")
        if r.json().get("success"):
             print("   Pass (Serve API Call)")
             
             # Check status becomes All Served (since only 1 item)
             r = session.get(f"{BASE_URL}/tables")
             if "All Served" in r.text:
                 print("   Pass (Status: All Served)")
             else:
                 print("   Fail (Status NOT All Served)")
        else:
             print(f"   Fail (Serve API Error): {r.text}")
    else:
        print("   Fail: Could not find Order ID to serve")

    print("5. Processing Payment...")
    r = session.post(f"{BASE_URL}/api/pay/1")
    if r.json().get("success"):
        print("   Pass")
    else:
        print(f"   Fail: {r.text}")

if __name__ == "__main__":
    run_test()

