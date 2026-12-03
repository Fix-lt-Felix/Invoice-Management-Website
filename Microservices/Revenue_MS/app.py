from flask import Flask, request, jsonify
from datetime import datetime, timezone
import requests

app = Flask(__name__)

# Invoice microservice URL
INVOICE_MS = "http://localhost:5004"

@app.route("/report/total_revenue")
def revenue():
    # Fetch all invoices
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    response = requests.get(f"{INVOICE_MS}/records", headers={"Authorization": f"Bearer {token}"})
    
    if response.status_code != 200:
        return jsonify({"success": False, "message": "Cannot fetch invoices"}), 400
    
    invoices = response.json()["records"]

    now = datetime.now(timezone.utc)  
    monthly_total = 0
    yearly_total = 0
    total = 0

    for invoice in invoices:
        value = invoice.get("value", {})
        amount = float(value.get("total", 0))
        timestamp_str = invoice.get("timestamp")
        
        if not timestamp_str:
            continue
        
        # Parse timestamp as UTC
        ts = datetime.fromisoformat(timestamp_str)
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        
        total += amount
        
        if ts.year == now.year:
            yearly_total += amount
            if ts.month == now.month:
                monthly_total += amount

    return jsonify({
        "success": True,
        "monthly_revenue": monthly_total,
        "yearly_revenue": yearly_total,
        "total_revenue": total
    }), 200

if __name__ == "__main__":
    app.run(port=5005, debug=True)