import re
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from database import get_db_connection, init_db
from pass_generator import generate_fest_pdf


# Project folders
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
PASSES_DIR = BASE_DIR / "passes"

PASSES_DIR.mkdir(exist_ok=True)

# Create the database table if it does not exist
init_db()

# Start FastAPI
app = FastAPI(title="CampusPass API")

# Make the static folder available to the website
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# Request data formats
class RegisterRequest(BaseModel):
    college_id: str
    student_name: str
    sub_event: str


class ScanRequest(BaseModel):
    qr_token: str


# Home page
@app.get("/")
def home():
    return FileResponse(str(STATIC_DIR / "register.html"))


# Scanner page
@app.get("/scanner")
def scanner_page():
    return FileResponse(str(STATIC_DIR / "scanner.html"))


# Organizer dashboard
@app.get("/dashboard")
def dashboard_page():
    return FileResponse(str(STATIC_DIR / "dashboard.html"))


# Student registration
@app.post("/api/register")
def register_student(data: RegisterRequest):

    college_id = data.college_id.strip()
    student_name = data.student_name.strip()
    sub_event = data.sub_event.strip()

    if not college_id or not student_name or not sub_event:
        raise HTTPException(
            status_code=400,
            detail="Please fill in all registration fields."
        )

    # Generate a unique QR token
    qr_token = secrets.token_urlsafe(24)

    # Save student details in the database
    conn = get_db_connection()

    try:
        conn.execute(
            """
            INSERT INTO fest_passes
            (college_id, student_name, qr_token, sub_event)
            VALUES (?, ?, ?, ?)
            """,
            (college_id, student_name, qr_token, sub_event)
        )
        conn.commit()

    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(
            status_code=409,
            detail="This college ID is already registered."
        )

    finally:
        # Close the connection if it is still open
        try:
            conn.close()
        except Exception:
            pass

    # Generate the student's PDF pass
    try:
        pdf_path = generate_fest_pdf(
            student_name=student_name,
            college_id=college_id,
            event_date="20 November 2026",
            qr_token=qr_token
        )

    except Exception as error:
        # Remove the database record if PDF creation fails
        conn = get_db_connection()
        conn.execute(
            "DELETE FROM fest_passes WHERE qr_token = ?",
            (qr_token,)
        )
        conn.commit()
        conn.close()

        raise HTTPException(
            status_code=500,
            detail=f"Could not generate the PDF pass: {str(error)}"
        )

    return {
        "message": "Registration successful!",
        "student_name": student_name,
        "college_id": college_id,
        "sub_event": sub_event,
        "download_url": "/api/download?college_id=" + quote(college_id, safe="")
    }


# Download the student's PDF pass
@app.get("/api/download")
def download_pass(college_id: str):

    safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", college_id.strip())
    pdf_path = PASSES_DIR / f"CampusPass_{safe_id}.pdf"

    if not pdf_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Pass PDF not found. Please register again or contact the organizer."
        )

    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename=pdf_path.name
    )


# Scan a student's QR code
@app.post("/api/scan")
def scan_pass(data: ScanRequest):

    qr_token = data.qr_token.strip()

    if not qr_token:
        raise HTTPException(
            status_code=400,
            detail="QR token is empty."
        )

    conn = get_db_connection()

    try:
        scanned_time = datetime.now().isoformat(timespec="seconds")

        # Mark the pass as USED only if it is currently UNUSED
        cursor = conn.execute(
            """
            UPDATE fest_passes
            SET status = 'USED', scanned_at = ?
            WHERE qr_token = ? AND status = 'UNUSED'
            """,
            (scanned_time, qr_token)
        )

        updated_rows = cursor.rowcount

        if updated_rows == 1:
            student = conn.execute(
                """
                SELECT student_name, college_id, sub_event, scanned_at
                FROM fest_passes
                WHERE qr_token = ?
                """,
                (qr_token,)
            ).fetchone()

            conn.commit()

            return {
                "status": "VALID",
                "message": "Entry approved. Welcome!",
                "student_name": student["student_name"],
                "college_id": student["college_id"],
                "sub_event": student["sub_event"],
                "scanned_at": student["scanned_at"]
            }

        # The update failed: check whether the token exists
        student = conn.execute(
            """
            SELECT student_name, college_id, sub_event, status, scanned_at
            FROM fest_passes
            WHERE qr_token = ?
            """,
            (qr_token,)
        ).fetchone()

        if student is None:
            return {
                "status": "INVALID",
                "message": "Invalid QR code. Pass not found."
            }

        return {
            "status": "ALREADY_USED",
            "message": "This pass has already been used.",
            "student_name": student["student_name"],
            "college_id": student["college_id"],
            "sub_event": student["sub_event"],
            "scanned_at": student["scanned_at"]
        }

    finally:
        conn.close()


# Dashboard data
@app.get("/api/dashboard")
def dashboard_data(sub_event: str = "ALL"):

    conn = get_db_connection()

    try:
        if sub_event == "ALL":
            total = conn.execute(
                "SELECT COUNT(*) FROM fest_passes"
            ).fetchone()[0]

            checked_in = conn.execute(
                "SELECT COUNT(*) FROM fest_passes WHERE status = 'USED'"
            ).fetchone()[0]

            events = conn.execute(
                "SELECT DISTINCT sub_event FROM fest_passes ORDER BY sub_event"
            ).fetchall()

        else:
            total = conn.execute(
                "SELECT COUNT(*) FROM fest_passes WHERE sub_event = ?",
                (sub_event,)
            ).fetchone()[0]

            checked_in = conn.execute(
                """
                SELECT COUNT(*) FROM fest_passes
                WHERE sub_event = ? AND status = 'USED'
                """,
                (sub_event,)
            ).fetchone()[0]

            events = conn.execute(
                "SELECT DISTINCT sub_event FROM fest_passes ORDER BY sub_event"
            ).fetchall()

        return {
            "total_registered": total,
            "checked_in": checked_in,
            "not_checked_in": total - checked_in,
            "events": [event["sub_event"] for event in events]
        }

    finally:
        conn.close()


# Run this file directly with Python if needed
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)