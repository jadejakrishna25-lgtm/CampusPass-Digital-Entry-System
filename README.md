# CampusPass – Digital Entry & Crowd Management System

CampusPass is a digital event registration and entry management system developed using Python and FastAPI. It helps simplify student registration, generate QR-based entry passes, verify event entry, and monitor attendance through an organizer dashboard.

## Project Overview

Traditional college event registration using Google Forms can create difficulties for students and additional manual verification work for event coordinators.

CampusPass provides a simple digital solution with QR-based entry verification and attendance tracking.

## Features

- **Student Registration:** Register using college ID, student name, and sub-event.
- **QR Code Generation:** Generate a unique QR token for each registered pass.
- **PDF Entry Pass:** Generate and download a PDF entry pass.
- **QR Code Scanning:** Volunteers can scan student passes using a camera-enabled device.
- **Single-Use Validation:** Approve the first valid scan and reject repeated scans.
- **Attendance Dashboard:** View registered, checked-in, and not-checked-in counts.
- **Sub-event Filtering:** Filter attendance information by sub-event.
- **Automatic Refresh:** Dashboard data refreshes every 10 seconds.

## Technology Stack

| Technology   | Purpose                   |
| ------------ | ------------------------- |
| Python       | Backend programming       |
| FastAPI      | Web framework and API     |
| SQLite       | Database                  |
| HTML         | Web page structure        |
| CSS          | User interface styling    |
| JavaScript   | Frontend functionality    |
| qrcode       | QR code generation        |
| FPDF2        | PDF entry pass generation |
| html5-qrcode | Browser-based QR scanning |
| Uvicorn      | Application server        |

## Project Structure

```text
CampusPass/
│
├── main.py
├── database.py
├── pass_generator.py
├── requirements.txt
├── .gitignore
│
├── static/
│   ├── register.html
│   ├── scanner.html
│   └── dashboard.html
│
├── passes/          # Generated PDF passes
├── campuspass.db    # SQLite database
└── __pycache__/
```

Note: The database, generated passes, and Python cache files are excluded from GitHub using `.gitignore`.

## How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/jadejakrishna25-lgtm/CampusPass-Digital-Entry-System.git
```

### 2. Open the project folder

```bash
cd CampusPass-Digital-Entry-System
```

### 3. Install dependencies

Make sure Python is installed, then run:

```bash
py -m pip install -r requirements.txt
```

### 4. Start the application

```bash
py -m uvicorn main:app --reload
```

### 5. Open CampusPass in your browser

| Page                | URL                                                                |
| ------------------- | ------------------------------------------------------------------ |
| Registration        | [http://127.0.0.1:8000/](http://127.0.0.1:8000/)                   |
| QR Scanner          | [http://127.0.0.1:8000/scanner](http://127.0.0.1:8000/scanner)     |
| Organizer Dashboard | [http://127.0.0.1:8000/dashboard](http://127.0.0.1:8000/dashboard) |
| API Documentation   | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)           |

Keep the server running while using the application.

## Application Workflow

1. Student enters registration details.
2. CampusPass generates a unique QR token.
3. A downloadable PDF entry pass is created.
4. Volunteer scans the student's QR code.
5. The system validates the token and approves or rejects entry.
6. Attendance information is updated in the organizer dashboard.

## Testing

The following prototype functions were tested:

- Student registration successful.
- PDF entry pass generated and downloaded.
- First QR scan returned `VALID`.
- Repeated QR scan returned `ALREADY_USED`.
- Dashboard displayed registration and attendance counts.
- Dashboard sub-event filtering and automatic refresh were tested.

## Current Limitations

- Email delivery of entry passes is not implemented.
- Offline QR scanning is not implemented.
- User authentication and role-based access are not implemented.
- The prototype is not production-ready.
- The current database schema uses a unique college ID, so it does not yet support multiple registrations under the same college ID for different sub-events.

## Future Enhancements

- Email delivery of PDF entry passes.
- Authentication for students, volunteers, and organizers.
- Support for multiple sub-event registrations per student.
- Offline scanning with attendance synchronization.
- Improved security and deployment.
- Advanced event-wise attendance analytics.

## Author

**Krishnaba Jadeja**

## Project Type

Academic Project – Digital Entry & Crowd Management System

---

**CampusPass – Making College Event Entry Smarter and Simpler.**


## Application Screenshots

### 1. Student Registration Page
![CampusPass Registration](static/registration.png)

### 2. QR Scanner – Successful Entry
![CampusPass QR Scanner](static/scanner.png)

### 3. Organizer Dashboard
![CampusPass Dashboard](static/dashboard.png)

