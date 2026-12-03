from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import requests

app = Flask(__name__)

# temp invoice db
invoices = []

# microservice location
LOGIN_MS = "http://localhost:5001"
INVOICE_MS = "http://localhost:5004"


# token verification
def verify_tk(token):
    if not token:
        return False
    
    response = requests.get(LOGIN_MS + "/check_token", 
                headers = {"Authorization": "Bearer " + token}
                )
    
    return response.status_code == 200


@app.route("/", methods=["GET", "POST"])
def login():
    return render_template("login.html")


@app.route("/dashboard")
def dashboard():  
    return render_template("dashboard.html", invoices=invoices)


@app.route("/create-invoice", methods=["GET", "POST"])
def create_invoice():
    if request.method == "POST":
        name = request.form["name"]
        address = request.form["address"]
        email = request.form["email"]
        description = request.form["description"]
        total = request.form["total"]

        invoice = {
            "id": len(invoices) + 1,
            "name": name,
            "address": address,
            "email": email,
            "description" : description,
            "total" : total
        }

        invoices.append(invoice)

        return redirect(url_for("dashboard"))

    return render_template("create_invoice.html")

@app.route('/invoice/<int:invoice_id>')
def invoice_view(invoice_id):
    # Find the invoice in the list
    invoice = next((inv for inv in invoices if inv["id"] == invoice_id), None)
    if not invoice:
        return "Invoice not found", 404

    return render_template("invoice_view.html", invoice=invoice)


@app.route("/logout")
def logout():
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
