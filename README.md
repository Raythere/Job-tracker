# Job Application Tracker

A simple Flask web app to track your job applications.

## Setup

```bash
cd job-tracker
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Then open http://localhost:5000 in your browser.

## Features

- Add, edit, and delete job applications
- Track company, role, status, date applied, job URL, and notes
- Filter by application status (Applied, Phone Screen, Interview, Offer, Rejected, Withdrawn)
- Application count and offer count shown in the header
- Data stored locally in `jobs.json`

## Project Structure

```
job-tracker/
├── app.py                # Flask backend (REST API)
├── templates/
│   └── index.html        # Single-page frontend
├── jobs.json             # Local data store (git-ignored)
├── requirements.txt
├── .gitignore
└── README.md
```
