
import re
import uuid
from pathlib import Path

import qrcode
from fpdf import FPDF


BASE_DIR = Path(__file__).resolve().parent
PASSES_DIR = BASE_DIR / "passes"

# Create passes folder if it does not exist
PASSES_DIR.mkdir(exist_ok=True)


def generate_fest_pdf(
    student_name: str,
    college_id: str,
    event_date: str,
    qr_token: str
) -> str:

    # Create a safe filename from the college ID
    safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", college_id)

    pdf_path = PASSES_DIR / f"CampusPass_{safe_id}.pdf"

    # Temporary QR image
    qr_img_path = PASSES_DIR / f"temp_{uuid.uuid4().hex}.png"

    try:
        # 1. Generate QR code
        qr = qrcode.QRCode(
            version=1,
            box_size=10,
            border=4
        )

        qr.add_data(qr_token)
        qr.make(fit=True)

        qr_image = qr.make_image(
            fill_color="black",
            back_color="white"
        )

        qr_image.save(qr_img_path)

        # 2. Create PDF
        pdf = FPDF(
            orientation="P",
            unit="mm",
            format="A5"
        )

        pdf.add_page()

        # Header
        pdf.set_font("Helvetica", size=10)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(
            0, 10,
            "Keep this pass ready at the entrance.",
            new_x="LMARGIN",
            new_y="NEXT",
            align="C"
        )

        # Pass border
        pdf.set_draw_color(200, 200, 200)
        pdf.rect(15, 25, 118, 155)

        # Title
        pdf.set_y(32)
        pdf.set_font("Helvetica", style="B", size=18)
        pdf.set_text_color(20, 20, 20)
        pdf.cell(0, 10, "CAMPUSPASS", align="C")

        pdf.ln(12)
        pdf.set_font("Helvetica", size=11)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 8, "Student Admission Ticket", align="C")

        # QR code
        pdf.image(
            str(qr_img_path),
            x=44,
            y=58,
            w=60,
            h=60
        )

        # Student details
        pdf.set_y(125)
        pdf.set_font("Helvetica", size=10)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 6, "STUDENT NAME", align="C")

        pdf.ln(7)
        pdf.set_font("Helvetica", style="B", size=14)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 8, student_name, align="C")

        pdf.ln(9)
        pdf.set_font("Helvetica", size=10)
        pdf.cell(0, 6, f"College ID: {safe_id}", align="C")

        pdf.ln(7)
        pdf.cell(0, 6, f"Event Date: {event_date}", align="C")

        # Footer
        pdf.set_y(185)
        pdf.set_font("Helvetica", size=9)
        pdf.cell(
            0, 6,
            "Show your QR code to the volunteer at the gate.",
            align="C"
        )

        # Save PDF
        pdf.output(str(pdf_path))

        return str(pdf_path)

    finally:
        # Remove temporary QR image
        if qr_img_path.exists():
            qr_img_path.unlink()


# Test the PDF generator independently
if __name__ == "__main__":

    pdf_file = generate_fest_pdf(
        student_name="Alex Morgan",
        college_id="COL202699",
        event_date="20 November 2026",
        qr_token="CP-9F8E7D6C5B4A"
    )

    print("CampusPass PDF generated successfully!")
    print("Saved at:", pdf_file)
