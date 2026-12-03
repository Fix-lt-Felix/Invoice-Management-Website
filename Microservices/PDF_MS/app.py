from flask import Flask, request, send_file, jsonify
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io
import os
import textwrap


app = Flask(__name__)

LOGO_PATH = "assets/logo.jpg"


@app.route("/generate_pdf", methods=["POST"])
def generate_pdf():

    data = request.json
    invoice = data.get("invoice")

    if not invoice:
        return jsonify({"success": False, "message": "Invoice data missing"}), 400

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)

    width, height = letter

    # ---------- LOGO ----------
    if os.path.exists(LOGO_PATH):
        pdf.drawImage(
            LOGO_PATH,
            50, height - 100,
            width=120,
            height=50,
            preserveAspectRatio=True,
            mask="auto"
        )

    # ---------- HEADER ----------
    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(width - 200, height - 80, "INVOICE")

    # ---------- CLIENT INFO ----------
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, height - 150, "Client Information")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, height - 170, f"Name: {invoice.get('name')}")
    pdf.drawString(50, height - 190, f"Address: {invoice.get('address')}")
    pdf.drawString(50, height - 210, f"Email: {invoice.get('email')}")

    # ---------- DESCRIPTION ----------
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, height - 260, "Description")

    pdf.setFont("Helvetica", 11)
    description = invoice.get("description", "")
    wrapped_text = textwrap.wrap(description, width=90)  # 90 chars per line
    y = height - 280
    for line in wrapped_text:
        pdf.drawString(50, y, line)
        y -= 15  # line height

    # ---------- TOTAL ----------
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, height - 370, f"Total: ${invoice.get('total')}")

    # ---------- FOOTER ----------
    pdf.setFont("Helvetica-Oblique", 10)
    pdf.drawString(50, 80, "Thank you for your business!")

    pdf.save()

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="invoice.pdf",
        mimetype="application/pdf"
    )


if __name__ == "__main__":
    app.run(port=5006, debug=True)