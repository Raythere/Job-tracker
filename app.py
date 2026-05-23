import json
import os
import uuid
from datetime import datetime
from pathlib import Path

import anthropic
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
JOBS_FILE = Path("jobs.json")

CANDIDATE_NAME = "Irbaz Sayyed"
CANDIDATE_SKILLS = "Python, SQL, REST APIs, TypeScript, Ollama/AI plugins"


def load_jobs():
    return json.loads(JOBS_FILE.read_text())


def save_jobs(jobs):
    JOBS_FILE.write_text(json.dumps(jobs, indent=2))


def claude_client():
    return anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


# ── CRUD ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/jobs", methods=["GET"])
def get_jobs():
    return jsonify(load_jobs())


@app.route("/api/jobs", methods=["POST"])
def add_job():
    data = request.get_json()
    jobs = load_jobs()
    job = {
        "id": str(uuid.uuid4()),
        "company": data.get("company", "").strip(),
        "role": data.get("role", "").strip(),
        "status": data.get("status", "Applied"),
        "date_applied": data.get("date_applied", datetime.today().strftime("%Y-%m-%d")),
        "url": data.get("url", "").strip(),
        "h1b_sponsor": data.get("h1b_sponsor", "unknown"),
        "description": data.get("description", "").strip(),
        "notes": data.get("notes", "").strip(),
        "created_at": datetime.utcnow().isoformat(),
    }
    jobs.append(job)
    save_jobs(jobs)
    return jsonify(job), 201


@app.route("/api/jobs/<job_id>", methods=["PUT"])
def update_job(job_id):
    data = request.get_json()
    jobs = load_jobs()
    for job in jobs:
        if job["id"] == job_id:
            job.update({
                "company": data.get("company", job["company"]).strip(),
                "role": data.get("role", job["role"]).strip(),
                "status": data.get("status", job["status"]),
                "date_applied": data.get("date_applied", job["date_applied"]),
                "url": data.get("url", job.get("url", "")).strip(),
                "h1b_sponsor": data.get("h1b_sponsor", job.get("h1b_sponsor", "unknown")),
                "description": data.get("description", job.get("description", "")).strip(),
                "notes": data.get("notes", job.get("notes", "")).strip(),
            })
            save_jobs(jobs)
            return jsonify(job)
    return jsonify({"error": "Job not found"}), 404


@app.route("/api/jobs/<job_id>", methods=["DELETE"])
def delete_job(job_id):
    jobs = load_jobs()
    updated = [j for j in jobs if j["id"] != job_id]
    if len(updated) == len(jobs):
        return jsonify({"error": "Job not found"}), 404
    save_jobs(updated)
    return "", 204


# ── Claude AI ────────────────────────────────────────────────────────────────

@app.route("/api/followup", methods=["POST"])
def followup():
    data = request.get_json()
    job = data.get("job", {})
    days = data.get("days_since_applied", 7)

    prompt = (
        f"Write a concise follow-up email (under 120 words) from {CANDIDATE_NAME} "
        f"to {job.get('company', 'the company')} regarding the {job.get('role', 'role')} position "
        f"applied {days} day(s) ago. Be professional and warm. Output only the email body, no subject line."
    )

    message = claude_client().messages.create(
        model="claude-opus-4-5",
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}],
    )
    return jsonify({"email": message.content[0].text})


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    job = data.get("job", {})
    description = job.get("description", "").strip()

    if not description:
        return jsonify({"error": "Job description is required"}), 400

    prompt = (
        f"Analyze how well {CANDIDATE_NAME} matches this job posting.\n"
        f"Candidate skills: {CANDIDATE_SKILLS}.\n\n"
        f"Job: {job.get('role', '')} at {job.get('company', '')}\n"
        f"Description:\n{description}\n\n"
        "Respond in this exact JSON structure:\n"
        '{"match_score": <0-100>, "matching_skills": [...], "missing_skills": [...], "summary": "<2-3 sentence assessment>"}'
    )

    message = claude_client().messages.create(
        model="claude-opus-4-5",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()
    # Strip markdown code fences if Claude wraps output in them
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = {"raw": raw}

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
